# Next steps — from exploration to first SQL load

**Written:** 2026-11-07. A high-level plan, not a commitment. Details live in `data-sources.md`, `data-dictionary.md` and `decisions.md`.

## Where we are
- Hormuz `/api/crossings` explored and profiled; field meanings documented (some inferred).
- Key finding: `hours` doesn't filter on `detected_at`, and records can arrive ≥44h late. Simple pull-and-append isn't safe; the proposed pattern is look-back window + `MERGE` on `crossing_id`.
- Still unknown: how late records arrive in practice, and whether existing records ever change.

## Idea: load to learn
Some open questions are easiest to answer by keeping several days of pulls in SQL Server and querying them. The first load is therefore an **append-only pull log**, not the final table. Keeping every pull, duplicates included, is the point.

| Column | Purpose |
|---|---|
| all 15 API fields | as received (text is fine for now) |
| `pulled_at_utc` | when the script made the request |
| `hours_requested` | which window was asked for |

Primary key: `(crossing_id, pulled_at_utc)`, one row per crossing per pull.

This pull log is effectively a raw layer: an append-only record of everything the API sent.

## Steps
1. **Write up and commit today's findings.** (Docs updated 2026-11-07; commit pending.)
2. **Choose a database name** (`OilAnalytics`, or a scratch DB for exploration) and **test a Python → SQL Server connection** with `SELECT 1`. Connection settings in `.env` (gitignored); pick a driver (`pyodbc` or SQLAlchemy).
3. **Create the pull-log table** and load one pull.
4. **Run manually a few times a day for 3–5 days.** No scheduler yet.
5. **Query the pull log** to answer:
   - How long after `detected_at` does a crossing first appear? → sets the look-back window.
   - Does any `crossing_id` come back with different values? → decides whether `MERGE` needs an UPDATE branch.
6. **Design the deduplicated target table and the `MERGE`** using what the pull log showed. Record the decisions.

## Not yet
Scheduling, retries, EIA ingestion, the analytical view, CI/CD. These come after the manual load works and is understood.

## Housekeeping
- Keep extracts (`.csv`, `.xlsx`) in `data/` or `output/` (gitignored) and check `git status` before committing.
- Exploration scripts run under Anaconda for now; set up a venv + `requirements.txt` before anything runs on the XPS.
