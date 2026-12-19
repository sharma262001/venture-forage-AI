# VentureForge AI - Data Dictionary

Dataset: `data/venture_forge_dataset_10k_FINAL.csv` - 10,000 rows x 43 columns, no missing values.
Descriptions are derived from column names and verified relationships in the data (see `data_quality_report.md`); confirm business definitions with the data owner.

Observed values are computed from the file by the build step (min / median / mean / max for numeric columns).

## Identity

| Column | Type | Description | Unit / values | Observed |
|---|---|---|---|---|
| `startup_id` | text | Unique startup key, format SU + 6 digits. | - | 10,000 unique; top: SU000001 (1) |
| `startup_name` | text | Company name. NOT unique (names repeat across different startups). | - | 1,438 unique; top: VantaGridAI (17) |

## Profile

| Column | Type | Description | Unit / values | Observed |
|---|---|---|---|---|
| `industry` | text | Top-level industry. | 8 categories | 8 unique; top: Technology (2,014) |
| `sub_industry` | text | Sub-sector; nested in exactly one industry. | 40 categories | 40 unique; top: IoT (424) |
| `country` | text | Country of the startup. | 11 categories | 11 unique; top: USA (2,178) |
| `city` | text | City; nested in exactly one country. | 44 categories | 44 unique; top: Singapore (610) |
| `founded_year` | int64 | Year the startup was founded. | year | min 2,010 | median 2,023 | mean 2,023 | max 2,026 |
| `startup_age_years` | int64 | Age in years = 2026 - founded_year (exact). | years | min 0 | median 3 | mean 3.446 | max 16 |
| `business_model` | text | Primary business model. | 8 categories | 8 unique; top: B2B (2,095) |
| `target_customer` | text | Main customer segment. | 9 categories | 9 unique; top: Consumers (2,159) |

## Team

| Column | Type | Description | Unit / values | Observed |
|---|---|---|---|---|
| `team_size` | int64 | Number of employees. | headcount | min 1 | median 7 | mean 10.53 | max 123 |
| `employee_growth_rate` | float64 | Headcount growth rate; can be negative. | percent | min -43.9 | median 11.24 | mean 11.27 | max 60.37 |

## Financials

| Column | Type | Description | Unit / values | Observed |
|---|---|---|---|---|
| `total_funding_usd` | float64 | Cumulative external funding raised; 0 for bootstrapped. | USD | min 0 | median 3.232e+05 | mean 1.204e+07 | max 1.347e+09 |
| `annual_revenue_usd` | float64 | Annual revenue. | USD per year | min 0 | median 5.738e+05 | mean 1.037e+07 | max 4.229e+09 |
| `burn_rate_usd` | float64 | Cash burn; runway = cash_on_hand / burn_rate in months, so burn is monthly. | USD per month | min 7,181 | median 7.847e+04 | mean 1.162e+05 | max 1.507e+06 |
| `runway_months` | float64 | Derived: min(cash_on_hand_usd / burn_rate_usd, 60). Censored at 60. | months | min 0.03 | median 4.83 | mean 14.67 | max 60 |
| `gross_margin_percentage` | float64 | Gross margin. | percent (0-100) | min 10.1 | median 67.43 | mean 66.52 | max 96 |
| `total_funding_used_usd` | float64 | Part of the funding already spent; never above total_funding_usd. | USD | min 0 | median 1.035e+05 | mean 6.426e+06 | max 9.059e+08 |
| `cash_on_hand_usd` | float64 | Current cash balance (not simply funding minus funding used). | USD | min 2,260 | median 3.272e+05 | mean 6.384e+06 | max 5.032e+08 |

## Traction

