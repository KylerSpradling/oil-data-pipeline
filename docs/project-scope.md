# Project scope

## Goal

Practice data engineering on a self-hosted Windows platform. Prioritize ETL, SQL modeling, repeatability, and deployment over dashboards.

## V1 deliverables

| Component | Description |
|-----------|-------------|
| Maritime pipeline | Hormuz crossings, daily runs with `hours=48` |
| Prices pipeline | EIA daily Brent/WTI (not started) |
| SQL storage | Staging + target tables, no raw layer |
| Operations | Scheduled runs, logging, retries, deduplication |

## Deferred

- GDELT, Hormuz.now, IMF PortWatch
- AISStream/WebSockets, streaming/Kafka/Spark
- Vessel cargo inference, complex geospatial
- Prefect, Power BI, full CI/CD

## Scope expansion rule

Before adding a source/tool: document the learning goal it serves, its maintenance cost, and whether it can wait.

## Success criteria

- Source retrieval and SQL loading are reproducible
- Failures are handled visibly
- Duplicate loads are controlled
- Runs on XPS without a developer session
- Daily dataset can be queried
