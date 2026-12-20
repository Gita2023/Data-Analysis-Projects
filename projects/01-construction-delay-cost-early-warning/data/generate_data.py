"""
Generate the SIMULATED Saudi construction portfolio for Project 01.

SIMULATED DATA — no real company, contractor or project is represented.
The generation rules encode plausible mechanisms from construction practice
(change orders, RFIs, NCRs/rework, material and payment delays extend
duration and cost) plus noise, so relationships must be discovered by the
analysis rather than read off the generator.

Benchmarking: intercepts are calibrated so the portfolio roughly matches
published Saudi findings cited in the project README (about 64% of projects
exceeding planned time and 53% exceeding planned cost in a 2025 study of
222 projects). This is a plausibility benchmark, not a claim that the
simulated portfolio reproduces that study.

Messy-data realism (documented, handled in notebooks/analysis.py):
- a few missing values in inspection_pass_rate and payment_delay_days
- 3 exact duplicate rows appended
- 1 contract-value outlier (extra zero typed) to exercise validation

Fixed seed: re-running produces the identical CSV.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_PROJECTS = 160
OUT = Path(__file__).resolve().parent / "projects_simulated.csv"

REGIONS = ["Riyadh", "Jeddah", "Dammam/Eastern", "Makkah", "Madinah", "Other"]
REGION_P = [0.34, 0.20, 0.18, 0.12, 0.08, 0.08]

SECTORS = [
    "Residential villas",
    "Commercial",
    "Infrastructure",
    "Healthcare",
    "Education",
    "Industrial",
]
SECTOR_P = [0.28, 0.22, 0.20, 0.10, 0.10, 0.10]
# Typical contract value (SAR millions, lognormal median) and planned
# duration (days, median) by sector — order-of-magnitude realism only.
SECTOR_VALUE_M = {
    "Residential villas": 18,
    "Commercial": 45,
    "Infrastructure": 90,
    "Healthcare": 120,
    "Education": 35,
    "Industrial": 70,
}
SECTOR_DURATION = {
    "Residential villas": 420,
    "Commercial": 540,
    "Infrastructure": 720,
    "Healthcare": 900,
    "Education": 480,
    "Industrial": 600,
}
# Sector complexity adds delay pressure (healthcare/infrastructure hardest).
SECTOR_COMPLEXITY = {
    "Residential villas": -0.02,
    "Commercial": 0.00,
    "Infrastructure": 0.05,
    "Healthcare": 0.08,
    "Education": -0.01,
    "Industrial": 0.02,
}

CONTRACTOR_SIZES = ["Small", "Medium", "Large"]
CONTRACTOR_P = [0.35, 0.40, 0.25]
CONTRACTOR_EFFECT = {"Small": 0.05, "Medium": 0.0, "Large": -0.04}

PROCUREMENT = ["Design-bid-build", "Design-build", "Cost-plus", "Framework"]
PROCUREMENT_P = [0.45, 0.30, 0.10, 0.15]
PROCUREMENT_EFFECT = {
    "Design-bid-build": 0.03,
    "Design-build": -0.02,
    "Cost-plus": 0.01,
    "Framework": -0.03,
}


def generate(n: int = N_PROJECTS, seed: int = SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    region = rng.choice(REGIONS, size=n, p=REGION_P)
    sector = rng.choice(SECTORS, size=n, p=SECTOR_P)
    contractor = rng.choice(CONTRACTOR_SIZES, size=n, p=CONTRACTOR_P)
    procurement = rng.choice(PROCUREMENT, size=n, p=PROCUREMENT_P)

    value_median = np.array([SECTOR_VALUE_M[s] for s in sector], dtype=float)
    contract_value = np.round(
        rng.lognormal(mean=np.log(value_median), sigma=0.65) * 1_000_000, -3
    )
    duration_median = np.array([SECTOR_DURATION[s] for s in sector], dtype=float)
    planned_duration = np.round(
        rng.lognormal(mean=np.log(duration_median), sigma=0.35)
    ).astype(int)
    planned_cost = np.round(contract_value * rng.uniform(0.88, 0.97, size=n), -3)

    complexity = np.array([SECTOR_COMPLEXITY[s] for s in sector])
    contractor_eff = np.array([CONTRACTOR_EFFECT[c] for c in contractor])
    procurement_eff = np.array([PROCUREMENT_EFFECT[p] for p in procurement])
    # Latent project difficulty drives several early indicators together,
    # as in real portfolios (hard projects generate more RFIs, NCRs, changes).
    difficulty = rng.normal(0, 1, size=n)

    scale = np.sqrt(contract_value / 50_000_000)  # bigger projects, more events
    design_changes = rng.poisson(np.clip(3 + 2.2 * scale + 1.2 * difficulty, 0.3, None))
    change_orders = rng.poisson(
        np.clip(1.5 + 0.45 * design_changes + 0.8 * difficulty, 0.2, None)
    )
    rfi_count = rng.poisson(np.clip(18 + 14 * scale + 7 * difficulty, 2, None))
    ncr_count = rng.poisson(np.clip(4 + 3 * scale + 2.2 * difficulty, 0.3, None))
    inspection_pass = np.clip(
        rng.normal(0.88 - 0.035 * difficulty - 0.004 * ncr_count, 0.045), 0.55, 0.99
    )
    material_delay = np.round(
        rng.gamma(shape=2.0, scale=9 + 5 * np.clip(difficulty, 0, None))
    ).astype(int)
    labour_shortage = (rng.random(n) < 1 / (1 + np.exp(-(-0.9 + 0.55 * difficulty)))).astype(int)
    weather_delay = np.round(rng.gamma(shape=1.6, scale=4.5, size=n)).astype(int)
    payment_delay = np.round(
        rng.gamma(shape=2.2, scale=11 + 6 * np.clip(difficulty, 0, None))
    ).astype(int)

    # --- Schedule outcome -------------------------------------------------
    # Intercept calibrated so roughly 64% of projects finish late.
    # Driver terms are centred on typical values so the intercept carries
    # the portfolio-average delay; slopes carry the causal structure.
    delay_pct = (
        0.06
        + complexity
        + contractor_eff
        + procurement_eff
        + 0.011 * (change_orders - 5)
        + 0.0045 * (design_changes - 6)
        + 0.0011 * (rfi_count - 35)
        + 0.006 * (ncr_count - 8)
        - 0.28 * (inspection_pass - 0.88)
        + 0.0016 * (material_delay - 25)
        + 0.055 * (labour_shortage - 0.3)
        + 0.0012 * (weather_delay - 7)
        + 0.0011 * (payment_delay - 30)
        + rng.normal(0, 0.09, size=n)
    )
    delay_pct = np.clip(delay_pct, -0.10, 0.90)
    actual_duration = np.maximum(
        30, np.round(planned_duration * (1 + delay_pct)).astype(int)
    )
    delay_days = actual_duration - planned_duration
    delay_pct = delay_days / planned_duration  # exact, from rounded days

    # --- Cost outcome ------------------------------------------------------
    # Intercept calibrated so roughly 53% of projects exceed planned cost.
    cost_overrun_pct = (
        0.005
        + 0.42 * delay_pct
        + 0.009 * (change_orders - 5)
        + 0.0035 * (ncr_count - 8)
        + 0.0009 * (material_delay - 25)
        + 0.0007 * (payment_delay - 30)
        + rng.normal(0, 0.055, size=n)
    )
    cost_overrun_pct = np.clip(cost_overrun_pct, -0.12, 0.75)
    actual_cost = np.round(planned_cost * (1 + cost_overrun_pct), -3)
    cost_overrun_pct = (actual_cost - planned_cost) / planned_cost

    # --- Midpoint (early-warning) indicators -------------------------------
    # Progress at planned midpoint: projects heading late are already behind.
    progress_mid = np.clip(
        50 - 34 * np.clip(delay_pct, -0.05, None) + rng.normal(0, 4.5, size=n),
        12,
        68,
    )
    spi_mid = np.round(progress_mid / 50.0, 3)  # earned/planned progress
    cpi_mid = np.round(
        np.clip(1 - 0.55 * cost_overrun_pct + rng.normal(0, 0.035, size=n), 0.6, 1.25),
        3,
    )

    df = pd.DataFrame(
        {
            "project_id": [f"SIM-{i + 1:03d}" for i in range(n)],
            "region": region,
            "sector": sector,
            "contractor_size": contractor,
            "procurement_type": procurement,
            "contract_value_sar": contract_value.astype(int),
            "planned_duration_days": planned_duration,
            "actual_duration_days": actual_duration,
            "delay_days": delay_days,
            "delay_pct": np.round(delay_pct, 4),
            "planned_cost_sar": planned_cost.astype(int),
            "actual_cost_sar": actual_cost.astype(int),
            "cost_overrun_pct": np.round(cost_overrun_pct, 4),
            "design_changes_count": design_changes,
            "change_orders_count": change_orders,
            "rfi_count": rfi_count,
            "ncr_count": ncr_count,
            "inspection_pass_rate": np.round(inspection_pass, 3),
            "material_delay_days": material_delay,
            "labour_shortage_flag": labour_shortage,
            "weather_delay_days": weather_delay,
            "payment_delay_days": payment_delay,
            "progress_pct_at_midpoint": np.round(progress_mid, 1),
            "spi_at_midpoint": spi_mid,
            "cpi_at_midpoint": cpi_mid,
        }
    )
    df["on_time_flag"] = (df["delay_days"] <= 0).astype(int)
    df["over_budget_flag"] = (df["cost_overrun_pct"] > 0).astype(int)
    df["severe_delay_flag"] = (df["delay_pct"] > 0.20).astype(int)
    df["risk_label"] = pd.cut(
        df["delay_pct"],
        bins=[-1, 0, 0.10, 0.20, 1],
        labels=["On time", "Minor delay", "Moderate delay", "Severe delay"],
    ).astype(str)

    # --- Documented messy-data realism -------------------------------------
    messy = df.copy()
    messy.loc[rng.choice(n, size=5, replace=False), "inspection_pass_rate"] = np.nan
    messy.loc[rng.choice(n, size=4, replace=False), "payment_delay_days"] = np.nan
    # One typed extra zero on contract value (validation should flag it).
    messy.loc[messy["contract_value_sar"].idxmax(), "contract_value_sar"] *= 10
    # Three exact duplicate rows appended (de-duplication should remove them).
    messy = pd.concat([messy, messy.iloc[[3, 41, 97]]], ignore_index=True)
    return messy


def main() -> None:
    df = generate()
    df.to_csv(OUT, index=False)
    clean = df.drop_duplicates(subset="project_id")
    print("SIMULATED DATA — no real company or project is represented.")
    print(f"Wrote {OUT}  rows={len(df)} (incl. 3 duplicates), columns={len(df.columns)}")
    print(
        "Benchmark check (de-duplicated): "
        f"late={100 * (clean['delay_days'] > 0).mean():.1f}%  "
        f"over budget={100 * clean['over_budget_flag'].mean():.1f}%  "
        f"severe delay (>20%)={100 * clean['severe_delay_flag'].mean():.1f}%"
    )


if __name__ == "__main__":
    main()