| Column | Type | Description | Unit / values | Observed |
|---|---|---|---|---|
| `monthly_active_users` | int64 | Monthly active users. | count | min 0 | median 5,647 | mean 2.37e+04 | max 7.12e+06 |
| `customer_acquisition_cost_usd` | float64 | Cost to acquire one customer (CAC). | USD | min 5 | median 133.1 | mean 255.2 | max 2,694 |
| `customer_lifetime_value_usd` | float64 | Lifetime value per customer (LTV). | USD | min 2 | median 228.2 | mean 509.6 | max 1.499e+04 |
| `monthly_growth_rate` | float64 | Monthly growth rate; can be negative. | percent | min -30 | median 6.01 | mean 5.937 | max 35.57 |
| `customer_growth_rate` | float64 | Customer growth rate; can be negative. | percent | min -30.41 | median 5.5 | mean 5.644 | max 53.29 |
| `retention_rate_percentage` | float64 | Customer retention; roughly (not exactly) 100 - churn. | percent (0-100) | min 40.4 | median 74.21 | mean 74.45 | max 98.5 |
| `churn_rate_percentage` | float64 | Customer churn; the data tops out at 50. | percent (0-100) | min 0.96 | median 25.16 | mean 25.52 | max 50 |

## Market

| Column | Type | Description | Unit / values | Observed |
|---|---|---|---|---|
| `market_size_usd` | float64 | Addressable market size. | USD | min 6.322e+07 | median 2.015e+09 | mean 3.04e+09 | max 6.405e+10 |
| `market_growth_rate` | float64 | Market growth rate; can be negative. | percent | min -5 | median 11.53 | mean 11.6 | max 37.67 |
| `number_of_competitors` | int64 | Number of competitors. | count | min 0 | median 21 | mean 22.38 | max 100 |
| `competition_level` | text | Competition band; bands overlap on number_of_competitors. | Low / Medium / High | 3 unique; top: Low (4,737) |

## Technology

| Column | Type | Description | Unit / values | Observed |
|---|---|---|---|---|
| `uses_ai` | int64 | Uses AI (0/1). | binary | min 0 | median 0 | mean 0.491 | max 1 |
| `uses_ml` | int64 | Uses machine learning (0/1); independent of uses_ai. | binary | min 0 | median 0 | mean 0.3603 | max 1 |
| `uses_cloud` | int64 | Uses cloud (0/1). | binary | min 0 | median 1 | mean 0.6894 | max 1 |
| `uses_mobile` | int64 | Has a mobile product (0/1). | binary | min 0 | median 0 | mean 0.4406 | max 1 |
| `uses_blockchain` | int64 | Uses blockchain (0/1). | binary | min 0 | median 0 | mean 0.1246 | max 1 |
| `uses_api` | int64 | Offers / uses APIs (0/1). | binary | min 0 | median 1 | mean 0.5674 | max 1 |
| `uses_iot` | int64 | Uses IoT (0/1). | binary | min 0 | median 0 | mean 0.2137 | max 1 |
| `uses_analytics` | int64 | Uses analytics (0/1). | binary | min 0 | median 1 | mean 0.5814 | max 1 |

## Funding

| Column | Type | Description | Unit / values | Observed |
|---|---|---|---|---|
| `funding_stage` | text | Funding stage, ordered Pre-Seed < Seed < Series A < B < C < Growth < Late Stage < Pre-IPO. | 8 ordered categories | 8 unique; top: Pre-Seed (2,967) |
| `investor_count` | int64 | Number of investors. | count | min 0 | median 3 | mean 3.188 | max 19 |
| `patent_count` | int64 | Number of patents. | count | min 0 | median 1 | mean 1.409 | max 10 |

## Outcome

| Column | Type | Description | Unit / values | Observed |
|---|---|---|---|---|
| `startup_status` | text | Active / Bootstrapped / Acquired / Closed. Outcome-like - possible target leakage. | 4 categories | 4 unique; top: Active (7,209) |

## TARGET

| Column | Type | Description | Unit / values | Observed |
|---|---|---|---|---|
| `success_label` | int64 | Target: 1 = successful, 0 = not. Exact definition to be confirmed (Closed startups can be 1). | binary | min 0 | median 0 | mean 0.4549 | max 1 |
