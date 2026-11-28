# Notes

Scratchpad for quick thoughts, observations, and things to figure out later. Move stuff to the right doc or delete when done.
  
---
## Potential fields to add
- add `detected_at_cst` in the database for all events, so we can query by CST instead of UTC (crossings, etc.)
    - should this be done in the script, or as a sql stored procedure?


## Ship identifiers
- mmsi — the site's ship id; it does not change for a ship, and /api/ship/history takes it
- ais_mmsi — the ship's 9-digit AIS MMSI, in /api/ships, /api/ships/directory and /api/crossings rows; null when the ship has not broadcast a valid one (about 2% of ships seen in the last 15 days, mostly fishing boats, buoys and other small craft). Several ships can report the same AIS MMSI, so use mmsi as the key

## Do records change after first load? (open, see data-sources.md)
- Target load is insert-where-not-exists, so `tgt_crossings` only keeps the first-seen version of each `crossing_id`. No upsert logic.
- Experiment: pull the API (don't load), join to `tgt_crossings` on `crossing_id` (overlapping IDs only), count rows that differ per field. Watch `last_seen_zone`, `transit_path`, `gap_hours`, and other status/estimate fields.
    - No differences, even on older rows → records are stable, keep insert-if-new.
    - Some fields differ → note which fields and how old the rows are, then decide: upsert (latest value) vs keep first-seen on purpose. Record in decisions.md.
- Note: a single `hours=48` pull only overlaps ~1 day of stored rows. To test older rows, temporarily pull a larger window (up to `hours=720`) for the comparison only.

## Glances
Create a dedicated Conda environment (`env`) for Glances, an open-source, cross-platform system monitoring tool that provides real-time visibility into CPU utilization, memory usage, disk capacity, network activity, and running processes. Its web-based interface presents a terminal-style dashboard with a dark background, monospace text, and color-coded metrics, enabling remote server monitoring without requiring a remote desktop connection.