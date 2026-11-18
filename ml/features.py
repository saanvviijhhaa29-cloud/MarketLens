
import pandas as pd

from data.market_data_loader import load_nifty_data
from indicators.moving_average import calculate_moving_averages
from indicators.rsi import calculate_rsi
from indicators.macd import calculate_macd
from indicators.volatility import calculate_volatility


FEATURE_COLUMNS = [
    "Daily_Return",
    "Return_5D",
    "Return_20D",
    "Close_vs_SMA20",
    "Close_vs_SMA50",
    "Close_vs_EMA20",
    "RSI",
    "MACD_Normalized",
    "MACD_Histogram_Normalized",
    "Volatility_20D"
]


def create_features(df=None):

    # 1. Load historical market data
    if df is None:
        df = load_nifty_data()

    df = df.copy()

    # 2. Calculate technical indicators
    df = calculate_moving_averages(df)
    df = calculate_rsi(df)
    df = calculate_macd(df)
    df = calculate_volatility(df)

    # 3. Calculate historical returns
    df["Daily_Return"] = df["Close"].pct_change()

    df["Return_5D"] = df["Close"].pct_change(5)

    df["Return_20D"] = df["Close"].pct_change(20)

    # 4. Compare closing price with moving averages
    df["Close_vs_SMA20"] = (
        df["Close"] / df["SMA_20"] - 1
    )

    df["Close_vs_SMA50"] = (
        df["Close"] / df["SMA_50"] - 1
    )

    df["Close_vs_EMA20"] = (
        df["Close"] / df["EMA_20"] - 1
    )

    # 5. Normalize MACD values
    df["MACD_Normalized"] = (
        df["MACD"] / df["Close"]
    )

    df["MACD_Histogram_Normalized"] = (
        df["MACD_Histogram"] / df["Close"]
    )

    # 6. Use 20-day rolling volatility
    df["Volatility_20D"] = df["Volatility_20D"]

    # 7. Calculate future five-trading-day return
    df["Future_Return_5D"] = (
        df["Close"].shift(-5) / df["Close"] - 1
    )

    # 8. Create target labels
    # 1 = Positive future return
    # 0 = Zero or negative future return

    df["Target"] = pd.Series(
        pd.NA,
        index=df.index,
        dtype="Int64"
    )

    known_targets = df["Future_Return_5D"].notna()

    df.loc[known_targets, "Target"] = (
        df.loc[known_targets, "Future_Return_5D"] > 0
    ).astype(int)

    # 9. Display feature information
    print("\n===== ML FEATURE ENGINEERING =====")

    print("Total records:", len(df))

    print("Number of features:", len(FEATURE_COLUMNS))

    print("\nFeature columns:")
    for feature in FEATURE_COLUMNS:
        print("-", feature)

    print("\nTarget distribution:")
    print(df["Target"].value_counts(dropna=True))

    print("\nFeature engineering completed.")

    return df


if __name__ == "__main__":

    feature_data = create_features()

    print("\n===== FEATURE DATA PREVIEW =====")

    print(
        feature_data[
            ["Date"] + FEATURE_COLUMNS +
            ["Future_Return_5D", "Target"]
        ].tail(10)
    )
