# VentureForge AI — AI/ML deliverables

This repository contains the AI/ML scope: Crunchbase-attributed historical company outcome
classification, preprocessing, model comparison, risk scoring, and SHAP explainability. The CSV's
original source attribution cannot be independently verified from its metadata. The remaining
FastAPI, authentication, database, frontend, PDF reporting, and deployment portions belong to the
other project contributors and are not included here.

## How to run

1. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

2. Obtain the Crunchbase `investments_VC.csv` dataset and place it at:
   `data/raw/investments_VC.csv`. The raw data folder is git-ignored; distribute or obtain the
   dataset separately and comply with its license/terms.
3. Train and evaluate:

   ```powershell
   python -m ml.train
   ```

4. Run tests:

   ```powershell
   pytest
   ```

The default training process uses a stratified 80/20 split and five-fold stratified cross-validation
to compare Logistic Regression, Random Forest, and XGBoost. It writes the selected model and metrics
to `ml/models/real-v1.joblib` and `ml/models/real-v1-metrics.json`, plus evaluation and SHAP plots to
`reports/generated/`. Pass `--data`, `--model`, or `--metrics` to override paths.

## Target and interpretation

The binary target is `success_label`: acquired = 1 and closed = 0. Operating and unknown-status
companies are excluded because their eventual outcome is not established by this dataset. The main
model uses early-stage funding, founding year/timing, market/category, and location fields; it
excludes status and post-outcome funding information. A separate intentionally leaky comparison
model includes those later funding fields, but excludes direct identifiers and status itself. It is
for illustrating leakage only, not for prediction.

Risk is one minus the estimated acquisition probability, with fixed heuristic bands: Low below 1/3,
Medium from 1/3 through 2/3, and High above 2/3. These bands are not calibrated business thresholds.
Predictions are uncertain estimates, not financial, legal, or investment advice.

## Dataset and limitations

See [DATA_README.md](DATA_README.md) for cleaning and provenance notes and
[docs/ml_methodology.md](docs/ml_methodology.md) for feature leakage, model comparison, metrics,
limitations, and ethics. The dataset is historical and reaches only through 2014; it has likely
survivorship and selection bias and excludes operating companies from this target. It is not a
representative census of startups and must not be presented as reliable current startup-success
prediction.

## Other project components

`agents.manager.analyze_startup(...)` currently runs deterministic, rule-based specialist analysis.
It does not perform live market research or use an LLM. Backend, frontend, authentication,
database, reporting, and deployment work are outside this AI/ML contribution.
