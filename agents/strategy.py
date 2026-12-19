from __future__ import annotations

from agents.schemas import AgentOutput, user_evidence


def analyze(idea: dict) -> AgentOutput:
    model = idea.get("business_model")
    customer = idea.get("target_customer")
    problem = idea.get("problem")
    missing = [label for key, label in [
        ("problem", "Problem being solved"),
        ("target_customer", "Target customer"),
        ("value_proposition", "Value proposition"),
        ("business_model", "Business/revenue model"),
    ] if not idea.get(key)]
    findings = []
    evidence = []
    for key in ("problem", "target_customer", "value_proposition", "business_model"):
        if idea.get(key):
            findings.append(f"{key.replace('_', ' ').capitalize()}: {idea[key]}")
            evidence.append(user_evidence(key, idea[key]))
    recommendations = [
        "Validate the problem and willingness to pay with interviews and a measurable pilot.",
        "Choose one initial customer segment and define a focused value proposition.",
    ]
    if model:
        recommendations.append(f"Test the {model} model with a small cohort before scaling.")
    return AgentOutput(
        agent="strategy",
        summary=f"Strategy review based on provided inputs for {customer or 'an unspecified customer segment'}"
        + (f" facing {problem}" if problem else "."),
        findings=findings,
        recommendations=recommendations,
        evidence=evidence,
        missing_information=missing,
        warnings=["Recommendations are hypotheses, not validated business outcomes."],
    )
