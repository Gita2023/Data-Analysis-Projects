"""
Project 02 — Auto Parts Pricing & Margin Leak: SIMULATED data generator.

Generates a fictional Saudi auto-parts seller's catalogue, competitor price
observations and quote history with a fixed seed. No real company, brand,
supplier or customer is represented. The structure mirrors how the Saudi
spare-parts market is commonly described: the same part is priced very
differently by agency/dealer, aftermarket chain, online marketplace and
used-parts (tashleeh) channels, and cash prices differ from credit prices.

Causal structure (documented so relationships must be discovered, not read):
  * Each SKU has a latent "true market price" from cost, brand tier and
    category. Our list price is set around it with pricing error — some SKUs
    are stale/mispriced in both directions.
  * Competitor observations scatter around the true market price by channel
    (agency premium, online discount, tashleeh used = much cheaper and NOT
    like-for-like) and payment terms (credit carries a premium).
  * Quote win probability falls as quoted price rises above the market,
    rises with credit terms and stock availability, and falls with long
    promised delivery. Discounts leak margin, especially on fast-moving
    (A-class) parts sold to workshops/fleets.

Messy-data realism (documented, handled in analysis cleaning):
  * duplicate catalogue rows, duplicate competitor observations and quotes
  * missing competitor prices, missing stock quantities
  * a few competitor prices typed with an extra zero (10x outliers)

Run:  python data/generate_data.py
Outputs CSVs next to this script. Identical every run (seed 42).
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)
DATA_DIR = Path(__file__).resolve().parent

N_SKUS = 400
N_QUOTES = 3600

CATEGORIES = {
    # category: (median cost SAR, demand popularity, target margin)
    "Brakes": (180, 1.3, 0.32),
    "Suspension & Steering": (420, 1.0, 0.34),
    "Filters & Service": (55, 1.8, 0.38),
    "Electrical & Battery": (260, 1.1, 0.30),
    "Cooling & AC": (380, 0.9, 0.33),
    "Engine Parts": (650, 0.7, 0.36),
    "Body & Lighting": (300, 0.8, 0.35),
    "Tyres & Wheels": (520, 0.6, 0.22),
}
BRAND_TIERS = {"OEM": 1.45, "Premium aftermarket": 1.0, "Budget aftermarket": 0.68}
VEHICLE_SEGMENTS = ["Sedan", "SUV", "Pickup", "Van / Light truck"]
SUPPLIERS = [f"Supplier {c}" for c in "ABCDEFGH"]
CHANNELS = {
    # channel: (price factor vs true market, share, like-for-like?)
    "Agency / dealer": (1.28, 0.22, True),
    "Aftermarket chain": (1.00, 0.38, True),
    "Online marketplace": (0.93, 0.28, True),
    "Tashleeh (used)": (0.55, 0.12, False),
}
SEGMENTS = {
    # segment: (share, typical discount, credit probability)
    "Workshop": (0.42, 0.07, 0.55),
    "Fleet": (0.18, 0.10, 0.80),
    "Retail": (0.30, 0.03, 0.08),
    "Insurer": (0.10, 0.08, 0.90),
}


def build_catalogue() -> pd.DataFrame:
    cats = list(CATEGORIES)
    cat_p = np.array([CATEGORIES[c][1] for c in cats], dtype=float)
    cat_p /= cat_p.sum()
    category = rng.choice(cats, size=N_SKUS, p=cat_p)
    tier = rng.choice(list(BRAND_TIERS), size=N_SKUS, p=[0.28, 0.44, 0.28])
    vehicle = rng.choice(VEHICLE_SEGMENTS, size=N_SKUS, p=[0.42, 0.33, 0.17, 0.08])

    base_cost = np.array([CATEGORIES[c][0] for c in category], dtype=float)
    tier_mult = np.array([BRAND_TIERS[t] for t in tier])
    cost = base_cost * tier_mult * rng.lognormal(0, 0.45, N_SKUS)
    cost = np.clip(cost, 12, 6000).round(2)

    target_margin = np.array([CATEGORIES[c][2] for c in category])
    # Latent true market (cash, like-for-like) price.
    true_market = cost / (1 - target_margin) * rng.lognormal(0, 0.07, N_SKUS)
    # Our list price: mostly near market, with pricing error; ~18% stale prices.
    pricing_error = rng.lognormal(0, 0.07, N_SKUS)
    stale = rng.random(N_SKUS) < 0.14
    pricing_error[stale] *= rng.choice([0.82, 1.22], size=stale.sum()) * rng.lognormal(
        0, 0.05, stale.sum()
    )
    list_price = (true_market * pricing_error).round(2)

    popularity = np.array([CATEGORIES[c][1] for c in category])
    annual_demand = np.maximum(
        2, np.round(rng.lognormal(np.log(90 * popularity), 0.95, N_SKUS))
    ).astype(int)
    # Stock: fast movers usually stocked; some stockouts and dead stock.
    months_cover = rng.gamma(2.2, 1.1, N_SKUS)
    stock_qty = np.round(annual_demand / 12 * months_cover).astype(int)
    stock_qty[rng.random(N_SKUS) < 0.10] = 0
    lead_time = np.clip(np.round(rng.gamma(3.0, 3.2, N_SKUS)), 1, 45).astype(int)

    df = pd.DataFrame(
        {
            "part_id": [f"SKU-{i:04d}" for i in range(1, N_SKUS + 1)],
            "category": category,
            "brand_tier": tier,
            "vehicle_segment": vehicle,
            "supplier": rng.choice(SUPPLIERS, size=N_SKUS),
            "cost_sar": cost,
            "list_price_sar": list_price,
            "stock_qty": stock_qty.astype(float),
            "lead_time_days": lead_time,
            "annual_demand_units": annual_demand,
            "_true_market_sar": true_market.round(2),
        }
    )
    # Messy realism: missing stock on a few rows, duplicate catalogue rows.
    df.loc[rng.choice(df.index, 8, replace=False), "stock_qty"] = np.nan
    dup = df.sample(4, random_state=SEED)
    return pd.concat([df, dup], ignore_index=True)


def build_competitor_obs(catalogue: pd.DataFrame) -> pd.DataFrame:
    cat = catalogue.drop_duplicates("part_id")
    rows = []
    start = pd.Timestamp("2026-07-01")
    for _, sku in cat.iterrows():
        n_obs = int(rng.integers(4, 10))
        for _ in range(n_obs):
            channel = rng.choice(
                list(CHANNELS), p=[v[1] for v in CHANNELS.values()]
            )
            factor = CHANNELS[channel][0]
            terms = "Credit" if rng.random() < 0.35 else "Cash"
            price = sku["_true_market_sar"] * factor * rng.lognormal(0, 0.06)
            if terms == "Credit":
                price *= 1.045  # credit premium
            rows.append(
                {
                    "part_id": sku["part_id"],
                    "competitor_channel": channel,
                    "competitor_price_sar": round(float(price), 2),
                    "payment_terms": terms,
                    "observed_date": (start + pd.Timedelta(days=int(rng.integers(0, 170)))).date().isoformat(),
                    "competitor_in_stock": bool(rng.random() < 0.82),
                }
            )
    df = pd.DataFrame(rows)
    # Messy realism: missing prices, 10x typed outliers, duplicates.
    df.loc[rng.choice(df.index, 45, replace=False), "competitor_price_sar"] = np.nan
    out_idx = rng.choice(df.index, 12, replace=False)
    df.loc[out_idx, "competitor_price_sar"] = (
        df.loc[out_idx, "competitor_price_sar"] * 10
    ).round(2)
    dup = df.sample(25, random_state=SEED)
    return pd.concat([df, dup], ignore_index=True).sample(
        frac=1, random_state=SEED
    ).reset_index(drop=True)


def build_quotes(catalogue: pd.DataFrame) -> pd.DataFrame:
    cat = catalogue.drop_duplicates("part_id").reset_index(drop=True)
    # Fast-moving SKUs get quoted more often.
    weights = cat["annual_demand_units"].to_numpy(dtype=float)
    weights /= weights.sum()
    sku_idx = rng.choice(len(cat), size=N_QUOTES, p=weights)
    skus = cat.iloc[sku_idx].reset_index(drop=True)

    seg_names = list(SEGMENTS)
    segment = rng.choice(seg_names, size=N_QUOTES, p=[SEGMENTS[s][0] for s in seg_names])
    base_discount = np.array([SEGMENTS[s][1] for s in segment])
    credit_p = np.array([SEGMENTS[s][2] for s in segment])
    terms = np.where(rng.random(N_QUOTES) < credit_p, "Credit", "Cash")

    # Discount: segment habit + noise; extra leakage on fast movers to B2B.
    demand_rank = skus["annual_demand_units"].rank(pct=True).to_numpy()
    leak = np.where(
        (demand_rank > 0.8) & np.isin(segment, ["Workshop", "Fleet"]),
        rng.gamma(2.0, 0.022, N_QUOTES),
        0.0,
    )
    discount = np.clip(base_discount + rng.normal(0, 0.045, N_QUOTES) + leak, 0, 0.42)
    quoted = (skus["list_price_sar"].to_numpy() * (1 - discount)).round(2)
    price_index = quoted / skus["_true_market_sar"].to_numpy()

    stock_available = (skus["stock_qty"].fillna(0).to_numpy() > 0) & (
        rng.random(N_QUOTES) < 0.92
    )
    delivery_days = np.where(
        stock_available,
        rng.integers(0, 3, N_QUOTES),
        np.clip(skus["lead_time_days"].to_numpy() + rng.integers(-2, 6, N_QUOTES), 2, 50),
    )
    quantity = np.where(
        np.isin(segment, ["Fleet", "Workshop"]),
        rng.integers(1, 9, N_QUOTES),
        rng.integers(1, 3, N_QUOTES),
    )

    # Win model: price vs market dominates; credit + stock help; delay hurts.
    logit = (
        -0.85
        - 6.2 * (price_index - 1.0)
        + 0.75 * (terms == "Credit")
        + 1.05 * stock_available
        - 0.055 * delivery_days
        + np.where(segment == "Retail", -0.25, 0.0)
        + rng.normal(0, 0.35, N_QUOTES)
    )
    win_p = 1 / (1 + np.exp(-logit))
    won = rng.random(N_QUOTES) < win_p

    # Lost reason: attributed from the dominant friction, with noise.
    reasons = []
    for i in range(N_QUOTES):
        if won[i]:
            reasons.append("")
            continue
        scores = {
            "Price too high": max(0.0, (price_index[i] - 0.98)) * 6 + rng.gamma(1.5, 0.25),
            "Out of stock": (0.0 if stock_available[i] else 1.6) + rng.gamma(1.2, 0.2),
            "Delivery too slow": max(0.0, delivery_days[i] - 4) * 0.14 + rng.gamma(1.2, 0.2),
            "Credit terms": (0.9 if terms[i] == "Cash" and segment[i] in ("Workshop", "Fleet") else 0.05)
            + rng.gamma(1.0, 0.18),
            "Competitor offer": 0.55 + rng.gamma(1.4, 0.25),
        }
        reasons.append(max(scores, key=scores.get))

    start = pd.Timestamp("2026-07-01")
    dates = start + pd.to_timedelta(rng.integers(0, 173, N_QUOTES), unit="D")
    margin_pct = (quoted - skus["cost_sar"].to_numpy()) / quoted

    df = pd.DataFrame(
        {
            "quote_id": [f"Q-{i:05d}" for i in range(1, N_QUOTES + 1)],
            "quote_date": dates.strftime("%Y-%m-%d"),
            "part_id": skus["part_id"],
            "customer_segment": segment,
            "quoted_price_sar": quoted,
            "discount_pct": discount.round(4),
            "payment_terms": terms,
            "quantity": quantity,
            "stock_available": stock_available,
            "delivery_days_promised": delivery_days.astype(int),
            "outcome": np.where(won, "Won", "Lost"),
            "lost_reason": reasons,
            "margin_pct": margin_pct.round(4),
        }
    )
    dup = df.sample(18, random_state=SEED)
    return pd.concat([df, dup], ignore_index=True)


def main() -> None:
    catalogue = build_catalogue()
    competitor = build_competitor_obs(catalogue)
    quotes = build_quotes(catalogue)

    # The latent market price is a generation device, not observable data:
    # never ship it. Analysts must estimate the market from observations.
    catalogue_out = catalogue.drop(columns=["_true_market_sar"])
    catalogue_out.to_csv(DATA_DIR / "parts_catalogue_simulated.csv", index=False)
    competitor.to_csv(DATA_DIR / "competitor_prices_simulated.csv", index=False)
    quotes.to_csv(DATA_DIR / "quotes_simulated.csv", index=False)

    print("SIMULATED data written (seed 42) — no real company is represented.")
    print(f"  parts_catalogue_simulated.csv   {len(catalogue_out):>6,} rows (incl. duplicates)")
    print(f"  competitor_prices_simulated.csv {len(competitor):>6,} rows (incl. duplicates)")
    print(f"  quotes_simulated.csv            {len(quotes):>6,} rows (incl. duplicates)")


if __name__ == "__main__":
    main()
