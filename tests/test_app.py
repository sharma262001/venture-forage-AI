from __future__ import annotations

from fastapi.testclient import TestClient

from app import app
from agents.llm import generate_llm_report


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert "openai_configured" in response.json()


def test_dashboard_endpoint_returns_data():
    response = client.get("/api/dashboard")
    assert response.status_code == 200
    data = response.json()
    assert "kpis" in data
    assert "benchmarks_median" in data


def test_llm_report_is_disabled_without_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    result = generate_llm_report(
        {"problem": "Slow invoicing"},
        {"workflow": ["manager", "reviewer"]},
    )
    assert result["status"] == "disabled"
    assert result["provider"] == "openai"


def test_analyze_requires_a_primary_field():
    response = client.post("/api/analyze", json={"cash_on_hand_usd": 1000})
    assert response.status_code == 422


def test_analyze_returns_agents_and_risk():
    response = client.post(
        "/api/analyze",
        json={
            "problem": "Slow invoicing",
            "target_customer": "SMEs",
            "industry": "FinTech",
            "market": "SaaS",
            "cash_on_hand_usd": 250000,
            "burn_rate_usd": 30000,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert set(data["agents"]) == {"strategy", "market", "finance", "marketing", "technology", "reviewer"}
    assert data["ml_risk_assessment"]["risk_level"] in {"Low", "Medium", "High"}
