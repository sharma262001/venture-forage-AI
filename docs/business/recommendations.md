# VentureForge AI — Business Recommendations

> **Draft for Aditya's review (updated with Karuna's insights).** Part 1 = recommendations for the project/product. Part 2 = the logic the report
> uses to recommend actions to a founder. Evidence = associations in the **synthetic dataset**, not proof of cause.
> Advice is general guidance, not financial, legal or investment advice.

## Part 1 — For the VentureForge team

| # | Recommendation | Reason |
|---|---|---|
| 1 | Document how `success_label` was generated | Core of the model; unexplained target is the biggest viva risk |
| 2 | Always say "synthetic" and "risk estimate" in UI, dashboard, PDF | Project rules; avoids over-claiming |
| 3 | Show missing/imputed fields prominently | If many fields are blank the score is mostly "average startup" |
| 4 | Keep rule-based agents honest ("no live research"); add LLM only as optional extra | Credibility; avoids unverified claims |
| 5 | Fill competitor sources before the final report | Project rule on evidence |
| 6 | Test with 5–10 real users (students/mentors) | Validate the personas |
| 7 | Use Karuna's `reports/insight_charts/` and `reports/dashboard_metrics.json` for the dashboard and report; ask Lucky to fill the risk distribution (`reports/add_risk_distribution.py`) |
| 8 | Present the real-data experiment (`real-v1`) as a *secondary validation*, separate from the product score | Different label (acquired vs closed) and different features |

## Part 2 — Recommendation rules for founders (report logic)

| If the input shows… | Dataset context (synthetic) | Suggested recommendation |
|---|---|---|
| Runway under 6 months | success 37.1% (54.5% of startups); 0–3 months 35.1%; 24–60 months 64.5% | Extend runway: cut non-essential burn, delay hires, raise or find revenue; recompute monthly |
| CLV < CAC | 20.2% of startups; success 40.3%; CLV:CAC ≥ 3 → 54.2% | Reduce CAC (cheaper channels), raise CLV (pricing, retention) before scaling spend |
| Retention < 60% or high churn | success 28.6% (retention < 60%) | Fix onboarding and core value before acquisition; review cohorts |
| Low or negative growth | lowest growth quartile ≈ 33% success | Test channels and pricing in small experiments; talk to customers |
| Zero funding | 13% of startups; success 33.3% | Not a failure signal by itself; prioritise revenue and low burn |
| Very large competitor count | highest quartile 41.6% vs ≈ 47% | Narrow to a niche segment; strengthen differentiation |
| Consumer / student-focused model with low revenue | Students 36.0%, Consumers 41.1% | Check monetisation; consider B2B or institutional customers |
| Choosing technology mainly because it is popular (e.g. blockchain, IoT) | Success differences between users and non-users are small (-1.3 to +3.5 points) | Pick technology to serve the customer problem; do not expect the technology flag itself to change outcomes |
| Using a big market size as the main argument | Market size has no relationship with revenue (r = -0.003) | Show customer evidence (retention, CAC, growth) alongside market size; give the source for the size |
| Inconsistent inputs (funding used > funding, retention + churn ≠ 100) | Reviewer rule | Re-check definitions and periods before relying on the analysis |
| Many blank fields | `missing_fields_imputed` | Fill the most important fields: cash, burn, retention, CAC, CLV |

## Wording rules for the report
- Say "is associated with", not "causes".
- Say "in the synthetic dataset", not "in the real world".
- Present recommendations as hypotheses to test.
- Always end with the disclaimer.
