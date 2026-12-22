"""Project 14 analysis: Saudi grid peak, transformer fleet and real heat.

FULLY REAL DATA, reframed from a simulated transformer fleet to what is
publicly measurable: SEC/GASTAT published peak load and distribution-fleet
aggregates, press-only-flagged 2025/smart-meter figures, and real NASA
POWER daily temperature (Riyadh, Jeddah, Dammam, 2023-2025). No simulated
layer and no unit-level overload claim: no public Saudi unit-level loading
data was found, so overload cannot be located from public data alone.
Derived figures are arithmetic on rounded published values, labelled as such.

Outputs: reports/results.json, reports/figures/*.svg, dashboard DATA.
Run: python notebooks/analysis.py
"""
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["svg.hashsalt"] = "ormita14-real"
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, REPORTS, FIG = ROOT / "data", ROOT / "reports", ROOT / "reports" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
NAVY, TEAL, SKY, AMBER, RED = "#0f2a43", "#0d9488", "#0284c7", "#d97706", "#dc2626"
CITY_COLORS = {"Riyadh": RED, "Jeddah": SKY, "Dammam": AMBER}
plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white",
    "axes.edgecolor": "#cbd5e1", "axes.labelcolor": NAVY,
    "xtick.color": "#334155", "ytick.color": "#334155",
    "text.color": NAVY, "font.family": "DejaVu Sans", "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False,
})

df = pd.read_csv(DATA / "published_aggregates.csv", dtype={"period": str, "press_only": str})
assert list(df.columns) == ["period", "metric", "segment", "value", "unit",
                            "source", "source_url", "source_type",
                            "press_only", "retrieved"]
assert len(df) >= 12 and df.source_url.str.startswith("http").all()
assert set(df.source_type) <= {"primary", "secondary"}
assert set(df.press_only.astype(str)) <= {"true", "false"}
assert not list(DATA.glob("*simulated*")), "simulated layer must stay deleted"

nasa = pd.read_csv(DATA / "nasa_power_daily_real.csv", parse_dates=["date"])
assert nasa.source_url.str.startswith("https://power.larc.nasa.gov/").all()
assert nasa.groupby("city").size().eq(1096).all()
nasa["year"], nasa["month"] = nasa.date.dt.year, nasa.date.dt.month


def get(period, metric):
    s = df[(df.period == str(period)) & (df.metric == metric)]
    assert len(s) == 1, (period, metric, len(s))
    return float(s.value.iloc[0])


def pct_change(new, old):
    return round((new / old - 1) * 100, 1)


peak24, peak25 = get(2024, "Grid peak load"), get(2025, "Peak load")  # 2025 press-only
tr23, tr24 = get(2023, "Distribution transformers"), get(2024, "Distribution transformers")
cap23, cap24 = (get(2023, "Distribution transformer capacity"),
                get(2024, "Distribution transformer capacity"))

heat = {}
for city, g in nasa.groupby("city"):
    summer = g[g.month.isin([6, 7, 8, 9])]
    heat[city] = {
        "days_tmax_ge_45c_2023_2025": int((g.temperature_max_c >= 45).sum()),
        "days_tmax_ge_45c_by_year": {str(y): int((g[g.year == y].temperature_max_c >= 45).sum())
                                     for y in (2023, 2024, 2025)},
        "summer_jun_sep_mean_daily_tmax_c": round(float(summer.temperature_max_c.mean()), 1),
        "max_daily_tmax_c": round(float(g.temperature_max_c.max()), 1),
        "max_daily_tmax_date": str(g.loc[g.temperature_max_c.idxmax(), "date"].date()),
        "mean_relative_humidity_pct": round(float(g.relative_humidity_pct.mean()), 1),
    }
monthly = (nasa.groupby(["city", "month"]).temperature_max_c.mean()
             .unstack(0).round(2))

