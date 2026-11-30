import pandas as pd

path = "data/customer_coordinates.csv"
df = pd.read_csv(path, dtype={"Postal_Code": str})

key = ["Country", "State_Province", "City"]

print("========== COORDINATE VALIDATION ==========")
print("Total rows:", len(df))
print("Duplicate destinations:", df.duplicated(key).sum())
print("Missing latitude:", df["Latitude"].isna().sum())
print("Missing longitude:", df["Longitude"].isna().sum())
print("Missing coordinate sources:", df["Coordinate_Source"].isna().sum())

valid_lat = df["Latitude"].between(-90, 90)
valid_lon = df["Longitude"].between(-180, 180)

print("Invalid latitude:", (~valid_lat).sum())
print("Invalid longitude:", (~valid_lon).sum())
print("Unmatched records:", (df["Geocoding_Status"] != "MATCHED").sum())

print("\n========== FINAL STATUS ==========")
if (
    len(df) == 616
    and df.duplicated(key).sum() == 0
    and df["Latitude"].notna().all()
    and df["Longitude"].notna().all()
    and valid_lat.all()
    and valid_lon.all()
    and (df["Geocoding_Status"] == "MATCHED").all()
):
    print("PASS: Coordinate master is ready.")
else:
    print("WARNING: Some validation checks failed.")
