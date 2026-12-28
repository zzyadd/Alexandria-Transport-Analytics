# Power BI QA report

Generated from repository inspection. Tests requiring Power BI Desktop,
Authoring MCP, or a rendered report are intentionally marked NEEDS REVIEW.

| Area | Test | Status | Evidence/next action |
|---|---|---|---|
| Structure | All report JSON parses | PASS | 55 JSON files parsed |
| Structure | PBIR pages are discoverable | PASS | 5 page definitions found |
| Structure | Visual definitions are discoverable | PASS | 41 visual definitions found |
| Structure | TMDL files are present | PASS | 37 TMDL files found |
| Model | Relationship cardinality | NEEDS REVIEW | Validate with Desktop/MCP |
| Model | Filter direction | PASS* | One-to-one `fact_gtfs_frequency` ↔ `dim_trip` relationship requires BothDirections in Power BI |
| Model | Duplicate view dependencies | NEEDS REVIEW | Map `v_*`, `vw_pbi_*`, and `(2)` objects |
| Model | DAX syntax and filter context | NEEDS REVIEW | Execute representative DAX queries |
| Data | KPI reconciliation with SQL | NEEDS REVIEW | Compare every Executive Summary KPI |
| Data | Dimension key uniqueness | PASS | Routes 104/104, stops 441/441, trips 192/192, agencies 5/5, dates 392/392 |
| Data | Route-stop orphan keys | PASS | 0 orphan route/stop references in PostgreSQL |
| Data | GTFS frequency orphan trip keys | PASS | 0 orphan trip references in PostgreSQL |
| Data | Observed nullable route keys | NEEDS REVIEW | 35 of 121 observed rows have null route keys; preserve as unmatched/unknown |
| Data | Observed date range | PASS | 2022-12-05 through 2022-12-15, 121 rows |
| Report | Slicer scope and sync | NEEDS REVIEW | Test Agency, Route, Date, Stop |
| Report | Reset Filters | NEEDS REVIEW | Verify bookmark/button exists and works |
| Report | Navigation and drill-through | NEEDS REVIEW | Test in rendered Desktop report |
| Report | Visual clipping/blank visuals | NEEDS REVIEW | Capture screenshots after refresh |
| Maps | Coordinate and density interpretation | NEEDS REVIEW | Review Azure Map rendering |
| Arabic | Labels/tooltips/insights | NEEDS REVIEW | Requires rendered Arabic test |
| Safety | Historical limitations visible | PASS | Documented in report and design docs |

## Exit criteria

The report is not final until all NEEDS REVIEW items have an executed result,
an owner, and evidence such as a screenshot, DAX result, or SQL comparison.

`PASS*` means the PBIP definition now satisfies the Power BI loader rule
reported by Desktop; reopen the project to confirm the model loads cleanly.
