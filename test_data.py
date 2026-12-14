import pandas as pd


# Read the CSV file into a Pandas DataFrame (a table of rows and columns).
data = pd.read_csv("campaign_data.csv")

# Show the first five rows so you can preview the data.
print("First 5 rows:")
print(data.head())

# The shape is a pair: (number of rows, number of columns).
rows, columns = data.shape
print(f"\nNumber of rows: {rows}")
print(f"Number of columns: {columns}")

# Print the names of every column in the CSV.
print("\nColumn names:")
print(data.columns.tolist())

# isna() marks missing cells, and any() checks if there is at least one.
print("\nAre there any missing values?")
print(data.isna().any().any())

# Show how many missing cells each column has. A count of 0 means none.
print("\nMissing values in each column:")
print(data.isna().sum())

# describe() summarizes numeric columns, such as count, mean, and range.
print("\nBasic statistics for numeric columns:")
print(data.describe())
