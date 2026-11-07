# Context handoff from ChatGPT planning threads

This is a curated summary of the user's prior **Personal ETL (Oil)** project conversations through 2026-11-07. It is not a full transcript, nor proof that every suggestion was implemented.

## Why this project exists
The user works with SQL Server, Python, Power BI, ETL pipelines and version control professionally and wants a *personal* end-to-end learning project that provides real engineering experience outside work. The priority is on-prem ETL infrastructure and pipeline craftsmanship; a dashboard is an eventual extra. They asked repeatedly to keep scope realistic and avoid being overwhelmed by the number of possible APIs and tools.

## Infrastructure thread
The user already owns a Dell XPS 15 9510 whose display does not work but which works through an external monitor; it has about 32 GB RAM and 1 TB storage. They repurposed it as a Windows 11 SQL Server host. Development takes place on a MacBook and Windows desktop, not primarily on the XPS. Both machines can access the server. An initial hostname test to port 1433 from Mac timed out, but an explicit IPv4 Tailscale address with `nc -4` succeeded. They also tested server access while Windows remained at the login screen. Do not confuse SQL availability with fully tested unattended ETL job execution.

## Planning thread
A V1 guide intentionally limited the project to two sources: Hormuz Ship Monitor crossings/estimated flows and US EIA daily Brent/WTI prices. V1 should ultimately include two ETL pipelines, SQL Server raw and normalized storage, scheduling, logging, retry/deduplication, and one daily analytical dataset. Exploratory/long-term ideas included additional maritime, geopolitical and energy sources, email alerts, free dashboard alternatives, and advanced features; these were deferred. The user has not committed to implementing any of those extra ideas.

## Phase sequencing thread
- Phase 1: server infrastructure and remote connectivity — reported complete.
- Phase 2: project repository, source exploration, initial data modeling and manual ETL — current.
- Phase 3: controlled XPS deployment, automation, CI/CD considered later.
- Phase 4: reliability/monitoring enhancements.
- Phase 5: analytical dashboards.
The user pushed back on introducing CI/CD before trying the API and writing a small pipeline; the recommendation was to prototype first and layer automation on later.

## Database thread
As of the handoff, no project SQL database or tables exist. The assistant advised exploring API payloads first. `OilAnalytics` and `PersonalDW` were both proposed in different contexts, and candidate schema layers were discussed, but **none is a settled implementation fact**.

## Git/documentation thread
User wanted to create a repository before developing code and preserve scope/infrastructure PDFs. The recommended GitHub name became `oil-data-pipeline` (rather than `personal-oil-etl` or a Strait-specific repo). In a separate Git interaction, the user ran `git init` in `~/Documents/oil-data-pipeline`, initially creating the `master` branch and asking how to make it `main`. Codex should check the repo's current Git state instead of initializing or renaming blindly. PDFs can be kept as reference, while Markdown and `AGENTS.md` provide the most practical everyday Codex context.

## Collaboration preference
Explain actions, rationale, and next steps; prefer focused increments. Avoid inventing unverified SQL structures or over-engineering. It is okay to propose a direction but label proposals clearly. Keep the project educational: user should understand each decision rather than just accept a giant generated framework.

## A useful first Codex prompt
> Read `AGENTS.md` and all Markdown files in `docs/`. We are starting Phase 2A. Before writing any SQL, propose the smallest Python exploration script for the Hormuz recent-crossings and/or daily-crossings endpoints, explain how to inspect its JSON response safely, and list exactly what we need to learn before choosing a database/table schema. Do not add schedulers or CI/CD.

## Gaps that must be rechecked
The base URL and present availability of APIs, exact API response schema, SQL Server edition/authentication, exact database connection configuration, GitHub remote, and whether source PDFs are already committed are not independently confirmed by this handoff.
