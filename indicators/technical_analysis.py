
from data.market_data_loader import load_nifty_data

from indicators.moving_average import calculate_moving_averages
from indicators.rsi import calculate_rsi
from indicators.macd import calculate_macd
from indicators.volatility import calculate_volatility


def run_technical_analysis():

    print("\n====================================")
    print("     MARKETLENS TECHNICAL ANALYSIS")
    print("====================================")

    # 1. Load market data once
    df = load_nifty_data()

    # 2. Calculate moving averages
    df = calculate_moving_averages(df)

    # 3. Calculate RSI
    df = calculate_rsi(df)

    # 4. Calculate MACD
    df = calculate_macd(df)

    # 5. Calculate volatility
    df = calculate_volatility(df)

    # 6. Display latest indicator values
    latest = df.iloc[-1]

    columns = [
        "SMA_20", "SMA_50", "SMA_100", "SMA_200",
        "EMA_20", "EMA_50",
        "RSI", "RSI_Signal",
        "MACD", "MACD_Signal", "MACD_Histogram",
        "MACD_Trend",
        "Annualised_Volatility_20D",
        "Annualised_Volatility_50D",
        "BB_Upper", "BB_Middle", "BB_Lower"
    ]

    print("\n===== FINAL INDICATOR SUMMARY =====")
    print(latest[columns].to_string())

    print("\nTECHNICAL ANALYSIS COMPLETED")

    return df


if __name__ == "__main__":
    technical_data = run_technical_analysis()
