
CREATE OR REPLACE VIEW reporting.v_geographic_coverage AS
WITH stop_points AS (
    SELECT
        stop_key,
        stop_id,
        ST_Transform(geom, 32635) AS geom
    FROM warehouse.dim_stop
    WHERE geom IS NOT NULL
),
route_lines AS (
    SELECT
        route_key,
        direction_id,
        ST_Transform(geom, 32635) AS geom
    FROM warehouse.fact_route_shape
    WHERE geom IS NOT NULL
),
bounds AS (
    SELECT
        FLOOR(MIN(ST_X(geom)) / 1000)::INTEGER * 1000 AS min_x,
        FLOOR(MAX(ST_X(geom)) / 1000)::INTEGER * 1000 AS max_x,
        FLOOR(MIN(ST_Y(geom)) / 1000)::INTEGER * 1000 AS min_y,
        FLOOR(MAX(ST_Y(geom)) / 1000)::INTEGER * 1000 AS max_y
    FROM stop_points
),
grid AS (
    SELECT
        x.x AS grid_x,
        y.y AS grid_y,
        ST_MakeEnvelope(
            x.x, y.y,
            x.x + 1000, y.y + 1000,
            32635
        ) AS geom
    FROM bounds b
    CROSS JOIN LATERAL
        generate_series(b.min_x, b.max_x, 1000) AS x(x)
    CROSS JOIN LATERAL
        generate_series(b.min_y, b.max_y, 1000) AS y(y)
),
stop_counts AS (
    SELECT
        g.grid_x,
        g.grid_y,
        COUNT(s.stop_key) AS total_stops
    FROM grid g
    LEFT JOIN stop_points s
        ON ST_Intersects(g.geom, s.geom)
    GROUP BY g.grid_x, g.grid_y
),
route_counts AS (
    SELECT
        g.grid_x,
        g.grid_y,
        COUNT(DISTINCT r.route_key) AS total_routes,
        COUNT(DISTINCT (r.route_key, r.direction_id)) AS total_route_directions
    FROM grid g
    LEFT JOIN route_lines r
        ON ST_Intersects(g.geom, r.geom)
    GROUP BY g.grid_x, g.grid_y
)
SELECT
    ROW_NUMBER() OVER (
        ORDER BY g.grid_y, g.grid_x
    ) AS grid_id,
    g.grid_x,
    g.grid_y,
    1.0::NUMERIC AS cell_area_km2,
    sc.total_stops,
    rc.total_routes,
    rc.total_route_directions,
    ROUND(
        sc.total_stops::NUMERIC / 1.0,
        2
    ) AS stops_per_km2,
    ROUND(
        rc.total_routes::NUMERIC / 1.0,
        2
    ) AS routes_per_km2,
    CASE
        WHEN sc.total_stops = 0 THEN 'No Stops'
        WHEN sc.total_stops <= 2 THEN 'Low'
        WHEN sc.total_stops <= 5 THEN 'Medium'
        ELSE 'High'
    END AS stop_density_category,
    ST_Transform(g.geom, 4326) AS geom
FROM grid g
JOIN stop_counts sc
    ON sc.grid_x = g.grid_x
   AND sc.grid_y = g.grid_y
JOIN route_counts rc
    ON rc.grid_x = g.grid_x
   AND rc.grid_y = g.grid_y;


