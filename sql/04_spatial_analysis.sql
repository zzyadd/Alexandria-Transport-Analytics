
-- ============================================================
-- Alexandria Public Transport Analytics
-- 04 - Spatial Analysis
-- PostGIS spatial exploration
-- ============================================================


-- ============================================================
-- 1. SPATIAL OVERVIEW
-- Geographic extent of the transportation network
-- ============================================================

\echo ''
\echo '======================================'
\echo '1. SPATIAL OVERVIEW'
\echo '======================================'

SELECT
    'GTFS Stops' AS dataset,
    COUNT(*) AS feature_count,
    ROUND(AVG(ST_Y(geom))::numeric, 6) AS center_lat,
    ROUND(AVG(ST_X(geom))::numeric, 6) AS center_lon,
    ST_Extent(geom) AS geographic_extent
FROM gtfs.stops

UNION ALL

SELECT
    'GeoJSON Stops',
    COUNT(*),
    ROUND(AVG(ST_Y(geom))::numeric, 6),
    ROUND(AVG(ST_X(geom))::numeric, 6),
    ST_Extent(geom)
FROM transport.geo_stops

UNION ALL

SELECT
    'Bus Terminals',
    COUNT(*),
    ROUND(AVG(ST_Y(ST_Centroid(geom)))::numeric, 6),
    ROUND(AVG(ST_X(ST_Centroid(geom)))::numeric, 6),
    ST_Extent(geom)
FROM transport.bus_terminals

UNION ALL

SELECT
    'Processed Trips',
    COUNT(*),
    ROUND(AVG(ST_Y(ST_Centroid(geom)))::numeric, 6),
    ROUND(AVG(ST_X(ST_Centroid(geom)))::numeric, 6),
    ST_Extent(geom)
FROM transport.processed_trips;


-- ============================================================
-- 2. BUS TERMINALS ANALYSIS
-- Calculate terminal areas in square meters
-- ============================================================

\echo ''
\echo '======================================'
\echo '2. BUS TERMINALS ANALYSIS'
\echo '======================================'

SELECT
    gid,
    name,
    name_ar,

    ROUND(
        (ST_Area(geom::geography))::numeric,
        2
    ) AS area_sqm,

    ROUND(
        (ST_Perimeter(geom::geography))::numeric,
        2
    ) AS perimeter_m

FROM transport.bus_terminals

ORDER BY area_sqm DESC;


-- Terminal area summary

SELECT
    COUNT(*) AS terminal_count,

    ROUND(
        MIN(ST_Area(geom::geography))::numeric,
        2
    ) AS min_area_sqm,

    ROUND(
        AVG(ST_Area(geom::geography))::numeric,
        2
    ) AS avg_area_sqm,

    ROUND(
        MAX(ST_Area(geom::geography))::numeric,
        2
    ) AS max_area_sqm,

    ROUND(
        SUM(ST_Area(geom::geography))::numeric,
        2
    ) AS total_area_sqm

FROM transport.bus_terminals;


-- ============================================================
-- 3. PROCESSED TRIPS LENGTH ANALYSIS
-- Compare geometry length with source len_km
-- ============================================================

\echo ''
\echo '======================================'
\echo '3. PROCESSED TRIPS LENGTH ANALYSIS'
\echo '======================================'

SELECT
    COUNT(*) AS total_trips,

    ROUND(
        MIN(ST_Length(geom::geography) / 1000)::numeric,
        3
    ) AS shortest_trip_km,

    ROUND(
        AVG(ST_Length(geom::geography) / 1000)::numeric,
        3
    ) AS average_trip_km,

    ROUND(
        MAX(ST_Length(geom::geography) / 1000)::numeric,
        3
    ) AS longest_trip_km,

    ROUND(
        SUM(ST_Length(geom::geography) / 1000)::numeric,
        3
    ) AS total_trip_length_km

FROM transport.processed_trips;


-- Compare calculated geometry length against source length

SELECT
    gid,
    route_id,
    origin,
    destination,
    len_km AS source_length_km,

    ROUND(
        (ST_Length(geom::geography) / 1000)::numeric,
        4
    ) AS calculated_length_km,

    ROUND(
        (
            ST_Length(geom::geography) / 1000
            - len_km
        )::numeric,
        4
    ) AS difference_km

FROM transport.processed_trips

