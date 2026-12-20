from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from ml.data_loader import clean_dataset, parse_funding_amounts
from ml.evaluate import evaluate_predictions
from ml.preprocess import (
    assert_no_leakage,
    build_preprocessor,
    feature_columns,
    load_config,
    prepare_model_input,
    record_to_frame,
    split_data,
)
from ml.risk import classify_risk, predict_risk
from ml.explain import load_model


@pytest.fixture
def startup_rows() -> pd.DataFrame:
    rows = []
    for index in range(40):
        rows.append({
            "permalink": f"/org/{index}",
            "name": f"Company {index}",
            "homepage_url": f"https://example-{index}.com",
            "category_list": "|Software|Analytics|" if index % 2 else "|Health|",
            " market ": "Software" if index % 2 else "Healthcare",
            " funding_total_usd ": "17,50,000" if index % 3 else "-",
            "status": "acquired" if index % 2 else "closed",
            "country_code": "USA" if index % 3 else None,
            "state_code": "CA" if index % 4 else None,
            "region": "West",
            "city": "San Francisco",
            "funding_rounds": index % 4,
            "founded_at": "01-06-2012" if index % 5 else None,
            "founded_year": 2012 if index % 5 else np.nan,
            "first_funding_at": "30-06-2012",
            "last_funding_at": "01-01-2014",
            "seed": "100000" if index % 6 else "-",
            "venture": 1000 * index,
            "angel": 0,
            "grant": 0,
            "convertible_note": 0,
            "equity_crowdfunding": 0,
            "post_ipo_equity": 0,
            "round_A": 0,
            "round_B": 0,
            "round_C": 0,
            "round_D": 0,
            "round_E": 0,
            "round_F": 0,
            "round_G": 0,
            "round_H": 0,
        })
    rows.extend([
        {"status": "operating", " funding_total_usd ": "1,00,000"},
        {"status": None, " funding_total_usd ": "-"},
    ])
    return pd.DataFrame(rows)


def test_funding_amount_parser_handles_indian_commas_and_dashes():
    parsed = parse_funding_amounts(pd.Series(["17,50,000", "40,00,000", " - ", "bad"]))
    assert parsed.iloc[0] == 1_750_000
    assert parsed.iloc[1] == 4_000_000
    assert parsed.iloc[2:].isna().all()


def test_cleaning_labels_only_acquired_and_closed(startup_rows):
    cleaned = clean_dataset(startup_rows)
    assert set(cleaned["status"]) == {"acquired", "closed"}
    assert set(cleaned["success_label"]) == {0, 1}
    assert len(cleaned) == 40


def test_real_feature_configuration_excludes_leakage_and_target():
    config = load_config()
    assert_no_leakage(config)
    columns = feature_columns(config)
    assert "seed" in columns
    assert "market" in columns
    assert "funding_total_usd" not in columns
    assert "last_funding_at" not in columns
    assert "post_ipo_equity" not in columns
    assert "status" not in columns
    assert "success_label" not in columns


def test_cleaned_data_split_is_stratified_and_disjoint(startup_rows):
    config = load_config()
    frame = clean_dataset(startup_rows)
    X_train, X_test, y_train, y_test = split_data(frame, config)
    assert set(X_train.index).isdisjoint(X_test.index)
    assert abs(y_train.mean() - y_test.mean()) < 0.1


def test_preprocessor_handles_missing_and_unseen_categories(startup_rows):
    config = load_config()
    frame = clean_dataset(startup_rows)
    X_train, _, y_train, _ = split_data(frame, config)
    pipeline = Pipeline([
        ("preprocessor", build_preprocessor(config, "linear")),
        ("classifier", LogisticRegression(max_iter=200)),
    ])
    pipeline.fit(X_train, y_train)
    sample = record_to_frame({"market": "Never-seen", "category": "New category"}, config)
    transformed = pipeline.named_steps["preprocessor"].transform(sample)
    assert transformed.shape[0] == 1
    assert np.isfinite(transformed).all()


@pytest.mark.parametrize(
    ("success_probability", "expected"),
    [(0.8, "Low"), (0.5, "Medium"), (0.1, "High")],
)
def test_risk_probability_bands(success_probability, expected):
    assert classify_risk(success_probability)["risk_level"] == expected


def test_risk_rejects_invalid_probability():
    with pytest.raises(ValueError):
        classify_risk(1.1)


def test_metrics_include_roc_and_pr_auc():
    metrics = evaluate_predictions([0, 0, 1, 1], [0.1, 0.8, 0.7, 0.9])
    assert set(metrics) == {
        "accuracy", "precision", "recall", "f1", "roc_auc", "pr_auc", "confusion_matrix", "threshold",
    }
    assert metrics["roc_auc"] == 0.75
    assert metrics["confusion_matrix"] == [[1, 1], [0, 2]]
    assert 0 <= metrics["pr_auc"] <= 1


def test_record_conversion_rejects_non_feature_fields():
    with pytest.raises(ValueError, match="non-feature"):
        record_to_frame({"status": "acquired"})


def test_model_input_includes_supplied_features_and_derived_missing_flags():
    config = load_config()
    model_input = prepare_model_input(
        {"seed": 120_000, "founded_year": 2021, "market": "Software"},
        config,
    )
    assert model_input["seed"] == 120_000
    assert model_input["founded_year"] == 2021
    assert model_input["market"] == "Software"
    assert model_input["seed_missing"] == 0
    assert model_input["founded_year_missing"] == 0
    assert model_input["founded_at_missing"] == 0
    assert model_input["months_to_first_funding_missing"] == 1
    assert model_input["first_funding_at_missing"] == 1
    assert "status" not in model_input


def test_real_model_scores_differ_for_distinct_startup_profiles():
    model_path = Path(__file__).resolve().parents[1] / "ml" / "models" / "real-v1.joblib"
    artifact = load_model(model_path)
    profiles = [
        {
            "market": "Software",
            "category": "Software",
            "country_code": "USA",
            "state_code": "CA",
            "seed": 100_000,
            "angel": 0,
            "venture": 0,
            "grant": 0,
            "convertible_note": 0,
            "equity_crowdfunding": 0,
            "founded_year": 2020,
            "months_to_first_funding": 6,
        },
        {
            "market": "Software",
            "category": "Software",
            "country_code": "USA",
            "state_code": "CA",
            "seed": 0,
            "angel": 0,
            "venture": 10_000_000,
            "grant": 0,
            "convertible_note": 0,
            "equity_crowdfunding": 0,
            "founded_year": 2010,
            "months_to_first_funding": 24,
        },
    ]
    scores = [
        predict_risk(prepare_model_input(profile, artifact["config"]), artifact["model"], artifact["config"])
        ["success_probability"]
        for profile in profiles
    ]
    assert scores[0] != scores[1]


def test_fitted_model_probabilities_and_risk_are_valid(startup_rows):
    config = load_config()
    frame = clean_dataset(startup_rows)
    X = frame[feature_columns(config)]
    y = frame[config["target"]].astype(int)
    model = Pipeline([
        ("preprocessor", build_preprocessor(config, "linear")),
        ("classifier", LogisticRegression(max_iter=200)),
    ]).fit(X, y)

    probabilities = model.predict_proba(X.iloc[:5])[:, 1]
    assert np.all((probabilities >= 0) & (probabilities <= 1))
    result = predict_risk({"market": "Software", "category": "Analytics"}, model, config)
    assert result["risk_level"] in {"Low", "Medium", "High"}
    assert "missing_fields_imputed" in result
