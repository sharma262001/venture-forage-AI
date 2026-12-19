from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def evaluate_predictions(y_true: Any, probabilities: Any, threshold: float = 0.5) -> dict[str, Any]:
    actual = np.asarray(y_true, dtype=int)
    scores = np.asarray(probabilities, dtype=float)
    if actual.ndim != 1 or scores.ndim != 1 or len(actual) != len(scores):
        raise ValueError("y_true and probabilities must be one-dimensional arrays of equal length")
    if not np.isfinite(scores).all() or np.any((scores < 0) | (scores > 1)):
        raise ValueError("Probabilities must be finite and between 0 and 1")
    predicted = (scores >= threshold).astype(int)
    matrix = confusion_matrix(actual, predicted, labels=[0, 1])
    return {
        "accuracy": float(accuracy_score(actual, predicted)),
        "precision": float(precision_score(actual, predicted, zero_division=0)),
        "recall": float(recall_score(actual, predicted, zero_division=0)),
        "f1": float(f1_score(actual, predicted, zero_division=0)),
        "roc_auc": float(roc_auc_score(actual, scores)) if len(np.unique(actual)) == 2 else None,
        "pr_auc": float(average_precision_score(actual, scores)) if len(np.unique(actual)) == 2 else None,
        "confusion_matrix": matrix.tolist(),
        "threshold": float(threshold),
    }


def save_evaluation_plots(
    y_true: Any,
    probabilities: Any,
    output_dir: str,
    *,
    version: str = "real-v1",
) -> dict[str, str]:
    """Save held-out ROC and confusion-matrix plots and return their paths."""
    from pathlib import Path

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from sklearn.metrics import ConfusionMatrixDisplay, RocCurveDisplay

    actual = np.asarray(y_true, dtype=int)
    scores = np.asarray(probabilities, dtype=float)
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)

    roc_path = destination / f"roc-curve-{version}.png"
    figure, axis = plt.subplots(figsize=(6, 5))
    RocCurveDisplay.from_predictions(actual, scores, ax=axis)
    figure.tight_layout()
    figure.savefig(roc_path, dpi=150)
    plt.close(figure)

    matrix_path = destination / f"confusion-matrix-{version}.png"
    figure, axis = plt.subplots(figsize=(5, 4))
    ConfusionMatrixDisplay.from_predictions(actual, (scores >= 0.5).astype(int), labels=[0, 1], ax=axis)
    figure.tight_layout()
    figure.savefig(matrix_path, dpi=150)
    plt.close(figure)
    return {"roc_curve": str(roc_path), "confusion_matrix": str(matrix_path)}
