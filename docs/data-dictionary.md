# Data dictionary

What each field means and how it's transformed. For how the pipeline loads it (grain, keys, staging/target pattern), see [architecture.md](architecture.md).

**Basis:** Doc = provider docs · Obs = observed in samples · Inf = inferred · ? = unknown

---

## `/api/crossings` → `stg_crossings` / `tgt_crossings`

Profiled from a 16-row sample, 2026-11-07. Transforms run in Python (`transform_crossings` in `src/load_crossings.py`): renamed fields are in **bold**, and value changes start with *Transform:* in the notes. Both tables have the same columns. All are nullable except `tgt_crossings.crossing_id` (primary key) and `load_date`. DDL: [`sql/tables/`](../sql/tables/).

| API field | Stored column | SQL type | Null in API? | Meaning / notes | Basis |
|---|---|---|---|---|---|
| `crossing_id` | `crossing_id` | BIGINT | no | Source crossing ID; dedup key (PK on target). Not ordered by time | Obs |
| `detected_at` | **`detected_at_utc`** | DATETIME2 | no | Detection time. *Transform:* ISO-8601 string → UTC datetime. Clusters on :01 / :31, so it reflects the provider's poll time | Obs |
| `direction` | `direction` | VARCHAR(MAX) | no | `inbound` / `outbound`. Inbound = Gulf of Oman → Persian Gulf | Obs |
| `first_seen_zone` | `first_seen_zone` | VARCHAR(MAX) | no | Zone before the crossing: `Persian Gulf`, `Gulf Of Oman`, `Outside` (see [zones](#zone-coordinates)). *Transform:* `_` → space, title case | Obs |
| `last_seen_zone` | `last_seen_zone` | VARCHAR(MAX) | ? | Zone after the crossing; same values. *Transform:* `_` → space, title case | Obs |
| `gap_hours` | `gap_hours` | FLOAT | no | Hours between sightings? 0.5–354 observed | Obs |
| `transit_path` | `transit_path` | VARCHAR(MAX) | no | Side of the strait: `Iran`, `Oman`, `Unidentified`. *Transform:* title case | Doc/Obs |
| `mmsi` | **`hsm_ship_id`** | BIGINT | no (Obs) | Site's own ship ID, **not** a real MMSI. Stable per ship; used by `/api/ship/history`; matches the MarineTraffic ship ID (Obs) | Doc |
| `ais_mmsi` | **`mmsi`** | VARCHAR(20) | yes | Real AIS MMSI (9 digits, sent as a JSON string). Null for ~2% of ships (fishing boats, buoys, small craft). Can be shared by several ships, so not a key | Doc/Obs |
| `ship_name` | `ship_name` | VARCHAR(MAX) | ? | Vessel name. Can be numeric (e.g. `"25399"`) | Obs |
| `ship_type` | `ship_type` | BIGINT | ? | Coarse type code (see [codes](#ship-type-codes)) | Inf |
| `ship_category` | `ship_category` | VARCHAR(MAX) | ? | Type label, e.g. Oil/Chemical Tanker, Bulk Carrier | Obs |
| `flag` | **`country`** | VARCHAR(50) | ? | Flag country code (2 letters) | Inf |
| `dwt` | `dwt` | FLOAT | yes | Deadweight tonnes. Blanks seen | Doc |
| `length` | **`length_meters`** | FLOAT | ? | Vessel length; unit inferred | Inf |
| `destination` | `destination` | VARCHAR(MAX) | yes | AIS free-text destination. *Transform:* `0`, `CLASS B` → NULL; `FOR ORDER` kept (meaningful) | Obs |
| *(none)* | `load_date` | DATETIME2(0) | — | When the row was inserted. Set by SQL Server (`DEFAULT GETDATE()`) | — |

API fields not listed are dropped by `COLS_TO_KEEP`, so new provider fields don't break the load.

---

## Reference values

### Ship type codes

Inferred from samples (Inf):

| Code | Meaning |
|---|---|
| 2 | Fishing |
| 3 | Special / tug |
| 7 | Cargo |
| 8 | Tanker |

### Zone coordinates

From the provider's `/llms.txt` (Doc):

| Zone | Latitude | Longitude |
|---|---|---|
| Persian Gulf | 23.5–30.24 | 47.36–56.15 |
| Gulf of Oman | 22.4–26.09 | 56.3–60.89 |
| Outside | position in neither box | the 56.15–56.3 longitude gap is the strait |
