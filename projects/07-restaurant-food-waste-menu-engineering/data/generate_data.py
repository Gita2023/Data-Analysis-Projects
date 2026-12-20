"""Generate SIMULATED Saudi restaurant-group data (seed 42).

A fictional 3-branch restaurant group (Riyadh / Jeddah / Dammam), 12 months
of daily item-level sales + a daily waste log. No real company, branch, menu
or customer is represented. Causal structure is designed so the analysis can
find it: forecast-error overproduction, fresh-ingredient spoilage, Ramadan
iftar waste, and delivery-app commission margin erosion.
"""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
ROOT = Path(__file__).resolve().parent
DATES = pd.date_range("2025-01-01", "2025-12-31", freq="D")
# Ramadan 2025 approx 1-29 Mar (documented approximation, as in Project 3)
RAMADAN = (pd.Timestamp("2025-03-01"), pd.Timestamp("2025-03-29"))
EID = (pd.Timestamp("2025-03-30"), pd.Timestamp("2025-04-02"))
BRANCHES = {"Riyadh": 1.25, "Jeddah": 1.0, "Dammam": 0.8}  # relative size
CHANNELS = ["dine-in", "takeaway", "delivery-app"]
COMMISSION = {"dine-in": 0.0, "takeaway": 0.0, "delivery-app": 0.28}

# name, category, price_sar, food_cost_sar, base_units_per_day (per branch scale 1), complexity 1-3, fresh_share
MENU = [
    ("Chicken Kabsa", "mains", 42, 15.5, 46, 2, 0.55), ("Lamb Kabsa", "mains", 68, 30.0, 26, 2, 0.55),
    ("Chicken Mandi", "mains", 45, 16.5, 40, 2, 0.55), ("Meat Haneeth", "mains", 74, 34.0, 15, 3, 0.6),
    ("Shrimp Sayadiyah", "mains", 62, 27.0, 14, 3, 0.8), ("Vegetable Biryani", "mains", 32, 10.0, 18, 2, 0.6),
    ("Chicken Biryani", "mains", 40, 14.0, 34, 2, 0.55), ("Beef Stroganoff", "mains", 58, 25.0, 9, 3, 0.65),
    ("Grilled Salmon", "mains", 79, 38.0, 8, 3, 0.85), ("Pasta Alfredo", "mains", 48, 17.0, 20, 2, 0.5),
    ("Mixed Grill Platter", "grills", 89, 40.0, 17, 3, 0.7), ("Chicken Shawarma Plate", "grills", 36, 12.5, 44, 2, 0.6),
    ("Beef Shawarma Wrap", "grills", 24, 9.5, 38, 1, 0.6), ("Chicken Shawarma Wrap", "grills", 20, 7.0, 55, 1, 0.6),
    ("Lamb Kofta", "grills", 52, 23.0, 16, 2, 0.65), ("Chicken Tikka", "grills", 46, 18.0, 19, 2, 0.65),
    ("Falafel Wrap", "grills", 16, 5.0, 27, 1, 0.45), ("Halloumi Wrap", "grills", 26, 10.5, 12, 1, 0.55),
    ("Foul Medames", "breakfast", 18, 5.5, 22, 1, 0.4), ("Shakshuka", "breakfast", 24, 8.0, 16, 2, 0.6),
    ("Liver Plate (Kibdah)", "breakfast", 28, 11.0, 13, 2, 0.75), ("Cheese Fatayer", "breakfast", 14, 4.5, 25, 1, 0.4),
    ("Zaatar Manakish", "breakfast", 15, 4.0, 21, 1, 0.35), ("Eggs & Cheese Plate", "breakfast", 22, 7.5, 15, 1, 0.55),
    ("Kunafa", "desserts", 28, 10.0, 24, 2, 0.5), ("Basbousa", "desserts", 18, 6.0, 17, 1, 0.4),
    ("Umm Ali", "desserts", 26, 9.5, 13, 2, 0.55), ("Date Pudding", "desserts", 30, 11.0, 10, 2, 0.45),
    ("Cheesecake Slice", "desserts", 32, 13.0, 11, 2, 0.6), ("Fruit Salad", "desserts", 24, 10.0, 9, 1, 0.9),
    ("Saudi Coffee Pot", "beverages", 25, 5.0, 30, 1, 0.2), ("Mint Lemonade", "beverages", 18, 5.5, 33, 1, 0.7),
    ("Fresh Orange Juice", "beverages", 20, 8.0, 21, 1, 0.9), ("Avocado Smoothie", "beverages", 28, 12.0, 12, 2, 0.9),
    ("Soft Drink", "beverages", 7, 2.2, 70, 1, 0.0), ("Mineral Water", "beverages", 4, 1.0, 85, 1, 0.0),
    ("Iced Spanish Latte", "beverages", 24, 7.5, 26, 1, 0.4), ("Karak Tea", "beverages", 12, 3.0, 29, 1, 0.3),
    ("Fattoush Salad", "sides", 22, 7.5, 20, 1, 0.85), ("Tabbouleh", "sides", 20, 6.5, 16, 1, 0.85),
    ("Hummus Plate", "sides", 19, 6.0, 23, 1, 0.5), ("French Fries", "sides", 16, 5.0, 48, 1, 0.3),
    ("Garlic Sauce Extra", "sides", 5, 1.2, 40, 1, 0.4), ("Sambosa (6 pc)", "sides", 18, 6.5, 26, 2, 0.55),
    ("Lentil Soup", "sides", 17, 5.0, 18, 1, 0.5), ("Grilled Vegetables", "sides", 26, 10.0, 8, 2, 0.85),
    ("Chicken Burger", "mains", 38, 14.5, 29, 2, 0.6), ("Beef Burger", "mains", 44, 19.0, 23, 2, 0.65),
    ("Caesar Salad", "sides", 34, 13.0, 14, 2, 0.8), ("Seafood Platter", "mains", 119, 58.0, 5, 3, 0.85),
]
menu = pd.DataFrame(MENU, columns=["item_name", "category", "price_sar", "food_cost_sar",
                                   "base_units", "prep_complexity", "fresh_share"])
