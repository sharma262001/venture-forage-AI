from __future__ import annotations

from agents.schemas import AgentOutput, user_evidence


def analyze(idea: dict) -> AgentOutput:
    evidence = []
    findings = []
    missing = []
    cash = idea.get("cash_on_hand_usd")
    burn = idea.get("burn_rate_usd")
    funding = idea.get("total_funding_usd")
    revenue = idea.get("annual_revenue_usd")
    cac = idea.get("customer_acquisition_cost_usd")
    clv = idea.get("customer_lifetime_value_usd")
    for key in ("cash_on_hand_usd", "burn_rate_usd", "total_funding_usd", "annual_revenue_usd",
                "customer_acquisition_cost_usd", "customer_lifetime_value_usd"):
        if idea.get(key) is not None:
            evidence.append(user_evidence(key, idea[key]))
    if cash is not None and burn is not None:
        if burn <= 0:
            findings.append("Runway was not computed because monthly burn must be positive.")
        else:
            months = cash / burn
            findings.append(f"Estimated runway from supplied cash and burn: {months:.1f} months.")
    else:
        missing.append("Cash on hand and monthly burn rate for runway estimate.")
    if cac is not None and clv is not None and cac > 0:
        ratio = clv / cac
        findings.append(f"Supplied CLV:CAC ratio: {ratio:.2f}:1.")
        if ratio < 1:
            findings.append("Supplied CLV is below CAC; acquisition economics need investigation.")
    else:
        missing.append("Customer acquisition cost and lifetime value.")
    if funding is not None and revenue is not None:
        findings.append(f"Supplied annual revenue/funding values: {revenue} / {funding} USD.")
    return AgentOutput(
        agent="finance",
        summary="Financial review computes only basic ratios from explicitly supplied values.",
        findings=findings,
        recommendations=[
            "Track monthly burn, cash balance, runway, gross margin, and revenue in a consistent period.",
            "Validate unit economics by cohort before increasing acquisition spend.",
        ],
        evidence=evidence,
        missing_information=missing,
        warnings=["Computed runway and unit economics are estimates from user-provided figures."],
    )
