# Alexandria Public Transportation Analytics Platform

A end-to-end data analytics platform that transforms raw, fragmented
public-transportation data for Alexandria, Egypt — GTFS feeds and GeoJSON
datasets — into a validated PostgreSQL/PostGIS database, a dimensional
warehouse, an interactive Streamlit dashboard, and Power BI reporting views.

The goal is not just to count routes and stops, but to understand the
network itself: which stops are hubs, how routes are distributed
geographically, where coverage is thin, and how scheduled vs. observed
service frequencies differ.

## Table of Contents

- [Architecture](#architecture)
- [Data Sources](#data-sources)
- [Repository Structure](#repository-structure)
- [Setup](#setup)
- [Pipeline](#pipeline)
- [Database Schemas](#database-schemas)
- [Analytics & Dashboards](#analytics--dashboards)
- [Key Findings](#key-findings)
- [Data Limitations](#data-limitations)
- [Documentation](#documentation)

## Architecture

```
Data Sources                Engineering               Storage                     Analytics
─────────────               ────────────              ───────                     ─────────
CKAN portal (transport-     Python ETL                PostgreSQL + PostGIS        SQL analysis
data.org)                   (Pandas/GeoAlchemy2)       ┌─────────────────────┐     Streamlit app
├─ GTFS feed (ZIP)    ──►   src/download_transport.py │ gtfs      raw GTFS  │ ──►  app/ (6 pages)
├─ Stops (GeoJSON)          src/extract.py            │ transport geo data  │     Power BI
├─ Bus Terminals            src/load_gtfs.py          │ analytics cleaned   │     (reporting views)
├─ Processed Trips           src/load_geojson.py       ├─────────────────────┤
└─ Bus Frequencies                                     │ warehouse star      │
                                                      │   schema (dims+facts)│
                                                      └─────────────────────┘
                                                              │
                                                       reporting views ──► Power BI
```

## Data Sources

All data comes from the Egyptian transport-data CKAN portal
(`ckan.transport-data.org`), filtered to Alexandria datasets:

| Dataset | Format | Contents |
|---|---|---|
| GTFS feed | ZIP → CSV | agency, routes, stops, trips, stop_times, shapes, calendar, frequencies, feed_info |
| Alexandria Stops | GeoJSON | 440 stop locations (points) |
| Bus Terminals | GeoJSON | 58 terminal areas (polygons) |
| Processed Trips | GeoJSON | 192 observed trip trajectories (linestrings) |
| Bus Frequencies | GeoJSON | 121 headway observation records (points) |

Data volumes: 104 routes · 441 GTFS stops · 192 trips · 2,547 stop_times ·
29,358 shape points · 58 terminals · 440 GeoJSON stops · 121 observed
frequency records.

## Repository Structure

```
├── app/                  Streamlit dashboard
│   ├── Home.py           KPI overview + DB connection check
│   ├── pages/            Interactive Map, Route Analysis,
│   │                     Network Hubs, Coverage Analysis, Data Quality
│   └── utils/            database.py (engine), queries.py (SQL)
├── src/                  Python ETL & validation scripts
│   ├── download_transport.py   CKAN download
│   ├── extract.py              ZIP extraction (path-safe)
│   ├── load_gtfs.py            GTFS CSV → gtfs schema
│   ├── load_geojson.py         GeoJSON → transport schema
│   └── *_inspect*/validate*    data profiling & FK checks
├── sql/                  Ordered PostgreSQL scripts (01–19)
│   ├── 01_create_tables.sql        schemas + raw tables + indexes
│   ├── 02–07                     stop mapping, quality, analytics views
│   ├── 08–11                     warehouse dims, facts + loaders
│   ├── 12–13                     date extension, observed-date link
│   ├── 14, 15–18                 reporting & geographic coverage views
│   └── 19                        Power BI-friendly views (WKT geometry)
├── data/                 raw / extracted / processed / exports
├── docs/                 data dictionary, findings & limitations
├── notebooks/            exploratory analysis
├── powerbi/              Power BI assets
└── requirements.txt
```

## Setup

Requires Python 3.10+, PostgreSQL with PostGIS, and a running database.

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Configure the database connection in a `.env` file at the repo root
(it is gitignored — copy `.env.example` and fill in your values):

```bash
cp .env.example .env
# then edit .env: DB_PASSWORD=your_password
# Optional overrides: DB_USER, DB_HOST, DB_PORT, DB_NAME
```

All scripts and the Streamlit app load `.env` automatically via
`python-dotenv`; real environment variables still take precedence.

Create the database and enable PostGIS, then run the SQL scripts
in numeric order (`sql/01` → `sql/19`).

## Pipeline

1. **Download** — `src/download_transport.py` pulls ZIP/GeoJSON
   resources from the CKAN API into `data/raw/`.
2. **Extract** — `src/extract.py` safely unzips archives into
   `data/extracted/` (rejects path-traversal entries).
3. **Profile & validate** — `src/inspect_data.py`,
   `src/deep_inspect.py`, `src/check_geojson.py`,
   `src/investigate_mismatches.py`, `src/validate_relationships.py`
   document structure, duplicates, and referential integrity *before*
   loading. Both loaders refuse to run on non-empty tables to prevent
   silent duplicates.
4. **Load** — `src/load_gtfs.py` (CSV → `gtfs` schema, one transaction)
   and `src/load_geojson.py` (GeoJSON → `transport` schema,
   `ST_GeomFromGeoJSON`, SRID 4326).
5. **Model** — `sql/02` builds `analytics.stop_mapping` (GTFS stop ↔
   GeoJSON stop); `sql/08–11` build the `warehouse` star schema.
6. **Analyze** — `sql/14–19` create `reporting` views consumed by
   Streamlit and Power BI.

## Database Schemas

| Schema | Role |
|---|---|
| `gtfs` | Raw GTFS tables mirroring the feed (agency → feed_info) |
| `transport` | GeoJSON datasets with PostGIS geometry columns |
| `analytics` | `stop_mapping` + cleaned views (`v_route_shapes`, `v_route_stops`, `v_network_hubs`) |
| `warehouse` | Star schema: 7 dimensions + 4 facts (surrogate keys) |
| `reporting` | Consumer-ready views, including `vw_pbi_*` for Power BI |

Warehouse dimensions: `dim_agency`, `dim_route`, `dim_stop`,
`dim_terminal`, `dim_service`, `dim_trip`, `dim_date`.
Facts: `fact_route_stop`, `fact_route_shape`, `fact_gtfs_frequency`,
`fact_observed_frequency` (with `match_status` documenting how each
observation was linked to a route).

## Analytics & Dashboards

### Streamlit (`streamlit run app/Home.py`)

| Page | Purpose |
|---|---|
| Home | KPI overview + live DB check |
| Interactive Map | Route shapes, ordered stops, terminals (Folium) |
| Route Analysis | Per-direction stops, geometry, lengths |
| Network Hubs | Most-connected stops ranking + map |
| Coverage Analysis | 1 km stop-density grid, 500 m buffers |
| Data Quality | Integrity, duplicates, spatial validity, mapping audit |

### Power BI

`reporting.vw_pbi_*` views expose warehouse tables with geometry as
WKT text (Power BI can't consume PostGIS types directly). Three report
pages built: Network Overview, Route Analysis, Service Frequency —
Executive Summary pending.

## Key Findings

- **Moharam Bek** is the best-connected stop (most distinct routes).
- Average ≈ **24.1 stops per route** and ≈ **5.7 routes per stop**.
- Stop-mapping coverage: **431 / 441** GTFS stops mapped
  (419 exact + 12 approximate); **10 remain unmapped** — documented,
  not hidden.
- Observed-frequency matching is conservative: **86 unique**,
  **16 multiple**, **19 no match** — unique matches are candidates,
  not operational confirmations.
- Geographic grid analysis surfaced 1 km² cells containing route
  geometry but no stops — flagged with caveats (no population or
  district-boundary data).

## Data Limitations

These are documented honestly — they bound every conclusion:

1. Data is **historical**, not real-time operations.
2. Observed frequencies: only **121 records**, spanning
   **5–15 Dec 2022**.
3. No **ridership/passenger** data → demand cannot be measured.
4. No **population/district boundaries** → coverage equity can't be
   judged definitively.
5. Observed-frequency `trip_id`s don't share GTFS IDs; route linkage
   is name/origin-destination based and probabilistic.

## Documentation

- `docs/DATA_DICTIONARY.md` — tables, columns, grains, keys
- `docs/FINDINGS.md` — business findings & limitations detail
