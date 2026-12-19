# VentureForge AI — Customer Analysis

> **Draft for Aditya's review.** Personas below are **assumptions to validate** with 5–10 short interviews;
> they are not research findings. Dataset figures are from the synthetic dataset.

## 1. Who the platform serves

| Segment | Who | Why they would use it |
|---|---|---|
| **A. First-time founders** | Individuals with an idea, little business training | Want a structured checklist and a sanity check before spending money |
| **B. Student / hackathon teams** | Teams building a project or pitch | Need a fast, explainable evaluation and a PDF to attach to a submission |
| **C. Mentors / incubator staff** | Evaluate many ideas | Want a consistent first-pass screen and a list of missing information |
| **D. Early-stage teams preparing to raise** | Have some revenue/burn numbers | Want to see runway, unit economics and consistency problems before talking to investors |

## 2. Persona sketches (assumed)

**Persona 1 — "Riya", student founder (Segment B).** Goal: submit a credible pitch. Pain points: does not know what numbers matter; unsure if her idea has red flags. Needs: simple form, plain-language output, downloadable report.

**Persona 2 — "Arjun", first-time founder with a small SaaS (Segment A/D).** Goal: decide whether to keep spending. Pain points: unclear runway, mixed signals from advice. Needs: runway and CAC/CLV view, what-to-fix list.

**Persona 3 — "Ms. Rao", incubator mentor (Segment C).** Goal: screen 20 applications consistently. Pain points: inconsistent inputs, missing data. Needs: standard report format, clear flags for missing/contradictory information.

## 3. Customer pain points and needs

| Pain point | What the platform provides |
|---|---|
| "I don't know what I'm missing" | `missing_information` per agent + reviewer summary |
| "Are my numbers consistent?" | Reviewer flags (funding used > funding, retention/churn mismatch, negative cash, burn ≤ 0) |
| "Why is my risk high?" | SHAP risk factors in plain language |
| "How much time do I have?" | Runway from cash ÷ burn |
| "I need something to show others" | Dashboard + PDF report |
| "Can I trust it?" | Clear disclaimers: synthetic data, risk estimate, unverified inputs |

## 4. Customer acquisition approach (hypothetical)
1. Present in college/incubator events with a live demo.
2. Share a public GitHub repo and a short demo video.
3. Offer mentors a free pilot for one batch of applicants; collect feedback.
4. Ask each pilot user for a one-line testimonial and a feedback rating.

## 5. Retention considerations
- Save past analyses so users can re-run after changing numbers and see risk change.
- Show "what changed since last time".
- Keep the form short; every extra mandatory field increases drop-off.
- Be honest about limits; trust is the main retention driver for a risk tool.

## 6. What the dataset says about *startups'* customers (context for the Marketing agent)

> **Insights source:** Karuna's `docs/insights/key_findings.md` and `data_insights.md`, charts in `reports/insight_charts/`, numbers in `reports/dashboard_metrics.json` (all from `notebooks/02_insights.ipynb`, synthetic dataset v1).

Medians in the synthetic data: CAC $133, CLV $228, CLV:CAC 1.69, retention 74.5% (mean), churn 25.5% (mean), customer growth 5.6% per month (mean).

| Customer metric | Finding (synthetic) |
|---|---|
| Retention | Success rises from **33.5%** (lowest quartile) to **59.4%** (highest). Retention ≥ 80% (27.9% of startups): **58.8%**; retention < 60% (6.4%): **28.6%** |
| Churn | Lowest-churn quartile **58.4%** vs highest-churn quartile **34.2%** |
| Customer growth | Lowest quartile **33.0%** → highest **58.2%** |
| CLV : CAC | < 1: **40.3%** · 1–2: **43.2%** · 2–3: **48.0%** · ≥ 3: **54.2%**. 20.2% of startups have CLV below CAC; only 17.0% reach 3× |
| CAC vs CLV | Strong positive link (correlation **0.768**): startups with costly acquisition also have higher customer value, so CLV:CAC matters more than CAC alone |
| Target customer | Healthcare Providers 56.1%, Educational Institutions 54.1%, Enterprises 48.6%, Financial Institutions 48.5%, Professionals 47.6%, SMEs 45.6%, Developers 41.3%, Consumers 41.1%, **Students 36.0%** |
| Customer growth by industry | Highest: SaaS 6.04% · lowest: EdTech 4.45% (median monthly) |

Notes
* Healthcare Providers and Educational Institutions have only 262 and 266 startups; treat with caution.
* Retention and churn are strongly (negatively) correlated (r = -0.93), so they carry largely the same information.
* *Charts: `05_customer_retention_churn_unit_economics.png`, `04_business_model_and_target_customer.png`.*
