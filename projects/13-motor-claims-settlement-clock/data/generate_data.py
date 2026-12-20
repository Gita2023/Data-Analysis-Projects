"""Generate the SIMULATED motor claims operations layer (seed 42).

12,000 fictional claims for one unnamed Saudi motor insurer, accidents
Jan 2024 - Dec 2025, followed to 31 Jan 2026. This is not any real
insurer's data. The process is operations only: where a claim waits
between accident, first notification (FNOL), document completion,
inspection, estimate, approval, workshop queue, parts wait, repair and
payment. No driver characteristics are generated and nothing here is a
fraud, underwriting or pricing model.

Causal structure (stated assumptions, see data/README.md):
  inspection capacity + Ramadan working patterns -> inspection wait
  evidence completeness at inspection -> estimate revisions (rework)
  amount band + revision loops -> estimate approval delay
  workshop capacity tier + region + summer load -> workshop queue
  parts availability (in stock / regional / import) -> parts wait
  severity + supplementary claims -> repair duration
Documented messy data is injected at the end (duplicates, category
variants, x10 amount typos, swapped timestamps, missing values) so the
cleaning step in notebooks/analysis.py has real work to log.
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
OUT = Path(__file__).resolve().parent
N = 12_000
START = pd.Timestamp("2024-01-01")
END = pd.Timestamp("2025-12-31")
FOLLOW_UP_END = pd.Timestamp("2026-01-31")

# --- Accident dates: monthly volume weights (summer peak, Ramadan dip) ---
months = pd.period_range("2024-01", "2025-12", freq="M")
# Ramadan approx: 11 Mar-9 Apr 2024, 1-29 Mar 2025. Summer: Jun-Aug.
month_weight = []
for m in months:
    w = 1.0
    if m.month in (6, 7, 8):
        w *= 1.18          # summer travel / heat
    if (m.year, m.month) in ((2024, 3), (2025, 3)):
        w *= 0.88          # Ramadan: fewer daytime trips
    if m.month == 12:
        w *= 1.06
    w *= 1.0 + 0.004 * (m.year - 2024) * 12 + 0.002 * (m.month - 1)  # growth
    month_weight.append(w)
month_weight = np.array(month_weight)
month_weight /= month_weight.sum()
month_idx = rng.choice(len(months), size=N, p=month_weight)
accident = np.array([
    months[i].start_time + pd.Timedelta(days=int(rng.integers(0, months[i].days_in_month)),
                                        hours=int(rng.integers(0, 24)))
    for i in month_idx
], dtype="datetime64[ns]")
acc = pd.Series(accident)
is_ramadan = ((acc.dt.year == 2024) & (acc.dt.month == 3)) | \
             ((acc.dt.year == 2025) & (acc.dt.month == 3))
is_summer = acc.dt.month.isin([6, 7, 8])

# --- Claim mix ---
claim_type = rng.choice(
    ["own_damage", "third_party_property", "total_loss", "glass"],
    size=N, p=[0.42, 0.38, 0.07, 0.13])
region = rng.choice(["Riyadh", "Jeddah", "Dammam", "Other"],
                    size=N, p=[0.38, 0.24, 0.16, 0.22])
channel = np.empty(N, dtype=object)
for t, probs in {
    "own_damage": [0.38, 0.22, 0.14, 0.26],
    "third_party_property": [0.24, 0.18, 0.12, 0.46],
    "total_loss": [0.30, 0.30, 0.22, 0.18],
    "glass": [0.52, 0.20, 0.10, 0.18],
}.items():  # app, call_centre, branch, najm
    m = claim_type == t
    channel[m] = rng.choice(["app", "call_centre", "branch", "najm"],
                            size=m.sum(), p=probs)
workshop_tier = rng.choice(["dealer", "approved_network", "independent"],
                           size=N, p=[0.30, 0.45, 0.25])
settlement_route = np.where(
    claim_type == "total_loss", "total_loss_payout",
    np.where(rng.random(N) < np.where(claim_type == "third_party_property", 0.38, 0.16),
             "cash", "repair"))
settlement_route = np.where(claim_type == "glass", "repair", settlement_route)

# Claim amount (SAR): severity by type; band derived in analysis.
amount_mu = {"glass": 7.0, "own_damage": 9.0,
             "third_party_property": 8.8, "total_loss": 11.0}
claim_amount = np.exp(rng.normal(
    [amount_mu[t] for t in claim_type], 0.65)).round(0)
claim_amount = np.clip(claim_amount, 300, 220_000)

# Parts availability: dealer networks stock more; glass/total loss differ.
parts_p = {"dealer": [0.55, 0.30, 0.15],
           "approved_network": [0.42, 0.36, 0.22],
           "independent": [0.30, 0.38, 0.32]}
parts_availability = np.empty(N, dtype=object)
for tier, probs in parts_p.items():
    m = workshop_tier == tier
    parts_availability[m] = rng.choice(["in_stock", "regional", "import"],
                                       size=m.sum(), p=probs)
parts_availability = np.where(claim_type == "glass", "in_stock", parts_availability)

# Inspection evidence completeness: Najm/app photo evidence helps;
# branch paper files are weakest. Drives rework downstream.
evidence_p = {"najm": 0.86, "app": 0.80, "call_centre": 0.66, "branch": 0.60}
evidence_complete = rng.random(N) < np.array([evidence_p[c] for c in channel])

def logn(median, sigma=0.55, size=N):
    return rng.lognormal(np.log(median), sigma, size)

# --- Stage durations (days, fractional; timestamps rounded to hours) ---
# 1. Accident -> FNOL: Najm reports at scene; branch is slowest.
fnol_median = {"najm": 0.3, "app": 0.8, "call_centre": 1.2, "branch": 2.4}
d_fnol = logn(1.0, 0.7) * np.array([fnol_median[c] for c in channel])
d_fnol = np.where(claim_type == "glass", d_fnol * 1.6, d_fnol)  # reported late

# 2. FNOL -> documents complete: incomplete files loop back to claimant.
docs_incomplete = rng.random(N) < np.where(evidence_complete, 0.18, 0.46)
d_docs = logn(0.7, 0.6) + np.where(docs_incomplete, logn(4.5, 0.6), 0)
d_docs = np.where(channel == "najm", d_docs * 0.55, d_docs)

# 3. Inspection wait (FNOL -> inspection done): inspector capacity by
#    region, Ramadan shorter hours, monthly volume pressure.
region_capacity = {"Riyadh": 1.25, "Jeddah": 1.10, "Dammam": 1.0, "Other": 1.45}
insp_median = np.array([region_capacity[r] for r in region]) * 1.7
insp_median = np.where(is_ramadan, insp_median * 1.55, insp_median)
insp_median = np.where(is_summer, insp_median * 1.20, insp_median)
insp_median = np.where(claim_type == "glass", insp_median * 0.35, insp_median)
insp_median = np.where(claim_type == "total_loss", insp_median * 1.5, insp_median)
d_inspection_wait = logn(1.0, 0.6) * insp_median
inspection_capacity_util = np.clip(
    0.72 + 0.10 * is_summer + 0.13 * is_ramadan
    + np.array([0.06 if r == "Riyadh" else 0.03 if r == "Other" else 0.0
                for r in region]) + rng.normal(0, 0.05, N), 0.4, 1.15).round(3)

# 4. Inspection -> estimate submitted: workshop estimating capacity.
est_median = {"dealer": 1.4, "approved_network": 1.1, "independent": 1.9}
d_estimate = logn(1.0, 0.55) * np.array([est_median[t] for t in workshop_tier])
d_estimate = np.where(claim_type == "glass", d_estimate * 0.3, d_estimate)

# 5. Estimate approval, with revision rework loops. Incomplete evidence
#    and large amounts trigger revisions; each loop adds a round trip.
revision_p = np.where(evidence_complete, 0.14, 0.42)
revision_p = revision_p + np.where(claim_amount > 30_000, 0.18, 0.0)
revision_p = np.where(claim_type == "glass", 0.04, revision_p)
estimate_revisions = (rng.random(N) < revision_p).astype(int) + \
    (rng.random(N) < revision_p * 0.35).astype(int)
d_approval = logn(1.6, 0.6) * np.where(claim_amount > 30_000, 1.7, 1.0)
d_approval = d_approval * np.where(channel == "app", 0.75, 1.0)
d_approval = d_approval + estimate_revisions * logn(3.2, 0.5)
d_approval = np.where(claim_type == "glass", d_approval * 0.35, d_approval)
d_approval = np.where(is_ramadan, d_approval * 1.25, d_approval)

# 6. Workshop queue (approval -> workshop start), repair route only.
queue_median = {"dealer": 4.2, "approved_network": 2.6, "independent": 1.6}
d_queue = logn(1.0, 0.65) * np.array([queue_median[t] for t in workshop_tier])
d_queue = d_queue * np.where(is_summer, 1.35, 1.0)
d_queue = d_queue * np.array([1.25 if r == "Riyadh" else 1.15 if r == "Other" else 1.0
                              for r in region])
d_queue = np.where(claim_type == "glass", d_queue * 0.25, d_queue)
workshop_queue_at_entry = np.clip(
    rng.poisson(np.where(workshop_tier == "dealer", 26,
                np.where(workshop_tier == "approved_network", 18, 11))
                * np.where(is_summer, 1.3, 1.0)), 0, 80)

# 7. Parts wait (inside workshop stay, before repair can finish).
parts_median = {"in_stock": 0.4, "regional": 4.5, "import": 12.0}
d_parts = logn(1.0, 0.6) * np.array([parts_median[p] for p in parts_availability])
d_parts = np.where(claim_type == "glass", d_parts * 0.2, d_parts)

# 8. Repair duration, with supplementary-claim rework.
supplementary = (rng.random(N) < np.where(evidence_complete, 0.07, 0.20)
                 + np.where(claim_amount > 30_000, 0.08, 0.0))
supplementary = supplementary & (settlement_route == "repair")
severity_days = np.clip(np.log1p(claim_amount) - 7.5, 0.4, 4.5)
d_repair = logn(1.0, 0.5) * (1.6 * severity_days)
d_repair = d_repair * np.where(workshop_tier == "dealer", 1.15, 1.0)
d_repair = d_repair + np.where(supplementary, logn(4.0, 0.5), 0)
d_repair = np.where(claim_type == "glass", logn(0.5, 0.4), d_repair)

# 9. Payment after repair / approval (cash and total loss skip workshop).
d_payment = logn(2.2, 0.6) * np.where(claim_amount > 30_000, 1.5, 1.0)
d_payment = np.where(settlement_route == "cash", d_payment * 0.8, d_payment)

# --- Assemble timestamps ---
def add_days(base, days):
    return base + pd.to_timedelta(np.round(days * 24) / 24, unit="D")

fnol = add_days(acc, d_fnol)
docs_complete = add_days(fnol, d_docs)
inspection_scheduled = add_days(fnol, d_inspection_wait * 0.45)
inspection_done = add_days(fnol, d_inspection_wait)
estimate_submitted = add_days(inspection_done, d_estimate)
estimate_approved = add_days(estimate_submitted, d_approval)
is_repair = settlement_route == "repair"
workshop_start = add_days(estimate_approved, np.where(is_repair, d_queue, np.nan))
parts_ready = add_days(workshop_start, np.where(is_repair, d_parts, np.nan))
repair_done = add_days(parts_ready, np.where(is_repair, d_repair, np.nan))
payment_base = pd.Series(np.where(is_repair, repair_done, estimate_approved))
payment = add_days(payment_base, d_payment)

# Open (censored) claims: not yet paid by follow-up end.
is_open = payment > FOLLOW_UP_END
status = np.where(is_open, "open", "settled")

df = pd.DataFrame({
    "claim_id": [f"MC-{i:05d}" for i in range(1, N + 1)],
    "claim_type": claim_type,
    "region": region,
    "channel": channel,
    "workshop_tier": workshop_tier,
    "settlement_route": settlement_route,
    "parts_availability": parts_availability,
    "evidence_complete": evidence_complete,
    "docs_incomplete_at_fnol": docs_incomplete,
    "estimate_revisions": estimate_revisions,
    "supplementary_claim": supplementary,
    "claim_amount_sar": claim_amount,
    "inspection_capacity_util": inspection_capacity_util,
    "workshop_queue_at_entry": workshop_queue_at_entry,
    "accident_ts": acc,
    "fnol_ts": fnol,
    "docs_complete_ts": docs_complete,
    "inspection_scheduled_ts": inspection_scheduled,
    "inspection_done_ts": inspection_done,
    "estimate_submitted_ts": estimate_submitted,
    "estimate_approved_ts": estimate_approved,
    "workshop_start_ts": workshop_start,
    "parts_ready_ts": parts_ready,
    "repair_done_ts": repair_done,
    "payment_ts": payment.where(~is_open, pd.NaT),
    "status": status,
    "follow_up_end": FOLLOW_UP_END,
})
for c in [c for c in df.columns if c.endswith("_ts")]:
    df[c] = pd.to_datetime(df[c]).dt.strftime("%Y-%m-%d %H:%M")

# --- Documented messy data (cleaning must log and fix these) ---
messy = df.copy()
# Category variants: case / whitespace / synonyms.
idx = rng.choice(N, 260, replace=False)
messy.loc[idx[:90], "region"] = messy.loc[idx[:90], "region"].str.lower()
messy.loc[idx[90:150], "region"] = messy.loc[idx[90:150], "region"] + " "
messy.loc[idx[150:210], "channel"] = messy.loc[idx[150:210], "channel"].replace(
    {"call_centre": "call center", "app": "mobile_app"})
messy.loc[idx[210:], "claim_type"] = messy.loc[idx[210:], "claim_type"].replace(
    {"third_party_property": "third-party property", "own_damage": "own damage"})
# Missing values.
messy.loc[rng.choice(N, 140, replace=False), "workshop_tier"] = np.nan
messy.loc[rng.choice(N, 90, replace=False), "channel"] = np.nan
messy.loc[rng.choice(N, 60, replace=False), "parts_availability"] = np.nan
# x10 amount typos.
cand = messy.index[messy.claim_amount_sar > 25_000]
idx = rng.choice(cand, 45, replace=False)
messy.loc[idx, "claim_amount_sar"] = messy.loc[idx, "claim_amount_sar"] * 10
# Swapped repair_done / payment timestamps (settled repair claims).
cand = messy[(messy.status == "settled") & (messy.settlement_route == "repair")].index
idx = rng.choice(cand, 35, replace=False)
messy.loc[idx, ["repair_done_ts", "payment_ts"]] = \
    messy.loc[idx, ["payment_ts", "repair_done_ts"]].values
# Duplicate rows.
dup = messy.sample(40, random_state=7)
messy = pd.concat([messy, dup], ignore_index=True)
messy = messy.sample(frac=1.0, random_state=11).reset_index(drop=True)

messy.to_csv(OUT / "motor_claims_simulated.csv", index=False)
print(f"SIMULATED claims written: {len(messy)} rows "
      f"({N} claims + 40 injected duplicates), "
      f"open at follow-up end: {int(is_open.sum())}")
print(messy.claim_type.value_counts().to_dict())
