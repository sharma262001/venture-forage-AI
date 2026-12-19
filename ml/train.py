from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from xgboost import XGBClassifier

from ml.data_loader import DEFAULT_DATA, baseline_feature_frame
from ml.evaluate import evaluate_predictions, save_evaluation_plots
from ml.explain import explain_global
from ml.preprocess import ROOT, build_preprocessor, feature_columns, load_config, load_data

MODEL_PATH = ROOT / "ml" / "models" / "real-v1.joblib"
METRICS_PATH = ROOT / "ml" / "models" / "real-v1-metrics.json"
REPORTS_DIR = ROOT / "reports" / "generated"


def _candidate_models(seed: int, positive_weight: float) -> dict[str, tuple[Any, str]]:
    return {
        "logistic_regression": (
            LogisticRegression(
                max_iter=2000,
                class_weight="balanced",
                random_state=seed,
                solver="liblinear",
            ),
            "linear",
        ),
        "random_forest": (
            RandomForestClassifier(
                n_estimators=300,
                min_samples_leaf=2,
                class_weight="balanced",
                random_state=seed,
                n_jobs=-1,
            ),
            "tree",
        ),
        "xgboost": (
            XGBClassifier(
                objective="binary:logistic",
                eval_metric="logloss",
                scale_pos_weight=positive_weight,
                random_state=seed,
                n_jobs=1,
                tree_method="hist",
            ),
            "tree",
        ),
    }


def _make_pipeline(config: dict[str, Any], classifier: Any, model_kind: str) -> Pipeline:
    return Pipeline([
        ("preprocessor", build_preprocessor(config, model_kind)),
        ("classifier", classifier),
    ])


def _save_feature_importance(model: Pipeline, path: Path) -> str:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    estimator = model.named_steps["classifier"]
    preprocessor = model.named_steps["preprocessor"]
    names = np.asarray(preprocessor.get_feature_names_out(), dtype=str)
    if hasattr(estimator, "feature_importances_"):
        importances = np.asarray(estimator.feature_importances_, dtype=float)
    elif hasattr(estimator, "coef_"):
        importances = np.abs(np.asarray(estimator.coef_, dtype=float)[0])
    else:
        raise ValueError(f"Selected model {type(estimator).__name__} has no supported feature importance")
    order = np.argsort(importances)[-20:]
    figure, axis = plt.subplots(figsize=(9, 7))
    axis.barh(names[order], importances[order])
    axis.set_title("Top model feature importances")
    axis.set_xlabel("Importance (absolute coefficient or tree importance)")
    figure.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=150)
    plt.close(figure)
    return str(path)


