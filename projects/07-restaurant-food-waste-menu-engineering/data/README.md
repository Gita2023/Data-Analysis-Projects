# Data — SIMULATED

All data in this folder is **simulated** (seed 42, `generate_data.py`). The restaurant
group, branches, menu, sales and waste log are fictional. No real company or customer
is represented. Patterns are designed to mirror real Saudi restaurant operations so the
method can be demonstrated and sold; magnitudes are illustrative, not a real result.

Calibration context: a published family-restaurant study found ≥20% of served food
wasted, with bread/rice waste above 50% for those items and most sampled restaurants
having no waste-reduction strategy (see `docs/PROJECT_IDEAS_PHASE2.md` for the source).
This simulation's waste is 11.8% of food purchases — deliberately more conservative.

## Files

| File | Rows (raw) | Contents |
|---|---:|---|
| `menu_items_simulated.csv` | 50 | Menu: category, price, food cost, margin %, prep complexity |
| `daily_item_sales_simulated.csv` | 54,778 | One row per branch-item-day: units by channel, revenue, food cost, delivery commission |
| `waste_log_simulated.csv` | 6,011 | One row per branch-day-reason: waste SAR/kg, covers served vs forecast, food purchases |

Period: 2025-01-01 to 2025-12-31. Branches: Riyadh, Jeddah, Dammam (relative sizes 1.25 / 1.0 / 0.8).
Ramadan window approximated as 1–29 Mar 2025, Eid 30 Mar–2 Apr 2025. Saudi weekend = Fri/Sat.
Delivery-app commission assumed 28% of delivery revenue.

## Designed causal structure

- Kitchen forecasts covers with error (σ≈16%); over-forecast → overproduction waste,
  amplified ×1.7 in Ramadan (iftar buffet behaviour).
- Spoilage rises in summer; plate waste and cancelled orders spike in Ramadan.
- Breakfast collapses in Ramadan; desserts/beverages surge; Eid and payday lift demand.
- Delivery share rises in summer and Ramadan; commission erodes channel margin.
- A few items trend up (Iced Spanish Latte, Chicken Burger, Kunafa) or down
  (Beef Stroganoff, Fruit Salad, Grilled Vegetables) for the menu-engineering story.

## Documented messy data (cleaning must handle it)

- 60 duplicate sales rows, 25 duplicate waste rows
- 40 missing revenue values, 20 missing waste_kg values
- 10 unit-price ×10 typos, 8 negative-unit rows

## Data dictionary (key fields)

Sales: `date, branch, item_id, units, units_dine_in/takeaway/delivery, unit_price_sar,
discount_pct, revenue_sar, revenue_delivery_sar, food_cost_sar, commission_sar, ramadan, weekend`
(join `menu_items_simulated.csv` on `item_id` for name/category/price/cost).

Waste: `date, branch, waste_reason` (overproduction, spoilage/expiry, prep trim, plate waste,
cancelled orders, storage/handling), `waste_cost_sar, waste_kg, covers_served, covers_forecast,
forecast_error_pct, food_purchases_sar, ramadan, weekend`.
Note: `covers_*` and `food_purchases_sar` repeat on each reason row for a branch-day —
deduplicate to branch-day before summing purchases.
