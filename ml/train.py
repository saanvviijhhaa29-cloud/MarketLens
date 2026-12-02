
import joblib
from pathlib import Path

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, balanced_accuracy_score

from ml.features import create_features, FEATURE_COLUMNS


PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_FOLDER = PROJECT_ROOT / "ml" / "models"
MODEL_FOLDER.mkdir(parents=True, exist_ok=True)


def train_models(df=None):

    print("\n====================================")
    print("       MARKETLENS MODEL TRAINING")
    print("====================================")

    if df is None:
        df = create_features()

    df = df.copy()

    df = df.dropna(
        subset=FEATURE_COLUMNS + ["Target"]
    ).copy()

    df["Target"] = df["Target"].astype(int)

    # Chronological 70 / 15 / 15 split
    total = len(df)

    train_end = int(total * 0.70)
    validation_end = int(total * 0.85)

    train_df = df.iloc[:train_end - 10].copy()
    validation_df = df.iloc[train_end:validation_end - 5].copy()
    test_df = df.iloc[validation_end:].copy()

    print("\n===== DATA SPLIT =====")
    print("Training records:", len(train_df))
    print("Validation records:", len(validation_df))
    print("Testing records:", len(test_df))

    X_train = train_df[FEATURE_COLUMNS]
    y_train = train_df["Target"]

    X_validation = validation_df[FEATURE_COLUMNS]
    y_validation = validation_df["Target"]

    X_test = test_df[FEATURE_COLUMNS]
    y_test = test_df["Target"]

    models = {

        "Logistic Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("model", LogisticRegression(
                max_iter=1000,
                random_state=42
            ))
        ]),

        "Random Forest": RandomForestClassifier(
            n_estimators=300,
            max_depth=5,
            min_samples_split=10,
            min_samples_leaf=5,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1
        ),

        "Gradient Boosting": GradientBoostingClassifier(
            n_estimators=100,
            learning_rate=0.03,
            max_depth=2,
            min_samples_leaf=10,
            random_state=42
        )
    }

    validation_probabilities = {}
    test_probabilities = {}

    print("\n===== MODEL TRAINING =====")

    for name, model in models.items():

        print("\nTraining:", name)

        model.fit(X_train, y_train)

        validation_probabilities[name] = (
            model.predict_proba(X_validation)[:, 1]
        )

        test_probabilities[name] = (
            model.predict_proba(X_test)[:, 1]
        )

        joblib.dump(
            model,
            MODEL_FOLDER / (
                name.lower().replace(" ", "_") + ".pkl"
            )
        )

    # Equal-weight soft voting
    validation_ensemble = sum(
        validation_probabilities.values()
    ) / len(validation_probabilities)

    test_ensemble = sum(
        test_probabilities.values()
    ) / len(test_probabilities)

    # Select threshold using validation balanced accuracy
    best_threshold = 0.50
    best_score = -1

    for threshold in [i / 100 for i in range(30, 71)]:

        predictions = (
            validation_ensemble >= threshold
        ).astype(int)

        score = balanced_accuracy_score(
            y_validation,
            predictions
        )

        if score > best_score:
            best_score = score
            best_threshold = threshold

    # Evaluate individual models and ensemble
    print("\n===== VALIDATION RESULTS =====")

    for name, probabilities in validation_probabilities.items():

        predictions = (probabilities >= 0.50).astype(int)

        print(
            name,
            "| Accuracy:",
            round(accuracy_score(y_validation, predictions) * 100, 2),
            "%",
            "| Balanced Accuracy:",
            round(balanced_accuracy_score(y_validation, predictions) * 100, 2),
            "%"
        )

    print("\n===== TEST RESULTS =====")

    for name, probabilities in test_probabilities.items():

        predictions = (
            probabilities >= 0.50
        ).astype(int)

        print(
            name,
            "| Accuracy:",
            round(accuracy_score(y_test, predictions) * 100, 2),
            "%",
            "| Balanced Accuracy:",
            round(balanced_accuracy_score(y_test, predictions) * 100, 2),
            "%"
        )

    # Final ensemble test prediction
    ensemble_predictions = (
        test_ensemble >= best_threshold
    ).astype(int)

    ensemble_accuracy = accuracy_score(
        y_test,
        ensemble_predictions
    )

    ensemble_balanced_accuracy = balanced_accuracy_score(
        y_test,
        ensemble_predictions
    )

    print("\n===== ENSEMBLE RESULTS =====")
    print("Selected threshold:", best_threshold)

    print(
        "Validation balanced accuracy:",
        round(best_score * 100, 2),
        "%"
    )

    print(
        "Test accuracy:",
        round(ensemble_accuracy * 100, 2),
        "%"
    )

    print(
        "Test balanced accuracy:",
        round(ensemble_balanced_accuracy * 100, 2),
        "%"
    )

    # Save threshold
    joblib.dump(
        best_threshold,
        MODEL_FOLDER / "ensemble_threshold.pkl"
    )

    # Save test predictions for evaluation
    test_results = test_df[
        ["Date", "Target"]
    ].copy()

    for name, probabilities in test_probabilities.items():

        column = name.lower().replace(" ", "_")

        test_results[column + "_probability"] = probabilities

    test_results["ensemble_probability"] = test_ensemble

    test_results["ensemble_prediction"] = ensemble_predictions

    joblib.dump(
        test_results,
        MODEL_FOLDER / "ensemble_test_results.pkl"
    )

    print("\n====================================")
    print("          TRAINING COMPLETE")
    print("====================================")

    print("All three models saved successfully.")
    print("Ensemble threshold saved successfully.")

    return models


if __name__ == "__main__":
    train_models()
