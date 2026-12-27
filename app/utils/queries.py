
ROUTE_LIST_QUERY = """
SELECT DISTINCT
    route_id,
    route_short_name,
    route_long_name
FROM gtfs.routes
ORDER BY route_short_name
"""

ROUTE_SHAPES_QUERY = """
SELECT
    route_id,
    route_short_name,
    route_long_name,
    direction_id,
    shape_id,
    trip_count,
    length_km,
    ST_AsGeoJSON(geom) AS geometry
FROM analytics.v_route_shapes
WHERE route_id = :route_id
  AND direction_id = :direction_id
ORDER BY shape_id
"""

ROUTE_STOPS_QUERY = """
SELECT
    stop_id,
    stop_name,
    stop_sequence,
    ST_Y(geom) AS latitude,
    ST_X(geom) AS longitude
FROM analytics.v_route_stops
WHERE route_id = :route_id
  AND direction_id = :direction_id
ORDER BY stop_sequence
"""

TERMINALS_QUERY = """
SELECT
    gid,
    name,
    name_ar,
    ST_AsGeoJSON(geom) AS geometry
FROM transport.bus_terminals
"""

ROUTE_DIRECTION_SUMMARY_QUERY = """
WITH shape_stats AS (
    SELECT
        direction_id,
        COUNT(*) AS shape_geometries,
        ROUND(AVG(length_km)::numeric, 2) AS avg_shape_length_km,
        ROUND(MIN(length_km)::numeric, 2) AS min_shape_length_km,
        ROUND(MAX(length_km)::numeric, 2) AS max_shape_length_km
    FROM analytics.v_route_shapes
    WHERE route_id = :route_id
    GROUP BY direction_id
),
stop_stats AS (
    SELECT
        direction_id,
        COUNT(DISTINCT stop_id) AS stops_count,
        MIN(stop_sequence) AS first_sequence,
        MAX(stop_sequence) AS last_sequence,
        (ARRAY_AGG(stop_name ORDER BY stop_sequence, stop_id))[1] AS first_stop,
        (ARRAY_AGG(stop_name ORDER BY stop_sequence DESC, stop_id DESC))[1] AS last_stop
    FROM analytics.v_route_stops
    WHERE route_id = :route_id
    GROUP BY direction_id
)
SELECT
    COALESCE(s.direction_id, p.direction_id) AS direction_id,
    COALESCE(s.shape_geometries, 0) AS shape_geometries,
    COALESCE(p.stops_count, 0) AS stops_count,
    s.avg_shape_length_km,
    s.min_shape_length_km,
    s.max_shape_length_km,
    p.first_stop,
    p.last_stop
FROM shape_stats s
FULL OUTER JOIN stop_stats p
    ON s.direction_id = p.direction_id
ORDER BY direction_id
"""


NETWORK_HUBS_QUERY = """
SELECT
    stop_id,
    stop_name,
    route_count,
    trip_count,
    ST_Y(geom) AS latitude,
    ST_X(geom) AS longitude
FROM analytics.v_network_hubs
ORDER BY route_count DESC, trip_count DESC
LIMIT 30
"""

ROUTE_DIRECTION_STOPS_QUERY = """
SELECT
    stop_sequence,
    stop_id,
    stop_name,
    ST_Y(geom) AS latitude,
    ST_X(geom) AS longitude
FROM analytics.v_route_stops
WHERE route_id = :route_id
  AND direction_id = :direction_id
ORDER BY stop_sequence, stop_id
"""

ROUTE_DIRECTION_SHAPES_QUERY = """
SELECT
    shape_id,
    trip_count,
    ROUND(length_km::numeric, 2) AS length_km
FROM analytics.v_route_shapes
WHERE route_id = :route_id
  AND direction_id = :direction_id
ORDER BY shape_id
"""
COVERAGE_SUMMARY_QUERY = """
WITH projected_stops AS (
    SELECT ST_Transform(geom, 32635) AS geom
    FROM gtfs.stops
),
grid AS (
    SELECT
        FLOOR(ST_X(geom) / 1000)::integer AS grid_x,
        FLOOR(ST_Y(geom) / 1000)::integer AS grid_y,
        COUNT(*) AS stop_count
    FROM projected_stops
    GROUP BY 1, 2
)
SELECT
    (SELECT COUNT(*) FROM gtfs.stops) AS total_stops,
    COUNT(*) AS occupied_cells,
    ROUND(AVG(stop_count)::numeric, 2) AS avg_stops_per_cell,
    MAX(stop_count) AS max_stops_per_cell,
    COUNT(*) FILTER (WHERE stop_count <= 2) AS low_density_cells
FROM grid;
"""

