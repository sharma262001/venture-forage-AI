from __future__ import annotations

import json

from agents.manager import analyze_startup
import agents.manager as manager
from agents.reviewer import review
from agents.schemas import AgentOutput


def test_manager_runs_all_specialists_and_integrates_ml_risk():
    risk = {"risk_level": "Medium", "risk_probability": 0.5}
    result = analyze_startup(
        {"problem": "Slow invoicing", "target_customer": "SMEs"},
        risk_assessment=risk,
    )
    assert result["workflow"][-1] == "reviewer"
    assert set(result["agents"]) == {"strategy", "market", "finance", "marketing", "technology", "reviewer"}
    assert result["ml_risk_assessment"] == risk
    json.dumps(result)


def test_market_agent_does_not_claim_live_research():
    result = analyze_startup({"industry": "SaaS"})
    market = result["agents"]["market"]
    assert "no live market research" in market["summary"]
    assert market["missing_information"]


def test_reviewer_flags_financial_and_retention_conflicts():
    result = review(
        {
            "total_funding_usd": 100,
            "total_funding_used_usd": 120,
            "retention_rate_percentage": 50,
            "churn_rate_percentage": 30,
        },
        [AgentOutput(agent="test", summary="test")],
    )
    assert any("Funding used exceeds" in finding for finding in result.findings)
    assert any("Retention and churn" in finding for finding in result.findings)


def test_manager_integrates_model_and_filters_agent_only_fields(monkeypatch):
    received = {}
    artifact = {
    "model": object(),
    "config": {"numeric_features": ["seed"], "categorical_features": []},
}

    def predict_risk(record, model, config):
        received["risk_record"] = record
        return {"risk_level": "Medium"}

    def explain_record(record, model_artifact):
        received["explain_record"] = record
        return {"factors": []}

    monkeypatch.setattr(manager, "predict_risk", predict_risk)
    monkeypatch.setattr(manager, "explain_record", explain_record)
    result = analyze_startup(
        {"seed": 50000, "problem": "test problem"},
        model_artifact=artifact,
    )
    assert received["risk_record"] == {"seed": 50000}
    assert received["explain_record"] == {"seed": 50000}
    assert result["ml_risk_assessment"]["risk_level"] == "Medium"
    assert "ml_explanation" in result
