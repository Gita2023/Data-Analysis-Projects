# Data — 09 Saudi Ports Throughput Monitor

Fully real published data; no simulated layer and no generator. `generate_data.py` validates only.

## File
`published_aggregates.csv` — 86 rows, schema `period,metric,segment,value,unit,source,source_url,source_type,press_only,retrieved`. One source URL per row. Annual Mawani totals/splits/tonnage/vessel calls 2022–2025, Kingdom-wide totals 2022–2023, and published monthly totals/splits 2024-02–2026-01 (only months found in the compiled releases; gaps are gaps, not zeros).

## Sourcing rules
- `source_type=primary` only for Saudi Press Agency releases of Mawani figures; trade-press and compilation rows are `secondary` with `press_only=true`.
- Printed inconsistencies are kept as published and flagged in the `source` text (Feb 2024 +40,000 TEU component excess; Oct 2025 128,515 TEU residual; 2024 total 7,521,085 printed vs 7,521,306 component sum).
- Per-port TEU and terminal capacity rows from the earlier version were removed: no source URL could be attached to them, and Mawani does not publish audited per-port TEU.
- Retrieved 2026-12-20; URLs re-checked 2026-12-22.
