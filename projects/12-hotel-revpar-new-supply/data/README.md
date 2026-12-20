# Data — Hotel RevPAR and New Supply Absorption

## Real vs simulated (read first)

- **`published_aggregates.csv` — REAL published figures**, transcribed
  2026-12-20, one source + URL + retrieval date + verification flag per row:
  GASTAT Tourism Establishments Statistics Q4 2025 (licensed hotels),
  DataSaudi tourism sector page, Knight Frank *The Saudi Report*
  hospitality release (11 Feb 2026), JLL 2025 city figures as reported by
  Hotelier Middle East, and an AJ&Co. analysis of Ministry of Tourism 2025
  data. Rows from secondary reporting are flagged
  *"re-verify against primary release before external use"*. Where no
  accessible published figure exists (e.g. a Riyadh city ADR/occupancy
  pair), the row is absent — missing stays missing, nothing is invented.
- **`hotel_monthly_panel_simulated.csv` — SIMULATED.** Monthly panel for 64
  fictional hotels (Riyadh 18, Jeddah 14, Makkah 18, Madinah 14; 3/4/5-star),
  Jan 2022 – Dec 2025, seed 42. No real hotel, brand or operator data.
- **`city_supply_openings_simulated.csv` — SIMULATED** openings by
  city-quarter derived from the panel design (19 of the 64 properties open
  during 2023–2025; the rest trade from Jan 2022).

## Two different published universes — do not mix them

Published Saudi hotel numbers come in (at least) two scopes, and much
confusion comes from quoting them interchangeably:

| Scope | 2025 occupancy | 2025 ADR | Source |
|---|---:|---:|---|
| All licensed hotels (2,847 hotels, 491,700 rooms) | 55.8% | SAR 449 | Ministry of Tourism data via AJ&Co. (secondary) |
| Quality/branded hotel stock (171,650 rooms) | 61% (Jan–Aug) | SAR 746 (Jan–Aug) | Knight Frank |

The licensed universe includes the huge mid-market stock of Makkah and
Madinah regions (76.6% of all licensed rooms, secondary); the quality
universe is the branded/upscale sample consultancies track. The simulated
panel is a mid/upscale panel, calibrated to the city-level quality-market
anchors below — its levels must never be quoted as licensed-market levels.

## Calibration anchors (2025, simulated panel target vs outcome)

| City | Anchor occupancy | Anchor ADR | Source of anchor |
|---|---:|---:|---|
| Makkah | 64% | SAR 683 | JLL 2025 via Hotelier Middle East (secondary) |
| Jeddah | 64% | SAR 617 | JLL 2025 via Hotelier Middle East (secondary) |
| Madinah | 76% | SAR 458 | JLL / Ministry of Tourism via Hotelier Middle East (secondary, indicative) |
| Riyadh | 58% | SAR 720 | **Stated assumption** — no accessible published city pair; set between the Riyadh-region licensed average (62%, SAR 478, secondary) and national quality ADR (SAR 746) |

`notebooks/analysis.py` prints the simulated 2025 city means next to these
anchors; they land within a few points/percent, which is the calibration
claim — no more.

## Simulated process (assumptions)

- **Demand:** city trend growth 4.5–6.5%/yr in room-night demand, plus
  seasonality: Ramadan/Hajj lifts in Makkah/Madinah (approximate Gregorian
  months: Ramadan Apr 2022, Mar–Apr 2023, Mar 2024, Mar 2025; Hajj Jul 2022,
  Jun 2023–2025 — the Hijri calendar shifts ~11 days/year, so month
  alignment is approximate), post-Hajj/summer softness in the holy cities,
  Riyadh event months (Oct/Nov, Feb) vs Ramadan/summer dips (business-weekday
  pattern is represented at monthly grain as a business-segment share and
  Ramadan dip, not daily data), Jeddah spring-event and summer-leisure lifts
  plus pilgrim-gateway spillover.
- **Supply dilution:** city rooms-open growth (panel: Riyadh +55%,
  Jeddah +43%, Makkah +42%, Madinah +18%, Jan 2022 → Dec 2025) depresses
  occupancy (logit coefficient −0.55 on log supply ratio) and ADR
  (−0.25 on log supply ratio: discounting to defend share).
- **Price elasticity:** each property has a persistent pricing strategy and
  an AR(1) price shock; occupancy responds with city elasticity
  Riyadh −0.85, Jeddah −0.75, Makkah −0.45, Madinah −0.50 (pilgrimage
  demand less price-sensitive). The analysis estimates this back from the
  panel with fixed effects and the usual ecological caveats.
- **ADR:** city base × star-tier multiplier (3★ 0.62, 4★ 0.88, 5★ 1.38) ×
  property quality/strategy × seasonal premium, ~3.5%/yr underlying rate
  growth before supply discounting.
- **Segments:** business/leisure/religious/groups shares by city, shifting
  in Ramadan/Hajj (religious up in holy cities; business down in Riyadh).
  Length of stay and booking window by city/season (Makkah longest).

## Dictionary (simulated panel)

`property_id, city, star_tier, rooms, opening_month` property design ·
`month, year, month_num, days_in_month` period · `ramadan_share,
hajj_month, event_month` calendar flags (approximate) ·
`city_supply_rooms` panel rooms open in the city that month ·
`occupancy_pct, adr_sar, revpar_sar` performance (RevPAR = occupancy × ADR) ·
`available_room_nights, sold_room_nights, room_revenue_sar` volumes ·
`seg_business/leisure/religious/groups_pct` segment mix of sold room-nights ·
`avg_length_of_stay_nights, avg_booking_window_days` guest behaviour.

## Documented messy data (handled and logged in `notebooks/analysis.py`)

- 24 duplicate property-month rows → dropped.
- 30 missing `adr_sar` → imputed with the city × tier × year median
  (flagged in the cleaning log; RevPAR/revenue recomputed consistently).
- 6 ADR values ×10 (typing error) → detected (> SAR 2,500) and divided by 10.
- 8 occupancy values ×10 (>100%) → divided by 10.
- 15 segment mixes summing to ~112% → renormalised to 100%.

## Reproducibility

`python data/generate_data.py` rewrites all three CSVs deterministically
(seed 42). The published-aggregates rows are transcribed constants in that
script with their sources; re-running does not re-fetch the web, so the
retrieval date stays honest.
