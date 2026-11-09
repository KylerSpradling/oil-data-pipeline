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
| 2026-11-07 | Proposed | In cleaned/normalized data, treat `destination` values `'0'`, `''` and `'CLASS B'` as NULL; keep raw values untouched. Keep `FOR ORDER` as a meaningful value. |
| 2026-11-07 | Proposed | Incremental loading: overlapping look-back window (start at 72h) + `MERGE` on `crossing_id`, not append or "max detected_at". Reason: `hours` doesn't filter on `detected_at`, records arrive ≥44h late, and append can't tolerate failed/late runs or reruns. Tune window after measuring arrival delays. |
| 2026-11-07 | Proposed | Prototype with stg + tgt (familiar pattern). Keep an append-only raw/pull log, because the source can't be re-pulled beyond 720 hours and provider corrections overwrite history. |
| 2026-11-07 | Proposed | Next step: append-only pull-log table, loaded manually for several days, to measure arrival delays and record changes before designing the deduplicated target. See `next-steps.md`. |
| 2026-11-09 | Decided | Database name: `OilAnalytics`. Created on XPS SQL Server. |
| 2026-11-09 | Decided | ELT approach: Python handles lightweight transforms before loading; SQL Server handles deduplication during target load. Storage constraint (~200GB) favors this over raw staging + views. |
| 2026-11-09 | Decided | Staging pattern: `TRUNCATE TABLE` + `INSERT` (not pandas `if_exists="replace"`) to preserve table schema with `load_date DEFAULT GETDATE()`. |
| 2026-11-09 | Decided | Target pattern: Append-only with deduplication by `crossing_id`. Insert only where `crossing_id` does not already exist. |
| 2026-11-09 | Decided | API window: 24 hours for daily runs. Staging truncates and reloads each day. |
| 2026-11-09 | Decided | Column rename: `flag` → `country` in Python transform before loading. More descriptive field name. |
| 2026-11-09 | Decided | Zone formatting: Replace underscores with spaces, apply title case to `first_seen_zone`, `last_seen_zone`, and `transit_path`. |
| 2026-11-09 | Decided | Include `load_date DATETIME2 NOT NULL DEFAULT GETDATE()` on both staging (for verification) and target (for auditing). |
| 2026-11-09 | Decided | Python environment: Uses `python-dotenv` for credentials (`.env` file), `sqlalchemy` + `pyodbc` for SQL Server connectivity. |
| 2026-11-09 | Verified | ODBC Driver 18 for SQL Server on macOS requires `DYLD_LIBRARY_PATH=/opt/homebrew/opt/openssl@3/lib` for OpenSSL. |


## Open decisions — do not silently assume
- ~~Final SQL database name~~ → Resolved: `OilAnalytics`
- ~~SQL schema names/layers~~ → Resolved: Using `stg_crossings` and `tgt_crossings` tables in `dbo` schema. No raw layer for now.
- ~~Main maritime grain~~ → Resolved: Individual crossing events, daily load cadence.
- ~~Source identifiers, update/late-arrival rules~~ → Resolved: `crossing_id` as natural key, dedupe on insert.
- ~~Python environment/dependency management~~ → Resolved: `python-dotenv`, `sqlalchemy`, `pyodbc`.
- ~~Where transformations live~~ → Resolved: Python (before load to staging).
- XPS scheduler account, logging paths, and alert channel.
- Public/private repository status and release strategy (private was recommended, not verified).

## Template for future decisions
`YYYY-MM-DD — [Decided/Proposed] — Problem; options; chosen approach; reasons; consequences.`
