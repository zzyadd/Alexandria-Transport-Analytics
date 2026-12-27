
-- ============================================================
-- Alexandria Transport Analytics
-- 05 - Network Connectivity & Coverage Analysis
-- ============================================================


-- 1. STOP CONNECTIVITY
-- How many trips and routes serve each GTFS stop?

\echo ''
\echo '========== 1. STOP CONNECTIVITY =========='

SELECT
    s.stop_id,
    s.stop_name,

    COUNT(DISTINCT st.trip_id) AS trip_count,
    COUNT(DISTINCT t.route_id) AS route_count

FROM gtfs.stops s

LEFT JOIN gtfs.stop_times st
    ON s.stop_id = st.stop_id

LEFT JOIN gtfs.trips t
    ON st.trip_id = t.trip_id

GROUP BY
    s.stop_id,
    s.stop_name

ORDER BY
    route_count DESC,
    trip_count DESC

LIMIT 30;


-- 2. ROUTE COVERAGE
-- How many unique stops does each route serve?

\echo ''
\echo '========== 2. ROUTE COVERAGE =========='

SELECT
    r.route_id,
    r.route_short_name,
    r.route_long_name,

    COUNT(DISTINCT t.trip_id) AS trip_count,
    COUNT(DISTINCT st.stop_id) AS unique_stops

FROM gtfs.routes r

LEFT JOIN gtfs.trips t
    ON r.route_id = t.route_id

LEFT JOIN gtfs.stop_times st
    ON t.trip_id = st.trip_id

GROUP BY
    r.route_id,
    r.route_short_name,
    r.route_long_name

ORDER BY
    unique_stops DESC,
    trip_count DESC

LIMIT 30;


-- 3. MOST IMPORTANT STOPS
-- Rank stops by number of distinct routes and trips

\echo ''
\echo '========== 3. MOST IMPORTANT STOPS =========='

WITH stop_usage AS (
    SELECT
        st.stop_id,

        COUNT(DISTINCT st.trip_id) AS trip_count,
        COUNT(DISTINCT t.route_id) AS route_count

    FROM gtfs.stop_times st

    JOIN gtfs.trips t
        ON st.trip_id = t.trip_id

    GROUP BY st.stop_id
)

SELECT
    s.stop_id,
    s.stop_name,
    u.trip_count,
    u.route_count,

    DENSE_RANK() OVER (
        ORDER BY u.route_count DESC, u.trip_count DESC
    ) AS connectivity_rank

FROM stop_usage u

JOIN gtfs.stops s
    ON u.stop_id = s.stop_id

ORDER BY connectivity_rank

LIMIT 30;


-- 4. GEOGRAPHIC NEAREST STOP DISTANCE
-- Use geography distance, not geometry degree ordering.
-- Find nearest other stop accurately.

\echo ''
\echo '========== 4. NEAREST STOP DISTANCE =========='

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

        ORDER BY
            ST_Distance(
                s.geom::geography,
                other.geom::geography
            )

        LIMIT 1
    ) nearest
)

SELECT
    COUNT(*) AS analyzed_stops,

    ROUND(MIN(distance_m)::numeric, 2)
        AS min_distance_m,

    ROUND(AVG(distance_m)::numeric, 2)
        AS avg_distance_m,

    ROUND(MAX(distance_m)::numeric, 2)
        AS max_distance_m

FROM nearest_stops;


-- 5. ROUTE NETWORK SUMMARY
-- Overall network connectivity indicators

\echo ''
\echo '========== 5. NETWORK SUMMARY =========='

WITH stop_usage AS (
    SELECT
        st.stop_id,
        COUNT(DISTINCT st.trip_id) AS trip_count,
        COUNT(DISTINCT t.route_id) AS route_count

    FROM gtfs.stop_times st

    JOIN gtfs.trips t
        ON st.trip_id = t.trip_id

    GROUP BY st.stop_id
),

route_usage AS (
    SELECT
        t.route_id,
        COUNT(DISTINCT st.stop_id) AS stop_count

    FROM gtfs.trips t

    JOIN gtfs.stop_times st
        ON t.trip_id = st.trip_id

    GROUP BY t.route_id
)

SELECT
    (SELECT COUNT(*) FROM gtfs.stops)
        AS total_gtfs_stops,

    (SELECT COUNT(*) FROM stop_usage)
        AS stops_used_by_trips,

    (SELECT COUNT(*) FROM gtfs.routes)
        AS total_routes,

    (SELECT COUNT(*) FROM route_usage)
        AS routes_with_stops,

    (SELECT COUNT(*) FROM gtfs.trips)
        AS total_trips,

    (SELECT ROUND(AVG(route_count)::numeric, 2)
     FROM stop_usage)
        AS avg_routes_per_used_stop,

    (SELECT ROUND(AVG(stop_count)::numeric, 2)
     FROM route_usage)
        AS avg_stops_per_route;


\echo ''
\echo '========== END OF NETWORK ANALYSIS =========='
