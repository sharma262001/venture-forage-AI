from __future__ import annotations

from agents.schemas import AgentOutput, user_evidence


def analyze(idea: dict) -> AgentOutput:
    segment = idea.get("target_customer")
    channel = idea.get("acquisition_channel")
    evidence = [user_evidence(key, idea[key]) for key in ("target_customer", "acquisition_channel")
                if idea.get(key) is not None]
    missing = []
    if not segment:
        missing.append("Primary customer segment and buyer.")
    if not channel:
        missing.append("Acquisition channel and measured conversion baseline.")
    return AgentOutput(
        agent="marketing",
        summary=f"Marketing review for {segment or 'an unspecified segment'}.",
        findings=[f"Proposed acquisition channel: {channel}"] if channel else [],
        recommendations=[
            "Test two or three acquisition channels with a defined budget and stop criteria.",
            "Measure activation, conversion, CAC, retention, and payback by customer cohort.",
        ],
        evidence=evidence,
        missing_information=missing,
        warnings=["No channel effectiveness or market demand has been independently verified."],
    )
