from __future__ import annotations

from agents.schemas import AgentOutput


def review(idea: dict, outputs: list[AgentOutput]) -> AgentOutput:
    contradictions = []
    cash, burn = idea.get("cash_on_hand_usd"), idea.get("burn_rate_usd")
    if cash is not None and cash < 0:
        contradictions.append("Cash on hand is negative.")
    if burn is not None and burn <= 0:
        contradictions.append("Burn rate must be positive to calculate runway.")
    funding_used, funding = idea.get("total_funding_used_usd"), idea.get("total_funding_usd")
    if funding is not None and funding_used is not None and funding_used > funding:
        contradictions.append("Funding used exceeds total funding supplied.")
    retention, churn = idea.get("retention_rate_percentage"), idea.get("churn_rate_percentage")
    if retention is not None and churn is not None and abs(retention + churn - 100) > 10:
        contradictions.append("Retention and churn are far from complementary; verify their definitions and periods.")

    missing = list(dict.fromkeys(item for output in outputs for item in output.missing_information))
    return AgentOutput(
        agent="reviewer",
        summary="Reviewed completeness and consistency of submitted inputs and agent outputs.",
        findings=contradictions or ["No contradictions detected among the checked fields."],
        recommendations=[
            "Resolve flagged contradictions before relying on the analysis.",
            "Add sources and measurement periods for claims that require external verification.",
        ],
        missing_information=missing,
        warnings=["Automated consistency checks are limited and do not validate external facts."],
    )
