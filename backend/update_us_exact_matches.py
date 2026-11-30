import pandas as pd
import re
import unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
coords_file = BASE / "data" / "customer_coordinates.csv"
gaz_file = BASE / "data" / "us_gazetteer" / "2024_Gaz_place_national.txt"

states = {
    "Alabama":"AL","Alaska":"AK","Arizona":"AZ","Arkansas":"AR",
    "California":"CA","Colorado":"CO","Connecticut":"CT","Delaware":"DE",
    "Florida":"FL","Georgia":"GA","Hawaii":"HI","Idaho":"ID",
    "Illinois":"IL","Indiana":"IN","Iowa":"IA","Kansas":"KS",
    "Kentucky":"KY","Louisiana":"LA","Maine":"ME","Maryland":"MD",
    "Massachusetts":"MA","Michigan":"MI","Minnesota":"MN",
    "Mississippi":"MS","Missouri":"MO","Montana":"MT","Nebraska":"NE",
    "Nevada":"NV","New Hampshire":"NH","New Jersey":"NJ",
    "New Mexico":"NM","New York":"NY","North Carolina":"NC",
    "North Dakota":"ND","Ohio":"OH","Oklahoma":"OK","Oregon":"OR",
    "Pennsylvania":"PA","Rhode Island":"RI","South Carolina":"SC",
    "South Dakota":"SD","Tennessee":"TN","Texas":"TX","Utah":"UT",
    "Vermont":"VT","Virginia":"VA","Washington":"WA",
    "West Virginia":"WV","Wisconsin":"WI","Wyoming":"WY"
}

def normalize(value):
    value = unicodedata.normalize("NFKD", str(value))
    value = "".join(c for c in value if not unicodedata.combining(c))
    value = value.lower().strip()
    value = re.sub(r"\bsaint\b", "st", value)
    value = re.sub(r"\b(city|town|village|borough|cdp)\b", "", value)
    return re.sub(r"[^a-z0-9]", "", value)

df = pd.read_csv(coords_file, dtype={"Postal_Code": str})
gaz = pd.read_csv(gaz_file, sep="\t", dtype=str)
gaz.columns = gaz.columns.str.strip()
gaz["NORMALIZED"] = gaz["NAME"].map(normalize)

updated = []
skipped = []

for idx, row in df.iterrows():
    if row["Country"] != "United States":
        continue
    if row["Geocoding_Status"] == "MATCHED":
        continue

    state = states.get(row["State_Province"])
    if not state:
        skipped.append(row["City"])
        continue

    target = normalize(row["City"])
    matches = gaz[
        (gaz["USPS"] == state) &
        (gaz["NORMALIZED"] == target)
    ]

    # Prefer incorporated city records (LSAD 25).
    preferred = matches[matches["LSAD"] == "25"]

    if len(preferred) == 1:
        match = preferred.iloc[0]
    elif len(matches) == 1:
        match = matches.iloc[0]
    else:
        skipped.append(f"{row['City']}, {row['State_Province']}")
        continue

    lat = pd.to_numeric(match["INTPTLAT"], errors="coerce")
    lon = pd.to_numeric(match["INTPTLONG"], errors="coerce")

    if pd.isna(lat) or pd.isna(lon):
        skipped.append(f"{row['City']}, invalid coordinates")
        continue

    df.at[idx, "Latitude"] = lat
    df.at[idx, "Longitude"] = lon
    df.at[idx, "Coordinate_Source"] = "US Census 2024 Gazetteer"
    df.at[idx, "Geocoding_Status"] = "MATCHED"

    updated.append({
        "City": row["City"],
        "State": row["State_Province"],
        "Gazetteer_Name": match["NAME"],
        "Latitude": lat,
        "Longitude": lon
    })

df.to_csv(coords_file, index=False)

print("========== VERIFIED MATCHES UPDATED ==========")
print(pd.DataFrame(updated).to_string(index=False))
print("\nUpdated:", len(updated))
print("Skipped:", len(skipped))
print("\n========== FINAL GEOCODING SUMMARY ==========")
print(pd.crosstab(df["Country"], df["Geocoding_Status"]))
print("\nTotal matched:", (df["Geocoding_Status"] == "MATCHED").sum())
print("Total unmatched:", (df["Geocoding_Status"] != "MATCHED").sum())
