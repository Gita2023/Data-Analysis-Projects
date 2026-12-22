"""Project 13 analysis: Saudi motor insurance published aggregates (FULLY REAL).

Reframed from a simulated claim lifecycle to what is publicly measurable:
Insurance Authority / SAMA published premiums, claims, ratios, complaints
and settlement-deadline rules. No simulated layer, no claim-level timing
claim: no published Saudi stage-level settlement distribution was found, so
this analysis never quotes a settlement duration as market performance.
Every number comes from data/published_aggregates.csv (one source_url,
source_type and press_only flag per row). Derived figures are arithmetic on
rounded published values and are labelled as such.

Outputs: reports/results.json, reports/figures/*.svg, dashboard DATA.
Run: python notebooks/analysis.py
"""
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["svg.hashsalt"] = "ormita13-real"
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, REPORTS, FIG = ROOT / "data", ROOT / "reports", ROOT / "reports" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
NAVY, TEAL, SKY, AMBER, RED, GREY = "#0f2a43", "#0d9488", "#0284c7", "#d97706", "#dc2626", "#94a3b8"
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


def get(period, metric):
    s = df[(df.period == str(period)) & (df.metric == metric)]
    assert len(s) == 1, (period, metric, len(s))
    return float(s.value.iloc[0])


def pct_change(new, old):
    return round((new / old - 1) * 100, 1)


gwp24, gwp25 = get(2024, "Motor gross written premiums"), get(2025, "Motor gross written premiums")
cl24, cl25 = get(2024, "Motor insurance claims (chart value)"), get(2025, "Motor insurance claims (chart value)")
veh24, veh25 = get(2024, "Insured vehicles"), get(2025, "Insured vehicles")
comb24, comb25 = get(2024, "Motor net combined ratio"), get(2025, "Motor net combined ratio")
comb_q1 = get("2026-Q1", "Motor net combined ratio")

kpis = {
    "rows": int(len(df)),
    "primary_rows": int((df.source_type == "primary").sum()),
    "secondary_rows": int((df.source_type == "secondary").sum()),
    "press_only_rows": int((df.press_only.astype(str) == "true").sum()),
    "distinct_source_urls": int(df.source_url.nunique()),
    "motor_gwp_sar_bn": {"2024": gwp24, "2025": gwp25,
                         "2026-Q1_approx": get("2026-Q1", "Motor gross written premiums")},
    "motor_gwp_growth_2025_pct_published": get(2025, "Motor GWP growth"),
    "motor_claims_chart_sar_bn": {"2024": cl24, "2025": cl25},
    "motor_claims_chart_growth_pct_derived_rounded": pct_change(cl25, cl24),
    "insured_vehicles_million": {"2024": veh24, "2025": veh25,
                                 "2026-Q1": get("2026-Q1", "Insured vehicles")},
    "insured_vehicle_growth_2025_pct_published": get(2025, "Insured vehicle growth"),
    # Arithmetic on rounded published totals; indicative only.
    "gwp_per_insured_vehicle_sar_derived_rounded": {
        "2024": round(gwp24 * 1000 / veh24), "2025": round(gwp25 * 1000 / veh25)},
    "claims_chart_per_insured_vehicle_sar_derived_rounded": {
        "2024": round(cl24 * 1000 / veh24), "2025": round(cl25 * 1000 / veh25)},
    "motor_net_combined_ratio_pct": {"2024": comb24, "2025": comb25, "2026-Q1": comb_q1},
    "combined_ratio_change_2024_2025_pp": round(comb25 - comb24, 1),
    "motor_gross_claims_ratio_pct": {"2024": get(2024, "Motor gross claims ratio"),
                                     "2025": get(2025, "Motor gross claims ratio")},
    "motor_expense_ratio_pct": {"2024": get(2024, "Motor attributable expense ratio"),
                                "2025": get(2025, "Motor attributable expense ratio")},
    "complaint_intensity_2025_per_10000_active_insured": {
        "motor": get(2025, "Motor complaint intensity"),
        "health": get(2025, "Health complaint intensity"),
        "general": get(2025, "General insurance complaint intensity")},
    "claims_related_share_of_complaints_2025_pct": get(2025, "Claims-related share of complaints"),
    "motor_complaints_per_10000_policies": {
        "2025-Q4": get("2025-Q4", "Motor complaints per 10000 policies"),
        "2026-Q1": get("2026-Q1", "Motor complaints per 10000 policies")},
    "settlement_deadline_rules_working_days": {
        "sama_tpl_individual_up_to_sar2000_complete_docs_primary": get(
            "2016 instruction",
            "Settlement limit third-party individual claims up to SAR 2000 complete documents"),
        "unified_policy_individual_complete_file_secondary": get(
            "current policy wording as reported",
            "Settlement period individual complete claim file Unified Compulsory Motor Policy"),
        "unified_policy_juristic_complete_file_secondary": get(
            "current policy wording as reported",
            "Settlement period juristic person complete claim file Unified Compulsory Motor Policy")},
    "najm_press_only": {
        "recorded_traffic_accidents_growth_2025_pct": get(
            2025, "Recorded traffic accidents growth reported by Najm CEO"),
        "cases_per_day_range": [
            get("2025-2026 reporting", "Najm cases handled daily lower bound"),
            get("2025-2026 reporting", "Najm cases handled daily upper bound")]},
    "forecast": None,  # no single forecast headline from two annual points
}
kpis["gwp_per_insured_vehicle_growth_pct_derived_rounded"] = pct_change(
    kpis["gwp_per_insured_vehicle_sar_derived_rounded"]["2025"],
    kpis["gwp_per_insured_vehicle_sar_derived_rounded"]["2024"])
