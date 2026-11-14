# Architecture decision log

Dates are conversational milestones, not necessarily implementation dates. `Decided` means a planning direction; no software artifact is implied.

| Date | Status | Decision / rationale |
|---|---|---|
| 2026-11-05/06 | Decided | Repurpose Dell XPS 9510 as on-prem Windows SQL Server + eventual ETL execution host; write code on MacBook/desktop. Practical use of existing hardware. |
| 2026-11-06 | Decided | Keep V1 small: Hormuz maritime and EIA prices, two pipelines, SQL Server, basic reliability, one daily analytic dataset. Avoid broad API/source sprawl. |
| 2026-11-06 | Deferred | CI/CD, advanced orchestration, dashboards, streaming and further external sources are later phases. |
| 2026-11-07 | Verified | Remote SQL connectivity from both development computers, including server at Windows login; Mac's Tailscale IPv4 connection succeeded. |
| 2026-11-07 | Decided | Explore source APIs before committing SQL tables or warehouse modeling. Avoid speculative schema. |
| 2026-11-07 | Preferred | Repository name `oil-data-pipeline`, broadly oil-focused rather than Strait-only; GitHub centralizes code/docs across machines. |
| 2026-11-07 | Preferred | Create repo and maintain Markdown context with `AGENTS.md`; keep existing planning PDFs as supplemental reference. |
| 2026-11-07 | Suggested | First exploratory endpoint `/api/crossings/daily?days=30`, but prior V1 guide prioritizes `/api/crossings?hours=24` for event-level ingestion. Explore and select intentionally. |
| 2026-11-07 | Verified | Hormuz API reachable from Python; `/api/crossings?hours=24` returns a JSON list of crossing records. Findings in `data-sources.md` and `data-dictionary.md`. |
| 2026-11-07 | Decided | Explore with JSON, not CSV. CSV loses types and can't distinguish null from blank. |
| 2026-11-07 | Proposed | Store timestamps as UTC in `datetime2(6)` with a `_utc` column suffix; never convert to local time in storage. |
| 2026-11-07 | Decided | `destination` cleaning: `'0'` and `'CLASS B'` → NULL in the Python transform. Keep `FOR ORDER` as a meaningful value. (Blank values were initially listed but don't occur in the data; updated 2026-11-14.) |
| 2026-11-09 | Decided | Database name: `OilAnalytics`. Created on XPS SQL Server. |
| 2026-11-09 | Decided | ELT approach: Python handles lightweight transforms before loading; SQL Server handles deduplication during target load. Storage constraint (~200GB) favors this over raw staging + views. |
| 2026-11-09 | Decided | Staging pattern: `TRUNCATE TABLE` + `INSERT` (not pandas `if_exists="replace"`) to preserve table schema with `load_date DEFAULT GETDATE()`. |
| 2026-11-09 | Decided | Target pattern: Append-only with deduplication by `crossing_id`. Insert only where `crossing_id` does not already exist. |
| 2026-11-09 | Decided | Column rename: `flag` → `country` in Python transform before loading. More descriptive field name. |
| 2026-11-09 | Decided | Zone formatting: Replace underscores with spaces, apply title case to `first_seen_zone`, `last_seen_zone`, and `transit_path`. |
| 2026-11-09 | Decided | Include `load_date DATETIME2 NOT NULL DEFAULT GETDATE()` on both staging (for verification) and target (for auditing). |
| 2026-11-09 | Decided | Python environment: Uses `python-dotenv` for credentials (`.env` file), `sqlalchemy` + `pyodbc` for SQL Server connectivity. |
| 2026-11-09 | Verified | ODBC Driver 18 for SQL Server on macOS requires `DYLD_LIBRARY_PATH=/opt/homebrew/opt/openssl@3/lib` for OpenSSL. |
| 2026-11-09 | Decided | Column rename: `length` → `length_meters` in staging/target DDL and Python transform. Unit is inferred (see `data-dictionary.md`). |
| 2026-11-14 | Decided | API window: `hours=48` for daily runs (was 24). Reason: capture records that arrive late and cover a failed or missed run. With daily runs, each pull overlaps the previous one by 24h; dedupe on `crossing_id` handles the overlap. Limitation: two or more consecutive missed days leave a gap. A window based on the last successful load could fix this later (Phase 2C). |
| 2026-11-14 | Decided | Explicit column list (`COLS_TO_KEEP`) applied at the end of the transform, after renames. New API fields are dropped rather than breaking the staging load; the list must match the staging DDL. |
| 2026-11-14 | Decided | Renamed `src/load_stg_crossings.py` → `src/load_crossings.py`; the script loads both staging and target. |
| 2026-11-14 | Decided | No raw layer: API responses are not stored as received, in the prototype or in V1. This changes the original V1 scope ("raw and normalized storage"). Consequences: data is only stored after transformation; a transform bug can only be corrected by re-pulling, and only within the 720h API window; provider revisions to existing records are not kept. |
| 2026-11-14 | Noted | Consequence of insert-where-not-exists: if the provider later revises a `crossing_id`, `tgt_crossings` keeps the first-seen version. Whether records are ever revised is still an open question (`data-sources.md`). |


## Open decisions — do not silently assume
- ~~Final SQL database name~~ → Resolved: `OilAnalytics`
- ~~SQL schema names/layers~~ → Resolved: Using `stg_crossings` and `tgt_crossings` tables in `dbo` schema. No raw layer (2026-11-14).
- ~~Main maritime grain~~ → Resolved: Individual crossing events, daily load cadence.
- ~~Source identifiers, update/late-arrival rules~~ → Resolved: `crossing_id` as natural key, dedupe on insert.
- ~~Python environment/dependency management~~ → Resolved: `python-dotenv`, `sqlalchemy`, `pyodbc`.
- ~~Where transformations live~~ → Resolved: Python (before load to staging).
- XPS scheduler account, logging paths, and alert channel.
- Public/private repository status and release strategy (private was recommended, not verified).

## Superseded decisions
Kept for history. The decision that replaced each one is in the main table.

| Date | Decision | Replaced by |
|---|---|---|
| 2026-11-07 | Incremental loading: overlapping look-back window (start at 72h) + `MERGE` on `crossing_id`. Reason: `hours` doesn't filter on `detected_at`, records arrive ≥44h late, append can't tolerate failed/late runs or reruns. | 2026-11-09 insert-where-not-exists on `crossing_id`; 2026-11-14 `hours=48` window. |
| 2026-11-07 | Prototype with stg + tgt and keep an append-only raw/pull log (source can't be re-pulled beyond 720h; provider corrections overwrite history). | 2026-11-09: stg + tgt adopted; no raw layer for now. |
| 2026-11-07 | Next step: append-only pull-log table loaded manually for several days to measure arrival delays and record changes. | 2026-11-09: went straight to stg + tgt. |
| 2026-11-09 | API window: 24 hours for daily runs. | 2026-11-14 `hours=48` window. |

## Template for future decisions
`YYYY-MM-DD — [Decided/Proposed] — Problem; options; chosen approach; reasons; consequences.`
