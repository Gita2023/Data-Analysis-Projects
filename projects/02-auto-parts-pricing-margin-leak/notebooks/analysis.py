"""Descriptive analysis of published Saudi aggregates only (no simulated layer).

Computes honest descriptive statistics (levels, changes, shares) from
data/published_aggregates.csv and writes reports/results.json,
reports/figures/*.svg and dashboard/index.html. No causal claim and no
single forecast headline: the public aggregates do not support either.
Run: python notebooks/analysis.py
"""
import csv, html, json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TITLE = 'Saudi Vehicle Fleet, Transport-Equipment Imports & Parts Regulation — Market Evidence for Pricing Decisions'
TITLE_AR = 'أسطول المركبات وواردات معدات النقل وتنظيم قطع الغيار في السعودية — أدلة سوق لقرارات التسعير'
HEADLINE = 'The registered roadworthy fleet exceeded 16.7 million vehicles at end-2025 (+5.3%), while transport equipment and parts swung from +24.3% year on year in February 2025 imports to −13.2% in June 2025 — demand base growing, supply cost volatile.'
FINDINGS = ['Fleet: more than 16.7m registered roadworthy vehicles at end-2025, +5.3% year on year; private registration 71.2%, private transport 20.0%, public transport 4.4%.', 'New registrations about 1.1m in 2025, +3.6%; valid driving licences more than 11.3m (press-reported).', 'Imports: transport equipment and parts were 15.4% of imports in Feb 2025 (+24.3% yoy), 12.5% in Jun 2025 (−13.2% yoy), 13.4% in Q2 2025 (+12.1% yoy), and 13.6% for full-year 2025 (+3.6%, press-reported).', 'The February-to-June swing in year-on-year import growth is 37.5 percentage points — a descriptive change between two published months, not a price movement.', 'Regulation: agents must keep required spare parts continuously available at reasonable prices; rare-demand parts within 14 days of consumer request (exceptions for specially manufactured parts agreed in writing).']
LIMITATIONS = ['No public SKU price, quote, conversion or margin data: pricing rules here are a decision framework to calibrate on internal data, not measured market rates.', "Import category is 'transportation equipment and parts' (HS section), broader than aftermarket spare parts; it must not be read as a parts price index.", "Fleet totals published as 'more than 16.7 million' are stored at the stated floor; the 2022–2025 fleet series is secondary press reporting and rounded.", 'Regulation rows state the rule (e.g. 14 days for rare-demand parts), not measured compliance.']
CHARTS = [('fleet_series', 'Registered fleet, press-reported series (million)', 'fleet_series_press_reported'), ('import_share', 'Transport equipment & parts share of imports (%)', 'transport_equipment_parts_share_of_imports')]  # (filename, title, metric-or-special)


def load():
    with (ROOT / "data" / "published_aggregates.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["value"] = float(r["value"])
    return rows


def bar_svg(title, items, unit=""):
    # items: list of (label, value)
    w, h, ml, mb, mt = 860, 420, 70, 90, 50
    vals = [v for _, v in items]
    lo, hi = min(0.0, min(vals)), max(vals) * 1.15 if max(vals) > 0 else 1.0
    if lo < 0:
        hi = max(vals) * 1.15
    pw, ph = w - ml - 30, h - mt - mb
    def y(v):
        return mt + ph - (v - lo) / (hi - lo) * ph
    bw = pw / max(len(items), 1) * 0.62
    step = pw / max(len(items), 1)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
             '<rect width="100%" height="100%" fill="white"/>',
             f'<text x="{w/2}" y="28" text-anchor="middle" font-family="sans-serif" font-size="17" font-weight="bold">{html.escape(title)}</text>']
    if lo < 0:
        parts.append(f'<line x1="{ml}" y1="{y(0):.1f}" x2="{ml+pw}" y2="{y(0):.1f}" stroke="#999"/>')
    for i, (label, v) in enumerate(items):
        x = ml + i * step + (step - bw) / 2
        top, bot = min(y(v), y(0)), max(y(v), y(0))
        parts.append(f'<rect x="{x:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{max(bot-top,1):.1f}" fill="#0b6e4f"/>')
        parts.append(f'<text x="{x+bw/2:.1f}" y="{top-6:.1f}" text-anchor="middle" font-family="sans-serif" font-size="12">{v:g}</text>')
        lab = html.escape(str(label))
        parts.append(f'<text x="{x+bw/2:.1f}" y="{h-mb+18}" text-anchor="middle" font-family="sans-serif" font-size="11" transform="rotate(-28 {x+bw/2:.1f} {h-mb+18})">{lab}</text>')
    if unit:
        parts.append(f'<text x="{ml}" y="{mt-14}" font-family="sans-serif" font-size="12" fill="#555">{html.escape(unit)}</text>')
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
    # label by segment when several segments share a period, else by period
    periods = {r["period"] for r in sel}
    if len(periods) == 1:
        return [(r["segment"], r["value"]) for r in sel], sel[0]["unit"] if sel else ""
    return [(f"{r['period']} {r['segment']}", r["value"]) for r in sel], sel[0]["unit"] if sel else ""