kpis["claims_per_insured_vehicle_growth_pct_derived_rounded"] = pct_change(
    kpis["claims_chart_per_insured_vehicle_sar_derived_rounded"]["2025"],
    kpis["claims_chart_per_insured_vehicle_sar_derived_rounded"]["2024"])

results = {
    "published": True,
    "simulated_layer": False,
    "period": "2024-2025 annual, 2026-Q1 pulse, plus dated settlement rules",
    "kpis": kpis,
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


# 1 headline: combined ratio above breakeven
fig, ax = plt.subplots(figsize=(8.5, 4.2))
labels = ["2024", "2025", "2026-Q1"]
vals = [comb24, comb25, comb_q1]
ax.bar(labels, vals, color=[TEAL, RED, AMBER], width=.55)
ax.axhline(100, color=NAVY, lw=1.4, ls="--")
ax.text(2.42, 101, "breakeven 100%", ha="right", fontsize=9)
for i, v in enumerate(vals):
    ax.text(i, v + 1.5, f"{v:.1f}%", ha="center", fontweight="bold")
ax.set_ylim(0, 122); ax.set_ylabel("Motor net combined ratio (%)")
ax.set_title("Saudi motor net combined ratio: 87.2% to 107.3%, still 102.5% in 2026-Q1\n(Insurance Authority, published; fully real)")
ax.grid(axis="y", alpha=.25)
save(fig, "combined_ratio.svg")

# 2 GWP vs claims chart values
fig, ax = plt.subplots(figsize=(8.5, 4.2))
x = np.arange(2); w = .36
ax.bar(x - w/2, [gwp24, gwp25], w, label="Motor GWP", color=NAVY)
ax.bar(x + w/2, [cl24, cl25], w, label="Motor insurance claims (chart value)", color=RED)
for i, v in enumerate([gwp24, gwp25]):
    ax.text(i - w/2, v + .3, f"{v:.1f}", ha="center")
for i, v in enumerate([cl24, cl25]):
    ax.text(i + w/2, v + .3, f"{v:.1f}", ha="center")
ax.set_xticks(x, ["2024", "2025"]); ax.set_ylabel("SAR billion")
ax.set_title("Claims (chart) grew faster than premiums in 2025 (published, rounded)")
ax.legend(frameon=False); ax.grid(axis="y", alpha=.25)
save(fig, "premiums_vs_claims.svg")

# 3 ratio decomposition components (published ratios, not an identity claim)
fig, ax = plt.subplots(figsize=(8.5, 4.2))
cats = ["Gross claims\nratio", "Attributable\nexpense ratio", "Net combined\nratio"]
v24 = [get(2024, "Motor gross claims ratio"), get(2024, "Motor attributable expense ratio"), comb24]
v25 = [get(2025, "Motor gross claims ratio"), get(2025, "Motor attributable expense ratio"), comb25]
x = np.arange(3); w = .36
ax.bar(x - w/2, v24, w, label="2024", color=SKY)
ax.bar(x + w/2, v25, w, label="2025", color=RED)
ax.axhline(100, color=NAVY, lw=1.2, ls="--")
ax.set_xticks(x, cats); ax.set_ylabel("%")
ax.set_title("Both published motor ratios rose in 2025 (Insurance Authority)")
ax.legend(frameon=False); ax.grid(axis="y", alpha=.25)
save(fig, "ratio_components.svg")

# 4 complaint intensity + settlement clocks (rules, not measured durations)
fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.2))
ci = kpis["complaint_intensity_2025_per_10000_active_insured"]
axes[0].bar(list(ci), list(ci.values()), color=[RED, SKY, TEAL])
axes[0].set_ylabel("per 10,000 active insured (2025)")
axes[0].set_title("Complaint intensity by line")
axes[0].grid(axis="y", alpha=.25)
for i, v in enumerate(ci.values()):
    axes[0].text(i, v + .25, f"{v:.1f}", ha="center")
rules = ["SAMA TPL ≤SAR2,000\n(primary)", "Unified policy\nindividual (secondary)",
         "Unified policy\njuristic (secondary)"]
rv = list(kpis["settlement_deadline_rules_working_days"].values())
axes[1].barh(rules, rv, color=[TEAL, AMBER, AMBER])
axes[1].set_xlabel("working days from complete file (rule, not measured duration)")
axes[1].set_title("Settlement-deadline rules")
axes[1].grid(axis="x", alpha=.25)
for i, v in enumerate(rv):
    axes[1].text(v + .7, i, f"{v:.0f}d", va="center")
save(fig, "complaints_and_clocks.svg")

dash = ROOT / "dashboard" / "index.html"
html = dash.read_text(encoding="utf-8")
html = re.sub(r"/\*DATA_START\*/.*?/\*DATA_END\*/",
              "/*DATA_START*/\nconst DATA = " + json.dumps(results) + ";\n/*DATA_END*/",
              html, flags=re.S)
dash.write_text(html, encoding="utf-8")
print("Wrote reports/results.json, reports/figures/*.svg, dashboard DATA injected.")
print(json.dumps(kpis, indent=1))
