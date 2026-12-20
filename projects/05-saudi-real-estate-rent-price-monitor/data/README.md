# Data — Project 5

Two layers, kept strictly separate:

## 1. `published_aggregates.csv` — REAL published figures

Transcribed 2026-12-20 from public sources, with a `source` column per row:

- **GASTAT Real Estate Price Index (REPI)** year-on-year changes, Q1–Q3 2025
  from official releases at stats.gov.sa, Q4 2025 via Saudi Press Agency
  (2026-01-20). Base year 2023; quarterly; by sector/property type/region.
- **REGA/Ejar-based city levels** (Q1 2026 apartment sale SAR/m² and annual
  rents for Riyadh/Jeddah) as reported secondarily by Omnia Capital Group and
  KW Saudi Arabia from REGA publications. Labelled secondary reporting —
  verify against REGA before commercial use.

Real microdata (individual registered transactions/leases) is not openly
downloadable without sign-in (REGA platform requires Nafath), so none is used
and nothing was scraped.

## 2. `listings_simulated.csv` — SIMULATED microdata

8,030 fictional records (seed 42, `generate_data.py`), 2023Q1–2025Q4, five
cities, five property types, rent/sale. Calibrated so levels and city
patterns roughly match the published aggregates above (Riyadh premium and
2024–early-2025 surge then cooling, Eastern Province softness, commercial
strength, Riyadh rent flattening after the Sep-2025 freeze). Documented messy
rows: 30 duplicates, 40 missing areas, 25 missing prices, 10 prices ×10
typing outliers, 5 negative areas — all handled in the analysis cleaning log.

**Never present simulated records or findings as real market measurement.**
They demonstrate the monitoring method.

## Dictionary (simulated)

| Field | Meaning |
|---|---|
| record_id | SIM-##### |
| date / quarter | listing/transaction date |
| city | Riyadh, Jeddah, Dammam/Khobar, Makkah, Madinah |
| district_tier | prime / central / suburban / emerging (simulated tier, not real districts) |
| property_type | apartment, villa, duplex, office, retail |
| purpose | rent (price = annual rent) or sale (price = total) |
| area_sqm, rooms, bathrooms, building_age_years, furnished | property features |
| price_sar, price_basis | price and what it represents |
| data_label | always `simulated` |

## Real-data upgrade path (ETL design)

1. **GASTAT REPI tables** (stats.gov.sa, quarterly PDF/Excel): ingest index
   levels/changes by sector, type and region; harmonise Arabic/English
   headers; store tidy `period × series × value` with source URL + access date.
2. **REGA rental indicators** (open files where published; platform behind
   Nafath otherwise): district × type average rent, rent/m², contract counts.
3. **Ministry of Justice transaction aggregates** via REGA open data:
   sale price/m² and deed counts by district/type.
4. Replace the simulated layer table-for-table: same schema, `data_label`
   becomes the source name; hedonic model refits only if lawful microdata
   access is granted — otherwise stay at aggregate index/yield level and say so.
5. Quarterly refresh job + change log; never overwrite history silently.
