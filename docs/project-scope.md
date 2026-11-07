# Project scope and boundaries

**Snapshot:** 2026-11-07. This document synthesizes prior planning and the previously discussed V1 guide.

## Primary goal
Practice real data engineering on a self-hosted, Windows-based platform. Prioritize extract/transform/load, SQL modeling, repeatability, error handling, and deployment habits over polished dashboards.

## V1 deliverables (planned, not complete)
1. **Maritime pipeline:** Hormuz Ship Monitor recent crossings / estimated flows. The original guide identifies `GET /api/crossings?hours=24` as a main endpoint; initial steady-state cadence was tentatively 30 minutes *after validation*, not a setting to activate immediately.
2. **Market prices pipeline:** US EIA daily Brent (`RBRTE`) and WTI (`RWTC`) spot-price series. Confirm the current supported EIA API endpoint/authentication before implementing.
3. **SQL Server storage:** keep raw source information and normalized/queryable records; develop a limited daily analytical view/dataset that joins or compares relevant metrics across sources.
4. **Operational baseline:** scheduled runs, logging, retries, safe reruns/deduplication, and basic quality checks.

## First milestone (smaller than V1)
Explore one maritime endpoint, then manually run a small Python-to-SQL Server load and verify source-versus-destination records. Database and table design follow source profiling.

## Deferred beyond V1
GDELT event monitoring; Hormuz.now and IMF PortWatch additions; AISStream/WebSockets; custom vessel cargo inference; complex geospatial analyses; streaming/Kafka/Spark; Prefect and other orchestration frameworks; Power BI or other dashboards; full GitHub Actions / automated CI/CD. These remain possible future extensions, not commitments.

## Scope expansion rule
Before adding a source/tool, document what concrete learning goal or V1 requirement it serves, its maintenance cost, and whether it can wait until the existing two pipelines are working.

## Success criteria
By the end of V1, source retrieval and SQL loading are reproducible, bad input or network failures are handled visibly, duplicate loads are controlled, operations can run on the XPS without a developer session, and a simple historical daily dataset can be queried.