kpis = {
    "rows": int(len(df)),
    "primary_rows": int((df.source_type == "primary").sum()),
    "secondary_rows": int((df.source_type == "secondary").sum()),
    "press_only_rows": int((df.press_only.astype(str) == "true").sum()),
    "distinct_source_urls": int(df.source_url.nunique()),
    "nasa_rows": int(len(nasa)),
    "nasa_cities": sorted(nasa.city.unique()),
    "peak_load_gw": {"2024_primary": peak24, "2025_press_only": peak25},
    "peak_load_growth_pct": {"2024_published": get(2024, "Grid peak load growth"),
                             "2025_press_only_published": get(2025, "Peak load growth")},
    "distribution_transformers": {"2023": tr23, "2024": tr24,
                                  "growth_pct_derived": pct_change(tr24, tr23)},
    "distribution_transformer_capacity_mva": {"2023": cap23, "2024": cap24,
                                              "growth_pct_derived": pct_change(cap24, cap23)},
    "avg_transformer_size_kva_derived_rounded": {
        "2023": round(cap23 * 1000 / tr23), "2024": round(cap24 * 1000 / tr24)},
    "distribution_network_circuit_km": {
        "2023": get(2023, "Distribution network length"),
        "2024": get(2024, "Distribution network length"),
        "2025_more_than_press_only": get(2025, "Distribution network length (more than)")},
    "customers_million": {"2024_primary": get(2024, "Customers"),
                          "2025_press_only": get(2025, "Customers")},
    "customers_per_transformer_2024_derived_rounded":
        round(get(2024, "Customers") * 1e6 / tr24, 1),
    "consumption_share_2024_pct": {
        "residential": get(2024, "Residential share of electricity consumption"),
        "industrial": get(2024, "Industrial share of electricity consumption"),
        "commercial": get(2024, "Commercial share of electricity consumption"),
        "government": get(2024, "Government share of electricity consumption")},
    "td_losses_pct_of_energy_sent": {
        "2023": get(2023, "Transmission and distribution losses"),
        "2024": get(2024, "Transmission and distribution losses")},
    "smart_meters_press_only": {
        "in_service_million_2026_12": get("2026-12", "Smart meters in service"),
        "transformers_monitored_approx": get("2026-12", "Distribution transformers monitored approx"),
        "overload_prediction_horizon_months_up_to": get("2026-12", "Overload prediction horizon up to")},
    "heat_nasa_power_2023_2025": heat,
    "forecast": None,  # no single peak/overload forecast from annual aggregates
}

# --- statistics block (existing published/real rows only; no causal claim) ---
# Deterministic: bootstrap seed 42, 10,000 resamples. Small samples are
# reported with their n and wide/undefined intervals rather than dressed up.
from scipy import stats as _stats

def _r(v, nd=4):
    if v is None:
        return None
    v = float(v)
    if not np.isfinite(v):
        return None
    if nd == 6 and 0 < abs(v) < 1e-6:  # keep tiny p-values, never print p=0
        return float(f"{v:.2e}")
    return round(v, nd)

def _describe(values, unit):
    a = np.asarray(values, dtype=float)
    return {"n": int(len(a)), "unit": unit, "mean": _r(a.mean()),
            "median": _r(np.median(a)),
            "sd": _r(a.std(ddof=1)) if len(a) > 1 else None,
            "min": _r(a.min()), "q1": _r(np.percentile(a, 25)),
            "q3": _r(np.percentile(a, 75)), "max": _r(a.max()),
            "range": _r(a.max() - a.min()),
            "cv_pct": _r(a.std(ddof=1) / a.mean() * 100) if len(a) > 1 and abs(a.mean()) > 1e-6 else None,
            "first": _r(a[0]), "last": _r(a[-1]),
            "change_first_to_last": _r(a[-1] - a[0])}

def _ols(values, x_label, y_unit):
    y = np.asarray(values, dtype=float); x = np.arange(len(y), dtype=float)
    fit = _stats.linregress(x, y)
    if len(y) > 2 and np.isfinite(fit.stderr):
        crit = float(_stats.t.ppf(0.975, len(y) - 2))
        ci = [_r(fit.slope - crit * fit.stderr), _r(fit.slope + crit * fit.stderr)]
    else:
        ci = [None, None]
    return {"n": int(len(y)), "x": x_label, "y_unit": y_unit,
            "slope_per_step": _r(fit.slope), "intercept": _r(fit.intercept),
            "slope_se": _r(fit.stderr), "slope_95_ci": ci,
            "p_value": _r(fit.pvalue, 6), "r_squared": _r(fit.rvalue ** 2),
            "reading": "Descriptive trend over the observed window only; "
                       "not a forecast and not evidence of cause."}

