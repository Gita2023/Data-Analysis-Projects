"""Saudi Ports Throughput Monitor — data build.

Two layers, kept strictly separate:
1. PUBLISHED data transcribed from Mawani releases as reported by SPA/press
   (annual 2022-2025, monthly 2025 + Jan-Feb 2026, selected 2024 months).
   Every row carries its source. Missing splits stay missing (never imputed).
2. SIMULATED operational layer: monthly by port, Jan 2023-Dec 2025, calibrated
   so annual sums reconcile exactly to the published Mawani annual totals and
   to published Jeddah (2024, 2025) / Dammam (2025) port anchors where available.
   Port shares for other years/ports and all operational metrics (berth
   occupancy, crane productivity, dwell, truck turnaround) are simulation
   assumptions, labelled as such. No real operator data is claimed.

Retrieval date for published figures: 2026-12-20.
"""
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)
OUT = Path(__file__).parent
RETRIEVED = "2026-12-20"

# ---------------------------------------------------------------- published annual
# Mawani-supervised ports. Components sum exactly to total in every year (checked in analysis).
annual = [
    # year, total, imports, exports, transshipment, cargo_tonnes, vessels, source
    (2022, 7534307, 2324684, 2238390, 2971233, 316570515, 11320,
     "Mawani 2023 annual release via Hellenic Shipping News / Maritime Gateway"),
    (2023, 8443746, 2619534, 2586722, 3237490, 300542872, 12130,
     "Mawani 2023 annual release via Hellenic Shipping News / Maritime Gateway"),
    (2024, 7521306, 2981063, 2816059, 1724184, 320784757, 11592,
     "Mawani 2024 annual release via SPA / Argaam (15 Jan 2025)"),
    (2025, 8317235, 3243884, 3146003, 1927348, 242068641, 9508,
     "Mawani 2025 annual release via Argaam / Container News (17 Jan 2026)"),
]
ann = pd.DataFrame(annual, columns=["year", "total_teu", "imports_teu", "exports_teu",
                                    "transshipment_teu", "cargo_tonnes", "vessel_calls", "source"])
ann["scope"] = "Mawani-supervised ports"
ann["retrieved"] = RETRIEVED
ann["note"] = [
    "Kingdom-wide total incl. non-Mawani ports was 10,439,620 TEU (same release)",
    "Kingdom-wide total incl. non-Mawani ports was 11,380,302 TEU (same release)",
    "Cargo tonnage scope as reported; compare 2025 tonnage with care (see README)",
    "Tonnage as reported in 2025 release; scope differs from 2024 release figure — flagged, not reconciled",
]
ann.to_csv(OUT / "published_annual_mawani.csv", index=False)

# ---------------------------------------------------------------- published monthly
# Total + split where the release stated it. NaN = not published in the release
# found, never back-derived. 2025 monthly totals sum to 8,306,639 vs annual
# 8,317,235 (difference 10,596 = 0.13%, release revisions) — reconciliation
# is reported in the analysis, not hidden.
monthly = [
    # month, total, imports, exports, transshipment, source
    ("2024-02", 561484, 266672, 181944, 152868, "Mawani Feb 2024 release via Hellenic Shipping News — components exceed total by 40,000; flagged"),
    ("2024-04", 557681, 217983, 216504, 123194, "Mawani Apr 2024 release via SPA / KSA.com"),
    ("2024-12", 711170, np.nan, np.nan, 158491, "Mawani Dec 2024 in 2025 annual release via Container News"),
    ("2025-01", 723571, np.nan, np.nan, 150295, "Mawani monthly releases compiled by Riyadh Cargo data desk"),
    ("2025-02", 552484, 215735, 215485, 121265, "Mawani monthly releases compiled by Riyadh Cargo data desk"),
    ("2025-03", 700864, 281489, 280438, 138937, "Mawani Mar 2025 splits via Arab News Mar 2026 release comparison"),
    ("2025-04", 625428, 259425, np.nan, np.nan, "Mawani monthly releases compiled by Riyadh Cargo data desk"),
    ("2025-05", 720684, 292223, 279318, 149143, "Mawani May 2025 release via Robban Assafina"),
    ("2025-06", 696839, 263253, 268587, 164999, "Mawani monthly releases compiled by Riyadh Cargo data desk"),
    ("2025-07", 722502, 271738, 275098, 175666, "Mawani monthly releases compiled by Riyadh Cargo data desk"),
    ("2025-08", 750634, 281677, 279550, 189407, "Mawani Aug 2025 release via Robban Assafina"),
    ("2025-09", 654865, 250725, 237349, 166791, "Mawani Sep 2025 release via Robban Assafina"),
    ("2025-10", 709393, 273751, 127844, 179283, "Mawani Oct 2025 release via Robban Assafina — exports as printed leave 128,515 residual; flagged"),
    ("2025-11", 649286, 241494, 245540, 162252, "Mawani monthly releases compiled by Riyadh Cargo data desk"),
    ("2025-12", 800089, np.nan, np.nan, 188995, "Mawani Dec 2025 in annual release via Container News"),
    ("2026-01", 738111, 284375, 269717, 184019, "Mawani Jan 2026 release via Arab News"),
    ("2026-02", 667882, 272210, 240347, 155325, "Mawani Feb 2026 release via Borsat Al Khaleej"),
]
mon = pd.DataFrame(monthly, columns=["month", "total_teu", "imports_teu", "exports_teu",
                                     "transshipment_teu", "source"])
