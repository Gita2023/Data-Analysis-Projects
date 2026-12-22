# Data — Saudi Grid Peak, Transformer Fleet and Summer Heat

Fully real data. No simulated layer, no generated fleet. The earlier
simulated transformer/event/load files were deleted in the real-data rebuild.

## Files

- `published_aggregates.csv` — 42 rows transcribed from published sources,
  retrieved 2026-12-20.
- `nasa_power_daily_real.csv` — 3,288 real NASA POWER daily rows: Riyadh,
  Jeddah and Dammam, 1,096 days each, 2023-01-01 to 2025-12-31, with
  mean/max temperature, relative humidity, coordinates, source, the exact
  per-city API `source_url`, and retrieval date on every row. NASA POWER is
  gridded reanalysis (MERRA2/SYN1DEG), not station measurement.

`generate_data.py` validates both files only; it generates and writes nothing.

## Aggregate columns

| Column | Meaning |
|---|---|
| `period` | Reference period as published |
| `metric` | Published measure name |
| `segment` | Geography/segment the figure covers (Saudi Arabia throughout) |
| `value` | Published value (numeric) |
| `unit` | Unit as published; `approx`/`more than` wording is kept in metric/unit |
| `source` | Publication or report the row was transcribed from |
| `source_url` | One URL for that source — present on every row |
| `source_type` | `primary` (publisher's own release) or `secondary` (reporting of it) |
| `press_only` | `true` only where the figure is known here solely from press reporting |
| `retrieved` | Retrieval date |

## Source composition

- Primary (28 rows): Saudi Electricity Company FY2024 earnings release
  (16 rows); GASTAT Electrical Energy Statistics 2024 (11 rows) and
  Household Energy Statistics 2024 (1 row).
- Secondary, press-only (14 rows, `press_only = true`): Saudi Energy FY2025
  results via Saudi Press Agency reporting (8 rows) and smart-meter /
  overload-prediction statements via Arab News reporting (6 rows). Every
  2025 figure in this project is in this group. Re-verify against primary
  Saudi Energy releases before operational or investment use.

## What is not in this data

No transformer-level loading, feeder topology, hourly load shape, outage or
failure records. Derived figures in the analysis (fleet growth, average
transformer size, customers per transformer, extreme-heat day counts) are
computed in `notebooks/analysis.py` and labelled derived; they are not
stored as published rows. National peak divided by summed nameplate
capacity is not a load factor and is not computed.

## Source list

- https://www.se.com.sa/-/media/sec/Investors/Earning-Reports/earnings-release-updated-fy-2024.ashx (primary)
- https://stats.gov.sa/documents/20117/2435281/Electrical+Energy+Statistics+2024+EN.pdf/fe9d3d6f-809b-cdb9-7559-3f2a21f4e415?t=1765087585713 (primary)
- https://stats.gov.sa/documents/20117/2435281/Household_Energy_Statistics_2024_EN.pdf_fixed_9761053/e75adba8-4b9c-ed71-7683-6468baf2744b?t=1764136506880 (primary)
- https://saudiarabiatribune.com/saudi-energy-reports-highest-ever-operating-revenues-of-sar102-2-billion/ (secondary, press-only)
- https://www.arabnews.pk/saudi-arabia/saudi-energy-taps-smart-meter-data-to-forecast-grid-overloads-3010046 (secondary, press-only)
- NASA POWER Daily API URLs are stored per row in `nasa_power_daily_real.csv`.
