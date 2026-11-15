# Roadmap and acceptance criteria

**Last reviewed:** 2026-11-14. Checkboxes reflect reported progress, not independent environment scans.

## Phase 1 — Home infrastructure
- [x] Repurpose Dell XPS 9510 as Windows server.
- [x] Install and expose SQL Server through intended private remote access.
- [x] Connect from MacBook and Windows desktop.
- [x] Verify SQL Server remains reachable while Windows is at sign-in screen.

## Phase 2A — Project bootstrap and source discovery
- [x] Initialize/verify Git repository `oil-data-pipeline`, `main` branch, GitHub remote.
- [x] Add Codex handoff docs and original project planning references.
- [x] Add a suitable `.gitignore`; do not commit secrets or extracts.
- [x] Make a sample Python request to the Hormuz API.
- [x] Document actual response schema, grain, nulls, timestamps, units, potential keys and API behavior. (First pass: `data-sources.md`, `data-dictionary.md`; some units/meanings still inferred.)
- [x] Decide first *prototype* endpoint, keeping eventual V1 event-level needs in view. (`/api/crossings`.)
- ~~Load an append-only pull log for several days to measure late arrivals and record changes.~~ Superseded 2026-11-09: went straight to stg + tgt (see `decisions.md`).

## Phase 2B — First reproducible API → SQL prototype (now)
- [x] Choose database name and minimal SQL schema based on inspected data. (`OilAnalytics`, `dbo.stg_crossings` / `dbo.tgt_crossings`.)
- [x] Create one SQL destination table with justified columns and uniqueness strategy. (`tgt_crossings`, dedupe on `crossing_id`.)
- [x] Create manually run Python extraction/load script; pass config securely. (`src/load_crossings.py`, `.env`.)
- [x] Validate source and SQL counts/values and rerun behavior.
- [ ] Validate duplicate prevention.
- [ ] Record commands to reproduce from a clean checkout.

## Phase 2C — Finish V1 ingestion logic
- [ ] Add reliable maritime historical/incremental ingest.
- [ ] Add EIA Brent/WTI ingestion.
- [ ] Build normalized model and one daily analytical view/dataset.
- [ ] Add focused tests, source and database validations.

## Phase 3 — XPS deployment and automation
- [x] Set up a venv + `requirements.txt` (exploration currently runs under Anaconda).
- [ ] Deploy via controlled Git pull onto XPS.
- [ ] Configure unattended Python environment and Windows Task Scheduler.
- [ ] Add retry logic, structured logs, run outcomes, and safe recovery.
- [ ] Consider CI/CD *after* the deployment workflow is understood and stable.

**Planned deployment (manual first):** GitHub is the source of truth; develop on Mac/desktop; clone the repo onto the XPS; deploy with `git pull --ff-only origin main` when ready. Add the task scheduler only after the manual ETL works.

**Future CI/CD (deferred):** GitHub Actions to test and deploy to the XPS.
1. Develop on feature branches; open a PR into `main`.
2. GitHub Actions runs tests and validation checks.
3. After merge, an approved deployment workflow updates the code on the XPS.
4. Windows Task Scheduler runs the deployed scripts; logs and run results are retained.

Because the XPS is a private home server, evaluate a self-hosted runner or another secure deployment mechanism. Do not expose SQL Server or remote management ports publicly.

## Phase 4 — Reliability and monitoring
- [ ] Improve alerts, reconciliation, error visibility and data quality.
- [ ] Document runbook, backup/restore and operational checks.

## Phase 5 — Analysis (later)
- [ ] Explore reports or free dashboards only after a reliable daily dataset exists.

## Definition of the very next win
Run a single Python command on a development machine, obtain a verified Hormuz API response, and document its actual structure. No database creation required yet.
