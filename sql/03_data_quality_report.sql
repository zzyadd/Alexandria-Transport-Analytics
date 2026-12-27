
-- ============================================================
-- Alexandria Public Transport Analytics
-- 03 - Data Quality Report
-- Read-only validation queries
-- ============================================================

\echo ''
\echo '======================================'
\echo '1. TABLE RECORD COUNTS'
\echo '======================================'

SELECT 'gtfs.agency' AS table_name, COUNT(*) AS records FROM gtfs.agency
UNION ALL SELECT 'gtfs.routes', COUNT(*) FROM gtfs.routes
UNION ALL SELECT 'gtfs.calendar', COUNT(*) FROM gtfs.calendar
UNION ALL SELECT 'gtfs.stops', COUNT(*) FROM gtfs.stops
UNION ALL SELECT 'gtfs.trips', COUNT(*) FROM gtfs.trips
UNION ALL SELECT 'gtfs.stop_times', COUNT(*) FROM gtfs.stop_times
UNION ALL SELECT 'gtfs.shapes', COUNT(*) FROM gtfs.shapes
UNION ALL SELECT 'gtfs.frequencies', COUNT(*) FROM gtfs.frequencies
UNION ALL SELECT 'gtfs.feed_info', COUNT(*) FROM gtfs.feed_info
UNION ALL SELECT 'transport.geo_stops', COUNT(*) FROM transport.geo_stops
UNION ALL SELECT 'transport.bus_terminals', COUNT(*) FROM transport.bus_terminals
UNION ALL SELECT 'transport.processed_trips', COUNT(*) FROM transport.processed_trips
UNION ALL SELECT 'transport.observed_frequencies', COUNT(*) FROM transport.observed_frequencies
UNION ALL SELECT 'analytics.stop_mapping', COUNT(*) FROM analytics.stop_mapping
ORDER BY table_name;


\echo ''
\echo '======================================'
\echo '2. REFERENTIAL INTEGRITY'
\echo '======================================'

SELECT
    'routes -> agency' AS relationship,
    COUNT(*) AS unmatched_records
FROM gtfs.routes r
WHERE NOT EXISTS (
    SELECT 1 FROM gtfs.agency a
    WHERE a.agency_id = r.agency_id
)

UNION ALL

SELECT
    'trips -> routes',
    COUNT(*)
FROM gtfs.trips t
WHERE NOT EXISTS (
    SELECT 1 FROM gtfs.routes r
    WHERE r.route_id = t.route_id
)

UNION ALL

SELECT
    'trips -> calendar',
    COUNT(*)
FROM gtfs.trips t
WHERE NOT EXISTS (
    SELECT 1 FROM gtfs.calendar c
    WHERE c.service_id = t.service_id
)

UNION ALL

SELECT
    'stop_times -> trips',
    COUNT(*)
FROM gtfs.stop_times st
WHERE NOT EXISTS (
    SELECT 1 FROM gtfs.trips t
    WHERE t.trip_id = st.trip_id
)

UNION ALL

SELECT
    'stop_times -> stops',
    COUNT(*)
FROM gtfs.stop_times st
WHERE NOT EXISTS (
    SELECT 1 FROM gtfs.stops s
    WHERE s.stop_id = st.stop_id
)

UNION ALL

SELECT
    'frequencies -> trips',
    COUNT(*)
FROM gtfs.frequencies f
WHERE NOT EXISTS (
    SELECT 1 FROM gtfs.trips t
    WHERE t.trip_id = f.trip_id
)

UNION ALL

SELECT
    'trips -> shapes',
    COUNT(*)
FROM gtfs.trips t
WHERE NOT EXISTS (
    SELECT 1 FROM gtfs.shapes s
    WHERE s.shape_id = t.shape_id
)

UNION ALL

SELECT
    'stop_mapping -> gtfs.stops',
    COUNT(*)
FROM analytics.stop_mapping m
WHERE NOT EXISTS (
    SELECT 1 FROM gtfs.stops s
    WHERE s.stop_id = m.gtfs_stop_id
)

UNION ALL

SELECT
    'stop_mapping -> geo_stops',
    COUNT(*)
