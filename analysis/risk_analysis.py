
import numpy as np
import pandas as pd

from data.market_data_loader import load_nifty_data


def run_risk_analysis(df=None):

    # 1. Load market data if not supplied
    if df is None:
        df = load_nifty_data()

    df = df.copy()

    # 2. Calculate daily returns
    if "Daily_Return" not in df.columns:
        df["Daily_Return"] = df["Close"].pct_change()

    returns = df["Daily_Return"].dropna()

    # 3. Daily volatility
    daily_volatility = returns.std()

    # 4. Annualised volatility
    annualised_volatility = daily_volatility * np.sqrt(252)

    # 5. Maximum drawdown
    rolling_max = df["Close"].cummax()

    drawdown = (df["Close"] / rolling_max) - 1

    maximum_drawdown = drawdown.min()

    # 6. Downside deviation
    downside_returns = np.minimum(returns, 0)

    downside_deviation = np.sqrt(
    (downside_returns ** 2).mean()
)

    # 7. Annualised average return
    annualised_return = returns.mean() * 252

    # 8. Sharpe ratio
    risk_free_rate = 0.0

    sharpe_ratio = (
        (annualised_return - risk_free_rate)
        / annualised_volatility
        if annualised_volatility != 0 else np.nan
    )

    # 9. Sortino ratio
    annualised_downside_deviation = downside_deviation * np.sqrt(252)

    sortino_ratio = (
        (annualised_return - risk_free_rate)
        / annualised_downside_deviation
        if annualised_downside_deviation != 0 else np.nan
    )

    # 10. Best and worst trading days
    best_day = returns.max() * 100
    worst_day = returns.min() * 100

    # 11. Display results
    results = {
        "Daily Volatility (%)": daily_volatility * 100,
        "Annualised Volatility (%)": annualised_volatility * 100,
        "Maximum Drawdown (%)": maximum_drawdown * 100,
        "Downside Deviation (%)": downside_deviation * 100,
        "Sharpe Ratio": sharpe_ratio,
        "Sortino Ratio": sortino_ratio,
        "Best Trading Day (%)": best_day,
        "Worst Trading Day (%)": worst_day
    }

    print("\n===== NIFTY 50 RISK ANALYSIS =====")

    for metric, value in results.items():
        print(f"{metric}: {value:.4f}")

    return results


if __name__ == "__main__":
    run_risk_analysis()
