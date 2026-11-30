import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
FILE = BASE / "data" / "customer_coordinates.csv"
SCRIPT = BASE / "app" / "geocode_destinations.py"

df = pd.read_csv(FILE, dtype={"Postal_Code": str})

mask = (
    (df["Country"] == "Canada") &
    (df["City"] == "Halifax") &
    (df["State_Province"] == "Nova Scotia")
)

if mask.sum() != 1:
    raise ValueError(f"Expected exactly one Halifax row, found {mask.sum()}")

df.loc[mask, "Latitude"] = 44.647401
df.loc[mask, "Longitude"] = -63.590651
df.loc[mask, "Geocoding_Status"] = "MATCHED"

df.to_csv(FILE, index=False)

# Allow Community category in future geocoding runs.
script = SCRIPT.read_text(encoding="utf-8")
script = script.replace(
    'in ("city", "town")',
    'in ("city", "town", "community")'
)
SCRIPT.write_text(script, encoding="utf-8")

print("Halifax successfully matched.")
print(df.loc[mask].to_string(index=False))

print("\n========== UPDATED SUMMARY ==========")
print(pd.crosstab(df["Country"], df["Geocoding_Status"]))
print("\nTotal matched:", (df["Geocoding_Status"] == "MATCHED").sum())
print("Total unmatched:", (df["Geocoding_Status"] != "MATCHED").sum())
