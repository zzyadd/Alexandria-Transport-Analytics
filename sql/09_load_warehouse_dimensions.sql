
-- =========================================================
-- 09 - Load Warehouse Dimensions
-- Source schemas: gtfs, transport, analytics
-- =========================================================

-- 1. Agency
INSERT INTO warehouse.dim_agency (
    agency_id, agency_name, agency_url, agency_timezone
)
SELECT
    agency_id, agency_name, agency_url, agency_timezone
FROM gtfs.agency
WHERE agency_id IS NOT NULL
ON CONFLICT (agency_id) DO UPDATE SET
    agency_name = EXCLUDED.agency_name,
    agency_url = EXCLUDED.agency_url,
    agency_timezone = EXCLUDED.agency_timezone;


-- 2. Routes
INSERT INTO warehouse.dim_route (
    route_id, agency_key, route_short_name, route_long_name,
    route_type, continuous_pickup, continuous_drop_off
)
SELECT
    r.route_id,
    a.agency_key,
    r.route_short_name,
    r.route_long_name,
    r.route_type,
    r.continuous_pickup,
    r.continuous_drop_off
FROM gtfs.routes r
LEFT JOIN warehouse.dim_agency a
    ON a.agency_id = r.agency_id
WHERE r.route_id IS NOT NULL
ON CONFLICT (route_id) DO UPDATE SET
    agency_key = EXCLUDED.agency_key,
    route_short_name = EXCLUDED.route_short_name,
    route_long_name = EXCLUDED.route_long_name,
    route_type = EXCLUDED.route_type,
    continuous_pickup = EXCLUDED.continuous_pickup,
    continuous_drop_off = EXCLUDED.continuous_drop_off;


-- 3. Stops
INSERT INTO warehouse.dim_stop (
    stop_id, stop_name, stop_lat, stop_lon, geom,
    geo_stop_gid, geo_stop_name, name_ar,
    mapping_method, mapping_confidence,
    mapping_distance_m, mapping_reviewed
)
SELECT
    s.stop_id,
    s.stop_name,
    s.stop_lat,
    s.stop_lon,
    s.geom,
    m.geo_stop_gid,
    gs.stop_name,
    gs.name_ar,
    m.match_method,
    m.confidence,
    m.distance_m,
    COALESCE(m.reviewed, FALSE)
FROM gtfs.stops s
LEFT JOIN analytics.stop_mapping m
    ON m.gtfs_stop_id = s.stop_id
LEFT JOIN transport.geo_stops gs
    ON gs.gid = m.geo_stop_gid
WHERE s.stop_id IS NOT NULL
ON CONFLICT (stop_id) DO UPDATE SET
    stop_name = EXCLUDED.stop_name,
    stop_lat = EXCLUDED.stop_lat,
    stop_lon = EXCLUDED.stop_lon,
    geom = EXCLUDED.geom,
    geo_stop_gid = EXCLUDED.geo_stop_gid,
    geo_stop_name = EXCLUDED.geo_stop_name,
    name_ar = EXCLUDED.name_ar,
    mapping_method = EXCLUDED.mapping_method,
    mapping_confidence = EXCLUDED.mapping_confidence,
    mapping_distance_m = EXCLUDED.mapping_distance_m,
    mapping_reviewed = EXCLUDED.mapping_reviewed;


-- 4. Terminals
INSERT INTO warehouse.dim_terminal (
    terminal_gid, terminal_name, terminal_name_ar, geom
)
SELECT
    gid, name, name_ar, geom
FROM transport.bus_terminals
WHERE gid IS NOT NULL
ON CONFLICT (terminal_gid) DO UPDATE SET
    terminal_name = EXCLUDED.terminal_name,
    terminal_name_ar = EXCLUDED.terminal_name_ar,
    geom = EXCLUDED.geom;


-- 5. Services
INSERT INTO warehouse.dim_service (
    service_id,
    monday, tuesday, wednesday, thursday,
    friday, saturday, sunday,
    start_date, end_date
)
SELECT
    service_id,
    monday, tuesday, wednesday, thursday,
    friday, saturday, sunday,
    start_date, end_date
FROM gtfs.calendar
WHERE service_id IS NOT NULL
ON CONFLICT (service_id) DO UPDATE SET
    monday = EXCLUDED.monday,
    tuesday = EXCLUDED.tuesday,
    wednesday = EXCLUDED.wednesday,
    thursday = EXCLUDED.thursday,
    friday = EXCLUDED.friday,
    saturday = EXCLUDED.saturday,
    sunday = EXCLUDED.sunday,
    start_date = EXCLUDED.start_date,
    end_date = EXCLUDED.end_date;


-- 6. Trips
INSERT INTO warehouse.dim_trip (
    trip_id, route_key, service_key,
    direction_id, trip_headsign, shape_id
)
SELECT
    t.trip_id,
    r.route_key,
    s.service_key,
    t.direction_id,
    t.trip_headsign,
    t.shape_id
FROM gtfs.trips t
JOIN warehouse.dim_route r
    ON r.route_id = t.route_id
LEFT JOIN warehouse.dim_service s
    ON s.service_id = t.service_id
WHERE t.trip_id IS NOT NULL
ON CONFLICT (trip_id) DO UPDATE SET
    route_key = EXCLUDED.route_key,
    service_key = EXCLUDED.service_key,
    direction_id = EXCLUDED.direction_id,
    trip_headsign = EXCLUDED.trip_headsign,
    shape_id = EXCLUDED.shape_id;


-- 7. Date Dimension
-- Initially populated from GTFS service calendar.
INSERT INTO warehouse.dim_date (
    date_key, full_date, year, quarter,
    month, month_name, day,
    day_of_week, day_name, is_weekend
)
SELECT
    TO_CHAR(d::date, 'YYYYMMDD')::INTEGER,
    d::date,
    EXTRACT(YEAR FROM d)::SMALLINT,
    EXTRACT(QUARTER FROM d)::SMALLINT,
    EXTRACT(MONTH FROM d)::SMALLINT,
    TO_CHAR(d, 'FMMonth'),
    EXTRACT(DAY FROM d)::SMALLINT,
    EXTRACT(ISODOW FROM d)::SMALLINT,
    TO_CHAR(d, 'FMDay'),
    EXTRACT(ISODOW FROM d) IN (5, 6)
FROM (
    SELECT generate_series(
        MIN(start_date),
        MAX(end_date),
        INTERVAL '1 day'
    ) AS d
    FROM gtfs.calendar
    HAVING MIN(start_date) IS NOT NULL
       AND MAX(end_date) IS NOT NULL
) dates
ON CONFLICT (date_key) DO UPDATE SET
    full_date = EXCLUDED.full_date,
    year = EXCLUDED.year,
    quarter = EXCLUDED.quarter,
    month = EXCLUDED.month,
    month_name = EXCLUDED.month_name,
    day = EXCLUDED.day,
    day_of_week = EXCLUDED.day_of_week,
    day_name = EXCLUDED.day_name,
    is_weekend = EXCLUDED.is_weekend;
