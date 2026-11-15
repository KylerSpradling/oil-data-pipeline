# Data dictionary

Legend — **Doc**: stated in provider docs. **Obs**: observed in samples (date). **Inf**: inferred, unconfirmed. `?` = not yet known.

## Hormuz Ship Monitor — `GET /api/crossings`
- Source: https://hormuz.data-tracking.net/api-docs and `/llms.txt`. No official field definitions are published. Provider facts and API behavior (license, polling, window cap, late arrivals) are in `data-sources.md`.
- Grain: one row per detected strait crossing (Inf).
- Sample basis: one `hours=24` pull, 16 rows, 2026-11-07.

| Field | Type (obs) | Nullable | Meaning | Basis | Notes |
|---|---|---|---|---|---|
| crossing_id | int | no | Source crossing ID | Inf | Candidate key; not ordered by time |
| detected_at | ISO-8601 UTC, microseconds | no | Detection time | Inf | Clusters on :01/:31 → likely poll time. Can be ≥44h earlier than when the record appears in the API. Renamed to `detected_at_utc` in staging/target tables. |
| direction | text | ? | inbound / outbound | Obs | inbound = gulf_of_oman → persian_gulf |
| first_seen_zone | text | ? | Zone before crossing | Obs | persian_gulf, gulf_of_oman, outside. See zone note below |
| last_seen_zone | text | ? | Zone after crossing | Obs | Same values |
| gap_hours | decimal | ? | Hours between sightings? | Inf | 0.5–354 observed; large values seen on late-arriving and `outside` rows |
| transit_path | text | ? | Side of strait | Doc/Obs | iran, oman, unidentified ("by path (Oman or Iran side)") |
| mmsi | int | ? | Ship ID | Obs | Not a real MMSI; appears to be an internal ship ID (matches MarineTraffic ship ID) |
| ais_mmsi | int | ? | Actual MMSI | Obs | 9-digit Maritime Mobile Service Identity; the true vessel identifier |
| ship_name | text | ? | Vessel name | Obs | Can be numeric (e.g. "25399") |
| ship_type | int | ? | Coarse type code | Inf | 2 fishing, 3 special/tug, 7 cargo, 8 tanker (roughly AIS groups) |
| ship_category | text | ? | Type label | Obs | e.g. Oil/Chemical Tanker, Bulk Carrier, Landing Craft |
| flag | char(2) | ? | Flag country code | Inf | KM, MH, IR, PA, … Renamed to `country` in staging/target tables. |
| dwt | decimal | yes | Deadweight (tonnes?) | Inf | Blanks seen |
| length | decimal | ? | Length (metres?) | Inf | Renamed to `length_meters` in staging/target tables. |
| destination | text | yes | AIS free-text destination | Obs | Dirty: `0`, `CLASS B`, `FOR ORDER`, `U.A.E` / `AUH UAE`. `0` and `CLASS B` → NULL in the transform (see `decisions.md`) |

### Zone note
The provider documents two zone boxes (Doc, `/llms.txt`): Persian Gulf lat 23.5–30.24, lon 47.36–56.15; Gulf of Oman lat 22.4–26.09, lon 56.3–60.89. `outside` most likely means a position in neither box (Inf). The lon 56.15–56.3 gap is roughly the strait itself. Both sample `outside` rows had large `gap_hours` (99.5, 354). Crossing records contain no coordinates.

## Open questions
- Can a `crossing_id`'s values change between pulls?
- Confirm units for `dwt`, `length`, `gap_hours`.
- Confirm meaning of `outside` (check `/api/ships` positions, or ask the provider).
