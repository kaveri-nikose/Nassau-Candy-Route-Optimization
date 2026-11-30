import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

df = pd.read_csv(
    BASE_DIR / "data" / "customer_destinations.csv",
    dtype={
        "Country/Region": str,
        "State/Province": str,
        "City": str
    }
)

df["Total_Records"] = pd.to_numeric(
    df["Total_Records"], errors="coerce"
)

df["Unique_Orders"] = pd.to_numeric(
    df["Unique_Orders"], errors="coerce"
)

df["Unique_Postal_Codes"] = pd.to_numeric(
    df["Unique_Postal_Codes"], errors="coerce"
)

print("\n========== MISSING VALUE CHECK ==========")

for col in ["Country/Region", "State/Province", "City"]:
    missing = df[col].isna() | df[col].str.strip().eq("")
    print(f"{col} missing: {missing.sum()}")

print("\n========== CORRECT COUNTRY DISTRIBUTION ==========")

print(
    df.groupby("Country/Region")["Total_Records"]
    .sum()
    .to_string()
)

print("\n========== NUMERIC VALIDATION ==========")
print("Destination rows:", len(df))
print("Total source records:", int(df["Total_Records"].sum()))
print("Invalid record counts:", df["Total_Records"].isna().sum())

print("\n========== FINAL VALIDATION ==========")
print("All destination records accounted for:",
      df["Total_Records"].sum() == 10194)

print("\n========== CHECK COMPLETED ==========")
