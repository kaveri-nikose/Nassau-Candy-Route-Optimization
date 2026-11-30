import pandas as pd
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = BASE_DIR / "data" / "factory_destination_distances.csv"
STOPS_PATH = BASE_DIR / "data" / "improved_route_stops.csv"
SUMMARY_PATH = BASE_DIR / "data" / "route_optimization_comparison.csv"

MAX_PASSES = 50
TOLERANCE = 1e-9

def distance_matrix(coords):
    radius = 6371.0

    lat = np.radians(coords[:, 0])
    lon = np.radians(coords[:, 1])

    dlat = lat[:, None] - lat[None, :]
    dlon = lon[:, None] - lon[None, :]

    a = (
        np.sin(dlat / 2) ** 2
        + np.cos(lat[:, None]) * np.cos(lat[None, :])
        * np.sin(dlon / 2) ** 2
    )

    return 2 * radius * np.arcsin(np.sqrt(np.clip(a, 0, 1)))

def route_length(route, matrix):
    return matrix[route[:-1], route[1:]].sum()

def optimize_2opt(route, matrix):
    route = route.copy()
    n = len(route) - 1
    passes = 0

    while passes < MAX_PASSES:
        best_delta = -TOLERANCE
        best_i = None
        best_j = None

        for i in range(n - 1):
            a = route[i]
            b = route[i + 1]

            for j in range(i + 2, n):
                c = route[j]
                d = route[j + 1]

                old_cost = matrix[a, b] + matrix[c, d]
                new_cost = matrix[a, c] + matrix[b, d]
                delta = new_cost - old_cost

                if delta < best_delta:
                    best_delta = delta
                    best_i = i
                    best_j = j

        if best_i is None:
            break

        route[best_i + 1:best_j + 1] = (
            route[best_i + 1:best_j + 1][::-1]
        )

        passes += 1

    return route, passes

df = pd.read_csv(INPUT_PATH)

all_stops = []
summaries = []

for factory, group in df.groupby("Factory", sort=True):

    group = (
        group.drop_duplicates(
            ["Country/Region", "State/Province", "City"]
        )
        .reset_index(drop=True)
    )

    factory_lat = group["Factory_Latitude"].iloc[0]
    factory_lon = group["Factory_Longitude"].iloc[0]

    destination_coords = group[
        ["Latitude", "Longitude"]
    ].to_numpy(dtype=float)

    coords = np.vstack([
        [factory_lat, factory_lon],
        destination_coords
    ])

    matrix = distance_matrix(coords)

    # Existing nearest-neighbor order
    original_route = np.arange(1, len(group) + 1)

    # Reconstruct the nearest-neighbor sequence from saved baseline
    baseline_path = BASE_DIR / "data" / "optimized_route_stops.csv"
    baseline = pd.read_csv(baseline_path)

    baseline = baseline[
        (baseline["Factory"] == factory)
        & (baseline["Stop_Type"] == "Destination")
    ].sort_values("Stop_Number")

    lookup = {
        (row["Country/Region"], row["State/Province"], row["City"]): idx + 1
        for idx, row in group.iterrows()
    }

    original_route = np.array([
        lookup[(row.Country, row.State, row.City)]
        for row in baseline.itertuples()
    ], dtype=int)

    route = np.concatenate(([0], original_route, [0]))

    before = route_length(route, matrix)

    improved_route, passes = optimize_2opt(route, matrix)

    after = route_length(improved_route, matrix)

    improvement = before - after
    improvement_pct = (
        improvement / before * 100 if before else 0
    )

    cumulative = 0.0

    for stop_number, node in enumerate(improved_route[1:], start=1):
        previous = improved_route[stop_number - 1]
        leg = matrix[previous, node]
        cumulative += leg

        if node == 0:
            all_stops.append({
                "Factory": factory,
                "Stop_Number": stop_number,
                "Stop_Type": "Return to Factory",
                "City": factory,
                "Latitude": factory_lat,
                "Longitude": factory_lon,
                "Leg_Distance_KM": round(leg, 2),
                "Cumulative_Distance_KM": round(cumulative, 2)
            })
        else:
            destination = group.iloc[node - 1]

            all_stops.append({
                "Factory": factory,
                "Stop_Number": stop_number,
                "Stop_Type": "Destination",
                "Country": destination["Country/Region"],
                "State": destination["State/Province"],
                "City": destination["City"],
                "Latitude": destination["Latitude"],
                "Longitude": destination["Longitude"],
                "Leg_Distance_KM": round(leg, 2),
                "Cumulative_Distance_KM": round(cumulative, 2)
            })

    summaries.append({
        "Factory": factory,
        "Destinations": len(group),
        "Nearest_Neighbor_KM": round(before, 2),
        "Two_Opt_KM": round(after, 2),
        "Distance_Reduced_KM": round(improvement, 2),
        "Improvement_Percent": round(improvement_pct, 2),
        "Optimization_Passes": passes
    })

stops = pd.DataFrame(all_stops)
summary = pd.DataFrame(summaries)

stops.to_csv(STOPS_PATH, index=False)
summary.to_csv(SUMMARY_PATH, index=False)

print("\n========== 2-OPT ROUTE COMPARISON ==========")
print(summary.to_string(index=False))

print("\n========== TOTAL COMPARISON ==========")
before_total = summary["Nearest_Neighbor_KM"].sum()
after_total = summary["Two_Opt_KM"].sum()

print("Nearest Neighbor:", round(before_total, 2), "km")
print("2-Opt distance:", round(after_total, 2), "km")
print("Distance reduced:", round(before_total - after_total, 2), "km")
print(
    "Overall improvement:",
    round((before_total - after_total) / before_total * 100, 2),
    "%"
)

if after_total > before_total + 0.01:
    raise ValueError("2-Opt increased the total route distance.")

print("\nPASS: 2-Opt optimization completed.")
print("Improved routes:", STOPS_PATH)
print("Comparison:", SUMMARY_PATH)



