

import pandas as pd


STOCK_REQUIRED_COLUMNS = [
    "Date",
    "Symbol",
    "Open",
    "High",
    "Low",
    "Close",
    "Volume"
]

INDEX_REQUIRED_COLUMNS = [
    "Date",
    "Open",
    "High",
    "Low",
    "Close"
]


def load_csv(file_path):
    """
    Load a CSV file into a pandas DataFrame.
    """

    df = pd.read_csv(file_path)

    # Standardise column names
    df.columns = df.columns.str.strip()

    return df


def load_stock_data(file_path):
    """
    Load and perform basic preparation of stock data.
    """

    df = load_csv(file_path)

    # Check required columns
    missing_columns = [
        column for column in STOCK_REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    # Convert dates
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    # Convert numeric columns
    numeric_columns = ["Open", "High", "Low", "Close", "Volume"]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column].astype(str).str.replace(",", ""),
            errors="coerce"
        )

    # Remove invalid records
    df = df.dropna(subset=STOCK_REQUIRED_COLUMNS)

    # Remove duplicate stock-date records
    df = df.drop_duplicates(subset=["Date", "Symbol"])

    # Sort data chronologically
    df = df.sort_values(by=["Symbol", "Date"])

    return df.reset_index(drop=True)


def load_index_data(file_path):
    """
    Load and prepare index data such as NIFTY 50
    or sector indices.
    """

    df = load_csv(file_path)

    missing_columns = [
        column for column in INDEX_REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    # Convert dates
    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    # Convert numeric columns
    numeric_columns = [
        column for column in df.columns
        if column != "Date"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column].astype(str).str.replace(",", ""),
            errors="coerce"
        )

    # Remove rows missing essential values
    df = df.dropna(subset=INDEX_REQUIRED_COLUMNS)

    # Remove duplicate dates
    df = df.drop_duplicates(subset=["Date"])

    # Sort chronologically
    df = df.sort_values(by="Date")

    return df.reset_index(drop=True)
