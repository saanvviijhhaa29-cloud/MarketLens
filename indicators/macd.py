
import pandas as pd

from data.market_data_loader import load_nifty_data


def calculate_macd(df=None):

    # 1. Load market data
    if df is None:
        df = load_nifty_data()

    df = df.copy()

    # 2. Calculate 12-day EMA
    ema_12 = df["Close"].ewm(
        span=12,
        adjust=False
    ).mean()

    # 3. Calculate 26-day EMA
    ema_26 = df["Close"].ewm(
        span=26,
        adjust=False
    ).mean()

    # 4. Calculate MACD Line
    df["MACD"] = ema_12 - ema_26

    # 5. Calculate Signal Line (9-day EMA of MACD)
    df["MACD_Signal"] = df["MACD"].ewm(
        span=9,
        adjust=False
    ).mean()

    # 6. Calculate MACD Histogram
    df["MACD_Histogram"] = (
        df["MACD"] - df["MACD_Signal"]
    )

    # 7. Identify crossover signals
    previous_macd = df["MACD"].shift(1)
    previous_signal = df["MACD_Signal"].shift(1)

    df["MACD_Trend"] = "Neutral"

    bullish = (
        (previous_macd <= previous_signal) &
        (df["MACD"] > df["MACD_Signal"])
    )

    bearish = (
        (previous_macd >= previous_signal) &
        (df["MACD"] < df["MACD_Signal"])
    )

    df.loc[bullish, "MACD_Trend"] = "Bullish Crossover"
    df.loc[bearish, "MACD_Trend"] = "Bearish Crossover"

    # 8. Display latest values
    latest = df.iloc[-1]

    print("\n===== MACD ANALYSIS =====")
    print(f"MACD Line: {latest['MACD']:.2f}")
    print(f"Signal Line: {latest['MACD_Signal']:.2f}")
    print(f"Histogram: {latest['MACD_Histogram']:.2f}")
    print(f"Trend: {latest['MACD_Trend']}")

    return df


if __name__ == "__main__":
    calculate_macd()
