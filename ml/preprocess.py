from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from ml.data_loader import DEFAULT_DATA, load_dataset

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / "ml" / "feature_config.json"


def load_config(path: str | Path = DEFAULT_CONFIG) -> dict[str, Any]:
    with Path(path).open(encoding="utf-8") as stream:
        return json.load(stream)


def feature_columns(config: dict[str, Any]) -> list[str]:
    return [*config["numeric_features"], *config["categorical_features"]]


def prepare_model_input(record: dict[str, Any], config: dict[str, Any] | None = None) -> dict[str, Any]:
    """Keep actual model features and derive missingness indicators from supplied values."""
    cfg = config or load_config()
    columns = feature_columns(cfg)
    model_input = {column: record[column] for column in columns if column in record}
    missing_sources = {
        "founded_at_missing": "founded_year",
        "first_funding_at_missing": "months_to_first_funding",
    }
    for column in columns:
        if not column.endswith("_missing"):
            continue
        source = missing_sources.get(column, column.removesuffix("_missing"))
        if source in record:
            value = record[source]
            model_input[column] = int(value is None or pd.isna(value))
        elif column not in model_input:
            model_input[column] = 1
    return model_input


def assert_no_leakage(config: dict[str, Any]) -> None:
    forbidden = set(config.get("id_columns", [])) | set(config.get("drop_leakage", []))
    forbidden |= set(config.get("drop_redundant", {})) | {config["target"]}
    overlap = forbidden.intersection(feature_columns(config))
    if overlap:
        raise ValueError(f"Forbidden target/ID/leakage columns included as features: {sorted(overlap)}")


def load_data(path: str | Path = DEFAULT_DATA, config: dict[str, Any] | None = None) -> pd.DataFrame:
    frame = load_dataset(path)
    cfg = config or load_config()
    required = set(feature_columns(cfg)) | {cfg["target"]}
    missing = sorted(required.difference(frame.columns))
    if missing:
        raise ValueError(f"Dataset is missing required ML columns: {missing}")
    labels = set(frame[cfg["target"]].dropna().unique())
    if not labels.issubset({0, 1}) or len(labels) != 2:
        raise ValueError(f"Target column must contain both binary labels 0 and 1; found {sorted(labels)}")
    return frame


def split_data(
    frame: pd.DataFrame,
    config: dict[str, Any] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    cfg = config or load_config()
    assert_no_leakage(cfg)
    features = frame[feature_columns(cfg)].copy()
    target = frame[cfg["target"]].astype(int)
    split = cfg.get("split", {})
    return train_test_split(
        features,
        target,
        test_size=split.get("test_size", 0.2),
        random_state=split.get("random_state", 42),
        stratify=target,
    )


class TopCategoryGrouper(BaseEstimator, TransformerMixin):
    """Keep frequent category values learned on training data and group the rest."""

    def __init__(self, top_n: int = 25) -> None:
        self.top_n = top_n

    def fit(self, X: Any, y: Any = None) -> TopCategoryGrouper:
        if self.top_n < 1:
            raise ValueError("top_n must be positive")
        values = np.asarray(X, dtype=object)
        if values.ndim == 1:
            values = values.reshape(-1, 1)
        self.n_features_in_ = values.shape[1]
        self.feature_names_in_ = np.asarray(
            list(X.columns) if isinstance(X, pd.DataFrame) else [f"x{index}" for index in range(values.shape[1])],
            dtype=object,
        )
        self.frequent_values_ = []
        for column in range(values.shape[1]):
            normalized = [str(value).strip() for value in values[:, column] if not pd.isna(value)]
            counts = pd.Series(normalized, dtype="string").value_counts()
            self.frequent_values_.append(set(counts.head(self.top_n).index.tolist()))
        return self

    def transform(self, X: Any) -> np.ndarray:
        values = np.asarray(X, dtype=object)
        if values.ndim == 1:
            values = values.reshape(-1, 1)
        transformed = np.empty(values.shape, dtype=object)
        for column, frequent in enumerate(self.frequent_values_):
            for row, value in enumerate(values[:, column]):
                normalized = None if pd.isna(value) else str(value).strip()
                transformed[row, column] = normalized if normalized in frequent else "Other"
        return transformed

    def get_feature_names_out(self, input_features: Any = None) -> np.ndarray:
        return np.asarray(input_features if input_features is not None else self.feature_names_in_, dtype=object)


def build_preprocessor(config: dict[str, Any] | None = None, model_kind: str = "linear") -> ColumnTransformer:
    cfg = config or load_config()
    assert_no_leakage(cfg)
    if model_kind not in {"linear", "tree"}:
        raise ValueError("model_kind must be 'linear' or 'tree'")

    numeric = list(cfg["numeric_features"])
    categoricals = list(cfg["categorical_features"])
    numeric_steps: list[tuple[str, Any]] = [("imputer", SimpleImputer(strategy="median"))]
    if model_kind == "linear":
        numeric_steps.append(("scaler", StandardScaler()))

    transformers: list[tuple[str, Any, list[str]]] = []
    if numeric:
        transformers.append(("numeric", Pipeline(numeric_steps), numeric))
    if categoricals:
        categorical_pipeline = Pipeline([
            ("top_categories", TopCategoryGrouper(cfg.get("categorical_top_n", 25))),
            ("imputer", SimpleImputer(strategy="constant", fill_value="Unknown")),
            ("one_hot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ])
        transformers.append(("categorical", categorical_pipeline, categoricals))
    return ColumnTransformer(transformers=transformers, remainder="drop", verbose_feature_names_out=False)


def missing_fields(record: dict[str, Any], config: dict[str, Any] | None = None) -> list[str]:
    cfg = config or load_config()
    fields = []
    for column in feature_columns(cfg):
        value = record.get(column)
        if column not in record or value is None or pd.isna(value):
            fields.append(column)
    return fields


def record_to_frame(record: dict[str, Any], config: dict[str, Any] | None = None) -> pd.DataFrame:
    cfg = config or load_config()
    unknown = sorted(set(record).difference(feature_columns(cfg)))
    if unknown:
        raise ValueError(f"Unknown or non-feature input fields: {unknown}")
    return pd.DataFrame([{column: record.get(column, np.nan) for column in feature_columns(cfg)}])
