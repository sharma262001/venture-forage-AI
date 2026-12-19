from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

LOGGER = logging.getLogger(__name__)
DEFAULT_DATA = Path(__file__).resolve().parents[1] / "data" / "raw" / "investments_VC.csv"

EARLY_FUNDING_COLUMNS = [
    "seed",
    "angel",
    "venture",
    "grant",
    "convertible_note",
    "equity_crowdfunding",
]
FUNDING_COLUMNS = [
    "funding_total_usd",
    *EARLY_FUNDING_COLUMNS,
    "debt_financing",
    "private_equity",
    "post_ipo_equity",
    "post_ipo_debt",
    "secondary_market",
    "product_crowdfunding",
    "undisclosed",
    *(f"round_{letter}" for letter in "ABCDEFGH"),
]
DATE_COLUMNS = ["founded_at", "first_funding_at", "last_funding_at"]


def parse_funding_amounts(values: pd.Series) -> pd.Series:
    """Parse comma-formatted funding values; invalid and dash-only values become missing."""
    cleaned = values.astype("string").str.strip().str.replace(",", "", regex=False)
    cleaned = cleaned.replace(r"^-+$", pd.NA, regex=True)
    return pd.to_numeric(cleaned, errors="coerce")


def clean_dataset(frame: pd.DataFrame) -> pd.DataFrame:
    """Clean Crunchbase-style rows and create the acquired-versus-closed target.

    Unknown outcomes are excluded. The original status is retained for auditing, but
    the model feature allow-list excludes it because it defines the target.
    """
    data = frame.copy()
    data.columns = data.columns.astype(str).str.strip()
    if "status" not in data:
        raise ValueError("Dataset must include a 'status' column")

    status = data["status"].astype("string").str.strip().str.lower()
    known = status.isin(["acquired", "closed"])
    data = data.loc[known].copy()
    status = status.loc[known]
    data["status"] = status
    data["success_label"] = status.eq("acquired").astype("int8")

    for column in FUNDING_COLUMNS:
        if column in data:
            data[column] = parse_funding_amounts(data[column])

    for column in DATE_COLUMNS:
        if column in data:
            data[column] = pd.to_datetime(data[column], dayfirst=True, errors="coerce")

    if "founded_year" in data:
        data["founded_year"] = pd.to_numeric(data["founded_year"], errors="coerce")
        data["founded_year_missing"] = data["founded_year"].isna().astype("int8")
    elif "founded_at" in data:
        data["founded_year"] = data["founded_at"].dt.year.astype(float)
        data["founded_year_missing"] = data["founded_year"].isna().astype("int8")

    if {"founded_at", "first_funding_at"}.issubset(data.columns):
        days = (data["first_funding_at"] - data["founded_at"]).dt.days
        data["months_to_first_funding"] = days / 30.4375
        data["months_to_first_funding_missing"] = data["months_to_first_funding"].isna().astype("int8")
        data["founded_at_missing"] = data["founded_at"].isna().astype("int8")
        data["first_funding_at_missing"] = data["first_funding_at"].isna().astype("int8")

    for column in EARLY_FUNDING_COLUMNS:
        if column in data:
            data[f"{column}_missing"] = data[column].isna().astype("int8")

    if "category_list" in data:
        categories = data["category_list"].astype("string").str.split("|", regex=False)
        data["category"] = categories.map(
            lambda values: next(
                (value.strip() for value in values if value and value.strip()),
                pd.NA,
            ) if isinstance(values, list) else pd.NA
        )

    counts = data["success_label"].value_counts().sort_index()
    LOGGER.info(
        "Rows retained after excluding unknown outcomes: %s (acquired=1: %s, closed=0: %s)",
        len(data),
        int(counts.get(1, 0)),
        int(counts.get(0, 0)),
    )
    if data.empty or data["success_label"].nunique() != 2:
        raise ValueError("After filtering, the dataset must contain acquired and closed examples")
    return data


def load_dataset(path: str | Path = DEFAULT_DATA) -> pd.DataFrame:
    """Read the source CSV using its legacy encoding and return cleaned labeled rows."""
    source = pd.read_csv(path, encoding="latin1")
    return clean_dataset(source)


def baseline_feature_frame(
    frame: pd.DataFrame,
    *,
    target: str = "success_label",
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Prepare a deliberately leakage-prone comparison set without direct identifiers.

    Outcome/status and direct identifiers are excluded. Post-outcome funding fields
    remain intentionally included so the report can demonstrate their leakage effect.
    """
    excluded = {
        target,
        "status",
        "permalink",
        "name",
        "homepage_url",
    }
    candidates = [column for column in frame.columns if column not in excluded]
    features = frame[candidates].copy()

    for column in features.columns:
        if pd.api.types.is_datetime64_any_dtype(features[column]):
            timestamps = features[column].astype("int64").astype("float64")
            timestamps[features[column].isna()] = np.nan
            features[column] = timestamps / 86_400_000_000_000
        elif pd.api.types.is_object_dtype(features[column]) or pd.api.types.is_string_dtype(features[column]):
            parsed = pd.to_numeric(features[column], errors="coerce")
            if parsed.notna().sum() >= max(1, int(features[column].notna().sum() * 0.9)):
                features[column] = parsed

    numeric = features.select_dtypes(include=[np.number, "bool"]).columns.tolist()
    categorical = [column for column in features.columns if column not in numeric]
    baseline_config = {
        "target": target,
        "id_columns": [],
        "drop_leakage": [],
        "drop_redundant": {},
        "numeric_features": numeric,
        "categorical_features": categorical,
        "categorical_top_n": 25,
    }
    return features, baseline_config