menu.insert(0, "item_id", [f"ITM-{i+1:03d}" for i in range(len(menu))])
menu["margin_pct"] = (100 * (menu.price_sar - menu.food_cost_sar) / menu.price_sar).round(1)

# Popularity drift: a few items are quietly dying / rising (menu-engineering story)
menu["trend_per_month"] = rng.normal(0, 0.012, len(menu)).round(4)
menu.loc[menu.item_name.isin(["Beef Stroganoff", "Fruit Salad", "Grilled Vegetables"]), "trend_per_month"] = -0.035
menu.loc[menu.item_name.isin(["Iced Spanish Latte", "Chicken Burger", "Kunafa"]), "trend_per_month"] = 0.03

sales, waste = [], []
for date in DATES:
    month = date.month
    ramadan = RAMADAN[0] <= date <= RAMADAN[1]
    eid = EID[0] <= date <= EID[1]
    weekend = date.day_of_week in (4, 5)          # Fri/Sat Saudi weekend
    payday = date.day >= 27 or date.day <= 2
    summer = month in (6, 7, 8)
    for branch, scale in BRANCHES.items():
        # Kitchen forecasts covers with error; over-forecast -> overproduction waste
        day_factor = (1.28 if weekend else 1.0) * (1.12 if payday else 1.0) * (0.92 if summer else 1.0)
        if ramadan:
            day_factor *= 0.82                  # daytime collapse, iftar spike nets lower covers
        if eid:
            day_factor *= 1.35
        forecast_error = rng.normal(0, 0.16)    # kitchen's cover forecast error that day
        covers_true = 420 * scale * day_factor * rng.normal(1, 0.07)
        covers_forecast = covers_true * (1 + forecast_error)
        for _, it in menu.iterrows():
            cat = it.category
            f = day_factor * (1 + it.trend_per_month) ** (month - 1)
            if ramadan:
                f *= {"breakfast": 0.25, "beverages": 1.25, "desserts": 1.45, "mains": 1.05,
                      "grills": 1.0, "sides": 1.15}[cat]
            if eid:
                f *= 1.15
            promo = rng.random() < 0.06
            discount = float(rng.choice([0.1, 0.15, 0.2])) if promo else 0.0
            lam = max(it.base_units * scale * f * (1 + 1.6 * discount), 0.05)
            units = rng.poisson(lam)
            if units == 0:
                continue
            # channel split: delivery grows in summer/Ramadan evenings
            p_del = 0.30 + (0.10 if summer else 0) + (0.08 if ramadan else 0)
            probs = np.array([1 - p_del - 0.22, 0.22, p_del]); probs /= probs.sum()
            split = rng.multinomial(units, probs)
            price = it.price_sar * (1 - discount)
            # One row per branch-item-day; channel split kept as columns
            # (units_dine_in / takeaway / delivery) to keep the CSV lean.
            sales.append(dict(date=date.date(), branch=branch, item_id=it.item_id,
                              units=int(units), units_dine_in=int(split[0]),
                              units_takeaway=int(split[1]), units_delivery=int(split[2]),
                              unit_price_sar=round(price, 2),
                              discount_pct=round(100 * discount, 1),
                              revenue_sar=round(units * price, 2),
                              revenue_delivery_sar=round(split[2] * price, 2),
                              food_cost_sar=round(units * it.food_cost_sar, 2),
                              commission_sar=round(split[2] * price * COMMISSION['delivery-app'], 2),
                              ramadan=int(ramadan), weekend=int(weekend)))
        # ---- waste log: one row per reason per branch-day (aggregated like a real log) ----
        food_purchases_day = covers_true * 26 * rng.normal(1, 0.05)   # SAR of food used/purchased proxy
        overprod = max(forecast_error, 0) * food_purchases_day * 0.55
        if ramadan:
            overprod *= 1.7                     # iftar buffet overproduction
        spoilage = food_purchases_day * rng.uniform(0.012, 0.03) * (1.35 if summer else 1.0)
        trim = food_purchases_day * rng.uniform(0.010, 0.02)
        plate = covers_true * rng.uniform(0.55, 1.05) * (1.5 if ramadan else 1.0)  # SAR value of plate waste
        cancelled = covers_true * rng.uniform(0.08, 0.30) * (1.6 if ramadan else 1.0)
        storage = food_purchases_day * rng.uniform(0.002, 0.012)
        for reason, cost in [("overproduction", overprod), ("spoilage/expiry", spoilage),
                             ("prep trim", trim), ("plate waste", plate),
                             ("cancelled orders", cancelled), ("storage/handling", storage)]:
            if cost <= 0:
                continue
            waste.append(dict(date=date.date(), branch=branch, waste_reason=reason,
                              waste_cost_sar=round(float(cost), 2),
                              waste_kg=round(float(cost) / rng.uniform(14, 22), 2),
                              covers_served=int(round(covers_true)),
                              covers_forecast=int(round(covers_forecast)),
                              forecast_error_pct=round(100 * forecast_error, 1),
                              food_purchases_sar=round(float(food_purchases_day), 2),
                              ramadan=int(ramadan), weekend=int(weekend)))

