# Architecture and infrastructure

## Verified/current (from project conversations)
- Home server: Dell XPS 15 9510, Windows 11, ~32 GB RAM, 512 GB drive with roughly 200 GB free (approximate, not measured); the laptop's built-in display is unusable but it operates with an external display.
- Microsoft SQL Server is installed on the XPS and accessible remotely from both the MacBook and Windows desktop.
- A remote connection to TCP port 1433 was successfully tested using the XPS's Tailscale IPv4 address; Mac VS Code can connect to SQL Server.
- SQL Server connectivity while Windows is at its sign-in screen was tested. This verifies SQL connectivity; it does **not** by itself prove future scheduled Python jobs will run unattended.
- Workstations handle development. XPS is intended for database hosting and eventual scheduled pipeline execution.

## Connectivity nuance
A hostname-based Mac `nc` check to `xps-server:1433` timed out, while `nc -4` using the server's Tailscale IPv4 address succeeded. Prefer testing DNS/IPv4 resolution and Tailscale state before claiming SQL is offline. Do not commit the actual private address or credentials.

## Planned logical flow
```mermaid
flowchart TB
    A[Hormuz API + EIA API] --> B[Python ETL<br/>manual initially; later runs on XPS]
    B --> C[Microsoft SQL Server on XPS<br/>staging → normalized / analytical data<br/>no raw layer, by decision]
    C --> D[one daily analytical dataset]
    D --> E[optional dashboards, later]
```

## Database design — confirmed 2026-11-09
Database name: `OilAnalytics` on XPS SQL Server.

### Data flow

```mermaid
flowchart TB
    A["API (hormuz.data-tracking.net)"] --> B["Python ETL<br/>(fetch + transform)"]
    B --> C["stg_crossings<br/>(staging table)"]
    C --> D["tgt_crossings<br/>(target table)"]

    C -.- C1["← Truncate & reload each run"]
    D -.- D1["← Append new records only<br/>(dedupe by crossing_id)"]
```

### Schema

```mermaid
erDiagram
    stg_crossings {
        bigint crossing_id "natural key"
        varchar ais_mmsi
        bigint mmsi
        varchar ship_name
        varchar ship_category
        bigint ship_type
        varchar country
        float length_meters
        float dwt
        datetime2 detected_at_utc
        varchar direction
        varchar first_seen_zone
        varchar last_seen_zone
        varchar transit_path
        varchar destination
        float gap_hours
        datetime2 load_date "auto-populated"
    }
    tgt_crossings {
        bigint crossing_id "natural key"
        varchar ais_mmsi
        bigint mmsi
        varchar ship_name
        varchar ship_category
        bigint ship_type
        varchar country
        float length_meters
        float dwt
        datetime2 detected_at_utc
        varchar direction
        varchar first_seen_zone
        varchar last_seen_zone
        varchar transit_path
        varchar destination
        float gap_hours
        datetime2 load_date "auto-populated"
    }
    stg_crossings ||--o{ tgt_crossings : "dedupe insert"
```

### Staging table (`stg_crossings`)

- **Pattern**: Truncate and reload each run
- **Method**: Uses `TRUNCATE TABLE` + `INSERT` (not `if_exists="replace"`) to preserve table schema with `load_date` default
- **Purpose**: Holds the most recent API pull (`hours=48`), transformed
- **load_date column**: Included for verification that loads are running correctly
- **Transformations applied in Python before loading**:
  - Convert `detected_at` to UTC datetime, rename to `detected_at_utc`
  - Rename `flag` → `country`, `length` → `length_meters`
  - Keep only the columns in `COLS_TO_KEEP` (matches the staging DDL); any new API fields are dropped
  - Format `first_seen_zone`: replace underscores with spaces, title case
  - Format `last_seen_zone`: replace underscores with spaces, title case
  - Format `transit_path`: title case
  - `destination`: `'0'` and `'CLASS B'` → NULL

### Target table (`tgt_crossings`)

- **Pattern**: Append-only with deduplication
- **Purpose**: Historical record of all crossings
- **Deduplication**: Uses `crossing_id` as the natural key
- **Insert logic**: Only inserts records where `crossing_id` does not already exist
- **load_date column**: Included for auditing when records were loaded

### Why transform in Python before loading?

- Transformations are lightweight (renames, formatting)
- Python handles transforms before staging load
- SQL Server handles deduplication during target load
- Limited free disk (~200 GB free on the 512 GB XPS drive) favors storing transformed data only, not raw staging + views

See `decisions.md` for full decision log and schema details in `sql/tables/`.

### Pipeline execution

The pipeline is currently run manually via `python src/load_crossings.py` (no scheduler yet):

1. **Fetch**: GET `/api/crossings?hours=48` from API
2. **Transform**: Apply column renames and formatting
3. **Load Staging**: Truncate and reload `stg_crossings` (load_date auto-populated)
4. **Validate Staging** Confirm row count matches fetched records from API
5. **Load Target**: Insert new records to `tgt_crossings` (where `crossing_id` not exists)
6. **Reconcile Target**: Verify existing + inserted = staged distinct crossings

### Configuration

Database credentials stored in `.env`:

```
DB_SERVER=<server-host>,1433
DB_NAME=OilAnalytics
DB_USER=<sql-login>
DB_PASSWORD=<password>
```

### Dependencies

- Python packages: `pandas`, `requests`, `sqlalchemy`, `pyodbc`, `python-dotenv`
- ODBC Driver 18 for SQL Server
- OpenSSL (macOS requires `DYLD_LIBRARY_PATH=/opt/homebrew/opt/openssl@3/lib`)

## Deployment — later phase
Not built yet. Planned deployment workflow and future CI/CD notes are in `roadmap.md` (Phase 3).

## Security and operational guardrails
- No direct public exposure of SQL Server/port 1433. Use the tested private access method and restrict firewall access.
- Do not commit `.env`, tokens, credentials, logs, local virtual environments, raw extracts that may grow large, SQL backups, or machine-specific config.
- Parameterize connection settings. Distinguish SQL authentication from Windows/integrated authentication when designing cross-platform clients.
- Verify Windows service startup behavior and scheduler behavior separately when deployment becomes relevant.