def _rank_trend(values):
    y = np.asarray(values, dtype=float); x = np.arange(len(y), dtype=float)
    rho = _stats.spearmanr(x, y); tau = _stats.kendalltau(x, y)
    s_stat = int(sum(np.sign(y[j] - y[i]) for i in range(len(y))
                     for j in range(i + 1, len(y))))
    return {"n": int(len(y)), "spearman_rho_vs_time": _r(rho.statistic),
            "spearman_p": _r(rho.pvalue, 6),
            "mann_kendall_S": s_stat, "kendall_tau_b": _r(tau.statistic),
            "mann_kendall_p": _r(tau.pvalue, 6),
            "reading": "Rank/monotonic check that does not assume linearity; "
                       "small n means low power, so a large p is not proof of no change."}

def _pair(x_values, y_values, x_name, y_name):
    x = np.asarray(x_values, dtype=float); y = np.asarray(y_values, dtype=float)
    pear = _stats.pearsonr(x, y); spear = _stats.spearmanr(x, y)
    def fisher(r):
        if len(x) <= 3 or not np.isfinite(r) or abs(r) > 0.9999:
            return [None, None]
        z, se = np.arctanh(r), 1 / np.sqrt(len(x) - 3)
        return [_r(np.tanh(z - 1.96 * se)), _r(np.tanh(z + 1.96 * se))]
    return {"n": int(len(x)), "x": x_name, "y": y_name,
            "pearson_r": _r(pear.statistic), "pearson_p": _r(pear.pvalue, 6),
            "pearson_fisher_95_ci": fisher(pear.statistic),
            "spearman_rho": _r(spear.statistic), "spearman_p": _r(spear.pvalue, 6),
            "spearman_fisher_approx_95_ci": fisher(spear.statistic),
            "reading": "Association in the observed aggregate points only; "
                       "shared time trends can inflate it. No causal reading."}

def _bootstrap_mean(values, label, unit, seed=42, resamples=10000):
    a = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    means = rng.choice(a, size=(resamples, len(a)), replace=True).mean(axis=1)
    return {"label": label, "n": int(len(a)), "unit": unit, "mean": _r(a.mean()),
            "bootstrap_95_ci_percentile": [_r(np.percentile(means, 2.5)),
                                           _r(np.percentile(means, 97.5))],
            "seed": seed, "resamples": resamples,
            "reading": "Resampling the observed points only; it cannot create "
                       "information the published sample does not contain."}

def _wilcoxon(a_values, b_values, a_name, b_name, unit):
    a = np.asarray(a_values, dtype=float); b = np.asarray(b_values, dtype=float)
    diff = a - b
    test = _stats.wilcoxon(a, b) if np.any(diff != 0) else None
    ranks = _stats.rankdata(np.abs(diff[diff != 0]))
    signed = ranks * np.sign(diff[diff != 0])
    rb = float(signed.sum() / ranks.sum()) if len(ranks) else None
    return {"test": "Wilcoxon signed-rank (paired)", "n_pairs": int(len(a)),
            "a": a_name, "b": b_name, "unit": unit,
            "mean_a": _r(a.mean()), "mean_b": _r(b.mean()),
            "mean_difference_a_minus_b": _r(diff.mean()),
            "median_difference": _r(np.median(diff)),
            "statistic": _r(test.statistic) if test else None,
            "p_value": _r(test.pvalue, 6) if test else None,
            "effect_size_cohen_dz": _r(diff.mean() / diff.std(ddof=1)) if len(diff) > 1 and diff.std(ddof=1) else None,
            "effect_size_matched_rank_biserial": _r(rb),
            "reading": "Paired comparison across the observed periods/items; "
                       "effect size is reported because p alone hides magnitude at small n."}

