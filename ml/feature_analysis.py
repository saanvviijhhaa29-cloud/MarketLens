
import pandas as pd

from ml.features import create_features, FEATURE_COLUMNS
from ml.regime_features import add_regime_features


REGIME_COLUMNS = [
    "Above_SMA50",
    "Above_SMA200",
    "Momentum_5D_vs_20D",
    "High_Volatility",
    "Bollinger_Position"
]


def analyze_features():

    df = create_features()
    df = add_regime_features(df)

    all_features = FEATURE_COLUMNS + REGIME_COLUMNS

    df = df.dropna(
        subset=all_features + ["Target"]
    ).copy()

    df["Target"] = df["Target"].astype(int)

    # Feature correlation

    print("\n===== FEATURE CORRELATION WITH TARGET =====")

    correlations = (
        df[all_features + ["Target"]]
        .corr()["Target"]
        .drop("Target")
        .sort_values(ascending=False)
    )

    print(correlations.round(4))

    # Feature statistics

    print("\n===== NEW FEATURE STATISTICS =====")
    print(df[REGIME_COLUMNS].describe().round(4))

    # Missing values

    print("\n===== MISSING VALUES =====")
    print(df[all_features].isnull().sum())

    # Overall target distribution

    print("\n===== OVERALL TARGET DISTRIBUTION =====")
    print(
        (df["Target"].value_counts(normalize=True) * 100).round(2)
    )

    # Chronological train/test distribution

    split_index = int(len(df) * 0.80)

    train_df = df.iloc[:split_index - 5]
    test_df = df.iloc[split_index:]

    print("\n===== TRAINING TARGET DISTRIBUTION =====")
    print(
        (train_df["Target"].value_counts(normalize=True) * 100).round(2)
    )

    print("\n===== TESTING TARGET DISTRIBUTION =====")
    print(
        (test_df["Target"].value_counts(normalize=True) * 100).round(2)
    )


if __name__ == "__main__":
    analyze_features()
