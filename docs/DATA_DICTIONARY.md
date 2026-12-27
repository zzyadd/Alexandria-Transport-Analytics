# Data Dictionary

Database: `alexandria_transport` · PostgreSQL + PostGIS · SRID 4326
(unless noted; distance/area calcs use EPSG:32635, UTM 35N).

## Schema: `gtfs` — raw GTFS feed

| Table | Grain | Key columns |
|---|---|---|
| `agency` | 1 row per agency | `agency_id` PK, name, url, timezone |
| `routes` | 1 row per route | `route_id` PK → agency; short/long name, `route_type`, pickup/drop-off flags |
| `calendar` | 1 row per service_id | weekday flags, `start_date`, `end_date` |
| `stops` | 1 row per stop | `stop_id` PK, name, lat/lon, `geom` Point |
| `trips` | 1 row per trip | `trip_id` PK → route, service, `direction_id`, `shape_id`, headsign |
| `stop_times` | 1 row per trip+sequence | PK (`trip_id`, `stop_sequence`) → trip, stop; arrival/departure TEXT (GTFS `HH:MM:SS`, can exceed 24h), `timepoint` |
| `shapes` | 1 row per shape point | PK (`shape_id`, `shape_pt_sequence`); lat/lon + `geom` Point |
| `frequencies` | 1 row per trip+start | PK (`trip_id`, `start_time`); `end_time`, `headway_secs` |
| `feed_info` | single row (id=1) | publisher, version, lang, feed validity dates |

## Schema: `transport` — GeoJSON datasets

| Table | Grain | Key columns |
|---|---|---|
| `geo_stops` | 440 features | `gid` PK, `stop_name`, `name_ar`, `geom` Point |
| `bus_terminals` | 58 features | `gid` PK, `name`, `name_ar`, `geom` MultiPolygon |
| `processed_trips` | 192 features | `gid` PK, `route_id` → gtfs.routes, `observer_id`, `direction_id`, origin/destination, `agency_code` → gtfs.agency, `vehicle_name`, `fare`, `len_km`, `geom` LineString |
| `observed_frequencies` | 121 features | `gid` PK, `trip_id` (NOT a GTFS id), `status`, `created_at`/`finished_at` TEXT, origin/destination, `observation_duration`, `agency`, `observations_count`, `avg_headway_sec`, `geom` Point |

## Schema: `analytics`

| Object | Purpose |
|---|---|
| `stop_mapping` | GTFS stop ↔ GeoJSON stop link. PK `gtfs_stop_id` → gtfs.stops; `geo_stop_gid` → transport.geo_stops; `match_method`, `distance_m`, `confidence`, `reviewed`, `notes` |
| `v_route_shapes` | Route geometry per direction: route attrs, `shape_id`, `trip_count`, `geom` LineString, `length_km` |
| `v_route_stops` | Route-direction-stop records with sequence and `geom` |
| `v_network_hubs` | Per-stop `route_count`, `trip_count`, `geom` |

## Schema: `warehouse` — star schema

Surrogate-key dimensions (`*_key` identity PKs, natural keys UNIQUE):

| Dimension | Contents |
|---|---|
| `dim_agency` | agency_id + descriptive attrs |
| `dim_route` | route_id, `agency_key` → dim_agency, names, type, flags |
| `dim_stop` | stop_id, name/lat/lon/geom **plus merged GeoJSON mapping attrs** (`geo_stop_gid`, `geo_stop_name`, `name_ar`, `mapping_*`) |
| `dim_terminal` | terminal_gid, names, geom |
| `dim_service` | service_id + weekday flags + validity dates |
| `dim_trip` | trip_id, `route_key`, `service_key`, direction, headsign, shape_id |
| `dim_date` | `date_key` YYYYMMDD int PK, full_date, y/q/m/d, `day_of_week` (ISO, Mon=1), `day_name`, `is_weekend` (**Fri+Sat — Egyptian weekend**) |

Facts (FKs into dimensions):

| Fact | Grain | Measures/notes |
|---|---|---|
| `fact_route_stop` | route + direction + stop | `stop_sequence`; UNIQUE(route_key, direction_id, stop_key) |
| `fact_route_shape` | route + direction | `shape_id`, `trip_count`, `length_km`, `geom`; UNIQUE(route_key, direction_id) |
| `fact_gtfs_frequency` | GTFS frequency record | `trip_key` UNIQUE, `headway_secs` (>0), start/end times |
| `fact_observed_frequency` | one observation record | `source_gid` UNIQUE, `route_key` (nullable), `match_status` ∈ {Not Evaluated, Unique Match, Multiple Matches, No Match, Reviewed}, `candidate_count`, times, origin/destination, `avg_headway_sec`, `geom`, `observed_date_key` → dim_date |

## Schema: `reporting` — consumer views

| View | Consumer |
|---|---|
| `v_network_overview` | KPI cards (totals) |
| `v_route_analysis` | per-route stops/directions/lengths/headways |
| `v_stop_analysis` | per-stop route/direction counts + mapping info |
| `v_gtfs_frequency` | scheduled headways joined to route names |
| `v_observed_frequency_daily` | observations aggregated by `dim_date` |
| `v_frequency_matching_quality` | match_status distribution |
| `v_geographic_coverage` / `_map` | 1 km² grid over stop/route bounds; `coverage_category` incl. "Routes Without Stops" |
| `v_route_stop_proximity` | distance from route-only cells to nearest stop, `proximity_category` |
| `vw_pbi_*` | Power BI tables; geometry as `geom_wkt` (ST_AsText) |
