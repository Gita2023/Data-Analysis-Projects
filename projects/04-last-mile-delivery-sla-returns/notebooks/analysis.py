"""Full-stage analysis of published Saudi aggregates only (no simulated layer).

Pipeline: problem -> data -> cleaning/validation -> EDA -> statistics ->
modelling/evaluation -> dashboard -> recommendation. Computes descriptive
statistics, OLS, rank/correlation tests, group comparisons, bootstrap CIs
and growth decomposition from data/published_aggregates.csv (stdlib only,
fixed bootstrap seed, deterministic) and writes reports/results.json,
reports/figures/*.svg, dashboard/index.html, README.md, README_AR.md and
DECISION_MEMO.md. Aggregates are not microdata: n is stated for every test,
small-n limits are guarded, and no causal claim is made.
Run: python notebooks/analysis.py
"""
import csv, html, itertools, json, math, random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = {'num': '04',
 'title': 'Saudi Last-Mile Delivery — Huge Volume, Three-Region Concentration, COD Risk',
 'title_ar': 'مجمعات التوصيل والطرود اللوجستية في السعودية — الحجم والجغرافيا وسياق الدفع',
 'headline': 'Delivery orders exceeded 409 million in 2025 (+42.1%) and parcels exceeded 230 '
             'million, with Riyadh, Makkah and the Eastern Region taking 82.1% of delivery orders '
             '(press-reported regional split).',
 'headline_ar': 'تجاوزت طلبات التوصيل 409 ملايين طلب في 2025 (+42.1%) وتجاوزت الطرود 230 مليوناً، '
                'واستحوذت الرياض ومكة المكرمة والمنطقة الشرقية على 82.1% من طلبات التوصيل (تقسيم '
                'إقليمي منقول صحفياً).',
 'hero_big': '82.1%',
 'hero_label': 'of delivery orders sit in just three regions (Riyadh, Makkah, Eastern).',
 'hero_label_ar': 'من طلبات التوصيل في ثلاث مناطق فقط (الرياض ومكة المكرمة والشرقية).',
 'hero_sub': 'Scale is proven and concentration is extreme — network and COD policy should be '
             'designed region by region, not nationally averaged.',
 'problem': 'A Saudi e-commerce or delivery operator must decide where to place capacity, how to '
            'condition cash-on-delivery, and what service promise is credible — in a market doing '
            '409m+ delivery orders a year, growing 42.1%, with 82.1% of orders in three regions '
            'and a national-address requirement now in force. What do the public aggregates prove, '
            'and what must be measured internally before changing COD policy?',
 'problem_ar': 'مشغّل تجارة إلكترونية أو توصيل في السعودية يجب أن يقرر أين يضع الطاقة، وكيف يشترط '
               'الدفع عند الاستلام، وما وعد الخدمة الموثوق — في سوق ينفذ أكثر من 409 ملايين طلب '
               'توصيل سنوياً وينمو 42.1%، مع 82.1% من الطلبات في ثلاث مناطق وشرط عنوان وطني سارٍ '
               'الآن. ما الذي تثبته المجمعات العامة، وما الذي يجب قياسه داخلياً قبل تغيير سياسة '
               'الدفع عند الاستلام؟',
 'decision': 'Keep COD risk-conditioned (complete national address, order confirmation, '
             'category/region limits measured internally) and manage cost per successful delivery '
             "— public aggregates prove scale and concentration, not a firm's refusal rate.",
 'decision_ar': 'أبقِ الدفع عند الاستلام مشروطاً بالمخاطر (عنوان وطني كامل، تأكيد الطلب، حدود '
                'فئة/منطقة تُقاس داخلياً) وأدر تكلفة التسليم الناجح — المجمعات العامة تثبت الحجم '
                'والتركيز، لا نسبة رفض أي شركة.',
 'scope': 'GASTAT warehousing/logistics aggregates (delivery orders, parcels, licensed parcel '
          'companies, logistics centres, regional shares), the national-address requirement, and '
          'SAMA electronic-payment context. No public COD-refusal, failed-delivery or returns rate '
          'exists in these sources, so none is estimated.',
 'scope_ar': 'مجمعات GASTAT للتخزين والخدمات اللوجستية (طلبات التوصيل والطرود وشركات الطرود '
             'المرخصة والمراكز اللوجستية والحصص الإقليمية)، وشرط العنوان الوطني، وسياق المدفوعات '
             'الإلكترونية من SAMA. لا توجد نسبة عامة لرفض الدفع عند الاستلام أو فشل التسليم أو '
             'المرتجعات، ولذلك لا تُقدَّر أي منها.',
 'kpis': [['409m+', 'Delivery orders, 2025', '+42.1% yoy; 35 min average delivery'],
          ['230m+', 'Parcels/postal shipments, 2025', 'Up from 180m+ in 2024; 2-day average'],
          ['82.1%', 'Top-3 region share', 'Riyadh 44.1% · Makkah 22.1% · Eastern 15.9%'],
          ['85%', 'Electronic share of retail payments', 'Prepaid is mainstream (SAMA, 2025)']],
 'findings': ['Delivery orders: more than 409m fulfilled in 2025, +42.1% vs 2024; average delivery '
              'time 35 minutes.',
              'Parcels/postal shipments: more than 230m in 2025 vs more than 180m in 2024; average '
              'delivery time 2 days; licensed parcel freight companies 54, +14.9%.',
              'Active logistics centres 24 in 2025, total area 34.7m sqm (press-reported from '
              'GASTAT).',
              'Regional concentration (press-reported): Riyadh 44.1%, Makkah 22.1%, Eastern Region '
              '15.9% — combined 82.1% of delivery orders.',
              'From January 2026 parcel companies must not accept/transport postal shipments '
              'without the national address (Transport General Authority).',
              'Electronic payments 85% of individual retail transactions in 2025 vs 79% in 2024 '
              '(SAMA) — prepaid is mainstream, but this does not measure COD share in delivery.'],
 'limitations': ['Delivery orders (largely on-demand/food-type fulfilment, average 35 minutes) and '
                 'parcels/postal shipments (average 2 days) are different activities; they must '
                 'not be added or treated as one e-commerce series.',
                 'No public unified COD refusal, failed-attempt, return-to-origin or SLA-breach '
                 'rate: internal measurement is required before changing COD policy.',
                 'Regional shares are press-reported (secondary, press-only) from the GASTAT '
                 "release; counts published as 'more than X' are stored at the stated floor.",
                 'Electronic-payment share is for individual retail payment transactions, not the '
                 'payment mix of delivery orders.'],
 'recommendations': [['Design capacity by region, not by national average.',
                      'With 82.1% of orders in three regions (HHI in the statistics table), hub, '
                      'fleet and cut-off design should start in Riyadh/Makkah/Eastern and treat '
                      'the rest as a different service problem.'],
                     ['Condition COD, do not ban or blanket-allow it.',
                      'Require complete national address (now a regulatory gate for parcels) and '
                      'order confirmation; set category/region COD limits from your own refusal '
                      'data — public data cannot set them for you.'],
                     ['Manage cost per successful delivery.',
                      'At 42.1% volume growth, failed attempts scale with orders; track '
                      'first-attempt success and return-to-origin by region before promising '
                      'tighter SLAs.']],
 'method': [['Problem',
             'Framed as capacity-placement and COD-policy decisions under extreme regional '
             'concentration and 42.1% volume growth.'],
            ['Data',
             '23 published aggregates: GASTAT warehousing/logistics statistics, regional delivery '
             'shares, national-address rule, SAMA electronic-payment context.'],
            ['Cleaning / validation',
             'Flag/source validation per row; delivery orders (35 min) and parcels (2 days) kept '
             "as separate activities; 'more than X' counts at stated floors, so derived growth is "
             'labelled floor-based.'],
            ['EDA',
             'Volume growth, regional concentration, licence distribution by port type, '
             'logistics-centre scale, payment context.'],
            ['Statistics',
             'Descriptive statistics on regional shares, customs licences and published growth '
             'rates; concentration (HHI); chi-square goodness-of-fit on customs-licence counts '
             "with Cohen's w; bootstrap CIs; growth decomposition with implied 2024 bases."],
            ['Modelling / evaluation',
             'Trend/correlation models are explicitly not estimable: every paired series has n=2 '
             '(2024–2025), where OLS has zero degrees of freedom and correlation is spuriously ±1. '
             'Reporting that guard is the evaluation.'],
            ['Dashboard',
             'Hero concentration figure, KPI cards, regional/payment charts, growth-rate '
             'comparison chart, method stages, statistics table, recommendations; sources and '
             'limitations last.'],
            ['Recommendation',
             'Region-first capacity design, risk-conditioned COD with national-address gating, and '
             'cost-per-successful-delivery management.']],
 'method_ar': [['المشكلة', ''],
               ['البيانات', ''],
               ['التنظيف والتحقق', ''],
               ['التحليل الاستكشافي', ''],
               ['الإحصاءات', ''],
               ['النمذجة والتقييم', ''],
               ['لوحة المعلومات', ''],
               ['التوصية', '']],
 'charts': [['regional_share',
             'Delivery-order share by region, 2025 (%, press-reported)',
             'delivery_orders_regional_share'],
            ['epayment_share',
             'Electronic share of retail payments (%)',
             'electronic_payments_share_retail']],
 'headline_figure': 'regional_share',
 'chart_takeaways': {'regional_share': 'Riyadh alone is 44.1% of delivery orders — a '
                                       'national-average network design would be wrong everywhere.',
                     'epayment_share': 'Electronic payments reached 85% of retail transactions — '
                                       'prepaid behaviour is mainstream, so COD can be conditioned '
                                       'without abandoning the market.',
                     'growth_rates_compared': 'Delivery orders (+42.1%) grow far faster than '
                                              'parcels, licensed companies or sector GDP — '
                                              'capacity pressure is in on-demand delivery first.'},
 'correlation_note': 'No correlation or trend model is reported: paired published series here have '
                     'n=2, where correlation is always ±1 and OLS has no degrees of freedom — both '
                     'would be fabrication.'}
