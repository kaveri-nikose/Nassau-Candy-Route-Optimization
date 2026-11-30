import pandas as pd
import urllib.request
import urllib.parse
import json
import re
import time
import unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
FILE = BASE / "data" / "customer_coordinates.csv"

df = pd.read_csv(FILE, dtype={"Postal_Code": str})

def find_col(name):
    for col in df.columns:
        if col.lower() == name.lower():
            return col
    raise ValueError(f"Required column not found: {name}. Available: {list(df.columns)}")

CITY = find_col("City")
PROVINCE = find_col("State_Province")
COUNTRY = find_col("Country")
STATUS = find_col("Geocoding_Status")
LAT = find_col("Latitude")
LNG = find_col("Longitude")

def norm(value):
    value = unicodedata.normalize("NFKD", str(value))
    value = "".join(c for c in value if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", value.lower())

aliases = {
    "Montreal": "Montreal",
    "Quebec City": "Quebec"
}

canada_rows = df[
    (df[COUNTRY] == "Canada") &
    (df[STATUS] != "MATCHED")
]

updated = 0
failed = []

print("\n========== FINAL CANADIAN GEOCODING ==========")

for idx, row in canada_rows.iterrows():
    city = str(row[CITY])
    province = str(row[PROVINCE])
    query = aliases.get(city, city)

    params = urllib.parse.urlencode({
        "q": query,
        "keys": "geonames",
        "lang": "en"
    })

    url = "https://geolocator.api.geo.ca/?" + params

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "NassauCandyRouteOptimization/1.0"}
        )

        with urllib.request.urlopen(request, timeout=30) as response:
            results = json.loads(response.read().decode("utf-8"))

        matches = [
            item for item in results
            if item.get("key") == "geonames"
            and norm(item.get("name", "")) == norm(query)
            and norm(item.get("province", "")) == norm(province)
            and str(item.get("category", "")).lower() in ("city", "town", "community")
            and item.get("lat") is not None
            and item.get("lng") is not None
        ]

        if not matches:
            failed.append(f"{city}, {province}")
            print(f"NOT MATCHED: {city}, {province}")
            continue

        # Prefer City over Town if both exact matches exist.
        matches.sort(
            key=lambda x: 0 if x.get("category", "").lower() == "city" else 1
        )

        match = matches[0]

        df.at[idx, LAT] = float(match["lat"])
        df.at[idx, LNG] = float(match["lng"])
        df.at[idx, STATUS] = "MATCHED"

        updated += 1
        print(
            f"MATCHED: {city}, {province} "
            f"| {match['lat']}, {match['lng']}"
        )

    except Exception as error:
        failed.append(f"{city}, {province}: {error}")
        print(f"ERROR: {city} | {error}")

    time.sleep(0.3)

df.to_csv(FILE, index=False)

print("\n========== FINAL SUMMARY ==========")
print("New Canadian matches:", updated)
print("Still unmatched:", len(failed))
print("\nCountry-wise geocoding status:")
print(pd.crosstab(df[COUNTRY], df[STATUS]))

print("\nTotal destinations:", len(df))
print("Total matched:", (df[STATUS] == "MATCHED").sum())
print("Total unmatched:", (df[STATUS] != "MATCHED").sum())

if failed:
    print("\nRemaining issues:")
    for item in failed:
        print("-", item)

print("\nUpdated file:", FILE)
