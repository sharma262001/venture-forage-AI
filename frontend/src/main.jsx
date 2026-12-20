import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";

const fieldSections = [
  {
    title: "Startup",
    fields: [
      ["problem", "Startup problem", "text", "e.g. Slow invoice collection"],
      ["target_customer", "Target customer", "text", "e.g. Indian SMEs"],
      ["industry", "Industry", "text", "e.g. FinTech"],
      ["market", "Market", "text", "e.g. SaaS"],
      ["category", "Primary category", "text", "e.g. Payments"],
      ["value_proposition", "Value proposition", "text", "Why customers should choose you"],
      ["business_model", "Business model", "text", "B2B, subscription, marketplace..."],
      ["acquisition_channel", "Acquisition channel", "text", "Sales, content, partnerships..."],
      ["founded_year", "Company founded year", "number", "2022"],
    ],
  },
  {
    title: "Market",
    fields: [
      ["country_code", "Country code", "text", "USA"],
      ["state_code", "State / region", "text", "CA"],
      ["funding_stage", "Funding stage", "text", "Seed"],
      ["market_size_usd", "Estimated market size (USD)", "number", "100000000"],
      ["competitors", "Competitors", "text", "Comma-separated names"],
      ["months_to_first_funding", "Months from founding to first funding", "number", "8"],
    ],
  },
  {
    title: "Finance",
    fields: [
      ["seed", "Seed funding (USD)", "number", "100000"],
      ["angel", "Angel funding (USD)", "number", "50000"],
      ["venture", "Venture funding (USD)", "number", "500000"],
      ["grant", "Grant funding (USD)", "number", "0"],
      ["convertible_note", "Convertible notes (USD)", "number", "0"],
      ["equity_crowdfunding", "Equity crowdfunding (USD)", "number", "0"],
      ["cash_on_hand_usd", "Cash on hand", "number", "250000"],
      ["burn_rate_usd", "Monthly burn", "number", "50000"],
      ["total_funding_usd", "Total funding", "number", "500000"],
      ["total_funding_used_usd", "Funding used", "number", "200000"],
      ["annual_revenue_usd", "Annual revenue", "number", "300000"],
    ],
  },
  {
    title: "Growth",
    fields: [
      ["team_size", "Team size", "number", "8"],
      ["customer_acquisition_cost_usd", "CAC", "number", "120"],
      ["customer_lifetime_value_usd", "CLV", "number", "600"],
      ["retention_rate_percentage", "Retention (%)", "number", "75"],
      ["churn_rate_percentage", "Churn (%)", "number", "25"],
      ["monthly_growth_rate", "Monthly growth (%)", "number", "8"],
    ],
  },
];

const emptyForm = Object.fromEntries(fieldSections.flatMap((section) => section.fields.map(([key]) => [key, ""])));

function formatMoney(value) {
  if (!Number.isFinite(Number(value))) return "—";
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(Number(value));
}

function formatNumber(value) {
  if (!Number.isFinite(Number(value))) return "—";
  return new Intl.NumberFormat("en-US", { maximumFractionDigits: 2 }).format(Number(value));
}

