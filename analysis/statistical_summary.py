
import pandas as pd

from analysis.market_analysis import run_market_analysis
from analysis.risk_analysis import run_risk_analysis
from analysis.probability_analysis import run_probability_analysis
from analysis.performance_analysis import run_performance_analysis


def run_statistical_summary():

    print("\n====================================")
    print("       MARKETLENS ANALYSIS")
    print("====================================")

    # 1. Run market analysis and get processed data
    df = run_market_analysis()

    # 2. Run risk analysis
    risk_results = run_risk_analysis(df)

    # 3. Run probability analysis
    probability_results = run_probability_analysis(df)

    # 4. Run monthly and yearly performance
    performance_results = run_performance_analysis(df)

    # 5. Calculate consolidated market statistics
    returns = df["Daily_Return"].dropna()

    start_close = df["Close"].iloc[0]
    end_close = df["Close"].iloc[-1]

    total_return = (
        (end_close / start_close) - 1
    ) * 100

    years = (
        df["Date"].iloc[-1] - df["Date"].iloc[0]
    ).days / 365.25

    cagr = (
        ((end_close / start_close) ** (1 / years)) - 1
    ) * 100

    market_results = {
        "Starting Index Value": start_close,
        "Ending Index Value": end_close,
        "Total Return (%)": total_return,
        "CAGR (%)": cagr,
        "Mean Daily Return (%)": returns.mean() * 100,
        "Daily Return Standard Deviation (%)": returns.std() * 100,
        "Trading Sessions": len(df)
    }

    # 6. Combine all results
    summary = {
        "Market": market_results,
        "Risk": risk_results,
        "Probability": probability_results,
        "Performance": performance_results
    }

    # 7. Display final summary
    print("\n====================================")
    print("       STATISTICAL SUMMARY")
    print("====================================")

    for category, metrics in summary.items():

        print(f"\n--- {category.upper()} ---")

        for metric, value in metrics.items():

            if isinstance(value, pd.Series):
                continue

            if isinstance(value, (int, float)):
                print(f"{metric}: {value:.4f}")
            else:
                print(f"{metric}: {value}")

    print("\n====================================")
    print("     ANALYSIS COMPLETED")
    print("====================================")

    return summary


if __name__ == "__main__":
    statistical_results = run_statistical_summary()
