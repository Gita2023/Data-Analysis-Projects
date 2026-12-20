# Project 7 — Restaurant Food Waste & Menu Engineering

## At a glance

**Headline finding:** Waste cost SAR 1.53M/year (11.8% of food purchases) in the simulated 3-branch group; 12 Star items carried 46.4% of revenue and delivery margin was 34.5% vs 62.5% dine-in/takeaway.

**Data:** Simulated. Simulated layers are labelled simulated everywhere they appear and are never presented as a real company's data.

**Decision:** Cut overproduction and plate waste first (56% of the waste bill), protect Stars, and reprice or re-engineer delivery-only items.

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) (run `python sql/run_sql.py`) · **Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/07-restaurant-food-waste-menu-engineering/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/07-restaurant-food-waste-menu-engineering/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Restaurant Food Waste & Menu Engineering — headline figure](reports/figures/waste_by_reason.svg)

> **Sensitivity — what is assumed vs robust:** Savings are labelled scenarios (a 20% waste cut ≈ SAR 307k/year under stated assumptions), never guaranteed. Menu-engineering classes depend on the simulated cost structure; rerun on real POS and waste logs.

This project doubles as a service demo for Saudi
restaurants and cafés: an owner should see money saved, not just charts.
See [service one-pager](../../docs/RESTAURANT_ANALYTICS_SERVICE.md) for the one-page offer.

> ⚠ **Simulated data.** A fictional 3-branch group (Riyadh / Jeddah / Dammam), 50 menu
> items, 12 months of daily item sales (54,710 clean rows) and a daily waste log
> (5,986 clean rows). No real company is represented. Savings are labelled scenarios
> with assumptions, never guaranteed riyals.

## The problem (pain)

Restaurant margins are thin, and three leaks hide in plain sight: food thrown away,
menu items that sell without earning (or earn without selling), and delivery-app
commissions quietly taking a quarter-plus of delivery revenue. A published
family-restaurant study found ≥20% of served food wasted (source in
`docs/PROJECT_IDEAS.md`). Most operators have no daily waste log by reason,
so nobody owns the number.

## Questions

1. How big is the waste bill, where does it come from, and what drives it?
2. Which menu items are Stars, Plowhorses, Puzzles and Dogs — and what action does each need?
3. What does the delivery channel really earn after commission?
4. How much should the kitchen prep tomorrow, per top item?
5. What is a realistic, measured saving worth — and what would an analytics fee need to beat?

## Headline findings (simulated, computed)

- Revenue **SAR 41.24M**; food cost **37.5%** of revenue; waste **SAR 1.53M/yr
  (SAR 127,907/month)**, **11.8% of food purchases**, 3.7% of revenue, SAR 3.06 per cover.
- Gross margin after food, waste and commission: **49.5%**.
- Waste by reason: **overproduction 28.8%**, plate waste 26.8%, spoilage/expiry 19.2%,
  prep trim 12.8%, cancelled orders 6.6%, storage/handling 5.8%. Top two = 56% of the bill.
- **Ramadan waste runs hotter:** median 11.4% of purchases vs 9.3% normally
  (Mann-Whitney p ≈ 6×10⁻¹⁰, |r| = 0.40). Iftar overproduction is the mechanism.
- Overproduction waste tracks the kitchen's cover-forecast error almost mechanically
  (Spearman ρ = 0.94 in this simulation — real data will be noisier; the direction is the point:
  prep set by habit, not demand, becomes waste).
- Branch waste intensity is **not credibly different** (Kruskal-Wallis p = 0.85):
  this is a system problem, not one bad branch. Riyadh leaks most riyals only because it is biggest.
- **Menu engineering:** 12 Stars (46.4% of revenue), 18 Plowhorses, 10 Puzzles, 10 Dogs.
  Top contributors: Chicken Kabsa, Chicken Mandi, Chicken Shawarma Plate, Lamb Kabsa, Chicken Biryani.
  Bottom: Fruit Salad, Grilled Vegetables, Halloumi Wrap, Avocado Smoothie (all Dogs).
- **Channel truth:** delivery apps are 32.9% of revenue but margin after food + 28% commission
  is **34.5% vs 62.5%** dine-in/takeaway. Commissions total **SAR 3.80M/yr**.
- Waste-driver regression (time-split test): R² = 0.73, MAE SAR 265/branch-day vs SAR 535 baseline.
  Each +1pt of cover-forecast error adds ≈ SAR 34/day of waste; Ramadan adds ≈ SAR 436/branch-day.
- Demand forecast for top-10 items: weekday-seasonal MAPE **8.8%** vs 15.6% naive —
  prep quantities should follow weekday demand, with a newsvendor buffer sized by margin vs food cost.

## Savings scenarios (labelled, revenue held constant)

| Scenario | SAR/month | SAR/year | Assumption |
|---|---:|---:|---|
| Cut waste 10% | 12,791 | 153,488 | Waste-log discipline + prep quantities + expiry rotation |
| Cut waste 20% | 25,581 | 306,976 | Same, measured over a 4-week pilot first |
| Cut waste 30% | 38,372 | 460,464 | Same, stretch case |
| +5% price on Stars | 56,720 | 680,638 | Volume −2.5% assumed (elasticity −0.5); test on 2–3 items first |
| Commission 28% → 25% | 33,905 | 406,863 | Renegotiation or own-channel shift, volume constant |
| Remove/reinvent Dogs | 19,186 | 230,232 | Assumes 15% of waste tied to Dog complexity — measure by item first |

At a 20% waste cut, even a SAR 8,000 one-off diagnostic pays back in ~0.3 months
**in this large simulated group**; a single branch should scale the numbers to its own
waste bill (the dashboard calculator does this interactively). Pilot, measure, then scale.

## A-to-Z process used

Problem → data design → cleaning (duplicates, missing revenue/kg, price typos, negative units —
all logged) → KPIs → menu-engineering matrix → hypothesis tests with effect sizes →
waste-driver regression → demand forecast vs baselines → newsvendor prep quantities →
savings scenarios → HTML dashboard with owner-language action plan.
Full method: `docs/A_TO_Z_PROCESS.md`. Code: `notebooks/analysis.py`, data: `data/generate_data.py` (seed 42).

## How to run

```bash
python data/generate_data.py
python notebooks/analysis.py
# open dashboard/index.html in any browser (standalone, offline)
```

## Limitations & real deployment

- Simulated magnitudes illustrate the method; a real engagement starts from the client's
  POS export, menu food costs and a 2–4 week waste log by reason (template in the service one-pager).
- Waste in real kitchens is under-logged at first; expect the measured bill to rise before it falls.
- Price/commission scenarios need live tests; elasticity and renegotiation outcomes are not knowable from history alone.
- Food-cost % here excludes labour, rent and packaging; it is a controllable-margin view, not full P&L.

## Skills demonstrated

Python/pandas data cleaning, KPI design, menu-engineering classification, hypothesis testing
with effect sizes, regression with time-split validation, demand forecasting vs baselines,
newsvendor optimisation, scenario/break-even modelling, standalone HTML dashboard with
interactive savings calculator, and translating analysis into an owner-ready action plan.
