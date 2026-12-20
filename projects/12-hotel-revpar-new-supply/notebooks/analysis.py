"""Project 12 analysis: hotel RevPAR and new supply absorption.

Real layer: published_aggregates.csv (GASTAT / DataSaudi / Knight Frank /
JLL and Ministry of Tourism figures via secondary reporting, flagged).
Simulated layer: 64 fictional hotels, monthly Jan 2022 - Dec 2025,
calibrated to published 2025 city anchors (see data/README.md).
Every number in reports/results.json and the dashboard is computed here.
Real and simulated figures are kept in separate result blocks.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(42)
CITIES = ["Riyadh", "Jeddah", "Makkah", "Madinah"]
ANCHORS = {  # 2025 calibration anchors (see data/README.md for provenance)
    "Riyadh": dict(occ=58.0, adr=720, note="stated assumption, no published city pair"),
    "Jeddah": dict(occ=64.0, adr=617, note="JLL 2025 via Hotelier Middle East (secondary)"),
    "Makkah": dict(occ=64.0, adr=683, note="JLL 2025 via Hotelier Middle East (secondary)"),
    "Madinah": dict(occ=76.0, adr=458, note="JLL/Ministry of Tourism via Hotelier Middle East (secondary)"),
}

pub = pd.read_csv(ROOT / "data/published_aggregates.csv")
raw = pd.read_csv(ROOT / "data/hotel_monthly_panel_simulated.csv")
openings = pd.read_csv(ROOT / "data/city_supply_openings_simulated.csv")

# --- Cleaning (logged) ---
log = [f"raw simulated rows {len(raw)}; published aggregate rows {len(pub)}"]
df = raw.drop_duplicates(subset=["property_id", "month"]).copy()
log.append(f"duplicate property-months dropped {len(raw) - len(df)} -> {len(df)}")
bad_occ = df.occupancy_pct > 100
df.loc[bad_occ, "occupancy_pct"] /= 10
log.append(f"occupancy x10 typos (>100%) divided by 10: {int(bad_occ.sum())}")
bad_adr = df.adr_sar > 2500
df.loc[bad_adr, "adr_sar"] /= 10
log.append(f"ADR x10 typos (>SAR 2,500) divided by 10: {int(bad_adr.sum())}")
miss_adr = df.adr_sar.isna()
med = df.groupby(["city", "star_tier", "year"]).adr_sar.transform("median")
df.loc[miss_adr, "adr_sar"] = med[miss_adr]
log.append(f"missing ADR imputed city x tier x year median: {int(miss_adr.sum())}")
seg_cols = ["seg_business_pct", "seg_leisure_pct", "seg_religious_pct", "seg_groups_pct"]
seg_sum = df[seg_cols].sum(axis=1)
off = (seg_sum - 100).abs() > 0.5
df.loc[off, seg_cols] = df.loc[off, seg_cols].div(seg_sum[off], axis=0) * 100
log.append(f"segment mixes renormalised to 100%: {int(off.sum())}")
# Recompute derived fields consistently from cleaned occupancy/ADR
df["sold_room_nights"] = (df.occupancy_pct / 100 * df.available_room_nights).round()
df["room_revenue_sar"] = (df.sold_room_nights * df.adr_sar).round()
df["revpar_sar"] = df.occupancy_pct / 100 * df.adr_sar
df = df.sort_values(["city", "property_id", "month"]).reset_index(drop=True)
print("\n".join(log))
assert df.occupancy_pct.between(0, 100).all() and df.adr_sar.notna().all()


def kpis(g):
    occ = g.sold_room_nights.sum() / g.available_room_nights.sum()
    adr = g.room_revenue_sar.sum() / g.sold_room_nights.sum()
    return dict(occupancy_pct=round(occ * 100, 2), adr_sar=round(adr, 1),
                revpar_sar=round(occ * adr, 1),
                properties=int(g.property_id.nunique()),
                available_room_nights=int(g.available_room_nights.sum()),
                sold_room_nights=int(g.sold_room_nights.sum()))


def boot_ci(g, reps=1000):
    """Cluster bootstrap over properties for RevPAR (room-night weighted)."""
    props = g.property_id.unique()
    by = {p: g[g.property_id == p] for p in props}
    vals = []
    for _ in range(reps):
        pick = rng.choice(props, size=len(props), replace=True)
        s = pd.concat([by[p] for p in pick])
        vals.append(s.room_revenue_sar.sum() / s.available_room_nights.sum())
    return [round(float(np.percentile(vals, 2.5)), 1),
            round(float(np.percentile(vals, 97.5)), 1)]


# --- KPIs by city / tier / year (simulated) + calibration check ---
city_year = {c: {str(y): kpis(g) for y, g in df[df.city == c].groupby("year")}
             for c in CITIES}
city_2025 = {}
for c in CITIES:
    g = df[(df.city == c) & (df.year == 2025)]
    k = kpis(g); k["revpar_ci95"] = boot_ci(g)
    k["anchor"] = ANCHORS[c]
    k["anchor_gap_occ_pp"] = round(k["occupancy_pct"] - ANCHORS[c]["occ"], 2)
    k["anchor_gap_adr_pct"] = round((k["adr_sar"] / ANCHORS[c]["adr"] - 1) * 100, 2)
    city_2025[c] = k
tier_2025 = {str(t): kpis(g) for t, g in
             df[df.year == 2025].groupby("star_tier")}
trend = {c: [dict(month=m, **{k: kpis(g)[k] for k in
                              ("revpar_sar", "occupancy_pct", "adr_sar")})
             for m, g in df[df.city == c].groupby("month")] for c in CITIES}

# --- RevPAR decomposition: log RevPAR = log occ + log ADR ---
def decompose(c, y0, y1):
    a, b = city_year[c][str(y0)], city_year[c][str(y1)]
    occ_e = np.log(b["occupancy_pct"] / a["occupancy_pct"])
    adr_e = np.log(b["adr_sar"] / a["adr_sar"])
    tot = occ_e + adr_e
    lever = ("rate-led" if abs(adr_e) > abs(occ_e) else "occupancy-led")
    return dict(city=c, period=f"{y0}->{y1}",
                revpar_change_pct=round((np.exp(tot) - 1) * 100, 2),
                occupancy_effect_pp=round(occ_e * 100, 2),
                adr_effect_pp=round(adr_e * 100, 2),
                dominant_lever=lever)
decomp_long = [decompose(c, 2022, 2025) for c in CITIES]
decomp_recent = [decompose(c, 2024, 2025) for c in CITIES]

# --- Supply absorption: supply vs demand (sold room-nights) growth ---
absorption = []
for c in CITIES:
    a, b = city_year[c]["2022"], city_year[c]["2025"]
    sg = b["available_room_nights"] / a["available_room_nights"] - 1
    dg = b["sold_room_nights"] / a["sold_room_nights"] - 1
    absorption.append(dict(
        city=c, supply_growth_pct=round(sg * 100, 2),
        demand_growth_pct=round(dg * 100, 2),
        absorption_gap_pp=round((dg - sg) * 100, 2),
        occupancy_2022=a["occupancy_pct"], occupancy_2025=b["occupancy_pct"],
        occupancy_change_pp=round(b["occupancy_pct"] - a["occupancy_pct"], 2),
        rooms_opened_2023_2025=int(openings.loc[openings.city == c,
                                                "rooms_opened"].sum())))
# City-quarter panel: occupancy on supply growth with calendar controls
cq = (df.assign(quarter=pd.PeriodIndex(df.month, freq="M").asfreq("Q").astype(str))
        .groupby(["city", "quarter"])
        .agg(occ=("occupancy_pct", "mean"), supply=("city_supply_rooms", "mean"),
             ramadan=("ramadan_share", "mean"), hajj=("hajj_month", "mean"),
             event=("event_month", "mean")).reset_index())
cq["supply_growth_qoq"] = cq.groupby("city").supply.pct_change()
cq["occ_change_pp"] = cq.groupby("city").occ.diff()
cq = cq.dropna()
corr = stats.pearsonr(cq.supply_growth_qoq, cq.occ_change_pp)


def ols(X, y, names):
    X1 = np.column_stack([np.ones(len(X)), X])
    beta, *_ = np.linalg.lstsq(X1, y, rcond=None)
    resid = y - X1 @ beta
    dof = len(y) - X1.shape[1]
    s2 = resid @ resid / dof
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X1.T @ X1)))
    r2 = 1 - resid @ resid / ((y - y.mean()) ** 2).sum()
    return dict(n=int(len(y)), r2=round(float(r2), 3),
                coef={n: dict(estimate=round(float(b), 4), se=round(float(s), 4),
                              ci95=[round(float(b - 1.96 * s), 4),
                                    round(float(b + 1.96 * s), 4)],
                              p=float(2 * stats.t.sf(abs(b / s), dof)))
                      for n, b, s in zip(["intercept"] + names, beta, se)})


city_d = pd.get_dummies(cq.city, drop_first=True, dtype=float)
abs_reg = ols(np.column_stack([cq.supply_growth_qoq * 100, cq.ramadan,
                               cq.hajj, cq.event, city_d]),
              cq.occ_change_pp.values,
              ["supply_growth_pp", "ramadan_share", "hajj_month",
               "event_month"] + list(city_d.columns))

# --- City differences 2025: Kruskal-Wallis + pairwise effect sizes ---
g25 = df[df.year == 2025]
kw = stats.kruskal(*[g25[g25.city == c].revpar_sar for c in CITIES])
pairwise = []
for i, a in enumerate(CITIES):
    for b in CITIES[i + 1:]:
        x, yv = g25[g25.city == a].revpar_sar, g25[g25.city == b].revpar_sar
        u = stats.mannwhitneyu(x, yv)
        d = (x.mean() - yv.mean()) / np.sqrt((x.var() + yv.var()) / 2)
        pairwise.append(dict(pair=f"{a} vs {b}",
                             median_revpar_diff_sar=round(float(x.median() - yv.median()), 1),
                             cohens_d=round(float(d), 3), p=float(u.pvalue)))

# --- Price elasticity: log occ on log ADR, property + city-month FE ---
# Demean within property and within city-month (two-way, iterated once is
# exact enough here as panels are near-balanced); ecological caveat applies.
e = df.copy()
e["lo"], e["la"] = np.log(e.occupancy_pct), np.log(e.adr_sar)
for _ in range(50):  # iterated two-way within transformation
    for col in ["lo", "la"]:
        e[col] = e[col] - e.groupby("property_id")[col].transform("mean")
        e[col] = e[col] - e.groupby(["city", "month"])[col].transform("mean")
elasticity = {}
for c in CITIES + ["All cities"]:
    s = e if c == "All cities" else e[e.city == c]
    r = ols(s[["la"]].values, s.lo.values, ["log_adr"])
    elasticity[c] = dict(estimate=r["coef"]["log_adr"]["estimate"],
                         ci95=r["coef"]["log_adr"]["ci95"], n=r["n"])

# --- Segment mix 2025 and change since 2022 (sold-room-night weighted) ---
def segmix(g):
    w = g.sold_room_nights
    return {s.replace("seg_", "").replace("_pct", ""):
            round(float((g[s] * w).sum() / w.sum()), 2) for s in seg_cols}
segments = {c: dict(mix_2025=segmix(df[(df.city == c) & (df.year == 2025)]),
                    mix_2022=segmix(df[(df.city == c) & (df.year == 2022)]),
                    los_2025=round(float(df[(df.city == c) & (df.year == 2025)]
                                         .avg_length_of_stay_nights.mean()), 2),
                    booking_window_2025=round(float(
                        df[(df.city == c) & (df.year == 2025)]
                        .avg_booking_window_days.mean()), 1))
            for c in CITIES}

# --- Forecast 2026-2028 under supply scenarios (stated assumptions) ---
# Demand growth/yr and supply growth/yr by city/scenario. Supply scenarios
# are anchored qualitatively to the published pipeline (Riyadh pipeline
# 20,936 rooms on ~18,500 quality rooms; Makkah 22,829 on 40,200; Jeddah
# 14,358; holy-city mega projects longer term) but the annual rates are
# assumptions, not published forecasts. ADR: +3%/yr underlying, minus
# 0.45 x (supply-demand growth gap) pricing pressure. Intervals: Monte
# Carlo demand-growth shocks (sd 1.5pp/yr), 2,000 draws.
DEMAND_G = {"Riyadh": 0.045, "Jeddah": 0.040, "Makkah": 0.055, "Madinah": 0.050}
SUPPLY_G = {  # low / base / high annual room-supply growth
    "Riyadh": (0.04, 0.08, 0.12), "Jeddah": (0.03, 0.06, 0.09),
    "Makkah": (0.03, 0.055, 0.09), "Madinah": (0.02, 0.04, 0.07)}
forecast = {}
for c in CITIES:
    base = city_2025[c]
    forecast[c] = {}
    for si, scen in enumerate(["low_supply", "base_supply", "high_supply"]):
        sg, dg = SUPPLY_G[c][si], DEMAND_G[c]
        adr_g = 0.03 - 0.45 * max(sg - dg, 0) + 0.20 * max(dg - sg, 0)
        years_out = {}
        for t, yr in enumerate([2026, 2027, 2028], start=1):
            occ = min(base["occupancy_pct"] * ((1 + dg) / (1 + sg)) ** t, 92.0)
            adr = base["adr_sar"] * (1 + adr_g) ** t
            shocks = rng.normal(0, 0.015, (2000, t)).sum(axis=1)
            rev_draws = (np.minimum(base["occupancy_pct"] *
                                    ((1 + dg + shocks / t) / (1 + sg)) ** t, 92)
                         / 100 * adr)
            years_out[str(yr)] = dict(
                occupancy_pct=round(float(occ), 2), adr_sar=round(float(adr), 1),
                revpar_sar=round(float(occ / 100 * adr), 1),
                revpar_ci80=[round(float(np.percentile(rev_draws, 10)), 1),
                             round(float(np.percentile(rev_draws, 90)), 1)],
                breakeven_occupancy_pct=round(float(base["revpar_sar"] / adr * 100), 2),
                breakeven_adr_sar=round(float(base["revpar_sar"] / (occ / 100)), 1))
        forecast[c][scen] = dict(supply_growth_pct=sg * 100,
                                 demand_growth_pct=dg * 100,
                                 adr_growth_pct=round(adr_g * 100, 2),
                                 years=years_out)

# --- Recommendations, generated from the computed evidence ---
recs = []
for c in CITIES:
    d = next(x for x in decomp_long if x["city"] == c)
    a = next(x for x in absorption if x["city"] == c)
    f = forecast[c]["base_supply"]["years"]["2028"]
    el = elasticity[c]["estimate"]
    if a["absorption_gap_pp"] < -5:
        strategy = ("Defend rate, buy occupancy selectively: supply is "
                    "outrunning demand, so blanket discounting destroys "
                    "RevPAR; use fenced offers (advance purchase, length-of-"
                    "stay, corporate/group blocks) and event-night pricing.")
    elif el > -0.6:
        strategy = ("Rate-led: demand is comparatively price-inelastic, so "
                    "protect ADR on peak religious/event nights and yield "
                    "occupancy only in soft shoulder periods.")
    else:
        strategy = ("Balanced: hold rate integrity on compression nights, "
                    "stimulate occupancy with segment-specific packages in "
                    "soft months rather than public rate cuts.")
    recs.append(dict(city=c, strategy=strategy,
                     evidence=(f"2022->2025 RevPAR {d['revpar_change_pct']:+.1f}% "
                               f"({d['dominant_lever']}: occupancy effect "
                               f"{d['occupancy_effect_pp']:+.1f}pp, ADR effect "
                               f"{d['adr_effect_pp']:+.1f}pp); supply "
                               f"{a['supply_growth_pct']:+.1f}% vs demand "
                               f"{a['demand_growth_pct']:+.1f}%; elasticity "
                               f"{el:.2f}; base-supply 2028 RevPAR "
                               f"SAR {f['revpar_sar']:,.0f} "
                               f"(break-even occupancy "
                               f"{f['breakeven_occupancy_pct']:.1f}% at forecast ADR).")))

real_block = dict(
    rows=int(len(pub)),
    secondary_rows=int(pub.verification.str.startswith("secondary").sum()),
    licensed_hotels_2025=dict(occupancy_pct=55.8, adr_sar=449, revpar_sar=250,
                              hotels=2847, rooms=491700,
                              note="Ministry of Tourism data via AJ&Co. (secondary); GASTAT Q4 2025 occupancy 57.3%, ADR SAR 389 (primary)"),
    quality_stock=dict(rooms_sep_2025=171650, pipeline_under_construction_or_advanced=94500,
                       planned_all_stages=358000, adr_jan_aug_2025=746,
                       occupancy_jan_aug_2025_pct=61,
                       note="Knight Frank The Saudi Report, 11 Feb 2026 (primary release)"),
    city_anchors_2025=ANCHORS)

results = dict(
    project="Hotel RevPAR and New Supply Absorption",
    data_labelling=("Published aggregates real (flagged per row); "
                    "property panel simulated, 64 fictional hotels, 2022-2025"),
    cleaning_log=log, real_published=real_block,
    simulated=dict(city_2025=city_2025, city_year=city_year,
                   tier_2025=tier_2025, monthly_trend=trend,
                   decomposition_2022_2025=decomp_long,
                   decomposition_2024_2025=decomp_recent,
                   absorption_2022_2025=absorption,
                   absorption_correlation=dict(
                       r=round(float(corr.statistic), 3), p=float(corr.pvalue),
                       n=int(len(cq)),
                       note="city-quarter supply growth vs occupancy change, pp"),
                   absorption_regression=abs_reg,
                   city_difference_test=dict(
                       kruskal_h=round(float(kw.statistic), 2), p=float(kw.pvalue),
                       pairwise=pairwise,
                       note="property-month RevPAR 2025; simulated process, "
                            "tests verify recoverable structure"),
                   elasticity=elasticity, segments=segments,
                   forecast_2026_2028=forecast, recommendations=recs))
(ROOT / "reports").mkdir(exist_ok=True)
(ROOT / "reports/results.json").write_text(json.dumps(results, indent=1))

# --- SVG figures (hand-drawn, no external assets) ---
fig = ROOT / "reports/figures"; fig.mkdir(parents=True, exist_ok=True)
COLORS = {"Riyadh": "#b45309", "Jeddah": "#0f766e", "Makkah": "#1d4ed8",
          "Madinah": "#7c3aed"}

def svg_open(title, W=760, H=380):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="sans-serif">',
            f'<rect width="{W}" height="{H}" fill="#ffffff"/>'
            f'<text x="30" y="32" font-size="16" font-weight="bold">{title}</text>']

# RevPAR trend lines
s = svg_open("Monthly RevPAR by city, SAR (simulated panel)")
allv = [p["revpar_sar"] for c in CITIES for p in trend[c]]
y0, y1, L, B, T, W, H = min(allv) * .9, max(allv) * 1.05, 70, 50, 50, 760, 380
px = lambda i: L + (W - L - 120) * i / 47
py = lambda v: H - B - (H - B - T) * (v - y0) / (y1 - y0)
for c in CITIES:
    pts = " ".join(f"{px(i):.0f},{py(p['revpar_sar']):.0f}"
                   for i, p in enumerate(trend[c]))
    s.append(f'<polyline points="{pts}" fill="none" stroke="{COLORS[c]}" stroke-width="2"/>')
    s.append(f'<text x="{W-105}" y="{py(trend[c][-1]["revpar_sar"])+4:.0f}" font-size="12" fill="{COLORS[c]}">{c}</text>')
for i, lab in [(0, "2022"), (12, "2023"), (24, "2024"), (36, "2025")]:
    s.append(f'<text x="{px(i):.0f}" y="{H-22}" font-size="11">{lab}</text>')
s.append("</svg>"); (fig / "revpar_trend_by_city.svg").write_text("\n".join(s))

# Decomposition grouped bars
s = svg_open("RevPAR decomposition 2022 to 2025, log points (simulated)")
vals = [d[k] for d in decomp_long for k in ("occupancy_effect_pp", "adr_effect_pp")]
mx = max(abs(min(vals)), abs(max(vals))) * 1.15
zero, bw = 400, 34
for i, d in enumerate(decomp_long):
    y = 80 + i * 70
    s.append(f'<text x="30" y="{y+22}" font-size="13">{d["city"]}</text>')
    for j, (k, col) in enumerate([("occupancy_effect_pp", "#0f766e"),
                                  ("adr_effect_pp", "#b45309")]):
        v = d[k]; x = zero + min(v, 0) / mx * 300; w = abs(v) / mx * 300
        s.append(f'<rect x="{x:.0f}" y="{y+j*bw}" width="{w:.0f}" height="26" fill="{col}"/>'
                 f'<text x="{zero+v/mx*300+(6 if v>=0 else -6):.0f}" y="{y+j*bw+18}" font-size="12" text-anchor="{"start" if v>=0 else "end"}">{v:+.1f}</text>')
s.append(f'<line x1="{zero}" y1="60" x2="{zero}" y2="350" stroke="#94a3b8"/>'
         '<text x="30" y="368" font-size="12">teal = occupancy effect, amber = ADR effect; sum = log RevPAR change</text></svg>')
(fig / "revpar_decomposition.svg").write_text("\n".join(s))

# Supply vs demand growth
s = svg_open("Supply vs demand growth 2022 to 2025, % (simulated panel)")
mx = max(a["supply_growth_pct"] for a in absorption) * 1.15
for i, a in enumerate(absorption):
    y = 80 + i * 70
    s.append(f'<text x="30" y="{y+22}" font-size="13">{a["city"]}</text>')
    for j, (k, col) in enumerate([("supply_growth_pct", "#b45309"),
                                  ("demand_growth_pct", "#0f766e")]):
        v = a[k]; w = v / mx * 480
        s.append(f'<rect x="130" y="{y+j*34}" width="{w:.0f}" height="26" fill="{col}"/>'
                 f'<text x="{138+w:.0f}" y="{y+j*34+18}" font-size="12">{v:+.1f}%</text>')
s.append('<text x="30" y="368" font-size="12">amber = available room-nights (supply), teal = sold room-nights (demand)</text></svg>')
(fig / "supply_vs_demand.svg").write_text("\n".join(s))

# Scenario 2028 RevPAR
s = svg_open("Forecast RevPAR 2028 by supply scenario, SAR (simulated, stated assumptions)")
mx = max(forecast[c][sc]["years"]["2028"]["revpar_sar"]
         for c in CITIES for sc in forecast[c]) * 1.15
for i, c in enumerate(CITIES):
    y = 70 + i * 74
    s.append(f'<text x="30" y="{y+34}" font-size="13">{c}</text>')
    for j, (sc, col) in enumerate([("low_supply", "#0f766e"),
                                   ("base_supply", "#1d4ed8"),
                                   ("high_supply", "#b45309")]):
        v = forecast[c][sc]["years"]["2028"]["revpar_sar"]; w = v / mx * 430
        s.append(f'<rect x="130" y="{y+j*24}" width="{w:.0f}" height="18" fill="{col}"/>'
                 f'<text x="{138+w:.0f}" y="{y+j*24+14}" font-size="11">{v:,.0f}</text>')
s.append('<text x="30" y="372" font-size="12">teal = low supply, blue = base, amber = high supply growth</text></svg>')
(fig / "scenario_revpar_2028.svg").write_text("\n".join(s))

# --- Dashboard injection ---
dash = ROOT / "dashboard/index.html"
if dash.exists():
    html = dash.read_text()
    start = html.index("const DATA = ") + len("const DATA = ")
    end = html.index(";\n", start)
    dash.write_text(html[:start] + json.dumps(results) + html[end:])

print(json.dumps(dict(
    city_2025={c: {k: city_2025[c][k] for k in
                   ("occupancy_pct", "adr_sar", "revpar_sar", "revpar_ci95",
                    "anchor_gap_occ_pp", "anchor_gap_adr_pct")} for c in CITIES},
    decomposition=decomp_long, absorption=absorption,
    absorption_reg_supply=abs_reg["coef"]["supply_growth_pp"],
    elasticity={c: elasticity[c]["estimate"] for c in elasticity},
    forecast_2028_base={c: forecast[c]["base_supply"]["years"]["2028"]
                        for c in CITIES}), indent=1))
