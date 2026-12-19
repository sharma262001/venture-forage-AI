# VentureForge AI — Product / Report Requirements

> **Draft for Aditya's review.** Defines what the user enters, what the report and dashboard must show, and the
> required disclaimers. It matches the current code: ML risk (`predict_risk`, `explain_record`) and rule-based
> agents (`analyze_startup`).

## 1. What information the user must provide

### Required (minimum to run)
| Field | Used by |
|---|---|
| Startup idea / problem (text) | Strategy agent |
| Target customer | Strategy, Marketing agents; ML |
| Industry | ML, Market agent |
| Funding stage | ML, Technology agent |

### Strongly recommended (numbers; blanks are imputed and reported)
`total_funding_usd`, `cash_on_hand_usd`, `burn_rate_usd`, `annual_revenue_usd`, `team_size`, `retention_rate_percentage`,
`churn_rate_percentage`, `customer_acquisition_cost_usd`, `customer_lifetime_value_usd`, `monthly_growth_rate`.

### Optional
`value_proposition`, `business_model`, `acquisition_channel`, `competitors` (list), `market_size_usd` (with source),
`technology_stack`, `technical_risks`, and the remaining model fields (country, sub-industry, technology flags, patents, investors…).

### Input rules
- Validate ranges (e.g. retention 0–100, burn > 0, funding used ≤ total funding).
- Show a plain-language error per field.
- Tell the user clearly which fields were left blank and will be imputed.

## 2. Final report sections (PDF), in order

| # | Section | Content source |
|---|---|---|
| 1 | Startup overview | User input |
| 2 | Strategy | Strategy agent |
| 3 | Market | Market agent (user-supplied info only; sources flagged) |
| 4 | Finance | Finance agent (runway, CLV:CAC) |
| 5 | Marketing | Marketing agent |
| 6 | Technology | Technology agent |
| 7 | **ML Risk Assessment** | Risk level, risk probability, model version, data used (synthetic) |
| 8 | **SHAP explanation** | Top factors increasing / decreasing risk |
| 9 | Business + data insights | Dataset context from Karuna's `key_findings.md` and `reports/insight_charts/` (labelled synthetic) |
| 10 | Review: missing information and contradictions | Reviewer agent |
| 11 | Recommendations | From `recommendations.md` rules + agent recommendations |
| 12 | Limitations and disclaimer | Fixed text |

## 3. Dashboard requirements

### 3.1 Two parts
* **Dataset overview** (the same for every user): reads `reports/dashboard_metrics.json`; every card/chart is labelled **"Synthetic dataset"**.
* **Your startup** (changes per user): comes from the backend `/api/analyze` result (ML risk + agents).

### 3.2 Blocks

| Block | Content | Data source |
|---|---|---|
| Risk card | Risk level (Low / Medium / High), probability, model version, "risk estimate — not a guarantee" | `ml_risk_assessment` |
| Risk bands | Risk = 1 − predicted success probability. Low < 1/3, Medium 1/3–2/3, High > 2/3 (product display bands, not calibrated) | model |
| SHAP chart | Top 5 factors, direction and size | `ml_explanation` |
| Agent cards | One per agent: summary, findings, recommendations, evidence, missing information, warnings | `agents.*` |
| Review panel | Contradictions and missing-information list | `review` |
| Input quality | List of imputed fields | `missing_fields_imputed` |
| KPI cards | Total startups, average funding / revenue / burn / MAU / growth / retention / churn (+ medians) | `kpis.*` |
| Distribution charts | Industry, funding stage (and country, business model, target customer) | `distributions.*` |
| Success-rate charts | By industry, stage, business model, target customer, competition level | `group_stats.*` |
| Customer, market, technology, runway charts | Retention / churn quartiles, CLV:CAC, competition, technology adoption, runway buckets | `customer.*`, `market.*`, `technology.*`, `financial.*` |
| "Your startup vs dataset median" | Compare the user's numbers with the dataset medians | `benchmarks_median.*` |
| Dataset risk distribution | Share Low / Medium / High across the dataset (labelled with the model version) | `distributions.risk` (filled by Lucky) |
| Filters | Industry, funding stage, country, business model | dataset overview charts |
| History (optional) | Past analyses | database |
| Static chart images (for report/PDF) | `reports/insight_charts/01…10_*.png` | files |

### 3.3 Data contract for the frontend
`dashboard_metrics.json` top-level keys: `metadata`, `kpis`, `distributions`, `group_stats`, `customer`, `market`, `technology`, `financial`, `size_and_age`, `correlation_with_success`, `benchmarks_median`.
`distributions.risk` is `null` until Lucky runs `reports/add_risk_distribution.py`; the frontend must handle `null` (hide the card or show "not available").

## 4. Format for the founder
- Plain language, short sentences, no jargon without explanation.
- One-page summary first (risk, top 3 factors, top 3 actions), details after.
- Same content in dashboard and PDF.
- Date, model version and dataset type on every page.

## 5. Mandatory disclaimers (on dashboard and PDF)
1. The model was trained on a **synthetic** dataset and is **not** evidence about real startups.
2. The output is a **risk estimate**, not a guarantee or prediction of success or failure.
3. Agents are **rule-based**; no live market research was performed.
4. User-supplied claims were **not independently verified**.
5. Not financial, legal or investment advice.
6. SHAP shows contributions to the model's output, **not causes**.

## 6. Non-functional requirements
Fast response (a few seconds), mobile-friendly UI, no storing of sensitive data beyond the saved analysis, clear error messages,
works when optional fields are blank, deployed with environment variables for secrets.
