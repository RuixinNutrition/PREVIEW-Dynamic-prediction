# PREVIEW Remission Risk Calculator

Offline research prototype of the final XGBoost models predicting **remission of
prediabetes after rapid weight loss**, derived from the PREVIEW multinational
trial. The calculator estimates the probability of remission at four landmark
horizons (0.5, 1, 2, and 3 years) from baseline characteristics, the 8-week
weight-loss response, and the most recent follow-up measures.

> **Research use only.** The models were trained retrospectively and have not
> been prospectively validated. They must not be used for individual clinical
> diagnosis, treatment, or referral decisions.

## Quick start

No server, build step, or internet connection is required. Open
[`index.html`](index.html) in any modern browser; all inference runs locally in
the page.

## Repository layout

| Path | Contents |
|---|---|
| `index.html` | Standalone offline calculator (models and aggregate statistics embedded) |
| `models/` | Refitted per-horizon XGBoost models (XGBoost JSON) |
| `pipeline.json` | Active features, locked configuration, development-set medians, scaling parameters, event rates, benchmark AUROC |
| `web_model.json` | Compact tree bundle used to build `index.html` |
| `validation_report.json` | Hold-out performance of the refitted models vs the manuscript benchmark |
| `scripts/` | Reproducible refit, tree-bundle, and HTML build scripts |
| `requirements.txt` | Python dependencies for rerunning the scripts |

## Validation

External hold-out performance of the refitted models (available-case main
analysis), compared with the manuscript benchmark AUROC:

| Horizon | Hold-out n | Events | Refit AUROC | Benchmark AUROC | AUPRC | Brier |
|---|---:|---:|---:|---:|---:|---:|
| 0.5 year | 314 | 106 | 0.827 | 0.827 | 0.735 | 0.159 |
| 1 year | 256 | 72 | 0.823 | 0.830 | 0.649 | 0.155 |
| 2 years | 214 | 53 | 0.863 | 0.868 | 0.665 | 0.140 |
| 3 years | 195 | 46 | 0.840 | 0.847 | 0.562 | 0.142 |

Small deviations from the benchmark arise because the prototype refits one final
model on the full development set, whereas the manuscript hold-out predictions
used the locked nested-cross-validation configuration with multi-seed averaging.
The browser scorer was cross-checked against the Python reference implementation
(maximum probability difference < 5 × 10⁻⁷ on sampled hold-out rows).

## Inputs

- **Baseline:** age, sex, ethnicity, BMI, waist circumference, fasting glucose,
  HbA1c, 2-h OGTT glucose, lipids (total/HDL/LDL/triglycerides), blood pressure,
  smoking, alcohol, energy and macronutrient intake, fibre, physical activity,
  sedentary time, sleep.
- **8-week response:** 8-week fasting glucose and HbA1c, weight change, waist
  change.
- **Most recent follow-up (optional):** latest longitudinal measures and counts
  of prior visits in which each measure was observed.

Optional follow-up fields left blank are replaced by development-set medians.
Triglycerides are entered in mmol/L and log-transformed internally, matching the
training pipeline.

## Limitations

- Retrospective cohort derivation; no prospective validation reported.
- Only the tabular XGBoost models are deployed; sequence models are not included.
- Missing inputs fall back to development-set medians rather than the full
  iterative imputer used during training.
- Feature and outcome definitions follow the PREVIEW analysis population and may
  not transfer to other settings.

## Data availability

Individual-level PREVIEW data are restricted by the trial consortium and
ethics agreements and are **not distributed in this repository**. Only model
weights and aggregate preprocessing statistics (per-feature medians, scaling
parameters, event rates) are included. Requests for participant-level data should
be directed through the PREVIEW steering committee.

## Reproducing the models

The scripts require the restricted pre-imputation development/hold-out
workbooks, which are not shipped here.

1. Install dependencies: `pip install -r requirements.txt`
2. Place the workbooks under `data/` (or set `PREVIEW_DATA_DIR`) with the sheet
   names in `scripts/refit_export.py`.
3. Run in order:
   ```bash
   python scripts/refit_export.py   # refit models, write models/ and pipeline.json
   python scripts/build_web.py      # validate scorer, write web_model.json
   python scripts/build_html.py      # rebuild index.html
   ```

## Citation

*Dynamic Prediction of Prediabetes Remission after Rapid Weight Loss: Using Routine
Clinical and Lifestyle Measures from the PREVIEW Multinational Trial.* (citation
details to be completed upon publication.)

## License

Released under the MIT License; see [`LICENSE`](LICENSE). Copyright (c) 2026 the
contributing authors; see [`LICENSE`](LICENSE) for the full copyright notice.
