# Architecture

## Infrastructure

- **Database server**: Dell XPS 15 (Windows 11, 32 GB RAM) running SQL Server, accessible via Tailscale
- **Development**: MacBook and Windows desktop connect remotely on port 1433
- **Database**: `OilAnalytics`

## Pipeline overview

```mermaid
flowchart TB
    A["Hormuz API"] --> B["Python ETL<br/>(src/load_crossings.py)"]
    B --> C["stg_crossings<br/>Truncate & reload"]
    C --> D["tgt_crossings<br/>Append new (dedupe by crossing_id)"]
    D --> E["Analytical dataset"]
    E --> F["Dashboards"]

    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```

## Schema

```mermaid
erDiagram
    stg_crossings {
        bigint crossing_id "natural key"
        varchar mmsi
        bigint hsm_ship_id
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
        bigint crossing_id "primary key"
        varchar mmsi
        bigint hsm_ship_id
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

### Table patterns

| Table | Pattern | Purpose |
|-------|---------|---------|
| `stg_crossings` | Truncate & reload | Latest API pull (48 hours), transformed |
| `tgt_crossings` | Append-only | Historical record, dedupe by `crossing_id` |

### Transformations (Python)

- `detected_at` → `detected_at_utc` (UTC datetime)
- `flag` → `country`, `length` → `length_meters`
- Zone fields: underscores → spaces, title case
- `destination`: `'0'` and `'CLASS B'` → NULL

See [decisions.md](decisions.md) for rationale and [sql/tables/](../sql/tables/) for DDL.

## Pipeline execution

Run manually: `python src/load_crossings.py`

1. Fetch `/api/crossings?hours=48`
2. Transform and load to `stg_crossings`
3. Validate staging row count
4. Insert new records to `tgt_crossings`
5. Reconcile counts

## Configuration

`.env` file:

```
DB_SERVER=<host>,1433
DB_NAME=OilAnalytics
DB_USER=<login>
DB_PASSWORD=<password>
```

**Dependencies**: `pandas`, `requests`, `sqlalchemy`, `pyodbc`, `python-dotenv`, ODBC Driver 18

## Logs

- The XPS has a read-only SMB share for ETL logs, viewable from the MacBook and the Windows desktop.
- *In progress:* scheduled runs will write logs to `C:\ETL\logs\oil-data-pipeline` on the XPS (set by `SERVER_LOG` in `.env`), the folder behind that share. Dev machines will keep logging to the repo's `logs/`.


## Security

- No public exposure of port 1433; use Tailscale
- Never commit `.env`, credentials, logs, or backups
- See [roadmap.md](roadmap.md) Phase 3 for deployment plans
