# Hajj & Umrah Peak-Capacity Planning

## At a glance

**Headline finding:** Simulated peak demand reached 12,182 guests/day at Hajj vs 4,204 normal; night-shift check-in was the bottleneck (34 desks needed at 01:00 vs 18 rostered).

**Data:** Mixed: published aggregates + simulated operations. Simulated layers are labelled simulated everywhere they appear and are never presented as a real company's data.

**Decision:** Staff the 01:00 check-in peak or move 40% of guests to digital pre-check-in; buses were not the binding constraint.

**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/10-hajj-umrah-peak-capacity-planning/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/10-hajj-umrah-peak-capacity-planning/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Hajj & Umrah Peak-Capacity Planning — headline figure](reports/figures/guests_by_period.svg)

> **Sensitivity — what is assumed vs robust:** Capacity arithmetic (Erlang-C) is exact given arrival assumptions; arrival profiles are simulated for a fictional cluster. No pilgrim profiling or nationality modelling is used.

**Problem:** pilgrim-service demand is extremely concentrated. Arrivals, hotel check-in desks, buses and rooms must meet waiting-time limits during Ramadan's last 10 nights and Hajj peak days without unsafe crowding or idle capacity the rest of the season. This project plans that capacity with queueing theory and simulation — serving guests safely and comfortably.

**Data honesty:** published aggregates are real and sourced per row (`data/published_aggregates.csv`, retrieved 2026-12-20). Operational microdata are **simulated** for one fictional operator cluster (18,000 rooms, up to 46 desks, 18 buses) over a synthetic 75-day composite peak season. No real operator or pilgrim data. No pilgrim profiling, no nationality-based modelling — aggregate flows only. See `data/README.md`.

## Published context (real)

- Hajj pilgrims: 1,845,045 (2023), 1,833,164 (2024), **1,673,230 (2025, GASTAT)**, 1,707,301 (2026, secondary reporting). In 2025, 1,435,017 external pilgrims arrived by air — flight banks drive the arrival surges modelled here.
- Umrah performers from abroad: 13.56M (2023) → **16.92M (2024)**; total incl. domestic 35.80M in 2024. Vision 2030 target: **30M from abroad by 2030**, requiring **+10.0%/yr** compound growth from 2024 (path: 18.6M in 2025 → 30.0M in 2030). Every capacity plan must be re-based annually at that growth rate.
- Haramain Railway: 35 trains × 417 seats; 2.21M seats offered 1–20 Dhu Al-Qidah 2026 (SPA) — rail absorbs part of intercity flow, buses and desks absorb the rest.

## Simulated season findings

496,473 guests over 75 days. Demand by period (guests/day): Normal Umrah 4,204 → Ramadan early 5,989 → **last 10 nights 9,470** → Eid 7,102 → Hajj build-up 8,939 → **Hajj peak 12,182** (bootstrap 95% CI for peak-day mean ≈ 11,377–12,899). Period differences are decisive (Kruskal-Wallis p≈3×10⁻¹³; last-10 vs normal Mann-Whitney p≈1.5×10⁻⁶).

- **The bottleneck is night-shift check-in staffing, not buses or rooms alone.** Flight-bank arrivals peak at 21:00–02:00, but the roster thins after midnight (18 desks vs 34 required at 01:00 on Hajj peak days by Erlang-C for P(wait>15 min) ≤ 10%). Queues built at night carry into the morning.
- Peak hour: 917 guests / 417 parties at 21:00 on a Hajj peak day; desk utilisation 1.21 (over capacity), bus utilisation 0.96 (near, not over). Theory of constraints: fix desks first; +20% buses alone changes check-in waits not at all in simulation.
- Service level collapses only at peak: 99.6% within 15 min in normal/Ramadan-early periods → 89.6% last 10 nights → **74.0% Hajj peak days**. Daily-max wait p90 (median) rises 8.6 → 81.5 → 216 min across those periods in the fluid simulation — the absolute minutes are simulation artefacts of an understaffed night roster, but the *pattern* (queue carry-over from a thin night shift) is the planning lesson.
- Occupancy saturates at 100% in last-10/Hajj periods in this cluster — room stock, not just desks, caps peak intake; overflow partnerships are a capacity lever too.
- Little's Law cross-check at peak hour: λ=417 parties/h, W(p50)=0.40 h ⇒ L≈166 parties vs 109 observed in queue — same order, gap explained by non-steady-state surge (arrivals still rising).

## Staffing requirement (Erlang-C, M/M/c)

Required desks by hour on a Hajj peak day (8-min mean service, target P(wait>15 min) ≤ 10%) are in `reports/results.json` and the dashboard. Hours where roster < required: 00:00 (18 vs 24), **01:00 (18 vs 34)**, 02:00 (18 vs 31), 03:00 (18 vs 19), 13:00 (39 vs 42), 14:00 (46 vs 48), 21:00 (46 vs 50). The cheapest fix is a peak-season night-shift uplift, not all-day overstaffing.

## Scenarios (fluid re-simulation, labelled assumptions)

| Scenario | Peak wait p90 | Max wait | Hours wait>30 |
|---|---|---|---|
| Baseline | 33.3 min | 125.3 | 48 |
| +16 desks peak days | 0.0 | 49.3 | 8 |
| Stagger arrivals 25% | 29.7 | 121.8 | 39 |
| Digital pre-check-in 40% | 0.0 | 60.8 | 8 |
| +20% buses | 33.3 | 125.3 | 48 |
| Combined | 0.0 | 6.7 | 0 |

Reading: desks and digital pre-check-in are the strong levers; staggering helps but cannot fix a structural staffing gap; buses are not the binding constraint at this fleet size. Combined levers remove >30-min waits entirely in simulation.

## Operations playbook

1. Roster to Erlang-C requirement by hour for last-10/Hajj periods; protect the 00:00–03:00 window explicitly.
2. Negotiate staggered group-arrival windows with operators away from 21:00–02:00 banks; price/allocate check-in slots like capacity.
3. Push digital pre-check-in (document capture before arrival) — 40% adoption ≈ +16 desks in effect.
4. Hold bus fleet; monitor bus utilisation (0.96 at peak) as the *next* constraint once desks are fixed.
5. Pre-contract overflow rooms for saturation periods; re-base the whole plan annually at ~10% Umrah growth toward 2030.

## Limitations

Simulated operations for one fictional cluster; composite season is a planning device, not a calendar; fluid queues + lognormal waits approximate real service; no prayer-time, flight-schedule, weather, or authority safety-capacity modelling; published Umrah figures via secondary reporting need primary-source re-verification. Real deployment: PMS/transport feeds, Nusuk/operator arrival manifests in aggregate, and safety limits set by authorities override any service-level optimisation.

## Skills demonstrated

Queueing theory (Erlang-C implemented manually, Little's Law), discrete fluid simulation, hypothesis testing with effect sizes, bootstrap CIs, scenario/bottleneck analysis, growth-path forecasting, sourced published-data transcription, standalone HTML dashboard.

Run: `python data/generate_data.py && python notebooks/analysis.py`, then open `dashboard/index.html`.
