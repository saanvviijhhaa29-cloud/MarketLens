
import pandas as pd

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

from data.market_data_loader import load_nifty_data
from ml.features import create_features, FEATURE_COLUMNS


def predict_for_historical_date(selected_date):

    # Load NIFTY 50 historical data
    df = load_nifty_data()

    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values("Date").reset_index(drop=True)

    selected_date = pd.to_datetime(selected_date)

    # Check whether selected date exists
    matching = df[df["Date"] == selected_date]

    if matching.empty:
        raise ValueError(
            "Selected date is not available in the dataset."
        )

    selected_position = matching.index[0]

    # Use only data available up to selected date
    historical_data = df.iloc[
        :selected_position + 1
    ].copy()

    # Generate features
    feature_data = create_features(historical_data)

    # Prepare training data
    training_data = feature_data.dropna(
        subset=FEATURE_COLUMNS + ["Target"]
    ).copy()

    # Get selected date features
    selected_data = feature_data[
        feature_data["Date"] == selected_date
    ].dropna(subset=FEATURE_COLUMNS)

    if selected_data.empty:
        raise ValueError(
            "Insufficient historical data to calculate features."
        )

    if len(training_data) < 60:
        raise ValueError(
            "Not enough historical records to train the models."
        )

    X_train = training_data[FEATURE_COLUMNS]
    y_train = training_data["Target"].astype(int)

    if y_train.nunique() < 2:
        raise ValueError(
            "Training data contains only one target class."
        )

    X_selected = selected_data[FEATURE_COLUMNS]

    # Define all three models
    models = {

        "Logistic Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(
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

    individual_results = {}
    positive_probabilities = []

    # Train and predict using all three models
    for name, model in models.items():

        model.fit(X_train, y_train)

        probabilities = model.predict_proba(
            X_selected
        )[0]

        probability_map = dict(
            zip(model.classes_, probabilities)
        )

        positive_probability = float(
            probability_map.get(1, 0)
        )

        non_positive_probability = float(
            probability_map.get(0, 0)
        )

        prediction = int(
            positive_probability >= 0.50
        )

        positive_probabilities.append(
            positive_probability
        )

        individual_results[name] = {
            "prediction": prediction,

            "direction": (
                "Positive" if prediction == 1
                else "Non-Positive"
            ),

            "positive_probability": round(
                positive_probability, 4
            ),

            "non_positive_probability": round(
                non_positive_probability, 4
            )
        }

    # Equal-weight soft voting
    ensemble_positive_probability = (
        sum(positive_probabilities)
        / len(positive_probabilities)
    )

    ensemble_non_positive_probability = (
        1 - ensemble_positive_probability
    )

    # Use neutral 0.50 threshold for historical predictions.
    # Do not use the full-dataset threshold because it could
    # contain information from dates after the selected date.
    threshold = 0.50

    prediction = int(
        ensemble_positive_probability >= threshold
    )

    # Count model agreement
    positive_votes = sum(
        result["prediction"] == 1
        for result in individual_results.values()
    )

    non_positive_votes = (
        len(models) - positive_votes
    )

    agreement = (
        "All models agree"
        if positive_votes == 3 or non_positive_votes == 3
        else "Models disagree"
    )

    # Actual future return is used only for comparison.
    # It is never used for training or prediction.
    actual_return = None
    actual_direction = None

    future_position = selected_position + 5

    if future_position < len(df):

        current_close = float(
            df.iloc[selected_position]["Close"]
        )

        future_close = float(
            df.iloc[future_position]["Close"]
        )

        actual_return = (
            (future_close / current_close) - 1
        ) * 100

        actual_direction = int(
            actual_return > 0
        )

    return {

        "date": selected_date.strftime("%Y-%m-%d"),

        "direction": (
            "Positive" if prediction == 1
            else "Non-Positive"
        ),

        "prediction": prediction,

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

        "individual_models": individual_results,

        "actual_return_5d": (
            round(actual_return, 2)
            if actual_return is not None
            else None
        ),

        "actual_direction": actual_direction,

        "training_records": len(training_data),

        "prediction_horizon": 5
    }
