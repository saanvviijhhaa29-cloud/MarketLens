

import pandas as pd


STOCK_COLUMNS = [
    "Date",
    "Symbol",
    "Open",
    "High",
    "Low",
    "Close",
    "Volume"
]

INDEX_COLUMNS = [
    "Date",
    "Open",
    "High",
    "Low",
    "Close"
]

COLUMN_MAPPING = {
    "Date": "Date",
    "Symbol": "Symbol",
    "Open": "Open",
    "High": "High",
    "Low": "Low",
    "Close": "Close",
    "Volume": "Volume",
    "Shares Traded": "Shares Traded",
    "Turnover (₹ Cr)": "Turnover (₹ Cr)"
}


def standardize_columns(df):

    df = df.copy()

    # Remove spaces around column names
    df.columns = df.columns.str.strip()

    # Apply consistent column names
    df = df.rename(columns=COLUMN_MAPPING)

    return df


def standardize_stock_data(df):

    df = standardize_columns(df)

    # Check required columns
    missing = [
        col for col in STOCK_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    # Keep standard columns
    df = df[STOCK_COLUMNS].copy()

    # Convert data types
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    df["Symbol"] = (
        df["Symbol"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    numeric_columns = ["Open", "High", "Low", "Close", "Volume"]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Sort data
    df = df.sort_values(["Symbol", "Date"])

    return df.reset_index(drop=True)


def standardize_index_data(df):

    df = standardize_columns(df)

    # Check required columns
    missing = [
        col for col in INDEX_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    # Preserve additional index fields such as
    # Shares Traded and Turnover (₹ Cr).
    df = df.copy()

    # Convert dates
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    # Convert numeric columns
    for col in df.columns:
        if col != "Date":
            df[col] = pd.to_numeric(
                df[col].astype(str).str.replace(",", ""),
                errors="coerce"
            )

    # Sort chronologically
    df = df.sort_values("Date")

    return df.reset_index(drop=True)
