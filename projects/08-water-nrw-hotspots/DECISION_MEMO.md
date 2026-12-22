# Decision memo — Project 8 — Saudi Water Losses (NRW) & Supply — Published Aggregates Monitor

## Finding

Published figures put National Water Company non-revenue water at 35% in February 2026 against a 27% company target, with national losses reported at 36% in 2024 against a 15% programme target — roughly one in three cubic metres distributed is not billed, in a system where desalinated water was 50% of distributed water in 2023.

## The problem

Saudi Arabia desalinates expensive water, then fails to bill roughly a third of what it distributes. A utility or investor must decide: build more supply, or recover the water already produced? Published aggregates cannot name the leaking district — but they can price the gap against targets and against new supply.

## The decision

Sequence by published gap, not invented hotspots: close the 35%-to-27% NRW gap first where the utility's own DMA data shows physical vs apparent losses, and judge new supply against loss reduction — every point of NRW recovered is desalinated water already produced.

| KPI | Value | Note |
|---|---|---|
| NWC non-revenue water, Feb 2026 | **35%** | Roughly 1 in 3 m³ distributed is not billed |
| Gap to the 27% NWC target (2030) | **8 pp** | A 22.9% relative reduction in NRW |
| National losses 2024 vs programme target | **36% → 15%** | 21 pp gap; 58.3% relative reduction needed |
| Desalinated share of distributed water, 2023 | **50%** | Up from 44% in 2022; reuse is 26.3% |

## Evidence

- Three published loss estimates cluster tightly — 36% national losses (2024), 33% NRW estimate (2025), 35% NWC NRW (Feb 2026): mean 34.7%, SD 1.5 pp, CV 0.04. Definitions differ, so this is a consistency check, not a pooled estimate — but no published figure puts losses below a third.
- Current estimates sit entirely above targets (Mann-Whitney, 3 estimates vs 3 targets: U=9, exact p=0.10, rank-biserial 1.0): maximal separation, though targets are goals, not a sample — the effect size and the pp gaps carry the meaning.
- Gap arithmetic: NWC 35% → 27% is 8 pp (22.9% relative); national 36% → 15% is 21 pp (58.3% relative). Per 100 m³ distributed, closing the NWC gap bills 8 m³ more without producing a litre of new water.
- Desalinated share of distributed water rose 44% (2022) → 50% (2023), a two-point slope of +6 pp/year with n=2 — direction only; no CI or p-value is estimable and none is claimed.
- Supply concentration is high: non-renewable groundwater was 62.0% of 2023 natural-resource supply (10,849 of 17,493 million m³), desalinated seawater 21.6%, renewable groundwater 16.1%, surface water 0.2% (HHI 0.46) — loss recovery protects the scarcest, most expensive sources first.
- Bootstrap 95% CI for the mean of the three loss estimates is roughly 33.0% to 36.0% (seed 42) — it summarises agreement among published estimates, not measurement error in any network.
- Tariff cost recovery is at most ~35% of supply cost (estimate), so NRW reduction is also a revenue lever: billed share rises from 65% toward 73% if the NWC target is met, before any tariff change.

### Statistics, in plain language

Honest small-n statistics: most series are single published points, so guards replace p-values where inference is impossible. Observations are national/utility aggregates from secondary reports (details in the final section), not DMA microdata; no causal or hotspot claim is made.

| Test | Statistic | p-value | Effect size | Plain interpretation |
|---|---|---|---|---|
| Descriptive consistency — three loss estimates (n=3) | mean 34.7%, SD 1.5 pp, CV 0.04, range 33–36% | — | all ≥ 33% | Different definitions, same conclusion: at least a third of distributed water is not billed. |
| Mann-Whitney — current estimates vs targets (n=3 vs 3) | U=9, medians 35% vs 15% | 0.100 | rank-biserial 1.0 (maximal) | Complete separation between current estimates and targets; targets are goals, so the pp gaps — not p — drive the decision. |
| OLS trend — desalinated share 2022→2023 (n=2) | slope +6 pp/year (44% to 50%) | — (guarded) | +6 pp in one year | Two points give direction only; CI, p and R² are not estimable and are reported as null. |
| Spearman / Mann-Kendall — desalinated share (n=2) | rho=1, tau=1 | — (guarded) | direction: up | Rank direction at n=2; no significance claimed. Correlation across incompatible single-point rows is likewise not computed. |
| Bootstrap 95% CI — mean loss estimate (n=3, seed 42) | mean 34.7%, CI [33.0, 36.0] | — | mean 34.7% | Agreement among published estimates, not measurement error in any specific network. |
| Decomposition — gap to target and supply concentration | NWC gap 8 pp (22.9% relative); national gap 21 pp; supply HHI 0.46 | — | 8 m³ more billed per 100 m³ at NWC target | Recovered NRW is desalinated/groundwater already produced — compare its cost per m³ with new supply. |