mon["scope"] = "Mawani-supervised ports"
mon["retrieved"] = RETRIEVED
mon.to_csv(OUT / "published_monthly_mawani.csv", index=False)

# ---------------------------------------------------------------- published port anchors & capacity
anchors = [
    ("Jeddah Islamic Port", 2024, 3722865, "Lloyd's List One Hundred Ports 2026 via GCC Freight guide", "Down 33.4% vs 2023 (same source)"),
    ("Jeddah Islamic Port", 2025, 4295874, "Lloyd's List One Hundred Ports 2026 via GCC Freight guide", "Up 15.4% vs 2024 (same source)"),
    ("King Abdulaziz Port, Dammam", 2025, 2581213, "GASTAT-based reporting via Dantful port ranking", "Secondary source; re-verify against Mawani/GASTAT primary release"),
]
anc = pd.DataFrame(anchors, columns=["port", "year", "total_teu", "source", "note"])
anc["retrieved"] = RETRIEVED
anc.to_csv(OUT / "published_port_anchors.csv", index=False)

capacity = [
    ("Jeddah Islamic Port", "RSGT North Container Terminal", 6_200_000, "RSGT company profile", "Stated annual capacity"),
    ("Jeddah Islamic Port", "DP World South Container Terminal", 4_000_000, "DP World / Mawani expansion reporting 2025", "Raised from 1.8M; path to 5M stated"),
    ("King Abdulaziz Port, Dammam", "SGP Terminals 1+2", 3_800_000, "Saudi Global Ports release, 24 Nov 2025", "After Terminal 2 berth expansion; 7.5M programme target"),
]
cap = pd.DataFrame(capacity, columns=["port", "terminal", "stated_capacity_teu_per_year", "source", "note"])
cap["retrieved"] = RETRIEVED
cap.to_csv(OUT / "published_capacity.csv", index=False)

# ---------------------------------------------------------------- simulated operational layer
# Annual port shares of Mawani total. Jeddah 2024/2025 and Dammam 2025 are the
# published anchors above; every other share is a stated simulation assumption.
ports = ["Jeddah Islamic Port", "King Abdulaziz Port, Dammam", "Jubail Commercial Port",
         "Yanbu Commercial Port", "Other Mawani ports"]
share_assumptions = {
    2023: [0.620, 0.240, 0.070, 0.030, 0.040],   # assumption: pre-disruption Red Sea weight
    2024: [3722865 / 7521306, 0.310, 0.100, 0.040, None],  # Jeddah anchored
    2025: [4295874 / 8317235, 2581213 / 8317235, 0.090, 0.035, None],  # Jeddah+Dammam anchored
}
for y, s in share_assumptions.items():
    s[-1] = 1 - sum(x for x in s[:-1] if x is not None)
    assert abs(sum(s) - 1) < 1e-6, (y, s)

# Transshipment intensity by port (share of that port's TEU), assumption shaped by
# the published national collapse 38.3% (2023) -> 22.9% (2024) -> 23.2% (2025);
# rescaled each year so port transshipment sums to the published national total.
trans_intensity = {
    2023: [0.52, 0.10, 0.15, 0.10, 0.15],
    2024: [0.34, 0.08, 0.12, 0.08, 0.12],
    2025: [0.34, 0.09, 0.13, 0.09, 0.13],
}
# Seasonal weights: pre-Ramadan import build, summer peak, White Friday/Q4 peak, Feb trough.
season = np.array([1.02, 0.86, 1.04, 0.96, 1.05, 1.00, 1.04, 1.08, 0.98, 1.03, 0.97, 1.10])
# Red Sea disruption ramp: Jeddah monthly factor falls through H1 2024, partial recovery 2025.
jeddah_ramp = {2023: np.ones(12),
               2024: np.array([0.92, 0.84, 0.78, 0.76, 0.78, 0.82, 0.86, 0.90, 0.92, 0.95, 0.98, 1.02]),
               2025: np.linspace(1.00, 1.08, 12)}