def main():
    rows = load()
    counts = Counter(r["source_type"] for r in rows)
    press = sum(r["press_only"] == "true" for r in rows)
    # descriptive first-to-last change for repeated series (same metric/segment/unit)
    series = defaultdict(list)
    for r in rows:
        series[(r["metric"], r["segment"], r["unit"])].append(r)
    changes = []
    for (metric, segment, unit), rs in sorted(series.items()):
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
    results = {
        "title": TITLE, "title_ar": TITLE_AR,
        "data": "fully real published aggregates, no simulated layer",
        "rows": len(rows), "primary_rows": counts.get("primary", 0),
        "secondary_rows": counts.get("secondary", 0), "press_only_rows": press,
        "headline_finding": HEADLINE, "findings": FINDINGS,
        "series_changes_first_to_last": changes,
        "limitations": LIMITATIONS,
        "sources": [{"source": s, "source_url": u, "source_type": t, "press_only": p == "true"}
                    for s, u, t, p in sources],
        "correlation_note": "No correlation is reported: the published series are too short / not paired at a common frequency to support one honestly.",
        "forecast_note": "No single forecast headline is quoted; public aggregates here describe published periods only.",
    }
    (ROOT / "reports" / "figures").mkdir(parents=True, exist_ok=True)
    svgs = {}
    for fname, title, key in CHARTS:
        items, unit = chart_items(rows, key)
        svg = bar_svg(title, items, unit)
        (ROOT / "reports" / "figures" / f"{fname}.svg").write_text(svg, encoding="utf-8")
        svgs[fname] = svg
    (ROOT / "reports" / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    # standalone dashboard: numbers come from results above
    cards = "".join(f'<div class="card"><b>{v}</b><span>{k}</span></div>' for k, v in
                    [(results["rows"], "published rows / صف منشور"),
                     (results["primary_rows"], "primary / أولي"),
                     (results["secondary_rows"], "secondary / ثانوي"),
                     (results["press_only_rows"], "press-only / صحفي فقط")])
    findings = "".join(f"<li>{html.escape(x)}</li>" for x in FINDINGS)
    limits = "".join(f"<li>{html.escape(x)}</li>" for x in LIMITATIONS)
    srcs = "".join(f'<li>[{html.escape(t)}{", press-only" if p else ""}] <a href="{html.escape(u)}">{html.escape(s)}</a></li>'
                   for s, u, t, p in [(x["source"], x["source_url"], x["source_type"], x["press_only"]) for x in results["sources"]])
    figs = "".join(svgs.values())
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>{html.escape(TITLE)}</title><style>body{{font-family:sans-serif;max-width:960px;margin:2rem auto;padding:0 1rem;color:#14201a}}
.card{{display:inline-block;border:1px solid #cbd5d1;border-radius:10px;padding:1rem;margin:.3rem;min-width:140px}}
.card b{{display:block;font-size:1.8rem;color:#0b6e4f}} svg{{max-width:100%;height:auto}}</style></head><body>
<h1>{html.escape(TITLE)}</h1><h2 dir="rtl" lang="ar">{html.escape(TITLE_AR)}</h2>
<p><strong>Data:</strong> fully real published aggregates, no simulated layer. Every row in
<code>data/published_aggregates.csv</code> carries one source URL and a primary/secondary flag;
press-only figures are labelled.</p><div>{cards}</div>
<h2>Headline finding / النتيجة الرئيسية</h2><p>{html.escape(HEADLINE)}</p>
<h2>Findings / النتائج</h2><ul>{findings}</ul>{figs}
<h2>Limitations / الحدود</h2><ul>{limits}</ul>
<p>{html.escape(results["correlation_note"])} {html.escape(results["forecast_note"])}</p>
<h2>Sources / المصادر</h2><ul>{srcs}</ul></body></html>"""
    (ROOT / "dashboard").mkdir(exist_ok=True)
    (ROOT / "dashboard" / "index.html").write_text(doc, encoding="utf-8")
    print(json.dumps({k: results[k] for k in ("rows", "primary_rows", "secondary_rows", "press_only_rows")}))
    print("headline:", HEADLINE)


if __name__ == "__main__":
    main()
