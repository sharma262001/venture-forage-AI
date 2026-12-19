from __future__ import annotations

from agents.schemas import AgentOutput, user_evidence


def analyze(idea: dict) -> AgentOutput:
    stack = idea.get("technology_stack")
    stage = idea.get("funding_stage")
    evidence = [user_evidence(key, idea[key]) for key in ("technology_stack", "funding_stage")
                if idea.get(key) is not None]
    return AgentOutput(
        agent="technology",
        summary="Technology review is based only on the supplied stack and stage.",
        findings=[f"User-supplied technology stack: {stack}"] if stack else [],
        recommendations=[
            "Validate a small end-to-end prototype with the intended users before committing to a large architecture.",
            "Define security, privacy, reliability, and data-retention requirements before production deployment.",
        ],
        evidence=evidence,
        missing_information=[
            label for value, label in [
                (stack, "Current/proposed technology stack"),
                (idea.get("technical_risks"), "Known technical constraints and integration risks"),
            ] if not value
        ],
        warnings=["No codebase, architecture, or security testing was provided for this review."],
    )
