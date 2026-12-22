"""Project 6 analysis: Saudi Private-Sector Workforce Composition & Saudization — Published Aggregates (FULLY REAL DATA).

Problem-first decision brief built through every analysis stage:
Problem -> Data -> Cleaning -> EDA -> Statistics -> Modelling/evaluation ->
Dashboard -> Recommendation. Every number comes from
data/published_aggregates.csv: published Saudi public aggregates, one source
URL per row, primary/secondary and press-only flags. There is no simulated
layer. Statistics are pure-stdlib and deterministic (bootstrap seed 42);
small-n guards return nulls instead of invented p-values. Sources and
limitations sit at the end of the dashboard, after the decision.
Outputs: reports/results.json, reports/figures/*.svg, dashboard/index.html.
Run: python notebooks/analysis.py
"""
import csv
import html
import json
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TITLE = 'Saudi Private-Sector Workforce Composition & Saudization — Published Aggregates'
HEADLINE = 'Register-based (GOSI) private-sector employment reached 12,256,541 in Q2 2025, of which Saudis were 2,461,907 — a derived Saudi share of about 20.1% — even as HRSD reported 2.5 million Saudis in the private sector during 2025; headcount growth and share are different questions because non-Saudi employment grew too.'
PROBLEM = 'A Saudi employer reads "2.5 million Saudis in the private sector" and assumes Saudization is getting easier. But the denominator is growing faster: non-Saudi registered employment added about 1.28 million in five quarters. Hiring plans built on headcount headlines miss the share arithmetic that Nitaqat-style ratios actually judge.'
DECISION = "Plan Saudization on composition arithmetic, not headcount headlines: track Saudi and non-Saudi denominators together, by sex and occupation where published, and verify the firm's own ratio from its GOSI/Nitaqat records — public aggregates set context, not compliance."
KPIS = [{'value': '12.26m', 'label': 'Registered private-sector workers, Q2 2025', 'note': 'Up from 10.83m in Q1 2024'}, {'value': '20.1%', 'label': 'Derived Saudi share, Q2 2025', 'note': 'Down from 21.4% in Q1 2024 despite Saudi growth'}, {'value': '9.8%', 'label': 'Of net job growth was Saudi', 'note': '+139k Saudi vs +1,284k non-Saudi over 5 quarters'}, {'value': '41.4% vs 4.6%', 'label': 'Female share: Saudi vs non-Saudi workers', 'note': 'Q2 2025 — two very different labour pools'}]
FINDINGS = ['Saudi registered employment grew about +30,343 per quarter (OLS, 95% CI +20,873 to +39,812, p=0.001, R²=0.95, n=6) — real, steady growth, annualising to roughly +4.8% CAGR over the five quarters.', 'Non-Saudi employment grew about nine times faster in absolute terms: +274,889 per quarter (p<0.001, R²=0.97), roughly +11.9% annualised — so the Saudi share fell about -0.28 pp per quarter (95% CI -0.42 to -0.14, p=0.005).', 'Mann-Kendall confirms the share decline is monotone in rank terms (tau=-0.87, p=0.024; Spearman rho=-0.94), with only the last quarter ticking up (19.9% to 20.1%).', 'Saudi and non-Saudi headcounts correlate strongly (Pearson r=0.96, Fisher 95% CI 0.66 to 1.00, n=6) — but both simply trend up together; the share, not the correlation, is the decision variable.', 'Quarterly increments differ starkly by nationality (Mann-Whitney on 5 increments each: U=3, exact p=0.056, rank-biserial -0.76): the typical non-Saudi quarterly gain dwarfs the Saudi gain.', "Composition by sex is a different labour market: 41.4% of Saudi registered workers are female vs 4.6% of non-Saudi (chi-square Cramer's V=0.45, a large association) — Saudization hiring draws on a far more gender-balanced pool.", 'Bootstrap 95% CI for the mean Saudi share across the six quarters is roughly 20.1% to 21.0% (seed 42) — a level summary; the trend (-0.28 pp/quarter) is what planning must beat.']
RECOMMENDATIONS = ['Set Saudization targets as a share with an explicit denominator forecast: at recent trends, standing still on share requires Saudi hiring to grow roughly with total headcount (~+10% annualised), not at the recent +4.8%.', "Track the firm's own GOSI/Nitaqat ratio monthly by sex and occupation; public aggregates cannot certify compliance or a Nitaqat band.", 'Use the occupation mix (professionals are the largest Saudi group, about 985k) to target roles where Saudi supply is demonstrably deep, and treat scarce occupations as longer-lead hiring.', 'Design Saudi hiring channels for a gender-balanced pool (41.4% female) — different sourcing, facilities and retention levers than the expatriate workforce.', 'Re-run each quarter when register-based statistics update; if the share slope stays negative, escalate hiring pace before the ratio, not the headcount, becomes the constraint.']
STAGES = [('Problem', 'Headcount growth vs share: which one judges a Saudization plan? Framed the analysis around composition arithmetic — numerator, denominator and share together.'), ('Data', '41 published aggregates: GASTAT register-based (GOSI) private-sector employment by nationality and sex, Saudi employment by occupation, HRSD programme aggregates.'), ('Cleaning', 'Kept universes separate (private-sector register vs all-employment occupation total), derived the Saudi share only where numerator and denominator are published for the same quarter, labelled it derived.'), ('EDA', 'Six-quarter paths by nationality, share trajectory 21.4% to 20.1%, quarterly increments and sex/occupation composition inspected before testing.'), ('Statistics', "Descriptive spread, OLS trends with 95% CI for Saudi/non-Saudi/share, Mann-Kendall + Spearman rank trends, Pearson/Spearman correlation with Fisher CI, Mann-Whitney on increments, chi-square with Cramer's V for nationality×sex, bootstrap CI (seed 42), CAGR and growth-contribution decomposition."), ('Modelling / evaluation', 'Trend models checked by R² and slope CIs; correlation flagged as two trending series, not evidence of a mechanism; no turnover or causal Saudization effect claimed.'), ('Dashboard', 'Hero finding, KPI cards, nationality/sex/occupation charts plus a Saudi-vs-non-Saudi scatter, plain-language statistics table.'), ('Recommendation', 'Share-based targets with denominator forecasts, firm-level ratio tracking, occupation- and sex-aware hiring design.')]
LIMITATIONS = ['Register-based counts cover GOSI-registered private-sector workers; they exclude military/security, unregistered self-employment and domestic workers per GASTAT notes.', 'Occupation rows use the all-employment universe (total 3,004,118 in Q3 2025), not private sector only — do not divide them by private-sector totals.', 'GLMM tabulations are secondary reproductions of GASTAT register statistics; verify against the primary GASTAT bulletin before operational use.', 'Profession growth figures (accounting, engineering) are press-reported ministerial statements with an approximate base year.', 'No turnover, early-exit or causal Saudization effect can be inferred from these aggregates.']
CHARTS = [('private_sector_employed_register_based', ['saudi', 'non_saudi'], 'Private-sector registered employment by nationality'), ('private_sector_employed_register_based_by_sex', ['saudi_male', 'saudi_female', 'non_saudi_male', 'non_saudi_female'], 'Private-sector employment by nationality and sex, Q2 2025'), ('saudi_employed_by_occupation_register_based', ['professionals', 'clerical_support_workers', 'technicians_and_associate_professionals', 'service_and_sales_workers', 'managers'], 'Saudi employed by occupation, Q3 2025 (all-employment universe)')]
CHART_TAKEAWAYS = ['Both lines rise — but the non-Saudi line rises about nine times faster in absolute terms.', 'Saudi hiring is gender-balanced (41.4% female); non-Saudi employment is not (4.6%).', 'Professionals are the deepest Saudi occupation pool; managers the shallowest of those listed.']

