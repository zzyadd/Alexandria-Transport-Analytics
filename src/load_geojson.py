
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# --------------------------------------------------
# 1. Paths and database connection
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DATA_DIR = BASE_DIR / "data" / "extracted"

DB_PASSWORD = os.getenv("DB_PASSWORD")

if not DB_PASSWORD:
    raise RuntimeError(
        "DB_PASSWORD is not set. Export it before running this script."
    )

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=os.environ.get("DB_USER", "postgres"),
    password=DB_PASSWORD,
    host=os.environ.get("DB_HOST", "172.24.224.1"),
    port=int(os.environ.get("DB_PORT", "5432")),
    database=os.environ.get("DB_NAME", "alexandria_transport"),
)

engine = create_engine(DATABASE_URL)


# --------------------------------------------------
# 2. Helper functions
# --------------------------------------------------

def find_geojson(filename):
    matches = list(DATA_DIR.rglob(filename))

    if len(matches) != 1:
        raise RuntimeError(
            f"Expected exactly one {filename}, found {len(matches)}"
        )

    return matches[0]


def read_features(filename):
    path = find_geojson(filename)

    with open(path, encoding="utf-8") as file:
        data = json.load(file)

    features = data.get("features", [])

    if not features:
        raise RuntimeError(f"No features found in {filename}")

    return features


def as_int(value):
    return int(value) if value is not None else None


def as_float(value):
    return float(value) if value is not None else None


def get_properties(feature):
    return feature.get("properties") or {}


def get_geometry(feature):
    geometry = feature.get("geometry")

    if not geometry:
        raise ValueError("Feature has no geometry")

    return json.dumps(geometry)


# --------------------------------------------------
# 3. Load GeoJSON datasets
# --------------------------------------------------

def load_geo_stops(conn):
    features = read_features("Alex_Stops.geojson")

    rows = []

    for feature in features:
        props = get_properties(feature)

        rows.append({
            "gid": str(props["gid"]),
            "stop_name": props.get("stop_name"),
            "name_ar": props.get("name_ar"),
            "geometry_json": get_geometry(feature),
        })

    stmt = text("""
        INSERT INTO transport.geo_stops
            (gid, stop_name, name_ar, geom)
        VALUES (
            :gid,
            :stop_name,
            :name_ar,
            ST_SetSRID(
                ST_GeomFromGeoJSON(:geometry_json),
                4326
            )
        )
    """)

    conn.execute(stmt, rows)
    print(f"geo_stops: inserted {len(rows)} records")


def load_observed_frequencies(conn):
    features = read_features("Alex_Bus_frequencies.geojson")

    rows = []

    for feature in features:
        props = get_properties(feature)

        rows.append({
            "gid": str(props["gid"]),
            "trip_id": props.get("trip_id"),
            "status": props.get("status"),
            "created_at": props.get("created_at"),
            "finished_at": props.get("finished_at"),
            "origin": props.get("origin"),
            "destination": props.get("destination"),
            "observation_duration": as_float(
                props.get("observation_duration")
            ),
            "agency": props.get("agency"),
            "observations_count": as_int(
                props.get("observations_count")
            ),
            "avg_headway_sec": as_float(
                props.get("avg_headway_sec")
            ),
            "geometry_json": get_geometry(feature),
        })

    stmt = text("""
        INSERT INTO transport.observed_frequencies (
            gid,
            trip_id,
            status,
            created_at,
            finished_at,
            origin,
            destination,
            observation_duration,
            agency,
            observations_count,
            avg_headway_sec,
            geom
        )
        VALUES (
            :gid,
            :trip_id,
            :status,
            :created_at,
            :finished_at,
            :origin,
            :destination,
            :observation_duration,
            :agency,
            :observations_count,
            :avg_headway_sec,
            ST_SetSRID(
                ST_GeomFromGeoJSON(:geometry_json),
                4326
            )
        )
    """)

    conn.execute(stmt, rows)
    print(
        f"observed_frequencies: inserted {len(rows)} records"
    )


def load_processed_trips(conn):
    features = read_features("alex_processed_trips.geojson")

    rows = []

    for feature in features:
        props = get_properties(feature)

        rows.append({
            "gid": str(props["gid"]),
            "route_id": props.get("route_id"),
            "observer_id": props.get("observer_id"),
            "direction_id": as_int(props.get("direction_id")),
            "origin": props.get("origin"),
            "destination": props.get("destination"),
            "agency_code": props.get("agency_code"),
            "vehicle_name": props.get("vehicle_name"),
            "fare": as_float(props.get("fare")),
            "len_km": as_float(props.get("len_km")),
            "geometry_json": get_geometry(feature),
        })

    stmt = text("""
        INSERT INTO transport.processed_trips (
            gid,
            route_id,
            observer_id,
            direction_id,
            origin,
            destination,
            agency_code,
            vehicle_name,
            fare,
            len_km,
            geom
        )
        VALUES (
            :gid,
            :route_id,
            :observer_id,
            :direction_id,
            :origin,
            :destination,
            :agency_code,
            :vehicle_name,
            :fare,
            :len_km,
            ST_SetSRID(
                ST_GeomFromGeoJSON(:geometry_json),
                4326
            )
        )
    """)

    conn.execute(stmt, rows)
    print(f"processed_trips: inserted {len(rows)} records")


def load_bus_terminals(conn):
    features = read_features("Alex_Bus_terminals.geojson")

    rows = []

    for feature in features:
        props = get_properties(feature)

        rows.append({
            "gid": str(props["gid"]),
            "name": props.get("name"),
            "name_ar": props.get("name_ar"),
            "geometry_json": get_geometry(feature),
        })

    stmt = text("""
        INSERT INTO transport.bus_terminals (
            gid,
            name,
            name_ar,
            geom
        )
        VALUES (
            :gid,
            :name,
            :name_ar,
            ST_Multi(
                ST_SetSRID(
                    ST_GeomFromGeoJSON(:geometry_json),
                    4326
                )
            )
        )
    """)

    conn.execute(stmt, rows)
    print(f"bus_terminals: inserted {len(rows)} records")


# --------------------------------------------------
# 4. Main ETL process
# --------------------------------------------------

def main():
    loaders = [
        ("geo_stops", load_geo_stops),
        ("observed_frequencies", load_observed_frequencies),
        ("processed_trips", load_processed_trips),
        ("bus_terminals", load_bus_terminals),
    ]

    print("=" * 55)
    print("Starting GeoJSON ETL")
    print("=" * 55)

    with engine.begin() as conn:

        # Prevent accidental duplicate loading
        for table_name, _ in loaders:
            count = conn.execute(
                text(f"SELECT COUNT(*) FROM transport.{table_name}")
            ).scalar_one()

            if count > 0:
                raise RuntimeError(
                    f"transport.{table_name} already contains "
                    f"{count} records. Loading cancelled."
                )

        # Execute all four loads in one transaction
        for table_name, loader in loaders:
            print(f"\nLoading {table_name}...")
            loader(conn)

        print("\nAll datasets inserted successfully.")

    # Verify after commit
    print("\n" + "=" * 55)
    print("DATABASE VERIFICATION")
    print("=" * 55)

    with engine.connect() as conn:
        total = 0

        for table_name, _ in loaders:
            count = conn.execute(
                text(f"SELECT COUNT(*) FROM transport.{table_name}")
            ).scalar_one()

            total += count
            print(f"{table_name}: {count}")

        print("-" * 55)
        print(f"TOTAL TRANSPORT RECORDS: {total}")

    engine.dispose()


if __name__ == "__main__":
    main()
