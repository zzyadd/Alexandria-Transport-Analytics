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

## Design system

The report uses the Alexandria Mobility palette:

- Navy `#102A43` for primary text and high-priority emphasis
- Blue `#176B87` for routes and structural visuals
- Teal `#22A6A1` for positive/secondary series
- Amber `#F4B942` for warnings and redundancy emphasis
- Light background `#F7FAFC` with white visual surfaces

Keep new visuals aligned to the existing 16:9 canvas, use descriptive titles,
and avoid introducing a color outside the theme unless it encodes a distinct
semantic state.

## Validation checklist

- All report and visual JSON files parse successfully.
- The PBIP report definition and semantic model are committed together.
- Page names match the report navigation and the Streamlit terminology.
- Model Validation is checked after every data refresh.
- Visual filters and drill interactions are tested on a clean report session.
