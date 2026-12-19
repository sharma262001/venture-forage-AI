# Business & Data Insights (Karuna)

> **Synthetic dataset** (`venture_forge_dataset_10k_FINAL.csv`, frozen v1, 10,000 startups). `success_label` is used as supplied; its generation rule is undocumented. Every finding is an **association, not a cause**, and says nothing about real startups.
> Generated from `reports/dashboard_metrics.json` by `notebooks/02_insights.ipynb`.

## 1. Industry
| Industry | Startups | Success rate | Median customer growth |
|---|---|---|---|
| SaaS | 1,822 | 48.1% | 6.04% |
| FinTech | 1,595 | 47.9% | 5.60% |
| EdTech | 922 | 46.9% | 4.45% |
| Technology | 2,014 | 46.7% | 5.75% |
| CleanTech | 586 | 44.9% | 5.69% |
| HealthTech | 1,320 | 43.6% | 5.18% |
| E-commerce | 1,260 | 40.2% | 5.58% |
| AgriTech | 481 | 39.5% | 4.79% |

SaaS, FinTech, EdTech and Technology sit just above the 45.5% average; E-commerce and AgriTech sit below. The whole spread is 8.6 points, so industry alone is a weak separator. *Chart: `01_industry_success_and_growth.png`.*

## 2. Funding stage
| Stage | Startups | Success rate | Median revenue | Median monthly burn |
|---|---|---|---|---|
| Pre-Seed | 2,967 | 36.0% | $87K | $29K |
| Seed | 2,535 | 39.4% | $310K | $66K |
| Series A | 1,662 | 46.5% | $827K | $107K |
| Series B | 1,139 | 54.3% | $2.01M | $150K |
| Series C | 703 | 56.5% | $4.50M | $196K |
| Growth | 478 | 66.3% | $11.62M | $245K |
| Late Stage | 397 | 75.3% | $19.26M | $322K |
| Pre-IPO | 119 | 65.5% | $51.71M | $373K |

Success, revenue and burn all rise with stage. Pre-Seed and Seed are 55% of the dataset. Pre-IPO has only 119 startups. *Chart: `02_funding_stage_success_and_revenue.png`.*

## 3. Revenue, funding, age and team size
* Funding vs revenue: r = 0.233. Funding vs team size: r = 0.422.
* Success rate by quartile (lowest → highest):

| Metric | Q1 lowest | Q2 | Q3 | Q4 highest |
|---|---|---|---|---|
| Startup age | 35.3% | 42.4% | 46.9% | 62.7% |
| Team size | 36.1% | 39.3% | 49.4% | 59.3% |
| Total funding | 35.0% | 39.2% | 46.0% | 61.8% |
| Annual revenue | 31.8% | 41.5% | 47.2% | 61.4% |

*Chart: `03_funding_revenue_age_team.png`.*

## 4. Business model and target customer
| Business model | Startups | Success rate |
|---|---|---|
| Licensing | 1,010 | 55.7% |
| B2B | 2,095 | 50.9% |
| Subscription | 1,917 | 48.5% |
| Marketplace | 656 | 43.0% |
| Freemium | 930 | 41.0% |
| B2B2C | 1,207 | 40.5% |
| Transaction-based | 1,134 | 39.0% |
| B2C | 1,051 | 37.8% |

| Target customer | Startups | Success rate |
|---|---|---|
| Healthcare Providers | 262 | 56.1% |
| Educational Institutions | 266 | 54.1% |
| Enterprises | 1,667 | 48.6% |
| Financial Institutions | 1,107 | 48.5% |
| Professionals | 1,569 | 47.6% |
| SMEs | 2,002 | 45.6% |
| Developers | 312 | 41.3% |
| Consumers | 2,159 | 41.1% |
| Students | 656 | 36.0% |

*Chart: `04_business_model_and_target_customer.png`.*

