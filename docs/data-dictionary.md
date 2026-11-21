# Data dictionary

**Legend:** Doc = provider docs, Obs = observed in samples, Inf = inferred, ? = unknown

## `/api/crossings`

Grain: one row per detected strait crossing. Sample: 16 rows, 2026-11-07.

| Field | Type | Nullable | Meaning | Basis | Notes |
|-------|------|----------|---------|-------|-------|
| crossing_id | int | no | Source crossing ID | Obs | Candidate key; not ordered by time |
| detected_at | ISO-8601 UTC | no | Detection time | Obs | Clusters on :01/:31 → poll time. Renamed to `detected_at_utc` |
| direction | text | no | inbound / outbound | Obs | inbound = gulf_of_oman → persian_gulf |
| first_seen_zone | text | no | Zone before crossing | Obs | persian_gulf, gulf_of_oman, outside |
| last_seen_zone | text | ? | Zone after crossing | Obs | Same values |
| gap_hours | decimal | no | Hours between sightings? | Obs | 0.5–354 observed |
| transit_path | text | no | Side of strait | Doc/Obs | iran, oman, unidentified |
| mmsi | int | no (Obs) | Internal ship ID | Doc | Not a real MMSI; matches MarineTraffic ship ID (Obs). Renamed to `hsm_ship_id` |
| ais_mmsi | text| yes | Actual MMSI | Doc/Obs | 9-digit Maritime Mobile Service Identity; sent as a JSON string. Null when not broadcast; can be shared by several ships, so not a key. Renamed to `mmsi`|
| ship_name | text | ? | Vessel name | Obs | Can be numeric (e.g. "25399") |
| ship_type | int | ? | Coarse type code | Inf | 2=fishing, 3=special/tug, 7=cargo, 8=tanker |
| ship_category | text | ? | Type label | Obs | e.g. Oil/Chemical Tanker, Bulk Carrier |
| flag | char(2) | ? | Flag country code | Inf | Renamed to `country` |
| dwt | decimal | yes | Deadweight tonnes | Doc | Blanks seen |
| length | decimal | ? | Length (metres?) | Inf | Renamed to `length_meters` |
| destination | text | yes | AIS free-text destination | Obs | `0` and `CLASS B` → NULL |

### Zone coordinates

From `/llms.txt`:
- **Persian Gulf:** lat 23.5–30.24, lon 47.36–56.15
- **Gulf of Oman:** lat 22.4–26.09, lon 56.3–60.89
- **outside:** position in neither box (lon 56.15–56.3 gap is the strait)