ORDER BY ABS(
    ST_Length(geom::geography) / 1000 - len_km
) DESC

LIMIT 20;


-- ============================================================
-- 4. STOP SPATIAL DISTRIBUTION
-- Count stops inside 1 km x 1 km grid cells
-- Project to UTM Zone 35N (EPSG:32635)
-- ============================================================

\echo ''
\echo '======================================'
\echo '4. STOP SPATIAL DISTRIBUTION'
\echo '======================================'

WITH projected_stops AS (
    SELECT
        gid,
        ST_Transform(geom, 32635) AS projected_geom
    FROM transport.geo_stops
),

grid_cells AS (
    SELECT
        FLOOR(ST_X(projected_geom) / 1000)::integer AS grid_x,
        FLOOR(ST_Y(projected_geom) / 1000)::integer AS grid_y,
        COUNT(*) AS stop_count
    FROM projected_stops
    GROUP BY
        FLOOR(ST_X(projected_geom) / 1000)::integer,
        FLOOR(ST_Y(projected_geom) / 1000)::integer
)

SELECT
    grid_x,
    grid_y,
    stop_count
FROM grid_cells
ORDER BY stop_count DESC, grid_x, grid_y;


-- Distribution summary

WITH projected_stops AS (
    SELECT
        ST_Transform(geom, 32635) AS geom
    FROM transport.geo_stops
),

grid_cells AS (
    SELECT
        FLOOR(ST_X(geom) / 1000)::integer AS grid_x,
        FLOOR(ST_Y(geom) / 1000)::integer AS grid_y,
        COUNT(*) AS stop_count
    FROM projected_stops
    GROUP BY 1, 2
)

SELECT
    COUNT(*) AS occupied_grid_cells,
    ROUND(AVG(stop_count)::numeric, 2) AS avg_stops_per_cell,
    MAX(stop_count) AS max_stops_in_one_cell,
    MIN(stop_count) AS min_stops_in_one_cell

FROM grid_cells;


-- ============================================================
-- 5. NEAREST STOP DISTANCE ANALYSIS
-- Distance from each GeoJSON stop to its nearest other stop
-- ============================================================

\echo ''
\echo '======================================'
\echo '5. NEAREST STOP DISTANCE ANALYSIS'
\echo '======================================'

WITH nearest_stops AS (
    SELECT
        s.gid,
        s.stop_name,

        nearest.gid AS nearest_gid,
        nearest.stop_name AS nearest_stop_name,

        ST_Distance(
            s.geom::geography,
            nearest.geom::geography
        ) AS distance_m

    FROM transport.geo_stops s

    CROSS JOIN LATERAL (
        SELECT
            other.gid,
            other.stop_name,
            other.geom

        FROM transport.geo_stops other

        WHERE other.gid <> s.gid

        ORDER BY s.geom <-> other.geom

        LIMIT 1
    ) nearest
)

SELECT
    COUNT(*) AS analyzed_stops,

    ROUND(
        MIN(distance_m)::numeric,
        2
    ) AS min_nearest_distance_m,

    ROUND(
        AVG(distance_m)::numeric,
        2
    ) AS avg_nearest_distance_m,

    ROUND(
        MAX(distance_m)::numeric,
        2
    ) AS max_nearest_distance_m

FROM nearest_stops;


-- Show 20 stops with the smallest nearest-neighbor distance

WITH nearest_stops AS (
    SELECT
        s.gid,
        s.stop_name,
        nearest.gid AS nearest_gid,
        nearest.stop_name AS nearest_stop_name,

        ST_Distance(
            s.geom::geography,
            nearest.geom::geography
        ) AS distance_m

    FROM transport.geo_stops s

    CROSS JOIN LATERAL (
        SELECT
            other.gid,
            other.stop_name,
            other.geom

        FROM transport.geo_stops other

        WHERE other.gid <> s.gid

        ORDER BY s.geom <-> other.geom

        LIMIT 1
    ) nearest
)

SELECT
    gid,
    stop_name,
    nearest_gid,
    nearest_stop_name,
    ROUND(distance_m::numeric, 2) AS distance_m

FROM nearest_stops

ORDER BY distance_m

LIMIT 20;


\echo ''
\echo '======================================'
\echo 'END OF SPATIAL ANALYSIS'
\echo '======================================'
