# Oil Data Pipeline

A personal data engineering project: ingest, transform, and analyze oil/maritime data using Python and SQL Server.

**Status:** Phase 2B in progress. `OilAnalytics` database with `stg_crossings` / `tgt_crossings` on XPS; manual loads working via `src/load_crossings.py`.

## Architecture

```mermaid
flowchart LR
    A[Hormuz API] --> B[Python ETL] --> C[SQL Server on XPS] --> D[Analysis]
```

## Documentation

| Doc | Purpose |
|-----|---------|
| [AGENTS.md](AGENTS.md) | AI assistant instructions |
| [docs/architecture.md](docs/architecture.md) | Infrastructure and schema |
| [docs/roadmap.md](docs/roadmap.md) | Progress and phases |
| [docs/project-scope.md](docs/project-scope.md) | V1 scope and boundaries |
| [docs/data-sources.md](docs/data-sources.md) | API endpoints and behavior |
| [docs/data-dictionary.md](docs/data-dictionary.md) | Field definitions |
| [docs/decisions.md](docs/decisions.md) | Decision log |

## Running the pipeline

```bash
# 1. Create .env with DB_SERVER, DB_NAME, DB_USER, DB_PASSWORD
# 2. Install: pip install pandas requests sqlalchemy pyodbc python-dotenv
# 3. Create tables if needed: sql/tables/create_*.sql
# 4. Run:
python src/load_crossings.py
```