COVERAGE_GRID_QUERY = """
WITH projected_stops AS (
    SELECT
        ST_Transform(geom, 32635) AS geom
    FROM gtfs.stops
),
grid AS (
    SELECT
        FLOOR(ST_X(geom) / 1000)::integer AS grid_x,
        FLOOR(ST_Y(geom) / 1000)::integer AS grid_y,
        COUNT(*) AS stop_count
    FROM projected_stops
    GROUP BY 1, 2
),
cells AS (
    SELECT
        grid_x,
        grid_y,
        stop_count,
        ST_MakeEnvelope(
            grid_x * 1000,
            grid_y * 1000,
            (grid_x + 1) * 1000,
            (grid_y + 1) * 1000,
            32635
        ) AS geom
    FROM grid
)
SELECT
    grid_x,
    grid_y,
    stop_count,
    ST_AsGeoJSON(ST_Transform(geom, 4326)) AS geometry
FROM cells
ORDER BY stop_count DESC;
"""

COVERAGE_BUFFER_QUERY = """
WITH buffers AS (
    SELECT
        ST_Buffer(ST_Transform(geom, 32635), 500) AS geom
    FROM gtfs.stops
),
coverage AS (
    SELECT
        ST_UnaryUnion(ST_Collect(geom)) AS geom
    FROM buffers
)
SELECT
    ST_AsGeoJSON(ST_Transform(geom, 4326)) AS geometry,
    ROUND((ST_Area(geom) / 1000000.0)::numeric, 2) AS coverage_area_km2
FROM coverage;
"""

COVERAGE_STOPS_QUERY = """
SELECT
    stop_id,
    stop_name,
    ST_Y(geom) AS latitude,
    ST_X(geom) AS longitude
FROM gtfs.stops;
"""



# ==================================================
# DATA QUALITY QUERIES
# ==================================================

DATASET_COUNTS_QUERY = """
SELECT 'GTFS Agency' AS dataset, COUNT(*) AS record_count
FROM gtfs.agency

UNION ALL
SELECT 'GTFS Routes', COUNT(*) FROM gtfs.routes

UNION ALL
SELECT 'GTFS Stops', COUNT(*) FROM gtfs.stops

UNION ALL
SELECT 'GTFS Trips', COUNT(*) FROM gtfs.trips

UNION ALL
SELECT 'GTFS Stop Times', COUNT(*) FROM gtfs.stop_times

UNION ALL
SELECT 'GTFS Shapes', COUNT(*) FROM gtfs.shapes

UNION ALL
SELECT 'GTFS Calendar', COUNT(*) FROM gtfs.calendar

UNION ALL
SELECT 'GTFS Frequencies', COUNT(*) FROM gtfs.frequencies

UNION ALL
SELECT 'Transport Geo Stops', COUNT(*) FROM transport.geo_stops

UNION ALL
SELECT 'Bus Terminals', COUNT(*) FROM transport.bus_terminals

UNION ALL
SELECT 'Processed Trips', COUNT(*) FROM transport.processed_trips

UNION ALL
SELECT 'Observed Frequencies', COUNT(*) FROM transport.observed_frequencies

ORDER BY dataset;
"""


