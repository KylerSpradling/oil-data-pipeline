# Oil Data Pipeline

A personal, on-premises data engineering project to learn how to design, ingest, validate, store, operate, and eventually analyze oil/maritime datasets using Python and Microsoft SQL Server.

**Status:** Phase 1 infrastructure complete; Phase 2 first ETL prototype underway (as of 2026-11-14). `OilAnalytics` database with `stg_crossings` and `tgt_crossings` exists on the XPS; `src/load_crossings.py` loads Hormuz crossings when run manually. Not yet scheduled or validated.

## Architecture at a glance
Public maritime / EIA API → Python ETL (developed on MacBook or Windows desktop; eventually runs on XPS) → Microsoft SQL Server on Dell XPS 9510 → future analysis/visualization.

## Start here
- [`AGENTS.md`](AGENTS.md): instructions for VS Code Codex.
- [`docs/project-scope.md`](docs/project-scope.md): V1 scope and exclusions.
- [`docs/architecture.md`](docs/architecture.md): actual setup vs proposed design.
- [`docs/data-sources.md`](docs/data-sources.md): candidate source endpoints, exploration questions and observed API behavior.
- [`docs/data-dictionary.md`](docs/data-dictionary.md): field definitions (documented vs inferred).
- [`docs/decisions.md`](docs/decisions.md): decision log and unresolved design choices.
- [`docs/roadmap.md`](docs/roadmap.md): current state, what's done, and what's next.
- [`docs/reference/`](docs/reference/): original planning guides.


## Running the crossings pipeline (manual)
1. Create a `.env` in the repo root with `DB_SERVER`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` (see `docs/architecture.md`; never commit it).
2. Install dependencies: `pandas`, `requests`, `sqlalchemy`, `pyodbc`, `python-dotenv`, plus ODBC Driver 18 for SQL Server.
3. If the tables don't exist yet, run `sql/tables/create_stg_crossings.sql` and `sql/tables/create_tgt_crossings.sql`.
4. From the repo root: `python src/load_crossings.py`.
