# Decision log

Status: Decided = agreed, Verified = tested, Proposed = not yet agreed. Check roadmap.md for implementation status.

| Date | Status | Decision / rationale |
|---|---|---|
| 2026-11-05/06 | Decided | Repurpose Dell XPS 9510 as on-prem Windows SQL Server + eventual ETL execution host; write code on MacBook/desktop. Practical use of existing hardware. |
| 2026-11-06 | Decided | Keep V1 small: Hormuz maritime and EIA prices, two pipelines, SQL Server, basic reliability, one daily analytic dataset. Avoid broad API/source sprawl. |
| 2026-11-06 | Deferred | CI/CD, advanced orchestration, dashboards, streaming and further external sources are later phases. |
| 2026-11-07 | Verified | Remote SQL connectivity from both development computers, including server at Windows login; Mac's Tailscale IPv4 connection succeeded. |
| 2026-11-07 | Decided | Explore source APIs before committing SQL tables or warehouse modeling. Avoid speculative schema. |
| 2026-11-07 | Preferred | Repository name `oil-data-pipeline`, broadly oil-focused rather than Strait-only; GitHub centralizes code/docs across machines. |
| 2026-11-07 | Preferred | Create repo and maintain Markdown context with `AGENTS.md`; keep the original planning guides (HTML, in `docs/reference/`) as supplemental reference. |
| 2026-11-07 | Suggested | First exploratory endpoint `/api/crossings/daily?days=30`, but prior V1 guide prioritizes `/api/crossings?hours=24` for event-level ingestion. Explore and select intentionally. |
| 2026-11-07 | Verified | Hormuz API reachable from Python; `/api/crossings?hours=24` returns a JSON list of crossing records. Findings in `data-sources.md` and `data-dictionary.md`. |
| 2026-11-07 | Decided | Explore with JSON, not CSV. CSV loses types and can't distinguish null from blank. |
| 2026-11-07 | Decided | Store timestamps as UTC with a `_utc` column suffix; never convert to local time in storage. API field `detected_at` → `detected_at_utc` in staging/target. |
| 2026-11-07 | Decided | `destination` cleaning: `'0'` and `'CLASS B'` → NULL in the Python transform. Keep `FOR ORDER` as a meaningful value. (Blank values were initially listed but don't occur in the data; updated 2026-11-14.) |
| 2026-11-09 | Decided | Database name: `OilAnalytics`. Created on XPS SQL Server. |
| 2026-11-09 | Decided | ETL approach: Python handles lightweight transforms before loading; SQL Server handles deduplication during target load. Limited free disk (~200 GB free on the 512 GB XPS drive) favors this over raw staging + views. |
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
| 2026-11-21 | Decided | Column renames in the Python transform: `mmsi` → `hsm_ship_id`, `ais_mmsi` → `mmsi`. Provider docs define `mmsi` as the site's own ship ID, not an AIS MMSI; the `hsm_` prefix marks it as source-specific so it isn't mistaken for a universal key. `hsm_ship_id` is the stable ship key. The real `mmsis` nullable (~2%) and can be shared by several ships, so it gets no unique constraint. Existing `tgt_crossings` & `stg_crossings` updated with `sp_rename`. |
| 2026-11-25 | Decided | `crossing_id` is the primary key of `tgt_crossings` (`NOT NULL`). Migration: `sql/migrations/001_add_crossing_id_pk.sql`. |
| 2026-11-27 | Decided | Hormuz job runs daily at 07:30 local time (Windows Task Scheduler). Data stays in UTC. The exact minute (1 min before the provider's :31 poll) and DST shifts (23h/25h gaps) don't matter because `hours=48` overlaps the previous run by ~24h and dedup on `crossing_id` handles repeats. Optional later: move to ~:45 for a buffer. |
| 2026-11-27 | Verified | XPS has a read-only SMB share for ETL logs; viewable from the MacBook and the Windows desktop. |
| 2026-11-27 | Decided | Log location: scheduled runs on the XPS write to the local path `C:\ETL\logs\oil-data-pipeline` (one shared root, one folder per project), set by optional `SERVER_LOG` in `.env`. Dev machines leave it out and fall back to the repo `logs/`. Write locally, view through the share: the pipeline must still run and log if the share or network is down. Same code on every machine; only `.env` differs. Read access via a read-only `logreader` account. Not yet verified (pending test run on XPS). |
| 2026-11-28 | Decided | Bring a manually triggered deploy workflow (GitHub Actions, `workflow_dispatch`) forward from "CI/CD later". Deploy only: no automated tests/CI, never runs on push. Changes the 2026-11-06 deferral for this one piece. |
| 2026-11-28 | Decided | Repo stays on the personal GitHub account; no GitHub organization. Free orgs can't share org secrets with private repos, and a personal URL reads better on a resume. Deploy secrets are set per repo; script `gh secret set` for new repos. |
| 2026-11-28 | Decided | SSH keys: one key pair per identity (each computer, GitHub Actions). The deploy private key lives only in the `XPS_SSH_KEY` secret; the XPS holds public keys only. Dev computers need no key to deploy, since GitHub's runner makes the connection. |
| 2026-11-28 | Decided | Deploy and scheduled runs use the admin account `kyler`; no separate service account for now. Accepted risk: a leaked deploy key gives admin on the XPS. Mitigations: Tailscale-only access, manual trigger only, 2FA on GitHub, no fork-PR workflow triggers. Revisit at pipeline #2 or if the machine is exposed more widely. Disable the redundant `admin` account (check that no tasks/services/shares depend on it first). |
| 2026-11-28 | Decided | The XPS is deploy-only; all development happens on the Mac. Code lives in `kyler`'s profile at `$HOME\Documents\XPS-Server\<repo>\<branch>` (moving to `C:\ETL\apps` was considered and dropped, since everything runs as `kyler`). Logs stay at `C:\ETL\logs\<repo>` (SMB share). |
| 2026-11-28 | Decided | XPS Python environment is conda (`environment.yml`), not venv/pip; the venv steps in `deployment-guide.md` are superseded. The deploy runs `conda env update -n oil-data-pipeline -f environment.yml` so the yml is the single package list. |
| 2026-11-28 | Proposed | Deploy design: the workflow joins the tailnet (`tailscale/github-action`), SSHes to the XPS, clones the repo if missing or runs `git pull --ff-only` if present, then runs the repo's `Scripts/deploy.ps1` for project setup (conda). The first deploy needs no manual clone. Uses GitHub's hosted runner, not a self-hosted one (GitHub advises against self-hosted runners on public repos). The repo will be made public, so the clone needs no credentials; until then, clone with the per-run `GITHUB_TOKEN` and remove it from the saved remote URL. Making the repo public does not let the runner reach the XPS; the Tailscale step is still required. Scripts are PowerShell (OpenSSH `DefaultShell` set to PowerShell on the XPS). |
| 2026-11-28 | Proposed | Branch deploys: picking a branch in the Run workflow dropdown deploys it to its own folder: `main` → `...\<repo>\main`, `feature/<name>` → `...\<repo>\feature\<name>`. All branches share one conda environment (accepted). Logs per branch under `C:\ETL\logs\<repo>\<branch>`. |
| 2026-11-28 | Proposed | `.env` is written from GitHub Secrets on every deploy (`DB_SERVER`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`), so a fresh clone runs straight away. Accepted risk: DB credentials stored in GitHub. Write with `-Encoding ASCII` (PowerShell 5.1's UTF8 adds a BOM that breaks `dotenv_values`). |
| 2026-11-28 | Preferred | Before clicking Deploy, check `git log origin/main -5`, since `main` sometimes holds unfinished work. Move to feature branches soon. |

## Open decisions — do not silently assume
- Alert channel. (Logging paths decided 2026-11-27; scheduler account `kyler` decided 2026-11-28.)
- Going public (planned, for the resume): scan the full git history for passwords, Tailscale IPs, server names and old `.env` contents before switching.
- `--prune` on the shared conda env: deploying an older feature branch can remove packages `main` needs. Drop `--prune`, or always branch from an up-to-date `main`.
- Feature-branch deploys use the same DB secrets, so they write to the real `OilAnalytics` tables. Separate test DB? (GitHub Environments could hold per-target values once the repo is public.)

## Superseded decisions
Kept for history. The decision that replaced each one is in the main table.

| Date | Decision | Replaced by |
|---|---|---|
| 2026-11-07 | Incremental loading: overlapping look-back window (start at 72h) + `MERGE` on `crossing_id`. Reason: `hours` doesn't filter on `detected_at`, records arrive ≥44h late, append can't tolerate failed/late runs or reruns. | 2026-11-09 insert-where-not-exists on `crossing_id`; 2026-11-14 `hours=48` window. |
| 2026-11-07 | Prototype with stg + tgt and keep an append-only raw/pull log (source can't be re-pulled beyond 720h; provider corrections overwrite history). | 2026-11-09: stg + tgt adopted; 2026-11-14: no raw layer. |
| 2026-11-07 | Next step: append-only pull-log table loaded manually for several days to measure arrival delays and record changes. | 2026-11-09: went straight to stg + tgt. |
| 2026-11-09 | API window: 24 hours for daily runs. | 2026-11-14 `hours=48` window. |

