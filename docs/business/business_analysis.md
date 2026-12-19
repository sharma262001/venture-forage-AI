# VentureForge AI — Business Analysis

> **Draft for Aditya's review.** Data basis: the synthetic VentureForge dataset (10,000 startups, frozen v1).
> "Success" below means the synthetic `success_label`, **not** real startup outcomes. General business reasoning is
> marked as such; no market-size or competitor claims are made without a source.

> **Insights source:** Karuna's `docs/insights/key_findings.md` and `data_insights.md`, charts in `reports/insight_charts/`, numbers in `reports/dashboard_metrics.json` (all from `notebooks/02_insights.ipynb`, synthetic dataset v1).

## 1. Part A — VentureForge AI as a product

| Item | Analysis |
|---|---|
| **Problem being solved** | Early founders and students evaluate a startup idea with scattered advice and gut feeling. They rarely see, in one place, their financial position (runway, burn), customer economics (CAC, CLV, retention), and which factors raise or lower risk. |
| **Solution** | A platform that takes an idea plus basic numbers and returns: (1) rule-based structured advice from 5 specialist agents + a reviewer, (2) an ML **risk estimate** (Low / Medium / High) with the factors behind it (SHAP), (3) a dashboard and a PDF report. |
| **Value proposition** | One structured, explainable first-pass review that also tells the user what information is missing and what looks inconsistent. It is a *screening aid*, not a prediction of success. |
| **Target customers** | First-time founders, student/hackathon teams, incubator or college mentors, early-stage teams preparing a pitch (see `customer_analysis.md`). |
| **Business model (hypothetical)** | Academic project today (free). If commercialised: freemium for individuals, B2B2C licence for incubators/colleges. |
| **Revenue model (hypothetical)** | Free basic analysis; paid PDF reports / saved history / team workspaces; institutional licence for incubators. Not validated. |
| **Pricing approach** | Not set. Would need willingness-to-pay interviews first. Do not quote prices in the report. |
| **Market opportunity** | Not quantified. Any market-size number must come with a source and date (TAM/SAM/SOM). Leave blank until sourced. |
| **Competition** | See `competitor_analysis.md` (sources still to be filled). |
| **Growth opportunity** | Real-data model (`real-v1`), LLM-assisted agents, more input fields, institution dashboards. All optional and future. |

## 2. Part B — what the platform analyses in a user's startup

The system looks at the same dimensions below. The table shows what the **synthetic dataset** says
(success rate per group; overall = 45.5%). Use these as *context*, never as a promise.

### Business model (n = 10,000)
| Business model | Startups | Success rate | Median revenue |
|---|---:|---:|---:|
| Licensing | 1,010 | 55.7% | $2.63M |
| B2B | 2,095 | 50.9% | $1.85M |
| Subscription | 1,917 | 48.5% | $548K |
| Marketplace | 656 | 43.0% | $396K |
| Freemium | 930 | 41.0% | $152K |
| B2B2C | 1,207 | 40.5% | $503K |
| Transaction-based | 1,134 | 39.0% | $275K |
| B2C | 1,051 | 37.8% | $228K |

### Industry
| Industry | Startups | Success rate |
|---|---:|---:|
| SaaS | 1,822 | 48.1% |
| FinTech | 1,595 | 47.9% |
| EdTech | 922 | 46.9% |
| Technology | 2,014 | 46.7% |
| CleanTech | 586 | 44.9% |
| HealthTech | 1,320 | 43.6% |
| E-commerce | 1,260 | 40.2% |
| AgriTech | 481 | 39.5% |

### Funding stage
Success rises with stage: Pre-Seed 36.0% → Seed 39.4% → Series A 46.5% → Series B 54.3% → Series C 56.5% → Growth 66.3% → Late Stage 75.3% (Pre-IPO 65.5%, only 119 startups).
Pre-Seed and Seed together are 55% of the dataset.

### Competition
Success by competition level: Low 46.5%, Medium 45.4%, High 42.0%. The effect is small.

### Customer growth by industry (median monthly customer growth)
SaaS 6.04%, Technology 5.75%, CleanTech 5.69%, FinTech 5.60%, E-commerce 5.58%, HealthTech 5.18%, AgriTech 4.79%, EdTech 4.45%.
SaaS is highest and EdTech lowest. *Chart: `01_industry_success_and_growth.png`.*

### Market
* Market size shows **no relationship with revenue** (correlation -0.003). A large market on its own is not evidence of a strong startup.
* Competition level: Low 46.5%, Medium 45.4%, High 42.0%. The startups with the most competitors (top quartile) have 41.6% success versus 45.8%–47.5% for the rest.
* *Chart: `06_market_and_competition.png`.*

### Technology adoption
Adoption: cloud 68.9%, analytics 58.1%, API 56.7%, AI 49.1%, mobile 44.1%, ML 36.0%, IoT 21.4%, blockchain 12.5%.
Success differences between startups that use a technology and those that do not are small (-1.3 to +3.5 points), so technology choice is a weak signal here. *Charts: `07_…`, `08_…`.*

## 3. Reading these numbers correctly
- They are **associations in synthetic data**, not causes (e.g. B2B is not "better"; it is higher in this dataset).
- The label definition is undocumented, so differences between groups may reflect how the data was generated.
- Differences of 1–3 points (e.g. SaaS vs Technology, or any technology flag) are within noise; focus on the big gaps (funding stage, business model, target customer, runway, retention).
