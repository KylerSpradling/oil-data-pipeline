# Data dictionary

Legend — **Doc**: stated in provider docs. **Obs**: observed in samples (date). **Inf**: inferred, unconfirmed. `?` = not yet known.

## Hormuz Ship Monitor — `GET /api/crossings`
- Source: https://hormuz.data-tracking.net/api-docs and `/llms.txt`. No official field definitions are published.
- License: CC BY 4.0, attribute hormuz.data-tracking.net (Doc).
- Collection: AIS, polled every 30 min (Doc). History since March 2026 (Doc).
- Window: `hours` max 720; larger values silently capped (Doc). No paging documented. `hours` does not filter on `detected_at` (Obs 2026-11-07).
- Grain: one row per detected strait crossing (Inf).
- Sample basis: one `hours=24` pull, 16 rows, 2026-11-07.

| Field | Type (obs) | Nullable | Meaning | Basis | Notes |
|---|---|---|---|---|---|
| crossing_id | int | no | Source crossing ID | Inf | Candidate key; not ordered by time |
| detected_at | ISO-8601 UTC, microseconds | no | Detection time | Inf | Clusters on :01/:31 → likely poll time. Can be ≥44h earlier than when the record appears in the API |
| direction | text | ? | inbound / outbound | Obs | inbound = gulf_of_oman → persian_gulf |
| first_seen_zone | text | ? | Zone before crossing | Obs | persian_gulf, gulf_of_oman, outside. See zone note below |
| last_seen_zone | text | ? | Zone after crossing | Obs | Same values |
| gap_hours | decimal | ? | Hours between sightings? | Inf | 0.5–354 observed; large values seen on late-arriving and `outside` rows |
| transit_path | text | ? | Side of strait | Doc/Obs | iran, oman, unidentified ("by path (Oman or Iran side)") |
| mmsi | int | ? | Vessel ID | Inf | Never 9 digits (real MMSI is always 9); appears to match MarineTraffic ship ID |
| ship_name | text | ? | Vessel name | Obs | Can be numeric (e.g. "25399") |
| ship_type | int | ? | Coarse type code | Inf | 2 fishing, 3 special/tug, 7 cargo, 8 tanker (roughly AIS groups) |
| ship_category | text | ? | Type label | Obs | e.g. Oil/Chemical Tanker, Bulk Carrier, Landing Craft |
| flag | char(2) | ? | Flag country code | Inf | KM, MH, IR, PA, … Renamed to `country` in staging/target tables. |
| dwt | decimal | yes | Deadweight (tonnes?) | Inf | Blanks seen |
| length | decimal | ? | Length (metres?) | Inf | |
| destination | text | yes | AIS free-text destination | Obs | Dirty: blank, `0`, `CLASS B`, `FOR ORDER`, `U.A.E` / `AUH UAE`. Cleaning rule proposed in `decisions.md` |

### Zone note
The provider documents two zone boxes (Doc, `/llms.txt`): Persian Gulf lat 23.5–30.24, lon 47.36–56.15; Gulf of Oman lat 22.4–26.09, lon 56.3–60.89. `outside` most likely means a position in neither box (Inf). The lon 56.15–56.3 gap is roughly the strait itself. Both sample `outside` rows had large `gap_hours` (99.5, 354). Crossing records contain no coordinates.

## Open questions
- Is a blank in JSON `null`, `""`, or a missing key?
- Can a `crossing_id`'s values change between pulls?
- Confirm units for `dwt`, `length`, `gap_hours`.
- Confirm meaning of `outside` (check `/api/ships` positions, or ask the provider).
