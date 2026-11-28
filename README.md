# Oil Data Pipeline

A personal data engineering project: ingest, transform, and analyze oil/maritime data using Python and SQL Server.

**Status:** Phase 2B in progress. `OilAnalytics` database with `stg_crossings` / `tgt_crossings` on XPS; manual loads working via `src/load_crossings.py`.

## Architecture

```mermaid
flowchart LR
    A[Hormuz API] --> B[Python ETL] --> C[SQL Server on XPS] --> D[Analysis]
```

## Documentation

**Reading order:**

1. [project-scope.md](docs/project-scope.md) - What are we building? What's in/out?
2. [architecture.md](docs/architecture.md) - How does it work? System design.
3. [data-sources.md](docs/data-sources.md) - What APIs are we using?
4. [data-dictionary.md](docs/data-dictionary.md) - What do the fields mean?
5. [roadmap.md](docs/roadmap.md) - What's done? What's next?
6. [decisions.md](docs/decisions.md) - Reference as needed (why did we do X?)
7. [backlog.md](docs/backlog.md) - Future stuff, skim if curious
8. [notes.md](docs/notes.md) - Scratchpad

See also: [AGENTS.md](AGENTS.md) for AI assistant instructions.

## Running the pipeline

**Prerequisites:** [ODBC Driver 18 for SQL Server](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)

1. Copy `.env.example` to `.env` and fill in your values:
   ```bash
   cp .env.example .env          # macOS/Linux
   Copy-Item .env.example .env   # Windows PowerShell
   ```
   Required: `DB_SERVER`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`. Optional: `SERVER_LOG` (defaults to `logs/`).

2. Install dependencies:
   ```bash
   pip install pandas requests sqlalchemy pyodbc python-dotenv
   ```

3. Create tables (if needed): run scripts in `sql/tables/`

4. Run the pipeline:
   ```bash
   python src/load_crossings.py
   ```
