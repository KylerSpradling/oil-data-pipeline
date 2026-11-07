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
| 2026-11-07 | Verified | Hormuz API reachable from Python; `/api/crossings?hours=24` returns a JSON list of crossing records. |
| 2026-11-07 | Decided | Explore with JSON, not CSV. CSV loses types and can't distinguish null from blank. CSV option noted but not used for loading. |
| 2026-11-07 | Proposed | Store timestamps as UTC in `datetime2(6)` with `_utc` column suffix; never convert to local time in storage. |
| 2026-11-07 | Proposed | In cleaned/normalized data, treat `destination` values `'0'`, `''`, `'CLASS B'` and `FOR ORDER` as NULL. Keep raw values untouched. `FOR ORDER` kept as a meaningful value. |
| 2026-11-07 | Proposed | Prototype with stg + tgt (familiar pattern). Add a raw layer before scheduling, because the source can't be re-pulled beyond 720 hours and provider corrections overwrite history. |


## Open decisions — do not silently assume
- Final SQL database name: `PersonalDW`, `OilAnalytics`, or another name?
- SQL schema names/layers (`raw`, `stg`, `dw`, `analytics`, `etl`) and whether raw payloads are stored verbatim.
- Main maritime grain (individual crossing events vs daily aggregates) and load cadence.
- Source identifiers, update/late-arrival rules, idempotent upsert implementation.
- Python environment/dependency management, database connector and authentication.
- XPS scheduler account, logging paths, and alert channel.
- Public/private repository status and release strategy (private was recommended, not verified).

## Template for future decisions
`YYYY-MM-DD — [Decided/Proposed] — Problem; options; chosen approach; reasons; consequences.`
