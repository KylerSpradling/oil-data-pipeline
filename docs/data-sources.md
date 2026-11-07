# Data sources and exploration plan

All paths below reflect previously discussed source API descriptions. Base URL, current endpoint behavior, payload fields, rate limits, history coverage, and availability must be verified against the actual provider before implementation.

## Maritime: Hormuz Ship Monitor
Previously identified public JSON endpoints:

| Endpoint | Intended contents | Role |
|---|---|---|
| `/api/summary?hours=24` | summary dashboard metrics | optional reference |
| `/api/crossings?hours=24` | recent strait crossings with ship details | main V1 ingest candidate |
| `/api/crossings/by_type?hours=24` | crossings by ship category | exploration |
| `/api/crossings/daily?days=30` | daily crossing totals/directions | easy first exploration candidate |
| `/api/ships` | active ships and latest positions | defer until record identity/snapshot needs are understood |
| `/api/ships/by_zone` | ships by zone/category | exploration |
| `/api/ships/directory` | tracked vessel directory | potential future dimension |
| `/api/ships/daily?days=30` | daily unique ship counts | exploration |
| `/api/oil_export/daily?days=30` | daily oil-export estimates | relevant to V1 analysis |
| `/api/gas_export/daily?days=30` | daily gas-export estimates | possible future |
| `/api/bypass?hours=24` | export/bypass activity | future exploration |

The source description also mentioned `?format=csv` for several series. Do not assume every endpoint supports it.

## Market prices: US EIA
The frozen V1 guide called for **daily Brent (`RBRTE`) and WTI (`RWTC`)** series. The API route/authorization is intentionally unspecified here pending live verification. Avoid guessing at schema or date semantics.

## Questions to answer before table design
1. What are actual JSON top-level and nested fields? Are there nulls and inconsistent types?
2. Is each row a crossing event, vessel snapshot, daily aggregate, or an estimate?
3. What IDs or combinations of fields uniquely identify records? Does the endpoint return corrected historical records?
4. What are timezone, event date, units, vessel categories, direction, estimated flow definitions?
5. What history, pagination, rate limits, response codes and request parameters are supported?
6. Can rerunning a request create duplicates? How should backfills and late revisions work?
7. How can API counts and totals be reconciled with ingested SQL records?

## Initial exploration protocol
- Make a single small request in Python; print status, content type, JSON type, top-level keys, and a *redacted* small sample.
- Document observation and units in this file; avoid defining SQL columns from assumptions.
- Compare recent event-level feed with daily aggregate endpoint before choosing the first ingestion path.
- Do not persist large volumes of API data in Git.

### Observed behavior (2026-11-07)
Sources: provider docs at `/api-docs` and `/llms.txt` (**Doc**), and one sample pull of `/api/crossings?hours=24` (**Obs**).

**Provider facts (Doc)**
- Base URL: `https://hormuz.data-tracking.net`
- Data from AIS transponders, polled every 30 minutes, 24/7.
- Crossings retained since tracking began (March 2026).
- Time windows capped at 720 hours / 30 days; larger values are silently reduced, not rejected.
- `?format=csv` supported on `/api/crossings`, `/api/crossings/daily`, `/api/oil_export/daily`, `/api/gas_export/daily`, `/api/ships/daily`.
- No paging documented. No numeric rate limit; "keep request rates reasonable."
- Zones: Persian Gulf lat 23.5–30.24, lon 47.36–56.15; Gulf of Oman lat 22.4–26.09, lon 56.3–60.89.
- License: CC BY 4.0, attribution to hormuz.data-tracking.net.
- No official field definitions published → see `data-dictionary.md`.

**Sample observations (Obs)**
- JSON response is a list of crossing records; 15 fields per record.
- A `hours=24` request returned rows with `detected_at` on Nov 5 and Nov 6. The window may filter on a different timestamp, or records may arrive late.
- `crossing_id` is not ordered by `detected_at`.
- `detected_at` values cluster at :01 / :31 past the hour, and several rows share identical timestamps → likely poll time, not actual crossing time.
- CSV output loses type and null information (blank vs null indistinguishable).

**Implications**
- History older than 720 hours can't be re-pulled from the source.
- Incremental loads cannot rely on "max detected_at" or "max crossing_id" alone.

**Open questions**
- What timestamp does `hours` filter on?
- Do existing `crossing_id` values change between pulls?
- Are blanks in JSON `null`, `""`, or missing keys?
- Meaning of `outside` zone and `gap_hours`.