## Recommendation

1. Fund NRW reduction as supply: compare each DMA project's cost per m³ recovered against desalination + transmission cost per m³ — recovered water is already produced and treated.
2. Split physical vs apparent losses with district-metered flow and billing data before ranking hotspots; published aggregates justify the programme, utility data must sequence it.
3. Set interim milestones on the 8 pp NWC gap (e.g. pp per year to 2030) and report billed share alongside NRW so revenue impact is visible.
4. Protect the mix: with non-renewable groundwater at 62% of supply and desalination at 50% of distribution, every recovered point defers both aquifer draw and new desalination capacity.
5. Re-run this monitor as NWC/MEWA publish updated NRW; replace secondary estimates with primary tables when available and restate the gap.

## What to measure next (inside the organisation)

The public aggregates set context and a baseline. The operational decision
needs the organisation's own records at the unit the public data cannot see
(contract, employee, outlet/item, or district-metered area), measured with
the same definitions as the published series where possible.

## Work with ORMITA

Need this analysis on your own numbers? ORMITA Analytics Solutions builds decision dashboards like this one — problem first, statistics you can defend, recommendations you can act on: [ormita.netlify.app](https://ormita.netlify.app)

## Sources & limitations

Fully real data: published Saudi public aggregates only; no simulated layer.
27 sourced rows (0 primary, 27 secondary, 0 press-only), one source URL per row in [`data/published_aggregates.csv`](data/published_aggregates.csv), retrieved 2026-12-22. Press-only rows must be verified against the primary release before operational use.

- NRW figures come from secondary reports citing NWC/MEWA (no primary NWC table retrieved); definitions (NRW vs technical losses vs national losses) and reference dates differ and are kept as separate rows.
- Targets (27% NWC, 15% programme/national) have different owners and years — they are not a single trajectory.
- GASTAT Water Accounts shares depend on the denominator (distributed water vs natural-resource supply vs urban distribution); each row names its segment.
- Tariff cost-recovery figures are estimates (ANB/KAPSARC via secondary summaries), not audited utility accounts.
- No causal or DMA-level claim is made; hotspot analysis requires non-public utility data.

- [ANB Capital Saudi Utilities Sector report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [ANB Capital estimate in Saudi Utilities Sector report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [GASTAT Water Accounts 2023, via secondary summary](https://menawaterreview.com/countries/saudi-arabia)
- [KAPSARC estimate via OFW Intelligence summary](https://ourfuturewaterintelligence.com/reports/water-security-and-supply-outlook-in-saudi-arabia)
- [MEWA Statistical Book via secondary summary](https://ourfuturewaterintelligence.com/news/national-water-company-network-building-slows)
- [MEWA figure cited in ANB Capital report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [MEWA tables via secondary summary](https://ourfuturewaterintelligence.com/news/national-water-company-desalinated-share-urban-supply)
- [MEWA/NWC statistics via secondary summary](https://ourfuturewaterintelligence.com/news/national-water-company-desalinated-share-urban-supply)
- [NWC 2030 target cited in ANB Capital report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [NWC figure cited in ANB Capital Saudi Utilities Sector report (Nov 2026)](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [NWC figure cited in ANB Capital report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [NWC figure via secondary summary](https://ourfuturewaterintelligence.com/reports/national-water-company-utility-intelligence-profile-executive-summary)
- [OFW Intelligence summary of official figures](https://ourfuturewaterintelligence.com/reports/water-security-and-supply-outlook-in-saudi-arabia)
- [OFW Intelligence summary of programme target](https://ourfuturewaterintelligence.com/reports/water-security-and-supply-outlook-in-saudi-arabia)
- [Saudi Water Authority figure cited in ANB Capital report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [Strategy& Middle East estimate](https://www.strategyand.pwc.com/m1/en/industries/telecommunications/the-cognitive-water-ecosystem.html)
- [Strategy& Middle East, citing national target](https://www.strategyand.pwc.com/m1/en/industries/telecommunications/the-cognitive-water-ecosystem.html)
- [UN SDG indicator 6.4.2 via OFW Intelligence summary](https://ourfuturewaterintelligence.com/reports/water-security-and-supply-outlook-in-saudi-arabia)
