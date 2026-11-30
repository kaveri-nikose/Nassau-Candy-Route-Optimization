import pandas as pd
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = BASE_DIR / "data" / "factory_destination_demand.csv"
OUTPUT_PATH = BASE_DIR / "data" / "factory_destination_distances.csv"

df = pd.read_csv(INPUT_PATH)

def haversine(lat1, lon1, lat2, lon2):
    earth_radius = 6371.0

    lat1, lon1, lat2, lon2 = np.radians(
        [lat1, lon1, lat2, lon2]
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        np.sin(dlat / 2) ** 2
        + np.cos(lat1) * np.cos(lat2)
        * np.sin(dlon / 2) ** 2
    )

    return 2 * earth_radius * np.arcsin(np.sqrt(a))

required = [
    "Factory", "City", "Country/Region",
    "Factory_Latitude", "Factory_Longitude",
    "Latitude", "Longitude", "Total_Units", "Total_Sales"
]

missing = [col for col in required if col not in df.columns]

if missing:
    raise ValueError(f"Missing columns: {missing}")

if df[required].isnull().any().any():
    raise ValueError("Missing values found in required columns.")

df["Distance_KM"] = haversine(
    df["Factory_Latitude"].to_numpy(),
    df["Factory_Longitude"].to_numpy(),
    df["Latitude"].to_numpy(),
    df["Longitude"].to_numpy()
)

df["Distance_KM"] = df["Distance_KM"].round(2)

if (df["Distance_KM"] < 0).any():
    raise ValueError("Invalid negative distance.")

df = df.sort_values(
    ["Factory", "Distance_KM"]
).reset_index(drop=True)

df.to_csv(OUTPUT_PATH, index=False)

print("\n========== DISTANCE MATRIX SUMMARY ==========")
print("Factory-destination pairs:", len(df))
print("Unique factories:", df["Factory"].nunique())
print("Unique destinations:", df[
    ["Country/Region", "State/Province", "City"]
].drop_duplicates().shape[0])

print("\n========== DISTANCE STATISTICS ==========")
print("Minimum distance:", df["Distance_KM"].min(), "km")
print("Maximum distance:", df["Distance_KM"].max(), "km")
print("Average distance:", round(df["Distance_KM"].mean(), 2), "km")

print("\n========== NEAREST DESTINATION PER FACTORY ==========")
print(
    df.loc[df.groupby("Factory")["Distance_KM"].idxmin(), [
        "Factory", "City", "Distance_KM"
    ]].to_string(index=False)
)

print("\nPASS: Distance calculation completed.")
print("Saved:", OUTPUT_PATH)
