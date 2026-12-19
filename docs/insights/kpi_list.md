# Dashboard KPI List (Karuna)

> **Synthetic dataset** (`venture_forge_dataset_10k_FINAL.csv`, frozen v1, 10,000 startups). `success_label` is used as supplied; its generation rule is undocumented. Every finding is an **association, not a cause**, and says nothing about real startups.
> Generated from `reports/dashboard_metrics.json` by `notebooks/02_insights.ipynb`.

All values come from `reports/dashboard_metrics.json`. Show the **median** beside the mean for money columns.

| # | KPI | Definition | Column(s) | JSON key | Value (synthetic) |
|---|---|---|---|---|---|
| 1 | Total startups | Number of rows | `startup_id` | `kpis.total_startups` | 10,000 |
| 2 | Overall success rate | Share with `success_label = 1` | `success_label` | `kpis.overall_success_rate_pct` | 45.5% |
| 3 | Average funding | Mean of total funding | `total_funding_usd` | `kpis.avg_funding_usd` | $12.04M (median $323K) |
| 4 | Average revenue | Mean annual revenue | `annual_revenue_usd` | `kpis.avg_revenue_usd` | $10.37M (median $574K) |
| 5 | Average burn rate | Mean monthly burn | `burn_rate_usd` | `kpis.avg_burn_rate_usd` | $116K (median $78K) |
| 6 | Average MAU | Mean monthly active users | `monthly_active_users` | `kpis.avg_mau` | 23,701 (median 5,647) |
| 7 | Average growth rate | Mean monthly growth | `monthly_growth_rate` | `kpis.avg_monthly_growth_rate_pct` | 5.9% |
| 8 | Average customer growth | Mean customer growth | `customer_growth_rate` | `kpis.avg_customer_growth_rate_pct` | 5.6% |
| 9 | Average retention | Mean retention | `retention_rate_percentage` | `kpis.avg_retention_pct` | 74.5% |
| 10 | Average churn | Mean churn | `churn_rate_percentage` | `kpis.avg_churn_pct` | 25.5% |
| 11 | Median runway | Median of runway (capped at 60) | `runway_months` | `kpis.median_runway_months` | 4.83 months |
| 12 | Median CLV:CAC | Median of CLV ÷ CAC | `customer_lifetime_value_usd`, `customer_acquisition_cost_usd` | `kpis.median_clv_to_cac` | 1.69 |
| 13 | Risk distribution | Share Low / Medium / High risk | model output | `distributions.risk` | **filled by Lucky's model** (`reports/add_risk_distribution.py`) |
| 14 | Industry distribution | Startups per industry | `industry` | `distributions.industry` | 8 industries |
| 15 | Funding-stage distribution | Startups per stage | `funding_stage` | `distributions.funding_stage` | 8 stages |

## Extra blocks for charts and filters
| Purpose | JSON key |
|---|---|
| Success rate by industry / stage / business model / target customer / competition / country | `group_stats.*` |
| Customer charts | `customer.*` |
| Market and competition | `market.*` |
| Technology adoption | `technology.*` |
| Runway, zero funding | `financial.*` |
| Success by quartile (age, team, funding, revenue) | `size_and_age.*` |
| "Your startup vs dataset median" | `benchmarks_median.*` |
| Dataset label (show on the dashboard) | `metadata` (type = synthetic, version v1) |

## Dashboard rules
1. Show "Synthetic dataset" on every card and chart.
2. Do not describe a KPI as "real startups".
3. Keep the risk distribution separate from dataset KPIs and label it with the model version.