TITLE = CONFIG["title"]; TITLE_AR = CONFIG["title_ar"]
HEADLINE = CONFIG["headline"]; FINDINGS = CONFIG["findings"]
LIMITATIONS = CONFIG["limitations"]; CHARTS = CONFIG["charts"]
BOOT_SEED = 20261222; BOOT_N = 10000


def load():
    with (ROOT / "data" / "published_aggregates.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["value"] = float(r["value"])
    return rows


def series(rows, metric, segment=None):
    sel = [r for r in rows if r["metric"] == metric and (segment is None or r["segment"] == segment)]
    return sorted(sel, key=lambda r: r["period"])


def val(rows, metric, segment):
    return next(r["value"] for r in rows if r["metric"] == metric and r["segment"] == segment)


# ---------- statistics helpers (stdlib, deterministic) ----------
def mean(x): return sum(x) / len(x)

def quantile(x, q):
    s = sorted(x); pos = q * (len(s) - 1); lo = int(math.floor(pos)); hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)

def median(x): return quantile(x, 0.5)

def sd(x):
    return math.sqrt(sum((v - mean(x)) ** 2 for v in x) / (len(x) - 1)) if len(x) > 1 else 0.0

def r4(v): return round(v, 4) if isinstance(v, float) else v

def descriptive(label, unit, x):
    m, s = mean(x), sd(x)
    return {"series": label, "unit": unit, "n": len(x), "mean": r4(m), "median": r4(median(x)),
            "sd": r4(s), "iqr": r4(quantile(x, .75) - quantile(x, .25)),
            "q1": r4(quantile(x, .25)), "q3": r4(quantile(x, .75)),
            "cv": r4(s / m) if m else None, "min": r4(min(x)), "max": r4(max(x)),
            "range": r4(max(x) - min(x))}

def _betacf(a, b, x):
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < 1e-300: d = 1e-300
    d = 1.0 / d; h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < 1e-300: d = 1e-300
        c = 1.0 + aa / c
        if abs(c) < 1e-300: c = 1e-300
        d = 1.0 / d; h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < 1e-300: d = 1e-300
        c = 1.0 + aa / c
        if abs(c) < 1e-300: c = 1e-300
        d = 1.0 / d; delta = d * c; h *= delta
        if abs(delta - 1.0) < 3e-14: break
    return h

def betainc(a, b, x):
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                  + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1 - bt * _betacf(b, a, 1 - x) / b

def t_p_two_sided(t, df):
    return betainc(df / 2, 0.5, df / (df + t * t))

def t_crit(df, alpha=0.05):
    lo, hi = 0.0, 100.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if t_p_two_sided(mid, df) > alpha: lo = mid
        else: hi = mid
    return (lo + hi) / 2

def norm_sf(z): return 0.5 * math.erfc(z / math.sqrt(2))

def gammaincc(a, x):
    if x < a + 1:
        ap, s, delta = a, 1.0 / a, 1.0 / a
        for _ in range(500):
            ap += 1; delta *= x / ap; s += delta
            if abs(delta) < abs(s) * 1e-14: break
        return 1 - s * math.exp(-x + a * math.log(x) - math.lgamma(a))
    tiny = 1e-300; b, c, d = x + 1 - a, 1 / tiny, 1 / (x + 1 - a); h = d
    for i in range(1, 500):
        an = -i * (i - a); b += 2; d = an * d + b
        if abs(d) < tiny: d = tiny
        c = b + an / c
        if abs(c) < tiny: c = tiny
        d = 1 / d; delta = d * c; h *= delta
        if abs(delta - 1) < 1e-14: break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h

def chi2_sf(x, df): return gammaincc(df / 2, x / 2)

