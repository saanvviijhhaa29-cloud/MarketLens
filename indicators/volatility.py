
import numpy as np
import pandas as pd

from data.market_data_loader import load_nifty_data


def calculate_volatility(df=None):

    # 1. Load market data
    if df is None:
        df = load_nifty_data()

    df = df.copy()

    # 2. Calculate daily returns
    df["Daily_Return"] = df["Close"].pct_change()

    # 3. Calculate rolling standard deviation
    df["Volatility_20D"] = (
        df["Daily_Return"].rolling(window=20).std()
    )

    df["Volatility_50D"] = (
        df["Daily_Return"].rolling(window=50).std()
    )

    # 4. Annualise volatility
    df["Annualised_Volatility_20D"] = (
        df["Volatility_20D"] * np.sqrt(252) * 100
    )

    df["Annualised_Volatility_50D"] = (
        df["Volatility_50D"] * np.sqrt(252) * 100
    )

    # 5. Calculate Bollinger Bands
    df["BB_Middle"] = (
        df["Close"].rolling(window=20).mean()
    )

    rolling_std = df["Close"].rolling(window=20).std()

    df["BB_Upper"] = df["BB_Middle"] + (2 * rolling_std)

    df["BB_Lower"] = df["BB_Middle"] - (2 * rolling_std)

    # 6. Display latest values
    latest = df.iloc[-1]

    print("\n===== VOLATILITY ANALYSIS =====")

    print(
        f"20-Day Annualised Volatility: "
        f"{latest['Annualised_Volatility_20D']:.2f}%"
    )

    print(
        f"50-Day Annualised Volatility: "
        f"{latest['Annualised_Volatility_50D']:.2f}%"
    )

    print(f"Bollinger Upper Band: {latest['BB_Upper']:.2f}")
    print(f"Bollinger Middle Band: {latest['BB_Middle']:.2f}")
    print(f"Bollinger Lower Band: {latest['BB_Lower']:.2f}")

    return df


if __name__ == "__main__":
    calculate_volatility()
