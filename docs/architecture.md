# Architecture

How the system works today. For *why* it's built this way, see [decisions.md](decisions.md).

## Infrastructure

| Component | Details |
|---|---|
| **Server** | Dell XPS 15 (Windows 11, 32 GB RAM): SQL Server + scheduled ETL runs |
| **Network** | Tailscale private network; SQL Server port 1433 is never exposed publicly |
| **Development** | MacBook and Windows desktop, connecting to SQL Server over Tailscale |
| **Database** | `OilAnalytics` |

## Pipeline

```mermaid
flowchart TB
    A["Hormuz API<br/>/api/crossings?hours=48"] --> B["Python ETL<br/>src/load_crossings.py"]
    B --> C["stg_crossings<br/>truncate & reload"]
    C --> D["tgt_crossings<br/>insert new only (by crossing_id)"]
    D --> E["Daily analytical dataset"]
    E --> F["Dashboards"]

    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```

Dashed boxes are planned, not built.

**Each run:**
1. Fetch `/api/crossings?hours=48` (the 48h window overlaps the previous day's run, so late or missed records get caught)
2. Transform in Python (renames, cleanup; see [data dictionary §1](data-dictionary.md#1-field-mapping))
3. Truncate and load `stg_crossings`
4. Validate the staging row count
5. Insert rows whose `crossing_id` isn't already in `tgt_crossings`
6. Log counts for reconciliation

## Tables

| Table | Pattern | Purpose |
|---|---|---|
| `stg_crossings` | Truncate & reload | The latest API pull, transformed |
| `tgt_crossings` | Append-only, dedup by `crossing_id` (PK) | Full history |

```mermaid
erDiagram
    stg_crossings ||--o{ tgt_crossings : "insert where not exists"
    stg_crossings {
        bigint crossing_id "dedup key"
        datetime2 detected_at_utc
        bigint hsm_ship_id
        datetime2 load_date
    }
    tgt_crossings {
        bigint crossing_id PK
        datetime2 detected_at_utc
        bigint hsm_ship_id
        datetime2 load_date
    }
```

Key columns only. All columns, types and meanings are in the [data dictionary §3](data-dictionary.md#3-stored-columns-sql-server); the DDL is in [`sql/tables/`](../sql/tables/).

## Scheduling

- Windows Task Scheduler runs [`run_crossings.bat`](../run_crossings.bat) daily at 07:30 local time.
- The batch file activates the `oil-data-pipeline` conda environment and runs `src/load_crossings.py`.

## Configuration

All settings come from a `.env` file in the repo root (never committed). See [`.env.example`](../.env.example) and the [README](../README.md#running-the-pipeline). The same code runs on every machine; only `.env` differs.

## Logs

- Written by a daily-rotating file handler in `load_crossings.py`.
- **XPS:** `SERVER_LOG=C:\ETL\logs\oil-data-pipeline`. That folder is a read-only SMB share (account `logreader`), viewable from the MacBook and Windows desktop.
- **Dev machines:** no `SERVER_LOG`, so logs go to the repo's `logs/` (gitignored).
- Logs are written locally, so a run still logs if the network or share is down.

## Deployment

Code reaches the XPS from GitHub; the XPS is never edited directly. See [deployment-guide.md](deployment-guide.md).

## Security

- SQL Server and SSH are reachable only over Tailscale.
- Never commit `.env`, credentials, logs, or backups.
- Deployment secrets live in GitHub Actions secrets, never in the repo.
