"""
Fill the "Risk distribution" in reports/dashboard_metrics.json from Lucky's trained model.

Run from the project root, in the environment where the `ml` package works:
    python reports/add_risk_distribution.py

What it does
  1. loads ml/models/synthetic-v1.joblib
  2. predicts the success probability for all 10,000 startups
  3. classifies each one with ml.risk.classify_risk (Low / Medium / High risk)
  4. writes counts and percentages to distributions.risk in dashboard_metrics.json

Note: the model was trained on 80% of these rows, so this shows how the model scores the synthetic
dataset (it includes training rows). It is a display statistic, not a performance measure.
"""
import json
from pathlib import Path

import pandas as pd

from ml.explain import load_model
from ml.preprocess import feature_columns
from ml.risk import classify_risk

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw" / "venture_forge_dataset_10k_FINAL.csv"
MODEL = ROOT / "ml" / "models" / "synthetic-v1.joblib"
METRICS = ROOT / "reports" / "dashboard_metrics.json"

artifact = load_model(MODEL)
df = pd.read_csv(DATA)
X = df[feature_columns(artifact["config"])]
p_success = artifact["model"].predict_proba(X)[:, 1]
levels = pd.Series([classify_risk(float(p))["risk_level"] for p in p_success])

counts = levels.value_counts().reindex(["Low", "Medium", "High"], fill_value=0)
metrics = json.loads(METRICS.read_text())
metrics["distributions"]["risk"] = {
    "counts": {k: int(v) for k, v in counts.items()},
    "percent": {k: round(float(v) / len(df) * 100, 1) for k, v in counts.items()},
    "model": "synthetic-v1",
    "note": "Model scores over the full synthetic dataset (includes training rows). Risk = 1 - predicted success probability.",
}
METRICS.write_text(json.dumps(metrics, indent=2))
print(metrics["distributions"]["risk"])
