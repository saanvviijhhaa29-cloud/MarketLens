
import pandas as pd

from ml.features import create_features


def analyze_market_regimes():

    df = create_features()

    df = df.dropna(subset=["Target"]).copy()
    df["Target"] = df["Target"].astype(int)

    # Extract year
    df["Year"] = df["Date"].dt.year

    # Year-wise target distribution
    print("\n===== YEAR-WISE MARKET REGIME ANALYSIS =====")

    yearly = df.groupby("Year").agg(
        Total_Observations=("Target", "count"),
        Positive_Return_Rate=("Target", "mean")
    )

    yearly["Positive_Return_Rate"] *= 100
    yearly["Non_Positive_Return_Rate"] = (
        100 - yearly["Positive_Return_Rate"]
    )

    print(yearly.round(2))

    # Rolling 100-session positive return probability
    df["Rolling_Positive_Rate"] = (
        df["Target"].rolling(100).mean() * 100
    )

    print("\n===== RECENT 100-SESSION POSITIVE RETURN RATE =====")

    print(
        df[["Date", "Rolling_Positive_Rate"]]
        .tail(15)
        .to_string(index=False)
    )

    # Chronological split
    split_index = int(len(df) * 0.80)

    train_df = df.iloc[:split_index - 5]
    test_df = df.iloc[split_index:]

    print("\n===== TRAINING AND TESTING PERIOD =====")

    print(
        "Training period:",
        train_df["Date"].min(),
        "to",
        train_df["Date"].max()
    )

    print(
        "Testing period:",
        test_df["Date"].min(),
        "to",
        test_df["Date"].max()
    )

    print(
        "\nTraining positive-return rate:",
        round(train_df["Target"].mean() * 100, 2),
        "%"
    )

    print(
        "Testing positive-return rate:",
        round(test_df["Target"].mean() * 100, 2),
        "%"
    )


if __name__ == "__main__":
    analyze_market_regimes()
