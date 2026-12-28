# Power BI Audit — Alexandria Public Transportation Analytics

Generated from the PBIP/PBIR/TMDL files in this repository. This is a
read-only audit; it does not claim that Power BI Desktop rendering or DAX
execution was tested unless explicitly marked below.

## Executive summary

The repository contains a valid PBIP/PBIR report with five pages and a
substantial semantic model. The report is structurally editable and suitable
for an Agentic workflow. It is not yet ready to be called a final bilingual,
fully tested deliverable because several model and interaction checks require
Power BI Desktop or the Power BI Authoring MCP.

## What already exists

- PBIP report: `powerbi/Alexandria_transportation.pbip`.
- PBIR report definition with five pages:
  - Executive Summary
  - Network Overview
  - Route Analysis
  - Service Frequency
  - Model Validation
- Semantic model in TMDL with dimensions, facts, reporting views, measures,
  and Power Query expressions.
- 41 report visuals across the five pages.
- Existing theme JSON and Alexandria Mobility color tokens.
- PostgreSQL/PostGIS source expressions targeting `alexandria_transport`.
- Git repository and existing Power BI documentation/workflow files.

## Structural validation — executed

| Check | Result |
|---|---:|
| Power BI JSON files parsed | 55 |
| Invalid JSON files | 0 |
| PBIR pages | 5 |
| PBIR visuals | 41 |
| TMDL files | 37 |
| Relationship declarations | 25 |
| Measures found by TMDL scan | 23 |

Result: **PASS for JSON structure**. This does not prove that every visual
renders or that every DAX measure returns the correct value.

## Page inventory

| Page | Visuals | Current content |
|---|---:|---|
| Executive Summary | 8 | 4 cards, 2 bar charts, textbox, Azure Map |
| Network Overview | 8 | Azure Map, 4 cards, 3 column charts |
| Route Analysis | 8 | 4 cards, 3 bar charts, slicer |
| Service Frequency | 12 | 6 cards, 2 slicers, line/column charts, textbox |
| Model Validation | 5 | 3 tables and 2 slicers |

## Findings — model risks

### High priority

1. **Multiple model layers are present.** The model contains warehouse facts,
   reporting views, `v_*` analytical views, `vw_pbi_*` views, and Power BI
   generated LocalDateTable objects. This can create competing filter paths and
   makes it unclear which layer is authoritative for each page.
2. **A bidirectional relationship exists** between
   `fact_gtfs_frequency.trip_key` and `dim_trip.trip_key`. The master design
   requires single-direction filtering unless there is a documented reason.
   This must be tested for ambiguity before changing it.
3. **Power Query error tables/groups exist** for multiple model tables, including
   `dim_stop`, `dim_terminal`, `fact_observed_frequency`, and
   `fact_route_shape`. They may be legitimate diagnostics, but they should be
   either documented and hidden or removed after confirming no refresh errors.

### Medium priority

4. **Auto-detected LocalDateTable relationships are present** in addition to
   the explicit `dim_date` relationships. The date strategy should be
   standardized and redundant auto date/time tables should be hidden or
   disabled after validating all visuals.
5. **Duplicate reporting/view objects exist**, including names with `(2)` and
   multiple `vw_pbi_*`/`v_*` variants. Dependencies should be mapped before any
   cleanup.
6. **The model culture is only `en-US`.** A real Arabic report experience
   requires translations and tested Arabic rendering; changing the culture
   alone is not sufficient.

## Findings — report/UI risks

- Visual subtitles were previously exposing technical field names; the theme
  now suppresses generic subtitles, but every visual still needs a business
  title review in Power BI Desktop.
- Slicers have been converted to compact/dropdown styles in the PBIR files,
  but cross-page synchronization and filter scope still require an interactive
  Desktop/MCP test.
- There is no evidence in the files of a completed Reset Filters bookmark,
  drill-through workflow, or verified synced slicers.
- Map correctness and density interpretation require visual review. A grid
  without a stop must not be presented as proof of no transportation service.
- The screenshots supplied during the project showed large whitespace and
  crowded maps; layout tuning should be validated from a rendered report, not
  inferred only from JSON positions.

## Data and business limitations to preserve

- Historical data, not live operations.
- Observed frequency contains 121 records from December 5–15, 2022.
- Matching counts are 86 unique candidates, 16 multiple, and 19 unmatched;
  unique candidates are not confirmed route matches.
- Coverage cells are 1 km × 1 km data-bounds cells, not official boundaries.
- Empty cells do not prove that service is absent or that an area is
  underserved.
- No passenger counts, population, or demand data are available.

## Missing or unverified work

- Power BI Desktop/MCP model audit and DAX execution.
- SQL-to-DAX KPI reconciliation report.
- Relationship cardinality and filter-direction verification.
- Full English/Arabic report experience with translated labels, legends,
  tooltips, and insights.
- Verified navigation, reset filters, drill-through, synced slicers, and
  cross-highlighting.
- Rendered screenshots and visual clipping review.
- Final QA report with PASS/FAIL/NEEDS REVIEW status per test.
- Preservation/approval decision for the existing PBIX deletion shown in the
  working tree.

## Environment readiness

| Capability | Status |
|---|---|
| PBIP/PBIR source files | Ready |
| Git source control | Ready |
| Node.js | Available |
| VS Code/Copilot shim | Available |
| npm CLI | Not available on current PATH |
| Power BI Desktop bridge | Not detected from this session |
| Power BI Authoring MCP | Not registered in this session |
| PostgreSQL reference connection | Available from the project environment |

Overall readiness: **Partially ready**. File-level report authoring and
validation can continue. Desktop-hosted visual verification and semantic
model authoring require the Power BI Agentic plugin/MCP to be installed and
connected in the Windows agent environment.

## Exact next executable action

Create a Git checkpoint, then connect the Windows Power BI Agentic/MCP host to
the PBIP project and run a read-only semantic-model audit. The first approved
model decision should be to map dependencies and decide whether the report
should use warehouse facts, reporting views, or a deliberate composite layer;
do not delete duplicate objects until that map is complete.
