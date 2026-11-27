# Data sources

Field definitions are in [data-dictionary.md](data-dictionary.md). Design decisions are in [decisions.md](decisions.md).

## Hormuz Ship Monitor

API: [https://hormuz.data-tracking.net](https://hormuz.data-tracking.net/api-docs)\
About & Methodology: [https://hormuz.data-tracking.net/about](https://hormuz.data-tracking.net/about)

| Endpoint | Contents | V1 Role |
|----------|----------|---------|
| `/api/crossings?hours=N` | Recent strait crossings with ship details | **Primary ingest** (uses `hours=48`) |
| `/api/crossings/daily?days=N` | Daily crossing totals/directions | Exploration |
| `/api/crossings/by_type?hours=N` | Crossings by ship category | Exploration |
| `/api/oil_export/daily?days=N` | Daily oil-export estimates | Relevant to V1 |
| `/api/gas_export/daily?days=N` | Daily gas-export estimates | Future |
| `/api/ships` | Active ships and latest positions | Defer |
| `/api/ships/directory` | Tracked vessel directory | Future dimension |
| `/api/ships/by_zone` | Ships by zone/category | Exploration |
| `/api/ships/daily?days=N` | Daily unique ship counts | Exploration |
| `/api/summary?hours=N` | Dashboard metrics | Reference |
| `/api/bypass?hours=N` | Export/bypass activity | Future |

### Provider facts

Source: `/api-docs` and `/llms.txt`

- AIS transponder data, polled every 30 minutes
- Crossings retained since March 2026
- Time windows capped at 720 hours / 30 days (silently reduced, not rejected)
- `?format=csv` supported on crossings, daily, oil/gas export endpoints
- No paging, no numeric rate limit ("keep request rates reasonable")
- License: CC BY 4.0, attribution to hormuz.data-tracking.net

### Observed behavior (2026-11-07)

Sample: `/api/crossings?hours=24`, 16 rows

- JSON response is a list of crossing records; 15 fields per record
- `crossing_id` not ordered by `detected_at`
- `detected_at` clusters at :01/:31 past the hour → likely poll time, not crossing time
- CSV output loses type and null information

**Hours window test** (run ~22:27 UTC):

| `hours` | rows | oldest `detected_at` | rows older than window |
|---------|------|----------------------|------------------------|
| 1 | 1 | 8.8h ago | 1 |
| 6 | 2 | 8.8h ago | 1 |
| 12 | 8 | 27.1h ago | 2 |
| 24 | 16 | 68.3h ago | 2 |
| 48 | 58 | 68.3h ago | 5 |

The `hours` parameter filters on record creation time, not `detected_at`. Crossings can appear ≥44h after detection; late rows had long `gap_hours` (47.5, 99.5), suggesting vessels reappearing after AIS gaps.

### Open questions

- Do existing `crossing_id` values change between pulls? (Comparison plan in `notes.md`.)
- Meaning of `outside` zone and `gap_hours`

## EIA Market Prices

API: [https://www.eia.gov/opendata/](https://www.eia.gov/opendata/)

Daily Brent (`RBRTE`) and WTI (`RWTC`) series. API route and authentication pending live verification.
