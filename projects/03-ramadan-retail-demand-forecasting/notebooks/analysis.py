"""
Project 03 — Ramadan Retail Demand Forecasting (SIMULATED data).

Full A-to-Z analysis following docs/A_TO_Z_PROCESS.md:
  framing -> cleaning/validation -> KPIs -> EDA & decomposition ->
  statistics -> forecasting (baselines vs calendar regression, time-based
  hold-out on Ramadan 2025) -> next-Ramadan forecast -> inventory simulation
  -> dashboard export.

Every number in the README and dashboard comes from this script's output
(reports/results.json). Data is simulated (data/generate_data.py, seed 42);
no real retailer is represented. Ramadan windows are approximations.

Run from the project folder:
    python data/generate_data.py
    python notebooks/analysis.py
"""

import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["svg.hashsalt"] = "ormita-analytics-lab"
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SEED = 42
rng = np.random.default_rng(SEED)
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data"
REPORTS_DIR = PROJECT_DIR / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
DASHBOARD_PATH = PROJECT_DIR / "dashboard" / "index.html"

NAVY, TEAL, SKY, AMBER, RED = "#0f2a43", "#0d9488", "#0284c7", "#d97706", "#dc2626"
plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white",
    "axes.edgecolor": "#cbd5e1", "axes.labelcolor": NAVY,
    "xtick.color": "#334155", "ytick.color": "#334155",
    "text.color": NAVY, "font.family": "DejaVu Sans",
})

# Approximate Ramadan/Eid windows (moon-sighting dependent in reality).
RAMADAN_WINDOWS = [
    (pd.Timestamp("2023-03-23"), pd.Timestamp("2023-04-20"), pd.Timestamp("2023-04-21")),
    (pd.Timestamp("2024-03-11"), pd.Timestamp("2024-04-09"), pd.Timestamp("2024-04-10")),
    (pd.Timestamp("2025-03-01"), pd.Timestamp("2025-03-29"), pd.Timestamp("2025-03-30")),
    (pd.Timestamp("2026-02-18"), pd.Timestamp("2026-03-19"), pd.Timestamp("2026-03-20")),
]
PHASES = ["baseline", "pre_ramadan", "ramadan_early", "ramadan_mid", "ramadan_last10",
          "eid", "white_friday", "national_day", "back_to_school", "summer"]
LEAD_TIME_DAYS = {  # assumed supplier lead times for inventory planning
    "Dates & Ramadan Foods": 10, "Beverages": 7, "Sweets & Chocolate": 14,
    "Home & Kitchen": 21, "Electronics": 28, "Fashion": 35,
    "Beauty & Personal Care": 21, "Toys & Gifts": 28,
}
TEST_START, TEST_END = pd.Timestamp("2025-02-15"), pd.Timestamp("2025-04-05")
NEXT_START, NEXT_END = pd.Timestamp("2026-02-04"), pd.Timestamp("2026-03-22")


def white_friday(year: int) -> pd.Timestamp:
    d = pd.Timestamp(year=year, month=11, day=30)
    return d - pd.Timedelta(days=(d.day_of_week - 4) % 7)


def calendar(date: pd.Timestamp):
    """(phase, ramadan_flag, eid_flag, days_to_ramadan) — mirrors generate_data.py."""
    for start, end, eid in RAMADAN_WINDOWS:
        if start <= date <= end:
            day = (date - start).days
            phase = "ramadan_last10" if day >= 20 else "ramadan_early" if day < 10 else "ramadan_mid"
            return phase, 1, 0, -day
        if eid <= date <= eid + pd.Timedelta(days=2):
            return "eid", 0, 1, -((date - start).days)
        if 1 <= (start - date).days <= 14:
            return "pre_ramadan", 0, 0, (start - date).days
    future = [s for s, _, _ in RAMADAN_WINDOWS if s > date]
    days_to = (future[0] - date).days if future else 354
    if abs((date - white_friday(date.year)).days) <= 3:
        return "white_friday", 0, 0, days_to
    if date.month == 9 and abs(date.day - 23) <= 2:
        return "national_day", 0, 0, days_to
    if (date.month == 8 and date.day >= 18) or (date.month == 9 and date.day <= 5):
        return "back_to_school", 0, 0, days_to
    if date.month in (6, 7, 8):
        return "summer", 0, 0, days_to
    return "baseline", 0, 0, days_to


