# Data — simulated, honestly

**All data in this project is simulated** (`generate_data.py`, seed 42). It represents a fictional multi-category Saudi retailer. No real retailer, brand, store or customer is represented, and no number here is a real company's result.

## File

| File | Rows | Grain |
|------|------|-------|
| `daily_sales_simulated.csv` | 8,796 raw (8,768 clean) | one row per day × category, 2023-01-01 to 2025-12-31, 8 categories |

## Ramadan / Eid windows used (approximations)

Actual Ramadan start depends on moon sighting; these windows approximate the observed dates and move ~11 days earlier each Gregorian year — the key forecasting fact in this project.

| Year | Ramadan | Eid al-Fitr from |
|------|---------|------------------|
| 2023 | 23 Mar – 20 Apr | 21 Apr |
| 2024 | 11 Mar – 9 Apr | 10 Apr |
| 2025 | 1 Mar – 29 Mar | 30 Mar |
| 2026 (forecast target) | ~18 Feb – 19 Mar | ~20 Mar |

## Generation rules (summary)

- **Categories:** Dates & Ramadan Foods, Beverages, Sweets & Chocolate, Home & Kitchen, Electronics, Fashion, Beauty & Personal Care, Toys & Gifts — each with its own baseline daily units, average price and phase multipliers.
- **Calendar phases:** baseline, pre-Ramadan stock-up (14 days, ramping), Ramadan early/mid/last-10-days, Eid (3 days), White Friday (last Friday of November ±3 days), National Day (23 Sep ±2), back-to-school, summer. Food/beverage categories surge pre-Ramadan and early Ramadan; fashion/beauty/toys surge in the last 10 days and Eid; electronics dips in Ramadan and spikes at White Friday.
- **Weekly pattern:** Saudi weekend Friday–Saturday; grocery peaks Thursday–Friday, discretionary peaks Friday–Saturday.
- **Payday effect:** month-end (day ≥26) uplift, stronger for discretionary categories.
- **Promotions:** more frequent/deeper in peak seasons (White Friday discounts 20–50%); demand responds with category-specific elasticity.
- **Trend:** ~6% annual demand growth, ~3% annual price inflation; category-month random effects; lognormal daily noise.
- **Stockouts censor sales:** stockout probability rises with the demand multiplier; on stockout days observed units are cut to 55–85% of demand. Observed sales therefore *understate* true peak demand — the analysis reports uplift with and without stockout days.

## Messy data injected (cleaning is logged in `notebooks/analysis.py`)

28 duplicate rows · 35 missing `units_sold` · 25 missing `revenue_sar` · 40 missing `discount_pct` · 9 prices typed ~10× too high · 3 negative unit values (sign errors).

## Data dictionary

| Column | Meaning |
|--------|---------|
| `date` | Gregorian date |
| `category` | Product category (8 values) |
| `phase` | Calendar phase (see generation rules) |
| `ramadan_flag` / `eid_flag` | 1 during Ramadan / Eid window |
| `days_to_ramadan` | >0 days until Ramadan starts; 0 on day 1, then negative as Ramadan progresses |
| `units_sold` | Observed units sold that day (censored on stockout days) |
| `avg_price_sar` | Average net price per unit, SAR |
| `revenue_sar` | `units_sold × avg_price_sar` |
| `promotion_flag` / `discount_pct` | Promotion active; discount depth 0–0.50 |
| `online_share_pct` | Share of units via online channel |
| `stockout_flag` | 1 if the category stocked out that day (sales censored) |
