
from pathlib import Path
import pandas as pd

# Find the main MarketLens project folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Location of NIFTY 50 CSV files
DATA_FOLDER = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "market_indices"
    / "NIFTY 50"
)


def load_nifty_data():

    # Find all CSV files
    file_paths = sorted(DATA_FOLDER.glob("*.csv"))

    if not file_paths:
        raise FileNotFoundError("No Nifty 50 CSV files found!")

    dataframes = []

    # Read each CSV file
    for file_path in file_paths:
        df = pd.read_csv(file_path)
        df.columns = df.columns.str.strip()

        dataframes.append(df)

    # Combine all yearly files
    market_data = pd.concat(dataframes, ignore_index=True)

    # Remove duplicate dates
    market_data = market_data.drop_duplicates(subset=["Date"])

    market_data["Date"] = pd.to_datetime(
    market_data["Date"],
    format="%d-%b-%Y",
    errors="coerce"
)

    # Sort by date
    market_data = market_data.sort_values(by="Date")

    # Remove rows without essential data
    market_data = market_data.dropna(
        subset=["Date", "Open", "High", "Low", "Close"]
    )

    market_data = market_data.reset_index(drop=True)

    return market_data


if __name__ == "__main__":

    data = load_nifty_data()

    print("NIFTY 50 DATA LOADED SUCCESSFULLY")

    print("\nFirst five rows:")
    print(data.head())

    print("\nDataset information:")
    print(data.info())

    print("\nDate range:")
    print(data["Date"].min(), "to", data["Date"].max())

    print("\nTotal records:", len(data))
