

import pandas as pd
import numpy as np

from data.market_data_loader import load_nifty_data

from indicators.moving_average import calculate_moving_averages
from indicators.rsi import calculate_rsi
from indicators.macd import calculate_macd
from indicators.volatility import calculate_volatility

from analysis.probability_analysis import run_probability_analysis
from analysis.risk_analysis import run_risk_analysis

from ml.predict import generate_prediction
from ml.evaluate import evaluate_models


def get_market_data():

    df = load_nifty_data()

    latest = df.iloc[-1]
    previous = df.iloc[-2]

    total_return = (
        (latest["Close"] / df.iloc[0]["Close"]) - 1
    ) * 100

    years = (
        (latest["Date"] - df.iloc[0]["Date"]).days / 365.25
    )

    cagr = (
        ((latest["Close"] / df.iloc[0]["Close"]) ** (1 / years) - 1)
        * 100
    )

    return {
        "date": latest["Date"].strftime("%Y-%m-%d"),
        "close": round(float(latest["Close"]), 2),
        "daily_change": round(
            float(latest["Close"] - previous["Close"]), 2
        ),
        "daily_change_percent": round(
            float((latest["Close"] / previous["Close"] - 1) * 100), 2
        ),
        "total_return": round(float(total_return), 2),
        "cagr": round(float(cagr), 2),
        "records": int(len(df))
    }


def get_technical_data():

    df = load_nifty_data()

    df = calculate_moving_averages(df)
    df = calculate_rsi(df)
    df = calculate_macd(df)
    df = calculate_volatility(df)

    latest = df.iloc[-1]

    technical_values = {}

    for column in df.columns:

        if (
            column.startswith(("SMA_", "EMA_", "BB_"))
            or column in [
                "RSI",
                "MACD",
                "MACD_Signal",
                "MACD_Histogram",
                "Volatility_20D",
                "Volatility_50D"
            ]
        ):

            value = latest[column]

            if pd.notna(value):
                technical_values[column] = round(float(value), 4)

    technical_values["date"] = latest["Date"].strftime("%Y-%m-%d")

    return technical_values


def get_risk_data():

    results = run_risk_analysis()

    return {
        "daily_volatility": round(
            float(results["Daily Volatility (%)"]), 4
        ),
        "annual_volatility": round(
            float(results["Annualised Volatility (%)"]), 4
        ),
        "maximum_drawdown": round(
            float(results["Maximum Drawdown (%)"]), 4
        ),
        "downside_deviation": round(
            float(results["Downside Deviation (%)"]), 4
        ),
        "sharpe_ratio": round(
            float(results["Sharpe Ratio"]), 4
        ),
        "sortino_ratio": round(
            float(results["Sortino Ratio"]), 4
        ),
        "best_day": round(
            float(results["Best Trading Day (%)"]), 4
        ),
        "worst_day": round(
            float(results["Worst Trading Day (%)"]), 4
        )
    }


def get_probability_data():

    results = run_probability_analysis()

    return {
        "positive_day_probability": round(
            float(results["Positive Day Probability (%)"]), 2
        ),
        "negative_day_probability": round(
            float(results["Negative Day Probability (%)"]), 2
        ),
        "probability_above_one": round(
            float(results["Probability Return Above 1% (%)"]), 2
        ),
        "probability_below_minus_one": round(
            float(results["Probability Return Below -1% (%)"]), 2
        ),
        "positive_5d_probability": round(
            float(results["Positive 5-Day Return Probability (%)"]), 2
        ),
        "positive_20d_probability": round(
            float(results["Positive 20-Day Return Probability (%)"]), 2
        ),
        "expected_daily_return": round(
            float(results["Expected Daily Return (%)"]), 4
        ),
        "expected_5d_return": round(
            float(results["Expected 5-Day Return (%)"]), 4
        ),
        "expected_20d_return": round(
            float(results["Expected 20-Day Return (%)"]), 4
        ),
        "positive_after_negative": round(
            float(results["Positive Day After Negative Day (%)"]), 2
        )
    }


def get_performance_data():

    df = load_nifty_data()

    df["Daily_Return"] = df["Close"].pct_change()

    df = df.dropna(subset=["Daily_Return"]).copy()

    df["Month"] = df["Date"].dt.to_period("M").astype(str)
    df["Year"] = df["Date"].dt.year.astype(str)

    monthly = (
        df.groupby("Month")["Daily_Return"]
        .apply(lambda x: (1 + x).prod() - 1)
        * 100
    )

    yearly = (
        df.groupby("Year")["Daily_Return"]
        .apply(lambda x: (1 + x).prod() - 1)
        * 100
    )

    return {
        "monthly_returns": [
            {
                "period": str(period),
                "return": round(float(value), 2)
            }
            for period, value in monthly.items()
        ],
        "yearly_returns": [
            {
                "period": str(period),
                "return": round(float(value), 2)
            }
            for period, value in yearly.items()
        ]
    }


def get_prediction_data():

    return generate_prediction()


def get_evaluation_data():

    return evaluate_models()
