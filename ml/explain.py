from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from ml.preprocess import DEFAULT_DATA, feature_columns, load_data, record_to_frame

ROOT = Path(__file__).resolve().parents[1]
# Small pre-computed background sample (features only). Created once locally by make_background_sample.py
# so the deployed server does not need the full raw dataset to compute SHAP values.
BACKGROUND_SAMPLE = ROOT / "ml" / "models" / "real-v1-background.csv"


def background_available() -> bool:
    """True when SHAP can be computed: either the small sample or the full raw dataset exists."""
    return BACKGROUND_SAMPLE.exists() or Path(DEFAULT_DATA).exists()


def _load_background(features: list[str], config: dict[str, Any], background_path: str | Path | None,
                     size: int, seed: int) -> pd.DataFrame:
    if background_path is None and BACKGROUND_SAMPLE.exists():
        data = pd.read_csv(BACKGROUND_SAMPLE)
        missing = sorted(set(features).difference(data.columns))
        if missing:
            raise ValueError(f"Background sample is missing feature columns: {missing}")
    else:
        data = load_data(DEFAULT_DATA if background_path is None else background_path, config)
    return data[features].sample(n=min(size, len(data)), random_state=seed)


def load_model(path: str | Path) -> dict[str, Any]:
    artifact = joblib.load(path)
    required = {"model", "model_name", "feature_columns", "config", "dataset_kind"}
    missing = sorted(required.difference(artifact))
    if missing:
        raise ValueError(f"Model artifact is missing required fields: {missing}")
    if artifact["dataset_kind"] != "real":
        raise ValueError("This explanation workflow expects a tagged real-data model artifact")
    return artifact


def explain_record(
    record: dict[str, Any],
    artifact: dict[str, Any],
    *,
    background_path: str | Path | None = None,
    background_size: int = 100,
    top_n: int = 10,
) -> dict[str, Any]:
    if background_size < 1 or top_n < 1:
        raise ValueError("background_size and top_n must be positive")
    config = artifact["config"]
    features = feature_columns(config)
    missing = sorted(set(features).difference(record))
    frame = record_to_frame(record, config)
    background = _load_background(features, config, background_path, background_size, artifact.get("random_state", 42))
    preprocessor = artifact["model"].named_steps["preprocessor"]
    estimator = artifact["model"].named_steps["classifier"]
    transformed_background = np.asarray(preprocessor.transform(background))
    transformed_record = np.asarray(preprocessor.transform(frame))
    feature_names = list(preprocessor.get_feature_names_out())

    import shap

    explainer = shap.Explainer(estimator, transformed_background, feature_names=feature_names)
    explanation = explainer(transformed_record)
    values = np.asarray(explanation.values)
    if values.ndim == 3:
        values = values[0, :, 1] if values.shape[-1] > 1 else values[0, :, 0]
    elif values.ndim == 2:
        values = values[0]
    else:
        raise ValueError(f"Unexpected SHAP output dimensions: {values.shape}")
    ranked = np.argsort(np.abs(values))[::-1][:top_n]
    return {
        "model_name": artifact["model_name"],
        "output": "success_probability",
        "base_value": float(np.asarray(explanation.base_values).reshape(-1)[-1]),
        "missing_fields_imputed": missing,
        "factors": [
            {
                "feature": feature_names[index],
                "value": float(transformed_record[0, index]),
                "shap_value": float(values[index]),
                "direction": "increases_success_estimate" if values[index] > 0 else "decreases_success_estimate",
            }
            for index in ranked
        ],
        "interpretation_note": (
            "SHAP values describe this model's estimate relative to its background sample. "
            "They do not establish causation or real-world startup success."
        ),
    }


def explain_global(
    artifact: dict[str, Any],
    *,
    data_path: str | Path = DEFAULT_DATA,
    sample_size: int = 500,
    output_path: str | Path | None = None,
) -> pd.DataFrame:
    if sample_size < 1:
        raise ValueError("sample_size must be positive")
    config = artifact["config"]
    features = feature_columns(config)
    data = load_data(data_path, config)
    sample = data[features].sample(n=min(sample_size, len(data)), random_state=42)
    model = artifact["model"]
    preprocessor = model.named_steps["preprocessor"]
    estimator = model.named_steps["classifier"]
    transformed = np.asarray(preprocessor.transform(sample))
    feature_names = list(preprocessor.get_feature_names_out())

    import shap

    explainer = shap.Explainer(estimator, transformed[: min(100, len(transformed))], feature_names=feature_names)
    explanation = explainer(transformed)
    values = np.asarray(explanation.values)
    if values.ndim == 3:
        values = values[:, :, 1] if values.shape[-1] > 1 else values[:, :, 0]
    if output_path is not None:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        destination = Path(output_path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shap.summary_plot(
            values,
            transformed,
            feature_names=feature_names,
            max_display=20,
            show=False,
        )
        plt.gcf().savefig(destination, dpi=150, bbox_inches="tight")
        plt.close(plt.gcf())
    importance = np.abs(values).mean(axis=0)
    return pd.DataFrame({"feature": feature_names, "mean_abs_shap": importance}).sort_values(
        "mean_abs_shap", ascending=False, ignore_index=True
    )
