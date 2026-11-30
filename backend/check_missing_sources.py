import pandas as pd

df = pd.read_csv("data/customer_coordinates.csv", dtype={"Postal_Code": str})

missing = df[df["Coordinate_Source"].isna()]

print("========== MISSING COORDINATE SOURCES ==========")
print("Total:", len(missing))

print(missing[
    ["Country", "State_Province", "City", "Latitude", "Longitude", "Geocoding_Status"]
].to_string(index=False))

print("\n========== COUNTRY-WISE COUNT ==========")
print(missing["Country"].value_counts().to_string())
