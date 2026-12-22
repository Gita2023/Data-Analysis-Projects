# Data — Project 15 Saudi Labour Market Monitor

Fully real published data. No simulated layer, no generated microdata.

## File

`published_labour_market.csv` — 243 rows, written by `generate_data.py` from
values transcribed out of Table 1 ("Key Indicators of Saudi Labor Market by
Quarter") of GASTAT Labor Market Statistics bulletins. Retrieved 2026-12-20.

## Columns

| Column | Meaning |
|---|---|
| `quarter` | Reference quarter, e.g. `2026Q2` |
| `measure` | `unemployment_rate`, `employment_ratio` (employment-to-working-age-population), or `participation_rate` (labour-force participation) |
| `population` | `total` (Saudis + non-Saudis), `saudi`, or `non_saudi` |
| `sex` | `male`, `female`, or `total` |
| `value_pct` | Published rate, percent, one decimal as published |
| `source` | Bulletin the row was transcribed from |
| `source_url` | URL of that bulletin — present on every row |
| `source_type` | `primary` (GASTAT PDF on stats.gov.sa) or `secondary` (reproduction of the bulletin) |
| `press_only` | `true` only for figures known solely from press reporting; `false` on all 243 rows here (the secondary quarter reproduces the full bulletin) |
| `retrieved` | Retrieval date |

Coverage: 2024Q2–2026Q2 (9 quarters) × 3 measures × 3 populations × 3 sexes
= 243 rows. Working-age population 15+, ILO definitions, Labour Force Survey
sample of about 96,000 dwellings per quarter (per bulletin methodology).

## Source rule and the secondary quarter

Each quarter is taken from the latest bulletin that contains it (bulletins
print current quarter, previous quarter and same quarter a year earlier, and
occasionally revise). 2024Q2–2026Q1: primary GASTAT PDFs. **2026Q2: the
primary bulletin PDF was not retrievable from stats.gov.sa at retrieval, so
those 27 rows come from a secondary reproduction of the same bulletin and are
flagged `source_type = secondary`.** Re-verify them against the primary
release before operational use.

## Source list

- GASTAT Labor Market Statistics Q2 2025, Table 1 — https://www.stats.gov.sa/documents/20117/2435273/LMS+Q2_2025_EN.pdf/c596f7f3-bfce-007a-b0ed-83792da1654f (primary)
- GASTAT Labor Market Statistics Q3 2025, Table 1 — https://stats.gov.sa/documents/d/guest/lms-q3_2025-en-pdf (primary)
- GASTAT Labor Market Statistics Q4 2025, Table 1 — https://www.stats.gov.sa/documents/20117/2435273/LMS_Q4_2025_PR_EN_Press_Release.pdf_fixed_13014555/0864f377-d570-e8bd-a899-114b41ae572e?version=1.0&t=1774932615506&download=true (primary)
- GASTAT Labor Market Statistics Q1 2026, Table 1 — https://stats.gov.sa/documents/20117/2435273/Labor+Market+Statistics-+Q1+2026-EN+1.pdf/30ff8f67-d121-d9f8-4740-c68d394c38f9?t=1782815866165 (primary)
- GASTAT Labor Market Statistics Q2 2026, Table 1, via secondary reproduction — https://ent.news/2026/09/1325.pdf (secondary)
