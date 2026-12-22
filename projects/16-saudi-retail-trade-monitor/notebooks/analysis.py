"""Analysis of published GASTAT wholesale/retail trade YoY indices.

Reads only data/published_retail_trade.csv. Writes reports/results.json,
light-style SVG figures, and injects DATA into dashboard/index.html.
"""
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
plt.rcParams.update({"svg.hashsalt": "ormita16", "figure.facecolor": "white",
                     "axes.facecolor": "white", "font.size": 10})
COLORS = {"general": "#0f766e", "retail": "#2563eb", "wholesale": "#d97706",
          "motor_vehicles": "#dc2626"}
LABELS = {"general": "General index", "retail": "Retail (excl. motor vehicles)",
          "wholesale": "Wholesale (excl. motor vehicles)",
          "motor_vehicles": "Sale/repair of motor vehicles"}

df = pd.read_csv(ROOT / "data" / "published_retail_trade.csv",
                 dtype={"press_only": str})
assert set(df.source_type) <= {"primary", "secondary"}
assert set(df.press_only) <= {"true", "false"}
assert df.source_url.str.startswith("http").all()
assert not ((df.press_only == "true") & (df.source_type == "primary")).any()
quarters = sorted(df.quarter.unique())

def series(measure, activity):
    s = df[(df.measure == measure) & (df.activity == activity)].set_index("quarter")
    return [None if q not in s.index else float(s.loc[q, "value_pct"]) for q in quarters]

def save(fig, name):
    fig.tight_layout()
    fig.savefig(ROOT / "reports" / "figures" / name, format="svg",
                metadata={"Date": None})
    plt.close(fig)

def line_chart(measure, title, ylabel, fname, activities=("general", "retail", "wholesale", "motor_vehicles")):
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    for act in activities:
        vals = series(measure, act)
        xs = [i for i, v in enumerate(vals) if v is not None]
        ax.plot(xs, [vals[i] for i in xs], marker="o", label=LABELS[act],
                color=COLORS[act], linewidth=2)
    ax.set_xticks(range(len(quarters)), quarters)
    ax.set_title(title); ax.set_ylabel(ylabel); ax.grid(alpha=.3); ax.legend(fontsize=8)
    save(fig, fname)

line_chart("operating_revenues_yoy", "Operating revenues index, year-on-year change",
           "% YoY", "operating_revenues_yoy.svg")
line_chart("ecommerce_sales_yoy", "E-commerce sales index, year-on-year change",
           "% YoY", "ecommerce_yoy.svg")
line_chart("employees_compensation_yoy", "Employees compensation index, year-on-year change",
           "% YoY", "compensation_yoy.svg")

# E-commerce premium over operating revenues, retail
prem = [round(e - r, 1) for e, r in zip(series("ecommerce_sales_yoy", "retail"),
                                        series("operating_revenues_yoy", "retail"))]
fig, ax = plt.subplots(figsize=(7.2, 4.2))
ax.bar(quarters, prem, color="#2563eb")
ax.set_title("Retail e-commerce growth minus retail revenue growth (pp)")
ax.set_ylabel("percentage points"); ax.grid(axis="y", alpha=.3)
save(fig, "ecommerce_premium.svg")

gen = np.array(series("operating_revenues_yoy", "general"), dtype=float)
trend = stats.linregress(np.arange(len(gen)), gen)
# Holdout check: train first 3 quarters, predict last 2 (trend vs naive)
tr = stats.linregress(np.arange(3), gen[:3])
pred_trend = tr.intercept + tr.slope * np.array([3, 4])
mae_trend = float(np.mean(np.abs(pred_trend - gen[3:])))
mae_naive = float(np.mean(np.abs(gen[2] - gen[3:])))

kpis = {
    "quarters": quarters,
    "rows": int(len(df)),
    "primary_rows": int((df.source_type == "primary").sum()),
    "secondary_rows": int((df.source_type == "secondary").sum()),
    "press_only_rows": int((df.press_only == "true").sum()),
    "general_revenue_yoy_first": float(gen[0]),
    "general_revenue_yoy_last": float(gen[-1]),
    "general_revenue_yoy_min": float(gen.min()),
    "general_revenue_yoy_min_quarter": quarters[int(gen.argmin())],
    "retail_revenue_yoy": series("operating_revenues_yoy", "retail"),
    "retail_ecommerce_yoy": series("ecommerce_sales_yoy", "retail"),
    "retail_ecommerce_premium_pp": prem,
    "compensation_general_yoy": series("employees_compensation_yoy", "general"),
    "automobile_yoy": series("automobile_sales_yoy", "general"),
    "general_trend_pp_per_quarter": round(float(trend.slope), 3),
    "general_trend_p": round(float(trend.pvalue), 3),
    "forecast_eval": {"holdout_quarters": quarters[3:], "actual": gen[3:].tolist(),
                      "trend_mae_pp": round(mae_trend, 2),
                      "naive_mae_pp": round(mae_naive, 2)},
}
results = {"published": True, "simulated_layer": False,
           "period": f"{quarters[0]} to {quarters[-1]}", "kpis": kpis,
           "series": {m: {a: series(m, a) for a in LABELS}
                      for m in df.measure.unique()}}
(ROOT / "reports" / "results.json").write_text(
    json.dumps(results, indent=2) + "\n", encoding="utf-8")

dash = ROOT / "dashboard" / "index.html"
html = dash.read_text(encoding="utf-8")
html = re.sub(r"/\*DATA_START\*/.*?/\*DATA_END\*/",
              "/*DATA_START*/\nconst DATA = " + json.dumps(results) + ";\n/*DATA_END*/",
              html, flags=re.S)
dash.write_text(html, encoding="utf-8")
print(json.dumps(kpis, indent=2))
