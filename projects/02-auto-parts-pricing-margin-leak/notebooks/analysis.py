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
CONFIG = {'num': '02',
 'title': 'Saudi Auto-Parts Pricing — Growing Fleet, Volatile Supply, Where Margin Leaks',
 'title_ar': 'أسطول المركبات وواردات معدات النقل وتنظيم قطع الغيار في السعودية — أدلة سوق لقرارات '
             'التسعير',
 'headline': 'The registered roadworthy fleet exceeded 16.7 million vehicles at end-2025 (+5.3%), '
             'while transport equipment and parts swung from +24.3% year on year in February 2025 '
             'imports to −13.2% in June 2025 — demand base growing, supply cost volatile.',
 'headline_ar': 'تجاوز الأسطول المسجل الصالح للسير 16.7 مليون مركبة بنهاية 2025 (+5.3%)، بينما '
                'تأرجحت واردات معدات النقل وأجزائها من +24.3% سنوياً في فبراير 2025 إلى −13.2% في '
                'يونيو 2025 — قاعدة طلب تنمو وتكلفة توريد متقلبة.',
 'hero_big': '37.5pp',
 'hero_label': 'swing in import growth in four months (+24.3% Feb → −13.2% Jun 2025).',
 'hero_label_ar': 'تأرجح نمو الواردات في أربعة أشهر (+24.3% فبراير ← −13.2% يونيو 2025).',
 'hero_sub': 'The fleet that buys parts grows steadily; the cost of supplying them does not. Quote '
             'validity is where margin leaks.',
 'problem': 'A Saudi parts seller quotes today and delivers weeks later, while replacement cost '
            'swings with import conditions and the vehicle parc keeps growing. How long can a '
            'quote safely stay open, where does availability risk sit, and what does the 14-day '
            'rare-parts rule force into the promise?',
 'problem_ar': 'بائع قطع غيار في السعودية يسعّر اليوم ويسلّم بعد أسابيع، بينما تتأرجح تكلفة '
               'الاستبدال مع ظروف الواردات ويستمر أسطول المركبات في النمو. كم يمكن أن يبقى عرض '
               'السعر مفتوحاً بأمان، وأين تكمن مخاطر التوفر؟',
 'decision': 'Price with fitment/availability gates and short quote validity tied to replacement '
             'cost; the 14-day rare-parts rule makes lead-time promises a regulated commitment, '
             'not a sales tactic.',
 'decision_ar': 'سعّر مع بوابات للتوافق والتوفر وصلاحية قصيرة لعرض السعر مرتبطة بتكلفة الاستبدال؛ '
                'قاعدة 14 يوماً للقطع نادرة الطلب تجعل وعود مهلة التسليم التزاماً منظماً لا أسلوب '
                'بيع.',
 'scope': 'Vehicle fleet size/composition, new registrations, transport-equipment-and-parts import '
          'shares and growth, and Ministry of Commerce spare-parts availability rules. It contains '
          'no seller-level prices, quotes, win rates or margins: those are not published, so no '
          'margin-leak rate is estimated.',
 'scope_ar': 'حجم وتكوين أسطول المركبات، والتسجيلات الجديدة، وحصة ونمو واردات معدات النقل '
             'وأجزائها، وقواعد وزارة التجارة لتوفر قطع الغيار. لا يحتوي أسعاراً أو هوامش على مستوى '
             'بائع، ولذلك لا يُقدَّر أي معدل تسرب هامش.',
 'kpis': [['16.7m+', 'Registered fleet, end-2025', '+5.3% yoy — the demand base'],
          ['71.2%', 'Private registration share', 'Private transport 20.0%, public 4.4%'],
          ['13.6%', 'Parts share of 2025 imports', 'Transport equipment & parts, full year'],
          ['14 days', 'Rare-parts provision rule', 'Regulated maximum from consumer request']],
 'findings': ['Fleet: more than 16.7m registered roadworthy vehicles at end-2025, +5.3% year on '
              'year; private registration 71.2%, private transport 20.0%, public transport 4.4%.',
              'New registrations about 1.1m in 2025, +3.6%; valid driving licences more than 11.3m '
              '(press-reported).',
              'Imports: transport equipment and parts were 15.4% of imports in Feb 2025 (+24.3% '
              'yoy), 12.5% in Jun 2025 (−13.2% yoy), 13.4% in Q2 2025 (+12.1% yoy), and 13.6% for '
              'full-year 2025 (+3.6%, press-reported).',
              'The February-to-June swing in year-on-year import growth is 37.5 percentage points '
              '— a descriptive change between two published months, not a price movement.',
              'Regulation: agents must keep required spare parts continuously available at '
              'reasonable prices; rare-demand parts within 14 days of consumer request (exceptions '
              'for specially manufactured parts agreed in writing).'],
 'limitations': ['No public SKU price, quote, conversion or margin data: pricing rules here are a '
                 'decision framework to calibrate on internal data, not measured market rates.',
                 "Import category is 'transportation equipment and parts' (HS section), broader "
                 'than aftermarket spare parts; it must not be read as a parts price index.',
                 "Fleet totals published as 'more than 16.7 million' are stored at the stated "
                 'floor; the 2022–2025 fleet series is secondary press reporting and rounded.',
                 'Regulation rows state the rule (e.g. 14 days for rare-demand parts), not '
                 'measured compliance.'],
 'recommendations': [['Shorten quote validity, tie it to replacement cost.',
                      'With a 37.5pp import-growth swing inside four months, long fixed quotes '
                      'donate margin. Re-price on supplier confirmation, not on the calendar.'],
                     ['Gate quotes on fitment and availability first.',
                      'Private vehicles are 71.2% of the parc — depth in fast-moving private '
                      'fitments beats breadth; check stock/lead time before price.'],
                     ['Build the 14-day rule into the promise.',
                      'Rare-demand parts must be provided within 14 days; quote lead times you can '
                      'evidence, with the written-exception route for special manufacture.']],
 'method': [['Problem',
             'Framed as a quote-validity and availability decision under volatile replacement cost '
             'and a growing vehicle parc.'],
            ['Data',
             '27 published aggregates: GASTAT road-transport and international-trade releases, '
             'fleet series, and Ministry of Commerce spare-parts rules.'],
            ['Cleaning / validation',
             "Flag/source validation per row; 'more than' fleet kept at floor; monthly, quarterly "
             'and annual import figures kept labelled by period — never silently pooled as one '
             'frequency.'],
            ['EDA',
             'Fleet level/composition, import share vs growth across published periods, Feb–Jun '
             'swing, registration mix concentration.'],
            ['Statistics',
             'Descriptive statistics; OLS fleet trend with slope CI/p/R²; Spearman and '
             'Mann-Kendall time trend; Pearson/Spearman import share vs growth with Fisher CI; '
             'Mann-Whitney monthly vs aggregated-period growth; bootstrap CI for mean import '
             'growth.'],
            ['Modelling / evaluation',
             'Fleet trend model evaluated by R², residual SD and CI width at n=4 — strong fit, '
             'wide interval, stated plainly. Import correlation flagged as mixed-frequency '
             '(month/quarter/year) and descriptive only.'],
            ['Dashboard',
             'Hero swing figure, KPI cards, fleet/import charts, trend-with-95%-CI chart, method '
             'stages, statistics table, recommendations; sources and limitations last.'],
            ['Recommendation',
             'Short replacement-cost-linked quote validity, fitment/availability gates, and '
             'lead-time promises built around the 14-day rule.']],
 'method_ar': [['المشكلة', ''],
               ['البيانات', ''],
               ['التنظيف والتحقق', ''],
               ['التحليل الاستكشافي', ''],
               ['الإحصاءات', ''],
               ['النمذجة والتقييم', ''],
               ['لوحة المعلومات', ''],
               ['التوصية', '']],
 'charts': [['fleet_series',
             'Registered fleet, press-reported series (million)',
             'fleet_series_press_reported'],
            ['import_share',
             'Transport equipment & parts share of imports (%)',
             'transport_equipment_parts_share_of_imports']],
 'headline_figure': 'fleet_series',
 'chart_takeaways': {'fleet_series': 'The parc grows every published year (14.26m → 16.73m, '
                                     '2022–2025) — demand base is not the risk; supply cost is.',
                     'import_share': 'Import share moves in a 12.5–15.4% band while growth '
                                     'whipsaws — share stability hides cost volatility.',
                     'fleet_trend_ci': 'OLS trend +0.84m vehicles/year with a 95% CI band: '
                                       'direction is clear, precision at n=4 is limited — plan '
                                       'capacity on the band, not the line.'},
 'correlation_note': 'Import share vs growth correlation uses 4 published periods of mixed '
                     'frequency (Feb, Jun, Q2, full-year 2025) and is descriptive only; it is not '
                     'a price elasticity.'}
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
    fleet_rows = series(rows, "fleet_series_press_reported", "all")
    years = [int(r["period"]) for r in fleet_rows]; fleet = [r["value"] for r in fleet_rows]
    idx = list(range(len(fleet)))
    fit = ols(idx, fleet, "year index (2022=0)", "registered fleet, million")
    rho_time = corr_result(idx, fleet, "year index", "fleet, million")
    mk = mann_kendall(fleet)
    share_rows = [r for r in rows if r["metric"] == "transport_equipment_parts_share_of_imports"]
    growth_by_period = {r["period"]: r["value"] for r in rows
                        if r["metric"] == "transport_equipment_parts_imports_change_yoy"}
    pairs = sorted([(r["period"], r["value"], growth_by_period[r["period"]]) for r in share_rows])
    share = [p[1] for p in pairs]; igrowth = [p[2] for p in pairs]
    corr = corr_result(share, igrowth, "import share %", "import growth % yoy")
    monthly = [growth_by_period["2025-02"], growth_by_period["2025-06"]]
    aggregated = [growth_by_period["2025Q2"], growth_by_period["2025"]]
    mw = mann_whitney(monthly, aggregated, "monthly import growth", "quarterly/annual import growth")
    boot = bootstrap_ci(igrowth, "mean")
    increments = [r4(fleet[i + 1] - fleet[i]) for i in range(len(fleet) - 1)]
    growth = {"fleet_cagr_2022_2025_pct": cagr(fleet[0], fleet[-1], years[-1] - years[0]),
              "fleet_total_change_million": r4(fleet[-1] - fleet[0]),
              "fleet_yearly_increments_million": increments,
              "fleet_yearly_growth_pct": [r4((fleet[i + 1] / fleet[i] - 1) * 100) for i in range(len(fleet) - 1)],
              "import_growth_swing_feb_to_jun_pp": r4(monthly[0] - monthly[1]),
              "private_share_of_fleet_pct": val(rows, "fleet_share_by_registration", "private")}
    desc = [descriptive("Registered fleet 2022-2025 (press-reported series)", "million vehicles", fleet),
            descriptive("Transport equipment & parts import growth, published periods", "percent yoy", igrowth),
            descriptive("Transport equipment & parts share of imports, published periods", "percent", share)]
    tests = [
        test_row("OLS fleet trend 2022-2025", "slope m/yr", fit["slope"], fit["slope_p"],
                 "R-squared", fit["r_squared"], 4,
                 f"About +{fit['slope']}m vehicles a year (95% CI {fit['slope_95ci']}) — demand base growth you can plan stock depth against, with n=4 precision limits."),
        test_row("Mann-Kendall / Spearman time trend, fleet", "tau", mk["tau"], mk["p"],
                 "Spearman rho", rho_time["spearman_rho"], 4,
                 "Perfectly monotonic growth in the published series; at n=4 the exact p cannot go below 0.083, so direction is clear, formal significance is capped by sample size."),
        test_row("Pearson/Spearman: import share vs import growth", "r", corr["pearson_r"], corr["pearson_p"],
                 "Spearman rho", corr["spearman_rho"], 4,
                 f"Share and growth move together in these 4 mixed-frequency periods (Fisher 95% CI {corr['pearson_fisher_95ci']}) — descriptive co-movement, not a pricing elasticity."),
        test_row("Mann-Whitney: monthly vs quarterly/annual import growth", "U", mw["U"], mw["p"],
                 "rank-biserial r", mw["rank_biserial_r"], "2 vs 2",
                 "No detectable difference — monthly figures are simply more extreme in both directions, which is exactly why quote validity should be short."),
        test_row("Bootstrap 95% CI, mean import growth", "mean %", boot["estimate"], None,
                 "95% CI", f"{boot['ci_95'][0]} to {boot['ci_95'][1]}", 4,
                 "The interval straddles zero: average import growth tells you nothing safe to price on — the swing, not the mean, is the risk."),
    ]
    stats = {"descriptive": desc, "ols_fleet_trend": fit, "spearman_time_trend_fleet": rho_time,
             "mann_kendall_fleet": mk, "correlation_import_share_vs_growth": corr,
             "group_comparison_mann_whitney": mw, "bootstrap_mean_import_growth": boot,
             "growth_decomposition": growth, "tests": tests,
             "notes": ["Fleet series is press-reported and rounded; import periods mix month/quarter/year frequencies and overlap, so correlation n=4 is descriptive.",
                       "Aggregates, not SKU/quote microdata; no margin-leak rate is estimated."]}
    bullets = [
        f"Fleet 2022–2025 (n=4): mean {desc[0]['mean']}m, median {desc[0]['median']}m, SD {desc[0]['sd']}, CV {desc[0]['cv']}; CAGR {growth['fleet_cagr_2022_2025_pct']}%/yr, increments {increments}m.",
        f"OLS fleet trend: slope +{fit['slope']}m/yr (95% CI {fit['slope_95ci']}, p={p_fmt(fit['slope_p'])}, R²={fit['r_squared']}, residual SD {fit['residual_sd']}m).",
        f"Mann-Kendall tau={mk['tau']} (exact p={p_fmt(mk['p'])}, n=4 — the smallest p achievable at this n); Spearman rho={rho_time['spearman_rho']}.",
        f"Import share vs growth (n=4, mixed frequency): Pearson r={corr['pearson_r']} (p={p_fmt(corr['pearson_p'])}, Fisher 95% CI {corr['pearson_fisher_95ci']}), Spearman rho={corr['spearman_rho']} (p={p_fmt(corr['spearman_p'])}).",
        f"Import growth descriptive (n=4): mean {desc[1]['mean']}%, median {desc[1]['median']}%, SD {desc[1]['sd']}pp, range {desc[1]['range']}pp; bootstrap mean 95% CI {boot['ci_95']} (seed {boot['seed']}) — volatility, not level, is the pricing risk.",
        f"Mann-Whitney monthly vs aggregated growth: U={mw['U']}, p={p_fmt(mw['p'])}, rank-biserial r={mw['rank_biserial_r']} (2 vs 2, no power — reported with that label).",
    ]
    ar = (f"الأسطول 2022–2025 (n=4): معدل نمو سنوي مركب {growth['fleet_cagr_2022_2025_pct']}%، "
          f"وميل OLS ‏+{fit['slope']} مليون/سنة (R²={fit['r_squared']}، p={p_fmt(fit['slope_p'])}). "
          f"تأرجح نمو الواردات {growth['import_growth_swing_feb_to_jun_pp']} نقطة مئوية بين فبراير ويونيو 2025، "
          f"وانحرافه المعياري {desc[1]['sd']} نقطة — التقلب هو مخاطر التسعير لا المتوسط. "
          f"ارتباط حصة الواردات بنموها r={corr['pearson_r']} (n=4، فترات مختلطة التكرار، وصفي فقط).")
    chart = {"fname": "fleet_trend_ci", "kind": "trend_ci",
             "title": "Registered fleet trend with 95% CI (million vehicles)",
             "labels": [str(y) for y in years], "values": fleet,
             "band": fit["mean_response_95ci_band"], "unit": "million vehicles (press-reported series)"}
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