sales = pd.DataFrame(sales); waste = pd.DataFrame(waste)
menu_out = menu.drop(columns=["base_units", "trend_per_month", "fresh_share"]).copy()
menu_out["simulated"] = "SIMULATED"
# Labelling: filenames, menu simulated column, data/README and dashboard badge.
# (Repeated SIMULATED columns omitted from the two large CSVs to keep the repo lean.)

# ---- documented messy data (cleaning must handle it) ----
sales = pd.concat([sales, sales.sample(60, random_state=1)], ignore_index=True)          # duplicates
waste = pd.concat([waste, waste.sample(25, random_state=2)], ignore_index=True)          # duplicates
idx = rng.choice(sales.index, 40, replace=False); sales.loc[idx, "revenue_sar"] = np.nan  # missing revenue
idx = rng.choice(waste.index, 20, replace=False); waste.loc[idx, "waste_kg"] = np.nan      # missing kg
idx = rng.choice(sales.index, 10, replace=False); sales.loc[idx, "unit_price_sar"] *= 10   # price x10 typos
idx = rng.choice(sales.index, 8, replace=False); sales.loc[idx, "units"] = -sales.loc[idx, "units"]  # negative units

menu_out.to_csv(ROOT / "menu_items_simulated.csv", index=False)
sales.to_csv(ROOT / "daily_item_sales_simulated.csv", index=False)
waste.to_csv(ROOT / "waste_log_simulated.csv", index=False)
print(f"SIMULATED menu items: {len(menu_out)} | sales rows: {len(sales)} | waste rows: {len(waste)}")
print(f"Period {DATES.min().date()} to {DATES.max().date()} | branches {list(BRANCHES)}")
