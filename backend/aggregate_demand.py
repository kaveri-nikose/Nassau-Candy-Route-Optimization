import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = BASE_DIR / "data" / "factory_assigned_orders.csv"
OUTPUT_PATH = BASE_DIR / "data" / "factory_destination_demand.csv"

df = pd.read_csv(INPUT_PATH)

group_cols = [
    "Factory",
    "Factory_Latitude",
    "Factory_Longitude",
    "Country/Region",
    "State/Province",
    "City",
    "Latitude",
    "Longitude"
]

demand = (
    df.groupby(group_cols, as_index=False)
    .agg(
        Total_Records=("Order ID", "count"),
        Unique_Orders=("Order ID", "nunique"),
        Total_Units=("Units", "sum"),
        Total_Sales=("Sales", "sum"),
        Unique_Products=("Product Name", "nunique")
    )
)

# Validation
if demand.duplicated(group_cols).any():
    raise ValueError("Duplicate factory-destination combinations found.")

if demand["Total_Units"].sum() != df["Units"].sum():
    raise ValueError("Unit totals do not match original data.")

if abs(demand["Total_Sales"].sum() - df["Sales"].sum()) > 0.01:
    raise ValueError("Sales totals do not match original data.")

if demand["Total_Records"].sum() != len(df):
    raise ValueError("Record count mismatch.")

demand.to_csv(OUTPUT_PATH, index=False)

print("\n========== DEMAND AGGREGATION SUMMARY ==========")
print("Original order records:", len(df))
print("Factory-destination combinations:", len(demand))
print("Unique factories:", demand["Factory"].nunique())
print("Unique destination cities:", demand[[
    "Country/Region", "State/Province", "City"
]].drop_duplicates().shape[0])

print("\n========== AGGREGATED DEMAND ==========")
print("Total units:", demand["Total_Units"].sum())
print("Total sales:", round(demand["Total_Sales"].sum(), 2))
print("Total records:", demand["Total_Records"].sum())

print("\n========== FACTORY-WISE DESTINATION COUNT ==========")
print(
    demand.groupby("Factory")
    .agg(
        Destinations=("City", "count"),
        Total_Units=("Total_Units", "sum"),
        Total_Sales=("Total_Sales", "sum")
    )
    .sort_values("Destinations", ascending=False)
    .round(2)
    .to_string()
)

print("\nPASS: Factory-destination demand aggregation completed.")
print("Saved:", OUTPUT_PATH)
print("Final rows:", len(demand))
