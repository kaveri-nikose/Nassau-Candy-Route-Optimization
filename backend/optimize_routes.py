import pandas as pd
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = BASE_DIR / "data" / "factory_destination_distances.csv"
STOPS_PATH = BASE_DIR / "data" / "optimized_route_stops.csv"
SUMMARY_PATH = BASE_DIR / "data" / "route_optimization_summary.csv"

df = pd.read_csv(INPUT_PATH)

def haversine_matrix(lat1, lon1, lat2, lon2):
    radius = 6371.0

    lat1 = np.radians(lat1)
    lon1 = np.radians(lon1)
    lat2 = np.radians(lat2)
    lon2 = np.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        np.sin(dlat / 2) ** 2
        + np.cos(lat1) * np.cos(lat2)
        * np.sin(dlon / 2) ** 2
    )

    return 2 * radius * np.arcsin(np.sqrt(np.clip(a, 0, 1)))

all_routes = []
summaries = []

for factory, group in df.groupby("Factory", sort=True):

    group = group.drop_duplicates(
        ["Country/Region", "State/Province", "City"]
    ).reset_index(drop=True)

    factory_lat = group["Factory_Latitude"].iloc[0]
    factory_lon = group["Factory_Longitude"].iloc[0]

    coords = group[["Latitude", "Longitude"]].to_numpy()

    visited = np.zeros(len(group), dtype=bool)
    current_lat = factory_lat
    current_lon = factory_lon

    sequence = 0
    total_distance = 0.0
    route_rows = []

    while not visited.all():

        distances = haversine_matrix(
            current_lat,
            current_lon,
            coords[:, 0],
            coords[:, 1]
        )

        distances[visited] = np.inf

        next_idx = int(np.argmin(distances))
        leg_distance = float(distances[next_idx])

        visited[next_idx] = True
        sequence += 1

        destination = group.iloc[next_idx]

        route_rows.append({
            "Factory": factory,
            "Stop_Number": sequence,
            "Stop_Type": "Destination",
            "Country": destination["Country/Region"],
            "State": destination["State/Province"],
            "City": destination["City"],
            "Latitude": destination["Latitude"],
            "Longitude": destination["Longitude"],
            "Leg_Distance_KM": round(leg_distance, 2),
            "Cumulative_Distance_KM": round(
                total_distance + leg_distance, 2
            )
        })

        total_distance += leg_distance
        current_lat, current_lon = coords[next_idx]

    return_distance = float(haversine_matrix(
        current_lat,
        current_lon,
        factory_lat,
        factory_lon
    ))

    total_distance += return_distance

    route_rows.append({
        "Factory": factory,
        "Stop_Number": sequence + 1,
        "Stop_Type": "Return to Factory",
        "Country": "",
        "State": "",
        "City": factory,
        "Latitude": factory_lat,
        "Longitude": factory_lon,
        "Leg_Distance_KM": round(return_distance, 2),
        "Cumulative_Distance_KM": round(total_distance, 2)
    })

    all_routes.extend(route_rows)

    summaries.append({
        "Factory": factory,
        "Destinations_Visited": len(group),
        "Total_Route_Distance_KM": round(total_distance, 2),
        "Average_Leg_Distance_KM": round(
            total_distance / (len(group) + 1), 2
        )
    })

stops = pd.DataFrame(all_routes)
summary = pd.DataFrame(summaries)

stops.to_csv(STOPS_PATH, index=False)
summary.to_csv(SUMMARY_PATH, index=False)

print("\n========== ROUTE OPTIMIZATION SUMMARY ==========")
print(summary.to_string(index=False))

print("\nTotal destination visits:", stops[
    stops["Stop_Type"] == "Destination"
].shape[0])

print(
    "Total estimated route distance:",
    round(summary["Total_Route_Distance_KM"].sum(), 2),
    "km"
)

print("\nPASS: Nearest Neighbor route sequencing completed.")
print("Route stops saved:", STOPS_PATH)
print("Route summary saved:", SUMMARY_PATH)
