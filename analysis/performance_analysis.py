
import pandas as pd

from data.market_data_loader import load_nifty_data


def run_performance_analysis(df=None):

    # 1. Load market data
    if df is None:
        df = load_nifty_data()

    df = df.copy()

    # 2. Ensure Date is datetime
    df["Date"] = pd.to_datetime(df["Date"])

    # 3. Set Date as index
    df = df.set_index("Date").sort_index()

    # 4. Calculate monthly closing prices
    monthly_close = df["Close"].resample("ME").last().dropna()

    # Monthly percentage returns
    monthly_returns = monthly_close.pct_change().dropna() * 100

    # 5. Calculate yearly closing prices
    yearly_close = df["Close"].resample("YE").last().dropna()

    # Yearly percentage returns
    yearly_returns = yearly_close.pct_change().dropna() * 100

    # 6. Monthly statistics
    best_month = monthly_returns.idxmax()
    worst_month = monthly_returns.idxmin()

    positive_months = (monthly_returns > 0).mean() * 100

    average_monthly_return = monthly_returns.mean()

    # 7. Yearly statistics
    best_year = yearly_returns.idxmax()
    worst_year = yearly_returns.idxmin()

    positive_years = (yearly_returns > 0).mean() * 100

    average_yearly_return = yearly_returns.mean()

    # 8. Store results
    results = {
        "Monthly Returns (%)": monthly_returns,
        "Yearly Returns (%)": yearly_returns,
        "Best Month": best_month.strftime("%B %Y"),
        "Best Month Return (%)": monthly_returns.max(),
        "Worst Month": worst_month.strftime("%B %Y"),
        "Worst Month Return (%)": monthly_returns.min(),
        "Positive Months (%)": positive_months,
        "Average Monthly Return (%)": average_monthly_return,
        "Best Year": best_year.year,
        "Best Year Return (%)": yearly_returns.max(),
        "Worst Year": worst_year.year,
        "Worst Year Return (%)": yearly_returns.min(),
        "Positive Years (%)": positive_years,
        "Average Yearly Return (%)": average_yearly_return
    }

    # 9. Display results
    print("\n===== NIFTY 50 PERFORMANCE ANALYSIS =====")

    print("\nMONTHLY PERFORMANCE")
    print(monthly_returns.round(2))

    print("\nYEARLY PERFORMANCE")
    print(yearly_returns.round(2))

    print("\nPERFORMANCE SUMMARY")

    for metric, value in results.items():

        if isinstance(value, pd.Series):
            continue

        if isinstance(value, (int, float)):
            print(f"{metric}: {value:.2f}")
        else:
            print(f"{metric}: {value}")

    return results


if __name__ == "__main__":
    run_performance_analysis()
