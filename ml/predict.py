
import joblib
from pathlib import Path

from ml.features import create_features, FEATURE_COLUMNS


PROJECT_ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    PROJECT_ROOT / "ml" / "models" / "logistic_model.pkl"
)


def generate_prediction():

    print("\n====================================")
    print("       MARKETLENS ML PREDICTION")
    print("====================================")

    # Check whether the trained model exists
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Trained Logistic Regression model not found. "
            "Run python -m ml.train first."
        )

    # Load trained model
    model = joblib.load(MODEL_PATH)

    # Generate latest features
    df = create_features()

    # Select the latest row with complete features
    valid_data = df.dropna(
        subset=FEATURE_COLUMNS
    ).copy()

    latest_data = valid_data.iloc[[-1]]

    X_latest = latest_data[FEATURE_COLUMNS]

    # Generate prediction
    prediction = int(model.predict(X_latest)[0])

    probabilities = model.predict_proba(X_latest)[0]

    # Identify the probability for each class
    class_probabilities = dict(
        zip(model.classes_, probabilities)
    )

    positive_probability = class_probabilities.get(1, 0)
    non_positive_probability = class_probabilities.get(0, 0)

    # Display results
    latest_date = latest_data["Date"].iloc[0]

    print("\n===== LATEST MARKET DATA =====")
    print("Date:", latest_date.date())

    print("\n===== MODEL PREDICTION =====")

    if prediction == 1:
        print("Predicted Direction: POSITIVE")
    else:
        print("Predicted Direction: NON-POSITIVE")

    print(
        f"Positive Return Probability: "
        f"{positive_probability * 100:.2f}%"
    )

    print(
        f"Non-Positive Return Probability: "
        f"{non_positive_probability * 100:.2f}%"
    )

    print("\n===== INTERPRETATION =====")
    print(
        "The model estimates the probability that "
        "the Nifty 50 closing price five trading "
        "sessions later will be higher than the "
        "latest closing price."
    )

    print(
        "\nDisclaimer: This is an experimental model "
        "estimate, not a guaranteed forecast or "
        "investment recommendation."
    )

    print("\nPrediction generated successfully.")

    return {
        "date": latest_date.strftime("%Y-%m-%d"),
        "prediction": prediction,
        "positive_probability": round(
            float(positive_probability), 4
        ),
        "non_positive_probability": round(
            float(non_positive_probability), 4
        )
    }


if __name__ == "__main__":
    generate_prediction()
