
CREATE OR REPLACE VIEW reporting.v_geographic_coverage_map AS
SELECT
    grid_id,
    grid_x,
    grid_y,
    cell_area_km2,
    total_stops,
    total_routes,
    total_route_directions,
    stops_per_km2,
    routes_per_km2,
    stop_density_category,

    CASE
        WHEN total_stops = 0 AND total_routes = 0
            THEN 'No Stops - No Routes'
        WHEN total_stops = 0 AND total_routes > 0
            THEN 'Routes Without Stops'
        WHEN total_stops > 0 AND total_routes > 0
            THEN 'Stops And Routes'
        ELSE 'Stops Without Routes'
    END AS coverage_category,

    ST_Y(ST_Centroid(geom)) AS centroid_lat,
    ST_X(ST_Centroid(geom)) AS centroid_lon,

    ST_AsGeoJSON(geom)::JSONB AS geojson,
    geom

FROM reporting.v_geographic_coverage;
