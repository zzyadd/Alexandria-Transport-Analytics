
-- =====================================================
-- 11_load_warehouse_facts.sql
-- Load Alexandria Transport Fact Tables
-- =====================================================

-- -----------------------------------------------------
-- 1. FACT ROUTE STOP
-- Grain: Route + Direction + Stop
-- -----------------------------------------------------

INSERT INTO warehouse.fact_route_stop (
    route_key,
    stop_key,
    direction_id,
    stop_sequence
)
SELECT
    dr.route_key,
    ds.stop_key,
    v.direction_id,
    v.stop_sequence
FROM analytics.v_route_stops v
JOIN warehouse.dim_route dr
    ON dr.route_id = v.route_id
JOIN warehouse.dim_stop ds
    ON ds.stop_id = v.stop_id
ON CONFLICT (route_key, direction_id, stop_key)
DO UPDATE SET
    stop_sequence = EXCLUDED.stop_sequence;


-- -----------------------------------------------------
-- 2. FACT ROUTE SHAPE
-- Grain: Route + Direction
-- -----------------------------------------------------

INSERT INTO warehouse.fact_route_shape (
    route_key,
    direction_id,
    shape_id,
    trip_count,
    length_km,
    geom
)
SELECT
    dr.route_key,
    v.direction_id,
    v.shape_id,
    v.trip_count,
    v.length_km,
    v.geom
FROM analytics.v_route_shapes v
JOIN warehouse.dim_route dr
    ON dr.route_id = v.route_id
ON CONFLICT (route_key, direction_id)
DO UPDATE SET
    shape_id = EXCLUDED.shape_id,
    trip_count = EXCLUDED.trip_count,
    length_km = EXCLUDED.length_km,
    geom = EXCLUDED.geom;


-- -----------------------------------------------------
-- 3. FACT GTFS FREQUENCY
-- Grain: One frequency record per GTFS trip
-- -----------------------------------------------------

INSERT INTO warehouse.fact_gtfs_frequency (
    trip_key,
    headway_secs,
    start_time,
    end_time
)
SELECT
    dt.trip_key,
    f.headway_secs,
    f.start_time,
    f.end_time
FROM gtfs.frequencies f
JOIN warehouse.dim_trip dt
    ON dt.trip_id = f.trip_id
ON CONFLICT (trip_key)
DO UPDATE SET
    headway_secs = EXCLUDED.headway_secs,
    start_time = EXCLUDED.start_time,
    end_time = EXCLUDED.end_time;


-- -----------------------------------------------------
-- 4. FACT OBSERVED FREQUENCY
-- Grain: One original observation record
-- Match only when there is exactly one candidate route.
-- -----------------------------------------------------

WITH route_candidates AS (
    SELECT
        f.gid,
        COUNT(DISTINCT p.route_id)::INTEGER AS candidate_count,
        CASE
            WHEN COUNT(DISTINCT p.route_id) = 1
            THEN MIN(p.route_id)
            ELSE NULL
        END AS unique_route_id
    FROM transport.observed_frequencies f
    LEFT JOIN transport.processed_trips p
        ON LOWER(TRIM(f.origin)) = LOWER(TRIM(p.origin))
       AND LOWER(TRIM(f.destination)) = LOWER(TRIM(p.destination))
    GROUP BY f.gid
)

INSERT INTO warehouse.fact_observed_frequency (
    source_gid,
    observed_trip_id,
    route_key,
    match_status,
    candidate_count,
    status,
    observed_at,
    finished_at,
    origin,
    destination,
    observation_duration,
    agency,
    observations_count,
    avg_headway_sec,
    geom
)
SELECT
    f.gid,
    f.trip_id,
    dr.route_key,

    CASE
        WHEN rc.candidate_count = 0 THEN 'No Match'
        WHEN rc.candidate_count = 1 THEN 'Unique Match'
        ELSE 'Multiple Matches'
    END,

    rc.candidate_count,
    f.status,

    TO_TIMESTAMP(
        NULLIF(TRIM(f.created_at), ''),
        'DD Mon YYYY HH24:MI:SS (TZ)'
    ),

    TO_TIMESTAMP(
        NULLIF(TRIM(f.finished_at), ''),
        'DD Mon YYYY HH24:MI:SS (TZ)'
    ),

    f.origin,
    f.destination,
    f.observation_duration,
    f.agency,
    f.observations_count,
    f.avg_headway_sec,
    f.geom

FROM transport.observed_frequencies f
JOIN route_candidates rc
    ON rc.gid = f.gid
LEFT JOIN warehouse.dim_route dr
    ON dr.route_id = rc.unique_route_id

ON CONFLICT (source_gid)
DO UPDATE SET
    observed_trip_id = EXCLUDED.observed_trip_id,
    route_key = EXCLUDED.route_key,
    match_status = EXCLUDED.match_status,
    candidate_count = EXCLUDED.candidate_count,
    status = EXCLUDED.status,
    observed_at = EXCLUDED.observed_at,
    finished_at = EXCLUDED.finished_at,
    origin = EXCLUDED.origin,
    destination = EXCLUDED.destination,
    observation_duration = EXCLUDED.observation_duration,
    agency = EXCLUDED.agency,
    observations_count = EXCLUDED.observations_count,
    avg_headway_sec = EXCLUDED.avg_headway_sec,
    geom = EXCLUDED.geom;


-- -----------------------------------------------------
-- END
-- -----------------------------------------------------
