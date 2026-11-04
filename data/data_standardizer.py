
import pandas as pd


STANDARD_COLUMNS = [
    "Date",
    "Symbol",
    "Open",
    "High",
    "Low",
    "Close",
    "Volume"
]


def standardize_stock_data(df):

    # Work on a copy
    df = df.copy()

    # Remove extra spaces from column names
    df.columns = df.columns.str.strip()

    # Standardise column names
    df.columns = [column.title() for column in df.columns]

    # Check required columns
    for column in STANDARD_COLUMNS:
        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

    # Keep only standard columns in the correct order
    df = df[STANDARD_COLUMNS]

    # Convert data types
    df["Date"] = pd.to_datetime(df["Date"])
    df["Symbol"] = df["Symbol"].astype(str).str.strip().str.upper()

    price_columns = ["Open", "High", "Low", "Close"]

    for column in price_columns:
        df[column] = df[column].astype(float)

    df["Volume"] = df["Volume"].astype("int64")

    # Sort records
    df = df.sort_values(by=["Symbol", "Date"])

    # Reset index
    df = df.reset_index(drop=True)

    print("Data standardisation completed!")

    return df
