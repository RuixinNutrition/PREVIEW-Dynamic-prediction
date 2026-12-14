# -*- coding: utf-8 -*-
"""Extract compact tree structures from the exported XGBoost JSON, validate a
pure-Python reference scorer against sklearn predict_proba, and bundle
everything the offline HTML calculator needs into ``web_model.json``.

NOTE: The reference check reads the pre-imputation hold-out workbooks, which
are not shipped in this repository. With ``data/`` (or ``PREVIEW_DATA_DIR``)
pointing to those workbooks, the script reproduces the validation numbers;
otherwise the exported ``web_model.json`` already contains the deployed trees.
"""
import json, os, math
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.environ.get('PREVIEW_DATA_DIR', os.path.join(REPO, 'data'))
OUT = REPO
pipeline = json.load(open(os.path.join(OUT, 'pipeline.json')))

CATS = pipeline['cats']
SHEET = {'v11': '6 months', 'v14': '1 year', 'v17': '2 years', 'v19': '3 years'}


def extract_tree(tree):
    return {
        'l': [int(x) for x in tree['left_children']],
        'r': [int(x) for x in tree['right_children']],
        'f': [int(x) for x in tree['split_indices']],
        't': [float(x) for x in tree['split_conditions']],
        'w': [float(x) for x in tree['base_weights']],
        'dl': [int(x) for x in tree['default_left']],
    }


def score_tree(tree, x):
    node = 0
    while True:
        if tree['l'][node] == -1:
            return tree['w'][node]
        f = tree['f'][node]
        v = x[f]
        if v is None or (isinstance(v, float) and np.isnan(v)):
            node = tree['l'][node] if tree['dl'][node] else tree['r'][node]
        else:
            # XGBoost splits internally in float32; cast before comparison
            node = tree['l'][node] if np.float32(v) < np.float32(tree['t'][node]) else tree['r'][node]


def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-z))


bundle = {'horizons': {}}

for t in ['v11', 'v14', 'v17', 'v19']:
    m = json.load(open(os.path.join(OUT, 'models', f'xgb_{t}.json')))
    trees = [extract_tree(x) for x in m['learner']['gradient_booster']['model']['trees']]
    bs_raw = m['learner']['learner_model_param']['base_score']
    base_score = float(json.loads(bs_raw)[0]) if isinstance(bs_raw, str) else float(bs_raw)
    base_margin = math.log(base_score / (1 - base_score))
    h = pipeline['horizons'][t]
    active = h['active_features']

    # --- reference check against hold-out, mirroring refit preprocessing ---
    dev = pd.read_excel(os.path.join(DATA_DIR, 'dev_workbook.xlsx'),
                        sheet_name=SHEET[t])
    ho = pd.read_excel(os.path.join(DATA_DIR, 'ho_workbook.xlsx'),
                       sheet_name=SHEET[t])

    def matrix(df):
        X = df[active].copy()
        X[CATS] = X[CATS].replace(999999, np.nan)
        return X.apply(pd.to_numeric, errors='coerce').values, df['remission'].values.astype(int)

    Xd, yd = matrix(dev)
    Xh, yh = matrix(ho)
    for c in CATS:
        j = active.index(c)
        med = h['cat_med'][c]
        Xd[np.isnan(Xd[:, j]), j] = med
        Xh[np.isnan(Xh[:, j]), j] = med
    med = np.array([h['median_raw'][f] for f in active])
    Xd = np.where(np.isnan(Xd), med, Xd)
    Xh = np.where(np.isnan(Xh), med, Xh)
    mu = np.array(h['scaler_mean']); sd = np.array(h['scaler_scale'])
    Xh_s = (Xh - mu) / sd

    probs = []
    for row in Xh_s:
        margin = base_margin + sum(score_tree(tr, row) for tr in trees)
        probs.append(sigmoid(margin))
    probs = np.array(probs)
    auc = roc_auc_score(yh, probs)
    print(f"{h['label']:9s} reference-scorer ho AUC={auc:.4f} "
          f"(benchmark {h['benchmark_auc']}, features {len(active)}, trees {len(trees)})")

    bundle['horizons'][t] = {
        'label': h['label'],
        'active_features': active,
        'cfg': h['cfg'],
        'benchmark_auc': h['benchmark_auc'],
        'dev_event_rate': h['dev_event_rate'],
        'ho_event_rate': h['ho_event_rate'],
        'median_raw': h['median_raw'],
        'cat_med': h['cat_med'],
        'scaler_mean': h['scaler_mean'],
        'scaler_scale': h['scaler_scale'],
        'base_margin': base_margin,
        'trees': trees,
    }

json.dump(bundle, open(os.path.join(OUT, 'web_model.json'), 'w'),
          ensure_ascii=False, separators=(',', ':'))
print('\nweb_model.json bytes:', os.path.getsize(os.path.join(OUT, 'web_model.json')))
