import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "us_gazetteer"

places = pd.read_csv(
    DATA / "2024_Gaz_place_national.txt",
    sep="\t", dtype=str
)
subdivisions = pd.read_csv(
    DATA / "2024_Gaz_cousubs_national.txt",
    sep="\t", dtype=str
)

places.columns = places.columns.str.strip()
subdivisions.columns = subdivisions.columns.str.strip()

checks = [
    ("Fairfield", "CT", "subdivision", "Fairfield"),
    ("Milford", "CT", "place", "Milford city (balance)"),
    ("Athens", "GA", "place", "Athens-Clarke County unified government (balance)"),
    ("Macon", "GA", "place", "Macon-Bibb County"),
    ("Indianapolis", "IN", "place", "Indianapolis city (balance)"),
    ("Canton", "MI", "subdivision", "Canton"),
    ("Nashville", "TN", "place", "Nashville-Davidson metropolitan government (balance)")
]

print("========== FINAL 7 DESTINATION VERIFICATION ==========")

for city, state, source_type, expected_name in checks:
    source = places if source_type == "place" else subdivisions
    match = source[
        (source["USPS"].str.strip() == state) &
        (source["NAME"].str.strip().str.casefold() == expected_name.casefold())
    ]

    print(f"\n{city}, {state} | Expected: {expected_name}")

    if match.empty:
        print("NOT FOUND - requires further verification")
    else:
        print(match[["NAME", "GEOID", "INTPTLAT", "INTPTLONG"]].to_string(index=False))

print("\nVerification complete. No CSV modified.")
