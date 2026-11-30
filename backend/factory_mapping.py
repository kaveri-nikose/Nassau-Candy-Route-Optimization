import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

ORDERS_PATH = BASE_DIR / "data" / "geocoded_orders.csv"
FACTORY_COORDS_PATH = BASE_DIR / "data" / "factory_coordinates.csv"
OUTPUT_PATH = BASE_DIR / "data" / "factory_assigned_orders.csv"

FACTORY_MAPPING = {
    "Wonka Bar - Nutty Crunch Surprise": "Lot's O' Nuts",
    "Wonka Bar - Fudge Mallows": "Lot's O' Nuts",
    "Wonka Bar -Scrumdiddlyumptious": "Lot's O' Nuts",
    "Wonka Bar - Milk Chocolate": "Wicked Choccy's",
    "Wonka Bar - Triple Dazzle Caramel": "Wicked Choccy's",
    "Laffy Taffy": "Sugar Shack",
    "SweeTARTS": "Sugar Shack",
    "Nerds": "Sugar Shack",
    "Fun Dip": "Sugar Shack",
    "Fizzy Lifting Drinks": "Sugar Shack",
    "Everlasting Gobstopper": "Secret Factory",
    "Hair Toffee": "The Other Factory",
    "Lickable Wallpaper": "Secret Factory",
    "Wonka Gum": "Secret Factory",
    "Kazookles": "The Other Factory"
}

orders = pd.read_csv(ORDERS_PATH)
factory_coords = pd.read_csv(FACTORY_COORDS_PATH)

# Validate required columns
required_order_cols = {
    "Order ID", "Product Name", "Units", "Sales",
    "Latitude", "Longitude", "City", "Country/Region"
}
required_factory_cols = {
    "Factory", "Factory_Latitude", "Factory_Longitude"
}

if not required_order_cols.issubset(orders.columns):
    raise ValueError("Required columns missing from geocoded orders.")

if not required_factory_cols.issubset(factory_coords.columns):
    raise ValueError("Required columns missing from factory coordinates.")

# Assign factory using existing product mapping
orders["Factory"] = orders["Product Name"].map(FACTORY_MAPPING)

unmapped = orders.loc[orders["Factory"].isna(), "Product Name"].unique()

if len(unmapped):
    raise ValueError(f"Unmapped products found: {list(unmapped)}")

# Validate factory coordinates
if factory_coords["Factory"].duplicated().any():
    raise ValueError("Duplicate factory names in coordinate file.")

if set(orders["Factory"].unique()) != set(factory_coords["Factory"]):
    raise ValueError("Factory mapping and coordinate master do not match.")

# Attach factory coordinates
result = orders.merge(
    factory_coords,
    on="Factory",
    how="left",
    validate="many_to_one"
)

if len(result) != len(orders):
    raise ValueError("Order count changed after factory merge.")

if result[["Factory_Latitude", "Factory_Longitude"]].isna().any().any():
    raise ValueError("Missing factory coordinates detected.")

if result[["Latitude", "Longitude"]].isna().any().any():
    raise ValueError("Missing customer destination coordinates detected.")

# Save enriched order-level dataset
result.to_csv(OUTPUT_PATH, index=False)

print("\n========== FACTORY ASSIGNMENT SUMMARY ==========")
print("Total products mapped:", len(FACTORY_MAPPING))
print("Unique products in orders:", orders["Product Name"].nunique())
print("Total factories:", result["Factory"].nunique())
print("Total orders:", len(result))
print("Unmapped products:", len(unmapped))
print("Missing factory coordinates:", result["Factory_Latitude"].isna().sum())

summary = result.groupby("Factory").agg(
    Total_Records=("Order ID", "count"),
    Unique_Orders=("Order ID", "nunique"),
    Total_Units=("Units", "sum"),
    Total_Sales=("Sales", "sum")
).sort_values("Total_Records", ascending=False)

print("\n========== FACTORY-WISE DEMAND ==========")
print(summary.round(2).to_string())

print("\nPASS: Factory assignment and coordinate integration completed.")
print("Saved:", OUTPUT_PATH)
print("Final rows:", len(result))
print("Final columns:", len(result.columns))