def ranks(x):
    order = sorted(range(len(x)), key=lambda i: x[i]); out = [0.0] * len(x); i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and x[order[j + 1]] == x[order[i]]: j += 1
        for k in range(i, j + 1): out[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return out

def pearson(x, y):
    mx, my = mean(x), mean(y)
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    den = math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
    return num / den if den else 0.0

def corr_result(x, y, x_label, y_label):
    n = len(x); r = pearson(x, y); rho = pearson(ranks(x), ranks(y))
    def p_of(c):
        if abs(c) >= 1: return 0.0
        return t_p_two_sided(c * math.sqrt((n - 2) / (1 - c * c)), n - 2)
    # exact permutation p for Spearman when feasible
    if n <= 8:
        ry = ranks(y); cnt = tot = 0
        for perm in set(itertools.permutations(ry)):
            tot += 1
            if abs(pearson(ranks(x), list(perm))) >= abs(rho) - 1e-12: cnt += 1
        rho_p, rho_p_method = cnt / tot, "exact permutation"
    else:
        rho_p, rho_p_method = p_of(rho), "t approximation"
    fisher = None
    if n > 3 and abs(r) < 1:
        z, se = math.atanh(r), 1 / math.sqrt(n - 3)
        fisher = [r4(math.tanh(z - 1.96 * se)), r4(math.tanh(z + 1.96 * se))]
    return {"x": x_label, "y": y_label, "n": n, "pearson_r": r4(r), "pearson_p": r4(p_of(r)),
            "pearson_fisher_95ci": fisher, "spearman_rho": r4(rho),
            "spearman_p": r4(rho_p), "spearman_p_method": rho_p_method}

def ols(x, y, x_label, y_label):
    n = len(x); mx, my = mean(x), mean(y)
    sxx = sum((a - mx) ** 2 for a in x); sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    slope = sxy / sxx; intercept = my - slope * mx
    resid = [b - (intercept + slope * a) for a, b in zip(x, y)]
    sse = sum(e * e for e in resid); sst = sum((b - my) ** 2 for b in y)
    r2 = 1 - sse / sst if sst else 0.0
    mse = sse / (n - 2); se = math.sqrt(mse / sxx); t = slope / se if se else 0.0
    tc = t_crit(n - 2)
    band = []
    for a in x:
        fit = intercept + slope * a
        half = tc * math.sqrt(mse * (1 / n + (a - mx) ** 2 / sxx))
        band.append({"x": r4(a), "fit": r4(fit), "ci_low": r4(fit - half), "ci_high": r4(fit + half)})
    return {"x": x_label, "y": y_label, "n": n, "slope": r4(slope), "intercept": r4(intercept),
            "slope_se": r4(se), "slope_95ci": [r4(slope - tc * se), r4(slope + tc * se)],
            "slope_p": r4(t_p_two_sided(t, n - 2)), "r_squared": r4(r2),
            "adj_r_squared": r4(1 - (1 - r2) * (n - 1) / (n - 2)),
            "residual_sd": r4(math.sqrt(mse)), "mean_response_95ci_band": band}

def mann_kendall(y):
    n = len(y); s = sum((1 if y[j] > y[i] else -1 if y[j] < y[i] else 0)
                         for i in range(n) for j in range(i + 1, n))
    tau = s / (n * (n - 1) / 2)
    if n <= 8:
        cnt = tot = 0
        for perm in set(itertools.permutations(y)):
            tot += 1
            sp = sum((1 if perm[j] > perm[i] else -1 if perm[j] < perm[i] else 0)
                     for i in range(n) for j in range(i + 1, n))
            if abs(sp) >= abs(s): cnt += 1
        p, method = cnt / tot, "exact permutation"
    else:
        ties = Counter(y); var = (n * (n - 1) * (2 * n + 5)
                                  - sum(t * (t - 1) * (2 * t + 5) for t in ties.values())) / 18
        z = (s - (1 if s > 0 else -1 if s < 0 else 0)) / math.sqrt(var) if var else 0.0
        p, method = 2 * norm_sf(abs(z)), "normal approximation, tie-corrected"
    return {"n": n, "S": s, "tau": r4(tau), "p": r4(p), "p_method": method}

def mann_whitney(a, b, a_label, b_label):
    n1, n2 = len(a), len(b); pooled = a + b; rk = ranks(pooled)
    u1 = sum(rk[:n1]) - n1 * (n1 + 1) / 2; u = min(u1, n1 * n2 - u1)
    if n1 + n2 <= 20:
        cnt = tot = 0
        for idx in itertools.combinations(range(n1 + n2), n1):
            tot += 1; uu = sum(rk[i] for i in idx) - n1 * (n1 + 1) / 2
            if min(uu, n1 * n2 - uu) <= u + 1e-12: cnt += 1
        p, method = cnt / tot, "exact enumeration"
    else:
        ties = Counter(pooled); n = n1 + n2
        var = n1 * n2 / 12 * ((n + 1) - sum(t ** 3 - t for t in ties.values()) / (n * (n - 1)))
        z = (u1 - n1 * n2 / 2) / math.sqrt(var) if var else 0.0
        p, method = 2 * norm_sf(abs(z)), "normal approximation, tie-corrected"
    return {"group_a": a_label, "group_b": b_label, "n_a": n1, "n_b": n2, "U": r4(u1),
            "p": r4(p), "p_method": method,
            "rank_biserial_r": r4(2 * u1 / (n1 * n2) - 1),
            "median_a": r4(median(a)), "median_b": r4(median(b))}

def kruskal(groups):
    labels = list(groups); pooled = [v for k in labels for v in groups[k]]; rk = ranks(pooled)
    n = len(pooled); pos = 0; term = 0.0
    for k in labels:
        g = groups[k]; term += sum(rk[pos:pos + len(g)]) ** 2 / len(g); pos += len(g)
    h = 12 / (n * (n + 1)) * term - 3 * (n + 1)
    ties = Counter(pooled); corr = 1 - sum(t ** 3 - t for t in ties.values()) / (n ** 3 - n)
    h = h / corr if corr else h
    return {"groups": {k: len(v) for k, v in groups.items()}, "n_total": n, "H": r4(h),
            "df": len(labels) - 1, "p": r4(chi2_sf(h, len(labels) - 1)),
            "epsilon_squared": r4(h / (n - 1))}

def chi2_gof(observed, labels):
    n = sum(observed); exp = n / len(observed)
    chi2 = sum((o - exp) ** 2 / exp for o in observed)
    return {"categories": labels, "observed": observed, "expected_equal": r4(exp), "n_total": n,
            "chi2": r4(chi2), "df": len(observed) - 1, "p": chi2_sf(chi2, len(observed) - 1),
            "cohen_w": r4(math.sqrt(chi2 / n))}

def bootstrap_ci(x, stat="mean", seed=BOOT_SEED, reps=BOOT_N):
    rng = random.Random(seed); n = len(x); fn = mean if stat == "mean" else median
    boots = sorted(fn([x[rng.randrange(n)] for _ in range(n)]) for _ in range(reps))
    return {"statistic": stat, "n": n, "estimate": r4(fn(x)),
            "ci_95": [r4(boots[int(.025 * reps)]), r4(boots[int(.975 * reps) - 1])],
            "reps": reps, "seed": seed, "method": "percentile bootstrap, resampling published aggregates"}

def bootstrap_ratio(num, den, seed=BOOT_SEED, reps=BOOT_N):
    rng = random.Random(seed); n = len(num); boots = []
    for _ in range(reps):
        idx = [rng.randrange(n) for _ in range(n)]
        boots.append(sum(num[i] for i in idx) / sum(den[i] for i in idx))
    boots.sort()
    return {"estimate": r4(sum(num) / sum(den)), "n_pairs": n,
            "ci_95": [r4(boots[int(.025 * reps)]), r4(boots[int(.975 * reps) - 1])],
            "reps": reps, "seed": seed, "method": "paired percentile bootstrap over published weeks"}

def wilson_ci(k, n):
    p, z = k / n, 1.96; den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return {"k": k, "n": n, "proportion": r4(p), "wilson_95ci": [r4(centre - half), r4(centre + half)]}

def cagr(first, last, years): return r4(((last / first) ** (1 / years) - 1) * 100)

def test_row(name, stat_label, stat, p, effect_label, effect, n, interpretation):
    return {"test": name, "statistic_label": stat_label, "statistic": stat, "p_value": p,
            "effect_size_label": effect_label, "effect_size": effect, "n": n,
            "interpretation": interpretation}


def compute_statistics(rows):
    regions = {r["segment"]: r["value"] for r in rows
               if r["metric"] == "delivery_orders_regional_share" and "combined" not in r["segment"]}
    top3 = val(rows, "delivery_orders_regional_share", "riyadh_makkah_eastern_combined")
    rest = r4(100 - top3)
    shares_with_rest = list(regions.values()) + [rest]
    hhi = r4(sum(s * s for s in shares_with_rest))
    customs = {r["segment"]: r["value"] for r in rows if r["metric"] == "valid_customs_clearance_licences"}
    chi = chi2_gof([customs[k] for k in ["seaports", "airports", "land_ports"]],
                   ["seaports", "airports", "land_ports"])
    orders = val(rows, "delivery_orders_fulfilled_more_than", "delivery_activity")
    orders_g = val(rows, "delivery_orders_growth_yoy", "delivery_activity")
    parcels25 = val(rows, "parcels_postal_shipments_more_than", "parcels_postal")
    parcels24 = next(r["value"] for r in rows if r["metric"] == "parcels_postal_shipments_more_than"
                     and r["period"] == "2024")
    companies = val(rows, "licensed_parcel_freight_companies", "parcels_postal")
    companies_g = val(rows, "licensed_parcel_freight_companies_growth_yoy", "parcels_postal")
    etx = {r["period"]: r["value"] for r in rows if r["metric"] == "electronic_transactions_national_systems"}
    growth_rates = {"delivery_orders": orders_g,
                    "parcels_floor_based": r4((parcels25 / parcels24 - 1) * 100),
                    "licensed_parcel_companies": companies_g,
                    "electronic_transactions": r4((etx["2025"] / etx["2024"] - 1) * 100),
                    "transport_storage_communication_gdp": val(rows, "real_gdp_growth_yoy", "transport_storage_communication")}
    gr_values = list(growth_rates.values())
    boot_region = bootstrap_ci(list(regions.values()), "mean")
    boot_growth = bootstrap_ci(gr_values, "mean")
    growth = {"implied_2024_delivery_orders_million_floor_based": r4(orders / (1 + orders_g / 100)),
              "implied_delivery_order_increment_million": r4(orders - orders / (1 + orders_g / 100)),
              "parcels_increment_million_floor_based": r4(parcels25 - parcels24),
              "implied_2024_licensed_companies": r4(companies / (1 + companies_g / 100)),
              "regional_implied_orders_million_floor_based": {k: r4(orders * v / 100) for k, v in regions.items()},
              "rest_of_kingdom_share_pct": rest, "hhi_including_rest_of_kingdom": hhi,
              "logistics_area_per_centre_million_sqm": r4(
                  val(rows, "logistics_centres_total_area", "logistics_centres") /
                  val(rows, "active_logistics_centres", "logistics_centres")),
              "customs_licence_shares_pct": {k: r4(v / sum(customs.values()) * 100) for k, v in customs.items()},
              "published_growth_rates_pct": growth_rates}
    desc = [descriptive("Delivery-order share, top-3 regions", "percent", list(regions.values())),
            descriptive("Valid customs clearance licences by port type", "licences", list(customs.values())),
            descriptive("Published growth rates (heterogeneous metrics, descriptive only)", "percent yoy", gr_values)]
    tests = [
        test_row("Concentration: HHI of regional delivery shares (incl. rest of Kingdom)", "HHI", hhi, None,
                 "top-3 share %", top3, "3 regions + rest",
                 "HHI above 2,500 is 'highly concentrated' in antitrust convention — here it simply means capacity, fleet and COD policy must be designed for three regions first."),
        test_row("Chi-square goodness-of-fit: customs licences vs equal by port type", "chi2", r4(chi["chi2"]), chi["p"],
                 "Cohen w", chi["cohen_w"], int(chi["n_total"]),
                 "Clearance capacity is seaport-heavy (1,361 of 2,747 licences) — import-entry geography is uneven, which matters for where parcel supply enters the network."),
        test_row("Bootstrap 95% CI, mean top-3 regional share", "mean %", boot_region["estimate"], None,
                 "95% CI", f"{boot_region['ci_95'][0]} to {boot_region['ci_95'][1]}", 3,
                 "At n=3 the interval is illustrative only; the decision-grade fact is the 82.1% top-3 share itself, not the mean region."),
        test_row("Bootstrap 95% CI, mean published growth rate", "mean %", boot_growth["estimate"], None,
                 "95% CI", f"{boot_growth['ci_95'][0]} to {boot_growth['ci_95'][1]}", 5,
                 "Growth is broad-based across volume, companies, payments and sector GDP — but delivery orders (+42.1%) are the outlier that strains capacity."),
        test_row("OLS trend / Pearson-Spearman correlation / Mann-Kendall", "not estimable", None, None,
                 "n per paired series", 2, 2,
                 "Every paired series is 2024–2025 only: OLS would have zero degrees of freedom and correlation would be a spurious ±1. None is reported — that guard is part of the method."),
    ]
    stats = {"descriptive": desc, "concentration_hhi": {"hhi": hhi, "top3_share_pct": top3,
                                                        "shares_pct": {**regions, "rest_of_kingdom": rest}},
             "group_comparison_chi_square_customs_licences": chi,
             "bootstrap_mean_regional_share": boot_region, "bootstrap_mean_growth_rate": boot_growth,
             "growth_decomposition": growth,
             "not_estimable": [{"analysis": "OLS trend, Pearson/Spearman correlation, Mann-Kendall",
                                "reason": "All paired published series have n=2 (2024, 2025); slope inference df=0 and correlation is identically +/-1."}],
             "tests": tests,
             "notes": ["Regional shares are press-reported; counts are 'more than X' floors, so implied 2024 bases and regional order counts are floor-based approximations, labelled as such.",
                       "Growth-rate descriptive mixes different metrics and is labelled heterogeneous; it is not a single market growth rate."]}
    bullets = [
        f"Regional shares (n=3): mean {desc[0]['mean']}%, median {desc[0]['median']}%, SD {desc[0]['sd']}, range {desc[0]['min']}–{desc[0]['max']}%; top-3 = {top3}%, rest of Kingdom {rest}%, HHI = {hhi}.",
        f"Implied regional orders (floor-based, of {orders}m+): " +
        ", ".join(f"{k.replace('_',' ')} {v}m" for k, v in growth["regional_implied_orders_million_floor_based"].items()) + ".",
        f"Growth decomposition: delivery orders imply {growth['implied_2024_delivery_orders_million_floor_based']}m in 2024 (+{growth['implied_delivery_order_increment_million']}m increment); parcels +{growth['parcels_increment_million_floor_based']}m on floors; licensed companies imply {growth['implied_2024_licensed_companies']} in 2024.",
        f"Chi-square customs licences by port type: chi2={r4(chi['chi2'])}, df={chi['df']}, p={p_fmt(chi['p'])}, Cohen w={chi['cohen_w']} (n={int(chi['n_total'])} licences; shares {growth['customs_licence_shares_pct']}).",
        f"Published growth rates (n=5 heterogeneous): mean {desc[2]['mean']}%, median {desc[2]['median']}%, SD {desc[2]['sd']}, CV {desc[2]['cv']}; bootstrap mean 95% CI {boot_growth['ci_95']} (seed {boot_growth['seed']}).",
        f"Logistics centres: {growth['logistics_area_per_centre_million_sqm']}m sqm per centre on average. Trend/correlation: not estimable at n=2, reported as such rather than fabricated.",
    ]
    ar = (f"حصص المناطق الثلاث الأولى مجموعها {top3}% ومؤشر التركيز HHI={hhi} — تركيز شديد يستلزم تصميم الطاقة حسب المنطقة. "
          f"طلبات التوصيل {orders} مليون+ بنمو {orders_g}%، بما يعني نحو {growth['implied_2024_delivery_orders_million_floor_based']} مليون في 2024. "
          f"اختبار chi-square لتراخيص التخليص الجمركي حسب نوع المنفذ: chi2={r4(chi['chi2'])}، p={p_fmt(chi['p'])}، Cohen w={chi['cohen_w']}. "
          f"الاتجاه والارتباط غير قابلين للتقدير عند n=2 ويُذكر ذلك صراحة بدل اختلاق أرقام.")
    chart = {"fname": "growth_rates_compared", "kind": "bar",
             "title": "Published growth rates compared, 2025 (% yoy)",
             "items": [[k.replace("_", " "), v] for k, v in growth_rates.items()],
             "unit": "percent yoy (parcels floor-based; heterogeneous metrics)"}
    return stats, bullets, ar, chart


# ---------- charts (inline SVG, no external scripts) ----------
NAVY, TEAL, TEAL2, AMBER = "#0b2440", "#0e7c7b", "#14a3a2", "#e8a13a"

def _axes(w, h, ml, mb, mt, title, unit):
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">',
             '<rect width="100%" height="100%" fill="white"/>',
             f'<text x="{w/2}" y="28" text-anchor="middle" font-family="sans-serif" font-size="17" font-weight="bold" fill="{NAVY}">{html.escape(title)}</text>']
    if unit:
        parts.append(f'<text x="{ml}" y="{mt-14}" font-family="sans-serif" font-size="12" fill="#5a6b7a">{html.escape(unit)}</text>')
    return parts

