# Backlog

Future ideas and deferred work. Not active scope.

## Vision

A self-hosted, multi-source oil and maritime intelligence data platform centered on the Strait of Hormuz. Combine vessel traffic, estimated oil flows, oil prices, geopolitical news, and reference shipping indicators.

## Future data sources

| Source | What it would add | Notes |
|--------|-------------------|-------|
| [Hormuz.now](https://hormuz.now/data) | Independent vessel/traffic summaries, waiting vessels | Good for reconciliation against Ship Monitor |
| [GDELT DOC API](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/) | Iran/Hormuz maritime articles, news intensity | Geopolitical signal |
| [AISStream](https://aisstream.io/) | WebSocket position messages | Streaming, self-derived crossings |
| [IMF PortWatch](https://portwatch.imf.org/) | Historical chokepoint context, baselines | Check licensing |

Validate terms, request limits, and response formats before integrating any of these.

## Future pipeline phases

These build on V1 in order:

**A. Second maritime source & reconciliation**
Add Hormuz.now, preserve separate provider definitions, compare daily counts, report disagreements.

**B. Geopolitical reporting pipeline**
GDELT article ingestion, deduplication, tagging, daily news intensity. Keep unverified reporting separate from corroborated events.

**C. Streaming AIS ingestion**
AISStream WebSocket messages, checkpoints, loss detection, buffering, optional geofenced crossing logic.

**D. Historical reference and analytics**
PortWatch integration, baselines, lead/lag correlations, price reactions vs shipping activity.

## Cargo estimation notes

- DWT (deadweight tonnage) = carrying capacity by weight, includes non-cargo weight
- DWT is NOT actual barrels onboard
- Public AIS generally doesn't provide verified cargo loads
- Useful future fields: `EstimatedCargoBarrels`, `CargoEstimateSource`, `EstimateMethod`
- Custom draft-based cargo calculations and Iranian-origin attribution are not planned

## Engineering enhancements

**Reliability / DevOps**
- Prefect orchestration
- CI with GitHub Actions (automated tests on push). Manual-trigger deploy is already in progress; see roadmap Phase 3
- Alerting and monitoring dashboards
- Recovery drills and backfill tooling
- Automated backups and restore tests
- Email alerts for pipeline failures/logging
- ETL run log table (track each run: start time, end time, rows processed, status)
- Validation table (data quality checks, row counts, anomaly flags)

**Analytics / Platform**
- Power BI maritime and market dashboard
- Streamlit/Dash self-hosted dashboard (lightweight Python alternative to Power BI)
- Geospatial ship tracks
- Price-lag and event-study analysis
- Historical baselines and coverage scoring
- Optional custom website

Only pursue these after V1 pipelines run reliably.

## Docs restructure (when needed)

When adding a 3rd+ data source, consider splitting `data-sources.md` and `data-dictionary.md` into per-source files:
- `sources/hormuz.md` (API endpoints + field dictionary)
- `sources/eia.md` (API endpoints + field dictionary)
- etc.

Keep it flat until the current files get unwieldy.

## Scope control rules

1. Build V1 first: two batch sources, MSSQL, one daily view, scheduled execution
2. Add one source at a time: each gets its own extraction, tests, run history
3. Keep provider provenance: never merge conflicting counts without labeling the source
4. Treat analytics as downstream: explore relationships without asserting causality
5. New ideas go here, not in active docs
