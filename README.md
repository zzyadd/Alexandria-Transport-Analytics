# Alexandria Public Transportation Analytics Platform

An end-to-end data analytics platform that transforms raw, fragmented
public-transportation data for Alexandria, Egypt — GTFS feeds and GeoJSON
datasets — into a validated PostgreSQL/PostGIS database, a dimensional
warehouse, an interactive Streamlit dashboard, and a Power BI reporting
product.

The goal is not just to count routes and stops, but to answer real
planning questions about the network itself: how large it is, where it
covers, which stops act as hubs, how routes differ in length and
connectivity, and how scheduled vs. observed service frequencies compare.

## Table of Contents

- [Project Objectives](#project-objectives)
- [Business Questions & Answers](#business-questions--answers)
- [Architecture](#architecture)
- [Data Sources](#data-sources)
- [Repository Structure](#repository-structure)
- [Setup](#setup)
- [Pipeline](#pipeline)
- [Database Schemas](#database-schemas)
- [Analytics & Dashboards](#analytics--dashboards)
- [Design System](#design-system)
- [Key Findings](#key-findings)
- [Data Limitations](#data-limitations)
- [Documentation](#documentation)

## Project Objectives

1. **Ingest** real transport data from the official Egyptian CKAN portal
   (GTFS + GeoJSON) with a reproducible Python pipeline.
2. **Store** it in PostgreSQL + PostGIS with proper schemas, constraints,
   and spatial indexes.
3. **Model** it as a star-schema warehouse (dimensions + facts) so
   analytics run on clean, keyed data — not raw CSVs.
4. **Analyze** distribution of stops, routes, terminals, and frequencies
   with SQL views that encode the business questions.
5. **Visualize** results in two products: an interactive Streamlit
   dashboard and a Power BI report with a consistent design system.
6. **Document** decisions, findings, and limitations honestly — including
   what the data *cannot* tell us.

## Business Questions & Answers

| Question | Where it's answered |
|---|---|
| How big is the network? | KPIs everywhere: 104 routes · 441 stops · 192 trips · 58 terminals |
| Which areas have the least coverage? | `vw_pbi_geographic_coverage` 1 km² grid + Coverage Analysis page; "routes without stops" cells flagged |
| Which routes connect the most areas? | Route Analysis: stops/directions/length per route; `v_route_analysis` |
| Which stops sit in high route-density areas? | `v_network_hubs`, `v_stop_analysis`; Network Hubs page; Top Connected Stops chart |
| How do frequencies differ across routes? | `v_gtfs_frequency` vs `v_observed_frequency_daily`; Service Frequency page |
| Where do routes pass with no recorded stops? | Coverage grid `coverage_category` = "Routes Without Stops" |
| How reliable is observed→GTFS route matching? | `v_frequency_matching_quality`: 86 unique / 16 multiple / 19 no match |
| Where do routes overlap / duplicate service? | `v_route_overlap_pairs` + `v_route_redundancy`; Service Redundancy page: 88/104 routes ≥80% shared stops |

## Architecture

```
Data Sources                Engineering               Storage                     Analytics
─────────────               ────────────              ───────                     ─────────
CKAN portal (transport-     Python ETL                PostgreSQL + PostGIS        SQL analysis
data.org)                   (Pandas/GeoAlchemy2)       ┌─────────────────────┐     Streamlit app
├─ GTFS feed (ZIP)    ──►   src/download_transport.py │ gtfs      raw GTFS  │ ──►  app/ (8 pages)
├─ Stops (GeoJSON)          src/extract.py            │ transport geo data  │     Power BI
├─ Bus Terminals            src/load_gtfs.py          │ analytics cleaned   │     (PBIP project,
├─ Processed Trips           src/load_geojson.py       ├─────────────────────┤      5 pages)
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
├── sql/                  Ordered PostgreSQL scripts (01–20)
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
│   ├── Alexandria_transportation.pbip        project file (open this)
│   ├── Alexandria_transportation.Report/      PBIR report definition (JSON)
│   └── Alexandria_transportation.SemanticModel/  TMDL model definition
└── Alexandria_transportation.pbix            compiled report — regenerate
                                              via Save As from the .pbip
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
6. **Analyze** — `sql/14–20` create `reporting`/`analytics` views consumed by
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
| Service Redundancy | Corridor overlap, shared-stop %, redundancy bands |
| Insights & Findings | Consolidated results: insight map + all findings |

### Power BI — `powerbi/`

The report ships as a **Power BI Project (PBIP)** — plain-text PBIR +
TMDL files that can be diffed, reviewed, and edited directly, plus the
compiled `.pbix` for opening in Power BI Desktop.

Open `Alexandria_transportation.pbip` (or the `.pbix`) in Power BI
Desktop. Five pages:

| Page | Content |
|---|---|
| Executive Summary | 4 KPIs, coverage map, top connected stops & routes, key insights, data limitations |
| Network Overview | KPIs, interactive Azure map, density & coverage breakdowns |
| Route Analysis | Trips/connections/length per route, route comparison |
| Service Frequency | GTFS vs observed headways, trends, match quality, data notes |
| Model Validation | Route-stop, observed-frequency, and GTFS detail tables |

The semantic model includes fact/dimension tables plus `vw_pbi_*`
reporting views (geometry exported as WKT text, since Power BI can't
consume PostGIS types directly). Relationships link the `vw_pbi_*`
and `v_*` tables to shared dimensions so slicers filter visuals on
Route Analysis, Service Frequency, and Model Validation pages.
Known limitation: the geographic-coverage grid views are
pre-aggregated and can't be slicer-filtered (documented in
`docs/FINDINGS.md`).

## Design System

"Alexandria Mobility" tokens applied to the report theme:

| Token | Value | Use |
|---|---|---|
| Primary Navy | `#102A43` | Titles, primary text |
| Secondary Blue | `#176B87` | Accents, hyperlinks |
| Accent Teal | `#22A6A1` | Primary data series |
| Highlight Amber | `#F4B942` | Highlights, warnings-adjacent |
| Success Green | `#24966D` | Positive metrics |
| Background | `#F3F6F9` | Page background |
| Card Surface | `#FFFFFF` | Visual cards |
| Font | Segoe UI (Semibold headings) | All text |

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
   **5–15 Dec 2022**, collected in 45-minute field windows.
3. No **ridership/passenger** data → demand cannot be measured.
4. No **population/district boundaries** → coverage equity can't be
   judged definitively.
5. Observed-frequency `trip_id`s don't share GTFS IDs; route linkage
   is name/origin-destination based and probabilistic.

## Documentation

- `docs/DATA_DICTIONARY.md` — tables, columns, grains, keys
- `docs/FINDINGS.md` — business findings, limitations & model notes
- `POWERBI_AGENT.md` — rules and workflow for Power BI Agentic authoring
- `POWERBI_AUDIT.md` — repository-level Power BI audit
- `powerbi/documentation/POWERBI_AUDIT.md` — detailed PBIP/TMDL audit
- `powerbi/documentation/POWERBI_ARCHITECTURE.md` — report/model architecture
- `powerbi/documentation/MEASURES_DICTIONARY.md` — measure meanings and QA rules
- `powerbi/documentation/DATA_LIMITATIONS.md` — analytical limitations
- `powerbi/design/DESIGN_SYSTEM.md` — visual tokens and component rules
- `powerbi/tests/QA_REPORT.md` — executed and pending QA checks