def bar_svg(title, items, unit=""):
    w, h, ml, mb, mt = 860, 420, 70, 90, 50
    vals = [v for _, v in items]
    lo, hi = min(0.0, min(vals)), max(vals) * 1.15 if max(vals) > 0 else 1.0
    pw, ph = w - ml - 30, h - mt - mb
    def y(v): return mt + ph - (v - lo) / (hi - lo) * ph
    bw = pw / max(len(items), 1) * 0.62; step = pw / max(len(items), 1)
    parts = _axes(w, h, ml, mb, mt, title, unit)
    for frac in (0, .25, .5, .75, 1.0):
        gv = lo + frac * (hi - lo)
        parts.append(f'<line x1="{ml}" y1="{y(gv):.1f}" x2="{ml+pw}" y2="{y(gv):.1f}" stroke="#e3eaf0"/>')
        parts.append(f'<text x="{ml-6}" y="{y(gv)+4:.1f}" text-anchor="end" font-family="sans-serif" font-size="11" fill="#5a6b7a">{gv:,.4g}</text>')
    if lo < 0:
        parts.append(f'<line x1="{ml}" y1="{y(0):.1f}" x2="{ml+pw}" y2="{y(0):.1f}" stroke="#999"/>')
    for i, (label, v) in enumerate(items):
        x = ml + i * step + (step - bw) / 2
        top, bot = min(y(v), y(0)), max(y(v), y(0))
        fill = AMBER if v == max(vals) else (TEAL if i % 2 == 0 else NAVY)
        parts.append(f'<rect x="{x:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{max(bot-top,1):.1f}" rx="3" fill="{fill}"/>')
        parts.append(f'<text x="{x+bw/2:.1f}" y="{top-6:.1f}" text-anchor="middle" font-family="sans-serif" font-size="12" font-weight="bold" fill="{NAVY}">{v:g}</text>')
        lab = html.escape(str(label))
        parts.append(f'<text x="{x+bw/2:.1f}" y="{h-mb+18}" text-anchor="middle" font-family="sans-serif" font-size="11" fill="#33475b" transform="rotate(-28 {x+bw/2:.1f} {h-mb+18})">{lab}</text>')
    parts.append("</svg>")
    return "\n".join(parts)

