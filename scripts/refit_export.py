# -*- coding: utf-8 -*-
"""Refit the final per-horizon XGBoost models on the full development set
(available-case, locked main analysis), validate against the manuscript
hold-out AUROC, and export model + preprocessing artifacts for the offline
calculator.

Pipeline mirrors the locked analysis:
- static baseline + 8-week response + longitudinal latest + seen-count features
- categorical median fill -> IterativeImputer(RandomForest, 30 trees, max_iter=3)
  -> StandardScaler
- locked XGBoost configurations from nested cross-validation

NOTE: Patient-level data are not shipped in this repository. To rerun this
script, place the pre-imputation development/hold-out workbooks under
``data/`` (or set the ``PREVIEW_DATA_DIR`` environment variable) with the
sheet names used below.
"""
import json, os, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
from sklearn.experimental import enable_iterative_imputer  # noqa
from sklearn.impute import IterativeImputer
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss
import xgboost as xgb

SEED = 42
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.environ.get('PREVIEW_DATA_DIR', os.path.join(REPO, 'data'))
OUT = REPO
os.makedirs(os.path.join(OUT, 'models'), exist_ok=True)

SHEET = {'v11': '6 months', 'v14': '1 year', 'v17': '2 years', 'v19': '3 years'}
LABEL = {'v11': '0.5 year', 'v14': '1 year', 'v17': '2 years', 'v19': '3 years'}
# locked XGB config (max_depth, learning_rate, n_estimators)
CFG = {'v11': (3, 0.05, 200), 'v14': (5, 0.1, 200),
       'v17': (3, 0.05, 200), 'v19': (5, 0.05, 100)}
# external-validation XGBoost AUROC reported in the manuscript (benchmark)
BENCH = {'v11': 0.827, 'v14': 0.830, 'v17': 0.868, 'v19': 0.847}

S0 = ['v01_agecon', 'v01_gen', 'v01_eth', 'BMI0', 'v02_wstavg',
      'v02_fp_gluk0_mean', 'v02_b_hba1c_mean', 'v02_fp_gluk120_mean',
      'v02_fs_kol_mean', 'v02_fs_kol_hdl_mean', 'v02_fs_kol_ldl_mean', 'TGlog0',
      'v02_sbpavg', 'v02_dbpavg', 'var26', 'var31',
      'v02_fd_energy_kJ', 'protE0', 'fatE0', 'carbE0', 'v02_fd_fiber_g',
      'v02_counts_min', 'v02_counts_day', 'v02_sed', 'v02_avg_slp', 'v02_s_cpm']
RESP = ['v06_fp_gluk0_mean', 'v06_b_hba1c_mean', 'wpct', 'dWC']
LONG = ['BMI', 'WC', 'FPG', 'HbA1c', 'OGTT', 'TC', 'HDL', 'TG', 'SBP', 'DBP',
        'KE', 'pP', 'pF', 'pC', 'FB']
SEEN_BASE = ['BMI', 'WC', 'FPG', 'HbA1c', 'OGTT', 'TC', 'HDL', 'TG', 'SBP', 'DBP']
LATEST = [f'{c}_latest' for c in LONG]
SEEN = [f'seen_{c}' for c in SEEN_BASE]
FEATS = S0 + RESP + LATEST + SEEN
CATS = ['v01_gen', 'v01_eth', 'var26', 'var31']


def load(sheet):
    # pre-imputation workbooks: imputer is fit on dev and applied to ho,
    # mirroring the locked pipeline (split before imputation, no leakage)
    dev = pd.read_excel(os.path.join(DATA_DIR, 'dev_workbook.xlsx'),
                        sheet_name=sheet)
    ho = pd.read_excel(os.path.join(DATA_DIR, 'ho_workbook.xlsx'),
                       sheet_name=sheet)
    return dev, ho


def matrix(df):
    X = df[FEATS].copy()
    X[CATS] = X[CATS].replace(999999, np.nan)
    return X.apply(pd.to_numeric, errors='coerce').values, df['remission'].values.astype(int)


pipeline = {'features': FEATS, 'cats': CATS, 'horizons': {}, 'seed': SEED}
report = []

for t in ['v11', 'v14', 'v17', 'v19']:
    dev, ho = load(SHEET[t])
    Xd, yd = matrix(dev)
    Xh, yh = matrix(ho)

    # categorical median fill from dev
    cat_med = {}
    for j, c in enumerate(FEATS):
        if c in CATS:
            m = np.nanmedian(Xd[:, j])
            cat_med[c] = float(m)
            Xd[np.isnan(Xd[:, j]), j] = m
            Xh[np.isnan(Xh[:, j]), j] = m

    # imputer drops fully-missing columns (e.g. longitudinal latest at 0.5y);
    # record the surviving active feature indices to stay aligned with the model
    active_j = [j for j in range(len(FEATS)) if not np.all(np.isnan(Xd[:, j]))]
    imp = IterativeImputer(estimator=RandomForestRegressor(n_estimators=30, random_state=SEED, n_jobs=1),
                           max_iter=3, random_state=SEED, sample_posterior=False)
    Xd = imp.fit_transform(Xd)
    Xh = imp.transform(Xh)
    active_feats = [FEATS[j] for j in active_j]

    sc = StandardScaler().fit(Xd)
    Xd_s = sc.transform(Xd)
    Xh_s = sc.transform(Xh)

    md, lr, ne = CFG[t]
    model = xgb.XGBClassifier(max_depth=md, learning_rate=lr, n_estimators=ne,
                              subsample=0.8, colsample_bytree=0.8,
                              eval_metric='logloss', random_state=SEED, n_jobs=1)
    model.fit(Xd_s, yd)

    ph = model.predict_proba(Xh_s)[:, 1]
    auc = roc_auc_score(yh, ph)
    ap = average_precision_score(yh, ph)
    br = brier_score_loss(yh, ph)
    report.append({'horizon': LABEL[t], 'n_ho': len(yh), 'events_ho': int(yh.sum()),
                   'auc': round(auc, 4), 'benchmark_auc': BENCH[t],
                   'auprc': round(ap, 4), 'brier': round(br, 4), 'cfg': str(CFG[t]),
                   'n_features': len(active_feats)})

    # raw dev medians (pre-scale) as calculator fallback for missing inputs
    med_raw = {active_feats[k]: float(np.nanmedian(Xd[:, k])) for k in range(len(active_feats))}
    pipeline['horizons'][t] = {
        'label': LABEL[t], 'sheet': SHEET[t], 'cfg': {'max_depth': md, 'learning_rate': lr,
                                                       'n_estimators': ne},
        'benchmark_auc': BENCH[t],
        'active_features': active_feats,
        'cat_med': cat_med,
        'median_raw': med_raw,
        'scaler_mean': [float(v) for v in sc.mean_],
        'scaler_scale': [float(v) for v in sc.scale_],
        'dev_event_rate': round(float(yd.mean()), 4),
        'ho_event_rate': round(float(yh.mean()), 4),
    }
    model.save_model(os.path.join(OUT, 'models', f'xgb_{t}.json'))
    print(f"{LABEL[t]:9s} ho n={len(yh)} ev={int(yh.sum())} AUC={auc:.4f} "
          f"(benchmark {BENCH[t]}) AUPRC={ap:.4f} Brier={br:.4f}")

json.dump(pipeline, open(os.path.join(OUT, 'pipeline.json'), 'w'), ensure_ascii=False, indent=2)
json.dump(report, open(os.path.join(OUT, 'validation_report.json'), 'w'), ensure_ascii=False, indent=2)
print('\nDONE')