def features(frame: pd.DataFrame) -> pd.DataFrame:
    """Calendar features known in advance (usable for future forecasts)."""
    out = pd.DataFrame(index=frame.index)
    dates = pd.to_datetime(frame["date"])
    out["trend_years"] = (dates - pd.Timestamp("2023-01-01")).dt.days / 365.25
    out["discount_pct"] = frame["discount_pct"].fillna(0).values
    out["promotion_flag"] = frame["promotion_flag"].values
    out["payday"] = (dates.dt.day >= 26).astype(int).values
    out["days_to_ramadan_clipped"] = frame["days_to_ramadan"].clip(-35, 60).values
    out["pre_ramadan_ramp"] = np.where(
        frame["phase"] == "pre_ramadan", (15 - frame["days_to_ramadan"]) / 14, 0)
    for dow in range(7):
        out[f"dow_{dow}"] = (dates.dt.day_of_week == dow).astype(int).values
    for phase in PHASES[1:]:
        out[f"phase_{phase}"] = (frame["phase"] == phase).astype(int).values
    return out


def metrics(actual, pred):
    actual, pred = np.asarray(actual, float), np.asarray(pred, float)
    return dict(
        mae=float(np.mean(np.abs(actual - pred))),
        rmse=float(np.sqrt(np.mean((actual - pred) ** 2))),
        mape=float(np.mean(np.abs(actual - pred) / np.maximum(actual, 1))),
    )


