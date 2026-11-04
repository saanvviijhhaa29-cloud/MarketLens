from data.data_loader import load_stock_data
from data.data_cleaner import clean_stock_data
from data.data_validator import validate_stock_data
from data.data_standardizer import standardize_stock_data

# Step 1: Load data
df = load_stock_data("data/raw/sample_stock_data.csv")

# Step 2: Clean data
cleaned_df = clean_stock_data(df)

# Step 3: Validate data
is_valid = validate_stock_data(cleaned_df)
# Step 4: Standardise data
if is_valid:
    standard_df = standardize_stock_data(cleaned_df)

    print("\nSTANDARDISED DATA:")
    print(standard_df)

    print("\nDATA TYPES:")
    print(standard_df.dtypes)
# Step 4: Final result
if is_valid:
    print("\nMarketLens data is ready for analysis!")
else:
    print("\nPlease fix the data before analysis.")