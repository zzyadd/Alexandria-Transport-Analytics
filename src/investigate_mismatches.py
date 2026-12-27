
import csv
import json
import re
import unicodedata
from pathlib import Path
from math import radians, sin, cos, sqrt, atan2

BASE = Path(__file__).resolve().parent.parent
GTFS = BASE / "data/extracted/alex_gtfs/files"
GEO = BASE / "data/extracted"

def read_csv(name):
    with open(GTFS / name, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def read_geo(name):
    path = next(GEO.rglob(name))
    with open(path, encoding="utf-8") as f:
        return json.load(f)["features"]

def normalize(value):
    value = unicodedata.normalize("NFKC", str(value))
    return re.sub(r"[\W_]+", "", value).lower()

def distance_m(lat1, lon1, lat2, lon2):
    R = 6371000
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)

    a = (
        sin(dlat / 2) ** 2
        + cos(radians(lat1))
        * cos(radians(lat2))
        * sin(dlon / 2) ** 2
    )

    return 2 * R * atan2(sqrt(a), sqrt(1 - a))

# --------------------------------
# 1. Stop matching
# --------------------------------

gtfs_stops = read_csv("stops.txt")
geo_stops = read_geo("Alex_Stops.geojson")

geo_names = {
    normalize(f["properties"].get("stop_name", ""))
    for f in geo_stops
}

gtfs_names = {
    normalize(s["stop_name"])
    for s in gtfs_stops
}

print("\n=== STOP NAME MATCHING ===")
print("GTFS stops:", len(gtfs_stops))
print("GeoJSON stops:", len(geo_stops))
print("Matched normalized names:", len(gtfs_names & geo_names))

print("\nGTFS names not found in GeoJSON:")
for stop in gtfs_stops:
    if normalize(stop["stop_name"]) not in geo_names:
        print(stop["stop_id"], stop["stop_name"])

print("\nGeoJSON names not found in GTFS:")
for feature in geo_stops:
    name = feature["properties"].get("stop_name", "")
    if normalize(name) not in gtfs_names:
        print(feature["properties"])

# Find nearest GeoJSON point for each unmatched GTFS stop
print("\nNearest GeoJSON candidates for unmatched stops:")

for stop in gtfs_stops:
    if normalize(stop["stop_name"]) in geo_names:
        continue

    lat = float(stop["stop_lat"])
    lon = float(stop["stop_lon"])

    candidates = []

    for feature in geo_stops:
        coordinates = feature["geometry"]["coordinates"]
        geo_lon, geo_lat = coordinates[:2]

        d = distance_m(lat, lon, geo_lat, geo_lon)

        candidates.append((
            d,
            feature["properties"].get("stop_name")
        ))

    if candidates:
        nearest = min(candidates)
        print(
            stop["stop_name"],
            "->",
            nearest[1],
            f"({nearest[0]:.1f} meters)"
        )

# --------------------------------
# 2. Frequency investigation
# --------------------------------

trips = read_csv("trips.txt")
processed = read_geo("alex_processed_trips.geojson")
observed = read_geo("Alex_Bus_frequencies.geojson")

trip_ids = {t["trip_id"] for t in trips}

observer_ids = {
    f["properties"]["observer_id"]
    for f in processed
}

observed_ids = {
    str(f["properties"]["trip_id"])
    for f in observed
}

print("\n=== FREQUENCY ID INVESTIGATION ===")

print("Observed IDs:", len(observed_ids))
print("GTFS exact matches:", len(observed_ids & trip_ids))
print("Processed observer exact matches:",
      len(observed_ids & observer_ids))

print("\nObserved IDs matching GTFS prefixes:")

prefix_matches = {
    oid for oid in observed_ids
    if any(tid.startswith(oid + "-") for tid in trip_ids)
}

print(len(prefix_matches), "/", len(observed_ids))

print("\nSample observed frequency records:")

for feature in observed[:5]:
    print(feature["properties"])

# --------------------------------
# 3. Unused agencies
# --------------------------------

agencies = read_csv("agency.txt")
routes = read_csv("routes.txt")

used_agencies = {r["agency_id"] for r in routes}

print("\n=== UNUSED AGENCIES ===")

for agency in agencies:
    if agency["agency_id"] not in used_agencies:
        print(agency)

print("\nInvestigation completed!")