def bootstrap_median_ratio(a, b, n=1000):
    """95% CI for median(a)/median(b) - 1 by bootstrap."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ratios = []
    for _ in range(n):
        ratios.append(np.median(rng.choice(a, len(a))) / np.median(rng.choice(b, len(b))) - 1)
    return [float(np.percentile(ratios, 2.5)), float(np.percentile(ratios, 97.5))]


def main():
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(DATA_DIR / "daily_sales_simulated.csv", parse_dates=["date"])
    log = {"raw_rows": int(len(raw))}

    # ---- 3. Cleaning & validation (every decision logged) -------------------
    df = raw.drop_duplicates().copy()
    log["duplicates_dropped"] = int(len(raw) - len(df))
    neg = df["units_sold"] < 0
    log["negative_units_set_missing"] = int(neg.sum())
    df.loc[neg, "units_sold"] = np.nan
    # Price outliers: >3x category median price (typed extra zero).
    med_price = df.groupby("category")["avg_price_sar"].transform("median")
    price_out = df["avg_price_sar"] > 3 * med_price
    log["price_outliers_replaced_with_category_median"] = int(price_out.sum())
    df.loc[price_out, "avg_price_sar"] = med_price[price_out]
    # Missing discount: 0 if no promotion, else category median promo discount.
    miss_disc = df["discount_pct"].isna()
    log["missing_discount_filled"] = int(miss_disc.sum())
    promo_med = df[df.promotion_flag == 1].groupby("category")["discount_pct"].median()
    df.loc[miss_disc & (df.promotion_flag == 0), "discount_pct"] = 0
    still = df["discount_pct"].isna()
    df.loc[still, "discount_pct"] = df.loc[still, "category"].map(promo_med)
    # Missing units: category x phase median (keeps the time grid complete).
    miss_units = df["units_sold"].isna()
    log["missing_units_imputed_category_phase_median"] = int(miss_units.sum())
    df.loc[miss_units, "units_sold"] = df[miss_units].apply(
        lambda r: df[(df.category == r.category) & (df.phase == r.phase)]["units_sold"].median(), axis=1)
    # Missing revenue (and revenue after price fixes): units x avg price.
    miss_rev = df["revenue_sar"].isna() | price_out
    log["revenue_recomputed"] = int(miss_rev.sum())
    df.loc[miss_rev, "revenue_sar"] = (df.loc[miss_rev, "units_sold"] * df.loc[miss_rev, "avg_price_sar"]).round(2)
    df = df.sort_values(["date", "category"]).reset_index(drop=True)
    expected = df["date"].nunique() * df["category"].nunique()
    assert len(df) == expected, f"grid incomplete: {len(df)} vs {expected}"
    assert (df["units_sold"] > 0).all() and df["revenue_sar"].notna().all()
    log["clean_rows"] = int(len(df))
    log["period"] = [str(df.date.min().date()), str(df.date.max().date())]
    categories = sorted(df.category.unique())

    # ---- KPIs ---------------------------------------------------------------
    ramadan = df[df.ramadan_flag == 1]
    baseline = df[df.phase == "baseline"]
    peak = df[df.phase.isin(["pre_ramadan", "ramadan_early", "ramadan_mid", "ramadan_last10", "eid"])]
    kpis = dict(
        days=int(df.date.nunique()), categories=len(categories), rows=int(len(df)),
        total_revenue_sar=int(df.revenue_sar.sum()),
        ramadan_revenue_share=float(ramadan.revenue_sar.sum() / df.revenue_sar.sum()),
        ramadan_days_per_year=round(len(ramadan) / len(categories) / 3, 1),
        stockout_rate_peak=float(peak.stockout_flag.mean()),
        stockout_rate_baseline=float(baseline.stockout_flag.mean()),
        online_share_ramadan=float(ramadan.online_share_pct.mean()),
        online_share_baseline=float(baseline.online_share_pct.mean()),
    )

    # ---- Uplift by category + statistics ------------------------------------
    uplift = {}
    for cat in categories:
        sub = df[df.category == cat]
        base = sub[sub.phase == "baseline"]["units_sold"]
        ram = sub[sub.ramadan_flag == 1]["units_sold"]
        ram_nostock = sub[(sub.ramadan_flag == 1) & (sub.stockout_flag == 0)]["units_sold"]
        pre = sub[sub.phase == "pre_ramadan"]["units_sold"]
        eid = sub[sub.eid_flag == 1]["units_sold"]
        wf = sub[sub.phase == "white_friday"]["units_sold"]
        u, p = stats.mannwhitneyu(ram, base, alternative="two-sided")
        r_rb = 1 - 2 * u / (len(ram) * len(base))  # rank-biserial (sign: ramadan higher -> negative)
        uplift[cat] = dict(
            baseline_median_units=float(base.median()),
            ramadan_median_units=float(ram.median()),
            ramadan_uplift=float(ram.median() / base.median() - 1),
            ramadan_uplift_ci95=bootstrap_median_ratio(ram, base),
            ramadan_uplift_excl_stockouts=float(ram_nostock.median() / base.median() - 1),
            pre_ramadan_uplift=float(pre.median() / base.median() - 1),
            eid_uplift=float(eid.median() / base.median() - 1),
            white_friday_uplift=float(wf.median() / base.median() - 1),
            mannwhitney_p=float(max(p, 1e-300)), rank_biserial_r=float(-r_rb),
            stockout_rate_ramadan=float(sub[sub.ramadan_flag == 1].stockout_flag.mean()),
        )
    top_cat = max(uplift, key=lambda c: uplift[c]["ramadan_uplift"])
    eid_cat = max(uplift, key=lambda c: uplift[c]["eid_uplift"])
    kpis.update(top_uplift_category=top_cat, top_uplift=uplift[top_cat]["ramadan_uplift"],
                eid_peak_category=eid_cat, eid_peak_uplift=uplift[eid_cat]["eid_uplift"])

    # Promotion effect: category-normalised units vs discount.
    norm = df.copy()
    norm["units_index"] = norm.units_sold / norm.category.map(
        {c: uplift[c]["baseline_median_units"] for c in categories})
    rho, rho_p = stats.spearmanr(norm.discount_pct, norm.units_index)
    promo_stats = dict(spearman_discount_vs_units_index=float(rho), p=float(max(rho_p, 1e-300)),
                       median_units_index_promo=float(norm[norm.promotion_flag == 1].units_index.median()),
                       median_units_index_no_promo=float(norm[norm.promotion_flag == 0].units_index.median()))
    dow_pattern = (norm.groupby(norm.date.dt.day_of_week)["units_index"].median()
                   .rename(index={0: "Mon", 1: "Tue", 2: "Wed", 3: "Thu", 4: "Fri", 5: "Sat", 6: "Sun"})
                   .round(3).to_dict())

    # ---- Decomposition (manual, transparent) --------------------------------
    daily_total = df.groupby("date").units_sold.sum().sort_index()
    trend = daily_total.rolling(31, center=True, min_periods=15).mean()
    detrended = daily_total / trend
    phase_index = (df.assign(idx=df.units_sold / df.category.map(
        {c: uplift[c]["baseline_median_units"] for c in categories}))
        .groupby("phase")["idx"].median().round(3).to_dict())
    residual = detrended / df.groupby("date").phase.first().map(
        {p: phase_index.get(p, 1.0) for p in PHASES}).reindex(daily_total.index)
    decomposition = dict(
        method="31-day centred moving-average trend; seasonal index = median category-normalised units by calendar phase; residual = detrended / phase index",
        phase_seasonal_index=phase_index,
        residual_std=float(residual.std()),
        trend_start_units=float(trend.dropna().iloc[0]), trend_end_units=float(trend.dropna().iloc[-1]),
    )
    weekly = daily_total.resample("W-MON", label="left", closed="left").sum()
    weekly_series = [dict(week_start=str(d.date()), units=int(v)) for d, v in weekly.items()]

    # ---- Forecasting: Ramadan 2025 hold-out ---------------------------------
    train = df[df.date < TEST_START].copy()
    test = df[(df.date >= TEST_START) & (df.date <= TEST_END)].copy()
    # YoY growth factor from the last 180 training days vs a year earlier.
    recent = train[train.date >= TEST_START - pd.Timedelta(days=180)].units_sold.sum()
    prior = train[(train.date >= TEST_START - pd.Timedelta(days=545)) &
                  (train.date < TEST_START - pd.Timedelta(days=365))].units_sold.sum()
    growth = float(recent / prior) if prior else 1.06

    lookup = {(r.date, r.category): r.units_sold for r in df.itertuples()}
    preds = {name: [] for name in ["moving_average_28d", "exponential_smoothing",
                                   "hijri_seasonal_naive", "calendar_regression"]}
    test_sorted = test.sort_values(["category", "date"]).reset_index(drop=True)
    reg_models, reg_sigma = {}, {}
    for cat in categories:
        tr = train[train.category == cat].sort_values("date")
        te = test_sorted[test_sorted.category == cat]
        ma = tr.tail(28).units_sold.mean()
        level = tr.units_sold.iloc[0]
        for v in tr.units_sold:  # simple exponential smoothing, alpha=0.2
            level = 0.2 * v + 0.8 * level
        model = make_pipeline(StandardScaler(), Ridge(alpha=10.0))
        model.fit(features(tr), np.log1p(tr.units_sold))
        reg_models[cat] = model
        resid = np.log1p(tr.units_sold) - model.predict(features(tr))
        reg_sigma[cat] = float(resid.std())
        for r in te.itertuples():
            preds["moving_average_28d"].append(ma)
            preds["exponential_smoothing"].append(level)
            lag = lookup.get((r.date - pd.Timedelta(days=354), cat),
                             lookup.get((r.date - pd.Timedelta(days=365), cat), ma))
            preds["hijri_seasonal_naive"].append(lag * growth)
        preds["calendar_regression"].extend(np.expm1(model.predict(features(te))))
    for name in preds:
        test_sorted[name] = np.maximum(preds[name], 0)

    model_rows = []
    labels = {"moving_average_28d": "Moving average (28d)", "exponential_smoothing": "Exponential smoothing",
              "hijri_seasonal_naive": "Hijri seasonal-naive (lag 354d)", "calendar_regression": "Calendar regression"}
    for name, label in labels.items():
        row = dict(model=label, **metrics(test_sorted.units_sold, test_sorted[name]))
        ram_mask = test_sorted.ramadan_flag == 1
        eid_mask = test_sorted.phase.isin(["ramadan_last10", "eid"])
        row["mape_ramadan"] = metrics(test_sorted[ram_mask].units_sold, test_sorted.loc[ram_mask, name])["mape"]
        row["mape_eid"] = metrics(test_sorted[eid_mask].units_sold, test_sorted.loc[eid_mask, name])["mape"]
        model_rows.append(row)
    model_rows.sort(key=lambda r: r["mape_ramadan"])
    best = model_rows[0]
    daily_fc = (test_sorted.groupby("date")[["units_sold", "calendar_regression", "hijri_seasonal_naive"]]
                .sum().reset_index())
    forecast_block = dict(
        test_window=[str(TEST_START.date()), str(TEST_END.date())],
        train_rows=int(len(train)), test_rows=int(len(test_sorted)), growth_factor=growth,
        models=model_rows, best_model=best["model"], best_mape_ramadan=best["mape_ramadan"],
        daily_total=[dict(date=str(r.date.date()), actual=int(r.units_sold),
                          regression=int(round(r.calendar_regression)),
                          seasonal_naive=int(round(r.hijri_seasonal_naive)))
                     for r in daily_fc.itertuples()],
    )

    # ---- Next Ramadan forecast (2026) ---------------------------------------
    future_dates = pd.date_range(NEXT_START, NEXT_END, freq="D")
    future_rows = []
    for date in future_dates:
        phase, ram_f, eid_f, days_to = calendar(date)
        for cat in categories:
            hist = df[(df.category == cat) & (df.phase == phase) & (df.date.dt.year == 2025)]
            if hist.empty:
                hist = df[(df.category == cat) & (df.phase == phase)]
            future_rows.append(dict(date=date, category=cat, phase=phase, ramadan_flag=ram_f,
                                    eid_flag=eid_f, days_to_ramadan=days_to,
                                    discount_pct=float(hist.discount_pct.median()),
                                    promotion_flag=int(hist.promotion_flag.median())))
    future = pd.DataFrame(future_rows)
    full_models = {}
    for cat in categories:
        sub = df[df.category == cat]
        m = make_pipeline(StandardScaler(), Ridge(alpha=10.0))
        m.fit(features(sub), np.log1p(sub.units_sold))
        full_models[cat] = m
    future["forecast_units"] = [
        float(np.expm1(full_models[r.category].predict(features(future.iloc[[i]]))[0]))
        for i, r in enumerate(future.itertuples())]
    future["band_low"] = future.apply(
        lambda r: r.forecast_units * np.exp(-1.28 * reg_sigma[r.category]), axis=1)
    future["band_high"] = future.apply(
        lambda r: r.forecast_units * np.exp(1.28 * reg_sigma[r.category]), axis=1)

    # ---- Inventory simulation on the hold-out window -------------------------
    def simulate(policy: str):
        """Weekly review, lead-time replenishment, lost sales. Returns totals."""
        totals = dict(demand=0.0, lost=0.0, ending_inventory=0.0, orders=0)
        sim_rng = np.random.default_rng(SEED + 7)  # same supplier shocks for both policies
        per_cat = {}
        for cat in categories:
            lead = LEAD_TIME_DAYS[cat]
            te = test_sorted[test_sorted.category == cat].sort_values("date").reset_index(drop=True)
            base_daily = uplift[cat]["baseline_median_units"]
            sigma_daily = reg_sigma[cat] * base_daily  # forecast-error sigma, units/day
            safety = 1.65 * sigma_daily * np.sqrt(lead + 7)
            def order_up_to(day_idx):
                horizon = te.iloc[day_idx:day_idx + lead + 7]
                if policy == "forecast":
                    demand_est = horizon["calendar_regression"].sum()
                    if len(horizon) < lead + 7:
                        demand_est += (lead + 7 - len(horizon)) * horizon["calendar_regression"].mean()
                else:
                    demand_est = base_daily * (lead + 7)
                return demand_est + safety
            inventory = order_up_to(0)
            pipeline = {}  # arrival day index -> qty
            demand = lost = 0.0
            for i, r in enumerate(te.itertuples()):
                inventory += pipeline.pop(i, 0)
                sold = min(inventory, r.units_sold)
                inventory -= sold
                demand += r.units_sold
                lost += r.units_sold - sold
                if i % 7 == 0 and i + lead < len(te) + lead:
                    position = inventory + sum(pipeline.values())
                    qty = max(0.0, order_up_to(i) - position)
                    if qty > 0:
                        arrival = i + lead + int(sim_rng.integers(0, 4))  # lead-time jitter 0-3d
                        pipeline[arrival] = pipeline.get(arrival, 0) + qty * 0.92  # 92% supplier fill rate
                        totals["orders"] += 1
            per_cat[cat] = dict(demand=float(demand), lost=float(lost),
                                service_level=float(1 - lost / demand), ending_inventory=float(inventory))
            totals["demand"] += demand; totals["lost"] += lost
            totals["ending_inventory"] += inventory
        totals["service_level"] = float(1 - totals["lost"] / totals["demand"])
        return totals, per_cat

    naive_tot, naive_cat = simulate("naive")
    fc_tot, fc_cat = simulate("forecast")

    recommendations = []
    for cat in categories:
        fut = future[future.category == cat].sort_values("date")
        lead = LEAD_TIME_DAYS[cat]
        safety = 1.65 * reg_sigma[cat] * uplift[cat]["baseline_median_units"] * np.sqrt(lead + 7)
        peak_week = float(fut.forecast_units.rolling(7).sum().max())
        first_cover_days = 14 + 14  # pre-Ramadan + first two Ramadan weeks
        first_order = float(fut.head(first_cover_days).forecast_units.sum() + safety
                            - 7 * uplift[cat]["baseline_median_units"])
        order_by = (pd.Timestamp("2026-02-18") - pd.Timedelta(days=lead + 21)).date()
        recommendations.append(dict(
            category=cat, forecast_units=int(round(fut.forecast_units.sum())),
            band_low=int(round(fut.band_low.sum())), band_high=int(round(fut.band_high.sum())),
            peak_week_units=int(round(peak_week)), lead_time_days=lead,
            safety_stock=int(round(safety)), first_order_units=int(round(max(first_order, 0))),
            order_by=str(order_by),
            service_naive=naive_cat[cat]["service_level"],
            service_forecast=fc_cat[cat]["service_level"],
        ))
    recommendations.sort(key=lambda r: -r["forecast_units"])
    inventory_block = dict(
        policy="Weekly review, order-up-to = forecast demand over lead time + 7 days + safety stock (z=1.65, forecast-error sigma); naive policy uses baseline median demand instead of the forecast. Supplier fill rate 92%, lead-time jitter 0-3 days, same shocks for both policies. Simulated on Ramadan 2025 hold-out actuals.",
        service_naive_policy=naive_tot["service_level"],
        service_forecast_policy=fc_tot["service_level"],
        lost_units_naive=int(round(naive_tot["lost"])), lost_units_forecast=int(round(fc_tot["lost"])),
        ending_inventory_naive=int(round(naive_tot["ending_inventory"])),
        ending_inventory_forecast=int(round(fc_tot["ending_inventory"])),
        recommendations=recommendations,
    )

    # ---- Figures (SVG) --------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 3.4))
    ax.plot(weekly.index, weekly.values, color=TEAL, lw=1.6)
    for s, e, _ in RAMADAN_WINDOWS[:3]:
        ax.axvspan(s, e, color=AMBER, alpha=0.25)
    ax.set_ylabel("Units / week"); ax.set_title("Weekly units, Ramadan shaded (simulated)", loc="left")
    fig.tight_layout(); fig.savefig(FIGURES_DIR / "weekly_demand_ramadan.svg", format="svg", metadata={"Date": None}); plt.close(fig)

    cats_sorted = sorted(categories, key=lambda c: uplift[c]["ramadan_uplift"])
    fig, ax = plt.subplots(figsize=(7.5, 4))
    vals = [uplift[c]["ramadan_uplift"] * 100 for c in cats_sorted]
    ax.barh(cats_sorted, vals, color=[TEAL if v >= 0 else RED for v in vals])
    ax.axvline(0, color=NAVY, lw=0.8); ax.set_xlabel("Ramadan median daily units vs baseline (%)")
    ax.set_title("Ramadan uplift by category (simulated)", loc="left")
    fig.tight_layout(); fig.savefig(FIGURES_DIR / "ramadan_uplift_by_category.svg", format="svg", metadata={"Date": None}); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.5, 3.6))
    ax.plot(daily_fc.date, daily_fc.units_sold, color=SKY, label="Actual")
    ax.plot(daily_fc.date, daily_fc.calendar_regression, color=TEAL, label="Calendar regression")
    ax.plot(daily_fc.date, daily_fc.hijri_seasonal_naive, color=AMBER, ls="--", label="Hijri seasonal-naive")
    ax.axvspan(pd.Timestamp("2025-03-01"), pd.Timestamp("2025-03-29"), color=AMBER, alpha=0.18)
    ax.set_ylabel("Units / day"); ax.legend(frameon=False, fontsize=8)
    ax.set_title("Ramadan 2025 hold-out: forecast vs actual (simulated)", loc="left")
    fig.tight_layout(); fig.savefig(FIGURES_DIR / "forecast_vs_actual.svg", format="svg", metadata={"Date": None}); plt.close(fig)

    fig, axes = plt.subplots(3, 1, figsize=(9, 5.4), sharex=True)
    axes[0].plot(daily_total.index, daily_total.values, color=SKY, lw=0.7)
    axes[0].plot(trend.index, trend.values, color=NAVY, lw=1.6)
    axes[0].set_ylabel("Units/day"); axes[0].set_title("Decomposition: actual + 31d trend / detrended / residual", loc="left")
    axes[1].plot(detrended.index, detrended.values, color=TEAL, lw=0.7); axes[1].set_ylabel("Detrended")
    axes[2].plot(residual.index, residual.values, color=AMBER, lw=0.7); axes[2].set_ylabel("Residual")
    for ax in axes:
        for s, e, _ in RAMADAN_WINDOWS[:3]:
            ax.axvspan(s, e, color=AMBER, alpha=0.15)
    fig.tight_layout(); fig.savefig(FIGURES_DIR / "decomposition.svg", format="svg", metadata={"Date": None}); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    x = np.arange(len(categories))
    ax.bar(x - 0.2, [naive_cat[c]["service_level"] * 100 for c in categories], 0.4, color=AMBER, label="Naive policy")
    ax.bar(x + 0.2, [fc_cat[c]["service_level"] * 100 for c in categories], 0.4, color=TEAL, label="Forecast policy")
    ax.set_xticks(x); ax.set_xticklabels([c.split(" &")[0] for c in categories], rotation=25, ha="right", fontsize=8)
    ax.set_ylabel("Service level (%)"); ax.set_ylim(0, 105); ax.legend(frameon=False, fontsize=8)
    ax.set_title("Inventory policy simulation, Ramadan 2025 (simulated)", loc="left")
    fig.tight_layout(); fig.savefig(FIGURES_DIR / "inventory_service_level.svg", format="svg", metadata={"Date": None}); plt.close(fig)

    # ---- Payload --------------------------------------------------------------
    payload = dict(
        meta=dict(project="03 — Ramadan Retail Demand Forecasting",
                  data="SIMULATED (seed 42), 2023-2025 daily category sales. No real retailer is represented. Ramadan windows are approximations.",
                  footer="ORMITA Analytics Lab · Project 03 · Simulated data (seed 42) · Ramadan windows approximate (moon sighting) · Methods and limitations in the project README."),
        cleaning_log=log, kpis=kpis, uplift_by_category=uplift,
        promotion_stats=promo_stats, dow_pattern=dow_pattern,
        decomposition=decomposition, weekly_series=weekly_series,
        ramadan_windows=[dict(start=str(s.date()), end=str(e.date())) for s, e, _ in RAMADAN_WINDOWS[:3]],
        forecast=forecast_block, inventory=inventory_block,
        next_ramadan=dict(window=[str(NEXT_START.date()), str(NEXT_END.date())],
                          total_forecast_units=int(round(future.forecast_units.sum())),
                          total_band=[int(round(future.band_low.sum())), int(round(future.band_high.sum()))]),
        takeaways=dict(
            series=(f"Ramadan is a moving target: it starts ~11 days earlier each year, so a fixed Gregorian "
                    f"seasonality model plans the surge in the wrong month. Ramadan is ~{kpis['ramadan_days_per_year']:.0f} days "
                    f"but carries {kpis['ramadan_revenue_share']:.1%} of revenue."),
            uplift=(f"{top_cat} surges most in Ramadan ({uplift[top_cat]['ramadan_uplift']:+.0%} median daily units); "
                    f"electronics dips during Ramadan and spikes at White Friday "
                    f"({uplift['Electronics']['white_friday_uplift']:+.0%}). One chain-wide uplift factor would mis-order every category."),
            forecast=(f"On the Ramadan 2025 hold-out, {best['model']} wins with {best['mape_ramadan']:.1%} MAPE in Ramadan. "
                      f"Baselines that ignore the Hijri shift miss the surge timing."),
            model="MAPE is reported overall, in Ramadan, and in the last-10-days/Eid window — the weeks where errors become stockouts or waste.",
            inventory=(f"Forecast-based ordering lifts simulated service level from {naive_tot['service_level']:.1%} to "
                       f"{fc_tot['service_level']:.1%} and cuts lost units from {naive_tot['lost']:,.0f} to {fc_tot['lost']:,.0f} "
                       f"in the hold-out window (scenario, stated assumptions)."),
        ),
        pain_evidence_decision_impact=[
            dict(title="Pain", text="Ramadan demand surges by category at different times — food stock-up before Ramadan, fashion and gifts in the last 10 days — while Gregorian seasonality plans it in the wrong month. Stockouts in peak weeks, waste after Eid."),
            dict(title="Evidence", text=f"{top_cat} median daily units rise {uplift[top_cat]['ramadan_uplift']:+.0%} in Ramadan; stockouts hit {kpis['stockout_rate_peak']:.1%} of peak-week category-days vs {kpis['stockout_rate_baseline']:.1%} baseline; Ramadan carries {kpis['ramadan_revenue_share']:.1%} of revenue."),
            dict(title="Decision", text="Plan on the Hijri calendar: category-specific phase uplifts, calendar-regression forecast, order-by dates = Ramadan start minus lead time minus buffer, safety stock scaled to forecast uncertainty."),
            dict(title="Impact", text=f"In simulation, forecast-based ordering lifts service level {naive_tot['service_level']:.1%} → {fc_tot['service_level']:.1%} and cuts lost units by {naive_tot['lost']-fc_tot['lost']:,.0f} in one Ramadan window (scenario, not a promise)."),
        ],
        planning_rules=[
            "Anchor the plan to Ramadan start (Hijri), never to a Gregorian month; re-date every year (~11 days earlier).",
            "Order food/beverage stock-up cover to land 2–3 weeks before Ramadan; fashion/beauty/toys cover for the last 10 days + Eid.",
            "Use category phase uplifts, not one chain-wide factor — electronics needs White Friday cover, not Ramadan cover.",
            "Safety stock from forecast error (residual sigma), higher for long-lead categories (fashion, electronics, toys).",
            "Treat stockout days as censored demand: uplift excluding stockouts is the planning number, not raw sales.",
            "Freeze promotions into the forecast: discount depth is a demand lever, so the promo plan must be an input, not a surprise.",
            "After Eid, stop replenishing Ramadan lines immediately; pre-plan markdown/return-to-vendor for perishables.",
        ],
        methods_limitations=[
            "Simulated data with documented generation rules; Ramadan windows approximate (moon sighting shifts real dates by a day or two).",
            "Forecast validated on one hold-out Ramadan (2025); one season is evidence, not proof — re-validate every year.",
            "Calendar regression assumes planned promotions are known; unplanned competitor promos are not modelled.",
            "Stockouts censor observed sales, so raw uplift understates true demand; both figures are reported.",
            "Inventory simulation assumes stated lead times, weekly review and no supplier capacity limits; ending inventory is not costed for waste/markdown.",
            "Category-level only: SKU/store allocation, price elasticity per SKU and weather need real POS data.",
        ],
    )
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (REPORTS_DIR / "results.json").write_text(json.dumps(payload, indent=1), encoding="utf-8")
    inject_dashboard(payload)

    print(f"Clean rows {len(df):,} | period {log['period'][0]}..{log['period'][1]} | categories {len(categories)}")
    print(f"Ramadan revenue share {kpis['ramadan_revenue_share']:.1%} | top uplift {top_cat} {kpis['top_uplift']:+.1%} | "
          f"Eid peak {eid_cat} {kpis['eid_peak_uplift']:+.1%}")
    print(f"Stockouts peak {kpis['stockout_rate_peak']:.1%} vs baseline {kpis['stockout_rate_baseline']:.1%}")
    for m in model_rows:
        print(f"  {m['model']:<32} MAPE {m['mape']:.1%} | Ramadan {m['mape_ramadan']:.1%} | Eid window {m['mape_eid']:.1%} | MAE {m['mae']:.0f}")
    print(f"Inventory service: naive {naive_tot['service_level']:.1%} -> forecast {fc_tot['service_level']:.1%} "
          f"(lost {naive_tot['lost']:,.0f} -> {fc_tot['lost']:,.0f} units)")
    print(f"Next Ramadan forecast total {future.forecast_units.sum():,.0f} units "
          f"(80% band {future.band_low.sum():,.0f}-{future.band_high.sum():,.0f})")
    print("Wrote reports/results.json, reports/figures/*.svg, dashboard DATA injected.")


def inject_dashboard(payload: dict) -> None:
    html = DASHBOARD_PATH.read_text(encoding="utf-8")
    block = ("/*DATA_START*/\nconst DATA = "
             + json.dumps(payload)
             + ";\n/*DATA_END*/")
    new_html, n = re.subn(r"/\*DATA_START\*/.*?/\*DATA_END\*/", lambda _: block, html, flags=re.DOTALL)
    if n != 1:
        raise RuntimeError("Dashboard DATA markers not found exactly once")
    DASHBOARD_PATH.write_text(new_html, encoding="utf-8")


if __name__ == "__main__":
    main()