dammam_ramp = {2023: np.ones(12),
               2024: np.linspace(0.94, 1.08, 12),   # Gulf diversion gain
               2025: np.linspace(1.02, 1.00, 12)}

rows = []
for _, a in ann[ann.year >= 2023].iterrows():
    y = int(a.year)
    for pi, port in enumerate(ports):
        annual_port_teu = a.total_teu * share_assumptions[y][pi]
        w = season * rng.lognormal(0, 0.035, 12)
        if pi == 0:
            w = w * jeddah_ramp[y]
        if pi == 1:
            w = w * dammam_ramp[y]
        monthly_teu = annual_port_teu * w / w.sum()
        for m in range(12):
            rows.append({"month": f"{y}-{m+1:02d}", "year": y, "port": port,
                         "teu_simulated": monthly_teu[m]})
sim = pd.DataFrame(rows)

# Transshipment by port-month, rescaled to published annual transshipment total.
sim["trans_raw"] = [r.teu_simulated * trans_intensity[r.year][ports.index(r.port)]
                    for r in sim.itertuples()]
for y in [2023, 2024, 2025]:
    target = ann.loc[ann.year == y, "transshipment_teu"].iloc[0]
    mask = sim.year == y
    sim.loc[mask, "transshipment_teu_simulated"] = sim.loc[mask, "trans_raw"] * target / sim.loc[mask, "trans_raw"].sum()
sim = sim.drop(columns="trans_raw")
sim["gateway_teu_simulated"] = sim.teu_simulated - sim.transshipment_teu_simulated

# Operational metrics (all simulated): utilisation pressure drives occupancy/dwell.
cap_map = {"Jeddah Islamic Port": 10_200_000, "King Abdulaziz Port, Dammam": 3_800_000,
           "Jubail Commercial Port": 1_400_000, "Yanbu Commercial Port": 700_000,
           "Other Mawani ports": 1_200_000}  # last three: simulation assumptions only
sim["capacity_teu_year_assumed"] = sim.port.map(cap_map)
util = sim.teu_simulated * 12 / sim.capacity_teu_year_assumed
sim["berth_occupancy_pct_simulated"] = np.clip(28 + 62 * util + rng.normal(0, 3.5, len(sim)), 18, 96).round(1)
sim["crane_moves_per_hour_simulated"] = np.clip(31 - 9 * util + rng.normal(0, 1.6, len(sim)), 14, 36).round(1)
sim["dwell_days_simulated"] = np.clip(2.6 + 5.2 * util ** 2 + rng.normal(0, 0.45, len(sim)), 1.8, 11).round(2)
sim["truck_turnaround_hours_simulated"] = np.clip(0.9 + 2.4 * util ** 2 + rng.normal(0, 0.22, len(sim)), 0.6, 5.5).round(2)
sim["vessel_calls_simulated"] = np.maximum(4, np.round(sim.teu_simulated / rng.normal(2600, 260, len(sim)))).astype(int)
sim["teu_simulated"] = sim.teu_simulated.round().astype(int)
sim["transshipment_teu_simulated"] = sim.transshipment_teu_simulated.round().astype(int)
sim["gateway_teu_simulated"] = sim.teu_simulated - sim.transshipment_teu_simulated
sim["data_layer"] = "SIMULATED operational layer calibrated to published annual totals"

# Documented messy rows for the cleaning step: 3 duplicates, 2 missing dwell, 1 TEU x10 typo.
messy = pd.concat([sim, sim.sample(3, random_state=7)], ignore_index=True)
messy.loc[messy.sample(2, random_state=11).index, "dwell_days_simulated"] = np.nan
typo_idx = messy[(messy.port == "Yanbu Commercial Port") & (messy.month == "2024-06")].index[0]
messy.loc[typo_idx, "teu_simulated"] *= 10
messy = messy.sample(frac=1, random_state=3).reset_index(drop=True)
messy.to_csv(OUT / "port_month_simulated.csv", index=False)

print(f"Published annual rows: {len(ann)} (2022-2025)")
print(f"Published monthly rows: {len(mon)}")
print(f"Simulated port-months: {len(sim)} clean design, {len(messy)} raw with documented mess")
for y in [2023, 2024, 2025]:
    s = sim[sim.year == y].teu_simulated.sum()
    t = ann.loc[ann.year == y, "total_teu"].iloc[0]
    print(f"  {y} simulated sum {s:,} vs published {t:,} (diff {s-t:,})")