function App() {
  const [form, setForm] = useState(emptyForm);
  const [result, setResult] = useState(null);
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [active, setActive] = useState("analyze");
  const [health, setHealth] = useState(null);

  useEffect(() => {
    fetch("/api/dashboard").then((response) => response.ok ? response.json() : null).then(setDashboard).catch(() => null);
    fetch("/api/health").then((response) => response.ok ? response.json() : null).then(setHealth).catch(() => setHealth(null));
  }, []);

  const submit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    const payload = {};
    for (const [key, value] of Object.entries(form)) {
      if (value !== "") {
        payload[key] = key === "competitors" ? value.split(",").map((item) => item.trim()).filter(Boolean) : value;
      }
    }
    ["cash_on_hand_usd", "burn_rate_usd", "total_funding_usd", "total_funding_used_usd", "annual_revenue_usd",
      "team_size", "customer_acquisition_cost_usd", "customer_lifetime_value_usd", "retention_rate_percentage",
      "churn_rate_percentage", "market_size_usd", "monthly_growth_rate", "seed", "angel", "venture", "grant",
      "convertible_note", "equity_crowdfunding", "founded_year", "months_to_first_funding"].forEach((key) => {
      if (payload[key] !== undefined) payload[key] = Number(payload[key]);
    });
    try {
      const response = await fetch("/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(typeof data.detail === "object" ? data.detail.message : data.detail || "Analysis failed");
      setResult(data);
      setActive("report");
    } catch (caught) {
      setError(caught.message);
    } finally {
      setLoading(false);
    }
  };

  const risk = result?.ml_risk_assessment;
  const success = risk ? Number(risk.success_probability) : null;
  const riskText = risk?.risk_level?.toLowerCase() || "medium";

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand"><span className="brand-mark">V</span><span>VentureForge <b>AI</b></span></div>
        <nav>
          <button className={active === "analyze" ? "active" : ""} onClick={() => setActive("analyze")}><span>◫</span> New analysis</button>
          <button className={active === "report" ? "active" : ""} onClick={() => setActive("report")} disabled={!result}><span>◇</span> Founder report</button>
          <button className={active === "dashboard" ? "active" : ""} onClick={() => setActive("dashboard")}><span>▥</span> Market insights</button>
        </nav>
        <div className="side-note"><b>Privacy</b><span>Saved analyses stay on this server. {health?.openai_configured ? "Optional OpenAI report synthesis is enabled; market search is not used." : "No live LLM or market search is used."}</span></div>
      </aside>

      <main>
        <header className="topbar">
          <div><span className="eyebrow">DECISION WORKSPACE</span><h1>{active === "analyze" ? "Build your startup case" : active === "report" ? "Founder report" : "Market insights"}</h1></div>
          <div className={`status ${health ? "is-online" : "is-loading"}`}><span></span> {health ? "API online" : "Checking API…"} · OpenAI {health?.openai_configured ? "configured" : "not configured"}</div>
        </header>

        {active === "analyze" && (
          <form className="workspace" onSubmit={submit}>
            <section className="welcome-card">
              <div className="welcome-copy">
                <span className="welcome-kicker"><i /> FOUNDER DECISION STUDIO</span>
                <h2>Turn your next big idea into a <span>clearer move.</span></h2>
                <p>Build a sharper startup brief with evidence-aware insights across six specialist lenses.</p>
                <div className="welcome-tags"><span>Input-specific</span><span>Historical model</span><span>No invented research</span></div>
              </div>
              <div className="welcome-art" aria-hidden="true">
                <div className="art-orbit orbit-one"></div>
                <div className="art-orbit orbit-two"></div>
                <div className="art-core">V<span>F</span></div>
                <span className="art-chip chip-one">01 / STRATEGY</span>
                <span className="art-chip chip-two">06 LENSES</span>
              </div>
            </section>
            <div className="model-note">
              <span aria-hidden="true">i</span>
              <p><b>What shapes the estimate?</b> The historical model uses market/category, location, founding year and early funding. Idea text and operating metrics inform the advisory sections, not the ML score; similar inputs can still receive the same estimate.</p>
            </div>
            <div className="form-heading">
              <div><span className="eyebrow">STARTUP BRIEF</span><h2>Tell us about the business</h2><p className="form-subtitle">A little more detail helps make the assessment more specific.</p></div>
              <div className="required-note">At least one primary field is required. Add funding and dates for a more specific historical estimate.</div>
            </div>
            {error && <div className="alert">{error}</div>}
            {fieldSections.map((section) => (
              <section className="form-section" key={section.title}>
                <h3>{section.title}</h3>
                <div className="field-grid">
                  {section.fields.map(([key, label, type, placeholder]) => (
                    <label className="field" key={key}>
                      <span>{label}</span>
                      <input type={type} step={type === "number" ? "any" : undefined} value={form[key]}
                        placeholder={placeholder}
                        onChange={(event) => setForm((current) => ({ ...current, [key]: event.target.value }))} />
                    </label>
                  ))}
                </div>
              </section>
            ))}
            <div className="form-actions">
              <button type="button" className="secondary" onClick={() => setForm(emptyForm)}>Clear</button>
              <button type="submit" className="primary" disabled={loading}>{loading ? "Analyzing…" : "Generate report"} <span>→</span></button>
            </div>
          </form>
        )}

        {active === "report" && result && <Report result={result} dashboard={dashboard} />}
        {active === "dashboard" && <Dashboard dashboard={dashboard} />}
      </main>
    </div>
  );
}

