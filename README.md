<<<<<<< HEAD
# ad-campaign-analyzer
ad-campaign-analyzer
=======
# Ad Campaign Performance Analyzer

A beginner-friendly Python project for cleaning advertising campaign data, calculating performance metrics, and exploring the results in an interactive Streamlit dashboard.

The dashboard uses **Pandas** to prepare and summarize data, **Streamlit** to build the interface and filters, and **Plotly** to create interactive charts.

## Project files

| File | Purpose |
| --- | --- |
| `campaign_data.csv` | Original advertising data. The cleaning script reads this file and leaves it unchanged. |
| `cleaned_campaign_data.csv` | Cleaned data produced by `clean_data.py`. |
| `campaign_metrics.csv` | Cleaned data with calculated advertising metrics, produced by `calculate_metrics.py`. The dashboard reads this file. |
| `test_data.py` | A small Pandas introduction that previews the original CSV, its columns, missing values, and numeric statistics. |
| `clean_data.py` | Cleans the original CSV and saves a separate cleaned CSV. |
| `calculate_metrics.py` | Adds advertising performance metrics and saves a separate metrics CSV. |
| `app.py` | Streamlit dashboard for filtered campaign KPIs, platform comparisons, trends, and campaign details. |
| `README.md` | Project documentation and instructions. |

The CSVs currently use these source columns:

`Date`, `Platform`, `Campaign`, `Impressions`, `Clicks`, `Spend`, `Conversions`, and `Revenue`.

The metrics file also contains `CTR`, `CPC`, `Conversion Rate`, `CPA`, `ROAS`, and `ROI`.

## Requirements

- Python 3.9 or newer
- Pandas
- Streamlit
- Plotly

Install the required packages with:

```bash
python -m pip install pandas streamlit plotly
```

If you want to keep the project packages separate from other Python projects, create and activate a virtual environment first:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pandas streamlit plotly
```

On Windows PowerShell, activate it with:

```powershell
.venv\Scripts\Activate.ps1
```

## Prepare the data

Run commands from the project folder, where the Python scripts and CSV files are located.

### 1. Inspect the original data (optional)

```bash
python test_data.py
```

This prints the first five rows, row and column counts, column names, missing-value information, and basic statistics for numeric columns.

### 2. Clean the data

```bash
python clean_data.py
```

The cleaning script:

- Reads `campaign_data.csv` and reports its original row count.
- Removes exact duplicate rows.
- Trims extra spaces from column names and text values.
- Standardizes Google platform spelling and capitalization to `Google`.
- Parses `Date` when that column is present.
- Converts `Spend`, `Impressions`, `Clicks`, `Conversions`, and `Revenue` to numeric values when those columns exist.
- Displays missing-value counts and the cleaned data.
- Saves the result as `cleaned_campaign_data.csv`.

Invalid dates and numeric values are left missing. Existing missing values are not filled with zero, and rows are not removed just because a value is missing. The original `campaign_data.csv` is not overwritten.

### 3. Calculate advertising metrics

```bash
python calculate_metrics.py
```

This script reads `cleaned_campaign_data.csv`, checks which required columns exist, calculates available metrics, displays a preview and metric averages, and saves the result as `campaign_metrics.csv`.

| Metric | Formula |
| --- | --- |
| CTR (click-through rate) | `Clicks / Impressions * 100` |
| CPC (cost per click) | `Spend / Clicks` |
| Conversion Rate | `Conversions / Clicks * 100` |
| CPA (cost per acquisition) | `Spend / Conversions` |
| ROAS (return on ad spend) | `Revenue / Spend` |
| ROI (return on investment) | `(Revenue - Spend) / Spend * 100` |

If a denominator is zero, the result is missing instead of infinity. Missing or unreadable values are not replaced with zero. A metric is skipped when its required input column is unavailable; ROAS and ROI require `Revenue` and `Spend`.

## Start the dashboard

After `campaign_metrics.csv` has been created, run:

```bash
streamlit run app.py
```

Streamlit prints a local address in the terminal and usually opens it in your browser. Use **Ctrl+C** in the terminal to stop the dashboard.

The dashboard reads `campaign_metrics.csv` from the project folder. It does not rewrite the CSV files.

## Dashboard features

- **Filters:** reporting date range, platform, and campaign. The Reset filters button restores the full available selection.
- **KPI cards:** total spend, clicks, conversions, revenue, ROAS, and ROI for the filtered rows.
- **Platform performance:** spend, conversions, and ROAS by platform.
- **Performance trends:** daily spend and revenue, plus daily clicks and conversions.
- **Campaign details:** campaign totals and efficiency ratios in a formatted table.
- **Responsive styling:** navy sidebar, light dashboard background, teal accents, and interactive Plotly charts.

Every section uses the selected filters. Overall ROAS and ROI are calculated from filtered revenue and spend totals. Campaign ratios are recalculated from each campaign's filtered totals rather than taking a simple average of row-level ratios. A zero spend total produces a missing ROAS or ROI value. Empty filter results display a message instead of a chart or table error.

The dashboard checks for optional columns before displaying their charts or calculations. It does not generate demographic, traffic-source, or engagement data that is not present in the CSV.

## Updating the dashboard with new campaign data

1. Back up the current CSV files if you need to keep a copy of the existing results.
2. Replace or update the data in `campaign_data.csv`, keeping the expected column names where possible.
3. Run `python clean_data.py`.
4. Run `python calculate_metrics.py`.
5. Restart or refresh the Streamlit app.

The scripts produce `cleaned_campaign_data.csv` and `campaign_metrics.csv`; they leave `campaign_data.csv` unchanged. If a required column is renamed or missing, the scripts or dashboard may skip the related metric or view and report that it is unavailable.

## Troubleshooting

- **A CSV file cannot be found:** Confirm it is in the same project folder and that its name matches exactly.
- **`ModuleNotFoundError`:** Activate the environment you installed packages into, then install the dependencies with the command above.
- **The dashboard reports that `campaign_metrics.csv` is missing:** Run `python clean_data.py` followed by `python calculate_metrics.py`.
- **A calculated value appears as missing:** Check for missing inputs, invalid numeric text, or a zero denominator. Those conditions are intentionally not converted to zero.
- **A chart or metric is unavailable:** Check that the corresponding source columns exist in the CSV.

## Beginner notes

- A **CSV** is a plain-text file that stores table-shaped data.
- A Pandas **DataFrame** is a table in Python.
- Streamlit reruns the Python app when a filter changes, so the dashboard refreshes from the newly filtered rows.
- Plotly charts are interactive: hover over points or bars to see values and use the legend to show or hide series.
>>>>>>> 5dd4572 (Build and document campaign analytics dashboard)
