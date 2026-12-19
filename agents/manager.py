from __future__ import annotations

from typing import Any

from agents import finance, market, marketing, reviewer, strategy, technology
from agents.schemas import AgentOutput
from ml.explain import explain_record
from ml.preprocess import feature_columns
from ml.risk import predict_risk


def analyze_startup(
    idea: dict[str, Any],
    risk_assessment: dict[str, Any] | None = None,
    *,
    model_artifact: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if not isinstance(idea, dict):
        raise TypeError("idea must be a dictionary")
    if risk_assessment is not None and model_artifact is not None:
        raise ValueError("Provide either risk_assessment or model_artifact, not both")
    outputs = [
        strategy.analyze(idea),
        market.analyze(idea),
        finance.analyze(idea),
        marketing.analyze(idea),
        technology.analyze(idea),
    ]
    outputs.append(reviewer.review(idea, outputs))
    result = {
        "workflow": ["manager", "strategy", "market", "finance", "marketing", "technology", "reviewer"],
        "analysis_scope": "Rule-based, structured advisory using supplied inputs; no live research or LLM calls.",
        "agents": {output.agent: output.to_dict() for output in outputs},
        "review": outputs[-1].to_dict(),
        "disclaimer": "Advisory output, not financial, legal, or investment advice.",
    }
    if model_artifact is not None:
        model_input = {key: idea[key] for key in feature_columns(model_artifact["config"]) if key in idea}
        risk_assessment = predict_risk(model_input, model_artifact["model"], model_artifact["config"])
        result["ml_explanation"] = explain_record(model_input, model_artifact)
    if risk_assessment is not None:
        result["ml_risk_assessment"] = risk_assessment
    return result
