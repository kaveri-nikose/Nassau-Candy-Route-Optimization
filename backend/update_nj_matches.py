import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
FILE = BASE / "data" / "customer_coordinates.csv"

df = pd.read_csv(FILE, dtype={"Postal_Code": str})

verified = {
    "Belleville": (40.793481, -74.161159, "Belleville township"),
    "Orange": (40.768040, -74.235692, "City of Orange township")
}

for city, (lat, lon, gaz_name) in verified.items():
    mask = (
        (df["Country"] == "United States") &
        (df["State_Province"] == "New Jersey") &
        (df["City"] == city)
    )

    if mask.sum() != 1:
        raise ValueError(f"{city}: Expected exactly one row, found {mask.sum()}")

    df.loc[mask, "Latitude"] = lat
    df.loc[mask, "Longitude"] = lon
    df.loc[mask, "Coordinate_Source"] = (
        "2024 Census County Subdivisions Gazetteer: " + gaz_name
    )
    df.loc[mask, "Geocoding_Status"] = "MATCHED"

df.to_csv(FILE, index=False)

print("========== VERIFIED MUNICIPAL MATCHES UPDATED ==========")
print(
    df[
        (df["Country"] == "United States") &
        (df["State_Province"] == "New Jersey") &
        (df["City"].isin(verified))
    ][["City", "Latitude", "Longitude", "Coordinate_Source", "Geocoding_Status"]]
    .to_string(index=False)
)

print("\n========== UPDATED SUMMARY ==========")
print(pd.crosstab(df["Country"], df["Geocoding_Status"]))
print("\nTotal matched:", (df["Geocoding_Status"] == "MATCHED").sum())
print("Total unmatched:", (df["Geocoding_Status"] != "MATCHED").sum())
