# Notes

Scratchpad for quick thoughts, observations, and things to figure out later. Move stuff to the right doc or delete when done.
  
---

- add detected_at_cst in the database for all events, so we can query by CST instead of UTC (crossings, etc.)
    - should this be done in the script, or as a sql stored procedure?


## Ship identifiers
- mmsi — the site's ship id; it does not change for a ship, and /api/ship/history takes it
- ais_mmsi — the ship's 9-digit AIS MMSI, in /api/ships, /api/ships/directory and /api/crossings rows; null when the ship has not broadcast a valid one (about 2% of ships seen in the last 15 days, mostly fishing boats, buoys and other small craft). Several ships can report the same AIS MMSI, so use mmsi as the key

## Schedule timing (discussed 2026-11-27)
- Task Scheduler runs `load_crossings` daily at **07:30 local time** (decision row 2026-11-27). Provider polls every 30 min; `detected_at` clusters at :01/:31 UTC.
- US time zones differ from UTC by whole hours, so 07:30 local is :30 in UTC too, which is 1 minute before the :31 poll. Not a correctness issue (next run picks it up). Optional: move to ~:45 for a buffer.
- Daylight saving shifts the UTC run time by 1h twice a year (23h/25h gap). Fine with the `hours=48` window.
- Correctness depends on the `hours=48` overlap + dedup on `crossing_id`, not on the exact run minute. 2+ consecutive missed days still leave a gap (see decisions.md 2026-11-14).

## Do records change after first load? (open, see data-sources.md)
- Target load is insert-where-not-exists, so `tgt_crossings` only keeps the first-seen version of each `crossing_id`. No upsert logic.
- Experiment: pull the API (don't load), join to `tgt_crossings` on `crossing_id` (overlapping IDs only), count rows that differ per field. Watch `last_seen_zone`, `transit_path`, `gap_hours`, and other status/estimate fields.
    - No differences, even on older rows → records are stable, keep insert-if-new.
    - Some fields differ → note which fields and how old the rows are, then decide: upsert (latest value) vs keep first-seen on purpose. Record in decisions.md.
- Note: a single `hours=48` pull only overlaps ~1 day of stored rows. To test older rows, temporarily pull a larger window (up to `hours=720`) for the comparison only.

## In progress (left off 2026-11-27): configurable log folder
**Goal:** same code on every machine. XPS scheduled runs log to the SMB share folder; dev machines log to the repo `logs/`. Only `.env` differs.

**Decided**
- XPS `.env` uses the *local* XPS path, not the `\\...` share path (write locally, view remotely).
- One shared root on the XPS, one folder per project: `SERVER_LOG=C:\ETL\logs\oil-data-pipeline`.
- Dev machines leave `SERVER_LOG` out → fall back to `ROOT_DIR / "logs"`.
- Skip `.strip()` and a helper function for now (not worth it yet).

**Where the code is** (`src/load_crossings.py`, ~line 14)
- `LOG_DIR = Path(CONFIG.get('SERVER_LOG', ROOT_DIR / "logs"))` handles key missing + key set (`Path()` needed because `.env` values are always `str`).
- Rough `if` block for the blank case doesn't work yet:
    - result isn't assigned to anything
    - uses `is ""` → should be `==` or `if not value:`
    - `"Logs"` vs `"logs"`: fallback written twice → give the fallback its own name
    - runs after `LOG_DIR` is already set → check the raw value before converting

**Next steps**
1. Finish blank handling: pick the `if` version or the `or` version.
2. Keep `LOG_DIR.mkdir(...)` after the final choice.
3. Log the resolved `LOG_DIR` early in `main()`.
4. Test on desktop: no `SERVER_LOG` / `SERVER_LOG=C:/temp/test_logs` / `SERVER_LOG=` (remove the test line after).
5. Commit, push, `git pull --ff-only` on XPS; run the task manually; check Last Run Result `0x0` and that the log shows up on the share from the Mac.
6. Docs: decision row (log location + share + read-only `logreader`), close "logging paths" in Open decisions, roadmap checkbox, `.env.example` (doesn't exist yet).

**Loose ends**
- Clear outputs in `notebook/test.ipynb` (they show the DB password); consider ignoring notebooks or always clearing before commit. Consider changing the `etl_admin` password.
- `.bat` exit code: does a failed run show non-`0x0` in Task Scheduler? (`exit /b %ERRORLEVEL%`)
- Task Scheduler settings: "Stop the task if it runs longer than" + Enable All Tasks History.
- Later: dedicated low-privilege account for the scheduled task (currently runs as admin).

## Glances
Create a dedicated Conda environment (`env`) for Glances, an open-source, cross-platform system monitoring tool that provides real-time visibility into CPU utilization, memory usage, disk capacity, network activity, and running processes. Its web-based interface presents a terminal-style dashboard with a dark background, monospace text, and color-coded metrics, enabling remote server monitoring without requiring a remote desktop connection.