def _cagr(first, last, years):
    return _r(((last / first) ** (1 / years) - 1) * 100) if first > 0 and last > 0 and years else None


_riy = nasa[nasa.city == "Riyadh"].copy()
_monthly = _riy.groupby(_riy.date.dt.to_period("M")).agg(
    tmax=("temperature_max_c", "mean"), humidity=("relative_humidity_pct", "mean"))
_cal = pd.Series(_monthly.tmax.values, index=[q.month for q in _monthly.index])
_anom = (_monthly.tmax.values - _cal.groupby(level=0).transform("mean").values)
_summer_monthly = _monthly[[q.month in (6, 7, 8, 9) for q in _monthly.index]].tmax.values
_city_summer = {c: g[g.month.isin([6, 7, 8, 9])].temperature_max_c.values
                for c, g in nasa.groupby("city")}
_kw = _stats.kruskal(*_city_summer.values())
_n_summer = sum(len(v) for v in _city_summer.values())
statistics = {
 "basis": "NASA POWER daily rows (3,288) support real distributional statistics; annual fleet/peak aggregates (2 primary points) do not support trend inference and none is claimed for them.",
 "descriptive": {
   **{f"daily_tmax_{c.lower()}_2023_2025": _describe(g.temperature_max_c, "degC") for c, g in nasa.groupby("city")},
   **{f"summer_daily_tmax_{c.lower()}": _describe(v, "degC, Jun-Sep") for c, v in _city_summer.items()},
   "riyadh_monthly_tmax_anomaly": _describe(_anom, "degC vs calendar-month mean")},
 "ols_trend": {"riyadh_monthly_tmax_anomaly_36m": _ols(_anom, "month step, Jan 2023-Dec 2025, deseasonalised", "degC per month")},
 "rank_trend": {"riyadh_monthly_tmax_anomaly_36m": _rank_trend(_anom)},
 "pair_correlation": {
   "riyadh_monthly_tmax_vs_humidity": _pair(_monthly.tmax, _monthly.humidity, "Monthly mean daily Tmax, Riyadh", "Monthly mean relative humidity %"),
   "riyadh_daily_tmax_vs_humidity": _pair(_riy.temperature_max_c, _riy.relative_humidity_pct, "Daily Tmax, Riyadh", "Daily relative humidity %")},
 "group_test": {"test": "Kruskal-Wallis, summer (Jun-Sep) daily Tmax by city",
   "groups": {c: int(len(v)) for c, v in _city_summer.items()},
   "statistic_H": _r(_kw.statistic), "p_value": _r(_kw.pvalue, 6),
   "effect_size_epsilon_squared": _r(_kw.statistic / (_n_summer - 1)),
   "summer_median_tmax_c": {c: _r(np.median(v), 2) for c, v in _city_summer.items()},
   "reading": "City heat exposure differs materially in summer; daily rows are autocorrelated, so treat the p-value as screening evidence, not 1,098 independent trials."},
 "bootstrap": {"riyadh_summer_monthly_mean_tmax": _bootstrap_mean(_summer_monthly, "Riyadh Jun-Sep monthly mean Tmax (12 months)", "degC")},
 "growth_decomposition": {
   "cagr_note": "One primary annual interval (2023-2024); CAGR equals that one-year growth. 2025 press-only values are excluded from this block.",
   "transformers_2023_2024_pct": _cagr(tr23, tr24, 1),
   "capacity_2023_2024_pct": _cagr(cap23, cap24, 1),
   "network_km_2023_2024_pct": _cagr(get(2023, "Distribution network length"), get(2024, "Distribution network length"), 1),
   "log_capacity_growth": _r(np.log(cap24 / cap23)),
   "log_count_contribution": _r(np.log(tr24 / tr23)),
   "log_avg_size_contribution": _r(np.log((cap24 / tr24) / (cap23 / tr23))),
   "reading": "Capacity growth was almost entirely more units, not bigger units: log decomposition splits capacity into count plus average-size contributions."},
 "interpretation": [
   "No deseasonalised Riyadh warming trend is detectable over 36 months (OLS slope near zero, CI spans zero); three summers cannot settle a climate trend.",
   "Hotter Riyadh months are much drier (strong negative Tmax-humidity association); this is weather structure, not a load or overload effect.",
   "Summer heat exposure is city-specific, which is exactly why fleet totals cannot rank individual transformer risk."],
}

