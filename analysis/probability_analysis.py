
import pandas as pd

from data.market_data_loader import load_nifty_data


def run_probability_analysis(df=None):

    # 1. Load market data
    if df is None:
        df = load_nifty_data()

    df = df.copy()

    # 2. Calculate daily returns
    if "Daily_Return" not in df.columns:
        df["Daily_Return"] = df["Close"].pct_change()

    returns = df["Daily_Return"].dropna()

    # 3. Calculate historical probabilities
    total_days = len(returns)

    positive_days = (returns > 0).sum()
    negative_days = (returns < 0).sum()

    positive_probability = positive_days / total_days * 100
    negative_probability = negative_days / total_days * 100

    # 4. Probability of large daily movements
    above_one_percent = (returns > 0.01).sum()
    below_minus_one_percent = (returns < -0.01).sum()

    probability_above_one = above_one_percent / total_days * 100
    probability_below_minus_one = below_minus_one_percent / total_days * 100

    # 5. Future horizon returns
    # Shift(-5) means the close five trading sessions ahead.
    df["Return_5D"] = df["Close"].shift(-5) / df["Close"] - 1
    df["Return_20D"] = df["Close"].shift(-20) / df["Close"] - 1

    five_day_returns = df["Return_5D"].dropna()
    twenty_day_returns = df["Return_20D"].dropna()

    probability_positive_5d = (
        (five_day_returns > 0).mean() * 100
    )

    probability_positive_20d = (
        (twenty_day_returns > 0).mean() * 100
    )

    # 6. Expected returns
    expected_daily_return = returns.mean() * 100
    expected_5d_return = five_day_returns.mean() * 100
    expected_20d_return = twenty_day_returns.mean() * 100

    # 7. Probability of a positive day after a negative day
    previous_returns = df["Daily_Return"].shift(1)

    after_negative = df.loc[
        previous_returns < 0, "Daily_Return"
    ].dropna()

    probability_positive_after_negative = (
        (after_negative > 0).mean() * 100
        if len(after_negative) > 0 else float("nan")
    )

    # 8. Store results
    results = {
        "Positive Day Probability (%)": positive_probability,
        "Negative Day Probability (%)": negative_probability,
        "Probability Return Above 1% (%)": probability_above_one,
        "Probability Return Below -1% (%)": probability_below_minus_one,
        "Positive 5-Day Return Probability (%)": probability_positive_5d,
        "Positive 20-Day Return Probability (%)": probability_positive_20d,
        "Expected Daily Return (%)": expected_daily_return,
        "Expected 5-Day Return (%)": expected_5d_return,
        "Expected 20-Day Return (%)": expected_20d_return,
        "Positive Day After Negative Day (%)": probability_positive_after_negative
    }

    print("\n===== NIFTY 50 PROBABILITY ANALYSIS =====")

    for metric, value in results.items():
        print(f"{metric}: {value:.4f}")

    return results


if __name__ == "__main__":
    run_probability_analysis()
