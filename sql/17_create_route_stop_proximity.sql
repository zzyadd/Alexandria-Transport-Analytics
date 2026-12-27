
CREATE OR REPLACE VIEW reporting.v_route_stop_proximity AS

WITH route_only_cells AS (
    SELECT
        grid_id,
        total_routes,
        total_route_directions,
        centroid_lat,
        centroid_lon,
        geom
    FROM reporting.v_geographic_coverage_map
    WHERE coverage_category = 'Routes Without Stops'
),

stop_points AS (
    SELECT
        stop_key,
        ST_Transform(geom, 32635) AS geom
    FROM warehouse.dim_stop
    WHERE geom IS NOT NULL
),

route_segments AS (
    SELECT
        g.grid_id,
        r.route_key,
        r.direction_id,
        ST_Intersection(
            ST_Transform(g.geom, 32635),
            ST_Transform(r.geom, 32635)
        ) AS segment_geom
    FROM route_only_cells g
    JOIN warehouse.fact_route_shape r
        ON ST_Intersects(
            ST_Transform(g.geom, 32635),
            ST_Transform(r.geom, 32635)
        )
),

route_distances AS (
    SELECT
        rs.grid_id,
        rs.route_key,
        rs.direction_id,
        nearest.distance_m
    FROM route_segments rs
    CROSS JOIN LATERAL (
        SELECT
            ST_Distance(rs.segment_geom, s.geom) AS distance_m
        FROM stop_points s
        ORDER BY ST_Distance(rs.segment_geom, s.geom)
        LIMIT 1
    ) nearest
),

cell_summary AS (
    SELECT
        grid_id,
        COUNT(DISTINCT route_key) AS analyzed_routes,
        COUNT(*) AS analyzed_directions,
        MIN(distance_m) AS nearest_route_distance_m,
        MAX(distance_m) AS farthest_route_distance_m,
        AVG(distance_m) AS avg_route_distance_m
    FROM route_distances
    GROUP BY grid_id
)

SELECT
    g.grid_id,
    g.total_routes,
    g.total_route_directions,
    COALESCE(c.analyzed_routes, 0) AS analyzed_routes,
    COALESCE(c.analyzed_directions, 0) AS analyzed_directions,

    ROUND(c.nearest_route_distance_m::numeric, 2)
        AS nearest_route_distance_m,

    ROUND(c.farthest_route_distance_m::numeric, 2)
        AS farthest_route_distance_m,

    ROUND(c.avg_route_distance_m::numeric, 2)
        AS avg_route_distance_m,

    CASE
        WHEN c.nearest_route_distance_m <= 250
            THEN '0-250 m'
        WHEN c.nearest_route_distance_m <= 500
            THEN '250-500 m'
        WHEN c.nearest_route_distance_m <= 1000
            THEN '500 m-1 km'
        ELSE 'More than 1 km'
    END AS proximity_category,

    g.centroid_lat,
    g.centroid_lon,
    g.geom

FROM route_only_cells g
LEFT JOIN cell_summary c
    ON g.grid_id = c.grid_id;
