import pandas as pd
import glob

# Find every CSV file in the data folder
files = glob.glob("data/*.csv")

for file in files:
    df = pd.read_csv(file)
    print("=" * 60)
    print(file)
    print("Rows:", len(df), "| Columns:", len(df.columns))
    print("Column names:", list(df.columns))
    print()