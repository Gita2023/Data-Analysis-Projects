"""Project 5 analysis: Saudi real-estate rent & price monitor.

Microdata is SIMULATED (see data/README.md); published GASTAT/REGA
aggregates are kept separate and compared honestly at the end.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["svg.hashsalt"] = "ormita-analytics-lab"
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error

ROOT = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(7)
plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white",
                     "text.color": "#0f2a43", "axes.labelcolor": "#0f2a43",
                     "xtick.color": "#475569", "ytick.color": "#475569",
                     "axes.edgecolor": "#274b6d", "font.size": 10})
TEAL, BLUE, AMBER = "#2dd4bf", "#38bdf8", "#fbbf24"

raw = pd.read_csv(ROOT / "data/listings_simulated.csv", parse_dates=["date"])
agg = pd.read_csv(ROOT / "data/published_aggregates.csv")
print(f"raw rows {len(raw)}")
df = raw.drop_duplicates(subset="record_id").copy()
print(f"after dedupe {len(df)}")
bad = df["area_sqm"].isna() | df["price_sar"].isna() | (df["area_sqm"] <= 0)
print(f"dropping {bad.sum()} missing/invalid area or price")
df = df[~bad].copy()
df["ppsqm"] = df["price_sar"] / df["area_sqm"]
# Outlier treatment: within purpose x type, drop ppsqm beyond 1st/99th pct x3 fence
keep = pd.Series(True, index=df.index)
for _, g in df.groupby(["purpose", "property_type"]):
    lo, hi = g["ppsqm"].quantile([0.01, 0.99])
    keep.loc[g.index] = g["ppsqm"].between(lo / 3, hi * 3)
print(f"outlier fence drops {(~keep).sum()}")
df = df[keep].copy()
print(f"clean rows {len(df)}")

sale, rent = df[df.purpose == "sale"], df[df.purpose == "rent"]
res_types = ["apartment", "villa", "duplex"]

def boot_ci(x, n=2000):
    x = np.asarray(x); meds = [np.median(rng.choice(x, len(x))) for _ in range(n)]
    return [float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5))]

kpis = {}
for city in ["Riyadh", "Jeddah", "Dammam/Khobar", "Makkah", "Madinah"]:
    s = sale[(sale.city == city) & (sale.property_type == "apartment")]["ppsqm"]
    r = rent[(rent.city == city) & (rent.property_type == "apartment")]["ppsqm"]
    kpis[city] = {"apt_sale_ppsqm_median": float(s.median()),
                  "apt_sale_ci": boot_ci(s),
                  "apt_rent_ppsqm_yr_median": float(r.median()),
                  "apt_gross_yield_pct": float(r.median() / s.median() * 100)}
    print(city, {k: round(v, 1) if isinstance(v, float) else [round(x) for x in v]
                 for k, v in kpis[city].items()})

# Quarterly index by city: hedonic-adjusted (log ppsqm on type/tier/area/age/
# furnished + city x quarter effects), 2023Q1 = 100 per city. Mix-adjusted,
# unlike raw medians which jump when the listing mix changes.
res_sale = sale[sale.property_type.isin(res_types)].copy()
X = pd.get_dummies(res_sale[["property_type", "district_tier"]], drop_first=True, dtype=float)
X["log_area"] = np.log(res_sale["area_sqm"]); X["age"] = res_sale["building_age_years"]
X["furnished"] = res_sale["furnished"].astype(float)
cq = pd.get_dummies(res_sale["city"] + "|" + res_sale["quarter"], dtype=float)
X = pd.concat([X, cq], axis=1)
m_idx = LinearRegression(fit_intercept=False).fit(X, np.log(res_sale["ppsqm"]))
coef = dict(zip(X.columns, m_idx.coef_))
quarters_sorted = sorted(res_sale["quarter"].unique())
index = pd.DataFrame({
    city: [float(np.exp(coef[f"{city}|{q}"] - coef[f"{city}|{quarters_sorted[0]}"]) * 100)
           for q in quarters_sorted]
    for city in ["Riyadh", "Jeddah", "Dammam/Khobar", "Makkah", "Madinah"]
}, index=quarters_sorted).round(1)
print("\nQuarterly sale index (simulated, hedonic-adjusted):\n", index.tail(6))
growth_2025 = {}
for city in index.columns:
    growth_2025[city] = float(index.loc["2025Q4", city] / index.loc["2024Q4", city] * 100 - 100)
print("simulated 2025 growth %:", {k: round(v, 1) for k, v in growth_2025.items()})

# Yields by city x residential type
yields = {}
for city in kpis:
    yields[city] = {}
    for t in res_types:
        s = sale[(sale.city == city) & (sale.property_type == t)]["ppsqm"].median()
        r = rent[(rent.city == city) & (rent.property_type == t)]["ppsqm"].median()
        yields[city][t] = float(r / s * 100)
print("gross yields %:", {c: {t: round(v, 2) for t, v in d.items()} for c, d in yields.items()})

# Hypothesis tests
def mw(a, b, label):
    u, p = stats.mannwhitneyu(a, b, alternative="two-sided")
    r = 1 - 2 * u / (len(a) * len(b))
    print(f"{label}: median {np.median(a):.0f} vs {np.median(b):.0f}, p={p:.2g}, rank-biserial={r:.3f}")
    return {"median_a": float(np.median(a)), "median_b": float(np.median(b)),
            "p": float(p), "rank_biserial": float(r)}

tests = {}
tests["rent_ppsqm_riyadh_vs_jeddah"] = mw(
    rent[rent.city == "Riyadh"]["ppsqm"], rent[rent.city == "Jeddah"]["ppsqm"],
    "Rent SAR/m2/yr Riyadh vs Jeddah")
tests["sale_ppsqm_riyadh_vs_eastern"] = mw(
    sale[sale.city == "Riyadh"]["ppsqm"], sale[sale.city == "Dammam/Khobar"]["ppsqm"],
    "Sale SAR/m2 Riyadh vs Dammam/Khobar")
groups = [sale[sale.property_type == t]["ppsqm"] for t in ["apartment", "villa", "duplex", "office", "retail"]]
h, p = stats.kruskal(*groups)
eps = (h - len(groups) + 1) / (len(sale) - len(groups))
print(f"Kruskal-Wallis sale ppsqm by type: H={h:.0f} p={p:.2g} epsilon2={eps:.3f}")
tests["kruskal_type"] = {"H": float(h), "p": float(p), "epsilon2": float(eps)}
rho, p = stats.spearmanr(df["area_sqm"], df["ppsqm"])
print(f"Spearman area vs ppsqm: rho={rho:.3f} p={p:.2g}")
tests["spearman_area_ppsqm"] = {"rho": float(rho), "p": float(p)}

# Hedonic regression (separate rent/sale), log price
def hedonic(sub, label):
    X = pd.get_dummies(sub[["city", "district_tier", "property_type"]], drop_first=True, dtype=float)
    X["log_area"] = np.log(sub["area_sqm"]); X["rooms"] = sub["rooms"]
    X["age"] = sub["building_age_years"]; X["furnished"] = sub["furnished"].astype(float)
    qnum = pd.PeriodIndex(sub["quarter"], freq="Q").astype(int)
    X["quarter_num"] = qnum - qnum.min()
    y = np.log(sub["price_sar"])
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=3)
    m = LinearRegression().fit(Xtr, ytr)
    pred = m.predict(Xte)
    r2, mae_log = r2_score(yte, pred), mean_absolute_error(yte, pred)
    mae_sar = mean_absolute_error(np.exp(yte), np.exp(pred))
    resid_sd = float(np.std(yte - pred))
    coefs = {c: float(v) for c, v in zip(X.columns, m.coef_)}
    print(f"\n{label} hedonic: R2={r2:.3f} MAE(log)={mae_log:.3f} MAE(SAR)={mae_sar:,.0f} resid_sd={resid_sd:.3f}")
    for c, v in sorted(coefs.items(), key=lambda kv: -abs(kv[1]))[:10]:
        print(f"  {c}: {v:+.3f}  (~{(np.exp(v)-1)*100:+.1f}% per unit/dummy)")
    return {"r2": float(r2), "mae_log": float(mae_log), "mae_sar": float(mae_sar),
            "resid_sd": resid_sd, "intercept": float(m.intercept_),
            "coefficients": coefs, "columns": list(X.columns),
            "quarter_base": int(qnum.min())}

models = {"sale": hedonic(sale, "Sale"), "rent": hedonic(rent, "Rent")}

def value_property(purpose, city, tier, ptype, area, rooms, age, furnished, quarter="2025Q4"):
    mod = models[purpose]
    row = {c: 0.0 for c in mod["columns"]}
    for key in (f"city_{city}", f"district_tier_{tier}", f"property_type_{ptype}"):
        if key in row: row[key] = 1.0
    row.update(log_area=np.log(area), rooms=rooms, age=age,
               furnished=float(furnished),
               quarter_num=pd.Period(quarter, freq="Q").ordinal - mod["quarter_base"])
    logp = mod["intercept"] + sum(mod["coefficients"][c] * row[c] for c in mod["columns"])
    est = float(np.exp(logp))
    lo, hi = est * np.exp(-1.28 * mod["resid_sd"]), est * np.exp(1.28 * mod["resid_sd"])
    return est, float(lo), float(hi)

example = value_property("rent", "Riyadh", "central", "apartment", 120, 3, 5, False)
print(f"\nExample valuation Riyadh central 120m2 apartment rent: SAR {example[0]:,.0f}/yr "
      f"(80% interval {example[1]:,.0f}-{example[2]:,.0f})")

# Affordability scenarios (stated assumptions)
med_apt_rent = {}
for city in kpis:
    med_apt_rent[city] = float(rent[(rent.city == city) & (rent.property_type == "apartment")]["price_sar"].median())
afford = {city: {f"income_{inc}k_pct": float(med_apt_rent[city] / (inc * 1000 * 12) * 100)
                 for inc in (8, 12, 18)} for city in kpis}
print("median apartment annual rent:", {k: round(v) for k, v in med_apt_rent.items()})
print("rent-to-income %:", {c: {k: round(v, 1) for k, v in d.items()} for c, d in afford.items()})

# District-tier premiums (sale residential median ppsqm vs suburban)
tier_med = sale[sale.property_type.isin(res_types)].groupby("district_tier")["ppsqm"].median()
tier_premium = {t: float(v / tier_med["suburban"] * 100 - 100) for t, v in tier_med.items()}
print("tier premium vs suburban %:", {k: round(v, 1) for k, v in tier_premium.items()})

# Published vs simulated comparison (honest)
pub = agg[agg.metric == "yoy_pct"].pivot_table(index="period", columns="series", values="value")
print("\nPublished GASTAT YoY %:\n", pub)

# Figures
figdir = ROOT / "reports/figures"; figdir.mkdir(parents=True, exist_ok=True)
def save(fig, name):
    fig.tight_layout(); fig.savefig(figdir / name, format="svg", metadata={"Date": None}); plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 3.6))
cities = list(kpis)
ax.bar(cities, [kpis[c]["apt_sale_ppsqm_median"] for c in cities], color=TEAL)
ax.set_ylabel("SAR/m2"); ax.set_title("Median apartment sale price/m2 by city (simulated)")
plt.setp(ax.get_xticklabels(), rotation=18, ha="right"); save(fig, "sale_ppsqm_by_city.svg")

fig, ax = plt.subplots(figsize=(7, 3.6))
for c in index.columns: ax.plot(index.index, index[c], marker="o", ms=3, label=c)
ax.axhline(100, color=AMBER, lw=1); ax.legend(fontsize=8, ncol=2)
ax.set_title("Quarterly residential sale index by city, 2023Q1=100 (simulated)")
plt.setp(ax.get_xticklabels(), rotation=40, ha="right"); save(fig, "quarterly_index_by_city.svg")

fig, ax = plt.subplots(figsize=(7, 3.6))
x = np.arange(len(cities)); w = 0.25
for i, t in enumerate(res_types):
    ax.bar(x + (i - 1) * w, [yields[c][t] for c in cities], w, label=t)
ax.set_xticks(x, cities, rotation=18, ha="right"); ax.set_ylabel("gross yield %")
ax.set_title("Gross rental yield by city and type (simulated)"); ax.legend()
save(fig, "gross_yield_by_city_type.svg")

fig, ax = plt.subplots(figsize=(7, 3.8))
co = models["sale"]["coefficients"]
top = sorted(co.items(), key=lambda kv: kv[1])
ax.barh([k for k, _ in top], [(np.exp(v) - 1) * 100 for _, v in top], color=BLUE)
ax.axvline(0, color=AMBER, lw=1); ax.set_xlabel("approx. % effect on sale price")
ax.set_title("Hedonic sale-price effects (simulated)"); save(fig, "hedonic_effects.svg")

results = {
    "data_label": "Microdata simulated; published aggregates separate (published_aggregates.csv)",
    "n_clean": int(len(df)), "n_sale": int(len(sale)), "n_rent": int(len(rent)),
    "kpis_by_city": kpis, "yields_pct": yields,
    "quarterly_index": {q: {c: float(index.loc[q, c]) for c in index.columns} for q in index.index},
    "simulated_growth_2025_pct": growth_2025, "tests": tests,
    "tier_premium_vs_suburban_pct": tier_premium,
    "models": models, "example_valuation_rent_riyadh_apt120": example,
    "median_apartment_annual_rent": med_apt_rent, "affordability": afford,
    "published_gastat_yoy": {str(k): {c: (None if pd.isna(v) else float(v)) for c, v in row.items()}
                             for k, row in pub.iterrows()},
}
(ROOT / "reports/results.json").write_text(json.dumps(results, indent=1))

# Inject into dashboard
dash = ROOT / "dashboard/index.html"
if dash.exists():
    html = dash.read_text()
    start, end = "/*DATA_START*/", "/*DATA_END*/"
    if start in html:
        html = html.split(start)[0] + start + "\nconst DATA = " + json.dumps(results) + ";\n" + end + html.split(end)[1]
        dash.write_text(html); print("dashboard data injected")
print("\nresults.json written")
