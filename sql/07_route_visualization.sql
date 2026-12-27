
-- =====================================================
-- 07. ROUTE VISUALIZATION DATA PREPARATION
-- =====================================================

-- 1. Reconstruct route geometries from GTFS shapes

CREATE OR REPLACE VIEW analytics.v_route_shapes AS
WITH shape_lines AS (
    SELECT
        shape_id,
        ST_MakeLine(geom ORDER BY shape_pt_sequence) AS geom
    FROM gtfs.shapes
    GROUP BY shape_id
)
SELECT
    r.route_id,
    r.route_short_name,
    r.route_long_name,
    t.direction_id,
    sg.shape_id,
    COUNT(DISTINCT t.trip_id) AS trip_count,
    sg.geom,
    ST_Length(
        ST_Transform(sg.geom, 32635)
    ) / 1000.0 AS length_km
FROM gtfs.trips t
JOIN gtfs.routes r
    ON r.route_id = t.route_id
JOIN shape_lines sg
    ON sg.shape_id = t.shape_id
GROUP BY
    r.route_id,
    r.route_short_name,
    r.route_long_name,
    t.direction_id,
    sg.shape_id,
    sg.geom;


-- 2. Stops belonging to each route direction

CREATE OR REPLACE VIEW analytics.v_route_stops AS
SELECT DISTINCT
    r.route_id,
    r.route_short_name,
    r.route_long_name,
    t.direction_id,
    st.stop_id,
    gs.stop_name,
    gs.geom,
    st.stop_sequence
FROM gtfs.trips t
JOIN gtfs.routes r
    ON r.route_id = t.route_id
JOIN gtfs.stop_times st
    ON st.trip_id = t.trip_id
JOIN gtfs.stops gs
    ON gs.stop_id = st.stop_id;


-- 3. Network hubs with geographic coordinates

CREATE OR REPLACE VIEW analytics.v_network_hubs AS
SELECT
    gs.stop_id,
    gs.stop_name,
    COUNT(DISTINCT t.route_id) AS route_count,
    COUNT(DISTINCT t.trip_id) AS trip_count,
    gs.geom
FROM gtfs.stops gs
JOIN gtfs.stop_times st
    ON st.stop_id = gs.stop_id
JOIN gtfs.trips t
    ON t.trip_id = st.trip_id
GROUP BY
    gs.stop_id,
    gs.stop_name,
    gs.geom;