method_stages = [
 {"stage": 1, "name": "Frame the decision", "detail": 'Where does summer heat stress concentrate, and can public fleet totals say which transformers overload? (They cannot.)'},
 {"stage": 2, "name": "Audit every row", "detail": '42 aggregate rows audited by source_type/press_only; 3,288 NASA POWER daily rows checked per city (1,096 each) with per-row API URLs.'},
 {"stage": 3, "name": "Validate and reconcile", "detail": "Schema, source URL and primary/secondary + press-only flags asserted in code; derived figures labelled derived and computed only from published values."},
 {"stage": 4, "name": "Describe before modelling", "detail": 'Daily and summer Tmax distributions by city (median, quartiles, extremes) before any test; fleet scale kept as published totals.'},
 {"stage": 5, "name": "Trend and association", "detail": 'OLS + Spearman/Mann-Kendall on 36 deseasonalised Riyadh monthly anomalies; Tmax-humidity Pearson/Spearman with Fisher CIs, monthly and daily.'},
 {"stage": 6, "name": "Group test and bootstrap", "detail": 'Kruskal-Wallis across cities for summer daily Tmax with epsilon-squared effect; seeded bootstrap over 12 summer monthly means.'},
 {"stage": 7, "name": "Decide, then state limits", "detail": 'Use for heat-exposure screening and capacity context; unit decisions need operator loading data. Sources and limitations last.'},
]

results = {
    "published": True,
    "simulated_layer": False,
    "period": "2023-2024 primary aggregates, 2025 press-only, NASA POWER 2023-2025",
    "kpis": kpis,
    "statistics": statistics,
    "method_stages": method_stages,
    "monthly_mean_tmax_c_2023_2025": {
        city: [float(monthly.loc[m, city]) for m in range(1, 13)]
        for city in ("Riyadh", "Jeddah", "Dammam")},
    "sources": (df.groupby(["source", "source_url", "source_type", "press_only"])
                  .size().reset_index(name="rows").to_dict("records"))
               + [{"source": "NASA POWER Daily API (MERRA2/SYN1DEG reanalysis), per-city API URLs on every daily row",
                   "source_url": "https://power.larc.nasa.gov/",
                   "source_type": "primary", "press_only": "false",
                   "rows": int(len(nasa))}],
    "table": df.to_dict("records"),
}
REPORTS.mkdir(exist_ok=True)
(REPORTS / "results.json").write_text(json.dumps(results, indent=1), encoding="utf-8")


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG / name, format="svg", metadata={"Date": None})
    plt.close(fig)


# 1 headline: peak load, 2025 hatched = press-only
fig, ax = plt.subplots(figsize=(8.5, 4.2))
bars = ax.bar(["2024\n(primary, SEC)", "2025\n(press-only)"], [peak24, peak25],
              color=[NAVY, AMBER], width=.5)
bars[1].set_hatch("///"); bars[1].set_edgecolor(NAVY)
for i, v in enumerate([peak24, peak25]):
    ax.text(i, v + 1.2, f"{v:.1f} GW", ha="center", fontweight="bold")
ax.set_ylim(0, 88); ax.set_ylabel("Grid peak load (GW)")
ax.set_title("Saudi grid peak load rose again in 2025 (press-only figure, hatched)\nPublished aggregates; fully real, no simulated fleet")
ax.grid(axis="y", alpha=.25)
save(fig, "peak_load.svg")

# 2 fleet growth 2023-2024 (primary)
fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.2))
axes[0].bar(["2023", "2024"], [tr23 / 1000, tr24 / 1000], color=[SKY, NAVY], width=.55)
axes[0].set_ylabel("thousand transformers"); axes[0].set_title("Distribution transformers")
axes[0].grid(axis="y", alpha=.25)
for i, v in enumerate([tr23, tr24]):
    axes[0].text(i, v / 1000 + 12, f"{v:,.0f}", ha="center", fontsize=9)
