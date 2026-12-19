# VentureForge AI — KPI Framework

> **Draft for Aditya's review.** Three layers: (A) dashboard KPIs over the dataset, (B) startup-health KPIs the
> agents/ML use on a user's startup, (C) product KPIs for VentureForge itself.
> Numbers are from the **synthetic dataset**. "Rule of thumb" thresholds are commonly cited general guidance and
> are **not sourced here**; verify before quoting in the final report.

## A. Dashboard KPIs (dataset level) — source of truth: `reports/dashboard_metrics.json` and `docs/insights/kpi_list.md`

| KPI | Definition | Column(s) | JSON key | Synthetic value |
|---|---|---|---|---|
| Total startups | row count | `startup_id` | `kpis.total_startups` | 10,000 |
| Overall success rate | share with `success_label = 1` | `success_label` | `kpis.overall_success_rate_pct` | 45.5% |
| Average funding | mean | `total_funding_usd` | `kpis.avg_funding_usd` | ≈ $12.0M (median $323K — heavily skewed) |
| Average revenue | mean | `annual_revenue_usd` | `kpis.avg_revenue_usd` | ≈ $10.4M (median $574K) |
| Average burn rate | mean monthly | `burn_rate_usd` | `kpis.avg_burn_rate_usd` | ≈ $116K (median $78K) |
| Average MAU | mean | `monthly_active_users` | `kpis.avg_mau` | ≈ 23,701 (median 5,647) |
| Average growth rate | mean monthly | `monthly_growth_rate` | `kpis.avg_monthly_growth_rate_pct` | ≈ 5.9% |
| Average retention | mean | `retention_rate_percentage` | `kpis.avg_retention_pct` | ≈ 74.5% |
| Average churn | mean | `churn_rate_percentage` | `kpis.avg_churn_pct` | ≈ 25.5% |
| Median runway | median (capped at 60) | `runway_months` | `kpis.median_runway_months` | 4.83 months |
| Median CLV:CAC | median of CLV ÷ CAC | CLV, CAC columns | `kpis.median_clv_to_cac` | 1.69 |
| Risk distribution | share Low / Medium / High | model output | `distributions.risk` | **empty until Lucky runs `reports/add_risk_distribution.py`** |
| Industry distribution | counts | `industry` | `distributions.industry` | Technology 2,014; SaaS 1,822; FinTech 1,595 … |
| Funding-stage distribution | counts | `funding_stage` | `distributions.funding_stage` | Pre-Seed 2,967; Seed 2,535; Series A 1,662 … |

Tip: show the **median** next to the **mean** for money columns; a few very large companies pull the means up.

## B. Startup-health KPIs (used on the user's own startup)

| KPI | Formula | Why it matters | Signal in synthetic data |
|---|---|---|---|
| Runway (months) | cash on hand ÷ monthly burn (capped at 60 in the data) | Time before cash runs out | Dashboard buckets: 0–3 months 35.1% success (39.7% of startups), 3–6 42.7%, 6–12 46.4%, 12–24 49.2%, 24–60 64.5% |
| Burn rate | monthly cash outflow | Spending speed | Median burn rises with stage ($29K Pre-Seed → $373K Pre-IPO) |
| CLV : CAC | CLV ÷ CAC | Acquisition economics | < 1: 40.3%; 1–2: 43.2%; 2–3: 48.0%; ≥ 3: 54.2%. Common rule of thumb: ≥ 3 (not sourced here) |
| Retention % | as supplied | Product stickiness | ≥ 80%: success 58.8%; < 60%: 28.6% |
| Churn % | as supplied | Loss of customers | Lowest-churn quartile 58.4% vs highest 34.2% |
| Customer / monthly growth % | as supplied | Traction | Lowest quartile ≈ 33% → highest ≈ 58% |
| Gross margin % | as supplied | Unit profitability | 38.8% (lowest quartile) → 52.5% (highest) |
| Funding used ÷ total funding | used ÷ raised | Spending of raised capital | Must never exceed 100% (reviewer checks) |

## C. Product KPIs (for VentureForge itself, after deployment)

| KPI | Meaning |
|---|---|
| Analyses completed | Users who finish the form and get a report |
| Form completion rate | Share who reach the result page |
| Average fields left blank | Quality of input (`missing_fields_imputed`) |
| PDF downloads | Report usefulness |
| Return users | Re-analysis after changing numbers |
| User rating (1–5) | Trust and clarity |
| API error rate / response time | Reliability |

## Usage rules
1. Always label dataset KPIs "synthetic".
2. Do not present correlations as causes.
3. Keep the risk score from the ML model only; KPI commentary is separate.
