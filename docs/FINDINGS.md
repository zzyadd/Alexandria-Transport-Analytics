# Business Findings & Limitations

Findings from the Alexandria public-transportation analytics platform.
Every finding below states what the data supports — and what it does not.

## Findings

### 1. Network hubs

- **Moharam Bek** is the most-connected stop by distinct routes.
- Average connectivity: ≈ **5.7 routes per stop**; average route
  length: ≈ **24.1 stops per route**.
- Connectivity ≠ demand: a stop served by many routes indicates
  network centrality, not passenger volume (no ridership data exists).

### 2. Geographic coverage

- Stops were aggregated into **1 km² grid cells** (EPSG:32635).
- Cells exist that contain **route geometry but zero stops** —
  corridors where buses pass without a recorded stop inside the cell.
- Nearest-stop distances for those corridors were computed
  (`v_route_stop_proximity`): categories 0–250 m, 250–500 m,
  500 m–1 km, >1 km.
- **Caveat:** empty/low-density cells are *not* proof of
  underserved neighborhoods — no population or district-boundary
  data was available to weight them.

### 3. Stop identity across datasets

- GTFS has **441** stops; the GeoJSON stop layer has **440**.
- `analytics.stop_mapping` links them: **431 mapped**
  (419 exact-name/nearest, 12 approximate), **10 unmapped**.
- Mapping is name + proximity based; `reviewed` flags exist for
  manual QA. Coverage % measures *having a mapping record*, not
  proven geographic correctness.

### 4. Scheduled vs. observed frequency

- GTFS `frequencies` provide planned headways per trip.
- `observed_frequencies` contains **121 field observations**
  (5–15 Dec 2022) with `avg_headway_sec`.
- Route linkage for observations is **probabilistic**
  (origin/destination name matching against processed trips):
  - **86** unique route matches (candidates, not confirmations)
  - **16** multiple candidate matches
  - **19** no match
- Warehouse keeps `match_status` + `candidate_count` per record so
  consumers can filter conservatively.

## Limitations (read before quoting any number)

| # | Limitation | Impact |
|---|---|---|
| 1 | Historical GTFS snapshot, not live operations | No real-time claims |
| 2 | Observed frequencies: 121 records, 10 days in Dec 2022 | Small, dated sample — no trend analysis |
| 3 | Observed `trip_id`s are unrelated to GTFS `trip_id`s | Route linkage is heuristic |
| 4 | No ridership/passenger data | Demand, load, and equity-of-use unmeasurable |
| 5 | No population or admin-boundary data | Coverage fairness cannot be concluded |
| 6 | Stop mapping partially unreviewed | ~2% of stops unmapped; matches pending review |

## Reproducing the numbers

- Dataset counts: run `app` → Data Quality page, or
  `SELECT * FROM reporting.v_network_overview`.
- Mapping stats: `analytics.stop_mapping` + `gtfs.stops`
  (see `STOP_MAPPING_*` queries in `app/utils/queries.py`).
- Match quality: `reporting.v_frequency_matching_quality`.
- Coverage grid: `reporting.v_geographic_coverage_map`.

## Power BI Model Notes

- Semantic model relationships were extended so report slicers can filter visuals:
  `v_route_analysis`, `vw_pbi_fact_route_shape`, `vw_pbi_fact_observed_frequency`,
  `vw_pbi_dim_stop`, `vw_pbi_dim_terminal`, `v_stop_analysis` now relate to the
  shared dimension tables (`dim_route`, `dim_stop`, `dim_terminal`, `dim_date`).
- **Known limitation:** `vw_pbi_geographic_coverage` and `vw_pbi_route_stop_proximity`
  are pre-aggregated grid views with no route/stop/date keys, so they cannot be
  filtered by Agency / Route Type slicers. `v_network_overview` is a single-row
  KPI table for the same reason. Network Overview page slicers were removed;
  page-level filtering applies on Route Analysis, Service Frequency, and
  Model Validation pages.
- Observed-frequency figures reflect Dec-2022 field observations (121 records),
  not continuous service — noted on the Service Frequency page.
