
import joblib
from pathlib import Path

import numpy as np

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    balanced_accuracy_score,
    confusion_matrix
)


PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_FOLDER = PROJECT_ROOT / "ml" / "models"


def calculate_metrics(y_true, predictions):

    return {
        "accuracy": round(
            float(accuracy_score(y_true, predictions)), 4
        ),

        "precision": round(
            float(precision_score(
                y_true, predictions, zero_division=0
            )), 4
        ),

        "recall": round(
            float(recall_score(
                y_true, predictions, zero_division=0
            )), 4
        ),

        "f1_score": round(
            float(f1_score(
                y_true, predictions, zero_division=0
            )), 4
        ),

        "balanced_accuracy": round(
            float(balanced_accuracy_score(
                y_true, predictions
            )), 4
        ),

        "confusion_matrix": confusion_matrix(
            y_true,
            predictions,
            labels=[0, 1]
        ).tolist()
    }


def evaluate_models():

    results_path = MODEL_FOLDER / "test_results.pkl"

    if not results_path.exists():
        raise FileNotFoundError(
            "Test results not found. Run python -m ml.train first."
        )

    results = joblib.load(results_path)

    y_true = results["Target"].astype(int)

    probabilities = results["Logistic_Probability"].astype(float)

    baseline_predictions = (
        results["Baseline_Prediction"].astype(int)
    )

    # Default classification threshold
    threshold = 0.50

    logistic_predictions = (
        probabilities >= threshold
    ).astype(int)

    logistic_metrics = calculate_metrics(
        y_true,
        logistic_predictions
    )

    baseline_metrics = calculate_metrics(
        y_true,
        baseline_predictions
    )

    evaluation = {

        "sample_count": int(len(y_true)),

        "threshold": threshold,

        "actual_positive_percentage": round(
            float(y_true.mean() * 100), 2
        ),

        "logistic_regression": logistic_metrics,

        "majority_baseline": baseline_metrics

    }

    print("\n===== MODEL EVALUATION =====")

    print("Test records:", len(y_true))

    print("\nLOGISTIC REGRESSION")

    for metric, value in logistic_metrics.items():

        if metric != "confusion_matrix":
            print(f"{metric}: {value * 100:.2f}%")

    print("\nMAJORITY BASELINE")

    for metric, value in baseline_metrics.items():

        if metric != "confusion_matrix":
            print(f"{metric}: {value * 100:.2f}%")

    print("\nConfusion Matrix:")
    print(logistic_metrics["confusion_matrix"])

    return evaluation


if __name__ == "__main__":

    evaluate_models()
