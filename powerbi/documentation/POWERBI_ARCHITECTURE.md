# Power BI Architecture

## Layers

```text
PostgreSQL/PostGIS
  ├── gtfs / transport raw and cleaned data
  ├── warehouse dimensions and facts
  ├── analytics SQL views
  └── reporting / Power BI views
        ↓
Power BI semantic model (TMDL)
        ↓
PBIR report pages and visuals
        ↓
Power BI Desktop / portfolio delivery
```

## Semantic model conventions

- Dimensions filter facts in one direction.
- Technical keys are for relationships, not end-user visuals.
- Historical observed frequency is kept separate from scheduled GTFS frequency.
- `dim_terminal` is not connected without a validated business key.
- Reporting views must have documented dependencies before they replace
  warehouse facts.

## Current report pages

1. Executive Summary
2. Network Overview
3. Route Analysis
4. Service Frequency
5. Model Validation

## Governance

PBIP/PBIR/TMDL definitions are the source-controlled authoring artifacts.
The PBIX binary is not the preferred collaboration format. Every substantial
change must have a Git checkpoint, a validation result, and a short entry in
the project documentation.
