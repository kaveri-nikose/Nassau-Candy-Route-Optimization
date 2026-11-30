import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

df = pd.read_csv(BASE_DIR / "dataset" / "nassau_candy.csv", dtype={"Postal Code": str})

destination_master = (
    df.groupby(
        ["Country/Region", "State/Province", "City"],
        dropna=False
    )
    .agg(
        Total_Records=("Order ID", "count"),
        Unique_Orders=("Order ID", "nunique"),
        Unique_Postal_Codes=("Postal Code", "nunique")
    )
    .reset_index()
    .sort_values(
        ["Country/Region", "State/Province", "City"]
    )
)

output_path = BASE_DIR / "data" / "customer_destinations.csv"
destination_master.to_csv(output_path, index=False)

print("\n========== DESTINATION MASTER SUMMARY ==========")
print("Unique Destinations:", len(destination_master))
print("Total Records:", destination_master["Total_Records"].sum())
print("Saved:", output_path)

print("\n========== REPEATED CITY NAMES ==========")

repeated_cities = (
    destination_master.groupby("City")
    .agg(
        State_Count=("State/Province", "nunique"),
        Country_Count=("Country/Region", "nunique")
    )
)

repeated_cities = repeated_cities[
    (repeated_cities["State_Count"] > 1) |
    (repeated_cities["Country_Count"] > 1)
]

print(repeated_cities.sort_values("State_Count", ascending=False).to_string())

print("\n========== TOP 15 DESTINATIONS ==========")
print(
    destination_master.nlargest(15, "Total_Records")[
        ["Country/Region", "State/Province", "City", "Total_Records"]
    ].to_string(index=False)
)

print("\n========== DESTINATION MASTER CREATED ==========")
