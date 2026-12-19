from __future__ import annotations

from agents.schemas import AgentOutput, user_evidence


def analyze(idea: dict) -> AgentOutput:
    competitors = idea.get("competitors")
    market_size = idea.get("market_size_usd")
    evidence = []
    findings = []
    if market_size is not None:
        findings.append(f"User-estimated market size: {market_size} USD.")
        evidence.append(user_evidence("market_size_usd", market_size))
    if competitors:
        findings.append(f"Competitors supplied by user: {', '.join(map(str, competitors))}.")
        evidence.append(user_evidence("competitors", competitors))
    missing = []
    if market_size is None:
        missing.append("Market size with a source and definition (TAM/SAM/SOM).")
    if not competitors:
        missing.append("Named competitors or a documented competitor search.")
    return AgentOutput(
        agent="market",
        summary="Market review uses only user-supplied information; no live market research was performed.",
        findings=findings,
        recommendations=[
            "Document market size methodology and source date; separate TAM, SAM, and SOM.",
            "Compare alternatives on customer segment, pricing, and differentiation using cited evidence.",
        ],
        evidence=evidence,
        missing_information=missing,
        warnings=["Do not present unverified competitor or market claims as sourced research."],
    )
