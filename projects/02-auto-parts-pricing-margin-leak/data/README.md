# Data — 02 Saudi Vehicle Fleet, Transport-Equipment Imports & Parts Regulation — Market Evidence for Pricing Decisions

Fully real published aggregates, no simulated layer.

- `published_aggregates.csv` — 27 rows (14 primary,
  13 secondary, 13 press-only), retrieved 2026-12-22.
  Schema: `period,metric,segment,value,unit,source,source_url,source_type,press_only,retrieved`.
  One source URL per row. `source_type` is `primary` (official publisher)
  or `secondary` (reproduction/report); `press_only=true` means the figure
  is available here only from a press report and is always secondary.
- `generate_data.py` — validates the committed CSV only (schema, source URL,
  source_type, press_only consistency, numeric values). It generates nothing;
  there is no data-generating process in this project.

Counts published as "more than X" are stored at the stated floor and the
metric/unit names say so (`_more_than`, `_floor`); approximate published
counts are labelled `_approx`. See ../README.md for scope and limitations.
