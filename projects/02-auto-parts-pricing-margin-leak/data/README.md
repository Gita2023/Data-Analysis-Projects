# Data — SIMULATED, honestly

All three files in this folder are **simulated** by
[`generate_data.py`](generate_data.py) with a fixed seed (42). They describe a
fictional Saudi auto-parts seller. No real company, brand, supplier, competitor
or customer is represented, and nothing here is any real business's data.

The simulation mirrors how the Saudi spare-parts market is commonly structured:
the same part is priced very differently by agency/dealer, aftermarket chain,
online marketplace and used-parts (tashleeh) channels, and cash prices differ
from credit prices. Those channel patterns are assumptions, documented below —
not measurements of any real market participant.

## Files

| File | Raw rows | Clean rows | Grain |
|------|----------|------------|-------|
| `parts_catalogue_simulated.csv` | 404 | 400 SKUs | one row per SKU (+4 duplicates) |
| `competitor_prices_simulated.csv` | 2,602 | 2,521 observations | one row per competitor price check |
| `quotes_simulated.csv` | 3,618 | 3,600 quotes | one row per quote (+18 duplicates) |

## Generation rules (summary)

- Each SKU has a latent true market price from cost, brand tier
  (OEM / premium aftermarket / budget) and category margin. The latent price
  is a generation device only — it is **not** shipped in the CSVs; the
  analysis must estimate the market from competitor observations, exactly as
  a real category analyst would.
- Our list price sits around the true market with pricing error; ~14% of SKUs
  carry stale prices (materially too high or too low).
- Competitor observations scatter by channel (agency premium, online
  discount, tashleeh used much cheaper and not like-for-like) and payment
  terms (credit premium). The analysis benchmarks against independent
  channels (aftermarket chain + online) and reports agency/tashleeh separately.
- Quote win probability falls as quoted price rises above market, rises with
  credit terms and stock availability, and falls with promised delivery days.
  Discounts follow segment habits (fleet/workshop deepest) with extra leakage
  on fast-moving parts sold B2B.
- Lost reasons are attributed from the dominant friction (price, stock,
  delivery, credit terms, competitor offer) plus noise.

## Messy-data realism (handled in `notebooks/analysis.py`, logged)

- 4 duplicate catalogue rows, 25 duplicate competitor observations,
  18 duplicate quotes — dropped by ID / exact duplicate.
- 45 missing competitor prices — dropped (a missing price is not a zero price).
- 11 competitor prices typed with an extra zero (~10× the SKU median) —
  dropped by an outlier fence (price vs SKU median ratio > 3 or < 0.2).
- 8 missing stock quantities — treated as zero (unknown stock cannot be promised).

## Data dictionary

### parts_catalogue_simulated.csv
`part_id` synthetic SKU id · `category` (Brakes, Suspension & Steering,
Filters & Service, Electrical & Battery, Cooling & AC, Engine Parts,
Body & Lighting, Tyres & Wheels) · `brand_tier` OEM / Premium aftermarket /
Budget aftermarket · `vehicle_segment` Sedan / SUV / Pickup / Van ·
`supplier` generic Supplier A–H · `cost_sar` unit cost · `list_price_sar`
our list price · `stock_qty` units on hand · `lead_time_days` replenishment
lead time · `annual_demand_units` yearly demand (ABC input).

### competitor_prices_simulated.csv
`part_id` · `competitor_channel` Agency / dealer, Aftermarket chain, Online
marketplace, Tashleeh (used) · `competitor_price_sar` observed price ·
`payment_terms` Cash / Credit · `observed_date` · `competitor_in_stock`.

### quotes_simulated.csv
`quote_id` · `quote_date` · `part_id` · `customer_segment` Workshop / Fleet /
Retail / Insurer · `quoted_price_sar` · `discount_pct` off list ·
`payment_terms` Cash / Credit · `quantity` · `stock_available` at quote time ·
`delivery_days_promised` · `outcome` Won / Lost · `lost_reason` (blank if won) ·
`margin_pct` gross margin at quoted price.

## What this data can and cannot prove

It proves method: market-index construction, ABC classification, win-rate
statistics, elasticity modelling, margin-leak accounting and repricing logic.
It cannot prove how any real Saudi seller, channel or category performs, and
no number here should be quoted as a Saudi market fact.
