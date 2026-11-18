
import pandas as pd

from ml.features import create_features


def add_regime_features(df):

    df = df.copy()

    # 1. Market trend regime

    df["Above_SMA50"] = (
        df["Close"] > df["SMA_50"]
    ).astype(int)

    df["Above_SMA200"] = (
        df["Close"] > df["SMA_200"]
    ).astype(int)

    # 2. Momentum regime

    df["Momentum_5D_vs_20D"] = (
        df["Return_5D"] - df["Return_20D"]
    )

    # 3. Volatility regime

    df["Volatility_Average_50D"] = (
        df["Daily_Return"].rolling(50).std()
    )

    df["High_Volatility"] = (
        df["Volatility_20D"] >
        df["Volatility_Average_50D"]
    ).astype(int)

    # 4. Bollinger Band position

    df["Bollinger_Position"] = (
        (df["Close"] - df["BB_Lower"]) /
        (df["BB_Upper"] - df["BB_Lower"])
    )

    return df


def generate_regime_features():

    df = create_features()

    df = add_regime_features(df)

    print("\n===== MARKET REGIME FEATURES =====")

    columns = [
        "Date",
        "Above_SMA50",
        "Above_SMA200",
        "Momentum_5D_vs_20D",
        "High_Volatility",
        "Bollinger_Position"
    ]

    print(df[columns].tail(10))

    return df


if __name__ == "__main__":
    generate_regime_features()
