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
| Model | Filter direction | NEEDS REVIEW | Bidirectional frequency relationship requires review |
| Model | Duplicate view dependencies | NEEDS REVIEW | Map `v_*`, `vw_pbi_*`, and `(2)` objects |
| Model | DAX syntax and filter context | NEEDS REVIEW | Execute representative DAX queries |
| Data | KPI reconciliation with SQL | NEEDS REVIEW | Compare every Executive Summary KPI |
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