REFERENTIAL_INTEGRITY_QUERY = """
SELECT 'Stop Times -> Stops' AS check_name,
       COUNT(*) AS unmatched_records
FROM gtfs.stop_times st
LEFT JOIN gtfs.stops s ON st.stop_id = s.stop_id
WHERE s.stop_id IS NULL

UNION ALL

SELECT 'Stop Times -> Trips',
       COUNT(*)
FROM gtfs.stop_times st
LEFT JOIN gtfs.trips t ON st.trip_id = t.trip_id
WHERE t.trip_id IS NULL

UNION ALL

SELECT 'Trips -> Routes',
       COUNT(*)
FROM gtfs.trips t
LEFT JOIN gtfs.routes r ON t.route_id = r.route_id
WHERE r.route_id IS NULL

UNION ALL

SELECT 'Trips -> Calendar',
       COUNT(*)
FROM gtfs.trips t
LEFT JOIN gtfs.calendar c ON t.service_id = c.service_id
WHERE c.service_id IS NULL

UNION ALL

SELECT 'Trips -> Shapes',
       COUNT(*)
FROM gtfs.trips t
LEFT JOIN (
    SELECT DISTINCT shape_id
    FROM gtfs.shapes
) s ON t.shape_id = s.shape_id
WHERE t.shape_id IS NOT NULL
  AND s.shape_id IS NULL

ORDER BY check_name;
"""


DUPLICATE_CHECKS_QUERY = """
SELECT 'GTFS Stops: stop_id' AS check_name,
       COUNT(*) AS duplicate_groups
FROM (
    SELECT stop_id
    FROM gtfs.stops
    GROUP BY stop_id
    HAVING COUNT(*) > 1
) q

UNION ALL

SELECT 'GTFS Routes: route_id',
       COUNT(*)
FROM (
    SELECT route_id
    FROM gtfs.routes
    GROUP BY route_id
    HAVING COUNT(*) > 1
) q

UNION ALL

SELECT 'GTFS Trips: trip_id',
       COUNT(*)
FROM (
    SELECT trip_id
    FROM gtfs.trips
    GROUP BY trip_id
    HAVING COUNT(*) > 1
) q

UNION ALL

SELECT 'Stop Times: trip_id + stop_sequence',
       COUNT(*)
FROM (
    SELECT trip_id, stop_sequence
    FROM gtfs.stop_times
    GROUP BY trip_id, stop_sequence
    HAVING COUNT(*) > 1
) q

UNION ALL

SELECT 'Shapes: shape_id + shape_pt_sequence',
       COUNT(*)
FROM (
    SELECT shape_id, shape_pt_sequence
    FROM gtfs.shapes
    GROUP BY shape_id, shape_pt_sequence
    HAVING COUNT(*) > 1
) q

ORDER BY check_name;
"""


SPATIAL_QUALITY_QUERY = """
WITH spatial_data AS (
    SELECT 'GTFS Stops' AS dataset, geom
    FROM gtfs.stops

    UNION ALL

    SELECT 'GTFS Shapes', geom
    FROM gtfs.shapes

    UNION ALL

    SELECT 'Transport Geo Stops', geom
    FROM transport.geo_stops

    UNION ALL

    SELECT 'Bus Terminals', geom
    FROM transport.bus_terminals

    UNION ALL

    SELECT 'Processed Trips', geom
    FROM transport.processed_trips

    UNION ALL

    SELECT 'Observed Frequencies', geom
    FROM transport.observed_frequencies
)
SELECT
    dataset,
    COUNT(*) AS total_geometries,
    COUNT(*) FILTER (
        WHERE geom IS NULL
    ) AS null_geometries,
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL
          AND NOT ST_IsValid(geom)
    ) AS invalid_geometries,
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL
          AND ST_IsEmpty(geom)
    ) AS empty_geometries,
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL
          AND ST_SRID(geom) <> 4326
    ) AS wrong_srid
FROM spatial_data
GROUP BY dataset
ORDER BY dataset;
"""



STOP_MAPPING_SUMMARY_QUERY = """
SELECT
    COUNT(s.stop_id) AS total_gtfs_stops,
    COUNT(sm.gtfs_stop_id) AS mapped_stops,
    COUNT(*) FILTER (
        WHERE sm.gtfs_stop_id IS NULL
    ) AS unmapped_stops,
    ROUND(
        100.0 * COUNT(sm.gtfs_stop_id)
        / NULLIF(COUNT(s.stop_id), 0),
        2
    ) AS mapping_coverage_pct,
    COUNT(*) FILTER (
        WHERE sm.reviewed = TRUE
    ) AS reviewed_mappings,
    COUNT(*) FILTER (
        WHERE sm.gtfs_stop_id IS NOT NULL
          AND sm.reviewed = FALSE
    ) AS pending_review,
    COUNT(DISTINCT sm.geo_stop_gid) AS unique_geo_stops,
    COUNT(*) FILTER (
        WHERE sm.geo_stop_gid IS NULL
          AND sm.gtfs_stop_id IS NOT NULL
    ) AS mappings_without_geo_stop,
    ROUND(AVG(sm.distance_m), 2) AS avg_distance_m,
    ROUND(MAX(sm.distance_m), 2) AS max_distance_m
FROM gtfs.stops s
LEFT JOIN analytics.stop_mapping sm
    ON s.stop_id = sm.gtfs_stop_id;
"""