function Report({ result, dashboard }) {
  const risk = result.ml_risk_assessment;
  const level = risk?.risk_level || "Medium";
  const agents = result.agents || {};
  const factors = result.ml_explanation?.factors?.slice(0, 5) || [];
  const imputed = risk?.missing_fields_imputed || [];
  const review = result.review;
  const llmReport = result.llm?.status === "available" ? result.llm.report : null;

  return (
    <div className="workspace report">
      <div className="report-banner">
        <div>
          <span className="eyebrow">YOUR STARTUP SNAPSHOT</span>
          <h2>{result.agents?.strategy?.findings?.find((item) => item.startsWith("Problem")) || "Investment readiness brief"}</h2>
          <p>Historical model estimate · Rule-based advisory · Generated {new Date(result.created_at).toLocaleDateString()}</p>
        </div>
        <div className={`risk-ring ${level.toLowerCase()}`}>
          <div><strong>{level}</strong><span>RISK</span></div>
        </div>
      </div>

      <div className="metric-grid">
        <Metric label="Risk probability" value={`${((risk?.risk_probability || 0) * 100).toFixed(1)}%`} />
        <Metric label="Success estimate" value={`${((risk?.success_probability || 0) * 100).toFixed(1)}%`} />
        <Metric label="Missing fields" value={imputed.length} />
        <Metric label="Agent modules" value={Object.keys(agents).length} />
      </div>

      {llmReport ? (
        <section className="panel llm-panel">
          <div className="panel-heading"><h3>AI executive summary</h3><span>{result.llm.provider} · {result.llm.model}</span></div>
          <p className="llm-summary">{llmReport.executive_summary}</p>
          <div className="llm-columns">
            <div>
              <h4>Founder priorities</h4>
              {llmReport.top_priorities?.map((item, index) => <p key={index}>{item}</p>)}
            </div>
            <div>
              <h4>Questions to investigate</h4>
              {llmReport.founder_questions?.map((item, index) => <p key={index}>{item}</p>)}
            </div>
          </div>
        </section>
      ) : (
        <section className="panel llm-panel llm-disabled">
          <b>OpenAI synthesis</b>
          <p>{result.llm?.message || "Not configured."}</p>
        </section>
      )}

      <div className="report-grid">
        <section className="panel">
          <div className="panel-heading"><h3>Key risk factors</h3><span>SHAP contribution</span></div>
          {factors.length ? factors.map((factor, index) => (
            <div className="factor" key={`${factor.feature}-${index}`}>
              <div><span>{factor.feature.replaceAll("_", " ")}</span><b>{factor.direction === "increases_success_estimate" ? "+" : ""}{Number(factor.shap_value).toFixed(3)}</b></div>
              <div className="factor-track"><i className={factor.direction === "increases_success_estimate" ? "positive" : "negative"} style={{ width: `${Math.min(100, Math.abs(factor.shap_value) * 100)}%` }} /></div>
            </div>
          )) : <Empty message="SHAP data is unavailable without the raw background dataset." />}
        </section>

        <section className="panel">
          <div className="panel-heading"><h3>Priority actions</h3><span>Next 30 days</span></div>
          {Object.values(agents).flatMap((agent) => agent.recommendations || []).slice(0, 5).map((item, index) => (
            <div className="action" key={index}><span>{String(index + 1).padStart(2, "0")}</span><p>{item}</p></div>
          ))}
        </section>
      </div>

      <section className="panel">
        <div className="panel-heading"><h3>Specialist analysis</h3><span>Rule-based</span></div>
        <div className="agent-grid">
          {Object.entries(agents).filter(([name]) => name !== "reviewer").map(([name, agent]) => (
            <article className="agent-card" key={name}>
              <span className="agent-icon">{name[0].toUpperCase()}</span>
              <h4>{name}</h4>
              <p>{agent.summary}</p>
              {agent.findings?.[0] && <div className="finding"><b>Finding</b><span>{agent.findings[0]}</span></div>}
              {agent.missing_information?.length > 0 && <div className="missing">Missing: {agent.missing_information.slice(0, 3).join(", ")}</div>}
            </article>
          ))}
        </div>
      </section>

      <section className="panel review-panel">
        <div><b>Completeness review</b><p>{review?.summary}</p></div>
        <div className="review-copy">{review?.findings?.join(" ")}</div>
      </section>

      {imputed.length > 0 && (
        <section className="panel input-quality">
          <h3>Input quality</h3>
          <p>{imputed.length} fields were blank and were imputed by the model pipeline:</p>
          <div>{imputed.slice(0, 12).map((item) => <span key={item}>{item}</span>)}</div>
        </section>
      )}
      <Disclaimer />
    </div>
  );
}

