# Measures dictionary

Measures below are the existing model measures identified during the audit.
Their numeric results still require DAX-to-SQL reconciliation in Power BI
Desktop or the Authoring MCP before they can be marked fully validated.

## Network and route measures

| Measure | Intended meaning | Unit |
|---|---|---|
| Routes Analyzed | Number of routes in the current filter context | count |
| GTFS Trips | Number of GTFS trips in context | count |
| Route-Stop Links | Distinct route-stop connections | count |
| Avg Stops per Route | Average distinct stops per route | stops |
| Avg Route Length (km) | Average route shape length | km |
| Routes per Stop | Average/count of routes serving stops, depending on context | routes |
| Stop Connections | Route-stop connection count | count |

## Frequency measures

| Measure | Intended meaning | Unit |
|---|---|---|
| GTFS Records | Scheduled frequency records | records |
| GTFS Avg Headway (min) | Mean scheduled headway | minutes |
| Min GTFS Headway (min) | Minimum scheduled headway | minutes |
| Max GTFS Headway (min) | Maximum scheduled headway | minutes |
| Observed Records | Historical observed frequency records | records |
| Observed Avg Headway (min) | Mean observed headway | minutes |
| Observation Days | Distinct observed dates | days |
| Daily Observed Headway (min) | Observed headway aggregated by date | minutes |

## Validation requirements

- Measures must have a description and a display folder.
- Headway values must be formatted in minutes and never described as passenger
  waiting time.
- Ranking measures must be tested under Agency, Route Type, Route, and Date
  filter contexts.
- Every KPI used in Executive Summary must reconcile with an equivalent SQL
  query or be marked NEEDS REVIEW.
