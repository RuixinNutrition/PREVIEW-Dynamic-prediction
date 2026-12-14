# -*- coding: utf-8 -*-
"""Bundle ``web_model.json`` into a standalone offline HTML calculator
(``index.html`` at the repository root)."""
import json, os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bundle = json.load(open(os.path.join(REPO, 'web_model.json')))

# key: (label, unit, kind, section, options/transform)
FIELDS = [
    # baseline static
    ('v01_agecon', 'Age', 'years', 'num', 'baseline', None),
    ('v01_gen', 'Sex', '', 'select', 'baseline', {1: 'Female', 2: 'Male'}),
    ('v01_eth', 'Ethnicity', '', 'select', 'baseline', {1: 'Caucasian', 2: 'Asian', 3: 'Black', 5: 'Hispanic', 6: 'Other'}),
    ('BMI0', 'BMI', 'kg/m²', 'num', 'baseline', None),
    ('v02_wstavg', 'Waist circumference', 'cm', 'num', 'baseline', None),
    ('v02_fp_gluk0_mean', 'Fasting plasma glucose', 'mmol/L', 'num', 'baseline', None),
    ('v02_b_hba1c_mean', 'HbA1c', '%', 'num', 'baseline', None),
    ('v02_fp_gluk120_mean', '2-h OGTT glucose', 'mmol/L', 'num', 'baseline', None),
    ('v02_fs_kol_mean', 'Total cholesterol', 'mmol/L', 'num', 'baseline', None),
    ('v02_fs_kol_hdl_mean', 'HDL cholesterol', 'mmol/L', 'num', 'baseline', None),
    ('v02_fs_kol_ldl_mean', 'LDL cholesterol', 'mmol/L', 'num', 'baseline', None),
    ('TGlog0', 'Triglycerides', 'mmol/L', 'num', 'baseline', 'log'),
    ('v02_sbpavg', 'Systolic BP', 'mmHg', 'num', 'baseline', None),
    ('v02_dbpavg', 'Diastolic BP', 'mmHg', 'num', 'baseline', None),
    ('var26', 'Smoking', '', 'select', 'baseline', {0: 'No', 1: 'Less than weekly', 2: 'Daily'}),
    ('var31', 'Alcohol drinker', '', 'select', 'baseline', {1: 'Yes', 0: 'No'}),
    ('v02_fd_energy_kJ', 'Energy intake', 'kJ/day', 'num', 'baseline', None),
    ('protE0', 'Protein', '% energy', 'num', 'baseline', None),
    ('fatE0', 'Fat', '% energy', 'num', 'baseline', None),
    ('carbE0', 'Carbohydrate', '% energy', 'num', 'baseline', None),
    ('v02_fd_fiber_g', 'Fiber', 'g/day', 'num', 'baseline', None),
    ('v02_counts_min', 'Physical activity', 'counts/min', 'num', 'baseline', None),
    ('v02_counts_day', 'Physical activity', 'counts/day', 'num', 'baseline', None),
    ('v02_sed', 'Sedentary time', 'min/day', 'num', 'baseline', None),
    ('v02_avg_slp', 'Sleep duration', 'hours', 'num', 'baseline', None),
    ('v02_s_cpm', 'Activity intensity', 'cpm', 'num', 'baseline', None),
    # 8-week response
    ('v06_fp_gluk0_mean', '8-week fasting glucose', 'mmol/L', 'num', 'response', None),
    ('v06_b_hba1c_mean', '8-week HbA1c', '%', 'num', 'response', None),
    ('wpct', 'Weight change from baseline', '%', 'num', 'response', None),
    ('dWC', 'Waist change (baseline − 8-week)', 'cm', 'num', 'response', None),
    # most recent follow-up (optional)
    ('BMI_latest', 'Latest BMI', 'kg/m²', 'num', 'latest', None),
    ('WC_latest', 'Latest waist', 'cm', 'num', 'latest', None),
    ('FPG_latest', 'Latest fasting glucose', 'mmol/L', 'num', 'latest', None),
    ('HbA1c_latest', 'Latest HbA1c', '%', 'num', 'latest', None),
    ('OGTT_latest', 'Latest 2-h OGTT', 'mmol/L', 'num', 'latest', None),
    ('TC_latest', 'Latest total cholesterol', 'mmol/L', 'num', 'latest', None),
    ('HDL_latest', 'Latest HDL cholesterol', 'mmol/L', 'num', 'latest', None),
    ('TG_latest', 'Latest triglycerides', 'mmol/L', 'num', 'latest', 'log'),
    ('SBP_latest', 'Latest systolic BP', 'mmHg', 'num', 'latest', None),
    ('DBP_latest', 'Latest diastolic BP', 'mmHg', 'num', 'latest', None),
    ('KE_latest', 'Latest energy intake', 'kJ/day', 'num', 'latest', None),
    ('pP_latest', 'Latest protein', '% energy', 'num', 'latest', None),
    ('pF_latest', 'Latest fat', '% energy', 'num', 'latest', None),
    ('pC_latest', 'Latest carbohydrate', '% energy', 'num', 'latest', None),
    ('FB_latest', 'Latest fiber', 'g/day', 'num', 'latest', None),
    ('seen_BMI', 'Prior visits: BMI observed', 'count', 'int', 'latest', None),
    ('seen_WC', 'Prior visits: waist observed', 'count', 'int', 'latest', None),
    ('seen_FPG', 'Prior visits: FPG observed', 'count', 'int', 'latest', None),
    ('seen_HbA1c', 'Prior visits: HbA1c observed', 'count', 'int', 'latest', None),
    ('seen_OGTT', 'Prior visits: OGTT observed', 'count', 'int', 'latest', None),
    ('seen_TC', 'Prior visits: cholesterol observed', 'count', 'int', 'latest', None),
    ('seen_HDL', 'Prior visits: HDL observed', 'count', 'int', 'latest', None),
    ('seen_TG', 'Prior visits: triglycerides observed', 'count', 'int', 'latest', None),
    ('seen_SBP', 'Prior visits: systolic BP observed', 'count', 'int', 'latest', None),
    ('seen_DBP', 'Prior visits: diastolic BP observed', 'count', 'int', 'latest', None),
]

