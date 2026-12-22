# Decision memo — Saudi Grid Peak, Transformer Fleet and Summer Heat

**Problem.** Summer overload is decided at individual transformers, but public data only shows system scale, fleet totals and weather. This memo states what can and cannot be decided from public evidence.

**Data basis.** Fully real data, no simulated layer. 42 aggregate rows (28 primary SEC/GASTAT, 14 secondary and press-only), one source URL plus `source_type` and `press_only` flags on every row, plus 3,288 real NASA POWER daily temperature rows for Riyadh, Jeddah and Dammam (2023–2025). The previous simulated fleet was deleted and none of its overload, ageing or failure numbers should be quoted.

**Finding.** Peak load 74.8 GW in 2024 (+5.8%, primary) and a press-only-reported 77.1 GW in 2025 (+3% reported). Fleet expanded about 8% in 2024 to 697,068 transformers / 378,624 MVA (primary). Extreme-heat exposure concentrates in Riyadh (92 days ≥45°C in 2023–2025 vs 18 Dammam, 11 Jeddah; NASA POWER reanalysis).

**Decision.** Use this project for capacity context and heat-exposure screening only. Asset ranking, uprating and load-transfer decisions require operator smart-meter and feeder data. Press-only reporting indicates that monitoring already exists at fleet scale; verify it in a primary release, then judge the decision workflow built on it.

**Before acting externally:** re-verify every 2025 and smart-meter figure (all press-only) against primary Saudi Energy releases. Do not quote a unit overload rate, a failure forecast, or a single peak forecast from this project — none is supported by the published rows.
