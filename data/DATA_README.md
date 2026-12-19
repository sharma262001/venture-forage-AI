# VentureForge AI - Dataset README

**File:** `data/venture_forge_dataset_10k_FINAL.csv`
**What it is:** 10,000 startups described by 43 columns (profile, team, financials, traction, market, technology, funding). Used to predict `success_label`. Per the team notes this is a synthetic dataset, so patterns here (for example the exact `runway_months` formula) come from the generator and may not hold for real startups.

## Quick facts

| | |
|---|---|
| Rows x columns | 10,000 x 43 |
| Key | `startup_id` (unique, `SU000001`...) |
| Target | `success_label` (1 = successful) - 45.5% positive (4,549 of 10,000) |
| Missing values | none |
| Duplicate rows / IDs | none |
| Validation result | 0 errors, 6 warnings (all documented below) |

## Related files

| Path | Purpose |
|---|---|
| `validation/validate_data.py` | Re-runnable validation (74 checks). Writes the two files below |
| `docs/data/data_quality_report.md` | Auto-generated check results |
| `docs/data/validation_results.json` | Same results, machine readable |
| `docs/data/data_dictionary.md` / `.csv` | Every column: type, meaning, unit, observed range |
| `notebooks/01_data_validation.ipynb` | Validation with deep dives and decisions |
| `notebooks/01_eda.ipynb` | Exploratory analysis and findings |
| `reports/eda_charts/` | 12 PNG charts from the EDA notebook |

## Column groups

Identity (`startup_id`, `startup_name`) - Profile (`industry`, `sub_industry`, `country`, `city`, `founded_year`, `startup_age_years`, `business_model`, `target_customer`) - Team (`team_size`, `employee_growth_rate`) - Financials (`total_funding_usd`, `annual_revenue_usd`, `burn_rate_usd`, `runway_months`, `gross_margin_percentage`, `total_funding_used_usd`, `cash_on_hand_usd`) - Traction (`monthly_active_users`, CAC, LTV, growth, retention, churn) - Market (`market_size_usd`, `market_growth_rate`, `number_of_competitors`, `competition_level`) - Technology (`uses_ai`, `uses_ml`, `uses_cloud`, `uses_mobile`, `uses_blockchain`, `uses_api`, `uses_iot`, `uses_analytics`) - Funding (`funding_stage`, `investor_count`, `patent_count`) - Outcome (`startup_status`, `success_label`).

## Things to know before modeling

1. **`startup_status` may leak the target.** Success rate is 68% for Acquired, 45% Active, 39% Closed, 34% Bootstrapped. Decide with the team whether it is available at prediction time; if not, exclude it.
2. **Label definition is unclear.** 241 Closed startups have `success_label = 1` and 315 Acquired have 0. Confirm how the label was built.
3. **Redundant columns.** `startup_age_years` = 2026 - `founded_year` exactly. `runway_months` = min(`cash_on_hand_usd` / `burn_rate_usd`, 60). `total_funding_usd` is very highly correlated with `total_funding_used_usd` (0.97) and `cash_on_hand_usd` (0.91). `retention_rate_percentage` and `churn_rate_percentage` are roughly complementary (r = -0.93, not exact).
4. **Censoring and caps.** 1,115 rows (11%) sit at the 60-month runway cap; churn tops out at 50%.
5. **Heavy skew** in funding, revenue and MAU (skew 10-37): use `log1p` for linear / neural models. 13% of startups have zero funding.
6. **Not unique:** `startup_name` (1,438 distinct names) - use `startup_id` as the key and do not use names as features.
7. **Odd but plausible records (kept, not removed):** 782 funded startups with 0 investors; 118 unfunded startups whose status is not Bootstrapped; 2,018 (20%) with LTV < CAC; 14 rows where retention + churn is more than 15 points from 100; 1,660 rows with `uses_ml = 1` and `uses_ai = 0`.
8. **Age and stage overlap.** Older startups reach later stages; 15% of rows were founded in 2026. Do not read age effects causally.
9. **Signal is spread out.** The strongest single feature correlations with the target are only about |r| = 0.2 (runway, growth, retention, age, churn), and funding stage shows 36% to 75% success. Technology flags carry almost no signal on their own.
10. **Split before fitting anything.** Use a stratified train/test split and fit scalers and encoders on the training data only.

## Re-running the checks

From the repository root:

```bash
python validation/validate_data.py            # prints a summary, rewrites docs/data/*
python validation/validate_data.py --strict   # also fail (exit 1) on warnings
```

Requires `pandas` and `numpy`. Exit code is 1 if any ERROR check fails, which makes it usable in CI before training.
