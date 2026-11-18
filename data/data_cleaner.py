

import pandas as pd


PRICE_COLUMNS = ["Open", "High", "Low", "Close"]

STOCK_REQUIRED_COLUMNS = [
    "Date", "Symbol", "Open",
    "High", "Low", "Close", "Volume"
]

INDEX_REQUIRED_COLUMNS = [
    "Date", "Open", "High", "Low", "Close"
]


def clean_stock_data(df):

    df = df.copy()

    # Standardise column names
    df.columns = df.columns.str.strip()

    # Check required columns
    missing = [
        col for col in STOCK_REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    # Convert data types
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    numeric_columns = PRICE_COLUMNS + ["Volume"]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Remove missing values
    df = df.dropna(subset=STOCK_REQUIRED_COLUMNS)

    # Remove duplicates
    df = df.drop_duplicates(subset=["Date", "Symbol"])

    # Remove invalid prices
    for col in PRICE_COLUMNS:
        df = df[df[col] > 0]

    # Remove negative volume
    df = df[df["Volume"] >= 0]

    # Validate OHLC relationships
    df = df[
        (df["High"] >= df["Low"]) &
        (df["High"] >= df["Open"]) &
        (df["High"] >= df["Close"]) &
        (df["Low"] <= df["Open"]) &
        (df["Low"] <= df["Close"])
    ]

    # Sort records
    df = df.sort_values(["Symbol", "Date"])

    return df.reset_index(drop=True)


def clean_index_data(df):

    df = df.copy()

    # Standardise column names
    df.columns = df.columns.str.strip()

    # Check required columns
    missing = [
        col for col in INDEX_REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    # Convert data types
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    for col in df.columns:
        if col != "Date":
            df[col] = pd.to_numeric(
                df[col].astype(str).str.replace(",", ""),
                errors="coerce"
            )

    # Remove missing essential values
    df = df.dropna(subset=INDEX_REQUIRED_COLUMNS)

    # Remove duplicate dates
    df = df.drop_duplicates(subset=["Date"])

    # Remove invalid prices
    for col in PRICE_COLUMNS:
        df = df[df[col] > 0]

    # Validate OHLC relationships
    df = df[
        (df["High"] >= df["Low"]) &
        (df["High"] >= df["Open"]) &
        (df["High"] >= df["Close"]) &
        (df["Low"] <= df["Open"]) &
        (df["Low"] <= df["Close"])
    ]

    # Sort chronologically
    df = df.sort_values("Date")

    return df.reset_index(drop=True)
