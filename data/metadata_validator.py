
import pandas as pd


def validate_metadata():

    # Load metadata files
    stocks = pd.read_csv("data/metadata/stock_universe.csv")
    sectors = pd.read_csv("data/metadata/sector_mapping.csv")

    errors = []

    # Check required columns
    stock_columns = ["Symbol", "Company", "Exchange", "Index"]
    sector_columns = ["Symbol", "Sector"]

    for column in stock_columns:
        if column not in stocks.columns:
            errors.append(f"Missing column in stock universe: {column}")

    for column in sector_columns:
        if column not in sectors.columns:
            errors.append(f"Missing column in sector mapping: {column}")

    if errors:
        for error in errors:
            print("ERROR:", error)
        return False

    # Remove accidental spaces and standardise symbols
    stocks["Symbol"] = stocks["Symbol"].astype(str).str.strip().str.upper()
    sectors["Symbol"] = sectors["Symbol"].astype(str).str.strip().str.upper()

    # Check duplicate symbols
    if stocks["Symbol"].duplicated().any():
        errors.append("Duplicate symbols in stock universe")

    if sectors["Symbol"].duplicated().any():
        errors.append("Duplicate symbols in sector mapping")

    # Check missing values
    if stocks[stock_columns].isnull().any().any():
        errors.append("Missing values in stock universe")

    if sectors[sector_columns].isnull().any().any():
        errors.append("Missing values in sector mapping")

    # Check that every stock has a sector
    missing_sectors = stocks[
        ~stocks["Symbol"].isin(sectors["Symbol"])
    ]

    if not missing_sectors.empty:
        errors.append(
            f"Stocks without sector mapping: {missing_sectors['Symbol'].tolist()}"
        )

    # Check for unknown stocks in sector mapping
    unknown_stocks = sectors[
        ~sectors["Symbol"].isin(stocks["Symbol"])
    ]

    if not unknown_stocks.empty:
        errors.append(
            f"Unknown stocks in sector mapping: {unknown_stocks['Symbol'].tolist()}"
        )

    # Final result
    if errors:
        print("\nMETADATA VALIDATION FAILED")

        for error in errors:
            print("ERROR:", error)

        return False

    print("\nMETADATA VALIDATION SUCCESSFUL!")
    print("Total stocks:", len(stocks))
    print("Total sector mappings:", len(sectors))
    print("All stocks have sector mappings.")

    return True


if __name__ == "__main__":
    validate_metadata()
