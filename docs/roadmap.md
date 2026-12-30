# Roadmap

**Last reviewed:** 2026-12-30

## Phase 1 — Infrastructure
- [x] Repurpose Dell XPS 9510 as Windows server
- [x] Install and expose SQL Server via Tailscale
- [x] Connect from MacBook and Windows desktop
- [x] Verify SQL Server reachable at Windows sign-in screen

## Phase 2A — Project bootstrap
- [x] Initialize Git repo, GitHub remote
- [x] Add Codex handoff docs and planning references
- [x] Add `.gitignore`; no secrets or extracts
- [x] Make sample Python request to Hormuz API
- [x] Document response schema and API behavior
- [x] Decide prototype endpoint (`/api/crossings`)

## Phase 2B — First API → SQL prototype
- [x] Choose database name and schema (`OilAnalytics`, `stg_crossings` / `tgt_crossings`)
- [x] Create target table with dedupe strategy (`crossing_id`)
- [x] Create Python load script (`src/load_crossings.py`)
- [x] Validate source/SQL counts and rerun behavior
- [x] Made crossing_id PK in tgt_crossings
- [x] Validate duplicate prevention
- [x] Document clean-checkout reproduction steps
 
## Phase 2C — Finish V1 ingestion
- [ ] Add reliable maritime historical/incremental ingest
- [ ] Add EIA Brent/WTI ingestion
- [ ] Build normalized model and daily analytical dataset
- [ ] Add tests and validations

## Phase 3 — XPS deployment
- [x] Set up conda environment (`environment.yml`)
- [x] Deploy via `git pull --ff-only origin main` on XPS
- [x] Configure Python environment and Windows Task Scheduler
- [x] Read-only SMB share for ETL logs on XPS
- [x] Configurable log folder (`SERVER_LOG`), verified by a run on XPS
- [x] Scan git history for secrets, then make repo public
- [x] Set OpenSSH `DefaultShell` to PowerShell on XPS; create Tailscale tag + OAuth client for the runner
- [x] Deploy phase 0: PowerShell warm-up (variables, `$?`, `$LASTEXITCODE`, `exit 1`, run by hand)
- [ ] Deploy phase 1a: one-click deploy of `main` only ([deploy-phase-1.md](deploy-phase-1.md))
  - [x] `Scripts/deploy.ps1` (conda env update) written; failure path tested on desktop, success path on XPS (exit 0)
  - [x] Hello-world workflow (Actions tab + Run workflow button, no XPS). Green on 2026-12-30, after a GitHub billing lock cleared (see notes.md)
  - [x] One-time setup: SSH shell, deploy key, Tailscale tag + OAuth client, five secrets (2026-12-30)
  - [ ] `.github/workflows/deploy.yml` (Tailscale + SSH, clone if missing, else pull, then `deploy.ps1`). Connection verified 2026-12-30 (runner → Tailscale → SSH → `XPS-SERVER`); clone/pull and `deploy.ps1` call next
- [ ] Deploy phase 1b: write `.env` from GitHub Secrets during deploy
- [ ] Deploy phase 2 (later): branch deploys (`main` / `feature/<name>` folders)
- [ ] Disable unused `admin` account on XPS
- [ ] Add retry logic, structured logs, safe recovery
- [ ] Consider CI/CD after deployment is stable

## Phase 4 — Reliability
- [ ] Alerts, reconciliation, error visibility, data quality
- [ ] Runbook, backup/restore, operational checks

## Phase 5 — Analysis
- [ ] Reports or dashboards after reliable daily dataset exists