FROM analytics.stop_mapping m
WHERE NOT EXISTS (
    SELECT 1 FROM transport.geo_stops s
    WHERE s.gid = m.geo_stop_gid
)

ORDER BY relationship;


\echo ''
\echo '======================================'
\echo '3. GEOMETRY QUALITY'
\echo '======================================'

SELECT
    'gtfs.stops' AS table_name,
    COUNT(*) AS total_geometries,
    COUNT(*) FILTER (WHERE geom IS NULL) AS null_geometries,
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL AND ST_IsEmpty(geom)
    ) AS empty_geometries,
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL AND NOT ST_IsValid(geom)
    ) AS invalid_geometries,
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL AND ST_SRID(geom) <> 4326
    ) AS wrong_srid
FROM gtfs.stops

UNION ALL

SELECT
    'gtfs.shapes',
    COUNT(*),
    COUNT(*) FILTER (WHERE geom IS NULL),
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL AND ST_IsEmpty(geom)
    ),
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL AND NOT ST_IsValid(geom)
    ),
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL AND ST_SRID(geom) <> 4326
    )
FROM gtfs.shapes

UNION ALL

SELECT
    'transport.geo_stops',
    COUNT(*),
    COUNT(*) FILTER (WHERE geom IS NULL),
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL AND ST_IsEmpty(geom)
    ),
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL AND NOT ST_IsValid(geom)
    ),
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL AND ST_SRID(geom) <> 4326
    )
FROM transport.geo_stops

UNION ALL

SELECT
    'transport.bus_terminals',
    COUNT(*),
    COUNT(*) FILTER (WHERE geom IS NULL),
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL AND ST_IsEmpty(geom)
    ),
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL AND NOT ST_IsValid(geom)
    ),
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL AND ST_SRID(geom) <> 4326
    )
FROM transport.bus_terminals

UNION ALL

SELECT
    'transport.processed_trips',
    COUNT(*),
    COUNT(*) FILTER (WHERE geom IS NULL),
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL AND ST_IsEmpty(geom)
    ),
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL AND NOT ST_IsValid(geom)
    ),
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL AND ST_SRID(geom) <> 4326
    )
FROM transport.processed_trips

UNION ALL

SELECT
    'transport.observed_frequencies',
    COUNT(*),
    COUNT(*) FILTER (WHERE geom IS NULL),
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL AND ST_IsEmpty(geom)
    ),
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL AND NOT ST_IsValid(geom)
    ),
    COUNT(*) FILTER (
        WHERE geom IS NOT NULL AND ST_SRID(geom) <> 4326
    )
FROM transport.observed_frequencies

ORDER BY table_name;


\echo ''
\echo '======================================'
\echo '4. STOP MAPPING QUALITY'
\echo '======================================'

SELECT
    COUNT(*) AS mapped_records,
    COUNT(DISTINCT gtfs_stop_id) AS unique_gtfs_stops,
    COUNT(DISTINCT geo_stop_gid) AS unique_geo_features,

    COUNT(*) FILTER (
        WHERE distance_m = 0
    ) AS exact_coordinate_matches,

    COUNT(*) FILTER (
        WHERE distance_m > 0
    ) AS approximate_matches,

    COUNT(*) FILTER (
        WHERE reviewed = TRUE
    ) AS reviewed_records,

    COUNT(*) FILTER (
        WHERE reviewed = FALSE
    ) AS pending_review

FROM analytics.stop_mapping;


\echo ''
\echo '======================================'
\echo '5. STOP MAPPING COVERAGE'
\echo '======================================'

SELECT
    (SELECT COUNT(*) FROM gtfs.stops) AS total_gtfs_stops,

    (SELECT COUNT(DISTINCT gtfs_stop_id)
     FROM analytics.stop_mapping) AS mapped_gtfs_stops,

    (SELECT COUNT(*)
     FROM gtfs.stops g
     WHERE NOT EXISTS (
         SELECT 1
         FROM analytics.stop_mapping m
         WHERE m.gtfs_stop_id = g.stop_id
     )) AS unmapped_gtfs_stops;


\echo ''
\echo '======================================'
\echo 'END OF DATA QUALITY REPORT'
\echo '======================================'
