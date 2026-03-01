import pandas as pd
import os

# Read the Excel file
df = pd.read_excel(os.path.join(os.path.dirname(__file__), "questions.xlsx"))

print("Excel columns:", df.columns.tolist())
print("\nFirst 5 rows:")
print(df.head())

print("\nSample OPTIONS data:")
for i, row in df.head(10).iterrows():
    print(f"Row {i}: {repr(row['OPTIONS'])}")
