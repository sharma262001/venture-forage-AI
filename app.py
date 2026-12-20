from __future__ import annotations

import json
import os
import sqlite3
import uuid
from pathlib import Path
from typing import Any
from datetime import datetime, timezone

from functools import lru_cache

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, field_validator
from dotenv import load_dotenv

from agents.manager import analyze_startup
from agents.llm import generate_llm_report
from ml.explain import background_available, load_model
from ml.preprocess import prepare_model_input
from ml.risk import predict_risk


ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "ml" / "models" / "real-v1.joblib"
DASHBOARD_PATH = ROOT / "reports" / "dashboard_metrics.json"
DATABASE_PATH = ROOT / "data" / "ventureforge.db"
FRONTEND_DIST = ROOT / "frontend" / "dist"

load_dotenv(ROOT / ".env")


class AnalysisInput(BaseModel):
    model_config = ConfigDict(extra="allow")

    problem: str | None = Field(default=None, max_length=4000)
    target_customer: str | None = Field(default=None, max_length=500)
    industry: str | None = Field(default=None, max_length=200)
    market: str | None = Field(default=None, max_length=200)
    category: str | None = Field(default=None, max_length=200)
    country_code: str | None = Field(default=None, max_length=20)
    state_code: str | None = Field(default=None, max_length=20)
    funding_stage: str | None = Field(default=None, max_length=100)
    cash_on_hand_usd: float | None = Field(default=None, ge=0)
    burn_rate_usd: float | None = Field(default=None, gt=0)
    total_funding_usd: float | None = Field(default=None, ge=0)
    total_funding_used_usd: float | None = Field(default=None, ge=0)
    annual_revenue_usd: float | None = Field(default=None, ge=0)
    team_size: int | None = Field(default=None, ge=0)
    retention_rate_percentage: float | None = Field(default=None, ge=0, le=100)
    churn_rate_percentage: float | None = Field(default=None, ge=0, le=100)
    customer_acquisition_cost_usd: float | None = Field(default=None, ge=0)
    customer_lifetime_value_usd: float | None = Field(default=None, ge=0)
    market_size_usd: float | None = Field(default=None, ge=0)
    monthly_growth_rate: float | None = Field(default=None)
    seed: float | None = Field(default=None, ge=0)
    angel: float | None = Field(default=None, ge=0)
    venture: float | None = Field(default=None, ge=0)
    grant: float | None = Field(default=None, ge=0)
    convertible_note: float | None = Field(default=None, ge=0)
    equity_crowdfunding: float | None = Field(default=None, ge=0)
    founded_year: int | None = Field(default=None, ge=1800, le=2100)
    months_to_first_funding: float | None = Field(default=None, ge=0)

    @field_validator("problem", "target_customer", "industry", "market", "category")
    @classmethod
    def trim_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None


app = FastAPI(
    title="VentureForge AI",
    version="1.0.0",
    description="Rule-based startup advisory and leakage-controlled historical risk estimation.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def init_database() -> None:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS analyses (
                id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                input_json TEXT NOT NULL,
                result_json TEXT NOT NULL
            )
            """
        )


init_database()


@lru_cache(maxsize=1)
def get_artifact() -> dict[str, Any]:
    """Load the model once and reuse it (loading a 23 MB file on every request is slow)."""
    return load_model(MODEL_PATH)


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "model": "real-v1",
        "model_available": MODEL_PATH.is_file(),
        "openai_configured": bool(os.getenv("OPENAI_API_KEY", "").strip()),
        "openai_model": os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    }


@app.get("/api/dashboard")
def dashboard() -> dict[str, Any]:
    if not DASHBOARD_PATH.exists():
        raise HTTPException(status_code=404, detail="Dashboard dataset metrics are not available.")
    return json.loads(DASHBOARD_PATH.read_text(encoding="utf-8"))


@app.post("/api/analyze")
def analyze(payload: AnalysisInput) -> dict[str, Any]:
    idea = payload.model_dump(exclude_none=True)

    cash = idea.get("cash_on_hand_usd")
    burn = idea.get("burn_rate_usd")
    if cash is not None and burn is not None and burn <= 0:
        raise HTTPException(status_code=422, detail={"field": "burn_rate_usd", "message": "Burn rate must be positive."})

    if not any(idea.get(key) for key in ("problem", "target_customer", "industry", "market")):
        raise HTTPException(
            status_code=422,
            detail={"field": "problem", "message": "Add at least a problem, customer, industry, or market."},
        )

    try:
        artifact = get_artifact()
        if background_available():
            result = analyze_startup(idea, model_artifact=artifact)
        else:
            risk_record = prepare_model_input(idea, artifact["config"])
            risk_assessment = predict_risk(risk_record, artifact["model"], artifact["config"])
            result = analyze_startup(idea, risk_assessment=risk_assessment)
    except FileNotFoundError:
        raise HTTPException(status_code=503, detail="The model artifact is not available.")
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))

    analysis_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()
    result["analysis_id"] = analysis_id
    result["created_at"] = created_at
    result["llm"] = generate_llm_report(idea, result)

    try:
        with sqlite3.connect(DATABASE_PATH) as connection:
            connection.execute(
                "INSERT INTO analyses (id, created_at, input_json, result_json) VALUES (?, ?, ?, ?)",
                (analysis_id, created_at, json.dumps(idea), json.dumps(result)),
            )
    except sqlite3.Error:
        pass

    return result


@app.get("/api/history")
def history(limit: int = 20) -> list[dict[str, Any]]:
    limit = max(1, min(limit, 100))
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            "SELECT id, created_at, result_json FROM analyses ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [{"id": row["id"], "created_at": row["created_at"], **json.loads(row["result_json"])}
            for row in rows]


@app.get("/api/history/{analysis_id}")
def history_detail(analysis_id: str) -> dict[str, Any]:
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            "SELECT result_json FROM analyses WHERE id = ?",
            (analysis_id,),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return json.loads(row["result_json"])


if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

    @app.get("/{full_path:path}")
    def spa(full_path: str) -> FileResponse:
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="API route not found.")
        index = FRONTEND_DIST / "index.html"
        if not index.exists():
            raise HTTPException(status_code=404, detail="Frontend build not found.")
        return FileResponse(index)
