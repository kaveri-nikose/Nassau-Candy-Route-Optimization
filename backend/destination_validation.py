import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
df = pd.read_csv(BASE_DIR / "dataset" / "nassau_candy.csv")

print("\n========== CUSTOMER LOCATION OVERVIEW ==========")

print("Unique Cities:", df["City"].nunique())
print("Unique States/Provinces:", df["State/Province"].nunique())
print("Unique Postal Codes:", df["Postal Code"].nunique())
print("Unique Countries:", df["Country/Region"].nunique())

print("\n========== COUNTRY-WISE DESTINATIONS ==========")
print(
    df.groupby("Country/Region")
    .agg(
        Unique_Cities=("City", "nunique"),
        Unique_States=("State/Province", "nunique"),
        Unique_Postal_Codes=("Postal Code", "nunique"),
        Total_Records=("Order ID", "count")
    ).to_string()
)

print("\n========== TOP 30 CUSTOMER DESTINATIONS ==========")

destinations = (
    df.groupby(["Country/Region", "State/Province", "City"])
    .agg(
        Total_Records=("Order ID", "count"),
        Unique_Orders=("Order ID", "nunique")
    )
    .sort_values("Total_Records", ascending=False)
)

print(destinations.head(30).to_string())

print("\n========== POSTAL CODE DATA TYPES ==========")
print(df["Postal Code"].map(type).value_counts().to_string())
print(df["Postal Code"].head(15).to_string(index=False))

print("\n========== DESTINATION VALIDATION COMPLETED ==========")
