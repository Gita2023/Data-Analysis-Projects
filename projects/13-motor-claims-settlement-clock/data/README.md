# Data — Saudi Motor Insurance Published Aggregates

Fully real published data. No simulated layer, no generated microdata. The
earlier simulated claim-lifecycle file was deleted in the real-data rebuild.

## File

`published_aggregates.csv` — 45 rows transcribed from published sources,
retrieved 2026-12-20. `generate_data.py` validates this file only; it
generates and writes nothing.

## Columns

| Column | Meaning |
|---|---|
| `period` | Reference period as published (year, quarter, month, or dated rule) |
| `metric` | Published measure name |
| `segment` | Geography/segment the figure covers (Saudi Arabia throughout) |
| `value` | Published value (numeric) |
| `unit` | Unit as published; `approx` in the unit means the source value is approximate |
| `source` | Publication the row was transcribed from, with page where known |
| `source_url` | One URL for that publication — present on every row |
| `source_type` | `primary` (publisher's own release) or `secondary` (reporting/summary of it) |
| `press_only` | `true` only where the figure is known here solely from press reporting |
| `retrieved` | Retrieval date |

## Source composition

- Primary (39 rows): Insurance Authority *Saudi Insurance Market Report
  2025* (30 rows) and *Insurance Market Pulse Q1 2026* (7 rows); SAMA
  settlement-procedures announcement (2 rows).
- Secondary, not press-only (3 rows): Unified Compulsory Motor Insurance
  Policy Article 7 deadline periods via a legal summary. Re-verify against
  the primary policy text before external use.
- Secondary, press-only (3 rows, `press_only = true`): Najm accident growth
  and daily case volume via Atlas Magazine reporting of a CEO statement.
  Re-verify against a primary Najm release before operational use.

One transcription fix during the rebuild: a single row's report URL omitted
"Market" from the file name; it was aligned to the same Insurance Authority
report URL used by the other 29 rows from that report. No values changed.

## What is not in this data

No claim-level records, no stage timestamps, no settlement durations, no
insurer-level split. Deadline rows state complete-file rules, not measured
performance. Derived figures in the analysis (growth from rounded chart
values, per-insured-vehicle amounts) are computed in
`notebooks/analysis.py` and labelled derived; they are not stored as
published rows.

## Source list

- https://www.ia.gov.sa/SectorReports/The%20Saudi%20Insurance%20Market%20Report%202025.pdf (primary)
- https://www.ia.gov.sa/SectorReports/Quarterly%20Insurance%20Sector%20Report%20for%201st%20Quarter%202026.pdf (primary)
- https://www.sama.gov.sa/en-us/mediacenter/news/pages/news01122016.aspx (primary)
- https://hindlaws.com/en/blog/saudi-insurance-claim-file-denial-notice-deadlines.html (secondary)
- https://www.atlas-mag.net/en/articles/traffic-accidents-surge-saudi-roads-2025 (secondary, press-only)
