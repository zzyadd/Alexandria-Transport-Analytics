
CREATE SCHEMA IF NOT EXISTS reporting;

-- 1. Network Overview: KPI summary
CREATE OR REPLACE VIEW reporting.v_network_overview AS
SELECT
    (SELECT COUNT(*) FROM warehouse.dim_route) AS total_routes,
    (SELECT COUNT(*) FROM warehouse.dim_stop) AS total_stops,
    (SELECT COUNT(*) FROM warehouse.dim_terminal) AS total_terminals,
    (SELECT COUNT(*) FROM warehouse.dim_trip) AS total_trips,
    (SELECT COUNT(*) FROM warehouse.fact_route_stop) AS total_route_stop_connections,
    (SELECT COUNT(*) FROM warehouse.fact_route_shape) AS total_route_directions,
    (SELECT COUNT(*) FROM warehouse.fact_gtfs_frequency) AS total_gtfs_frequency_records,
    (SELECT COUNT(*) FROM warehouse.fact_observed_frequency) AS total_observed_frequency_records;

-- 2. Route Analysis
CREATE OR REPLACE VIEW reporting.v_route_analysis AS
WITH stop_stats AS (
    SELECT
        route_key,
        COUNT(DISTINCT stop_key) AS total_stops,
        COUNT(DISTINCT direction_id) AS total_directions
    FROM warehouse.fact_route_stop
    GROUP BY route_key
),
shape_stats AS (
    SELECT
        route_key,
        AVG(length_km) AS avg_length_km,
        MIN(length_km) AS min_length_km,
        MAX(length_km) AS max_length_km
    FROM warehouse.fact_route_shape
    GROUP BY route_key
),
gtfs_stats AS (
    SELECT
        t.route_key,
        COUNT(*) AS frequency_records,
        AVG(f.headway_secs) AS avg_headway_secs,
        MIN(f.headway_secs) AS min_headway_secs,
        MAX(f.headway_secs) AS max_headway_secs
    FROM warehouse.fact_gtfs_frequency f
    JOIN warehouse.dim_trip t
        ON t.trip_key = f.trip_key
    GROUP BY t.route_key
),
observed_stats AS (
    SELECT
        route_key,
        COUNT(*) AS observed_records,
        AVG(avg_headway_sec) AS avg_observed_headway_secs
    FROM warehouse.fact_observed_frequency
    WHERE route_key IS NOT NULL
    GROUP BY route_key
)
SELECT
    r.route_key,
    r.route_id,
    r.route_short_name,
    r.route_long_name,
    r.route_type,
    a.agency_name,
    COALESCE(s.total_stops, 0) AS total_stops,
    COALESCE(s.total_directions, 0) AS total_directions,
    sh.avg_length_km,
    sh.min_length_km,
    sh.max_length_km,
    COALESCE(g.frequency_records, 0) AS gtfs_frequency_records,
    g.avg_headway_secs AS gtfs_avg_headway_secs,
    g.min_headway_secs AS gtfs_min_headway_secs,
    g.max_headway_secs AS gtfs_max_headway_secs,
    COALESCE(o.observed_records, 0) AS observed_frequency_records,
    o.avg_observed_headway_secs
FROM warehouse.dim_route r
LEFT JOIN warehouse.dim_agency a
    ON a.agency_key = r.agency_key
LEFT JOIN stop_stats s
    ON s.route_key = r.route_key
LEFT JOIN shape_stats sh
    ON sh.route_key = r.route_key
LEFT JOIN gtfs_stats g
    ON g.route_key = r.route_key
LEFT JOIN observed_stats o
    ON o.route_key = r.route_key;

-- 3. Stop Analysis
CREATE OR REPLACE VIEW reporting.v_stop_analysis AS
SELECT
    s.stop_key,
    s.stop_id,
    s.stop_name,
    s.name_ar,
    s.stop_lat,
    s.stop_lon,
    s.geo_stop_gid,
    s.geo_stop_name,
    s.mapping_method,
    s.mapping_confidence,
    s.mapping_distance_m,
    s.mapping_reviewed,
    COUNT(DISTINCT rs.route_key) AS total_routes,
    COUNT(DISTINCT rs.direction_id) AS total_directions
FROM warehouse.dim_stop s
LEFT JOIN warehouse.fact_route_stop rs
    ON rs.stop_key = s.stop_key
GROUP BY
    s.stop_key,
    s.stop_id,
    s.stop_name,
    s.name_ar,
    s.stop_lat,
    s.stop_lon,
    s.geo_stop_gid,
    s.geo_stop_name,
    s.mapping_method,
    s.mapping_confidence,
    s.mapping_distance_m,
    s.mapping_reviewed;

-- 4. GTFS Frequency Analysis
CREATE OR REPLACE VIEW reporting.v_gtfs_frequency AS
SELECT
    f.gtfs_frequency_key,
    t.trip_id,
    t.direction_id,
    r.route_id,
    r.route_short_name,
    r.route_long_name,
    f.headway_secs,
    ROUND(f.headway_secs / 60.0, 2) AS headway_minutes,
    f.start_time,
    f.end_time
FROM warehouse.fact_gtfs_frequency f
JOIN warehouse.dim_trip t
    ON t.trip_key = f.trip_key
JOIN warehouse.dim_route r
    ON r.route_key = t.route_key;

-- 5. Observed Frequency by Date
CREATE OR REPLACE VIEW reporting.v_observed_frequency_daily AS
SELECT
    d.date_key,
    d.full_date,
    d.day_name,
    d.month_name,
    d.is_weekend,
    COUNT(*) AS observation_count,
    AVG(f.avg_headway_sec) AS avg_headway_secs,
    ROUND(AVG(f.avg_headway_sec) / 60.0, 2) AS avg_headway_minutes,
    MIN(f.avg_headway_sec) AS min_headway_secs,
    MAX(f.avg_headway_sec) AS max_headway_secs,
    SUM(f.observations_count) AS total_observations
FROM warehouse.fact_observed_frequency f
JOIN warehouse.dim_date d
    ON d.date_key = f.observed_date_key
GROUP BY
    d.date_key,
    d.full_date,
    d.day_name,
    d.month_name,
    d.is_weekend;

-- 6. Observed Frequency Matching Quality
CREATE OR REPLACE VIEW reporting.v_frequency_matching_quality AS
SELECT
    match_status,
    COUNT(*) AS record_count,
    COUNT(route_key) AS linked_records,
    COUNT(*) - COUNT(route_key) AS unlinked_records,
    ROUND(
        COUNT(*) * 100.0 /
        NULLIF(SUM(COUNT(*)) OVER (), 0),
        2
    ) AS percentage
FROM warehouse.fact_observed_frequency
GROUP BY match_status;
