
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

from ml.features import create_features, FEATURE_COLUMNS


def validate_model():

    df = create_features()

    df = df.dropna(
        subset=FEATURE_COLUMNS + ["Target"]
    ).copy()

    df["Target"] = df["Target"].astype(int)
    df = df.sort_values("Date").reset_index(drop=True)

    total_records = len(df)

    initial_train_size = int(total_records * 0.60)

    remaining_records = total_records - initial_train_size
    test_size = remaining_records // 5

    print("\n===== WALK-FORWARD VALIDATION =====")
    print("Total records:", total_records)
    print("Initial training size:", initial_train_size)
    print("Number of folds: 5")

    for fold in range(5):

        test_start = initial_train_size + fold * test_size

        if fold == 4:
            test_end = total_records
        else:
            test_end = test_start + test_size

        # Keep a five-observation gap
        train_end = test_start - 5

        train_df = df.iloc[:train_end].copy()
        test_df = df.iloc[test_start:test_end].copy()

        X_train = train_df[FEATURE_COLUMNS]
        y_train = train_df["Target"]

        X_test = test_df[FEATURE_COLUMNS]
        y_test = test_df["Target"]

        model = Pipeline([
            ("scaler", StandardScaler()),
            (
                "model",
                LogisticRegression(
                    max_iter=1000,
                    random_state=42
                )
            )
        ])

        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        baseline_class = int(y_train.mode().iloc[0])

        baseline_predictions = [
            baseline_class
        ] * len(y_test)

        print(f"\n===== FOLD {fold + 1} =====")

        print(
            "Training period:",
            train_df["Date"].min().date(),
            "to",
            train_df["Date"].max().date()
        )

        print(
            "Testing period:",
            test_df["Date"].min().date(),
            "to",
            test_df["Date"].max().date()
        )

        print(
            "Training positive rate:",
            round(y_train.mean() * 100, 2),
            "%"
        )

        print(
            "Testing positive rate:",
            round(y_test.mean() * 100, 2),
            "%"
        )

        print("\nLogistic Regression:")
        print(
            "Accuracy:",
            round(accuracy_score(y_test, predictions) * 100, 2),
            "%"
        )

        print(
            "Balanced Accuracy:",
            round(
                balanced_accuracy_score(y_test, predictions) * 100,
                2
            ),
            "%"
        )

        print(
            "Precision:",
            round(
                precision_score(
                    y_test, predictions, zero_division=0
                ) * 100,
                2
            ),
            "%"
        )

        print(
            "Recall:",
            round(
                recall_score(
                    y_test, predictions, zero_division=0
                ) * 100,
                2
            ),
            "%"
        )

        print(
            "F1 Score:",
            round(
                f1_score(
                    y_test, predictions, zero_division=0
                ) * 100,
                2
            ),
            "%"
        )

        print("\nTraining-majority baseline:")
        print(
            "Accuracy:",
            round(
                accuracy_score(y_test, baseline_predictions) * 100,
                2
            ),
            "%"
        )

        print(
            "Balanced Accuracy:",
            round(
                balanced_accuracy_score(
                    y_test, baseline_predictions
                ) * 100,
                2
            ),
            "%"
        )


if __name__ == "__main__":
    validate_model()