field_map = {f[0]: f for f in FIELDS}
# median defaults come from bundle (dev median_raw); expose per field
meta = {}
for t, h in bundle['horizons'].items():
    for k in h['active_features']:
        meta.setdefault(k, h['median_raw'][k])

html = []
html.append("""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PREVIEW Remission Risk Calculator (prototype)</title>
<style>
:root{--ink:#1a2330;--mut:#5b6675;--line:#d9dee6;--bg:#f5f7fa;--card:#fff;--acc:#2f6f5f;}
*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;color:var(--ink);background:var(--bg);}
.wrap{max-width:980px;margin:0 auto;padding:24px 18px 60px}
h1{font-size:22px;margin:0 0 6px}
.sub{color:var(--mut);font-size:14px;margin-bottom:16px}
.disc{background:#fff6ec;border:1px solid #f0d9b5;border-left:4px solid #d98a2b;border-radius:8px;padding:12px 14px;font-size:13px;color:#6b4a1f;margin-bottom:20px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px;margin-bottom:18px}
.card h2{font-size:15px;margin:0 0 12px;color:var(--acc)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px}
label{display:block;font-size:12px;color:var(--mut);margin-bottom:4px}
.field input,.field select{width:100%;padding:8px 10px;border:1px solid var(--line);border-radius:8px;font-size:14px;background:#fff}
.unit{font-weight:400;color:#9aa4b1}
.horizon{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:6px}
.horizon button{padding:9px 16px;border:1px solid var(--line);background:#fff;border-radius:10px;cursor:pointer;font-size:14px}
.horizon button.on{background:var(--acc);color:#fff;border-color:var(--acc)}
.out{display:flex;align-items:baseline;gap:14px;flex-wrap:wrap}
.prob{font-size:34px;font-weight:700;color:var(--acc)}
.note{color:var(--mut);font-size:13px}
table{border-collapse:collapse;font-size:13px;margin-top:8px}
td,th{border-bottom:1px solid var(--line);padding:6px 10px;text-align:left}
.muted{color:var(--mut);font-size:12px}
</style></head><body><div class="wrap">
<h1>PREVIEW Remission Risk Calculator <span class="muted">(research prototype)</span></h1>
<div class="sub">Predicted probability of prediabetes remission at the selected landmark, based on the final XGBoost models from the PREVIEW analysis.</div>
<div class="disc"><strong>Disclaimer:</strong> This is an offline research demonstration only. The models were derived from the retrospective PREVIEW cohort and have not been prospectively validated. They must not be used for individual clinical diagnosis, treatment, or referral decisions. Missing optional follow-up fields are replaced by development-set medians.</div>
<div class="card"><h2>Prediction horizon</h2><div class="horizon" id="horizon"></div>
<div class="note" id="perf"></div></div>
""")

# form sections
TRANS = {f[0]: ('log' if f[5] == 'log' else None) for f in FIELDS}
sections = [('baseline', 'Baseline characteristics'), ('response', '8-week response'), ('latest', 'Most recent follow-up (optional)')]
import math as _math
for sec, title in sections:
    html.append(f'<div class="card"><h2>{title}</h2><div class="grid">')
    for key, label, unit, kind, secx, opts in FIELDS:
        if secx != sec:
            continue
        val = meta.get(key, '')
        if kind == 'select':
            opts_html = ''.join(f'<option value="{v}">{k}</option>' for v, k in opts.items())
            html.append(f'<div class="field"><label>{label}</label><select id="{key}">{opts_html}</select></div>')
        else:
            # log-transformed features: internal median is log-scale; prefill raw scale
            if TRANS[key] == 'log' and val is not None:
                val = round(_math.exp(val), 3)
            html.append(f'<div class="field"><label>{label} <span class="unit">({unit})</span></label><input id="{key}" type="number" step="any" value="{round(val,3) if val is not None else ""}"></div>')
    html.append('</div></div>')

