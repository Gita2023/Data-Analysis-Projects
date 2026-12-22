# Data — Saudi Retail Trade Monitor

Fully real published data, no simulated layer.

`published_retail_trade.csv` transcribes the year-on-year percentage changes
printed in GASTAT's quarterly Wholesale and Retail Trade Statistics bulletins,
2025Q3–2026Q3 (the series' first bulletin in this form is Q3 2025). Measures:
operating revenues, e-commerce sales, employees compensation (each: general
index where printed, retail excl. motor vehicles, wholesale excl. motor
vehicles, sale/repair of motor vehicles) and automobile sales (general only).
General e-commerce and general compensation were not printed in the 2025Q3/Q4
bulletins, so those cells are absent rather than estimated.

Every row carries `source`, `source_url`, `source_type` (primary/secondary),
`press_only` and `retrieved`. `press_only` is `false` on all 61 rows: the
secondary quarter reproduces the full bulletin, so no figure here is known
solely from press reporting. 2025Q3, 2025Q4, 2026Q1 and 2026Q3 rows are primary (GASTAT
PDFs on stats.gov.sa). 2026Q2 rows are secondary: transcribed from a
reproduction of the bulletin (ent.news) because the primary PDF was not
directly retrievable from stats.gov.sa at retrieval on 2026-12-20, although
the release page exists. Values are as first published (preliminary); later
bulletins revise earlier quarters (the Q3 2026 bulletin revised 2025, and
secondary reporting of the revised series put Q2 2026 general revenue growth
at 4.0% rather than the originally published 3.2%).

Methodology (GASTAT Methodology and Quality Report for Wholesale and Retail
Trade Statistics): the statistics come from the Short-Term Business Statistics
Survey of establishments; the index is the quarter's value divided by the
average value of the base year (2023 = 100). No sample size is quoted in this
project because none was verified in the bulletin text used.

Regenerate with `python data/generate_data.py`.
