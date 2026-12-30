# Notes

Scratchpad for quick thoughts, observations, and things to figure out later. Move stuff to the right doc or delete when done.
  
---
## Potential fields to add
- add `detected_at_cst` in the database for all events, so we can query by CST instead of UTC (crossings, etc.)
    - should this be done in the script, or as a sql stored procedure?


## Do records change after first load? (open, see data-sources.md)
- Target load is insert-where-not-exists, so `tgt_crossings` only keeps the first-seen version of each `crossing_id`. No upsert logic.
- Experiment: pull the API (don't load), join to `tgt_crossings` on `crossing_id` (overlapping IDs only), count rows that differ per field. Watch `last_seen_zone`, `transit_path`, `gap_hours`, and other status/estimate fields.
    - No differences, even on older rows → records are stable, keep insert-if-new.
    - Some fields differ → note which fields and how old the rows are, then decide: upsert (latest value) vs keep first-seen on purpose. Record in decisions.md.
- Note: a single `hours=48` pull only overlaps ~1 day of stored rows. To test older rows, temporarily pull a larger window (up to `hours=720`) for the comparison only.

## GitHub Actions stuck at "Waiting for a runner" (2026-12-30, resolved)
- **Resolved the same day:** after the budget change and the payment authorization, queued runs started on their own (Hello World ran ~4h50m after it was queued). A support ticket was also filed; close it or reply that it's resolved.
- A private repo on the same account was stuck too, which confirmed it was account-wide (billing), not this repo or its YAML.
- Symptom: `hello.yml` on a **public** repo, `runs-on: ubuntu-latest`, queued for hours at "Waiting for a runner to pick up this job". No error.
- Ruled out: YAML (job log shows it parsed and scheduled), repo Actions settings (enabled, all actions allowed), githubstatus.com (operational), self-hosted label mix-up (no runners registered).
- Cause found: all account **budgets** were $0 with "stop usage" on, showing **"Usage blocked"** (GitHub shows $0 of $0 as 100% used). This can block Actions even when public-repo runners cost nothing.
- Fix applied: raised the **Actions** budget to $1 (stop usage still on), also Git LFS. Left Packages, Codespaces and AI credits at $0.
- Then a pending charge appeared at the bank: an **authorization hold** (a card check, reversed later). GitHub's help says the billing lock lifts automatically once the authorization succeeds, which can take **up to 24 hours**.
- Next: if runs are still queued ~24h after the hold appeared, open a ticket (Support → Billing and payments → Payment method authorization → GitHub Actions or Packages). Include the run URL.
- Lesson for future repos: check **Settings → Billing and licensing → Budgets and alerts** first if a hosted-runner job never starts.

## Glances
Create a dedicated Conda environment (`env`) for Glances, an open-source, cross-platform system monitoring tool that provides real-time visibility into CPU utilization, memory usage, disk capacity, network activity, and running processes. Its web-based interface presents a terminal-style dashboard with a dark background, monospace text, and color-coded metrics, enabling remote server monitoring without requiring a remote desktop connection.

## New field mechanism
- add logging logic to record when a new field is added from the API, that is not in the DB yet
    - could be a simple log file or a table in the DB
    - useful for tracking schema changes over time