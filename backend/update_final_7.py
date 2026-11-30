import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
FILE = BASE / "data" / "customer_coordinates.csv"

df = pd.read_csv(FILE, dtype={"Postal_Code": str})

verified = {
    ("Fairfield", "Connecticut"): (
        41.1759399, -73.2720460,
        "US Census TIGERweb: Fairfield town"
    ),
    ("Milford", "Connecticut"): (
        41.223644, -73.064556,
        "2024 Census Places Gazetteer: Milford city (balance)"
    ),
    ("Athens", "Georgia"): (
        33.949597, -83.370088,
        "2024 Census Places Gazetteer: Athens-Clarke County"
    ),
    ("Macon", "Georgia"): (
        32.808990, -83.694060,
        "2024 Census Places Gazetteer: Macon-Bibb County"
    ),
    ("Indianapolis", "Indiana"): (
        39.776664, -86.145935,
        "2024 Census Places Gazetteer: Indianapolis city (balance)"
    ),
    ("Canton", "Michigan"): (
        42.307541, -83.485775,
        "2024 Census County Subdivisions Gazetteer: Canton charter township"
    ),
    ("Nashville", "Tennessee"): (
        36.171800, -86.785002,
        "2024 Census Places Gazetteer: Nashville-Davidson metropolitan government"
    )
}

# Validate all rows before modifying anything
updates = []

for (city, state), (lat, lon, source) in verified.items():
    mask = (
        (df["Country"] == "United States") &
        (df["State_Province"] == state) &
        (df["City"] == city)
    )

    if mask.sum() != 1:
        raise ValueError(
            f"{city}, {state}: Expected 1 row, found {mask.sum()}"
        )

    if df.loc[mask, "Geocoding_Status"].iloc[0] == "MATCHED":
        raise ValueError(f"{city}, {state} is already marked MATCHED")

    updates.append((mask, lat, lon, source))

# Apply updates after all validations pass
for mask, lat, lon, source in updates:
    df.loc[mask, "Latitude"] = lat
    df.loc[mask, "Longitude"] = lon
    df.loc[mask, "Coordinate_Source"] = source
    df.loc[mask, "Geocoding_Status"] = "MATCHED"

df.to_csv(FILE, index=False)

print("========== FINAL 7 DESTINATIONS UPDATED ==========")
print(
    df[
        df["City"].isin([city for city, _ in verified]) &
        df["State_Province"].isin([state for _, state in verified])
    ][
        ["City", "State_Province", "Latitude", "Longitude",
         "Coordinate_Source", "Geocoding_Status"]
    ].to_string(index=False)
)

print("\n========== FINAL GEOCODING SUMMARY ==========")
print(pd.crosstab(df["Country"], df["Geocoding_Status"]))
matched = (df["Geocoding_Status"] == "MATCHED").sum()
unmatched = (df["Geocoding_Status"] != "MATCHED").sum()

print(f"\nTotal destinations: {len(df)}")
print(f"Matched: {matched}")
print(f"Unmatched: {unmatched}")
print(f"Coverage: {matched / len(df) * 100:.2f}%")

if unmatched:
    print("\nRemaining unmatched:")
    print(
        df[df["Geocoding_Status"] != "MATCHED"][
            ["City", "State_Province", "Country"]
        ].to_string(index=False)
    )
