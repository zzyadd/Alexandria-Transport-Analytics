-- 20_route_redundancy_analysis.sql
-- Service-redundancy analysis: which routes overlap corridor coverage.
-- Answers the brief's "تكرار الخدمة" question — where routes duplicate
-- each other's stop coverage.
--
-- Grain notes:
--   v_route_redundancy      one row per route_key
--   v_route_overlap_pairs   one row per unordered route pair (r1 < r2)

BEGIN;

-- Per-route redundancy: share of its stops also served by >=1 other route
CREATE OR REPLACE VIEW analytics.v_route_redundancy AS
WITH stop_fanout AS (
    SELECT stop_key, count(DISTINCT route_key) AS routes_serving
    FROM warehouse.fact_route_stop
    GROUP BY stop_key
),
route_stop_stats AS (
    SELECT
        frs.route_key,
        count(*)                                        AS total_stops,
        count(*) FILTER (WHERE sf.routes_serving > 1)   AS shared_stops,
        round(
            100.0 * count(*) FILTER (WHERE sf.routes_serving > 1)
            / count(*), 1
        )                                               AS pct_shared_stops
    FROM warehouse.fact_route_stop frs
    JOIN stop_fanout sf USING (stop_key)
    GROUP BY frs.route_key
)
SELECT
    dr.route_key,
    dr.route_id,
    dr.route_short_name,
    dr.route_long_name,
    dr.route_type,
    da.agency_name,
    rss.total_stops,
    rss.shared_stops,
    rss.pct_shared_stops,
    CASE
        WHEN rss.pct_shared_stops >= 80 THEN 'Highly Redundant'
        WHEN rss.pct_shared_stops >= 50 THEN 'Moderately Redundant'
        WHEN rss.pct_shared_stops >= 25 THEN 'Partially Shared'
        ELSE 'Mostly Unique'
    END AS redundancy_band
FROM route_stop_stats rss
JOIN warehouse.dim_route  dr USING (route_key)
JOIN warehouse.dim_agency da USING (agency_key)
ORDER BY rss.pct_shared_stops DESC, rss.shared_stops DESC;

COMMENT ON VIEW analytics.v_route_redundancy IS
    'Per-route corridor redundancy: % of a route''s stops also served by other routes.';

-- Route-pair overlap: shared stops, Jaccard similarity, containment
CREATE OR REPLACE VIEW analytics.v_route_overlap_pairs AS
WITH rs AS (
    SELECT route_key, stop_key
    FROM warehouse.fact_route_stop
),
pairs AS (
    SELECT a.route_key AS r1_key, b.route_key AS r2_key,
           count(*) AS shared_stops
    FROM rs a
    JOIN rs b ON a.stop_key = b.stop_key AND a.route_key < b.route_key
    GROUP BY 1, 2
),
sizes AS (
    SELECT route_key, count(*) AS stop_count
    FROM rs GROUP BY route_key
)
SELECT
    p.r1_key, p.r2_key,
    r1.route_short_name AS r1_name,
    r2.route_short_name AS r2_name,
    a1.agency_name      AS r1_agency,
    a2.agency_name      AS r2_agency,
    p.shared_stops,
    s1.stop_count AS r1_stops,
    s2.stop_count AS r2_stops,
    round(p.shared_stops::numeric
          / (s1.stop_count + s2.stop_count - p.shared_stops), 3) AS jaccard,
    round(p.shared_stops::numeric
          / LEAST(s1.stop_count, s2.stop_count), 3)            AS containment
FROM pairs p
JOIN sizes s1 ON s1.route_key = p.r1_key
JOIN sizes s2 ON s2.route_key = p.r2_key
JOIN warehouse.dim_route  r1 ON r1.route_key = p.r1_key
JOIN warehouse.dim_route  r2 ON r2.route_key = p.r2_key
JOIN warehouse.dim_agency a1 ON a1.agency_key = r1.agency_key
JOIN warehouse.dim_agency a2 ON a2.agency_key = r2.agency_key
ORDER BY p.shared_stops DESC, jaccard DESC;

COMMENT ON VIEW analytics.v_route_overlap_pairs IS
    'Route pairs ranked by shared stops; containment = shared / smaller route size.';

-- Power BI-friendly wrappers (same columns, reporting schema)
CREATE OR REPLACE VIEW reporting.vw_pbi_route_redundancy AS
SELECT * FROM analytics.v_route_redundancy;

CREATE OR REPLACE VIEW reporting.vw_pbi_route_overlap_pairs AS
SELECT * FROM analytics.v_route_overlap_pairs;

COMMIT;