# ---------------------------------------------------------------- statistics
# Pure-stdlib statistics on the published aggregates in the CSV. Every entry
# states its n. These are aggregate observations (quarters, years, published
# segments), not microdata: p-values describe consistency of the published
# series, never a causal effect. Small-n guards return nulls, not inventions.
import itertools
import math
import random


def _r(x, nd=4):
    return None if x is None else round(float(x), nd)


def _quantile(sorted_vals, q):
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    pos = q * (len(sorted_vals) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def describe(name, vals, unit, note=""):
    vals = [float(v) for v in vals]
    s = sorted(vals)
    mean = statistics.fmean(vals)
    sd = statistics.stdev(vals) if len(vals) > 1 else None
    q1, med, q3 = _quantile(s, .25), _quantile(s, .5), _quantile(s, .75)
    return {"series": name, "unit": unit, "n": len(vals), "mean": _r(mean),
            "median": _r(med), "sd": _r(sd), "q1": _r(q1), "q3": _r(q3),
            "iqr": _r(q3 - q1), "cv": _r(sd / abs(mean)) if sd and mean else None,
            "min": _r(min(vals)), "max": _r(max(vals)), "note": note}


def _betacf(a, b, x):
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < 1e-300:
        d = 1e-300
    d = 1.0 / d
    h = d
    for m in range(1, 201):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < 1e-300:
            d = 1e-300
        c = 1.0 + aa / c
        if abs(c) < 1e-300:
            c = 1e-300
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < 1e-300:
            d = 1e-300
        c = 1.0 + aa / c
        if abs(c) < 1e-300:
            c = 1e-300
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 3e-12:
            break
    return h


def _betainc(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                  + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1 - bt * _betacf(b, a, 1 - x) / b


def _t_p_two_sided(t, df):
    return _betainc(df / 2, 0.5, df / (df + t * t))


def _t_crit(df, alpha=0.05):
    lo, hi = 0.0, 100.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if _t_p_two_sided(mid, df) > alpha:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def ols_trend(name, x, y, slope_unit, labels=None):
    """OLS of y on x with slope 95% CI, p and R2; guarded when df = 0."""
    n = len(y)
    mx, my = statistics.fmean(x), statistics.fmean(y)
    sxx = sum((v - mx) ** 2 for v in x)
    slope = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sxx if sxx else 0.0
    intercept = my - slope * mx
    fitted = [intercept + slope * v for v in x]
    resid = [b - f for b, f in zip(y, fitted)]
    ss_res = sum(v * v for v in resid)
    ss_tot = sum((v - my) ** 2 for v in y)
    out = {"series": name, "n": n, "labels": labels or [str(v) for v in x],
           "x": [_r(v) for v in x], "y": [_r(v) for v in y],
           "slope": _r(slope), "slope_unit": slope_unit,
           "intercept": _r(intercept), "fitted": [_r(v) for v in fitted]}
    if n < 3 or ss_tot == 0:
        out.update({"slope_ci95": None, "p_value": None, "r_squared": None,
                    "mean_ci95_low": None, "mean_ci95_high": None,
                    "guard": "n<3: slope is exact two-point arithmetic; CI, p and R2 are not estimable (0 residual df) and are reported as null."})
        return out
    df = n - 2
    mse = ss_res / df
    se = math.sqrt(mse / sxx)
    t = slope / se if se else 0.0
    crit = _t_crit(df)
    out.update({"slope_se": _r(se),
                "slope_ci95": [_r(slope - crit * se), _r(slope + crit * se)],
                "t_statistic": _r(t), "p_value": _r(_t_p_two_sided(t, df)),
                "r_squared": _r(1 - ss_res / ss_tot),
                "mean_ci95_low": [_r(f - crit * math.sqrt(mse * (1 / n + (v - mx) ** 2 / sxx))) for v, f in zip(x, fitted)],
                "mean_ci95_high": [_r(f + crit * math.sqrt(mse * (1 / n + (v - mx) ** 2 / sxx))) for v, f in zip(x, fitted)],
                "guard": "Short aggregate series: treat the slope as a summary of direction, not a forecast."})
    return out


def _ranks(vals):
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    ranks = [0.0] * len(vals)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def _pearson(x, y):
    mx, my = statistics.fmean(x), statistics.fmean(y)
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    den = math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
    return num / den if den else 0.0


def _corr_p(r, n):
    if n < 3 or abs(r) >= 1:
        return None if n < 3 else 0.0
    t = r * math.sqrt((n - 2) / (1 - r * r))
    return _t_p_two_sided(t, n - 2)


def _spearman(x, y):
    rho = _pearson(_ranks(x), _ranks(y))
    n = len(x)
    if n <= 8:  # exact permutation p (ties: permuting ranks is still valid)
        ry = _ranks(y)
        extreme = total = 0
        for perm in set(itertools.permutations(ry)):
            total += 1
            if abs(_pearson(_ranks(x), list(perm))) >= abs(rho) - 1e-12:
                extreme += 1
        return rho, extreme / total
    return rho, _corr_p(rho, n)


def correlation(name, x, y, x_label, y_label):
    n = len(x)
    r = _pearson(x, y)
    rho, rho_p = _spearman(x, y)
    fisher = None
    if n > 3 and abs(r) < 1:
        z, se = math.atanh(r), 1 / math.sqrt(n - 3)
        fisher = [_r(math.tanh(z - 1.959964 * se)), _r(math.tanh(z + 1.959964 * se))]
    return {"pair": name, "x": x_label, "y": y_label, "n": n,
            "pearson_r": _r(r), "pearson_p": _r(_corr_p(r, n)),
            "pearson_fisher_ci95": fisher, "spearman_rho": _r(rho),
            "spearman_p": _r(rho_p) if n >= 3 else None,
            "guard": ("n<4: correlation is trivial/unstable; Fisher CI not estimable."
                      if n <= 3 else "Association across published aggregate periods only; not causal.")}


def rank_trend(name, y):
    """Spearman trend + Mann-Kendall (normal approx., tie-corrected)."""
    n = len(y)
    rho, rho_p = _spearman(list(range(n)), list(y))
    s = sum((1 if y[j] > y[i] else -1 if y[j] < y[i] else 0)
            for i in range(n) for j in range(i + 1, n))
    ties = {}
    for v in y:
        ties[v] = ties.get(v, 0) + 1
    var = (n * (n - 1) * (2 * n + 5)
           - sum(t * (t - 1) * (2 * t + 5) for t in ties.values())) / 18
    if n < 4 or var <= 0:
        return {"series": name, "n": n, "spearman_rho": _r(rho),
                "spearman_p": None, "mann_kendall_s": s,
                "mann_kendall_tau": _r(s / (n * (n - 1) / 2)) if n > 1 else None,
                "mann_kendall_p": None,
                "guard": "n<4: rank trend is descriptive only; no p-value is claimed."}
    z = (s - 1) / math.sqrt(var) if s > 0 else (s + 1) / math.sqrt(var) if s < 0 else 0.0
    p = math.erfc(abs(z) / math.sqrt(2))
    return {"series": name, "n": n, "spearman_rho": _r(rho),
            "spearman_p": _r(rho_p), "mann_kendall_s": s,
            "mann_kendall_tau": _r(s / (n * (n - 1) / 2)),
            "mann_kendall_z": _r(z), "mann_kendall_p": _r(p),
            "guard": "Rank tests check monotone direction without assuming linearity; short series, low power."}


def mann_whitney(name, a, b, a_label, b_label):
    na, nb = len(a), len(b)
    u = sum(1.0 if x > y else 0.5 if x == y else 0.0 for x in a for y in b)
    pooled = list(a) + list(b)
    combos = list(itertools.combinations(range(na + nb), na))
    if len(combos) <= 20000:
        extreme = 0
        for idx in combos:
            ga = [pooled[i] for i in idx]
            gb = [pooled[i] for i in range(na + nb) if i not in idx]
            uu = sum(1.0 if x > y else 0.5 if x == y else 0.0 for x in ga for y in gb)
            if abs(uu - na * nb / 2) >= abs(u - na * nb / 2) - 1e-12:
                extreme += 1
        p = extreme / len(combos)
        method = "exact permutation"
    else:
        mu, sd = na * nb / 2, math.sqrt(na * nb * (na + nb + 1) / 12)
        p = math.erfc(abs((u - mu) / sd) / math.sqrt(2))
        method = "normal approximation"
    return {"comparison": name, "group_a": a_label, "group_b": b_label,
            "n_a": na, "n_b": nb, "median_a": _r(statistics.median(a)),
            "median_b": _r(statistics.median(b)), "u_statistic": _r(u),
            "p_value": _r(p), "p_method": method,
            "rank_biserial_effect": _r(2 * u / (na * nb) - 1),
            "guard": "Groups are published aggregate observations, not sampled individuals; effect size is the headline, p is supporting."}


def chi_square_2x2(name, table, row_labels, col_labels):
    rows = [sum(r) for r in table]
    cols = [table[0][j] + table[1][j] for j in range(2)]
    total = sum(rows)
    chi2 = sum((table[i][j] - rows[i] * cols[j] / total) ** 2
               / (rows[i] * cols[j] / total) for i in range(2) for j in range(2))
    return {"comparison": name, "table": table, "row_labels": row_labels,
            "col_labels": col_labels, "n": total, "chi2": _r(chi2, 2), "df": 1,
            "p_value": _r(math.erfc(math.sqrt(chi2 / 2))),
            "cramers_v": _r(math.sqrt(chi2 / total)),
            "guard": "Register counts are a population, not a sample: with millions of records p is ~0 by construction, so Cramer's V and the share gap carry the meaning."}


def bootstrap_mean(name, vals, unit, seed=42, reps=10000):
    rng = random.Random(seed)
    vals = [float(v) for v in vals]
    means = sorted(statistics.fmean(rng.choices(vals, k=len(vals)))
                   for _ in range(reps))
    return {"quantity": name, "unit": unit, "n": len(vals),
            "mean": _r(statistics.fmean(vals)),
            "bootstrap_ci95": [_r(_quantile(means, .025)), _r(_quantile(means, .975))],
            "reps": reps, "seed": seed,
            "guard": "Percentile bootstrap over the published aggregate observations only; it measures spread of those observations, not sampling error of the underlying population."}


def cagr(first, last, years):
    return _r((last / first) ** (1 / years) - 1) if first > 0 and last > 0 else None


def fmt(x, nd=2):
    if x is None:
        return "not estimable"
    return f"{x:,.{nd}f}"


def fmt_p(p):
    if p is None:
        return "— (guarded)"
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def series(rows, metric, segment):
    rs = sorted([r for r in rows if r["metric"] == metric and r["segment"] == segment],
                key=lambda r: r["period"])
    return [r["period"] for r in rs], [r["value"] for r in rs]


def value_of(rows, metric, segment, period=None):
    for r in rows:
        if r["metric"] == metric and r["segment"] == segment and (period is None or r["period"] == period):
            return r["value"]
    raise KeyError((metric, segment, period))


def build_statistics(rows):
    lab, saudi = series(rows, "private_sector_employed_register_based", "saudi")
    _, non = series(rows, "private_sector_employed_register_based", "non_saudi")
    _, total = series(rows, "private_sector_employed_register_based", "total")
    share = [100 * s / t for s, t in zip(saudi, total)]  # derived, labelled
    x = list(range(len(saudi)))
    desc = [describe("Saudi registered employment", saudi, "persons"),
            describe("Non-Saudi registered employment", non, "persons"),
            describe("Derived Saudi share of private sector", share, "percent",
                     "Derived: Saudi / total for the same quarter.")]
    trends = [ols_trend("Saudi employment", x, saudi, "persons per quarter", lab),
              ols_trend("Non-Saudi employment", x, non, "persons per quarter", lab),
              ols_trend("Derived Saudi share", x, share, "pp per quarter", lab)]
    ranks = [rank_trend("Derived Saudi share", share),
             rank_trend("Saudi employment", saudi)]
    corr = correlation("Saudi vs non-Saudi employment", saudi, non,
                       "Saudi persons", "non-Saudi persons")
    inc_sa = [saudi[i + 1] - saudi[i] for i in range(len(saudi) - 1)]
    inc_non = [non[i + 1] - non[i] for i in range(len(non) - 1)]
    group = mann_whitney("Quarterly increments: Saudi vs non-Saudi",
                         inc_sa, inc_non, "Saudi increments", "non-Saudi increments")
    sm = value_of(rows, "private_sector_employed_register_based_by_sex", "saudi_male")
    sf = value_of(rows, "private_sector_employed_register_based_by_sex", "saudi_female")
    nm = value_of(rows, "private_sector_employed_register_based_by_sex", "non_saudi_male")
    nf = value_of(rows, "private_sector_employed_register_based_by_sex", "non_saudi_female")
    chi = chi_square_2x2("Nationality x sex, Q2 2025",
                         [[int(sm), int(sf)], [int(nm), int(nf)]],
                         ["Saudi", "non-Saudi"], ["male", "female"])
    boot = bootstrap_mean("Mean derived Saudi share", share, "percent")
    years = (len(saudi) - 1) / 4  # five quarters = 1.25 years
    occ_total = value_of(rows, "saudi_employed_by_occupation_register_based",
                         "total_all_employment_universe")
    occ = {}
    for seg in ["professionals", "clerical_support_workers",
                "technicians_and_associate_professionals",
                "service_and_sales_workers", "managers"]:
        occ[seg] = _r(100 * value_of(
            rows, "saudi_employed_by_occupation_register_based", seg) / occ_total, 2)
    decomp = {
        "saudi_change_persons": _r(saudi[-1] - saudi[0], 0),
        "non_saudi_change_persons": _r(non[-1] - non[0], 0),
        "saudi_share_of_net_growth_pct": _r(100 * (saudi[-1] - saudi[0]) / (total[-1] - total[0]), 2),
        "cagr_saudi_annualised": cagr(saudi[0], saudi[-1], years),
        "cagr_non_saudi_annualised": cagr(non[0], non[-1], years),
        "cagr_total_annualised": cagr(total[0], total[-1], years),
        "cagr_window_years": years,
        "female_share_saudi_pct": _r(100 * sf / (sm + sf), 2),
        "female_share_non_saudi_pct": _r(100 * nf / (nm + nf), 2),
        "occupation_share_of_all_employment_pct": occ,
        "note": "CAGR annualised over five quarters (1.25 years); occupation shares use the all-employment universe, not private sector only."}
    ts, tn, tsh = trends
    tests = [
        {"test": "OLS trend — Saudi employment (n=6 quarters)",
         "statistic": f"slope +{fmt(ts['slope'], 0)} persons/quarter, 95% CI [{fmt(ts['slope_ci95'][0], 0)}, {fmt(ts['slope_ci95'][1], 0)}], R²={fmt(ts['r_squared'])}",
         "p_value": fmt_p(ts["p_value"]), "effect": f"R²={fmt(ts['r_squared'])}",
         "interpretation": "Steady Saudi headcount growth — the numerator is genuinely rising."},
        {"test": "OLS trend — non-Saudi employment (n=6)",
         "statistic": f"slope +{fmt(tn['slope'], 0)} persons/quarter, 95% CI [{fmt(tn['slope_ci95'][0], 0)}, {fmt(tn['slope_ci95'][1], 0)}], R²={fmt(tn['r_squared'])}",
         "p_value": fmt_p(tn["p_value"]), "effect": f"R²={fmt(tn['r_squared'])}",
         "interpretation": "The denominator grows about nine times faster in absolute terms — this is why the share falls."},
        {"test": "OLS trend — derived Saudi share (n=6)",
         "statistic": f"slope {fmt(tsh['slope'])} pp/quarter, 95% CI [{fmt(tsh['slope_ci95'][0])}, {fmt(tsh['slope_ci95'][1])}], R²={fmt(tsh['r_squared'])}",
         "p_value": fmt_p(tsh["p_value"]), "effect": f"R²={fmt(tsh['r_squared'])}",
         "interpretation": "Share erosion of roughly a quarter-point per quarter is the planning problem, not headcount."},
        {"test": "Mann-Kendall + Spearman — Saudi share (n=6)",
         "statistic": f"tau={fmt(ranks[0]['mann_kendall_tau'])}, rho={fmt(ranks[0]['spearman_rho'])}",
         "p_value": f"MK {fmt_p(ranks[0]['mann_kendall_p'])}; Spearman {fmt_p(ranks[0]['spearman_p'])}",
         "effect": f"tau={fmt(ranks[0]['mann_kendall_tau'])}",
         "interpretation": "Rank tests agree: the share decline is near-monotone, with one uptick in the last quarter."},
        {"test": "Pearson + Spearman — Saudi vs non-Saudi headcount (n=6)",
         "statistic": f"r={fmt(corr['pearson_r'])}, Fisher 95% CI [{fmt(corr['pearson_fisher_ci95'][0])}, {fmt(corr['pearson_fisher_ci95'][1])}]; rho={fmt(corr['spearman_rho'])}",
         "p_value": fmt_p(corr["pearson_p"]), "effect": f"r={fmt(corr['pearson_r'])} (large)",
         "interpretation": "Both series trend up together; correlation here is not a mechanism — judge the share instead."},
        {"test": "Mann-Whitney — quarterly increments by nationality (n=5 vs 5)",
         "statistic": f"U={fmt(group['u_statistic'], 0)}, median increments {fmt(group['median_a'], 0)} vs {fmt(group['median_b'], 0)} persons",
         "p_value": fmt_p(group["p_value"]),
         "effect": f"rank-biserial {fmt(group['rank_biserial_effect'])} (large)",
         "interpretation": "The typical non-Saudi quarterly gain dwarfs the Saudi gain; small n keeps p just above 0.05 despite the huge effect."},
        {"test": "Chi-square — nationality x sex, Q2 2025 (register counts)",
         "statistic": f"chi2={fmt(chi['chi2'], 0)}, df=1; female share {fmt(decomp['female_share_saudi_pct'], 1)}% Saudi vs {fmt(decomp['female_share_non_saudi_pct'], 1)}% non-Saudi",
         "p_value": fmt_p(chi["p_value"]), "effect": f"Cramer's V={fmt(chi['cramers_v'])} (large)",
         "interpretation": "Two different labour pools: Saudi hiring is gender-balanced, non-Saudi employment is overwhelmingly male."},
        {"test": "Bootstrap 95% CI — mean Saudi share (seed 42)",
         "statistic": f"mean {fmt(boot['mean'])}%, CI [{fmt(boot['bootstrap_ci95'][0])}, {fmt(boot['bootstrap_ci95'][1])}]",
         "p_value": "—", "effect": f"mean {fmt(boot['mean'])}%",
         "interpretation": "Level summary across six quarters; the negative trend is the number planning must beat."},
    ]
    stats = {"note": "n is stated for every test. Observations are published quarterly register aggregates, not employee-level microdata; no turnover or causal Saudization effect is claimed. The Saudi share is derived from published numerator and denominator.",
             "descriptive": desc, "trend_ols": trends, "trend_rank": ranks,
             "correlation": corr, "group_comparison": group,
             "chi_square": chi, "bootstrap": boot,
             "decomposition": decomp, "tests_table": tests}
    fit = ols_trend("Non-Saudi on Saudi (scatter line)",
                    [s / 1e6 for s in saudi], [v / 1e6 for v in non], "m per m")
    extra = {"type": "scatter",
             "title": "Saudi vs non-Saudi registered employment, by quarter",
             "takeaway": "Every quarter moves up and to the right — but mostly up: non-Saudi growth dominates.",
             "x": [round(s / 1e6, 3) for s in saudi],
             "y": [round(v / 1e6, 3) for v in non], "labels": lab,
             "x_label": "Saudi registered employment (millions)",
             "y_label": "Non-Saudi registered employment (millions)",
             "line": [(min(saudi) / 1e6, fit["fitted"][0]),
                      (max(saudi) / 1e6, fit["fitted"][-1])]}
    return stats, extra

# ------------------------------------------------------------------- charts
NAVY, TEAL, AMBER, RED, SKY = "#0f2a43", "#0d9488", "#d97706", "#dc2626", "#0284c7"
COLORS = [NAVY, TEAL, AMBER, RED, SKY]


def _svg_open(title, subtitle, w=920, h=460):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" font-family="DejaVu Sans, sans-serif" role="img">',
            f'<rect width="{w}" height="{h}" fill="white"/>',
            f'<text x="70" y="36" font-size="19" font-weight="bold" fill="{NAVY}">{html.escape(title)}</text>',
            f'<text x="70" y="58" font-size="12.5" fill="#475569">{html.escape(subtitle)}</text>']


def bar_svg(title, labels, values, unit, takeaway=""):
    w, h, pad, base = 920, 460, 70, 380
    vmax = max([abs(v) for v in values] + [1])
    zero = base if min(values) >= 0 else base - 140
    scale = (base - 90) / vmax if min(values) >= 0 else 140 / vmax
    bw = (w - 2 * pad) / max(len(values), 1)
    parts = _svg_open(title, takeaway or f"Unit: {unit}")
    for frac in (0.5, 1.0):
        gy = zero - frac * vmax * scale
        parts.append(f'<line x1="{pad}" y1="{gy:.1f}" x2="{w-pad}" y2="{gy:.1f}" stroke="#e2e8f0"/>')
        parts.append(f'<text x="{pad-6}" y="{gy+4:.1f}" font-size="10.5" text-anchor="end" fill="#64748b">{frac*vmax:g}</text>')
    parts.append(f'<line x1="{pad}" y1="{zero}" x2="{w-pad}" y2="{zero}" stroke="#94a3b8"/>')
    for i, (lab, v) in enumerate(zip(labels, values)):
        x = pad + i * bw + 6
        bh = abs(v) * scale
        y = zero - bh if v >= 0 else zero
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw-12:.1f}" height="{bh:.1f}" rx="4" fill="{COLORS[i % len(COLORS)]}"/>')
        parts.append(f'<text x="{x + (bw-12)/2:.1f}" y="{(y-6 if v>=0 else y+bh+16):.1f}" font-size="12" font-weight="bold" text-anchor="middle" fill="{NAVY}">{v:g}</text>')
        for j, chunk in enumerate([lab[k:k+18] for k in range(0, len(lab), 18)][:3]):
            parts.append(f'<text x="{x + (bw-12)/2:.1f}" y="{base + 22 + j*14}" font-size="10.5" text-anchor="middle" fill="#334155">{html.escape(chunk)}</text>')
    parts.append(f'<text x="{pad}" y="{h-8}" font-size="11" fill="#64748b">Unit: {html.escape(unit)}</text></svg>')
    return "\n".join(parts)


