
import pandas as pd

from data.market_data_loader import load_nifty_data
from indicators.moving_average import calculate_moving_averages
from indicators.rsi import calculate_rsi
from indicators.macd import calculate_macd
from indicators.volatility import calculate_volatility


FEATURE_COLUMNS = [
    "Daily_Return",
    "Return_5D",
    "Return_10D",
    "Return_20D",
    "Close_vs_SMA20",
    "Close_vs_SMA50",
    "Close_vs_EMA20",
    "RSI",
    "MACD_Normalized",
    "MACD_Histogram_Normalized",
    "Volatility_20D",
    "Volatility_5D",
    "Momentum_5D",
    "Momentum_10D",
    "Momentum_20D",
    "High_Low_Range",
    "Volume_Change"
]


def create_features(df=None):

    if df is None:
        df = load_nifty_data()

    df = df.copy()

    # Technical indicators
    df = calculate_moving_averages(df)
    df = calculate_rsi(df)
    df = calculate_macd(df)
    df = calculate_volatility(df)

    # Returns
    df["Daily_Return"] = df["Close"].pct_change()
    df["Return_5D"] = df["Close"].pct_change(5)
    df["Return_10D"] = df["Close"].pct_change(10)
    df["Return_20D"] = df["Close"].pct_change(20)

    # Moving average relationships
    df["Close_vs_SMA20"] = (
        df["Close"] / df["SMA_20"] - 1
    )

    df["Close_vs_SMA50"] = (
        df["Close"] / df["SMA_50"] - 1
    )

    df["Close_vs_EMA20"] = (
        df["Close"] / df["EMA_20"] - 1
    )

    # MACD
    df["MACD_Normalized"] = (
        df["MACD"] / df["Close"]
    )

    df["MACD_Histogram_Normalized"] = (
        df["MACD_Histogram"] / df["Close"]
    )

    # Volatility
    df["Volatility_20D"] = df["Volatility_20D"]

    df["Volatility_5D"] = (
        df["Daily_Return"].rolling(5).std()
    )

    # Momentum
    df["Momentum_5D"] = (
        df["Close"] / df["Close"].shift(5) - 1
    )

    df["Momentum_10D"] = (
        df["Close"] / df["Close"].shift(10) - 1
    )

    df["Momentum_20D"] = (
        df["Close"] / df["Close"].shift(20) - 1
    )

    # Daily high-low price range
    if "High" in df.columns and "Low" in df.columns:
        df["High_Low_Range"] = (
            (df["High"] - df["Low"]) / df["Close"]
        )
    else:
        df["High_Low_Range"] = 0

    # Volume change, if volume data exists
    if "Volume" in df.columns:
        df["Volume_Change"] = (
            df["Volume"].pct_change()
        )
    else:
        df["Volume_Change"] = 0

    # Five-trading-session future return
    df["Future_Return_5D"] = (
        df["Close"].shift(-5) / df["Close"] - 1
    )

    # Target:
    # 1 = Positive return
    # 0 = Non-positive return
    df["Target"] = pd.Series(
        pd.NA,
        index=df.index,
        dtype="Int64"
    )

    known_targets = df["Future_Return_5D"].notna()

    df.loc[known_targets, "Target"] = (
        df.loc[known_targets, "Future_Return_5D"] > 0
    ).astype(int)

    print("\n===== FEATURE ENGINEERING =====")
    print("Total features:", len(FEATURE_COLUMNS))
    print("Feature columns:", FEATURE_COLUMNS)
    print("Total records:", len(df))
    print("Usable feature records:",
          df.dropna(subset=FEATURE_COLUMNS).shape[0])

    print("\n===== TARGET DISTRIBUTION =====")
    print(df["Target"].value_counts(dropna=True))

    return df
