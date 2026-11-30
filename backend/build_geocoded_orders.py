import pandas as pd

orders_path = "dataset/nassau_candy.csv"
coords_path = "data/customer_coordinates.csv"
output_path = "data/geocoded_orders.csv"

orders = pd.read_csv(orders_path, dtype={"Postal Code": str})
coords = pd.read_csv(coords_path, dtype={"Postal_Code": str})

# Normalize merge keys
orders["Country_Key"] = orders["Country/Region"].astype(str).str.strip()
orders["State_Key"] = orders["State/Province"].astype(str).str.strip()
orders["City_Key"] = orders["City"].astype(str).str.strip()

coords["Country_Key"] = coords["Country"].astype(str).str.strip()
coords["State_Key"] = coords["State_Province"].astype(str).str.strip()
coords["City_Key"] = coords["City"].astype(str).str.strip()

keys = ["Country_Key", "State_Key", "City_Key"]

# Ensure coordinate master has unique destination keys
if coords.duplicated(keys).any():
    raise ValueError("Duplicate destination keys found in coordinate master.")

# Merge without changing the original order count
merged = orders.merge(
    coords[keys + ["Latitude", "Longitude", "Coordinate_Source"]],
    on=keys,
    how="left",
    validate="many_to_one",
    indicator=True
)

unmatched = merged[merged["_merge"] != "both"]

print("========== ORDER-COORDINATE MERGE ==========")
print("Original orders:", len(orders))
print("Merged orders:", len(merged))
print("Matched orders:", (merged["_merge"] == "both").sum())
print("Unmatched orders:", len(unmatched))
print("Missing latitude:", merged["Latitude"].isna().sum())
print("Missing longitude:", merged["Longitude"].isna().sum())

if len(merged) != len(orders):
    raise ValueError("Order count changed during merge.")

if len(unmatched) > 0:
    print("\nUnmatched destination examples:")
    print(unmatched[["Country/Region", "State/Province", "City"]]
          .drop_duplicates().head(20).to_string(index=False))
    raise ValueError("Some orders could not be matched. Output not saved.")

merged.drop(columns=["Country_Key", "State_Key", "City_Key", "_merge"], inplace=True)
merged.to_csv(output_path, index=False)

print("\nPASS: All orders successfully geocoded.")
print("Output saved:", output_path)
print("Final columns:", len(merged.columns))
