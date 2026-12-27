# Power BI report guide

The Power BI deliverable is maintained as a PBIP project so that the report,
semantic model, theme, and visual definitions remain reviewable in Git.

## Open and refresh

Open `powerbi/Alexandria_transportation.pbip` in Power BI Desktop. Before
refreshing, make sure the PostgreSQL connection points to the same
`alexandria_transport` database used by Streamlit. Refresh the model first,
then review the five report pages in this order:

1. Executive Summary
2. Network Overview
3. Route Analysis
4. Service Frequency
5. Model Validation

## Design system (adopted)

The report uses the Alexandria Mobility palette agreed for this iteration:

- Navy `#102A43` for primary text and high-priority emphasis
- Blue `#176B87` for routes and structural visuals
- Teal `#22A6A1` for positive/secondary series
- Amber `#F4B942` for warnings and redundancy emphasis
- Light background `#F7FAFC` with white visual surfaces

Typography is Segoe UI (or the closest available Power BI fallback). English
is left-to-right; Arabic pages should use a tested Arabic-capable fallback such
as Segoe UI/Arial, with charts and maps kept LTR where the visual itself has a
geographic or numeric axis.

## Product requirements

The report is an analytical product, not a collection of charts. Every page
must make the planning question clear, expose its filters, and finish with an
interpretation or limitation note.

- **Executive Summary:** four KPIs, coverage map, connected stops, leading
  routes, three findings, and limitations. This is the default landing page.
- **Network Overview:** network size, connections, directions, Azure Map,
  density, geographic coverage, and route-stop proximity.
- **Route Analysis:** route/trip KPIs, average stops and length, route
  comparisons, top stops, and Agency/Route Type filters.
- **Service Frequency:** separate GTFS and Observed sections, date/route/match
  filters, trend charts, comparison charts, and a visible warning that the
  observed sample has 121 historical records from December 2022.
- **Model Validation:** data quality and relationship checks.

Required interactions are Agency, Route, Date, Stop, cross-filtering from
charts, page navigation, and a reset-filters action. These interactions must
be verified in Power BI Desktop because reporting views are not all connected
to the same warehouse dimensions.

Keep new visuals aligned to the existing 16:9 canvas, use descriptive titles,
and avoid introducing a color outside the theme unless it encodes a distinct
semantic state.

## Validation checklist

- All report and visual JSON files parse successfully.
- The PBIP report definition and semantic model are committed together.
- Page names match the report navigation and the Streamlit terminology.
- Model Validation is checked after every data refresh.
- Visual filters and drill interactions are tested on a clean report session.
