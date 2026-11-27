# Notes

Scratchpad for quick thoughts, observations, and things to figure out later. Move stuff to the right doc or delete when done.

---

- add detected_at_cst in the database for all events, so we can query by CST instead of UTC (crossings, etc.)
    - should this be done in the script, or as a sql stored procedure?


## Ship identifiers
- mmsi — the site's ship id; it does not change for a ship, and /api/ship/history takes it
- ais_mmsi — the ship's 9-digit AIS MMSI, in /api/ships, /api/ships/directory and /api/crossings rows; null when the ship has not broadcast a valid one (about 2% of ships seen in the last 15 days, mostly fishing boats, buoys and other small craft). Several ships can report the same AIS MMSI, so use mmsi as the key

## XPS-SERVER notes
- Established SMB share for ETL Logs.
- Now log files are able to be seen from multiple machines, including the MacBook and Windows desktop.q