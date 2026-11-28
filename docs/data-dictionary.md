# Data dictionary

**Basis legend:** Doc = provider docs · Obs = observed in samples · Inf = inferred · ? = unknown

---

## `/api/crossings` → `stg_crossings` / `tgt_crossings`

| | |
|---|---|
| **Grain** | One row per detected strait crossing |
| **Key** | `crossing_id` (primary key on `tgt_crossings`; not ordered by time) |
| **Pull** | `GET /api/crossings?hours=48`, daily |
| **Load** | Staging: `TRUNCATE` + `INSERT`. Target: insert where `crossing_id` doesn't already exist |
| **Profiled from** | 16-row sample, 2026-11-07 |

### 1. Field mapping

How each API field becomes a stored column. Transforms happen in Python (`transform_crossings` in `src/load_crossings.py`) before loading.

| API field | Stored column | Transform |
|---|---|---|
| `crossing_id` | `crossing_id` | — |
| `detected_at` | `detected_at_utc` | **Renamed.** Parsed to a UTC datetime |
| `direction` | `direction` | — |
| `first_seen_zone` | `first_seen_zone` | `_` → space, title case (`persian_gulf` → `Persian Gulf`) |
| `last_seen_zone` | `last_seen_zone` | `_` → space, title case |
| `gap_hours` | `gap_hours` | — |
| `transit_path` | `transit_path` | Title case (`iran` → `Iran`) |
| `mmsi` | `hsm_ship_id` | **Renamed.** It's the site's own ship ID, not a real MMSI |
| `ais_mmsi` | `mmsi` | **Renamed.** This is the real AIS MMSI |
| `ship_name` | `ship_name` | — |
| `ship_type` | `ship_type` | — |
| `ship_category` | `ship_category` | — |
| `flag` | `country` | **Renamed** |
| `dwt` | `dwt` | — |
| `length` | `length_meters` | **Renamed.** Unit is inferred |
| `destination` | `destination` | `0` and `CLASS B` → NULL |
| *(none)* | `load_date` | Added by SQL Server: `DEFAULT GETDATE()` at insert |

Any API field not in `COLS_TO_KEEP` is dropped, so new fields from the provider don't break the load.

### 2. API fields (source)

What the provider sends, using the API's original field names.

| API field | JSON type | Nullable | Meaning | Basis | Notes |
|---|---|---|---|---|---|
| `crossing_id` | int | no | Source crossing ID | Obs | Not ordered by time |
| `detected_at` | ISO-8601 UTC string | no | Detection time | Obs | Clusters on :01 / :31, so it reflects the provider's poll time |
| `direction` | text | no | `inbound` / `outbound` | Obs | inbound = Gulf of Oman → Persian Gulf |
| `first_seen_zone` | text | no | Zone before the crossing | Obs | `persian_gulf`, `gulf_of_oman`, `outside` |
| `last_seen_zone` | text | ? | Zone after the crossing | Obs | Same values as `first_seen_zone` |
| `gap_hours` | decimal | no | Hours between sightings? | Obs | 0.5–354 observed |
| `transit_path` | text | no | Side of the strait | Doc/Obs | `iran`, `oman`, `unidentified` |
| `mmsi` | int | no (Obs) | Site's internal ship ID | Doc | Not a real MMSI. Stable per ship; used by `/api/ship/history`. Matches the MarineTraffic ship ID (Obs) |
| `ais_mmsi` | text | yes | Real MMSI (Maritime Mobile Service Identity) | Doc/Obs | 9 digits, sent as a JSON string. Null for ~2% of ships (mostly fishing boats, buoys, small craft). Can be shared by several ships, so it's not a key |
| `ship_name` | text | ? | Vessel name | Obs | Can be numeric (e.g. `"25399"`) |
| `ship_type` | int | ? | Coarse type code | Inf | See [ship type codes](#ship-type-codes) |
| `ship_category` | text | ? | Type label | Obs | e.g. Oil/Chemical Tanker, Bulk Carrier |
| `flag` | char(2) | ? | Flag country code | Inf | |
| `dwt` | decimal | yes | Deadweight tonnes | Doc | Blanks seen |
| `length` | decimal | ? | Vessel length (metres?) | Inf | |
| `destination` | text | yes | AIS free-text destination | Obs | Contains junk values `0` and `CLASS B` |

### 3. Stored columns (SQL Server)

Same columns in `stg_crossings` and `tgt_crossings`. All staging columns are nullable; the only difference in the target is that `crossing_id` is `NOT NULL` and the primary key.

| Column | SQL type | Nullable (tgt) | Meaning |
|---|---|---|---|
| `crossing_id` | BIGINT | **no (PK)** | Source crossing ID; dedup key |
| `detected_at_utc` | DATETIME2 | yes | Detection time, UTC |
| `direction` | VARCHAR(MAX) | yes | `inbound` / `outbound` |
| `first_seen_zone` | VARCHAR(MAX) | yes | `Persian Gulf`, `Gulf Of Oman`, `Outside` |
| `last_seen_zone` | VARCHAR(MAX) | yes | Same values |
| `gap_hours` | FLOAT | yes | Hours between sightings |
| `transit_path` | VARCHAR(MAX) | yes | `Iran`, `Oman`, `Unidentified` |
| `hsm_ship_id` | BIGINT | yes | Site's stable ship ID (`hsm_` = source-specific) |
| `mmsi` | VARCHAR(20) | yes | Real AIS MMSI; no unique constraint |
| `ship_name` | VARCHAR(MAX) | yes | Vessel name |
| `ship_type` | BIGINT | yes | Coarse type code |
| `ship_category` | VARCHAR(MAX) | yes | Type label |
| `country` | VARCHAR(50) | yes | Flag country code |
| `dwt` | FLOAT | yes | Deadweight tonnes |
| `length_meters` | FLOAT | yes | Vessel length (unit inferred) |
| `destination` | VARCHAR(MAX) | yes | AIS destination, junk values nulled |
| `load_date` | DATETIME2(0) | no | When the row was inserted (`DEFAULT GETDATE()`) |

DDL: `sql/tables/create_stg_crossings.sql`, `sql/tables/create_tgt_crossings.sql`.

### 4. Reference values

#### Ship type codes

Inferred from samples (Inf):

| Code | Meaning |
|---|---|
| 2 | Fishing |
| 3 | Special / tug |
| 7 | Cargo |
| 8 | Tanker |

#### Zone coordinates

From the provider's `/llms.txt` (Doc):

| Zone | Latitude | Longitude |
|---|---|---|
| Persian Gulf | 23.5–30.24 | 47.36–56.15 |
| Gulf of Oman | 22.4–26.09 | 56.3–60.89 |
| Outside | position in neither box | the 56.15–56.3 longitude gap is the strait |