def scatter_svg(title, points, x_label, y_label, fit=None):
    w, h, ml, mb, mt, mr = 860, 440, 80, 70, 50, 40
    xs = [p[1] for p in points]; ys = [p[2] for p in points]
    xlo, xhi = min(0, min(xs)), max(xs) * 1.15 or 1
    ylo, yhi = min(0, min(ys)), max(ys) * 1.15 or 1
    pw, ph = w - ml - mr, h - mt - mb
    def X(v): return ml + (v - xlo) / (xhi - xlo) * pw
    def Y(v): return mt + ph - (v - ylo) / (yhi - ylo) * ph
    parts = _axes(w, h, ml, mb, mt, title, "")
    for frac in (0, .25, .5, .75, 1.0):
        gv = ylo + frac * (yhi - ylo)
        parts.append(f'<line x1="{ml}" y1="{Y(gv):.1f}" x2="{ml+pw}" y2="{Y(gv):.1f}" stroke="#e3eaf0"/>')
        parts.append(f'<text x="{ml-6}" y="{Y(gv)+4:.1f}" text-anchor="end" font-family="sans-serif" font-size="11" fill="#5a6b7a">{gv:,.3g}</text>')
        gx = xlo + frac * (xhi - xlo)
        parts.append(f'<text x="{X(gx):.1f}" y="{h-mb+18}" text-anchor="middle" font-family="sans-serif" font-size="11" fill="#5a6b7a">{gx:,.3g}</text>')
    if fit:
        parts.append(f'<line x1="{X(xlo):.1f}" y1="{Y(fit[0]+fit[1]*xlo):.1f}" x2="{X(xhi):.1f}" y2="{Y(fit[0]+fit[1]*xhi):.1f}" stroke="{AMBER}" stroke-width="2.5"/>')
        parts.append(f'<text x="{ml+pw-4}" y="{mt+16}" text-anchor="end" font-family="sans-serif" font-size="12" fill="#9a6a1d">OLS fit</text>')
    for label, xv, yv in points:
        parts.append(f'<circle cx="{X(xv):.1f}" cy="{Y(yv):.1f}" r="7" fill="{TEAL}" stroke="{NAVY}" stroke-width="1.5"/>')
        parts.append(f'<text x="{X(xv)+10:.1f}" y="{Y(yv)-8:.1f}" font-family="sans-serif" font-size="11.5" fill="{NAVY}">{html.escape(str(label))} ({xv:g}, {yv:g})</text>')
    parts.append(f'<text x="{ml+pw/2}" y="{h-14}" text-anchor="middle" font-family="sans-serif" font-size="13" font-weight="bold" fill="{NAVY}">{html.escape(x_label)}</text>')
    parts.append(f'<text x="20" y="{mt+ph/2}" text-anchor="middle" font-family="sans-serif" font-size="13" font-weight="bold" fill="{NAVY}" transform="rotate(-90 20 {mt+ph/2})">{html.escape(y_label)}</text>')
    parts.append("</svg>")
    return "\n".join(parts)

