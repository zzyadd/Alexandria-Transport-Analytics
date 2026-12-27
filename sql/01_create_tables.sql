
-- =========================================
-- Alexandria Transport Analytics
-- Database: alexandria_transport
-- PostgreSQL 18 + PostGIS 3.7
-- =========================================

CREATE EXTENSION IF NOT EXISTS postgis;

CREATE SCHEMA IF NOT EXISTS gtfs;
CREATE SCHEMA IF NOT EXISTS transport;
CREATE SCHEMA IF NOT EXISTS analytics;


-- =========================================
-- 1. GTFS TABLES
-- =========================================

CREATE TABLE IF NOT EXISTS gtfs.agency (
    agency_id TEXT PRIMARY KEY,
    agency_name TEXT NOT NULL,
    agency_url TEXT,
    agency_timezone TEXT NOT NULL
);


CREATE TABLE IF NOT EXISTS gtfs.routes (
    route_id TEXT PRIMARY KEY,
    agency_id TEXT REFERENCES gtfs.agency(agency_id),
    route_long_name TEXT,
    route_short_name TEXT,
    route_type SMALLINT,
    continuous_pickup SMALLINT,
    continuous_drop_off SMALLINT
);


CREATE TABLE IF NOT EXISTS gtfs.calendar (
    service_id TEXT PRIMARY KEY,
    monday SMALLINT,
    tuesday SMALLINT,
    wednesday SMALLINT,
    thursday SMALLINT,
    friday SMALLINT,
    saturday SMALLINT,
    sunday SMALLINT,
    start_date DATE,
    end_date DATE
);


CREATE TABLE IF NOT EXISTS gtfs.stops (
    stop_id TEXT PRIMARY KEY,
    stop_name TEXT,
    stop_lat DOUBLE PRECISION,
    stop_lon DOUBLE PRECISION,
    geom geometry(Point, 4326)
);


CREATE TABLE IF NOT EXISTS gtfs.trips (
    trip_id TEXT PRIMARY KEY,
    route_id TEXT NOT NULL REFERENCES gtfs.routes(route_id),
    service_id TEXT REFERENCES gtfs.calendar(service_id),
    trip_headsign TEXT,
    direction_id SMALLINT,
    shape_id TEXT
);


CREATE TABLE IF NOT EXISTS gtfs.stop_times (
    trip_id TEXT NOT NULL REFERENCES gtfs.trips(trip_id),
    stop_id TEXT NOT NULL REFERENCES gtfs.stops(stop_id),
    stop_sequence INTEGER NOT NULL,
    arrival_time TEXT,
    departure_time TEXT,
    timepoint SMALLINT,
    PRIMARY KEY (trip_id, stop_sequence)
);


CREATE TABLE IF NOT EXISTS gtfs.shapes (
    shape_id TEXT NOT NULL,
    shape_pt_sequence INTEGER NOT NULL,
    shape_pt_lat DOUBLE PRECISION,
    shape_pt_lon DOUBLE PRECISION,
    geom geometry(Point, 4326),
    PRIMARY KEY (shape_id, shape_pt_sequence)
);


CREATE TABLE IF NOT EXISTS gtfs.frequencies (
    trip_id TEXT NOT NULL REFERENCES gtfs.trips(trip_id),
    start_time TEXT NOT NULL,
    end_time TEXT,
    headway_secs INTEGER,
    PRIMARY KEY (trip_id, start_time)
);


CREATE TABLE IF NOT EXISTS gtfs.feed_info (
    feed_info_id SMALLINT PRIMARY KEY DEFAULT 1
        CHECK (feed_info_id = 1),
    feed_publisher_name TEXT,
    feed_publisher_url TEXT,
    feed_contact_url TEXT,
    feed_start_date DATE,
    feed_end_date DATE,
    feed_version TEXT,
    feed_lang TEXT
);


-- =========================================
-- 2. TRANSPORT TABLES
-- =========================================

CREATE TABLE IF NOT EXISTS transport.geo_stops (
    gid TEXT PRIMARY KEY,
    stop_name TEXT,
    name_ar TEXT,
    geom geometry(Point, 4326)
);


CREATE TABLE IF NOT EXISTS transport.bus_terminals (
    gid TEXT PRIMARY KEY,
    name TEXT,
    name_ar TEXT,
    geom geometry(MultiPolygon, 4326)
);


CREATE TABLE IF NOT EXISTS transport.processed_trips (
    gid TEXT PRIMARY KEY,
    route_id TEXT REFERENCES gtfs.routes(route_id),
    observer_id TEXT,
    direction_id SMALLINT,
    origin TEXT,
    destination TEXT,
    agency_code TEXT REFERENCES gtfs.agency(agency_id),
    vehicle_name TEXT,
    fare NUMERIC(10, 2),
    len_km NUMERIC(10, 3),
    geom geometry(LineString, 4326)
);


CREATE TABLE IF NOT EXISTS transport.observed_frequencies (
    gid TEXT PRIMARY KEY,
    trip_id TEXT,
    status TEXT,
    created_at TEXT,
    finished_at TEXT,
    origin TEXT,
    destination TEXT,
    observation_duration NUMERIC,
    agency TEXT,
    observations_count INTEGER,
    avg_headway_sec NUMERIC(12, 2),
    geom geometry(Point, 4326)
);


-- =========================================
-- 3. ANALYTICS
-- =========================================

CREATE TABLE IF NOT EXISTS analytics.stop_mapping (
    gtfs_stop_id TEXT PRIMARY KEY
        REFERENCES gtfs.stops(stop_id),

    geo_stop_gid TEXT
        REFERENCES transport.geo_stops(gid),

    match_method TEXT,
    distance_m NUMERIC(10, 2),
    confidence TEXT,
    reviewed BOOLEAN DEFAULT FALSE,
    notes TEXT
);


-- =========================================
-- 4. INDEXES
-- =========================================

-- GTFS indexes
CREATE INDEX IF NOT EXISTS idx_gtfs_routes_agency
ON gtfs.routes(agency_id);

CREATE INDEX IF NOT EXISTS idx_gtfs_trips_route
ON gtfs.trips(route_id);

CREATE INDEX IF NOT EXISTS idx_gtfs_trips_service
ON gtfs.trips(service_id);

CREATE INDEX IF NOT EXISTS idx_gtfs_stop_times_stop
ON gtfs.stop_times(stop_id);

CREATE INDEX IF NOT EXISTS idx_gtfs_shapes_shape
ON gtfs.shapes(shape_id);

-- Spatial indexes
CREATE INDEX IF NOT EXISTS idx_gtfs_stops_geom
ON gtfs.stops USING GIST(geom);

CREATE INDEX IF NOT EXISTS idx_gtfs_shapes_geom
ON gtfs.shapes USING GIST(geom);

CREATE INDEX IF NOT EXISTS idx_transport_geo_stops_geom
ON transport.geo_stops USING GIST(geom);

CREATE INDEX IF NOT EXISTS idx_transport_terminals_geom
ON transport.bus_terminals USING GIST(geom);

CREATE INDEX IF NOT EXISTS idx_transport_processed_trips_geom
ON transport.processed_trips USING GIST(geom);

CREATE INDEX IF NOT EXISTS idx_transport_observed_frequencies_geom
ON transport.observed_frequencies USING GIST(geom);

-- Transport indexes
CREATE INDEX IF NOT EXISTS idx_processed_trips_observer
ON transport.processed_trips(observer_id);

CREATE INDEX IF NOT EXISTS idx_observed_frequencies_trip
ON transport.observed_frequencies(trip_id);