html.append("""<div class="card"><h2>Predicted remission probability</h2>
<div class="out"><div class="prob" id="prob">—</div><div class="note" id="probnote"></div></div>
<table><thead><tr><th>Horizon</th><th>External AUROC (Table 3)</th><th>Hold-out event rate</th></tr></thead><tbody id="perfbody"></tbody></table>
</div>
<div class="muted">Model: XGBoost (locked nested-CV configuration). Features: baseline anthropometry, fasting glucose, HbA1c, lipids, blood pressure, diet, physical activity and sleep; 8-week response; most recent longitudinal measures and prior-visit observation counts.</div>
</div>
<script>
const BUNDLE = """ + json.dumps(bundle, separators=(',', ':')) + """;
const FIELDS = """ + json.dumps([{'k': f[0], 'kind': f[3], 'trans': ('log' if f[5] == 'log' else None)} for f in FIELDS]) + """;
const ORDER = Object.keys(BUNDLE.horizons);
let cur = ORDER[1]; // 1 year default

function sigmoid(z){return 1/(1+Math.exp(-z));}

function treeScore(tree, x){
  let node=0;
  while(true){
    if(tree.l[node]===-1) return tree.w[node];
    const f=tree.f[node], v=x[f];
    if(v===null||v===undefined||Number.isNaN(v)){
      node = tree.dl[node] ? tree.l[node] : tree.r[node];
    } else {
      // XGBoost splits internally in float32; cast before comparison
      node = Math.fround(v) < Math.fround(tree.t[node]) ? tree.l[node] : tree.r[node];
    }
  }
}

function readFeatures(h){
  const active=h.active_features, med=h.median_raw, mean=h.scaler_mean, scale=h.scaler_scale;
  const x=new Array(active.length);
  for(let i=0;i<active.length;i++){
    const key=active[i];
    const fmeta=FIELDS.find(f=>f.k===key);
    let raw, fromInput=false;
    const el=document.getElementById(key);
    if(fmeta && fmeta.kind==='select'){
      raw=el?parseInt(el.value,10):med[key];
    } else {
      if(el&&el.value!==''){raw=parseFloat(el.value); fromInput=true;} else {raw=med[key];}
      if(Number.isNaN(raw)) raw=med[key];
      if(fmeta && fmeta.trans==='log' && fromInput && raw>0) raw=Math.log(raw);
    }
    x[i]=(raw-mean[i])/scale[i];
  }
  return x;
}

function predict(){
  const h=BUNDLE.horizons[cur];
  const x=readFeatures(h);
  let margin=h.base_margin;
  for(const tree of h.trees) margin+=treeScore(tree,x);
  const p=sigmoid(margin);
  document.getElementById('prob').textContent=(p*100).toFixed(1)+'%';
  document.getElementById('probnote').textContent='Predicted probability of remission at '+h.label+'.';
}

// horizon buttons
const hb=document.getElementById('horizon');
ORDER.forEach(t=>{
  const b=document.createElement('button');
  b.textContent=BUNDLE.horizons[t].label;
  if(t===cur)b.classList.add('on');
  b.onclick=()=>{cur=t;[...hb.children].forEach(c=>c.classList.remove('on'));b.classList.add('on');predict();};
  hb.appendChild(b);
});

// performance table
const pb=document.getElementById('perfbody');
ORDER.forEach(t=>{
  const h=BUNDLE.horizons[t];
  pb.insertAdjacentHTML('beforeend',`<tr><td>${h.label}</td><td>${h.benchmark_auc.toFixed(3)}</td><td>${(h.ho_event_rate*100).toFixed(1)}%</td></tr>`);
});
document.getElementById('perf').textContent='External validation AUROC and hold-out event rate by horizon.';

document.querySelectorAll('input,select').forEach(el=>el.addEventListener('input',predict));
FIELDS.forEach(f=>{const el=document.getElementById(f.k); if(el&&f.kind==='select'){const med=BUNDLE.horizons[cur].median_raw[f.k]; if(med!==undefined) el.value=String(med);}});
predict();
</script></body></html>""")

out = os.path.join(REPO, 'index.html')
open(out, 'w', encoding='utf-8').write('\n'.join(html))
print('written', out, os.path.getsize(out), 'bytes')