function Metric({ label, value }) {
  return <article className="metric"><span>{label}</span><strong>{value}</strong></article>;
}

function Empty({ message }) {
  return <div className="empty">{message}</div>;
}

function Dashboard({ dashboard }) {
  if (!dashboard) return <div className="workspace"><Empty message="Dashboard metrics are not available." /></div>;
  const kpis = dashboard.kpis || {};
  const distributions = dashboard.distributions || {};
  const benchmarks = dashboard.benchmarks_median || {};
  const successByIndustry = dashboard.group_stats?.success_rate_pct_by_industry || {};
  return (
    <div className="workspace dashboard">
      <div className="dataset-label">SYNTHETIC DATASET · MODEL COMPARISON CONTEXT</div>
      <div className="metric-grid kpi-grid">
        <Metric label="Startups" value={formatNumber(kpis.total_startups)} />
        <Metric label="Success rate" value={`${formatNumber(kpis.overall_success_rate_pct)}%`} />
        <Metric label="Avg funding" value={formatMoney(kpis.avg_funding_usd)} />
        <Metric label="Avg revenue" value={formatMoney(kpis.avg_revenue_usd)} />
        <Metric label="Median runway" value={`${formatNumber(kpis.median_runway_months)} mo`} />
        <Metric label="Median CAC" value={formatMoney(kpis.median_cac_usd)} />
      </div>

      <div className="report-grid">
        <section className="panel">
          <div className="panel-heading"><h3>Industry distribution</h3><span>Synthetic dataset</span></div>
          <BarList values={distributions.industry} />
        </section>
        <section className="panel">
          <div className="panel-heading"><h3>Success by industry</h3><span>Historical association</span></div>
          <BarList values={successByIndustry} suffix="%" />
        </section>
      </div>

      <div className="report-grid">
        <section className="panel">
          <div className="panel-heading"><h3>Funding stages</h3><span>Synthetic dataset</span></div>
          <BarList values={distributions.funding_stage} />
        </section>
        <section className="panel">
          <div className="panel-heading"><h3>Dataset benchmarks</h3><span>Median values</span></div>
          <div className="benchmark-list">
            {Object.entries(benchmarks).slice(0, 10).map(([key, value]) => (
              <div key={key}><span>{key.replaceAll("_", " ")}</span><b>{key.includes("usd") ? formatMoney(value) : formatNumber(value)}</b></div>
            ))}
          </div>
        </section>
      </div>
      <Disclaimer />
    </div>
  );
}

function BarList({ values = {}, suffix = "" }) {
  const entries = Object.entries(values).slice(0, 8);
  const max = Math.max(...entries.map(([, value]) => Number(value)), 1);
  return (
    <div className="bar-list">
      {entries.map(([label, value]) => (
        <div className="bar-row" key={label}>
          <span>{label}</span>
          <div><i style={{ width: `${(Number(value) / max) * 100}%` }} /></div>
          <b>{formatNumber(value)}{suffix}</b>
        </div>
      ))}
    </div>
  );
}

function Disclaimer() {
  return (
    <section className="disclaimer">
      <b>Important limitations</b>
      <p>The model was trained on historical or synthetic data and is not evidence about real startups. It provides a risk estimate, not a guarantee. Agents are rule-based and do not perform live research. User claims are unverified. Output is not financial, legal, or investment advice. SHAP contributions describe model output, not causes.</p>
    </section>
  );
}

createRoot(document.getElementById("root")).render(<React.StrictMode><App /></React.StrictMode>);
