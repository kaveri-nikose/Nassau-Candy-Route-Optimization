import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

FACTORY_COORDINATES = {
    "Lot's O' Nuts": (32.881893, -111.768036),
    "Wicked Choccy's": (32.076176, -81.088371),
    "Sugar Shack": (48.119140, -96.181150),
    "Secret Factory": (41.446333, -90.565487),
    "The Other Factory": (35.117500, -89.971107)
}

print("\n========== FACTORY COORDINATES ==========")

for factory, (latitude, longitude) in FACTORY_COORDINATES.items():
    print(
        f"{factory:25} | "
        f"Latitude: {latitude:12.6f} | "
        f"Longitude: {longitude:12.6f}"
    )

coordinates_df = pd.DataFrame([
    {
        "Factory": factory,
        "Factory_Latitude": latitude,
        "Factory_Longitude": longitude
    }
    for factory, (latitude, longitude) in FACTORY_COORDINATES.items()
])

output_path = BASE_DIR / "data" / "factory_coordinates.csv"
coordinates_df.to_csv(output_path, index=False)

print("\nSaved:", output_path)
print("Total Factories:", len(coordinates_df))
print("\n========== COORDINATE SETUP COMPLETED ==========")
