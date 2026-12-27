
-- 1. Dimension: Stops
CREATE OR REPLACE VIEW reporting.vw_pbi_dim_stop AS
SELECT
    stop_key,
    stop_id,
    stop_name,
    stop_lat,
    stop_lon,
    ST_AsText(geom) AS geom_wkt,
    geo_stop_gid,
    geo_stop_name,
    name_ar,
    mapping_method,
    mapping_confidence,
    mapping_distance_m,
    mapping_reviewed
FROM warehouse.dim_stop;


-- 2. Dimension: Terminals
CREATE OR REPLACE VIEW reporting.vw_pbi_dim_terminal AS
SELECT
    terminal_key,
    terminal_gid,
    terminal_name,
    terminal_name_ar,
    ST_AsText(geom) AS geom_wkt
FROM warehouse.dim_terminal;


-- 3. Fact: Observed Frequency
CREATE OR REPLACE VIEW reporting.vw_pbi_fact_observed_frequency AS
SELECT
    observed_frequency_key,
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
    ST_AsText(geom) AS geom_wkt,
    observed_date_key
FROM warehouse.fact_observed_frequency;


-- 4. Fact: Route Shape
CREATE OR REPLACE VIEW reporting.vw_pbi_fact_route_shape AS
SELECT
    route_shape_key,
    route_key,
    direction_id,
    shape_id,
    trip_count,
    length_km,
    ST_AsText(geom) AS geom_wkt
FROM warehouse.fact_route_shape;
