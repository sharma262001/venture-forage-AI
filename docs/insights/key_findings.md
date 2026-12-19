# Key Findings — Data Insights (Karuna)

> **Synthetic dataset** (`venture_forge_dataset_10k_FINAL.csv`, frozen v1, 10,000 startups). `success_label` is used as supplied; its generation rule is undocumented. Every finding is an **association, not a cause**, and says nothing about real startups.
> Generated from `reports/dashboard_metrics.json` by `notebooks/02_insights.ipynb`.

Overall success rate in the dataset: **45.5%** (10,000 startups).

| # | Finding | Evidence (synthetic data) |
|---|---|---|
| 1 | **Funding stage is the clearest pattern.** Success rises steadily with stage. | Pre-Seed 36.0% → Seed 39.4% → Series A 46.5% → Series B 54.3% → Series C 56.5% → Growth 66.3% → Late Stage 75.3%. Pre-IPO 65.5% (only 119 startups) |
| 2 | **Business model matters.** Licensing and B2B lead; consumer-style models trail. | Licensing 55.7%, B2B 50.9% vs B2C 37.8%, Transaction-based 39.0%. Median revenue: Licensing $2.63M vs B2C $228K |
| 3 | **Target customer.** Institutional customers do better than students and consumers. | Healthcare Providers 56.1% and Educational Institutions 54.1% (small groups: 262 and 266 startups) vs Consumers 41.1%, Students 36.0% |
| 4 | **Industry differences are small.** | SaaS 48.1% to AgriTech 39.5% (spread of 8.6 points). SaaS also has the highest median customer growth (6.04%), EdTech the lowest (4.45%) |
| 5 | **Retention and churn go with success.** | Retention >= 80% (27.9% of startups): success 58.8% vs 40.3% for the rest (quartiles 33.5% → 59.4%). Lowest-churn quartile 58.4% vs highest-churn 34.2%. Retention and churn are almost the same signal (r = -0.93) |
| 6 | **Unit economics.** Higher CLV:CAC goes with higher success. | CLV:CAC >= 3: 54.2% vs < 1: 40.3%. 20.2% of startups have CLV below CAC; median CLV:CAC is only 1.69. CAC and CLV move together (r = 0.768) |
| 7 | **Runway is the strongest single signal, and most startups have little.** | 39.7% of startups have 0-3 months runway (success 35.1%); 24-60 months: 64.5%. Runway has the highest correlation with success (r = 0.223). 1,115 values are capped at 60 months |
| 8 | **Bigger and older goes with success, modestly.** | Success by funding quartile 35.0% → 61.8%; by team size 36.1% → 59.3%; by age 35.3% → 62.7%. Funding vs revenue r = 0.233; funding vs team size r = 0.422 |
| 9 | **Market size does not explain revenue; competition has a small effect.** | Market size vs revenue r = -0.003. Competition level: Low 46.5%, Medium 45.4%, High 42.0%. Highest competitor-count quartile 41.6% vs 45.8%-47.5% for the others |
| 10 | **Technology choice is a weak signal.** | Adoption: cloud 68.9%, analytics 58.1%, API 56.7%, AI 49.1%, mobile 44.1%, ML 36.0%, IoT 21.4%, blockchain 12.5%. Success difference (using vs not): cloud +3.5, ML +2.7, blockchain +2.5, mobile -0.3, IoT -1.3 points |
| 11 | **Zero funding.** | 13.0% of startups have no funding; their success rate is 33.3% |

## Cautions to state with these findings
1. **Synthetic data.** Patterns reflect how the data was generated.
2. **`success_label` is undocumented.** 556 rows conflict with `startup_status` (241 Closed labelled 1; 315 Acquired labelled 0).
3. **No single feature is strong.** The largest correlation with success is 0.223 (runway_months); models will be modest.
4. **Small groups** (Pre-IPO, Healthcare Providers, Educational Institutions) need caution.
5. **Associations, not causes.** Say "goes with", never "causes".
