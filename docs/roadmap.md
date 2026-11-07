# Roadmap and acceptance criteria

**Last reviewed:** 2026-11-07. Checkboxes reflect reported progress, not independent environment scans.

## Phase 1 — Home infrastructure
- [x] Repurpose Dell XPS 9510 as Windows server.
- [x] Install and expose SQL Server through intended private remote access.
- [x] Connect from MacBook and Windows desktop.
- [x] Verify SQL Server remains reachable while Windows is at sign-in screen.

## Phase 2A — Project bootstrap and source discovery (now)
- [x] Initialize/verify Git repository `oil-data-pipeline`, `main` branch, GitHub remote.
- [x] Add Codex handoff docs and original project planning references.
- [x] Add a suitable `.gitignore`; do not commit secrets or extracts.
- [x] Make a sample Python request to the Hormuz API.
- [x] Document actual response schema, grain, nulls, timestamps, units, potential keys and API behavior. (First pass: `data-sources.md`, `data-dictionary.md`; some units/meanings still inferred.)
- [ ] Decide first *prototype* endpoint, keeping eventual V1 event-level needs in view. (Leaning `/api/crossings`.)
- [ ] Load an append-only pull log for several days to measure late arrivals and record changes. See `next-steps.md`.

## Phase 2B — First reproducible API → SQL prototype
- [ ] Choose database name and minimal SQL schema based on inspected data.
- [ ] Create one SQL destination table with justified columns and uniqueness strategy.
- [ ] Create manually run Python extraction/load script; pass config securely.
- [ ] Validate source and SQL counts/values, rerun behavior, and duplicate prevention.
- [ ] Record commands to reproduce from a clean checkout.

## Phase 2C — Finish V1 ingestion logic
- [ ] Add reliable maritime historical/incremental ingest.
- [ ] Add EIA Brent/WTI ingestion.
- [ ] Build raw/normalized model and one daily analytical view/dataset.
- [ ] Add focused tests, source and database validations.

## Phase 3 — XPS deployment and automation
- [ ] Deploy via controlled Git pull onto XPS.
- [ ] Configure unattended Python environment and Windows Task Scheduler.
- [ ] Add retry logic, structured logs, run outcomes, and safe recovery.
- [ ] Consider CI/CD *after* the deployment workflow is understood and stable.

## Phase 4 — Reliability and monitoring
- [ ] Improve alerts, reconciliation, error visibility and data quality.
- [ ] Document runbook, backup/restore and operational checks.

## Phase 5 — Analysis (later)
- [ ] Explore reports or free dashboards only after a reliable daily dataset exists.

## Definition of the very next win
Run a single Python command on a development machine, obtain a verified Hormuz API response, and document its actual structure. No database creation required yet.
