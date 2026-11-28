# Oil Data Pipeline

A personal data engineering project: a production-style ETL pipeline that ingests Strait of Hormuz vessel crossings (and, next, EIA Brent/WTI oil prices) into SQL Server on a self-hosted Windows machine.

The main goal is **data engineering practice**: repeatable loads, deduplication, scheduling, logging and deployment. Dashboards come later.

**Status:** Hormuz crossings pipeline runs daily on the XPS server via Windows Task Scheduler. Next: one-click deployment and the EIA prices pipeline. See [roadmap.md](docs/roadmap.md).

```mermaid
flowchart LR
    A[Hormuz API] --> B[Python ETL] --> C[(SQL Server<br/>on XPS)] --> D[Analysis]
```

**Stack:** Python (pandas, requests, SQLAlchemy, pyodbc) · SQL Server / T-SQL · Windows Task Scheduler · conda · Tailscale · Git/GitHub

## Documentation

| Doc | Answers |
|---|---|
| [project-scope.md](docs/project-scope.md) | What is being built, and what's out of scope? |
| [architecture.md](docs/architecture.md) | How does the system work? |
| [data-sources.md](docs/data-sources.md) | Which APIs, and how do they behave? |
| [data-dictionary.md](docs/data-dictionary.md) | What does each field mean, and how is it transformed? |
| [decisions.md](docs/decisions.md) | Why was it built this way? |
| [roadmap.md](docs/roadmap.md) | What's done, and what's next? |
| [deployment-guide.md](docs/deployment-guide.md) | How does code get to the server? |
| [backlog.md](docs/backlog.md) | Ideas for after V1 |
| [notes.md](docs/notes.md) | Scratchpad: open experiments and loose ideas |

[AGENTS.md](AGENTS.md) holds instructions for AI assistants. They are set up as a tutor, guiding rather than writing the code.

## Running the pipeline

**Prerequisites:**
- [ODBC Driver 18 for SQL Server](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)
- [Miniconda](https://docs.conda.io/en/latest/miniconda.html) (or another conda distribution)
- A SQL Server database with the tables in [`sql/tables/`](sql/tables/)

**Steps:**

1. Create the environment:
   ```bash
   conda env create -f environment.yml
   conda activate oil-data-pipeline
   ```

2. Copy `.env.example` to `.env` and fill in your values:
   ```bash
   cp .env.example .env          # macOS/Linux
   Copy-Item .env.example .env   # Windows PowerShell
   ```
   Required: `DB_SERVER`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`. Optional: `SERVER_LOG` (log folder; defaults to `logs/` in the repo).

3. Run it:
   ```bash
   python src/load_crossings.py
   ```

**macOS note:** ODBC Driver 18 may need `DYLD_LIBRARY_PATH=/opt/homebrew/opt/openssl@3/lib` to find OpenSSL.

On the XPS, the scheduled task runs [`run_crossings.bat`](run_crossings.bat), which activates the conda environment and runs the same script.

## Data attribution

Vessel crossing data from [Hormuz Ship Monitor](https://hormuz.data-tracking.net), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
