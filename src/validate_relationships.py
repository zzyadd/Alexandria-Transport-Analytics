
import csv
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
GTFS = BASE / "data/extracted/alex_gtfs/files"
GEO = BASE / "data/extracted"

def read_csv(name):
    with open(GTFS / name, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def read_geojson(name):
    matches = list(GEO.rglob(name))
    if not matches:
        raise FileNotFoundError(name)

    with open(matches[0], encoding="utf-8") as f:
        return json.load(f)["features"]

def check_fk(parent, child, parent_key, child_key):
    parent_ids = {r[parent_key] for r in parent}
    child_ids = {r[child_key] for r in child}

    missing = child_ids - parent_ids

    print(f"\n{child_key} -> {parent_key}")
    print("Parent unique IDs:", len(parent_ids))
    print("Child unique IDs:", len(child_ids))
    print("Unmatched IDs:", len(missing))

    if missing:
        print("Examples:", list(missing)[:10])

def check_unique(rows, columns, label):
    keys = [tuple(row[c] for c in columns) for row in rows]
    duplicates = len(keys) - len(set(keys))

    print(f"{label}: {len(rows)} rows, {duplicates} duplicate keys")

# Load GTFS
agency = read_csv("agency.txt")
routes = read_csv("routes.txt")
trips = read_csv("trips.txt")
stops = read_csv("stops.txt")
stop_times = read_csv("stop_times.txt")
calendar = read_csv("calendar.txt")
frequencies = read_csv("frequencies.txt")
shapes = read_csv("shapes.txt")

print("=" * 60)
print("PRIMARY KEY VALIDATION")
print("=" * 60)

check_unique(agency, ["agency_id"], "agency")
check_unique(routes, ["route_id"], "routes")
check_unique(trips, ["trip_id"], "trips")
check_unique(stops, ["stop_id"], "stops")
check_unique(stop_times, ["trip_id", "stop_sequence"], "stop_times")
check_unique(shapes, ["shape_id", "shape_pt_sequence"], "shapes")
check_unique(frequencies, ["trip_id", "start_time"], "frequencies")

print("\n" + "=" * 60)
print("FOREIGN KEY VALIDATION")
print("=" * 60)

check_fk(agency, routes, "agency_id", "agency_id")
check_fk(routes, trips, "route_id", "route_id")
check_fk(trips, stop_times, "trip_id", "trip_id")
check_fk(stops, stop_times, "stop_id", "stop_id")
check_fk(calendar, trips, "service_id", "service_id")
check_fk(trips, frequencies, "trip_id", "trip_id")
check_fk(shapes, trips, "shape_id", "shape_id")

print("\n" + "=" * 60)
print("GEOJSON RELATIONSHIPS")
print("=" * 60)

processed = read_geojson("alex_processed_trips.geojson")
observed = read_geojson("Alex_Bus_frequencies.geojson")
geo_stops = read_geojson("Alex_Stops.geojson")

route_ids = {r["route_id"] for r in routes}
agency_ids = {r["agency_id"] for r in agency}
trip_ids = {r["trip_id"] for r in trips}

processed_routes = {
    f["properties"]["route_id"] for f in processed
}
processed_agencies = {
    f["properties"]["agency_code"] for f in processed
}

print("\nProcessed trip route matches:")
print(len(processed_routes & route_ids), "/", len(processed_routes))

print("\nProcessed trip agency matches:")
print(len(processed_agencies & agency_ids), "/", len(processed_agencies))

# Check whether observer_id matches trip_id prefix
observer_ids = {
    f["properties"]["observer_id"] for f in processed
}

matched_observers = {
    observer for observer in observer_ids
    if any(tid.startswith(observer + "-") for tid in trip_ids)
}

print("\nObserver ID prefix matches:")
print(len(matched_observers), "/", len(observer_ids))

# Check observed frequency trip IDs
observed_ids = {
    f["properties"]["trip_id"] for f in observed
}

print("\nObserved frequency trip IDs:")
print("Exact GTFS matches:", len(observed_ids & trip_ids))

print("\nGeoJSON stop IDs / names:")
print("GeoJSON stops:", len(geo_stops))
print("GTFS stops:", len(stops))

print("\nValidation completed!")
