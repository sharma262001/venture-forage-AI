# ML methodology and interpretation

## Outcome and cohort

The target is `success_label`: acquired = 1 and closed = 0. Companies with operating or unknown
status are excluded because this dataset does not establish their eventual outcome. This target is
an operational label for recorded acquisition versus closure, not a universal definition of
startup success. The source data is attributed to Crunchbase; provenance was not independently
verified from CSV metadata.

## Data preparation and leakage controls

The loader uses Latin-1 CSV decoding, trims column names, normalizes statuses, parses comma-grouped
funding amounts and day-first dates, and creates the binary target. Invalid numeric/date values
become missing. Missing founding year, dates, and selected funding amounts receive explicit
indicators. `months_to_first_funding` is computed from founding and first-funding dates.

The leakage-free candidate feature allow-list is:

- Numeric: seed, angel, venture, grant, convertible note, equity crowdfunding, founded year,
  months-to-first-funding, and missingness indicators.
- Categorical: market, first category from `category_list`, country code, and state code.

Identifiers, `status`, `funding_total_usd`, `funding_rounds`, `last_funding_at`, round A-H,
post-IPO amounts, and other later funding fields are excluded from the primary model. The
preprocessor imputes numeric missing values, scales numeric inputs for Logistic Regression, groups
infrequent categories using training-fold frequencies, and one-hot encodes categories. Every
preprocessing step is fit within a scikit-learn Pipeline and cross-validation fold.

The separate leaky baseline uses the same winning classifier and includes post-outcome funding
fields, while excluding target, status, and direct identifiers. This is intentionally invalid for
prospective use and exists only to show how leakage can change metrics.

**Important residual timing caveat:** the source provides aggregate funding buckets without
reliable event dates. The `venture` amount may include money invested after the recorded outcome.
Thus, leakage is controlled by excluding known outcome and later-round fields, but the model cannot
be certified as strictly prospective without timestamped funding events.

## Training and evaluation

The fixed random-state split is stratified 80/20. On the training set, Logistic Regression,
Random Forest, and XGBoost are compared using five-fold stratified ROC-AUC. Class imbalance is
handled with `class_weight="balanced"` for Logistic Regression/Random Forest and
`scale_pos_weight` for XGBoost. The candidate with the highest mean training-fold ROC-AUC is
evaluated on the untouched test partition.

The held-out report contains accuracy, precision, recall, F1, ROC-AUC, PR-AUC, and a confusion
matrix (rows/columns follow closed=0, acquired=1). ROC curve, confusion matrix, feature importance,
and SHAP summary plots are saved under `reports/generated/`. Exact generated metrics are recorded
in `ml/models/real-v1-metrics.json`; the table below is populated from that report after training.

| Model / comparison | CV ROC-AUC (mean ± SD) | Test ROC-AUC | Test PR-AUC | Test F1 |
|---|---:|---:|---:|---:|
| Logistic Regression | 0.7242 ± 0.0167 | 0.7443 | 0.7857 | 0.7088 |
| Random Forest (selected) | 0.7750 ± 0.0191 | 0.7813 | 0.8138 | 0.7604 |
| XGBoost | 0.7592 ± 0.0180 | 0.7727 | 0.8052 | 0.7469 |
| Random Forest, leaky baseline | 0.8087 ± 0.0216 | 0.8049 | 0.8368 | 0.7782 |

These are the fixed-seed run's observed metrics, not guarantees of future performance. The leaky
baseline's higher ROC-AUC is expected to be optimistic because it includes post-outcome funding
information and is not suitable for prospective use.

Never interpret test results as evidence of future real-world performance. The leaky baseline must
not be compared as if it were a valid deployable model.

## Risk and explanations

Risk is calculated as `1 - predicted acquisition probability`. Fixed display bands are Low below
1/3, Medium from 1/3 through 2/3, and High above 2/3. These are heuristic display thresholds, not
calibrated decisions or operational risk tolerances.

SHAP values describe contributions to the fitted model's estimate relative to the sampled
background. They do not establish causal effects, validate user-entered values, or guarantee an
outcome.

## Limitations, ethics, and responsible use

- The dataset's historical coverage reaches only through 2014; market conditions have changed.
- Survivorship and selection bias are likely, and the source is not a census of startups.
- Excluding operating companies creates a selected acquired-versus-closed cohort and does not model
  their unresolved future outcomes.
- Acquisitions can have many motivations and do not necessarily mean profitability or broad
  societal benefit.
- Location and category can proxy for socioeconomic or protected characteristics. Investigate
  subgroup quality and disparate impact before any use affecting people or funding.
- Data quality, historical reporting, and unknown outcome dates constrain fairness and validity.
- The model is advisory research only, not financial, legal, investment, credit, or lending advice.
- No API key is needed for local data cleaning, training, scoring, or explanation.
