# VentureForge AI — Business Strategy

> **Draft for Aditya's review.** This is a *hypothetical commercialisation plan* for an academic project.
> Nothing here is validated with real customers. Mark it as "proposed" in the report.

## 1. Go-to-market considerations

| Phase | Goal | Actions |
|---|---|---|
| **0. Academic delivery** (now) | Working, deployed demo | Finish backend, dashboard, PDF; publish README, architecture, limitations |
| **1. Pilot** | Learn from 10–20 real users | Offer free use to student teams and one incubator batch; collect feedback on clarity and trust |
| **2. Improve** | Fix what pilots found | Shorter form, better explanations, more input fields, optional LLM-assisted agent text |
| **3. Extend** (optional) | Broader use | Institutional accounts, saved history, real-data validation |

## 2. Revenue strategy (options, not commitments)
1. **Freemium:** free basic analysis; paid detailed PDF, saved history, comparison of multiple ideas.
2. **Institutional licence:** colleges/incubators pay per cohort for a screening dashboard.
3. **Service add-on:** mentor review of the generated report.

Validate willingness to pay before choosing; do not publish prices.

## 3. Growth strategy
- Word of mouth through incubators, E-Cells, hackathons.
- Case-study style demos using fictional startups (never real companies without permission).
- Content: short explainers on runway, CAC/CLV, retention using the platform's charts.

## 4. Market-entry considerations
- Start with **students and first-time founders** (low barrier, easy access) rather than investors.
- Be explicit that it is a screening aid: this avoids over-promising and legal/ethical risk.
- Regional focus can follow the pilot (the dataset covers 11 countries, with India the second largest at 1,794 startups).

## 5. Business risks

| Risk | Why it matters | Mitigation |
|---|---|---|
| Model trained on **synthetic** data | Scores may not reflect real startups | Label clearly; validate on real data; present as risk estimate only |
| Label definition undocumented | Hard to defend the target | Document before final submission |
| Users over-trust the score | Bad decisions | Disclaimers on every page and PDF; show uncertainty and missing inputs |
| Garbage-in, garbage-out | Users guess numbers | Validation, `missing_fields_imputed`, reviewer contradictions |
| Rule-based agents feel generic | Low perceived value | Tie advice to the user's own numbers; optional LLM later |
| Data/privacy | Users enter business details | Store minimal data; no sharing; delete on request |
| Free-tier/API limits (if LLM added) | Demo failures | Keep rule-based fallback |

## 6. Business opportunities
- Real-data validation (acquired vs closed) already explored as an experiment (`real-v1`).
- Industry/business-model benchmarks from richer data.
- Institution-level dashboards for incubators.
- Multi-language support (many early founders prefer regional languages).

## 7. Strategic considerations
- Credibility comes from honesty (synthetic labelled, limits stated), not from claiming accuracy.
- Keep ML risk separate from agent advice: the score comes only from the trained model.
- Every real-world claim in reports needs a source.