def trend_ci_svg(spec):
    labels, y, fitted = spec["labels"], spec["y"], spec["fitted"]
    lo, hi = spec["ci_low"], spec["ci_high"]
    w, h, pad, base, top = 920, 460, 80, 380, 90
    vals = y + lo + hi + [0]
    vmin, vmax = min(vals), max(vals)
    span = (vmax - vmin) or 1
    vmin -= span * .08
    vmax += span * .08
    def X(i):
        return pad + i * (w - 2 * pad) / max(len(y) - 1, 1)
    def Y(v):
        return base - (v - vmin) / (vmax - vmin) * (base - top)
    parts = _svg_open(spec["title"], spec["takeaway"])
    band = " ".join(f"{X(i):.1f},{Y(hi[i]):.1f}" for i in range(len(y)))
    band += " " + " ".join(f"{X(i):.1f},{Y(lo[i]):.1f}" for i in reversed(range(len(y))))
    parts.append(f'<polygon points="{band}" fill="{TEAL}" opacity="0.16"/>')
    parts.append(f'<line x1="{pad}" y1="{Y(0):.1f}" x2="{w-pad}" y2="{Y(0):.1f}" stroke="#94a3b8" stroke-dasharray="5 4"/>')
    parts.append('<polyline fill="none" stroke="' + TEAL + '" stroke-width="3" points="'
                 + " ".join(f"{X(i):.1f},{Y(fitted[i]):.1f}" for i in range(len(y))) + '"/>')
    parts.append('<polyline fill="none" stroke="' + NAVY + '" stroke-width="2" points="'
                 + " ".join(f"{X(i):.1f},{Y(y[i]):.1f}" for i in range(len(y))) + '"/>')
    for i, v in enumerate(y):
        parts.append(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="5" fill="{NAVY}"/>')
        parts.append(f'<text x="{X(i):.1f}" y="{Y(v)-10:.1f}" font-size="11" font-weight="bold" text-anchor="middle" fill="{NAVY}">{v:g}</text>')
        parts.append(f'<text x="{X(i):.1f}" y="{base+22}" font-size="10.5" text-anchor="middle" fill="#334155">{html.escape(str(labels[i]))}</text>')
    parts.append(f'<text x="{pad}" y="{h-10}" font-size="11" fill="#64748b">Navy: published values · teal: OLS trend · shaded: 95% CI for the trend mean · {html.escape(spec["unit"])}</text></svg>')
    return "\n".join(parts)


def scatter_svg(spec):
    xs, ys, labels = spec["x"], spec["y"], spec["labels"]
    w, h, pad, base, top = 920, 460, 90, 380, 90
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    xpad, ypad = (xmax - xmin) * .12 or 1, (ymax - ymin) * .12 or 1
    xmin, xmax, ymin, ymax = xmin - xpad, xmax + xpad, ymin - ypad, ymax + ypad
    def X(v):
        return pad + (v - xmin) / (xmax - xmin) * (w - 2 * pad)
    def Y(v):
        return base - (v - ymin) / (ymax - ymin) * (base - top)
    parts = _svg_open(spec["title"], spec["takeaway"])
    (x1, y1), (x2, y2) = spec["line"]
    parts.append(f'<line x1="{X(x1):.1f}" y1="{Y(y1):.1f}" x2="{X(x2):.1f}" y2="{Y(y2):.1f}" stroke="{TEAL}" stroke-width="3"/>')
    parts.append(f'<line x1="{pad}" y1="{base}" x2="{w-pad}" y2="{base}" stroke="#94a3b8"/>'
                 f'<line x1="{pad}" y1="{top}" x2="{pad}" y2="{base}" stroke="#94a3b8"/>')
    for x, y, lab in zip(xs, ys, labels):
        parts.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="6" fill="{NAVY}"/>')
        parts.append(f'<text x="{X(x)+9:.1f}" y="{Y(y)-8:.1f}" font-size="11" fill="{NAVY}">{html.escape(str(lab))}</text>')
    parts.append(f'<text x="{w//2}" y="{h-12}" font-size="12" text-anchor="middle" fill="#334155">{html.escape(spec["x_label"])}</text>')
    parts.append(f'<text x="24" y="{h//2}" font-size="12" text-anchor="middle" fill="#334155" transform="rotate(-90 24 {h//2})">{html.escape(spec["y_label"])}</text></svg>')
    return "\n".join(parts)


def grouped_svg(spec):
    cats, series_map = spec["categories"], spec["series"]
    w, h, pad, base = 920, 460, 80, 380
    vmax = max(max(v) for v in series_map.values()) or 1
    scale = (base - 100) / vmax
    group_w = (w - 2 * pad) / len(cats)
    bw = group_w / (len(series_map) + 1)
    parts = _svg_open(spec["title"], spec["takeaway"])
    for si, (name, vals) in enumerate(series_map.items()):
        lx = pad + si * 230
        parts.append(f'<rect x="{lx}" y="66" width="14" height="14" fill="{COLORS[si % len(COLORS)]}"/>'
                     f'<text x="{lx+20}" y="78" font-size="12" fill="{NAVY}">{html.escape(name)}</text>')
        for ci, v in enumerate(vals):
            x = pad + ci * group_w + (si + .5) * bw
            bh = v * scale
            parts.append(f'<rect x="{x:.1f}" y="{base-bh:.1f}" width="{bw-8:.1f}" height="{bh:.1f}" rx="4" fill="{COLORS[si % len(COLORS)]}"/>')
            parts.append(f'<text x="{x+(bw-8)/2:.1f}" y="{base-bh-6:.1f}" font-size="12" font-weight="bold" text-anchor="middle" fill="{NAVY}">{v:g}</text>')
    for ci, cat in enumerate(cats):
        parts.append(f'<text x="{pad + ci*group_w + group_w/2:.1f}" y="{base+24}" font-size="12" text-anchor="middle" fill="#334155">{html.escape(cat)}</text>')
    parts.append(f'<line x1="{pad}" y1="{base}" x2="{w-pad}" y2="{base}" stroke="#94a3b8"/>')
    parts.append(f'<text x="{pad}" y="{h-8}" font-size="11" fill="#64748b">Unit: {html.escape(spec["unit"])}</text></svg>')
    return "\n".join(parts)


def extra_svg(spec):
    return {"trend_ci": trend_ci_svg, "scatter": scatter_svg,
            "grouped": grouped_svg}[spec["type"]](spec)


# ---------------------------------------------------------------- dashboard
def build_dashboard(rows, results, figures, stats):
    esc = html.escape
    kpis = "".join(
        f'<div class="kpi"><div class="kpi-value">{esc(k["value"])}</div>'
        f'<div class="kpi-label">{esc(k["label"])}</div>'
        f'<div class="kpi-note">{esc(k["note"])}</div></div>' for k in KPIS)
    findings = "".join(f"<li>{esc(f)}</li>" for f in FINDINGS)
    figs = "".join(
        f'<figure>{f["svg"]}<figcaption><strong>Takeaway:</strong> {esc(f["takeaway"])}</figcaption></figure>'
        for f in figures)
    stages = "".join(
        f'<div class="stage"><div class="stage-num">{i}</div><h3>{esc(s["stage"])}</h3>'
        f'<p>{esc(s["detail"])}</p></div>'
        for i, s in enumerate(results["method_stages"], 1))
    test_rows = "".join(
        f'<tr><td>{esc(t["test"])}</td><td>{esc(t["statistic"])}</td>'
        f'<td>{esc(t["p_value"])}</td><td>{esc(t["effect"])}</td>'
        f'<td>{esc(t["interpretation"])}</td></tr>' for t in stats["tests_table"])
    desc_rows = "".join(
        f'<tr><td>{esc(d["series"])}</td><td>{d["n"]}</td><td>{fmt(d["mean"])}</td>'
        f'<td>{fmt(d["median"])}</td><td>{fmt(d["sd"])}</td><td>{fmt(d["iqr"])}</td>'
        f'<td>{fmt(d["cv"])}</td><td>{fmt(d["min"])} to {fmt(d["max"])}</td>'
        f'<td>{esc(d["unit"])}</td></tr>' for d in stats["descriptive"])
    recs = "".join(f"<li>{esc(r)}</li>" for r in RECOMMENDATIONS)
    lims = "".join(f"<li>{esc(x)}</li>" for x in LIMITATIONS)
    trs = "\n".join(
        "<tr>" + "".join(f"<td>{esc(str(r[k]))}</td>" for k in
        ["period", "metric", "segment", "value", "unit", "source_type", "press_only"]) +
        f'<td><a href="{esc(r["source_url"])}">{esc(r["source"])}</a></td></tr>'
        for r in rows)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(TITLE)}</title>
