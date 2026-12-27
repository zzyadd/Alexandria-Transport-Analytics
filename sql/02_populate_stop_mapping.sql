
-- 1. Automatic candidate mapping
WITH candidates AS (
    SELECT
        g.stop_id,
        s.gid AS geo_gid,
        ST_Distance(
            g.geom::geography,
            s.geom::geography
        ) AS distance_m,

        ROW_NUMBER() OVER (
            PARTITION BY g.stop_id
            ORDER BY
                ST_Distance(
                    g.geom::geography,
                    s.geom::geography
                ),
                s.gid
        ) AS rn

    FROM gtfs.stops g
    JOIN transport.geo_stops s
      ON LOWER(TRIM(g.stop_name)) =
         LOWER(TRIM(s.stop_name))
),

selected AS (
    SELECT *
    FROM candidates
    WHERE rn = 1
      AND distance_m <= 30
      AND stop_id NOT IN ('2', '441')
)

INSERT INTO analytics.stop_mapping (
    gtfs_stop_id,
    geo_stop_gid,
    match_method,
    distance_m,
    confidence,
    reviewed,
    notes
)
SELECT
    stop_id,
    geo_gid,
    'exact_name_nearest_distance',
    distance_m,
    CASE
        WHEN distance_m = 0 THEN 'high'
        ELSE 'medium'
    END,
    FALSE,
    'Automatically matched by normalized name and geographic distance; pending review.'
FROM selected
ON CONFLICT (gtfs_stop_id)
DO NOTHING;
