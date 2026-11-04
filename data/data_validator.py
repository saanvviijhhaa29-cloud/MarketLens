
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


def validate_stock_data(df):

    errors = []

    # 1. Check required columns
    for column in REQUIRED_COLUMNS:
        if column not in df.columns:
            errors.append(f"Missing column: {column}")

    # Stop if required columns are missing
    if errors:
        for error in errors:
            print("ERROR:", error)
        return False

    # 2. Check missing values
    if df[REQUIRED_COLUMNS].isnull().any().any():
        errors.append("Missing values found")

    # 3. Check duplicate records
    if df.duplicated(subset=["Date", "Symbol"]).any():
        errors.append("Duplicate Date-Symbol records found")

    # 4. Check positive prices
    price_columns = ["Open", "High", "Low", "Close"]

    for column in price_columns:
        if (df[column] <= 0).any():
            errors.append(f"Invalid prices in {column}")

    # 5. Check price relationships
    if (df["High"] < df["Low"]).any():
        errors.append("High is lower than Low")

    if (df["High"] < df["Open"]).any():
        errors.append("High is lower than Open")

    if (df["High"] < df["Close"]).any():
        errors.append("High is lower than Close")

    if (df["Low"] > df["Open"]).any():
        errors.append("Low is higher than Open")

    if (df["Low"] > df["Close"]).any():
        errors.append("Low is higher than Close")

    # 6. Check negative volume
    if (df["Volume"] < 0).any():
        errors.append("Negative volume found")

    # 7. Check date order within each stock
    for symbol in df["Symbol"].unique():
        stock_data = df[df["Symbol"] == symbol]

        if not stock_data["Date"].is_monotonic_increasing:
            errors.append(f"Dates are not sorted for {symbol}")

    # Final result
    if errors:
        print("\nDATA VALIDATION FAILED")

        for error in errors:
            print("ERROR:", error)

        return False

    print("\nDATA VALIDATION SUCCESSFUL!")
    print("All checks passed.")

    return True
