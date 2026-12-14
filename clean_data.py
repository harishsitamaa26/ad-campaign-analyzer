import pandas as pd


input_file = "campaign_data.csv"
output_file = "cleaned_campaign_data.csv"

# These are the advertising metrics we want to store as numbers.
numeric_columns = [
    "Spend",
    "Impressions",
    "Clicks",
    "Conversions",
    "Revenue",
]

try:
    # Read the original CSV into a Pandas DataFrame (a table).
    data = pd.read_csv(input_file)
except FileNotFoundError:
    print(f"Error: Could not find '{input_file}'. Check that it is in this folder.")
except pd.errors.EmptyDataError:
    print(f"Error: '{input_file}' is empty and has no data to clean.")
except pd.errors.ParserError as error:
    print(f"Error: Pandas could not read '{input_file}' as a CSV file: {error}")
except Exception as error:
    print(f"Error: Something went wrong while reading '{input_file}': {error}")
else:
    print(f"Original number of rows: {len(data)}")

    # Remove rows that are exact duplicates across all columns.
    data = data.drop_duplicates()

    # Remove spaces at the start and end of text values and column names.
    # This does not change spaces inside a value, such as 'Summer Sale'.
    data.columns = data.columns.str.strip()
    text_columns = data.select_dtypes(include="object").columns
    for column in text_columns:
        data[column] = data[column].str.strip()

    # Treat Google names without regard to capitalization as the same name.
    if "Platform" in data.columns:
        is_google = data["Platform"].str.casefold() == "google"
        data.loc[is_google, "Platform"] = "Google"

    # Convert Date to Pandas' date/time type. Unreadable dates become missing
    # values (NaT), and are not used to remove their rows.
    if "Date" in data.columns:
        original_dates = data["Date"].copy()
        parsed_dates = pd.to_datetime(data["Date"], errors="coerce")
        invalid_dates = original_dates.notna() & parsed_dates.isna()
        data["Date"] = parsed_dates
        if invalid_dates.any():
            print(
                f"Note: {invalid_dates.sum()} unrecognized Date value(s) "
                "were left as missing dates."
            )

    # Convert each metric that exists in this CSV to a numeric type.
    # Unreadable values become missing, never zero, and their rows stay in.
    for column in numeric_columns:
        if column in data.columns:
            original_values = data[column].copy()
            converted_values = pd.to_numeric(original_values, errors="coerce")
            invalid_values = original_values.notna() & converted_values.isna()
            data[column] = converted_values
            if invalid_values.any():
                print(
                    f"Note: {invalid_values.sum()} value(s) in '{column}' "
                    "could not be read as numbers and were left as missing."
                )

    # Show missing values in every column. Existing missing values are kept.
    print("\nMissing values in each column:")
    print(data.isna().sum())

    # Display the cleaned table and its row count.
    print("\nCleaned data:")
    print(data.to_string(index=False))
    print(f"\nNew number of rows: {len(data)}")

    try:
        # Save to a separate file so the original CSV stays unchanged.
        data.to_csv(output_file, index=False)
        print(f"\nCleaned data saved to '{output_file}'.")
    except OSError as error:
        print(f"Error: Could not save '{output_file}': {error}")
    except Exception as error:
        print(f"Error: Something went wrong while saving '{output_file}': {error}")
