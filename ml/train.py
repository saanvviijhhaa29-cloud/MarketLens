
import joblib
from pathlib import Path

from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score

from ml.features import create_features, FEATURE_COLUMNS


PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_FOLDER = PROJECT_ROOT / "ml" / "models"
MODEL_FOLDER.mkdir(parents=True, exist_ok=True)


def train_models(df=None):

    if df is None:
        df = create_features()

    df = df.copy()
    df = df.dropna(subset=FEATURE_COLUMNS + ["Target"]).copy()
    df["Target"] = df["Target"].astype(int)

    split_index = int(len(df) * 0.80)

    train_df = df.iloc[:split_index - 5].copy()
    test_df = df.iloc[split_index:].copy()

    X_train = train_df[FEATURE_COLUMNS]
    y_train = train_df["Target"]

    X_test = test_df[FEATURE_COLUMNS]
    y_test = test_df["Target"]

    print("\n===== LOGISTIC REGRESSION TRAINING =====")
    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(
            max_iter=1000,
            random_state=42
        ))
    ])

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    probabilities = model.predict_proba(X_test)[:, 1]

    accuracy = accuracy_score(y_test, predictions)

    joblib.dump(
        model,
        MODEL_FOLDER / "logistic_model.pkl"
    )

    baseline_class = int(y_train.mode().iloc[0])

    test_results = test_df[["Date", "Target"]].copy()
    test_results["Logistic_Prediction"] = predictions
    test_results["Logistic_Probability"] = probabilities
    test_results["Baseline_Prediction"] = baseline_class

    joblib.dump(
        test_results,
        MODEL_FOLDER / "test_results.pkl"
    )

    print("\n===== TRAINING RESULTS =====")
    print(f"Logistic Regression Accuracy: {accuracy * 100:.2f}%")
    print("\nLogistic Regression model saved successfully.")

    return model


if __name__ == "__main__":
    train_models()

