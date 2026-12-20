"""Saudi Ports Throughput Monitor — analysis A to Z.

Published Mawani aggregates are analysed as published. The simulated
port-month operational layer is analysed separately and labelled everywhere.
Outputs: reports/results.json, reports/figures/*.svg, dashboard data injection.
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).parent.parent
DATA, REPORTS, FIG = ROOT / "data", ROOT / "reports", ROOT / "reports" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(42)
log = []

ann = pd.read_csv(DATA / "published_annual_mawani.csv")
mon = pd.read_csv(DATA / "published_monthly_mawani.csv")
anchors = pd.read_csv(DATA / "published_port_anchors.csv")
capacity = pd.read_csv(DATA / "published_capacity.csv")
sim_raw = pd.read_csv(DATA / "port_month_simulated.csv")

# ---------------------------------------------------------- cleaning (simulated layer)
log.append(f"Simulated port-month rows raw: {len(sim_raw)}")
sim = sim_raw.drop_duplicates(subset=["month", "port"]).copy()
log.append(f"After de-duplication: {len(sim)}")
# x10 typo: port-month TEU > 4x that port's median month
med = sim.groupby("port").teu_simulated.transform("median")
typo = sim.teu_simulated > 4 * med
sim.loc[typo, "teu_simulated"] = (sim.loc[typo, "teu_simulated"] / 10).round().astype(int)
sim.loc[typo, "gateway_teu_simulated"] = sim.teu_simulated - sim.transshipment_teu_simulated
log.append(f"Fixed {int(typo.sum())} TEU x10 typo(s) via port-median rule")
n_miss = int(sim.dwell_days_simulated.isna().sum())
sim["dwell_days_simulated"] = sim.groupby("port").dwell_days_simulated.transform(
    lambda s: s.fillna(s.median()))
log.append(f"Imputed {n_miss} missing dwell_days with port median")
sim = sim.sort_values(["port", "month"]).reset_index(drop=True)

# ---------------------------------------------------------- reconciliation (published)
ann["components_sum"] = ann.imports_teu + ann.exports_teu + ann.transshipment_teu
ann["residual"] = ann.total_teu - ann.components_sum
mon["components_sum"] = mon[["imports_teu", "exports_teu", "transshipment_teu"]].sum(axis=1, skipna=False)
mon["residual"] = mon.total_teu - mon.components_sum
monthly_2025_sum = int(mon[mon.month.str.startswith("2025")].total_teu.sum())
annual_2025 = int(ann.loc[ann.year == 2025, "total_teu"].iloc[0])
flagged_months = mon[mon.residual.abs() > 1000][["month", "total_teu", "residual"]].to_dict("records")
sim_annual = sim.groupby("year").teu_simulated.sum()
sim_recon = {int(y): int(sim_annual[y] - ann.loc[ann.year == y, "total_teu"].iloc[0])
             for y in [2023, 2024, 2025]}
log.append(f"Published annual residuals (total - components): {ann.residual.tolist()}")
log.append(f"2025 monthly sum {monthly_2025_sum:,} vs annual {annual_2025:,} "
           f"(diff {annual_2025 - monthly_2025_sum:,}, release revisions)")
log.append(f"Flagged monthly residuals >1,000 TEU: {flagged_months}")
log.append(f"Simulated annual reconciliation diff vs published: {sim_recon}")

# ---------------------------------------------------------- KPIs (published)
ann["transshipment_share_pct"] = 100 * ann.transshipment_teu / ann.total_teu
ann["gateway_teu"] = ann.imports_teu + ann.exports_teu
ann["gateway_share_pct"] = 100 * ann.gateway_teu / ann.total_teu
ann["total_yoy_pct"] = 100 * ann.total_teu.pct_change()
ann["trans_yoy_pct"] = 100 * ann.transshipment_teu.pct_change()
ann["gateway_yoy_pct"] = 100 * ann.gateway_teu.pct_change()
a25, a24, a23 = ann[ann.year == 2025].iloc[0], ann[ann.year == 2024].iloc[0], ann[ann.year == 2023].iloc[0]

# Bootstrap CI for 2025 monthly transshipment share (published months with split)
m25 = mon[mon.month.str.startswith("2025")].dropna(subset=["transshipment_teu"])
shares = (m25.transshipment_teu / m25.total_teu).values
boot = [rng.choice(shares, len(shares), replace=True).mean() for _ in range(4000)]
share_ci = [float(np.percentile(boot, 2.5) * 100), float(np.percentile(boot, 97.5) * 100)]

# Port shares / HHI from simulated layer anchored to published port figures
port_year = sim.groupby(["year", "port"]).teu_simulated.sum().unstack()
port_share = port_year.div(port_year.sum(axis=1), axis=0) * 100
hhi = {int(y): float(((port_share.loc[y] / 100) ** 2).sum()) for y in port_share.index}
jeddah_2025_share = float(port_share.loc[2025, "Jeddah Islamic Port"])
dammam_2025_share = float(port_share.loc[2025, "King Abdulaziz Port, Dammam"])

# ---------------------------------------------------------- seasonality (published monthly 2025 + simulated)
m25_all = mon[mon.month.str.startswith("2025")].copy()
m25_all["m"] = m25_all.month.str[-2:].astype(int)
seasonal_index = (m25_all.set_index("m").total_teu / m25_all.total_teu.mean()).round(3)
peak_month = m25_all.loc[m25_all.total_teu.idxmax(), "month"]
trough_month = m25_all.loc[m25_all.total_teu.idxmin(), "month"]

# ---------------------------------------------------------- structural break (Red Sea disruption)
# Published annual: transshipment share pre (2022-23) vs post (2024-25) — descriptive, n small.
pre_share = ann[ann.year <= 2023].transshipment_share_pct.mean()
post_share = ann[ann.year >= 2024].transshipment_share_pct.mean()
# Simulated Jeddah monthly transshipment share, 2023 vs 2024-25: Mann-Whitney + rank-biserial.
jed = sim[sim.port == "Jeddah Islamic Port"].copy()
jed["trans_share"] = jed.transshipment_teu_simulated / jed.teu_simulated
pre = jed[jed.year == 2023].trans_share
post = jed[jed.year >= 2024].trans_share
u, p_break = stats.mannwhitneyu(pre, post, alternative="two-sided")
rank_biserial = 1 - 2 * u / (len(pre) * len(post))
# Gateway resilience: published gateway TEU grew through the shock.
gateway_2023_2025_growth = 100 * (a25.gateway_teu / a23.gateway_teu - 1)
trans_2023_2025_change = 100 * (a25.transshipment_teu / a23.transshipment_teu - 1)

# ---------------------------------------------------------- forecast comparison (simulated layer)
# Hold out 2025, train 2023-2024, per major port + national simulated total.
def seasonal_naive(train, horizon=12):
    return np.tile(train[-12:], horizon // 12 + 1)[:horizon]

def exp_smoothing(train, horizon=12, alpha=0.35):
    level, trend = train[0], 0.0
    for x in train[1:]:
        prev = level
        level = alpha * x + (1 - alpha) * (level + trend)
        trend = 0.15 * (level - prev) + 0.85 * trend
    seasonal = np.array([train[i::12].mean() for i in range(12)])
    seasonal = seasonal / seasonal.mean()
    base = np.array([level + trend * (h + 1) for h in range(horizon)])
    return base * seasonal[np.arange(horizon) % 12]

def trend_seasonal_regression(train, horizon=12):
    t = np.arange(len(train))
    months = np.arange(len(train)) % 12
    X = np.column_stack([np.ones(len(train)), t] +
                        [(months == m).astype(float) for m in range(1, 12)])
    beta, *_ = np.linalg.lstsq(X, np.log(train), rcond=None)
    tf = np.arange(len(train), len(train) + horizon)
    mf = tf % 12
    Xf = np.column_stack([np.ones(horizon), tf] +
                         [(mf == m).astype(float) for m in range(1, 12)])
    return np.exp(Xf @ beta)

methods = {"Seasonal naive": seasonal_naive, "Exponential smoothing (Holt + seasonal)": exp_smoothing,
           "Trend + seasonality regression": trend_seasonal_regression}
national = sim.groupby("month").teu_simulated.sum().sort_index()
series_map = {"All Mawani ports (simulated layer)": national.values.astype(float)}
for port in ["Jeddah Islamic Port", "King Abdulaziz Port, Dammam"]:
    series_map[port] = sim[sim.port == port].sort_values("month").teu_simulated.values.astype(float)

forecast_eval = {}
for name, s in series_map.items():
    train, test = s[:24], s[24:]
    forecast_eval[name] = {}
    for mname, fn in methods.items():
        pred = fn(train)
        mape = float(np.mean(np.abs(test - pred) / test) * 100)
        mae = float(np.mean(np.abs(test - pred)))
        forecast_eval[name][mname] = {"mape_pct": mape, "mae_teu": mae}
best_method = min(methods, key=lambda m: forecast_eval["All Mawani ports (simulated layer)"][m]["mape_pct"])

# 2026 forecast by port with best method on full 2023-2025; interval from hold-out residuals.
forecast_2026 = {}
for port in sim.port.unique():
    s = sim[sim.port == port].sort_values("month").teu_simulated.values.astype(float)
    pred = methods[best_method](s)
    hold_pred = methods[best_method](s[:24])
    resid_sd = float(np.std(s[24:] - hold_pred))
    forecast_2026[port] = {"monthly_teu": [float(x) for x in pred],
                           "annual_teu": float(pred.sum()),
                           "interval80_annual": [float(pred.sum() - 1.28 * resid_sd * np.sqrt(12)),
                                                 float(pred.sum() + 1.28 * resid_sd * np.sqrt(12))]}
nat_2026 = float(sum(v["annual_teu"] for v in forecast_2026.values()))

# ---------------------------------------------------------- capacity & congestion
cap_by_port = capacity.groupby("port").stated_capacity_teu_per_year.sum()
utilisation = []
for port, cap in cap_by_port.items():
    teu25 = float(port_year.loc[2025, port])
    utilisation.append({"port": port, "throughput_2025_teu": teu25,
                        "stated_capacity_teu": float(cap),
                        "utilisation_pct": 100 * teu25 / cap,
                        "basis": "Published throughput anchor / stated terminal capacity"})
cong = sim[sim.year == 2025].groupby("port").agg(
    berth_occupancy_pct=("berth_occupancy_pct_simulated", "mean"),
    max_berth_occupancy_pct=("berth_occupancy_pct_simulated", "max"),
    dwell_days=("dwell_days_simulated", "mean"),
    max_dwell_days=("dwell_days_simulated", "max"),
    crane_moves_hr=("crane_moves_per_hour_simulated", "mean"),
    truck_turnaround_hr=("truck_turnaround_hours_simulated", "mean")).round(2)
cong["risk_flag"] = np.where((cong.max_berth_occupancy_pct >= 80) | (cong.max_dwell_days >= 6),
                             "Watch: peak-month congestion", "Within simulated thresholds")
# Correlation occupancy vs dwell (simulated, mechanism check)
rho_occ_dwell, p_occ = stats.spearmanr(sim.berth_occupancy_pct_simulated, sim.dwell_days_simulated)

# ---------------------------------------------------------- transshipment shock scenarios
scenarios = []
for drop in [0.10, 0.25, 0.50]:
    lost = a25.transshipment_teu * drop
    scenarios.append({
        "scenario": f"Transshipment falls {int(drop*100)}% from 2025 published level",
        "teu_lost": float(lost),
        "new_total_teu": float(a25.total_teu - lost),
        "total_change_pct": float(-100 * lost / a25.total_teu),
        "revenue_proxy_sar_m": float(lost * 450 / 1e6),  # assumption stated below
        "assumption": "SAR 450 per transshipment TEU handling-revenue proxy (assumption, not a tariff)"})
# Recovery scenario: transshipment share back to 2023 published share on 2025 gateway base.
recovery_teu = a25.gateway_teu / (1 - a23.transshipment_share_pct / 100) - a25.total_teu
scenarios.append({
    "scenario": "Transshipment share recovers to 2023 published share (gateway held at 2025)",
    "teu_lost": float(-recovery_teu), "new_total_teu": float(a25.total_teu + recovery_teu),
    "total_change_pct": float(100 * recovery_teu / a25.total_teu),
    "revenue_proxy_sar_m": float(recovery_teu * 450 / 1e6),
    "assumption": "SAR 450 per transshipment TEU handling-revenue proxy (assumption, not a tariff)"})

# ---------------------------------------------------------- figures (SVG)
def bar_svg(path, labels, values, title, unit="", color="#2dd4bf"):
    W, H, pad_b, pad_t = 640, 360, 64, 34
    mx = max(values) * 1.15
    bw = (W - 40) / len(values)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="sans-serif">',
             f'<rect width="{W}" height="{H}" fill="#0b1c2c"/>',
             f'<text x="20" y="22" fill="#f1f5f9" font-size="15" font-weight="bold">{title}</text>']
    for i, (lab, v) in enumerate(zip(labels, values)):
        h = (H - pad_b - pad_t) * v / mx
        x, y = 20 + i * bw + 5, H - pad_b - h
        parts.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{bw-10:.0f}" height="{h:.0f}" rx="4" fill="{color}"/>')
        parts.append(f'<text x="{x+(bw-10)/2:.0f}" y="{y-6:.0f}" fill="#f1f5f9" font-size="12" text-anchor="middle">{v:,.1f}{unit}</text>')
        for j, w in enumerate(str(lab).split(" ")):
            parts.append(f'<text x="{x+(bw-10)/2:.0f}" y="{H-pad_b+16+j*13:.0f}" fill="#a8bdd1" font-size="11" text-anchor="middle">{w}</text>')
    parts.append("</svg>")
    Path(path).write_text("\n".join(parts), encoding="utf-8")

def line_svg(path, series, title):
    """series: dict label -> (x_labels, values, color)"""
    W, H, pad = 720, 380, 56
    allv = np.concatenate([v for _, v, _ in series.values()])
    lo, hi = allv.min() * 0.92, allv.max() * 1.05
    n = max(len(v) for _, v, _ in series.values())
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="sans-serif">',
             f'<rect width="{W}" height="{H}" fill="#0b1c2c"/>',
             f'<text x="20" y="24" fill="#f1f5f9" font-size="15" font-weight="bold">{title}</text>']
    for k, (lab, (xs, vs, color)) in enumerate(series.items()):
        pts = " ".join(f"{pad + i*(W-2*pad)/(n-1):.0f},{H-pad-(v-lo)/(hi-lo)*(H-2*pad):.0f}"
                       for i, v in enumerate(vs))
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.5"/>')
        parts.append(f'<text x="{pad+k*230}" y="{H-14}" fill="{color}" font-size="12">{lab}</text>')
    xs = next(iter(series.values()))[0]
    for i in range(0, n, max(1, n // 8)):
        parts.append(f'<text x="{pad+i*(W-2*pad)/(n-1):.0f}" y="{H-pad+18}" fill="#a8bdd1" font-size="10" text-anchor="middle">{xs[i]}</text>')
    parts.append("</svg>")
    Path(path).write_text("\n".join(parts), encoding="utf-8")

bar_svg(FIG / "annual_teu_mix.svg", [str(y) for y in ann.year],
        (ann.total_teu / 1e6).round(2).tolist(), "Mawani ports: total TEU by year (millions, published)")
bar_svg(FIG / "transshipment_share.svg", [str(y) for y in ann.year],
        ann.transshipment_share_pct.round(1).tolist(),
        "Transshipment share of Mawani TEU (% , published)", unit="%", color="#fbbf24")
months_lbl = sorted(sim.month.unique())
line_svg(FIG / "monthly_teu_by_port.svg", {
    "Jeddah (simulated layer)": (months_lbl,
        (sim[sim.port == "Jeddah Islamic Port"].sort_values("month").teu_simulated / 1000).tolist(), "#2dd4bf"),
    "Dammam (simulated layer)": (months_lbl,
        (sim[sim.port == "King Abdulaziz Port, Dammam"].sort_values("month").teu_simulated / 1000).tolist(), "#38bdf8"),
    "All other Mawani (simulated)": (months_lbl,
        (sim[~sim.port.isin(["Jeddah Islamic Port", "King Abdulaziz Port, Dammam"])]
         .groupby("month").teu_simulated.sum().sort_index() / 1000).tolist(), "#fbbf24"),
}, "Monthly TEU by port, 2023-2025 (thousands; simulated layer, annual totals published)")
nat_fc = [sum(forecast_2026[p]["monthly_teu"][i] for p in forecast_2026) / 1000 for i in range(12)]
line_svg(FIG / "forecast_2026.svg", {
    "Actual 2025 (simulated layer)": ([f"2025-{m:02d}" for m in range(1, 13)],
        (national.values[24:] / 1000).tolist(), "#a8bdd1"),
    f"Forecast 2026 ({best_method})": ([f"2026-{m:02d}" for m in range(1, 13)], nat_fc, "#2dd4bf"),
}, "National monthly TEU: 2025 vs 2026 forecast (thousands)")
bar_svg(FIG / "port_share_2025.svg",
        ["Jeddah", "Dammam", "Jubail", "Yanbu", "Other"],
        [float(port_share.loc[2025, p]) for p in
         ["Jeddah Islamic Port", "King Abdulaziz Port, Dammam", "Jubail Commercial Port",
          "Yanbu Commercial Port", "Other Mawani ports"]],
        "Share of Mawani TEU 2025 (% ; Jeddah/Dammam published anchors)", unit="%", color="#38bdf8")

# ---------------------------------------------------------- results
results = {
    "published": True,
    "simulated_layer": True,
    "period_published_annual": "2022-2025",
    "cleaning_log": log,
    "kpis": {
        "total_teu_2025": int(a25.total_teu), "total_yoy_2025_pct": float(a25.total_yoy_pct),
        "transshipment_teu_2025": int(a25.transshipment_teu),
        "transshipment_share_2025_pct": float(a25.transshipment_share_pct),
        "transshipment_share_2023_pct": float(a23.transshipment_share_pct),
        "gateway_teu_2025": int(a25.gateway_teu),
        "gateway_growth_2023_2025_pct": float(gateway_2023_2025_growth),
        "transshipment_change_2023_2025_pct": float(trans_2023_2025_change),
        "monthly_trans_share_2025_mean_pct": float(shares.mean() * 100),
        "monthly_trans_share_2025_ci95": share_ci,
        "jeddah_share_2025_pct": jeddah_2025_share,
        "dammam_share_2025_pct": dammam_2025_share,
        "hhi_2025": hhi[2025], "hhi_2023": hhi[2023],
        "peak_month_2025": peak_month, "trough_month_2025": trough_month,
        "forecast_2026_national_teu": nat_2026,
    },
    "annual_table": ann[["year", "total_teu", "imports_teu", "exports_teu", "transshipment_teu",
                         "gateway_teu", "transshipment_share_pct", "total_yoy_pct",
                         "trans_yoy_pct", "gateway_yoy_pct", "residual"]].round(2).to_dict("records"),
    "reconciliation": {
        "annual_residuals": ann.residual.astype(int).tolist(),
        "monthly_2025_sum": monthly_2025_sum, "annual_2025": annual_2025,
        "monthly_vs_annual_diff": annual_2025 - monthly_2025_sum,
        "flagged_months": flagged_months,
        "simulated_annual_diff_vs_published": sim_recon,
    },
    "seasonal_index_2025_published": {int(k): float(v) for k, v in seasonal_index.items()},
    "structural_break": {
        "published_trans_share_pre_2022_23_pct": float(pre_share),
        "published_trans_share_post_2024_25_pct": float(post_share),
        "simulated_jeddah_mannwhitney_p": float(p_break),
        "simulated_jeddah_rank_biserial": float(rank_biserial),
        "simulated_jeddah_trans_share_2023_pct": float(pre.mean() * 100),
        "simulated_jeddah_trans_share_2024_25_pct": float(post.mean() * 100),
    },
    "forecast_eval_holdout_2025": forecast_eval,
    "best_method": best_method,
    "forecast_2026_by_port": forecast_2026,
    "monthly_national_simulated": {"months": months_lbl,
                                   "teu": [int(x) for x in national.values]},
    "monthly_by_port_simulated": {
        p: [int(x) for x in sim[sim.port == p].sort_values("month").teu_simulated]
        for p in sim.port.unique()},
    "port_share_pct": {int(y): {p: float(port_share.loc[y, p]) for p in port_share.columns}
                       for y in port_share.index},
    "utilisation": utilisation,
    "congestion_2025_simulated": cong.reset_index().to_dict("records"),
    "occupancy_dwell_spearman": {"rho": float(rho_occ_dwell), "p": float(p_occ)},
    "scenarios": scenarios,
}
(REPORTS / "results.json").write_text(json.dumps(results, indent=1), encoding="utf-8")

# Dashboard injection
dash = ROOT / "dashboard" / "index.html"
if dash.exists():
    html = dash.read_text(encoding="utf-8")
    html = re.sub(r"/\*DATA_START\*/.*?/\*DATA_END\*/",
                  "/*DATA_START*/\nconst DATA = " + json.dumps(results) + ";\n/*DATA_END*/",
                  html, flags=re.S)
    dash.write_text(html, encoding="utf-8")

print("\n".join(log))
print(f"\n2025 published: {a25.total_teu:,.0f} TEU ({a25.total_yoy_pct:+.1f}% YoY), "
      f"transshipment share {a25.transshipment_share_pct:.1f}% vs {a23.transshipment_share_pct:.1f}% in 2023")
print(f"Gateway 2023->2025 {gateway_2023_2025_growth:+.1f}%; transshipment {trans_2023_2025_change:+.1f}%")
print(f"Jeddah share 2025 {jeddah_2025_share:.1f}%, Dammam {dammam_2025_share:.1f}%, HHI {hhi[2025]:.3f}")
print(f"Best forecast method (2025 hold-out, national): {best_method} "
      f"MAPE {forecast_eval['All Mawani ports (simulated layer)'][best_method]['mape_pct']:.1f}%")
for name, ev in forecast_eval.items():
    print(" ", name, {m: round(v['mape_pct'], 1) for m, v in ev.items()})
print(f"2026 national forecast (simulated layer): {nat_2026:,.0f} TEU")
print("Utilisation:", [(u['port'], round(u['utilisation_pct'], 1)) for u in utilisation])
