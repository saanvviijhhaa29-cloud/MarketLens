
import numpy as np

from data.market_data_loader import load_nifty_data


def run_market_analysis():

    # 1. Load centralised NIFTY 50 data
    df = load_nifty_data()

    # 2. Calculate daily returns
    df["Daily_Return"] = df["Close"].pct_change()

    # 3. Calculate moving averages
    df["MA_50"] = df["Close"].rolling(window=50).mean()
    df["MA_200"] = df["Close"].rolling(window=200).mean()

    # 4. Calculate drawdown
    rolling_max = df["Close"].cummax()

    df["Drawdown_%"] = (
        (df["Close"] - rolling_max) / rolling_max
    ) * 100

    # 5. Calculate statistical measures
    daily_returns = df["Daily_Return"].dropna()

    mean_return = daily_returns.mean()
    variance = daily_returns.var()
    standard_deviation = daily_returns.std()

    annualised_volatility = standard_deviation * np.sqrt(252) * 100

    # 6. Calculate market performance
    start_date = df["Date"].min()
    end_date = df["Date"].max()

    start_close = df.iloc[0]["Close"]
    end_close = df.iloc[-1]["Close"]

    total_return = ((end_close - start_close) / start_close) * 100

    years = (end_date - start_date).days / 365.25

    cagr = (
        ((end_close / start_close) ** (1 / years)) - 1
    ) * 100

    # 7. Calculate maximum drawdown
    max_drawdown = df["Drawdown_%"].min()

    # 8. Display results
    print("\n===== NIFTY 50 MARKET ANALYSIS =====")

    print("\nMARKET OVERVIEW")
    print("Analysis Period:", start_date.date(), "to", end_date.date())
    print("Trading Sessions:", len(df))
    print("Starting Index Value:", start_close)
    print("Ending Index Value:", end_close)

    print("\nMARKET PERFORMANCE")
    print(f"Total Return: {total_return:.2f}%")
    print(f"CAGR: {cagr:.2f}%")

    print("\nSTATISTICAL ANALYSIS")
    print(f"Mean Daily Return: {mean_return * 100:.4f}%")
    print(f"Daily Return Variance: {variance:.8f}")
    print(f"Daily Standard Deviation: {standard_deviation * 100:.4f}%")
    print(f"Annualised Volatility: {annualised_volatility:.2f}%")

    print("\nRISK ANALYSIS")
    print(f"Maximum Drawdown: {max_drawdown:.2f}%")

    print("\nTECHNICAL OVERVIEW")
    print("50-Day Moving Average:", df["MA_50"].iloc[-1])
    print("200-Day Moving Average:", df["MA_200"].iloc[-1])

    return df


if __name__ == "__main__":
    market_df = run_market_analysis()
