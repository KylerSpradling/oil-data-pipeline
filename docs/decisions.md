# Decision log

Why the project is built the way it is. For *how* it works now, see [architecture.md](architecture.md). For what's done or next, see [roadmap.md](roadmap.md).

**Status:** **Decided** = agreed · **Verified** = agreed and tested · **Proposed** = designed, not yet built or tested · **Deferred** = deliberately postponed

**Maintaining this log:**
- Add a row to the matching topic table, keeping dates in order.
- When a decision changes, move the old row to [Superseded](#superseded-decisions) and add the new one. Don't edit history away.
- When a Proposed decision gets built and tested, change its status to Verified.
- Unresolved questions go in [Open decisions](#open-decisions), not the tables.

---

## Scope and project

| Date | Status | Decision | Why |
|---|---|---|---|
| 2026-11-06 | Decided | Keep V1 small: Hormuz crossings + EIA prices, two pipelines, SQL Server, basic reliability, one daily analytic dataset. | Avoid API/source sprawl; finish one thing well. |
| 2026-11-06 | Deferred | Advanced orchestration, dashboards, streaming, more sources and CI are later phases. (Manual deploy was brought forward; see [Deployment](#deployment-and-security), 2026-11-28.) | Keeps V1 small. |
| 2026-11-07 | Decided | Explore source APIs before committing SQL tables or a warehouse model. | Avoid speculative schema. |
| 2026-11-07 | Decided | Repo name `oil-data-pipeline`: broadly oil-focused, not Strait-only. GitHub keeps code and docs in sync across machines. | Leaves room for EIA and later sources. |
| 2026-11-07 | Decided | Keep project context in Markdown, with `AGENTS.md` for AI assistants (set up as a tutor). | — |

## Infrastructure

| Date | Status | Decision | Why |
|---|---|---|---|
| 2026-11-06 | Decided | Repurpose the Dell XPS as the on-prem Windows SQL Server and ETL host; write code on the MacBook/desktop. | Practical use of existing hardware. |
| 2026-11-07 | Verified | SQL Server reachable from both dev computers over Tailscale, including when the server sits at the Windows sign-in screen. | Proves the server works without anyone logged in. |
| 2026-11-09 | Decided | Database name: `OilAnalytics`. | — |
| 2026-11-09 | Verified | macOS + ODBC Driver 18 needs `DYLD_LIBRARY_PATH=/opt/homebrew/opt/openssl@3/lib`. | The driver can't find OpenSSL otherwise. |
| 2026-11-28 | Decided | XPS Python environment is **conda** (`environment.yml`), not venv/pip. Deploys run `conda env update` against the yml. | One package list; matches what `run_crossings.bat` already uses. |

## Source and ingestion

| Date | Status | Decision | Why |
|---|---|---|---|
| 2026-11-07 | Verified | Primary ingest endpoint: `/api/crossings` (event-level), per the V1 spec. Returns a JSON list of crossing records. | The original V1 spec uses the recent crossings feed. Findings in [data-sources.md](data-sources.md). |
| 2026-11-07 | Decided | Explore with JSON, not CSV. | CSV loses types and can't tell null from blank. |
| 2026-11-14 | Decided | Pull `hours=48` daily (was 24). | Catches records that arrive late (≥44h observed) and covers one failed or missed run; each pull overlaps the last by ~24h and dedup handles it. **Limitation:** 2+ consecutive missed days leave a gap. A window based on the last successful load could fix this later. |
| 2026-11-14 | Decided | **No raw layer:** API responses aren't stored as received, in the prototype or V1. Changes the original V1 scope ("raw and normalized storage"). | **Accepted consequences:** a transform bug can only be fixed by re-pulling, within the 720h API window; provider revisions aren't kept. |

## Data model and transforms

Field-level details live in the [data dictionary](data-dictionary.md). This section records the *why*.

| Date | Status | Decision | Why |
|---|---|---|---|
| 2026-11-07 | Decided | Store timestamps in UTC with a `_utc` suffix (`detected_at` → `detected_at_utc`); never convert to local time in storage. | Unambiguous; no DST problems. |
| 2026-11-09 | Decided | Python does lightweight transforms before loading; SQL Server handles dedup during the target load. | Limited disk (~200 GB free) favors this over raw staging + views. |
| 2026-11-09 | Decided | Staging: `TRUNCATE TABLE` + `INSERT`, not pandas `if_exists="replace"`. | `replace` drops and recreates the table, losing the schema and `load_date DEFAULT GETDATE()`. |
| 2026-11-09 | Decided | Target: append-only, insert where `crossing_id` doesn't already exist. | Safe reruns and overlapping windows. **Consequence:** if the provider revises a record, the target keeps the first-seen version (whether records change is an [open question](data-sources.md#open-questions)). |
| 2026-11-09 | Decided | `load_date DATETIME2 NOT NULL DEFAULT GETDATE()` on staging (verification) and target (auditing). | Know when each row arrived. |
| 2026-11-09 | Decided | Readability renames and cleanup in the transform: `flag` → `country`; `length` → `length_meters` (unit inferred); zones `_` → space + title case; `destination` values `0` and `CLASS B` → NULL (keep `FOR ORDER`, which is meaningful). | Clearer names; remove junk values. |
| 2026-11-09 | Decided | Credentials from `.env` via `python-dotenv`; SQL Server through `sqlalchemy` + `pyodbc`. | No secrets in code; same code on every machine. |
| 2026-11-14 | Decided | Explicit column list (`COLS_TO_KEEP`), applied after renames. | New API fields get dropped instead of breaking the staging load. The list must match the staging DDL. |
| 2026-11-14 | Decided | Renamed `src/load_stg_crossings.py` → `src/load_crossings.py`. | It loads staging *and* target. |
| 2026-11-21 | Decided | `mmsi` → `hsm_ship_id`, `ais_mmsi` → `mmsi`. Applied to existing tables with `sp_rename`. | Provider docs say `mmsi` is the site's own ship ID, not an AIS MMSI; the `hsm_` prefix marks it as source-specific. `hsm_ship_id` is the stable ship key. The real MMSI is nullable (~2%) and can be shared by several ships, so it gets no unique constraint. |
| 2026-11-25 | Decided | `crossing_id` is the primary key of `tgt_crossings` (`NOT NULL`). Migration: `sql/migrations/001_add_crossing_id_pk.sql`. | `crossing_id` can no longer be null. |

## Operations

| Date | Status | Decision | Why |
|---|---|---|---|
| 2026-11-27 | Decided | Hormuz job runs daily at 07:30 local time (Windows Task Scheduler). Data stays in UTC. | The exact minute and DST shifts (23h/25h gaps) don't matter: the 48h window overlaps by ~24h and dedup handles repeats. Optional later: move to ~:45 for a buffer after the provider's :31 poll. |
| 2026-11-27 | Verified | Read-only SMB share for ETL logs on the XPS (`logreader` account), viewable from the MacBook and Windows desktop. | Check logs without Remote Desktop. |
| 2026-11-27 | Verified | Logs: XPS writes locally to `C:\ETL\logs\<repo>` (the shared folder), set by optional `SERVER_LOG` in `.env`; dev machines omit it and fall back to the repo's `logs/`. | Write locally, view through the share, so a run still logs if the network is down. Same code everywhere; only `.env` differs. |

## Deployment and security

| Date | Status | Decision | Why |
|---|---|---|---|
| 2026-11-28 | Decided | Bring a **manually triggered** deploy workflow (GitHub Actions, `workflow_dispatch`) forward from "later". Deploy only: no CI, never runs on push. | Changes the 2026-11-06 deferral for this one piece. |
| 2026-11-28 | Decided | Repo stays on the personal GitHub account (no organization). Deploy secrets are set per repo; script `gh secret set` for new repos. | Free orgs can't share secrets with private repos, and a personal URL reads better on a resume. |
| 2026-11-28 | Decided | One SSH key pair per identity (each computer, GitHub Actions). The deploy private key lives only in the `XPS_SSH_KEY` secret; the XPS holds public keys only. | Revoke one device without breaking the others. Dev computers need no key to deploy, since GitHub's runner connects. |
| 2026-11-28 | Decided | Deploys and scheduled runs use the admin account `kyler`; no service account for now. Disable the redundant `admin` account. | Fewer accounts to manage. **Accepted risk:** a leaked deploy key gives admin on the XPS. Mitigated by Tailscale-only access, manual trigger only, GitHub 2FA, no fork-PR triggers. Revisit at pipeline #2 or if the machine is exposed more widely. |
| 2026-11-28 | Decided | The XPS is deploy-only; all development happens on the Mac. Code lives at `$HOME\Documents\XPS-Server\<repo>\<branch>`. | Everything runs as `kyler`, so a neutral folder like `C:\ETL\apps` wasn't needed. |
| 2026-11-28 | Verified | Repo made public after scanning the full history: no `.env`, Tailscale IPs or real passwords ever committed. `learning/` is gitignored. | Resume visibility. **Accepted:** one old commit (`efb67e7`) shows the XPS hostname and SQL login name, with no password; the hostname resolves only inside the tailnet. |
| 2026-11-28 | Proposed | Deploy flow: GitHub-hosted runner joins the tailnet (`tailscale/github-action`), SSHes to the XPS, clones the branch if missing or runs `git pull --ff-only` if present, then runs the repo's `Scripts/deploy.ps1`. Scripts are PowerShell (OpenSSH `DefaultShell` = PowerShell). Steps in [deployment-guide.md](deployment-guide.md). | The first deploy needs no manual clone. Hosted, not self-hosted, runner: GitHub advises against self-hosted runners on public repos. Going public doesn't let the runner reach the XPS; Tailscale is still required. |
| 2026-11-28 | Deferred (phase 2) | Branch deploys: the branch picked in the Run workflow dropdown deploys to its own folder (`main` → `...\<repo>\main`, `feature/<name>` → `...\<repo>\feature\<name>`) and logs to `C:\ETL\logs\<repo>\<branch>`. All branches share one conda environment. | Test a feature on the server without touching `main`. |
| 2026-11-28 | Planned (phase 1b) | `.env` is rewritten from GitHub Secrets on every deploy, with `-Encoding ASCII`. | A fresh clone runs straight away; GitHub is the single source of truth. ASCII because PowerShell 5.1's UTF8 adds a BOM that breaks `dotenv_values`. **Accepted risk:** DB credentials stored in GitHub. |
| 2026-11-28 | Decided | Before clicking Deploy, check `git log origin/main -5`. Move to feature branches soon. | `main` sometimes holds unfinished work, and a deploy ships whatever is on it. |
| 2026-12-12 | Decided | Build the deploy in phases. **1a:** deploy `main` only, to the existing folder `$HOME\Documents\XPS-Server\<repo>` (no branch subfolder); clone if missing, otherwise `git pull --ff-only`; then run `Scripts/deploy.ps1` (conda update). `.env` stays hand-managed on the XPS. **1b:** write `.env` from GitHub Secrets. **2 (later):** branch deploys to `<repo>\<branch>` folders. Until phase 2, feature branches run by hand on the dev machine and merge to `main` when done. | First time building a deploy: one layer at a time, so a failure points to one cause. Clone-if-missing stays in 1a so the workflow is reusable for new repos. Supersedes the `<repo>\<branch>` folder layout for now. |
| 2026-12-30 | Verified | Tailscale policy for the runner: main grant narrowed from `"src": ["*"]` to `autogroup:member`; new grant `tag:ci` → `xps` on `tcp:22` only; `tag:ci` owned by `autogroup:admin`; `hosts` nickname `xps`. Policy `tests` assert the runner reaches `xps:22` but not `xps:1433`, and my user still reaches both. Checked after saving: desktop SSH and SQL Server still work. | Least privilege: `*` includes tagged devices, so the runner would otherwise reach every device and port. Tests make Tailscale refuse any later edit that breaks these guarantees. |
| 2026-12-30 | Decided | The runner joins Tailscale with an **OAuth client** (Trust credentials), scoped to **Auth Keys: Write** with tag `tag:ci` only, not with a pre-made auth key. Stored as `TS_OAUTH_CLIENT_ID` / `TS_OAUTH_SECRET`. | Auth keys expire within 90 days, which would break deploys; the OAuth client mints a short-lived key per run. Tag-only scope means a leaked secret can only join as `tag:ci` (SSH port on the XPS), and logging in still needs the deploy key (defense in depth). |
| 2026-12-30 | Verified | Connection chain for the deploy flow: a GitHub-hosted runner joins the tailnet (`tailscale/github-action@v4`, OAuth, `tag:ci`), SSHes to the XPS (`appleboy/ssh-action@v1`, `XPS_*` secrets), and runs PowerShell there (`Connected to: XPS-SERVER`). Clone/pull and the `deploy.ps1` call are not built yet, so the 2026-11-28 deploy-flow row stays Proposed. | First end-to-end proof that the hosted runner + Tailscale + SSH design works, before any deploy logic is added. |
| 2026-12-12 | Verified | `Scripts/deploy.ps1` (phase 1a) does project setup only: no clone/pull. Calls conda by full path `$HOME\miniconda3\Scripts\conda.exe` (XPS only, not the desktop's anaconda), checks it exists with `Test-Path`, runs `conda env update` **without `--prune`**, and exits 1 on any failure. Tested: failure path on the desktop, success path on the XPS (exit 0). | Clone/pull lives in the workflow: on a new machine `deploy.ps1` doesn't exist until the repo is cloned, and a script that pulls itself runs its old version. XPS-only path because the XPS is the only deploy target, and a desktop test would change the desktop's environment. No `--prune` for phase 1: only `main` deploys, and never removing packages is the safer default. |

---

## Open decisions

Don't silently assume an answer to these.

- **Alert channel** for failed runs.
- **`--prune` on the shared conda env** (off for phase 1, see 2026-12-12; revisit in phase 2, when more than one branch deploys). The deployment guide currently leaves it off, because deploying an older branch with `--prune` can remove packages `main` needs. Keep it off, or always branch from an up-to-date `main`?
- **Feature-branch database.** Feature branches (run by hand from the dev machine now, deployed in phase 2) use the same DB, so they write to the real `OilAnalytics` tables. Separate test DB? GitHub Environments (now available, since the repo is public) can hold different values per target.

## Superseded decisions

Kept for history.

| Date | Decision | Replaced by |
|---|---|---|
| 2026-11-07 | Incremental loading: overlapping look-back window (start at 72h) + `MERGE` on `crossing_id`. | 2026-11-09 insert-where-not-exists; 2026-11-14 `hours=48` window. |
| 2026-11-07 | Prototype with stg + tgt and keep an append-only raw/pull log. | 2026-11-09 stg + tgt adopted; 2026-11-14 no raw layer. |
| 2026-11-07 | Next step: append-only pull-log table, loaded manually for several days to measure arrival delays. | 2026-11-09 went straight to stg + tgt. |
| 2026-11-07 | Start exploring with `/api/crossings/daily?days=30`. | 2026-11-07 `/api/crossings` chosen as the primary ingest. |
| 2026-11-07 | Keep the original planning guides (HTML) in `docs/reference/`. | Removed from the repo; Markdown docs are the source of truth. |
| 2026-11-09 | API window: 24 hours for daily runs. | 2026-11-14 `hours=48`. |
| — | Python environment: venv + `requirements.txt` (original deployment guide). | 2026-11-28 conda (`environment.yml`). |
