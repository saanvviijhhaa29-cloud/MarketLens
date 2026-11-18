
import pandas as pd

from data.market_data_loader import load_nifty_data


def calculate_rsi(df=None, period=14):

    # 1. Load market data
    if df is None:
        df = load_nifty_data()

    df = df.copy()

    # 2. Calculate price changes
    delta = df["Close"].diff()

    # 3. Separate gains and losses
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    # 4. Calculate average gains and losses
    avg_gain = gain.ewm(
        alpha=1 / period,
        min_periods=period,
        adjust=False
    ).mean()

    avg_loss = loss.ewm(
        alpha=1 / period,
        min_periods=period,
        adjust=False
    ).mean()

    # 5. Calculate Relative Strength
    rs = avg_gain / avg_loss

    # 6. Calculate RSI
    df["RSI"] = 100 - (100 / (1 + rs))

    # Handle zero-loss and zero-gain edge cases
    df.loc[avg_loss == 0, "RSI"] = 100

    both_zero = (avg_gain == 0) & (avg_loss == 0)
    df.loc[both_zero, "RSI"] = 50

    # 7. Identify RSI conditions
    df["RSI_Signal"] = "Neutral"

    df.loc[df["RSI"] > 70, "RSI_Signal"] = "Overbought"
    df.loc[df["RSI"] < 30, "RSI_Signal"] = "Oversold"

    # 8. Display latest result
    latest = df.iloc[-1]

    print("\n===== RSI ANALYSIS =====")
    print(f"RSI ({period}): {latest['RSI']:.2f}")
    print(f"RSI Signal: {latest['RSI_Signal']}")

    return df


if __name__ == "__main__":
    calculate_rsi()
