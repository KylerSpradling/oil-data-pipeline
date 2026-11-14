# Codex instructions — oil-data-pipeline

## Read first
Before making architectural changes or proposing a next milestone, read `README.md`, `docs/project-scope.md`, `docs/architecture.md`, `docs/decisions.md`, and `docs/roadmap.md`. Treat the V1 scope as a boundary; distinguish the **initial prototype** from the **complete V1 deliverable**.

## Mission
Build an educational, production-style personal ETL system for oil and maritime data on an existing on-premises Windows/SQL Server machine. The primary objective is data-engineering practice; dashboards are secondary. Initial coverage is Strait of Hormuz vessel crossings and estimated flows plus EIA daily Brent/WTI spot prices. Future oil/energy sources are possible, but not in V1.

## Current state (2026-11-14)
- Dell XPS 15 9510 running Windows 11 is the home server; SQL Server is installed and remotely reachable.
- MacBook and Windows desktop are development workstations. Remote SQL access has been tested, including while the XPS is sitting at its Windows sign-in screen.
- Hormuz `/api/crossings` has been explored and profiled (`docs/data-sources.md`, `docs/data-dictionary.md`).
- Database `OilAnalytics` exists with `dbo.stg_crossings` and `dbo.tgt_crossings` (DDL in `sql/tables/`).
- `src/load_crossings.py` is a manually run prototype: fetch → transform → truncate/reload staging → insert new `crossing_id`s into target. No scheduler, retries, or validation yet. EIA pipeline not started. Nothing is deployed to the XPS.
- Git repo `oil-data-pipeline` on `main` with a GitHub remote.

## Working style
1. Give small, sequenced steps with clear reasons and acceptance criteria. Avoid overwhelming the developer with a full platform build at once.
2. Explore and profile actual API response fields before choosing table definitions, primary keys, or incremental-loading semantics.
3. Work toward one simple manually run API → Python → SQL Server prototype first; only then expand and add automation.
4. Be explicit about what is verified vs proposed. Do not assert that databases, directories, schema, scheduled tasks, or deployment credentials already exist.
5. Prefer Python, T-SQL, SQL Server and Git/GitHub. Support development on macOS and Windows; eventual ETL execution on Windows XPS.
6. Write readable, testable code with environment-based config; no hardcoded secrets, access tokens, connection strings containing passwords, or private server addresses in committed files.
7. Make reruns safe: investigate source identity, backfills, updates, paging, revised records, and duplicate handling before choosing upsert vs append.
8. Include lightweight validation, failure reporting and operational notes as maturity increases.
9. Do not build CI/CD, dashboards, orchestration frameworks, streaming, geospatial cargo models, or complex abstractions in the initial prototype.
10. Record significant new decisions in `docs/decisions.md` and update the status checklist in `docs/roadmap.md`.

## Scope guardrail
The **V1 target** is two sources/pipelines (Hormuz Ship Monitor + EIA), raw and normalized SQL Server storage, scheduling, logs, retries, deduplication, and one daily analytical dataset/view. These are *targets*, not existing functionality. CI/CD is deliberately later. Refer to `docs/project-scope.md`.

## Immediate task
Explore the Hormuz API using a short Python script, inspect a manageable sample and source metadata, then decide on the first landing table and build a manual SQL load. Starting with a daily crossing endpoint may be a helpful exploration exercise, but the original V1 specification uses the recent crossings feed; do not silently replace one with the other.
