
import pandas as pd


def clean_stock_data(df):

    # Work on a copy so the original dataset stays unchanged
    df = df.copy()

    # Standardize column names
    df.columns = df.columns.str.strip()

    # Remove duplicate records
    df = df.drop_duplicates(subset=["Date", "Symbol"])

    # Remove rows with missing essential values
    required_columns = [
        "Date", "Symbol", "Open",
        "High", "Low", "Close", "Volume"
    ]

    df = df.dropna(subset=required_columns)

    # Remove invalid prices
    price_columns = ["Open", "High", "Low", "Close"]

    for column in price_columns:
        df = df[df[column] > 0]

    # Volume cannot be negative
    df = df[df["Volume"] >= 0]

    # Check logical price relationships
    df = df[
        (df["High"] >= df["Low"]) &
        (df["High"] >= df["Open"]) &
        (df["High"] >= df["Close"]) &
        (df["Low"] <= df["Open"]) &
        (df["Low"] <= df["Close"])
    ]

    # Sort data
    df = df.sort_values(by=["Symbol", "Date"])

    # Reset row numbering
    df = df.reset_index(drop=True)

    print("Data cleaning completed!")
    print("Remaining records:", len(df))

    return df
