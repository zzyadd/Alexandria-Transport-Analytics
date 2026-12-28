# Power BI Audit

Generated: 2026-12-28 02:30:46 +02:00

## Summary

| Check | Result |
|---|---:|
| JSON files | 55 |
| Invalid JSON files | 0 |
| PBIR pages | 5 |
| PBIR visuals | 41 |
| TMDL files | 37 |
| Relationships declared | 25 |
| Measures found | 23 |

## Pages and visuals

| Page | Visual count | Visual types |
|---|---:|---|
| Route Analysis | 8 | cardVisual: 4, slicer: 1, barChart: 3 |
| Service Frequency | 12 | slicer: 2, cardVisual: 6, lineChart: 1, clusteredColumnChart: 2, textbox: 1 |
| Model Validation | 5 | tableEx: 3, slicer: 2 |
| Executive Summary | 8 | cardVisual: 4, clusteredBarChart: 2, textbox: 1, azureMap: 1 |
| Network Overview | 8 | azureMap: 1, cardVisual: 4, clusteredColumnChart: 3 |

## Validation

PASS: All Power BI JSON files parse successfully.

## Manual checks still required

- Validate relationship cardinality and filter direction in Power BI Desktop or Authoring MCP.
- Compare KPI measures to SQL reference queries.
- Test slicer and cross-filter interactions on every page.
- Review Arabic/English rendering and capture screenshots.
- Confirm no visual is clipped or empty after refresh.