def train_models(
    data_path: str | Path = DEFAULT_DATA,
    model_path: str | Path = MODEL_PATH,
    metrics_path: str | Path = METRICS_PATH,
    *,
    cv_splits: int = 5,
) -> dict[str, Any]:
    if cv_splits < 2:
        raise ValueError("cv_splits must be >= 2")
    config = load_config()
    data = load_data(data_path, config)
    features = feature_columns(config)
    target = data[config["target"]].astype(int)
    X = data[features].copy()
    seed = config.get("split", {}).get("random_state", 42)
    test_size = config.get("split", {}).get("test_size", 0.2)
    from sklearn.model_selection import train_test_split

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        target,
        test_size=test_size,
        random_state=seed,
        stratify=target,
    )
    if y_train.value_counts().min() < cv_splits:
        raise ValueError("Each class in the training split must have at least cv_splits examples")
    cv = StratifiedKFold(n_splits=cv_splits, shuffle=True, random_state=seed)
    positives = int((y_train == 1).sum())
    negatives = int((y_train == 0).sum())
    candidates = _candidate_models(seed, negatives / positives)
    results: dict[str, Any] = {}
    fitted: dict[str, Pipeline] = {}

    for name, (classifier, model_kind) in candidates.items():
        pipeline = _make_pipeline(config, classifier, model_kind)
        fold_scores = cross_val_score(
            pipeline,
            X_train,
            y_train,
            scoring="roc_auc",
            cv=cv,
            n_jobs=1,
            error_score="raise",
        )
        pipeline.fit(X_train, y_train)
        classes = list(pipeline.named_steps["classifier"].classes_)
        probabilities = pipeline.predict_proba(X_test)[:, classes.index(1)]
        fitted[name] = pipeline
        results[name] = {
            "cv_roc_auc_mean": float(fold_scores.mean()),
            "cv_roc_auc_std": float(fold_scores.std()),
            "test_metrics": evaluate_predictions(y_test, probabilities),
        }

    winner = max(results, key=lambda name: results[name]["cv_roc_auc_mean"])
    selected_model = fitted[winner]

    # Keep post-outcome fields in this comparison only to measure possible leakage.
    baseline_X, baseline_config = baseline_feature_frame(data, target=config["target"])
    X_leaky_train = baseline_X.loc[X_train.index]
    X_leaky_test = baseline_X.loc[X_test.index]
    baseline_classifier, baseline_kind = _candidate_models(seed, negatives / positives)[winner]
    baseline_model = _make_pipeline(baseline_config, baseline_classifier, baseline_kind)
    baseline_scores = cross_val_score(
        baseline_model,
        X_leaky_train,
        y_train,
        scoring="roc_auc",
        cv=cv,
        n_jobs=1,
        error_score="raise",
    )
    baseline_model.fit(X_leaky_train, y_train)
    baseline_classes = list(baseline_model.named_steps["classifier"].classes_)
    baseline_probabilities = baseline_model.predict_proba(X_leaky_test)[:, baseline_classes.index(1)]
    leaky_baseline = {
        "features": baseline_X.shape[1],
        "model": winner,
        "cv_roc_auc_mean": float(baseline_scores.mean()),
        "cv_roc_auc_std": float(baseline_scores.std()),
        "test_metrics": evaluate_predictions(y_test, baseline_probabilities),
        "warning": (
            "Intentionally includes post-outcome funding information; comparison only, "
            "not a valid prospective prediction model."
        ),
    }

    output_model = Path(model_path)
    output_metrics = Path(metrics_path)
    output_model.parent.mkdir(parents=True, exist_ok=True)
    output_metrics.parent.mkdir(parents=True, exist_ok=True)
    artifact = {
        "model": selected_model,
        "model_name": winner,
        "target": config["target"],
        "feature_columns": features,
        "config": config,
        "dataset_kind": "real",
        "dataset_source": "Crunchbase investments_VC.csv (source attribution not independently verified)",
        "dataset_rows": len(data),
        "random_state": seed,
    }
    joblib.dump(artifact, output_model)

    selected_classes = list(selected_model.named_steps["classifier"].classes_)
    selected_probabilities = selected_model.predict_proba(X_test)[:, selected_classes.index(1)]
    plots = save_evaluation_plots(y_test, selected_probabilities, str(REPORTS_DIR))
    plots["feature_importance"] = _save_feature_importance(
        selected_model,
        REPORTS_DIR / "feature-importance-real-v1.png",
    )
    plots["shap_summary"] = str(REPORTS_DIR / "shap-summary-real-v1.png")
    explain_global(
        artifact,
        data_path=data_path,
        sample_size=min(500, len(X_test)),
        output_path=plots["shap_summary"],
    )

    status_counts = data["status"].value_counts().to_dict()
    report = {
        "dataset": {
            "source": "Crunchbase investments_VC.csv; provenance not independently verified from CSV metadata.",
            "kind": "historical observational company data",
            "source_rows": 49438,
            "labeled_rows": len(data),
            "status_counts_after_labeling": {str(key): int(value) for key, value in status_counts.items()},
            "class_counts": {
                "acquired_success": int((target == 1).sum()),
                "closed_failure": int((target == 0).sum()),
            },
            "target": "success_label: acquired=1, closed=0; operating and unknown status excluded.",
            "train_rows": len(X_train),
            "test_rows": len(X_test),
            "temporal_limit": "The dataset's company/founding history reaches only through 2014.",
        },
        "selection": {
            "criterion": "Highest mean stratified training-fold ROC-AUC across 5-fold CV.",
            "cv_splits": cv_splits,
            "selected_model": winner,
            "test_set_used_for_selection": False,
        },
        "leakage_free_models": results,
        "leaky_baseline": leaky_baseline,
        "leakage_comparison": {
            "roc_auc_test_delta_leaky_minus_clean": (
                leaky_baseline["test_metrics"]["roc_auc"]
                - results[winner]["test_metrics"]["roc_auc"]
            ),
            "caution": "The baseline contains post-outcome information and is not deployable.",
        },
        "artifacts": {
            "model": str(output_model),
            "plots": plots,
        },
        "limitations": [
            "Historical records are limited to the dataset's 2014-era coverage.",
            "Survivorship and selection bias are likely; Crunchbase coverage is not a census of startups.",
            "Operating companies are excluded because their eventual outcome is unknown.",
            "Acquisition is the operational success label, not a measure of profitability or social value.",
            "This is not financial, legal, or investment advice.",
        ],
    }
    output_metrics.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Train and compare leakage-free startup outcome models.")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--model", type=Path, default=MODEL_PATH)
    parser.add_argument("--metrics", type=Path, default=METRICS_PATH)
    parser.add_argument("--cv-splits", type=int, default=5)
    args = parser.parse_args()
    report = train_models(args.data, args.model, args.metrics, cv_splits=args.cv_splits)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
