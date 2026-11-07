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
