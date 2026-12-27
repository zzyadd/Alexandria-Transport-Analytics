
-- ============================================================
-- Alexandria Transport Analytics
-- 06 - Route, Terminal & Network Hub Analysis
-- ============================================================


-- ============================================================
-- 1. ROUTE ENDPOINTS AND NEAREST BUS TERMINALS
-- Find the first and last stop of every GTFS trip,
-- then identify the geographically nearest terminal.
-- ============================================================

\echo ''
\echo '========== 1. ROUTE ENDPOINTS & TERMINALS =========='

WITH first_stops AS (
    SELECT DISTINCT ON (trip_id)
        trip_id,
        stop_id,
        stop_sequence
    FROM gtfs.stop_times
    ORDER BY trip_id, stop_sequence ASC
),

last_stops AS (
    SELECT DISTINCT ON (trip_id)
        trip_id,
        stop_id,
        stop_sequence
    FROM gtfs.stop_times
    ORDER BY trip_id, stop_sequence DESC
),

trip_endpoints AS (
    SELECT
        t.trip_id,
        t.route_id,
        t.direction_id,

        fs.stop_id AS first_stop_id,
        fs.stop_sequence AS first_sequence,

        ls.stop_id AS last_stop_id,
        ls.stop_sequence AS last_sequence

    FROM gtfs.trips t

    JOIN first_stops fs
        ON t.trip_id = fs.trip_id

    JOIN last_stops ls
        ON t.trip_id = ls.trip_id
)

SELECT
    r.route_short_name,
    r.route_long_name,
    te.direction_id,
    te.trip_id,

    start_stop.stop_name AS first_stop,
    end_stop.stop_name AS last_stop,

    start_terminal.name AS nearest_start_terminal,
    ROUND(start_terminal.distance_m::numeric, 2)
        AS start_terminal_distance_m,

    end_terminal.name AS nearest_end_terminal,
    ROUND(end_terminal.distance_m::numeric, 2)
        AS end_terminal_distance_m

FROM trip_endpoints te

JOIN gtfs.routes r
    ON te.route_id = r.route_id

JOIN gtfs.stops start_stop
    ON te.first_stop_id = start_stop.stop_id

JOIN gtfs.stops end_stop
    ON te.last_stop_id = end_stop.stop_id

LEFT JOIN LATERAL (
    SELECT
        bt.name,
        ST_Distance(
            start_stop.geom::geography,
            bt.geom::geography
        ) AS distance_m

    FROM transport.bus_terminals bt

    ORDER BY
        ST_Distance(
            start_stop.geom::geography,
            bt.geom::geography
        )

    LIMIT 1
) start_terminal ON TRUE

LEFT JOIN LATERAL (
    SELECT
        bt.name,
        ST_Distance(
            end_stop.geom::geography,
            bt.geom::geography
        ) AS distance_m

    FROM transport.bus_terminals bt

    ORDER BY
        ST_Distance(
            end_stop.geom::geography,
            bt.geom::geography
        )

    LIMIT 1
) end_terminal ON TRUE

ORDER BY
    r.route_short_name,
    te.direction_id,
    te.trip_id;


-- ============================================================
-- 2. ROUTE DIRECTION COVERAGE
-- Compare the stops served by each direction of a route.
-- ============================================================

\echo ''
\echo '========== 2. ROUTE DIRECTION COVERAGE =========='

SELECT
    r.route_short_name,
    r.route_long_name,
    t.direction_id,

    COUNT(DISTINCT t.trip_id) AS trip_count,

    COUNT(DISTINCT st.stop_id) AS unique_stops,

    MIN(st.stop_sequence) AS first_sequence,
    MAX(st.stop_sequence) AS last_sequence

FROM gtfs.routes r

JOIN gtfs.trips t
    ON r.route_id = t.route_id

JOIN gtfs.stop_times st
    ON t.trip_id = st.trip_id

GROUP BY
    r.route_id,
    r.route_short_name,
    r.route_long_name,
    t.direction_id

ORDER BY
    r.route_short_name,
    t.direction_id;


-- ============================================================
-- 3. NETWORK HUBS
-- Rank stops by the number of distinct routes serving them.
-- ============================================================

\echo ''
\echo '========== 3. NETWORK HUBS =========='

WITH hub_usage AS (
    SELECT
        st.stop_id,

        COUNT(DISTINCT t.route_id) AS route_count,

        COUNT(DISTINCT t.trip_id) AS trip_count

    FROM gtfs.stop_times st

    JOIN gtfs.trips t
        ON st.trip_id = t.trip_id

    GROUP BY st.stop_id
)

SELECT
    s.stop_id,
    s.stop_name,

    h.route_count,
    h.trip_count,

    DENSE_RANK() OVER (
        ORDER BY
            h.route_count DESC,
            h.trip_count DESC
    ) AS hub_rank

FROM hub_usage h

JOIN gtfs.stops s
    ON h.stop_id = s.stop_id

ORDER BY hub_rank

LIMIT 30;


-- ============================================================
-- 4. TERMINAL-STOP PROXIMITY
-- Find the nearest GTFS stop to each bus terminal.
-- ============================================================

\echo ''
\echo '========== 4. TERMINAL-STOP PROXIMITY =========='

SELECT
    bt.gid AS terminal_gid,
    bt.name AS terminal_name,

    nearest.stop_id,
    nearest.stop_name,

    ROUND(nearest.distance_m::numeric, 2)
        AS distance_m

FROM transport.bus_terminals bt

CROSS JOIN LATERAL (
    SELECT
        s.stop_id,
        s.stop_name,

        ST_Distance(
            bt.geom::geography,
            s.geom::geography
        ) AS distance_m

    FROM gtfs.stops s

    ORDER BY
        ST_Distance(
            bt.geom::geography,
            s.geom::geography
        )

    LIMIT 1
) nearest

ORDER BY distance_m;


\echo ''
\echo '========== END OF ANALYSIS =========='