axes[1].bar(["2023", "2024"], [cap23 / 1000, cap24 / 1000], color=[TEAL, NAVY], width=.55)
axes[1].set_ylabel("thousand MVA"); axes[1].set_title("Transformer capacity")
axes[1].grid(axis="y", alpha=.25)
for i, v in enumerate([cap23, cap24]):
    axes[1].text(i, v / 1000 + 7, f"{v:,.0f}", ha="center", fontsize=9)
fig.suptitle("Fleet expanded about 8% in 2024 (SEC, primary)", y=1.02)
save(fig, "fleet_growth.svg")

# 3 NASA monthly mean Tmax
fig, ax = plt.subplots(figsize=(8.5, 4.2))
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
for city in ("Riyadh", "Jeddah", "Dammam"):
    ax.plot(months, results["monthly_mean_tmax_c_2023_2025"][city], marker="o",
            color=CITY_COLORS[city], lw=2.2, label=city)
ax.axhline(45, color=RED, lw=1.2, ls="--")
ax.text(0, 45.4, "45°C", color=RED, fontsize=9)
ax.set_ylabel("Mean daily Tmax (°C), 2023-2025")
ax.set_title("Real heat: monthly mean daily maximum, NASA POWER reanalysis")
ax.legend(frameon=False); ax.grid(axis="y", alpha=.25)
save(fig, "monthly_temperature.svg")

# 4 extreme-heat days by city-year
fig, ax = plt.subplots(figsize=(8.5, 4.2))
years = ["2023", "2024", "2025"]; x = np.arange(3); w = .25
for j, city in enumerate(("Riyadh", "Jeddah", "Dammam")):
    vals = [heat[city]["days_tmax_ge_45c_by_year"][y] for y in years]
    ax.bar(x + (j - 1) * w, vals, w, label=city, color=CITY_COLORS[city])
    for i, v in enumerate(vals):
        ax.text(i + (j - 1) * w, v + .7, str(v), ha="center", fontsize=9)
ax.set_xticks(x, years); ax.set_ylabel("days with Tmax ≥ 45°C")
ax.set_title("Extreme-heat exposure concentrates in Riyadh (NASA POWER, real)")
ax.legend(frameon=False); ax.grid(axis="y", alpha=.25)
save(fig, "extreme_heat_days.svg")

# 5 NEW: summer Tmax distribution by city (real daily rows)
fig, ax = plt.subplots(figsize=(8.5, 4.2))
_order = ["Riyadh", "Dammam", "Jeddah"]
_bp = ax.boxplot([_city_summer[c] for c in _order], tick_labels=_order,
                 patch_artist=True, medianprops={"color": NAVY, "linewidth": 2})
for _patch, _c in zip(_bp["boxes"], _order):
    _patch.set_facecolor(CITY_COLORS[_c]); _patch.set_alpha(.45)
ax.axhline(45, color=RED, lw=1.3, ls="--"); ax.text(3.45, 45.3, "45°C", color=RED, ha="right")
ax.set_ylabel("Summer (Jun-Sep) daily Tmax (°C), 2023-2025")
ax.set_title("Summer heat is a distribution, not an average: Riyadh runs hottest\n(NASA POWER daily reanalysis, 366 summer days per city)")
ax.grid(axis="y", alpha=.25)
save(fig, "summer_tmax_distribution.svg")


dash = ROOT / "dashboard" / "index.html"
html = dash.read_text(encoding="utf-8")
html = re.sub(r"/\*DATA_START\*/.*?/\*DATA_END\*/",
              "/*DATA_START*/\nconst DATA = " + json.dumps(results) + ";\n/*DATA_END*/",
              html, flags=re.S)
dash.write_text(html, encoding="utf-8")
print("Wrote reports/results.json, reports/figures/*.svg, dashboard DATA injected.")
print(json.dumps(kpis, indent=1))
