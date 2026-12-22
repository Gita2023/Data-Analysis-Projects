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

results = {
    "published": True,
    "simulated_layer": False,
    "period": "2023-2024 primary aggregates, 2025 press-only, NASA POWER 2023-2025",
    "kpis": kpis,
    "monthly_mean_tmax_c_2023_2025": {
        city: [float(monthly.loc[m, city]) for m in range(1, 13)]
        for city in ("Riyadh", "Jeddah", "Dammam")},
    "sources": (df.groupby(["source", "source_url", "source_type", "press_only"])
                  .size().reset_index(name="rows").to_dict("records")),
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

dash = ROOT / "dashboard" / "index.html"
html = dash.read_text(encoding="utf-8")
html = re.sub(r"/\*DATA_START\*/.*?/\*DATA_END\*/",
              "/*DATA_START*/\nconst DATA = " + json.dumps(results) + ";\n/*DATA_END*/",
              html, flags=re.S)
dash.write_text(html, encoding="utf-8")
print("Wrote reports/results.json, reports/figures/*.svg, dashboard DATA injected.")
print(json.dumps(kpis, indent=1))
