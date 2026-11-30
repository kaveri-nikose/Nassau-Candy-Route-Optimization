import pandas as pd

path = "data/customer_coordinates.csv"
df = pd.read_csv(path, dtype={"Postal_Code": str})

mask = df["Country"].eq("Canada") & df["Coordinate_Source"].isna()

if mask.sum() != 12:
    raise ValueError(f"Expected 12 missing Canadian sources, found {mask.sum()}")

df.loc[mask, "Coordinate_Source"] = (
    "Government of Canada Geolocator API (geolocator.api.geo.ca)"
)

if df["Coordinate_Source"].isna().any():
    raise ValueError("Some coordinate sources are still missing.")

df.to_csv(path, index=False)

print("========== SOURCE UPDATE COMPLETE ==========")
print("Updated Canadian sources:", mask.sum())
print("Missing sources:", df["Coordinate_Source"].isna().sum())
print("Total destinations:", len(df))
print("Matched destinations:", (df["Geocoding_Status"] == "MATCHED").sum())
print("Unique destinations:", df[["Country", "State_Province", "City"]].drop_duplicates().shape[0])
