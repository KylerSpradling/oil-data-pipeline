# Oil Data Pipeline

A personal, on-premises data engineering project to learn how to design, ingest, validate, store, operate, and eventually analyze oil/maritime datasets using Python and Microsoft SQL Server.

**Status:** Phase 1 infrastructure complete; Phase 2 source discovery and first ETL prototype underway (as of 2026-11-07). No project SQL database or tables yet.

## Architecture at a glance
Public maritime / EIA API → Python ETL (developed on MacBook or Windows desktop; eventually runs on XPS) → Microsoft SQL Server on Dell XPS 9510 → future analysis/visualization.

## Start here
- [`AGENTS.md`](AGENTS.md): instructions for VS Code Codex.
- [`docs/project-scope.md`](docs/project-scope.md): V1 scope and exclusions.
- [`docs/architecture.md`](docs/architecture.md): actual setup vs proposed design.
- [`docs/data-sources.md`](docs/data-sources.md): candidate source endpoints, exploration questions and observed API behavior.
- [`docs/data-dictionary.md`](docs/data-dictionary.md): field definitions (documented vs inferred).
- [`docs/next-steps.md`](docs/next-steps.md): high-level plan from exploration to the first SQL load.
- [`docs/decisions.md`](docs/decisions.md): decision log and unresolved design choices.
- [`docs/roadmap.md`](docs/roadmap.md): completed infrastructure and next deliverables.
- [`docs/codex-handoff.md`](docs/codex-handoff.md): context from earlier ChatGPT planning discussions and prompt to start with.

## Quick start for Codex
Open this repository folder in VS Code and ask Codex: “Read AGENTS.md and docs before proposing code. Help me begin Phase 2 by exploring one Hormuz endpoint in Python. Do not create SQL objects until we inspect the response.”

This handoff captures relevant decisions, not a verbatim export of every prior conversation. Place original project guides/PDFs under `docs/reference/` if available; no PDFs are included in this package.
