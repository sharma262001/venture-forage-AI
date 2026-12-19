from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from ml.preprocess import load_config, missing_fields, record_to_frame


def classify_risk(success_probability: float) -> dict[str, Any]:
    if not np.isfinite(success_probability) or not 0 <= success_probability <= 1:
        raise ValueError("success_probability must be finite and between 0 and 1")
    # Display bands are heuristic: low < 1/3, medium 1/3..2/3, high > 2/3.
    risk_probability = 1.0 - success_probability
    if risk_probability < (1 / 3):
        level = "Low"
    elif risk_probability <= (2 / 3):
        level = "Medium"
    else:
        level = "High"
    return {
        "risk_level": level,
        "risk_probability": float(risk_probability),
        "success_probability": float(success_probability),
        "method": "Risk is 1 - predicted acquisition probability; thirds are fixed heuristic bands.",
        "disclaimer": (
            "A historical acquired-versus-closed dataset estimate, not a guarantee of startup "
            "success or failure and not financial advice."
        ),
    }


def predict_risk(
    record: dict[str, Any],
    model: Any,
    config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    cfg = config or load_config()
    frame = record_to_frame(record, cfg)
    probabilities = model.predict_proba(frame)
    classes = list(model.classes_)
    if 1 not in classes:
        raise ValueError("Fitted model does not contain the positive target class 1")
    success_probability = float(probabilities[0, classes.index(1)])
    result = classify_risk(success_probability)
    result["missing_fields_imputed"] = missing_fields(record, cfg)
    return result
