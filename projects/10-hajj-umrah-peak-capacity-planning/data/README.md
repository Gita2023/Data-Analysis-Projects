# Data — Hajj & Umrah Peak-Capacity Planning

## Real vs simulated (read first)

- **`published_aggregates.csv` — REAL published figures**, transcribed with a source and retrieval date (2026-12-20) on every row: GASTAT Hajj totals 2023–2025 (2026 via secondary reporting), Umrah performers from abroad 2023–2024 and the 30M-by-2030 target (Pilgrim Experience Program figures via a secondary report — re-verify against primary releases before external use), Haramain Railway fleet/seat figures from SPA.
- **`operations_hourly_simulated.csv` — SIMULATED.** One fictional large hotel/transport operator cluster (18,000 rooms, up to 46 check-in desks, 18 buses) over a synthetic 75-day *composite* peak season: Normal Umrah → Ramadan early → Ramadan last 10 nights → Eid → Hajj build-up → Hajj peak days. Ramadan and Hajj do not fall in one 75-day window; combining their stress profiles in one planning season is a stated modelling choice, not a calendar claim. No real operator, hotel, or pilgrim data is used.

## Ethics boundary

Capacity and operations planning only: aggregate flows, queues, buses, rooms, staffing. No pilgrim profiling, no nationality-based modelling or recommendations, no individual-level data. The goal framed throughout is serving guests safely and comfortably.

## Calibration and assumptions

- 16.92M Umrah performers from abroad in 2024 ≈ 46k/day nationally; the simulated cluster's normal-day 4,200 arrivals is a small share of that flow (assumption, stated).
- Period multipliers: Ramadan early ×1.45, last 10 nights ×2.30, Eid ×1.60, Hajj build-up ×2.00, Hajj peak ×2.85 vs normal.
- Hourly profile has flight-bank surges (late evening / early morning / afternoon). Party size 2.2 guests per check-in; mean service 8 min/party; 68% of arriving guests need a bus transfer within the hour; bus 45 seats, 75-min cycle, traffic derating at road-peak hours.
- Queues are fluid (carry-over) with lognormal individual waits around the fluid estimate. Documented mess in the raw file: 24 duplicate rows, 30 missing `wait_p90_min`, 1 arrivals ×10 typo — all handled and logged in `notebooks/analysis.py`.

## Dictionary (simulated file)

`day, period, hour` season coordinates · `guest_arrivals` guests/hour · `checkin_parties` transactions/hour · `desks_open, staff_on_shift` roster · `service_min_per_party` mean service time · `queue_parties_end` fluid queue · `wait_p50/p90/p99_min`, `pct_within_15min` guest wait distribution · `bus_demand_guests, bus_capacity_guests_h, bus_queue_guests_end, bus_wait_min` transfer system · `rooms_occupied, rooms_total, occupancy_pct` room stock · `delay_incidents` operational incidents/hour.
