
import pandas as pd

REQUIRED_COLUMNS = [
    "Date",
    "Symbol",
    "Open",
    "High",
    "Low",
    "Close",
    "Volume"
]


def load_stock_data(file_path):

    # Read CSV file
    df = pd.read_csv(file_path)

    print("Original dataset:")
    print(df.head())

    # Check required columns
    missing_columns = []

    for column in REQUIRED_COLUMNS:
        if column not in df.columns:
            missing_columns.append(column)

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    # Convert Date column
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    # Convert numeric columns
    numeric_columns = ["Open", "High", "Low", "Close", "Volume"]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    # Remove duplicate records
    df = df.drop_duplicates(subset=["Date", "Symbol"])

    # Remove rows with missing required values
    df = df.dropna(subset=REQUIRED_COLUMNS)

    # Sort records
    df = df.sort_values(by=["Symbol", "Date"])

    print("\nCleaned dataset:")
    print(df.head())

    print("\nDataset information:")
    print(df.info())

    return df
