
import pandas as pd

from data.market_data_loader import load_nifty_data


def calculate_moving_averages(df=None):

    # 1. Load market data
    if df is None:
        df = load_nifty_data()

    df = df.copy()

    # 2. Calculate Simple Moving Averages
    df["SMA_20"] = df["Close"].rolling(window=20).mean()
    df["SMA_50"] = df["Close"].rolling(window=50).mean()
    df["SMA_100"] = df["Close"].rolling(window=100).mean()
    df["SMA_200"] = df["Close"].rolling(window=200).mean()

    # 3. Calculate Exponential Moving Averages
    df["EMA_20"] = df["Close"].ewm(
        span=20,
        adjust=False
    ).mean()

    df["EMA_50"] = df["Close"].ewm(
        span=50,
        adjust=False
    ).mean()

    # 4. Display latest values
    latest = df.iloc[-1]

    results = {
        "SMA_20": latest["SMA_20"],
        "SMA_50": latest["SMA_50"],
        "SMA_100": latest["SMA_100"],
        "SMA_200": latest["SMA_200"],
        "EMA_20": latest["EMA_20"],
        "EMA_50": latest["EMA_50"]
    }

    print("\n===== MOVING AVERAGES =====")

    for indicator, value in results.items():
        print(f"{indicator}: {value:.2f}")

    return df


if __name__ == "__main__":
    calculate_moving_averages()
