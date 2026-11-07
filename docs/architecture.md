# Architecture and infrastructure

## Verified/current (from project conversations)
- Home server: Dell XPS 15 9510, Windows 11, ~32 GB RAM and ~1 TB storage as previously described; the laptop's built-in display is unusable but it operates with an external display.
- Microsoft SQL Server is installed on the XPS and accessible remotely from both the MacBook and Windows desktop.
- A remote connection to TCP port 1433 was successfully tested using the XPS's Tailscale IPv4 address; Mac VS Code can connect to SQL Server.
- SQL Server connectivity while Windows is at its sign-in screen was tested. This verifies SQL connectivity; it does **not** by itself prove future scheduled Python jobs will run unattended.
- Workstations handle development. XPS is intended for database hosting and eventual scheduled pipeline execution.

## Connectivity nuance
A hostname-based Mac `nc` check to `xps-server:1433` timed out, while `nc -4` using the server's Tailscale IPv4 address succeeded. Prefer testing DNS/IPv4 resolution and Tailscale state before claiming SQL is offline. Do not commit the actual private address or credentials.

## Planned logical flow
```text
Hormuz API + EIA API
        |
     Python ETL
 (manual initially; later runs on XPS)
        |
 Microsoft SQL Server on XPS
    raw source data
    normalized / analytical data
        |
  one daily analytical dataset
        |
 optional dashboards, later
```

## Database design — not finalized
Earlier generic home-server instructions used the illustrative database name `PersonalDW` and schemas `raw`, `stg`, `dw`, `etl`. Subsequent oil-project discussion suggested `OilAnalytics` with possible `raw`, `stg`, and `analytics` schemas. **Neither name is confirmed as created or final.** The repository should not assume the database exists. Pick the name after exploration, then document a single approved convention. Start simple; permanent staging tables are optional.

## Deployment — later phase
The original minimal workflow: GitHub as source of truth; work on Mac/desktop; clone the repo onto XPS; manually approve/deploy with `git pull --ff-only origin main` when ready. A task scheduler and configuration are added only after manual ETL works. CI/CD and release automation are deliberately deferred.

### Future CI/CD Deployment Strategy

The long-term objective is to use GitHub Actions to automate testing and deployment of Python ETL code to the XPS server.

**Proposed workflow:**

1. Develop code on the MacBook or Windows desktop using feature branches.
2. Open a pull request into `main`.
3. GitHub Actions runs automated tests and validation checks.
4. After merging into `main`, an approved deployment workflow updates the code on XPS-SERVER.
5. Windows Task Scheduler executes the deployed scripts on their configured schedules.
6. Pipeline logs and execution results are retained for monitoring and troubleshooting.

**Deployment consideration:** Because the XPS is a private home server, evaluate a self-hosted GitHub Actions runner or another secure deployment mechanism. Do not expose SQL Server or remote management ports publicly.

**Implementation timing:** Phase 3, after the first manually executed Python-to-SQL pipeline is functioning and validated.

## Security and operational guardrails
- No direct public exposure of SQL Server/port 1433. Use the tested private access method and restrict firewall access.
- Do not commit `.env`, tokens, credentials, logs, local virtual environments, raw extracts that may grow large, SQL backups, or machine-specific config.
- Parameterize connection settings. Distinguish SQL authentication from Windows/integrated authentication when designing cross-platform clients.
- Verify Windows service startup behavior and scheduler behavior separately when deployment becomes relevant.