STOP_MAPPING_METHOD_QUERY = """
SELECT
    COALESCE(match_method, 'Unknown') AS match_method,
    COALESCE(confidence, 'Unknown') AS confidence,
    COUNT(*) AS mapping_count,
    COUNT(*) FILTER (WHERE reviewed = TRUE) AS reviewed_count,
    COUNT(*) FILTER (WHERE reviewed = FALSE) AS pending_count,
    ROUND(AVG(distance_m), 2) AS avg_distance_m,
    ROUND(MAX(distance_m), 2) AS max_distance_m
FROM analytics.stop_mapping
GROUP BY match_method, confidence
ORDER BY mapping_count DESC;
"""


STOP_MAPPING_REUSED_GEO_QUERY = """
SELECT
    geo_stop_gid,
    COUNT(*) AS gtfs_stop_count,
    STRING_AGG(gtfs_stop_id, ', ' ORDER BY gtfs_stop_id) AS gtfs_stop_ids
FROM analytics.stop_mapping
WHERE geo_stop_gid IS NOT NULL
GROUP BY geo_stop_gid
HAVING COUNT(*) > 1
ORDER BY gtfs_stop_count DESC, geo_stop_gid;
"""


STOP_MAPPING_UNMAPPED_QUERY = """
SELECT
    s.stop_id,
    s.stop_name
FROM gtfs.stops s
LEFT JOIN analytics.stop_mapping sm
    ON s.stop_id = sm.gtfs_stop_id
WHERE sm.gtfs_stop_id IS NULL
ORDER BY s.stop_name;
"""




OVERVIEW_QUERY = """
SELECT
    (SELECT COUNT(*) FROM gtfs.routes) AS total_routes,
    (SELECT COUNT(*) FROM gtfs.stops) AS total_stops,
    (SELECT COUNT(*) FROM gtfs.trips) AS total_trips,
    (SELECT COUNT(*) FROM transport.bus_terminals) AS total_terminals;
"""





ROUTE_REDUNDANCY_QUERY = """
SELECT
    route_key,
    route_short_name,
    agency_name,
    total_stops,
    shared_stops,
    pct_shared_stops,
    redundancy_band
FROM analytics.v_route_redundancy
ORDER BY pct_shared_stops DESC, shared_stops DESC
"""


ROUTE_OVERLAP_PAIRS_QUERY = """
SELECT
    r1_name,
    r2_name,
    r1_agency,
    r2_agency,
    shared_stops,
    r1_stops,
    r2_stops,
    containment,
    jaccard
FROM analytics.v_route_overlap_pairs
ORDER BY shared_stops DESC, jaccard DESC
LIMIT 25
"""


REDUNDANCY_BAND_COUNTS_QUERY = """
SELECT
    redundancy_band,
    COUNT(*) AS routes
FROM analytics.v_route_redundancy
GROUP BY redundancy_band
"""


ALL_STOPS_CONNECTIVITY_QUERY = """
SELECT
    stop_id,
    stop_name,
    route_count,
    trip_count,
    ST_Y(geom) AS latitude,
    ST_X(geom) AS longitude
FROM analytics.v_network_hubs
ORDER BY route_count DESC
"""


ROUTE_SHAPES_BY_REDUNDANCY_QUERY = """
SELECT
    s.route_id,
    s.route_short_name,
    s.direction_id,
    s.shape_id,
    s.trip_count,
    s.length_km,
    r.redundancy_band,
    r.pct_shared_stops,
    ST_AsGeoJSON(s.geom) AS geometry
FROM analytics.v_route_shapes s
JOIN analytics.v_route_redundancy r
    ON s.route_id = r.route_id
ORDER BY r.pct_shared_stops DESC
"""
