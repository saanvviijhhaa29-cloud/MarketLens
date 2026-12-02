
import joblib
from pathlib import Path

from ml.features import create_features, FEATURE_COLUMNS


PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_FOLDER = PROJECT_ROOT / "ml" / "models"

MODEL_PATHS = {
    "Logistic Regression": MODEL_FOLDER / "logistic_regression.pkl",
    "Random Forest": MODEL_FOLDER / "random_forest.pkl",
    "Gradient Boosting": MODEL_FOLDER / "gradient_boosting.pkl"
}

THRESHOLD_PATH = MODEL_FOLDER / "ensemble_threshold.pkl"


def generate_prediction():

    print("\n====================================")
    print("     MARKETLENS ENSEMBLE PREDICTION")
    print("====================================")

    # Check that all model files exist
    for name, path in MODEL_PATHS.items():
        if not path.exists():
            raise FileNotFoundError(
                f"{name} model not found. Run python -m ml.train first."
            )

    if not THRESHOLD_PATH.exists():
        raise FileNotFoundError(
            "Ensemble threshold not found. Run python -m ml.train first."
        )

    # Load models and threshold
    models = {
        name: joblib.load(path)
        for name, path in MODEL_PATHS.items()
    }

    threshold = float(joblib.load(THRESHOLD_PATH))

    # Generate latest features
    df = create_features()

    valid_data = df.dropna(
        subset=FEATURE_COLUMNS
    ).copy()

    if valid_data.empty:
        raise ValueError("No valid feature records available.")

    latest_data = valid_data.iloc[[-1]]
    X_latest = latest_data[FEATURE_COLUMNS]

    # Get predictions from all three models
    individual_results = {}
    positive_probabilities = []

    print("\n===== INDIVIDUAL MODEL PREDICTIONS =====")

    for name, model in models.items():

        prediction = int(model.predict(X_latest)[0])

        probabilities = model.predict_proba(X_latest)[0]

        class_probabilities = dict(
            zip(model.classes_, probabilities)
        )

        positive_probability = float(
            class_probabilities.get(1, 0)
        )

        non_positive_probability = float(
            class_probabilities.get(0, 0)
        )

        positive_probabilities.append(
            positive_probability
        )

        individual_results[name] = {
            "prediction": prediction,
            "positive_probability": positive_probability,
            "non_positive_probability": non_positive_probability
        }

        direction = (
            "POSITIVE" if prediction == 1
            else "NON-POSITIVE"
        )

        print(f"\n{name}")
        print("Direction:", direction)
        print(
            f"Positive probability: "
            f"{positive_probability * 100:.2f}%"
        )
        print(
            f"Non-positive probability: "
            f"{non_positive_probability * 100:.2f}%"
        )

    # Equal-weight soft voting
    ensemble_positive_probability = (
        sum(positive_probabilities) / len(positive_probabilities)
    )

    ensemble_non_positive_probability = (
        1 - ensemble_positive_probability
    )

    # Final ensemble decision
    final_prediction = int(
        ensemble_positive_probability >= threshold
    )

    final_direction = (
        "POSITIVE" if final_prediction == 1
        else "NON-POSITIVE"
    )

    # Count model agreement
    positive_votes = sum(
        result["prediction"] == 1
        for result in individual_results.values()
    )

    non_positive_votes = len(models) - positive_votes

    agreement = (
        "All models agree"
        if positive_votes == 3 or non_positive_votes == 3
        else f"{positive_votes} out of 3 models predict positive"
    )

    latest_date = latest_data["Date"].iloc[0]

    print("\n===== FINAL ENSEMBLE PREDICTION =====")
    print("Date:", latest_date.date())
    print("Final direction:", final_direction)

    print(
        f"Combined positive probability: "
        f"{ensemble_positive_probability * 100:.2f}%"
    )

    print(
        f"Combined non-positive probability: "
        f"{ensemble_non_positive_probability * 100:.2f}%"
    )

    print("Decision threshold:", threshold)
    print("Model agreement:", agreement)

    print("\nDisclaimer:")
    print(
        "This is an experimental five-session market "
        "direction estimate, not a guaranteed forecast "
        "or investment recommendation."
    )

    print("\nPrediction generated successfully.")

    return {
        "date": latest_date.strftime("%Y-%m-%d"),
        "prediction": final_prediction,
        "direction": final_direction,
        "positive_probability": round(
            ensemble_positive_probability, 4
        ),
        "non_positive_probability": round(
            ensemble_non_positive_probability, 4
        ),
        "threshold": threshold,
        "positive_votes": positive_votes,
        "non_positive_votes": non_positive_votes,
        "agreement": agreement,
        "individual_models": individual_results
    }


if __name__ == "__main__":
    generate_prediction()