<style>
*{{box-sizing:border-box}} body{{font-family:system-ui,-apple-system,'Segoe UI',sans-serif;margin:0;color:#0f2a43;background:#f4f7fa;line-height:1.55}}
.wrap{{max-width:1040px;margin:0 auto;padding:0 1rem 3rem}}
.hero{{background:linear-gradient(135deg,#0a1f33 0%,#0f2a43 55%,#0d9488 130%);color:#fff;padding:3.2rem 0 2.6rem;margin-bottom:1.6rem}}
.eyebrow{{letter-spacing:.14em;text-transform:uppercase;font-size:.78rem;color:#5eead4;font-weight:700}}
.hero h1{{font-size:2.15rem;line-height:1.15;margin:.5rem 0 1rem;max-width:46rem}}
.hero-finding{{font-size:1.18rem;line-height:1.5;max-width:52rem;color:#e0f2f1;border-left:4px solid #14b8a6;padding-left:1rem}}
h2{{font-size:1.45rem;margin:2.2rem 0 .8rem;color:#0f2a43}} h2 .rule{{display:block;width:56px;height:4px;background:#0d9488;border-radius:2px;margin-top:.35rem}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:1rem}}
.card{{background:#fff;border:1px solid #dbe5ee;border-top:4px solid #0d9488;border-radius:12px;padding:1.1rem 1.2rem;box-shadow:0 2px 10px rgba(15,42,67,.06)}}
.card.decision{{border-top-color:#0f2a43}} .card h3{{margin:.1rem 0 .5rem;font-size:.85rem;letter-spacing:.1em;text-transform:uppercase;color:#0d9488}}
.card.decision h3{{color:#0f2a43}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1rem;margin-top:1rem}}
.kpi{{background:#0f2a43;color:#fff;border-radius:12px;padding:1.1rem 1.2rem}}
.kpi-value{{font-size:2rem;font-weight:800;color:#5eead4;line-height:1.1}}
.kpi-label{{font-weight:700;margin-top:.3rem}} .kpi-note{{color:#cbd5e1;font-size:.88rem}}
figure{{background:#fff;border:1px solid #dbe5ee;border-radius:12px;padding:1rem;margin:1.2rem 0;box-shadow:0 2px 10px rgba(15,42,67,.06)}}
svg{{max-width:100%;height:auto}} figcaption{{color:#334155;margin-top:.5rem}}
.stages{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1rem}}
.stage{{background:#fff;border:1px solid #dbe5ee;border-radius:12px;padding:1rem}}
.stage-num{{width:30px;height:30px;border-radius:50%;background:#0d9488;color:#fff;font-weight:800;display:flex;align-items:center;justify-content:center}}
.stage h3{{margin:.6rem 0 .3rem;font-size:1rem}} .stage p{{margin:0;color:#334155;font-size:.93rem}}
table{{border-collapse:collapse;width:100%;font-size:.86rem;background:#fff}}
th{{background:#0f2a43;color:#fff;text-align:left}} td,th{{border:1px solid #dbe5ee;padding:.45rem .55rem;vertical-align:top}}
tr:nth-child(even) td{{background:#f0f7f7}} .scroll{{overflow-x:auto;border-radius:12px}}
.cta{{background:linear-gradient(135deg,#0f2a43,#0d9488);color:#fff;border-radius:16px;padding:2rem;margin:2.4rem 0 0;text-align:center}}
.cta h2{{color:#fff;margin-top:0}} .cta a.btn{{display:inline-block;background:#fff;color:#0f2a43;font-weight:800;padding:.8rem 1.6rem;border-radius:999px;text-decoration:none;margin-top:.6rem}}
.small{{color:#475569;font-size:.9rem}} ul{{padding-left:1.2rem}} li{{margin:.35rem 0}}
</style></head><body>
<header class="hero"><div class="wrap">
<div class="eyebrow">Saudi market decision brief · ORMITA Analytics</div>
<h1>{esc(TITLE)}</h1>
<p class="hero-finding">{esc(HEADLINE)}</p>
</div></header>
<main class="wrap">
<section class="cards">
<div class="card"><h3>The problem</h3><p>{esc(PROBLEM)}</p></div>
<div class="card decision"><h3>The decision this supports</h3><p>{esc(DECISION)}</p></div>
</section>
<section><h2>Key numbers<span class="rule"></span></h2><div class="kpis">{kpis}</div></section>
<section><h2>What the analysis found<span class="rule"></span></h2><ul>{findings}</ul></section>
<section><h2>Evidence in charts<span class="rule"></span></h2>{figs}</section>
<section><h2>How the analysis was done<span class="rule"></span></h2>
<p class="small">Every stage below was applied to this project's own published aggregates. Statistics are computed in <code>notebooks/analysis.py</code> (pure standard library, fixed bootstrap seed) and stored in <code>reports/results.json</code>.</p>
<div class="stages">{stages}</div></section>
<section><h2>Statistics, in plain language<span class="rule"></span></h2>
<p class="small">{esc(stats["note"])}</p>
<div class="scroll"><table><thead><tr><th>Test</th><th>Statistic</th><th>p-value</th><th>Effect size</th><th>Plain interpretation</th></tr></thead>
<tbody>{test_rows}</tbody></table></div>
<h3>Descriptive statistics</h3>
<div class="scroll"><table><thead><tr><th>Series</th><th>n</th><th>Mean</th><th>Median</th><th>SD</th><th>IQR</th><th>CV</th><th>Range</th><th>Unit</th></tr></thead>
<tbody>{desc_rows}</tbody></table></div></section>
<section><h2>Recommendations<span class="rule"></span></h2><ol>{recs}</ol></section>
<section class="cta"><h2>Need this analysis on your own numbers?</h2>
<p>ORMITA Analytics Solutions builds decision dashboards like this one — problem first, statistics you can defend, recommendations you can act on.</p>
<a class="btn" href="https://ormita.netlify.app">Work with ORMITA → ormita.netlify.app</a></section>
<section><h2>Sources &amp; limitations<span class="rule"></span></h2>
<p>Fully real data: published Saudi public aggregates only; no simulated layer.
{results['rows']} sourced rows ({results['primary_rows']} primary, {results['secondary_rows']} secondary,
{results['press_only_rows']} press-only), one source URL per row in
<code>data/published_aggregates.csv</code>. Press-only rows must be verified against the
primary release before operational use.</p>
<ul>{lims}</ul>
<div class="scroll"><table><thead><tr><th>Period</th><th>Metric</th><th>Segment</th><th>Value</th><th>Unit</th>
<th>Source type</th><th>Press only</th><th>Source</th></tr></thead><tbody>{trs}</tbody></table></div>
</section>
</main></body></html>
"""

# --------------------------------------------------------------------- main
def load():
    with (ROOT / "data" / "published_aggregates.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["value"] = float(r["value"])
    assert len(rows) >= 12
    assert all(r["source_url"].startswith("http") for r in rows)
    assert {r["source_type"] for r in rows} <= {"primary", "secondary"}
    return rows


def series_stats(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[(r["metric"], r["segment"], r["unit"])].append(r)
    out = []
    for (metric, segment, unit), rs in sorted(groups.items()):
        rs = sorted(rs, key=lambda x: x["period"])
        vals = [r["value"] for r in rs]
        entry = {"metric": metric, "segment": segment, "unit": unit,
                 "observations": len(rs), "first_period": rs[0]["period"],
                 "last_period": rs[-1]["period"], "first_value": vals[0],
                 "last_value": vals[-1], "min": min(vals), "max": max(vals),
                 "mean": round(statistics.fmean(vals), 4)}
        if len(rs) >= 2:
            entry["change_first_to_last"] = round(vals[-1] - vals[0], 4)
        out.append(entry)
    return out


def main():
    rows = load()
    stats, extra_spec = build_statistics(rows)
    fig_dir = ROOT / "reports" / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    for old in fig_dir.glob("*.svg"):
        old.unlink()
    figures = []
    for idx, (metric, segments, chart_title) in enumerate(CHARTS, 1):
        labels, values, unit = [], [], ""
        for seg in segments:
            rs = sorted([r for r in rows if r["metric"] == metric and r["segment"] == seg],
                        key=lambda x: x["period"])
            for r in rs:
                labels.append(f"{seg} {r['period']}")
                values.append(r["value"])
                unit = r["unit"]
        takeaway = CHART_TAKEAWAYS[idx - 1]
        svg = bar_svg(chart_title, labels, values, unit, takeaway)
        name = f"figure_{idx}_{metric}.svg"
        (fig_dir / name).write_text(svg, encoding="utf-8")
        figures.append({"file": f"reports/figures/{name}", "title": chart_title,
                        "takeaway": takeaway, "svg": svg})
    extra_name = f"figure_{len(figures) + 1}_statistics.svg"
    extra = extra_svg(extra_spec)
    (fig_dir / extra_name).write_text(extra, encoding="utf-8")
    figures.append({"file": f"reports/figures/{extra_name}",
                    "title": extra_spec["title"],
                    "takeaway": extra_spec["takeaway"], "svg": extra})
    method_stages = [{"stage": s, "detail": d} for s, d in STAGES]
    results = {
        "project": TITLE,
        "data_label": "fully real: published Saudi public aggregates only; no simulated layer",
        "headline": HEADLINE,
        "problem": PROBLEM,
        "decision": DECISION,
        "kpis": KPIS,
        "findings": FINDINGS,
        "recommendations": RECOMMENDATIONS,
        "rows": len(rows),
        "primary_rows": sum(r["source_type"] == "primary" for r in rows),
        "secondary_rows": sum(r["source_type"] == "secondary" for r in rows),
        "press_only_rows": sum(r["press_only"] == "true" for r in rows),
        "periods": sorted({r["period"] for r in rows}),
        "metrics": sorted({r["metric"] for r in rows}),
        "sources": sorted({r["source"] for r in rows}),
        "series_stats": series_stats(rows),
        "statistics": stats,
        "method_stages": method_stages,
        "figures": [f["file"] for f in figures],
        "limitations": LIMITATIONS,
        "method": "Full analysis stages (Problem, Data, Cleaning, EDA, Statistics, Modelling/evaluation, Dashboard, Recommendation) on published aggregates only. Statistics: descriptive spread, OLS trend with 95% CI where df allows, Spearman/Mann-Kendall rank trends, Pearson/Spearman correlation with Fisher CI, group comparison with effect size, bootstrap CI (fixed seed 42), CAGR/decomposition where relevant; small-n guards return nulls. Derived values are labelled derived. No forecast headline; no causal claim.",
    }
    # Project-specific derived share where the denominator is published in-row.
    priv = {(r["period"], r["segment"]): r["value"] for r in rows
             if r["metric"] == "private_sector_employed_register_based"}
    if priv:
        results["derived_saudi_share_of_private_sector_pct"] = {
            p: round(100 * priv[(p, "saudi")] / priv[(p, "total")], 2)
            for p in sorted({p for p, s in priv if s == "total"})}
    (ROOT / "reports" / "results.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    dash = build_dashboard(rows, results, figures, stats)
    (ROOT / "dashboard").mkdir(exist_ok=True)
    (ROOT / "dashboard" / "index.html").write_text(dash, encoding="utf-8")
    print(f"{TITLE}: {results['rows']} rows "
          f"({results['primary_rows']} primary, {results['secondary_rows']} secondary, "
          f"{results['press_only_rows']} press-only); wrote results.json, "
          f"{len(figures)} figures, dashboard/index.html")


if __name__ == "__main__":
    main()
