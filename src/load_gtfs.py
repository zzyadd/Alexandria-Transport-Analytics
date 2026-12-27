
import csv
import os
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# =========================================
# CONFIGURATION
# =========================================

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

GTFS_DIR = BASE_DIR / "data" / "extracted" / "alex_gtfs" / "files"

DB_PASSWORD = os.environ.get("DB_PASSWORD")

if not DB_PASSWORD:
    raise RuntimeError(
        "DB_PASSWORD is not set. Export it before running this script."
    )

DB_URL = URL.create(
    drivername="postgresql+psycopg",
    username=os.environ.get("DB_USER", "postgres"),
    password=DB_PASSWORD,
    host=os.environ.get("DB_HOST", "172.24.224.1"),
    port=int(os.environ.get("DB_PORT", "5432")),
    database=os.environ.get("DB_NAME", "alexandria_transport"),
)

engine = create_engine(DB_URL)


# =========================================
# HELPERS
# =========================================

def read_csv(filename):
    path = GTFS_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing GTFS file: {path}")

    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def as_int(value):
    return int(value) if value not in (None, "") else None


def as_float(value):
    return float(value) if value not in (None, "") else None


def as_date(value):
    return (
        datetime.strptime(value, "%Y%m%d").date()
        if value else None
    )


def load_table(conn, table_name, filename, transform, statement):
    raw_rows = read_csv(filename)
    rows = [transform(row) for row in raw_rows]

    if not rows:
        print(f"{table_name}: 0 rows")
        return

    conn.execute(text(statement), rows)

    count = conn.execute(
        text(f"SELECT COUNT(*) FROM {table_name}")
    ).scalar_one()

    print(f"{table_name}: inserted {len(rows)} rows | DB count: {count}")

    if count != len(rows):
        raise RuntimeError(
            f"Unexpected count in {table_name}: {count}"
        )


# =========================================
# TRANSFORMS
# =========================================

def agency(row):
    return {
        "agency_id": row["agency_id"],
        "agency_name": row["agency_name"],
        "agency_url": row.get("agency_url") or None,
        "agency_timezone": row["agency_timezone"],
    }


def calendar(row):
    return {
        "service_id": row["service_id"],
        "monday": as_int(row["monday"]),
        "tuesday": as_int(row["tuesday"]),
        "wednesday": as_int(row["wednesday"]),
        "thursday": as_int(row["thursday"]),
        "friday": as_int(row["friday"]),
        "saturday": as_int(row["saturday"]),
        "sunday": as_int(row["sunday"]),
        "start_date": as_date(row["start_date"]),
        "end_date": as_date(row["end_date"]),
    }


def route(row):
    return {
        "route_id": row["route_id"],
        "agency_id": row.get("agency_id") or None,
        "route_long_name": row.get("route_long_name") or None,
        "route_short_name": row.get("route_short_name") or None,
        "route_type": as_int(row.get("route_type")),
        "continuous_pickup": as_int(row.get("continuous_pickup")),
        "continuous_drop_off": as_int(row.get("continuous_drop_off")),
    }


def stop(row):
    return {
        "stop_id": row["stop_id"],
        "stop_name": row.get("stop_name") or None,
        "stop_lat": as_float(row.get("stop_lat")),
        "stop_lon": as_float(row.get("stop_lon")),
    }


def trip(row):
    return {
        "trip_id": row["trip_id"],
        "route_id": row["route_id"],
        "service_id": row.get("service_id") or None,
        "trip_headsign": row.get("trip_headsign") or None,
        "direction_id": as_int(row.get("direction_id")),
        "shape_id": row.get("shape_id") or None,
    }


def stop_time(row):
    return {
        "trip_id": row["trip_id"],
        "stop_id": row["stop_id"],
        "stop_sequence": as_int(row["stop_sequence"]),
        "arrival_time": row.get("arrival_time") or None,
        "departure_time": row.get("departure_time") or None,
        "timepoint": as_int(row.get("timepoint")),
    }


def shape(row):
    return {
        "shape_id": row["shape_id"],
        "shape_pt_sequence": as_int(row["shape_pt_sequence"]),
        "shape_pt_lat": as_float(row["shape_pt_lat"]),
        "shape_pt_lon": as_float(row["shape_pt_lon"]),
    }


def frequency(row):
    return {
        "trip_id": row["trip_id"],
        "start_time": row["start_time"],
        "end_time": row["end_time"],
        "headway_secs": as_int(row["headway_secs"]),
    }


def feed_info(row):
    return {
        "feed_publisher_name": row.get("feed_publisher_name") or None,
        "feed_publisher_url": row.get("feed_publisher_url") or None,
        "feed_contact_url": row.get("feed_contact_url") or None,
        "feed_start_date": as_date(row.get("feed_start_date")),
        "feed_end_date": as_date(row.get("feed_end_date")),
        "feed_version": row.get("feed_version") or None,
        "feed_lang": row.get("feed_lang") or None,
    }


