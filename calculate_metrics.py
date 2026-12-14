import pandas as pd


input_file = "cleaned_campaign_data.csv"
output_file = "campaign_metrics.csv"

# Each metric needs the columns listed beside it. The percentages are
# multiplied by 100; ROAS is a ratio and is not multiplied by 100.
metric_requirements = {
    "CTR": ["Clicks", "Impressions"],
    "CPC": ["Spend", "Clicks"],
    "Conversion Rate": ["Conversions", "Clicks"],
    "CPA": ["Spend", "Conversions"],
    "ROAS": ["Revenue", "Spend"],
    "ROI": ["Revenue", "Spend"],
}

try:
    # Load the cleaned CSV as a Pandas DataFrame, which is a table of data.
    data = pd.read_csv(input_file)
except FileNotFoundError:
    print(f"Error: Could not find '{input_file}'. Run the cleaning step first.")
except pd.errors.EmptyDataError:
    print(f"Error: '{input_file}' is empty and has no data to analyze.")
except pd.errors.ParserError as error:
    print(f"Error: Could not read '{input_file}' as a CSV file: {error}")
except Exception as error:
    print(f"Error: Something went wrong while loading '{input_file}': {error}")
else:
    # Show every column name so it is clear which data is available.
    print("Available columns:")
    print(data.columns.tolist())

    missing_by_metric = {}
    for metric, required_columns in metric_requirements.items():
        missing_columns = [
            column for column in required_columns if column not in data.columns
        ]
        if missing_columns:
            missing_by_metric[metric] = missing_columns

    # Explain any skipped calculation instead of making up missing columns.
    for metric, missing_columns in missing_by_metric.items():
        print(
            f"Cannot calculate {metric}: required column(s) missing: "
            f"{', '.join(missing_columns)}."
        )

    if "Revenue" not in data.columns:
        print("Revenue is unavailable, so ROAS and ROI cannot be calculated.")

    # A zero denominator is changed to a missing value before division.
    # Pandas also keeps missing inputs missing, rather than filling them in.
    if "CTR" not in missing_by_metric:
        # CTR (click-through rate) is clicks divided by impressions, as a percent.
        data["CTR"] = (
            data["Clicks"]
            .div(data["Impressions"].where(data["Impressions"] != 0))
            * 100
        )

    if "CPC" not in missing_by_metric:
        # CPC (cost per click) is how much was spent for each click.
        data["CPC"] = data["Spend"].div(
            data["Clicks"].where(data["Clicks"] != 0)
        )

    if "Conversion Rate" not in missing_by_metric:
        # Conversion rate is conversions divided by clicks, as a percent.
        data["Conversion Rate"] = (
            data["Conversions"]
            .div(data["Clicks"].where(data["Clicks"] != 0))
            * 100
        )

    if "CPA" not in missing_by_metric:
        # CPA (cost per acquisition) is spend divided by conversions.
        data["CPA"] = data["Spend"].div(
            data["Conversions"].where(data["Conversions"] != 0)
        )

    if "ROAS" not in missing_by_metric:
        # ROAS (return on ad spend) is revenue for each unit of spend.
        data["ROAS"] = data["Revenue"].div(
            data["Spend"].where(data["Spend"] != 0)
        )

    if "ROI" not in missing_by_metric:
        # ROI is profit (revenue minus spend), divided by spend, as a percent.
        data["ROI"] = (
            (data["Revenue"] - data["Spend"])
            .div(data["Spend"].where(data["Spend"] != 0))
            * 100
        )

    # Display a short preview of the source data with any available metrics.
    print("\nFirst 10 rows with calculated metrics:")
    print(data.head(10).to_string(index=False))

    # The mean is the arithmetic average. Missing metric values are skipped.
    calculated_metrics = [
        metric for metric in metric_requirements if metric not in missing_by_metric
    ]
    print("\nAverage values for calculated metrics:")
    if calculated_metrics:
        print(data[calculated_metrics].mean())
    else:
        print("No metrics could be calculated because required columns are missing.")

    try:
        # Save the result under a new name; the input CSV is not modified.
        data.to_csv(output_file, index=False)
        print(f"\nDataset with available metrics saved to '{output_file}'.")
    except OSError as error:
        print(f"Error: Could not save '{output_file}': {error}")
    except Exception as error:
        print(f"Error: Something went wrong while saving '{output_file}': {error}")
