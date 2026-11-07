# Data dictionary

Legend — **Doc**: stated in provider docs. **Obs**: observed in samples (date). **Inf**: inferred, unconfirmed.

## Hormuz Ship Monitor — `GET /api/crossings`
- Source: https://hormuz.data-tracking.net/api-docs (no official field definitions published)
- License: CC BY 4.0, attribute hormuz.data-tracking.net (Doc)
- Collection: AIS, polled every 30 min (Doc). History since March 2026 (Doc).
- Window: `hours` max 720; larger values silently capped (Doc). No paging documented.
- Grain: one row per detected strait crossing (Inf)

| Field | Type (obs) | Nullable | Meaning | Basis | Notes |
|---|---|---|---|---|---|
| crossing_id | int | no | Source crossing ID | Inf | Candidate key; not ordered by time |
| detected_at | ISO-8601 UTC, µs | no | Detection time | Inf | Clusters on :01/:31 → likely poll time |
| direction | text | no | inbound / outbound | Obs | inbound = gulf_of_oman → persian_gulf |
| first_seen_zone | text | ? | Zone before crossing | Obs | persian_gulf, gulf_of_oman, outside |
| last_seen_zone | text | ? | Zone after crossing | Obs | same values |
| gap_hours | decimal | ? | Hours between sightings? | Inf | 0.5–354 observed |
| transit_path | text | ? | Side of strait | Doc/Obs | iran, oman, unidentified |
| mmsi | int | ? | Vessel ID | Inf | 6–8 digits; real MMSI is 9 |
| ship_name | text | ? | Vessel name | Obs | Can be numeric (e.g. "25399") |
| ship_type | int | ? | Coarse type code | Inf | 2,3,7,8 seen |
| ship_category | text | ? | Type label | Obs | |
| flag | char(2) | ? | Flag country code | Inf | |
| dwt | decimal | yes | Deadweight (tonnes?) | Inf | Blanks seen |
| length | decimal | ? | Length (metres?) | Inf | |
| destination | text | yes | AIS free-text destination | Obs | Dirty; cleaning rules TBD |
| first_seen_zone | text | ? | Zone before crossing | Obs | persian_gulf, gulf_of_oman, outside. `outside` = position in neither documented zone box (Inf); lon 56.15–56.3 gap is roughly the strait itself. Sample `outside` rows had large gap_hours (99.5, 354). |

## Open questions
- Is a blank in JSON `null`, `""`, or a missing key?
- What timestamp does `hours` filter on? (Nov 5–6 rows appeared in a 24h request)
- Can a crossing_id's values change between pulls?
