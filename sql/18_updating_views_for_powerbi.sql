
CREATE OR REPLACE VIEW reporting.vw_pbi_geographic_coverage AS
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
    coverage_category,
    centroid_lat,
    centroid_lon,
    ST_AsText(geom) AS geom_wkt
FROM reporting.v_geographic_coverage_map;



CREATE OR REPLACE VIEW reporting.vw_pbi_route_stop_proximity AS
SELECT
    grid_id,
    total_routes,
    total_route_directions,
    analyzed_routes,
    analyzed_directions,
    nearest_route_distance_m,
    farthest_route_distance_m,
    avg_route_distance_m,
    proximity_category,
    centroid_lat,
    centroid_lon
FROM reporting.v_route_stop_proximity;