## 5. Customers (MAU, CAC, CLV, retention, churn, growth)
Medians: CAC $133, CLV $228, CLV:CAC 1.69, MAU 5,647; means: retention 74.5%, churn 25.5%, customer growth 5.6%.

| Success rate by quartile | Q1 lowest | Q2 | Q3 | Q4 highest |
|---|---|---|---|---|
| Retention | 33.5% | 40.8% | 48.3% | 59.4% |
| Churn | 58.4% | 48.5% | 40.8% | 34.2% |
| Customer growth | 33.0% | 41.7% | 49.1% | 58.2% |

| CLV : CAC | Success rate |
|---|---|
| < 1 | 40.3% |
| 1 - 2 | 43.2% |
| 2 - 3 | 48.0% |
| >= 3 | 54.2% |

**Questions answered**
* *Which industries have high customer growth?* SaaS (6.04%) and Technology (5.75%); lowest EdTech (4.45%).
* *CAC vs CLV?* Strong positive link (r = 0.768); 20.2% of startups have CLV < CAC and only 17.0% reach 3x.
* *High-retention patterns?* Startups with retention >= 80% (27.9% of the dataset, success 58.8% vs 40.3%) also show, in medians, (medians) longer runway, higher gross margin, larger teams and older age — see the table in the notebook (section 6).
* *Churn vs other metrics?* Churn is almost the mirror of retention (r = -0.93); lower churn goes with higher success.

*Chart: `05_customer_retention_churn_unit_economics.png`.*

## 6. Market and competition
* Market size vs revenue: r = -0.003 (no relationship).
* Competition level: Low 46.5%, Medium 45.4%, High 42.0%.
* Success by competitor-count quartile: Q1 lowest 46.9%, Q2 47.5%, Q3 45.8%, Q4 highest 41.6%.
* Success by market-growth quartile: Q1 lowest 42.8%, Q2 44.0%, Q3 47.5%, Q4 highest 47.7%.

*Chart: `06_market_and_competition.png`.*

## 7. Technology adoption
| Technology | Adoption | Success using | Success not using | Difference (pts) |
|---|---|---|---|---|
| cloud | 68.9% | 46.6% | 43.1% | +3.5 |
| analytics | 58.1% | 46.4% | 44.3% | +2.1 |
| api | 56.7% | 46.3% | 44.5% | +1.8 |
| ai | 49.1% | 46.5% | 44.5% | +2.0 |
| mobile | 44.1% | 45.3% | 45.6% | -0.3 |
| ml | 36.0% | 47.2% | 44.5% | +2.7 |
| iot | 21.4% | 44.5% | 45.8% | -1.3 |
| blockchain | 12.5% | 47.7% | 45.2% | +2.5 |

Differences are small (at most about 3.5 points) and mixed in direction. *Charts: `07_technology_adoption_and_success.png`, `08_technology_by_industry_heatmap.png`.*

## 8. Financial insights
| Runway (months) | Share of startups | Success rate |
|---|---|---|
| 0-3 | 39.7% | 35.1% |
| 3-6 | 14.8% | 42.7% |
| 6-12 | 13.6% | 46.4% |
| 12-24 | 10.6% | 49.2% |
| 24-60 | 21.3% | 64.5% |

Zero-funding startups: 13.0% of the dataset, success 33.3%. Median runway is only 4.83 months, and 1,115 startups are capped at 60 months. *Chart: `09_runway_and_burn.png`.*

## 9. What goes with success (correlation)
Strongest correlations with `success_label`: runway_months +0.22, monthly_growth_rate +0.21, startup_age_years +0.21, retention_rate_percentage +0.21, customer_growth_rate +0.20, churn_rate_percentage -0.19. All are weak to moderate. *Chart: `10_correlation_with_success.png`.*

## 10. Limits
Synthetic data; undocumented label; associations only; `startup_status` is for insights, never ML features; money columns are skewed, so use medians.