# =========================================
# SQL INSERT STATEMENTS
# =========================================

STATEMENTS = [
    (
        "gtfs.agency",
        "agency.txt",
        agency,
        """
        INSERT INTO gtfs.agency
        (agency_id, agency_name, agency_url, agency_timezone)
        VALUES
        (:agency_id, :agency_name, :agency_url, :agency_timezone)
        """
    ),
    (
        "gtfs.calendar",
        "calendar.txt",
        calendar,
        """
        INSERT INTO gtfs.calendar
        (service_id, monday, tuesday, wednesday, thursday,
         friday, saturday, sunday, start_date, end_date)
        VALUES
        (:service_id, :monday, :tuesday, :wednesday, :thursday,
         :friday, :saturday, :sunday, :start_date, :end_date)
        """
    ),
    (
        "gtfs.routes",
        "routes.txt",
        route,
        """
        INSERT INTO gtfs.routes
        (route_id, agency_id, route_long_name, route_short_name,
         route_type, continuous_pickup, continuous_drop_off)
        VALUES
        (:route_id, :agency_id, :route_long_name, :route_short_name,
         :route_type, :continuous_pickup, :continuous_drop_off)
        """
    ),
    (
        "gtfs.stops",
        "stops.txt",
        stop,
        """
        INSERT INTO gtfs.stops
        (stop_id, stop_name, stop_lat, stop_lon, geom)
        VALUES
        (:stop_id, :stop_name, :stop_lat, :stop_lon,
         CASE
           WHEN :stop_lon IS NOT NULL AND :stop_lat IS NOT NULL
           THEN ST_SetSRID(ST_MakePoint(:stop_lon, :stop_lat), 4326)
           ELSE NULL
         END)
        """
    ),
    (
        "gtfs.trips",
        "trips.txt",
        trip,
        """
        INSERT INTO gtfs.trips
        (trip_id, route_id, service_id, trip_headsign,
         direction_id, shape_id)
        VALUES
        (:trip_id, :route_id, :service_id, :trip_headsign,
         :direction_id, :shape_id)
        """
    ),
    (
        "gtfs.stop_times",
        "stop_times.txt",
        stop_time,
        """
        INSERT INTO gtfs.stop_times
        (trip_id, stop_id, stop_sequence, arrival_time,
         departure_time, timepoint)
        VALUES
        (:trip_id, :stop_id, :stop_sequence, :arrival_time,
         :departure_time, :timepoint)
        """
    ),
    (
        "gtfs.shapes",
        "shapes.txt",
        shape,
        """
        INSERT INTO gtfs.shapes
        (shape_id, shape_pt_sequence, shape_pt_lat, shape_pt_lon, geom)
        VALUES
        (:shape_id, :shape_pt_sequence, :shape_pt_lat, :shape_pt_lon,
         CASE
           WHEN :shape_pt_lon IS NOT NULL AND :shape_pt_lat IS NOT NULL
           THEN ST_SetSRID(
               ST_MakePoint(:shape_pt_lon, :shape_pt_lat), 4326
           )
           ELSE NULL
         END)
        """
    ),
    (
        "gtfs.frequencies",
        "frequencies.txt",
        frequency,
        """
        INSERT INTO gtfs.frequencies
        (trip_id, start_time, end_time, headway_secs)
        VALUES
        (:trip_id, :start_time, :end_time, :headway_secs)
        """
    ),
    (
        "gtfs.feed_info",
        "feed_info.txt",
        feed_info,
        """
        INSERT INTO gtfs.feed_info
        (feed_info_id, feed_publisher_name, feed_publisher_url,
         feed_contact_url, feed_start_date, feed_end_date,
         feed_version, feed_lang)
        VALUES
        (1, :feed_publisher_name, :feed_publisher_url,
         :feed_contact_url, :feed_start_date, :feed_end_date,
         :feed_version, :feed_lang)
        """
    ),
]


# =========================================
# MAIN ETL
# =========================================

def main():
    print("=" * 60)
    print("ALEXANDRIA GTFS ETL")
    print("=" * 60)

    # This first version is intentionally safe:
    # it refuses to duplicate data on a second run.
    with engine.connect() as conn:
        for table_name, *_ in STATEMENTS:
            count = conn.execute(
                text(f"SELECT COUNT(*) FROM {table_name}")
            ).scalar_one()

            if count > 0:
                raise RuntimeError(
                    f"{table_name} is not empty ({count} rows). "
                    "Loader stopped to avoid duplicate data."
                )

    # All GTFS tables load in one transaction.
    # Any failure rolls back the entire load.
    with engine.begin() as conn:
        for table_name, filename, transform, statement in STATEMENTS:
            load_table(
                conn,
                table_name,
                filename,
                transform,
                statement,
            )

    print("\nGTFS loading completed successfully.")


if __name__ == "__main__":
    try:
        main()
    finally:
        engine.dispose()