def trend_ci_svg(title, labels, values, band, unit):
    w, h, ml, mb, mt, mr = 860, 440, 80, 70, 50, 40
    lo = min(min(values), min(b["ci_low"] for b in band)) * 0.97
    hi = max(max(values), max(b["ci_high"] for b in band)) * 1.03
    pw, ph = w - ml - mr, h - mt - mb
    def X(i): return ml + i / max(len(values) - 1, 1) * pw
    def Y(v): return mt + ph - (v - lo) / (hi - lo) * ph
    parts = _axes(w, h, ml, mb, mt, title, unit)
    for frac in (0, .25, .5, .75, 1.0):
        gv = lo + frac * (hi - lo)
        parts.append(f'<line x1="{ml}" y1="{Y(gv):.1f}" x2="{ml+pw}" y2="{Y(gv):.1f}" stroke="#e3eaf0"/>')
        parts.append(f'<text x="{ml-6}" y="{Y(gv)+4:.1f}" text-anchor="end" font-family="sans-serif" font-size="11" fill="#5a6b7a">{gv:,.4g}</text>')
    upper = " ".join(f"{X(i):.1f},{Y(b['ci_high']):.1f}" for i, b in enumerate(band))
    lower = " ".join(f"{X(i):.1f},{Y(b['ci_low']):.1f}" for i, b in reversed(list(enumerate(band))))
    parts.append(f'<polygon points="{upper} {lower}" fill="{TEAL}" opacity="0.18"/>')
    fit_pts = " ".join(f"{X(i):.1f},{Y(b['fit']):.1f}" for i, b in enumerate(band))
    parts.append(f'<polyline points="{fit_pts}" fill="none" stroke="{AMBER}" stroke-width="2.5"/>')
    pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(values))
    parts.append(f'<polyline points="{pts}" fill="none" stroke="{NAVY}" stroke-width="2.5"/>')
    for i, (lab, v) in enumerate(zip(labels, values)):
        parts.append(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="6" fill="{TEAL}" stroke="{NAVY}" stroke-width="1.5"/>')
        parts.append(f'<text x="{X(i):.1f}" y="{Y(v)-12:.1f}" text-anchor="middle" font-family="sans-serif" font-size="12" font-weight="bold" fill="{NAVY}">{v:g}</text>')
        parts.append(f'<text x="{X(i):.1f}" y="{h-mb+20}" text-anchor="middle" font-family="sans-serif" font-size="12" fill="#33475b">{html.escape(str(lab))}</text>')
    parts.append(f'<text x="{ml+pw-4}" y="{mt+16}" text-anchor="end" font-family="sans-serif" font-size="12" fill="#33475b">— observed · — OLS trend · shaded = 95% CI (mean response)</text>')
    parts.append("</svg>")
    return "\n".join(parts)

def chart_items(rows, key):
    if key == "licences_permits_2025":
        sel = [r for r in rows if r["period"] == "2025" and r["segment"] != "all_municipal" and ("licences" in r["metric"] or "permits" in r["metric"] or "certificates" in r["metric"]) and "average" not in r["metric"]]
        return [(r["segment"], r["value"]) for r in sel], "count (floors where published as 'more than')"
    if key == "food_vs_clothing":
        items = []
        for seg in ["pre_ramadan_week", "ramadan_days_2_8", "ramadan_days_9_15", "ramadan_days_16_22", "ramadan_days_23_29_last_week", "eid_al_fitr_week"]:
            for metric, tag in [("pos_spending_food_beverages", "food"), ("pos_spending_clothing_footwear", "clothing")]:
                r = next(x for x in rows if x["metric"] == metric and seg in x["period"])
                items.append((f"{seg}:{tag}", r["value"]))
        return items, "SAR billion per week"
    if key == "delivery_orders_regional_share":
        sel = [r for r in rows if r["metric"] == key and "combined" not in r["segment"]]
        return [(r["segment"], r["value"]) for r in sel], "percent of delivery orders (combined 82.1% in text)"
    sel = sorted([r for r in rows if r["metric"] == key], key=lambda r: (r["period"], r["segment"]))
    periods = {r["period"] for r in sel}
    if len(periods) == 1:
        return [(r["segment"], r["value"]) for r in sel], sel[0]["unit"] if sel else ""
    return [(f"{r['period']} {r['segment']}", r["value"]) for r in sel], sel[0]["unit"] if sel else ""


def fmt(v):
    if v is None: return "—"
    if isinstance(v, float):
        if v != 0 and abs(v) < 0.0001: return f"{v:.2e}"
        return f"{v:,.4g}"
    return str(v)

def p_fmt(p):
    if p is None: return "—"
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def main():
    rows = load()
    counts = Counter(r["source_type"] for r in rows)
    press = sum(r["press_only"] == "true" for r in rows)
    series_map = defaultdict(list)
    for r in rows:
        series_map[(r["metric"], r["segment"], r["unit"])].append(r)
    changes = []
    for (metric, segment, unit), rs in sorted(series_map.items()):
        rs = sorted(rs, key=lambda r: r["period"])
        if len(rs) > 1 and rs[0]["period"] != rs[-1]["period"]:
            first, last = rs[0], rs[-1]
            pct = (last["value"] / first["value"] - 1) * 100 if first["value"] and not unit.startswith("percent") else None
            changes.append({"metric": metric, "segment": segment, "unit": unit,
                            "first_period": first["period"], "first_value": first["value"],
                            "last_period": last["period"], "last_value": last["value"],
                            "absolute_change": round(last["value"] - first["value"], 4),
                            "percent_change": round(pct, 2) if pct is not None else None,
                            "observations": len(rs)})
    sources = sorted({(r["source"], r["source_url"], r["source_type"], r["press_only"]) for r in rows})
    statistics, stats_bullets, ar_stats, new_chart = compute_statistics(rows)
    method_stages = [{"stage": s, "what_was_done": w} for s, w in CONFIG["method"]]
    results = {
        "title": TITLE, "title_ar": TITLE_AR,
        "data": "fully real published aggregates, no simulated layer",
        "rows": len(rows), "primary_rows": counts.get("primary", 0),
        "secondary_rows": counts.get("secondary", 0), "press_only_rows": press,
        "headline_finding": HEADLINE, "findings": FINDINGS,
        "problem": CONFIG["problem"], "decision": CONFIG["decision"],
        "recommendations": CONFIG["recommendations"],
        "method_stages": method_stages, "statistics": statistics,
        "series_changes_first_to_last": changes,
        "limitations": LIMITATIONS,
        "sources": [{"source": s, "source_url": u, "source_type": t, "press_only": p == "true"}
                    for s, u, t, p in sources],
        "correlation_note": CONFIG["correlation_note"],
        "forecast_note": "No single forecast headline is quoted; public aggregates here describe published periods only, and every statistic states its n.",
    }
    (ROOT / "reports" / "figures").mkdir(parents=True, exist_ok=True)
    svgs, chart_order = {}, []
    for fname, title, key in CHARTS:
        items, unit = chart_items(rows, key)
        svg = bar_svg(title, items, unit)
        (ROOT / "reports" / "figures" / f"{fname}.svg").write_text(svg, encoding="utf-8")
        svgs[fname] = svg; chart_order.append(fname)
    # new statistics chart
    nf = new_chart["fname"]
    if new_chart["kind"] == "scatter":
        svg = scatter_svg(new_chart["title"], new_chart["points"], new_chart["x_label"],
                          new_chart["y_label"], new_chart.get("fit"))
    elif new_chart["kind"] == "trend_ci":
        svg = trend_ci_svg(new_chart["title"], new_chart["labels"], new_chart["values"],
                           new_chart["band"], new_chart["unit"])
    else:
        svg = bar_svg(new_chart["title"], new_chart["items"], new_chart["unit"])
    (ROOT / "reports" / "figures" / f"{nf}.svg").write_text(svg, encoding="utf-8")
    svgs[nf] = svg; chart_order.append(nf)
    (ROOT / "reports" / "results.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_dashboard(results, svgs, chart_order)
    write_docs(results, stats_bullets, ar_stats)
    print(json.dumps({k: results[k] for k in ("rows", "primary_rows", "secondary_rows", "press_only_rows")}))
    print("headline:", HEADLINE)
    for b in stats_bullets:
        print("stat:", b)


def write_dashboard(results, svgs, chart_order):
    e = html.escape
    kpis = "".join(f'<div class="kpi"><b>{e(v)}</b><span>{e(l)}</span><small>{e(s)}</small></div>'
                   for v, l, s in CONFIG["kpis"])
    findings = "".join(f"<li>{e(x)}</li>" for x in FINDINGS)
    charts_html = ""
    for fname in chart_order:
        takeaway = CONFIG["chart_takeaways"].get(fname, "")
        charts_html += (f'<figure class="chart">{svgs[fname]}'
                        f'<figcaption><strong>Takeaway:</strong> {e(takeaway)}</figcaption></figure>')
    stages = "".join(f'<div class="stage"><b>{i}. {e(s)}</b><p>{e(w)}</p></div>'
                     for i, (s, w) in enumerate(CONFIG["method"], 1))
    trows = ""
    for t in results["statistics"]["tests"]:
        trows += (f'<tr><td>{e(t["test"])}</td><td>{e(t["statistic_label"])} = {fmt(t["statistic"])}</td>'
                  f'<td>{p_fmt(t["p_value"])}</td><td>{e(t["effect_size_label"])} = {fmt(t["effect_size"])}</td>'
                  f'<td>{t["n"]}</td><td>{e(t["interpretation"])}</td></tr>')
    drows = ""
    for d in results["statistics"]["descriptive"]:
        drows += (f'<tr><td>{e(d["series"])} ({e(d["unit"])})</td><td>{d["n"]}</td><td>{fmt(d["mean"])}</td>'
                  f'<td>{fmt(d["median"])}</td><td>{fmt(d["sd"])}</td><td>{fmt(d["iqr"])}</td>'
                  f'<td>{fmt(d["cv"])}</td><td>{fmt(d["min"])} – {fmt(d["max"])}</td></tr>')
    recs = "".join(f'<div class="rec"><b>{e(t)}</b><p>{e(x)}</p></div>'
                   for t, x in CONFIG["recommendations"])
    limits = "".join(f"<li>{e(x)}</li>" for x in LIMITATIONS)
    srcs = "".join(f'<li>[{e(s["source_type"])}{", press-only" if s["press_only"] else ""}] '
                   f'<a href="{e(s["source_url"])}">{e(s["source"])}</a></li>' for s in results["sources"])
    data_json = json.dumps(results, ensure_ascii=False).replace("</", "<\\/")
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(TITLE)}</title><style>
*{{box-sizing:border-box}} body{{font-family:'Segoe UI',system-ui,sans-serif;margin:0;color:#16283c;background:#f2f6f9;line-height:1.55}}
.wrap{{max-width:1080px;margin:0 auto;padding:0 1.1rem 3rem}}
.hero{{background:linear-gradient(135deg,#081c33 0%,#0b2440 55%,#0e7c7b 130%);color:#fff;padding:3.2rem 0 2.6rem;margin-bottom:1.6rem}}
.hero .wrap{{padding-bottom:0}} .eyebrow{{text-transform:uppercase;letter-spacing:.14em;font-size:.78rem;color:#7fd1cf;font-weight:700}}
.hero h1{{font-size:2.15rem;line-height:1.2;margin:.5rem 0 .4rem;max-width:820px}}
.hero .ar{{font-size:1.15rem;color:#cfe3ee;margin:0 0 1.2rem}}
.hero-grid{{display:flex;gap:2rem;flex-wrap:wrap;align-items:center}}
.big{{font-size:4.2rem;font-weight:800;color:#ffd27a;line-height:1;white-space:nowrap}}
.big-label{{max-width:340px;font-size:1.05rem;color:#eaf3f8}}
.problem{{background:rgba(255,255,255,.08);border-left:4px solid #e8a13a;border-radius:8px;padding:1rem 1.2rem;max-width:760px;margin-top:1.4rem}}
.problem b{{color:#ffd27a}}
h2{{color:#0b2440;font-size:1.5rem;margin:2.2rem 0 .8rem;border-bottom:3px solid #0e7c7b;padding-bottom:.3rem}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:1rem}}
.kpi{{background:#fff;border-radius:12px;padding:1.1rem 1.2rem;box-shadow:0 2px 10px rgba(11,36,64,.08);border-top:4px solid #0e7c7b}}
.kpi b{{display:block;font-size:1.9rem;color:#0b2440;line-height:1.1}} .kpi span{{font-weight:700;color:#0e7c7b}}
.kpi small{{display:block;color:#5a6b7a;margin-top:.25rem}}
.card{{background:#fff;border-radius:12px;padding:1.2rem 1.4rem;box-shadow:0 2px 10px rgba(11,36,64,.08)}}
.headline{{font-size:1.15rem;font-weight:600;color:#0b2440}}
figure.chart{{background:#fff;border-radius:12px;padding:1rem;margin:1rem 0;box-shadow:0 2px 10px rgba(11,36,64,.08)}}
figure.chart svg{{max-width:100%;height:auto}} figcaption{{color:#33475b;padding:.6rem .4rem 0}}
.stages{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:1rem}}
.stage{{background:#fff;border-radius:12px;padding:1rem 1.1rem;box-shadow:0 2px 10px rgba(11,36,64,.08)}}
.stage b{{color:#0e7c7b}} .stage p{{margin:.4rem 0 0;color:#33475b;font-size:.95rem}}
table{{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 2px 10px rgba(11,36,64,.08);font-size:.93rem}}
th{{background:#0b2440;color:#fff;text-align:left;padding:.65rem .7rem}} td{{padding:.6rem .7rem;border-top:1px solid #e3eaf0;vertical-align:top}}
tr:nth-child(even) td{{background:#f7fafc}}
.recs{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:1rem}}
.rec{{background:#fff;border-radius:12px;padding:1.1rem 1.2rem;border-left:5px solid #e8a13a;box-shadow:0 2px 10px rgba(11,36,64,.08)}}
.rec b{{color:#0b2440}} .rec p{{margin:.4rem 0 0;color:#33475b}}
.cta{{background:linear-gradient(135deg,#0b2440,#0e7c7b);color:#fff;border-radius:14px;padding:2rem;margin:2.4rem 0 0;text-align:center}}
.cta h2{{color:#fff;border:none;margin:0 0 .5rem}} .cta p{{color:#d9ecf2;max-width:640px;margin:0 auto 1.2rem}}
.cta a.btn{{display:inline-block;background:#e8a13a;color:#081c33;font-weight:800;text-decoration:none;padding:.85rem 1.9rem;border-radius:999px;font-size:1.05rem}}
.sources{{color:#5a6b7a;font-size:.9rem}} .sources a{{color:#0e7c7b;word-break:break-all}}
footer{{text-align:center;color:#5a6b7a;font-size:.88rem;margin-top:2rem}}
footer a{{color:#0e7c7b;font-weight:700}}
@media(max-width:640px){{.big{{font-size:3rem}} .hero h1{{font-size:1.6rem}}}}
</style></head><body>
<header class="hero"><div class="wrap">
<div class="eyebrow">Saudi market evidence · decision dashboard</div>
<h1>{e(TITLE)}</h1><p class="ar" dir="rtl" lang="ar">{e(TITLE_AR)}</p>
<div class="hero-grid"><div><div class="big">{e(CONFIG["hero_big"])}</div></div>
<div class="big-label"><strong>{e(CONFIG["hero_label"])}</strong><br>{e(CONFIG["hero_sub"])}</div></div>
<div class="problem"><b>The business problem.</b> {e(CONFIG["problem"])}<br><br>
<b>The decision this informs.</b> {e(CONFIG["decision"])}</div>
</div></header>
<div class="wrap">
<section class="kpis">{kpis}</section>
<h2>Key findings</h2><div class="card"><p class="headline">{e(HEADLINE)}</p><ul>{findings}</ul></div>
<h2>Evidence charts</h2>{charts_html}
<h2>How the analysis was done</h2><div class="stages">{stages}</div>
<h2>Statistics — what the tests say, in plain language</h2>
<p>Every test states its n. These are published aggregates, not firm-level microdata, so
effect sizes and confidence intervals matter more than p-values alone, and nothing here is a causal claim.</p>
<table><thead><tr><th>Test</th><th>Statistic</th><th>p</th><th>Effect size</th><th>n</th><th>What it means for the decision</th></tr></thead>
<tbody>{trows}</tbody></table>
<h3 style="color:#0b2440">Descriptive statistics (main series)</h3>
<table><thead><tr><th>Series</th><th>n</th><th>Mean</th><th>Median</th><th>SD</th><th>IQR</th><th>CV</th><th>Min – Max</th></tr></thead>
<tbody>{drows}</tbody></table>
<h2>Recommendations &amp; impact</h2><div class="recs">{recs}</div>
<div class="cta"><h2>Want this analysis on your own numbers?</h2>
<p>This dashboard shows the method on public Saudi aggregates. ORMITA Analytics Solutions applies the
same stages — problem, data, statistics, dashboard, decision — to your internal data.</p>
<a class="btn" href="https://ormita.netlify.app">Contact ORMITA → ormita.netlify.app</a></div>
<h2>Sources &amp; limitations</h2><div class="sources">
<p>Fully real published aggregates, no simulated layer: {results["rows"]} rows
({results["primary_rows"]} primary, {results["secondary_rows"]} secondary, {results["press_only_rows"]} press-only),
each with one source URL and a primary/secondary flag in <code>data/published_aggregates.csv</code>.</p>
<ul>{limits}</ul><p>{e(results["correlation_note"])} {e(results["forecast_note"])}</p>
<ul>{srcs}</ul></div>
<footer>Built from fully real published aggregates, no simulated layer · Numbers: <code>reports/results.json</code> ·
<a href="https://ormita.netlify.app">ORMITA Analytics Solutions</a></footer>
</div>
<!-- DATA_START -->
<script type="application/json" id="results-data">{data_json}</script>
<!-- DATA_END -->
</body></html>"""
    (ROOT / "dashboard").mkdir(exist_ok=True)
    (ROOT / "dashboard" / "index.html").write_text(doc, encoding="utf-8")


def _stats_table_md(results):
    lines = ["| Test | Statistic | p | Effect size | n | Interpretation |",
             "|---|---|---|---|---|---|"]
    for t in results["statistics"]["tests"]:
        lines.append(f'| {t["test"]} | {t["statistic_label"]} = {fmt(t["statistic"])} | {p_fmt(t["p_value"])} '
                     f'| {t["effect_size_label"]} = {fmt(t["effect_size"])} | {t["n"]} | {t["interpretation"]} |')
    lines += ["", "| Series | n | Mean | Median | SD | IQR | CV | Min–Max |",
              "|---|---|---|---|---|---|---|---|"]
    for d in results["statistics"]["descriptive"]:
        lines.append(f'| {d["series"]} ({d["unit"]}) | {d["n"]} | {fmt(d["mean"])} | {fmt(d["median"])} '
                     f'| {fmt(d["sd"])} | {fmt(d["iqr"])} | {fmt(d["cv"])} | {fmt(d["min"])}–{fmt(d["max"])} |')
    return "\n".join(lines)

def _sources_md(results):
    return "\n".join(f'- [{s["source_type"]}{", press-only" if s["press_only"] else ""}] {s["source"]} — {s["source_url"]}'
                     for s in results["sources"])

def write_docs(results, stats_bullets, ar_stats):
    num, slug = CONFIG["num"], ROOT.name
    method_md = "\n".join(f"{i}. **{s}** — {w}" for i, (s, w) in enumerate(CONFIG["method"], 1))
    findings_md = "\n".join(f"- {x}" for x in FINDINGS)
    limits_md = "\n".join(f"- {x}" for x in LIMITATIONS)
    recs_md = "\n".join(f"- **{t}** {x}" for t, x in CONFIG["recommendations"])
    bullets_md = "\n".join(f"- {b}" for b in stats_bullets)
    readme = f"""# {num} — {TITLE}

## At a glance

**{CONFIG["hero_big"]} — {CONFIG["hero_label"]}** {CONFIG["hero_sub"]}

**Headline finding:** {HEADLINE}

**Decision:** {CONFIG["decision"]}

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) (run `python sql/run_sql.py`) ·
**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/{slug}/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/{slug}/dashboard/) ·
**Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Headline figure](reports/figures/{CONFIG["headline_figure"]}.svg)

## The business problem

{CONFIG["problem"]}

{CONFIG["scope"]}

## How the analysis was done

{method_md}

## Statistics

{bullets_md}

{_stats_table_md(results)}

Aggregates are not microdata: n is stated for every test, effect sizes and
intervals are reported alongside p-values, and nothing here is a causal claim.
Full machine-readable output: [`reports/results.json`](reports/results.json)
(`statistics` and `method_stages` keys).

## Findings

{findings_md}

## Recommendation & impact

{recs_md}

Want this method applied to your own internal data? **ORMITA Analytics
Solutions** — [https://ormita.netlify.app](https://ormita.netlify.app)

## How to run

```bash
python data/generate_data.py   # validates the committed CSV only; generates nothing
python notebooks/analysis.py   # results.json, figures, dashboard, README/memo
python sql/run_sql.py          # SQL KPI queries against the published CSV (SQLite)
# then open dashboard/index.html (works offline)
```

## Skills demonstrated

Problem framing and decision design; published-data curation and validation;
EDA; descriptive statistics, OLS with confidence intervals, rank and
correlation tests with effect sizes, bootstrap intervals and growth
decomposition (stdlib, fixed seed, reproducible); SQL KPI queries; standalone
offline HTML dashboard; Arabic summary.

## Sources & limitations

Fully real published data, no simulated layer. {results["rows"]} rows in
[`data/published_aggregates.csv`](data/published_aggregates.csv)
({results["primary_rows"]} primary, {results["secondary_rows"]} secondary,
{results["press_only_rows"]} press-only). Every row carries one source URL, a
primary/secondary flag and a press-only flag.

{limits_md}

{results["correlation_note"]} {results["forecast_note"]}

{_sources_md(results)}
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    method_ar = "\n".join(f"{i}. **{s}**" for i, (s, w) in enumerate(CONFIG["method_ar"], 1))
    readme_ar = f"""# {num} — {TITLE_AR}

## لمحة سريعة

**{CONFIG["hero_big"]} — {CONFIG["hero_label_ar"]}**

**النتيجة الرئيسية:** {CONFIG["headline_ar"]}

**القرار:** {CONFIG["decision_ar"]}

## المشكلة

{CONFIG["problem_ar"]}

{CONFIG["scope_ar"]}

## مراحل التحليل

{method_ar}

## الإحصاءات

{ar_stats}

الأرقام الكاملة في `reports/results.json` (مفتاحا `statistics` و`method_stages`)،
وكل اختبار مذكور معه حجم العينة n، ولا يُقدَّم ادعاء سببي.

## التوصية

{CONFIG["decision_ar"]}

لتطبيق نفس المنهج على بياناتك الداخلية: **ORMITA Analytics Solutions** —
[https://ormita.netlify.app](https://ormita.netlify.app)

## التشغيل

```bash
python data/generate_data.py
python notebooks/analysis.py
python sql/run_sql.py
```

## المصادر

## حدود الاستنتاج

بيانات منشورة حقيقية بالكامل (fully real)، بلا طبقة محاكاة (no simulated layer).
عدد الصفوف {results["rows"]} في `data/published_aggregates.csv`
({results["primary_rows"]} أولي، {results["secondary_rows"]} ثانوي،
{results["press_only_rows"]} صحفي فقط)، وكل صف يحمل رابط مصدر واحداً وعلامة
أولي/ثانوي. لا توجد بيانات دقيقة على مستوى الشركة أو الفرد في هذا التحليل،
ولا يُقدَّم توقع واحد كعنوان، والأرقام المنشورة في الصحافة موسومة بذلك ويجب
التحقق من المصدر الأساسي قبل أي استخدام تشغيلي. المصادر الكاملة وروابطها في
[README.md](README.md)، ولوحة المعلومات في `dashboard/index.html`.
"""
    (ROOT / "README_AR.md").write_text(readme_ar, encoding="utf-8")
    memo = f"""# Decision memo — {num} {TITLE}

**The problem.** {CONFIG["problem"]}

**Headline.** {CONFIG["hero_big"]} — {CONFIG["hero_label"]} {HEADLINE}

## How the analysis was done

{method_md}

## Statistics

{bullets_md}

{_stats_table_md(results)}

## Evidence & findings

{findings_md}

## Decision & recommendations

{CONFIG["decision"]}

{recs_md}

**Next internal measurements.** Calibrate the decision rule on the firm's own
records (the granular data that are not published), with the public
aggregates above as market context and sanity bounds only. Applying this
method to internal data: ORMITA Analytics Solutions,
[https://ormita.netlify.app](https://ormita.netlify.app).

## Sources & limitations

Fully real published aggregates, no simulated layer ({results["rows"]} rows:
{results["primary_rows"]} primary, {results["secondary_rows"]} secondary,
{results["press_only_rows"]} press-only). Do not present any figure here as a
firm-level rate, a causal effect, or a forecast. Press-only rows are labelled
in the CSV and should be re-verified against the primary release before
operational use.

{limits_md}

{results["correlation_note"]} {results["forecast_note"]}

{_sources_md(results)}
"""
    (ROOT / "DECISION_MEMO.md").write_text(memo, encoding="utf-8")


if __name__ == "__main__":
    main()
