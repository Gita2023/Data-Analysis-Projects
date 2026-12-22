"""Project 8 analysis: {title} (FULLY REAL DATA).

Every number comes from data/published_aggregates.csv: published Saudi public
aggregates, one source URL per row, primary/secondary and press-only flags.
There is no simulated layer. Descriptive statistics only: no forecast
headline and no causal claim. Outputs: reports/results.json,
reports/figures/*.svg, dashboard/index.html (standalone).
Run: python notebooks/analysis.py
"""
import csv
import html
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TITLE = 'Saudi Water Losses (NRW) & Supply — Published Aggregates Monitor'
HEADLINE = 'Published figures put National Water Company non-revenue water at 35% in February 2026 against a 27% company target, with national losses reported at 36% in 2024 against a 15% programme target — roughly one in three cubic metres distributed is not billed, in a system where desalinated water was 50% of distributed water in 2023.'
LIMITATIONS = ['NRW figures come from secondary reports citing NWC/MEWA (no primary NWC table retrieved); definitions (NRW vs technical losses vs national losses) and reference dates differ and are kept as separate rows.', 'Targets (27% NWC, 15% programme/national) have different owners and years — they are not a single trajectory.', 'GASTAT Water Accounts shares depend on the denominator (distributed water vs natural-resource supply vs urban distribution); each row names its segment.', 'Tariff cost-recovery figures are estimates (ANB/KAPSARC via secondary summaries), not audited utility accounts.', 'No causal or DMA-level claim is made; hotspot analysis requires non-public utility data.']
CHARTS = [('non_revenue_water', ['nwc_service_areas'], 'Non-revenue water, NWC service areas (%)'), ('desalinated_share_of_distributed_water', ['distributed_water'], 'Desalinated share of distributed water (%)'), ('treated_wastewater_reuse_share', ['treated_municipal_wastewater'], 'Treated wastewater reuse share (%)')]
NAVY, TEAL, AMBER, RED, SKY = "#0f2a43", "#0d9488", "#d97706", "#dc2626", "#0284c7"
COLORS = [NAVY, TEAL, AMBER, RED, SKY]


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


def bar_svg(title, labels, values, unit):
    w, h, pad, base = 920, 460, 70, 380
    vmax = max([abs(v) for v in values] + [1])
    zero = base if min(values) >= 0 else base - 140
    scale = (base - 90) / vmax if min(values) >= 0 else 140 / vmax
    bw = (w - 2 * pad) / max(len(values), 1)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
             f'viewBox="0 0 {w} {h}" font-family="DejaVu Sans, sans-serif">',
             f'<rect width="{w}" height="{h}" fill="white"/>',
             f'<text x="{pad}" y="36" font-size="19" font-weight="bold" fill="{NAVY}">{html.escape(title)}</text>',
             f'<text x="{pad}" y="58" font-size="12" fill="#475569">Published aggregates only; unit: {html.escape(unit)}. See data/published_aggregates.csv for the source of every bar.</text>',
             f'<line x1="{pad}" y1="{zero}" x2="{w-pad}" y2="{zero}" stroke="#94a3b8"/>']
    for i, (lab, v) in enumerate(zip(labels, values)):
        x = pad + i * bw + 6
        bh = abs(v) * scale
        y = zero - bh if v >= 0 else zero
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw-12:.1f}" height="{bh:.1f}" fill="{COLORS[i % len(COLORS)]}"/>')
        parts.append(f'<text x="{x + (bw-12)/2:.1f}" y="{(y-6 if v>=0 else y+bh+16):.1f}" font-size="12" text-anchor="middle" fill="{NAVY}">{v:g}</text>')
        for j, chunk in enumerate([lab[k:k+18] for k in range(0, len(lab), 18)][:3]):
            parts.append(f'<text x="{x + (bw-12)/2:.1f}" y="{base + 22 + j*14}" font-size="10.5" text-anchor="middle" fill="#334155">{html.escape(chunk)}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def main():
    rows = load()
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
        svg = bar_svg(chart_title, labels, values, unit)
        name = f"figure_{idx}_{metric}.svg"
        (fig_dir / name).write_text(svg, encoding="utf-8")
        figures.append({"file": f"reports/figures/{name}", "title": chart_title, "svg": svg})
    results = {
        "project": TITLE,
        "data_label": "fully real: published Saudi public aggregates only; no simulated layer",
        "headline": HEADLINE,
        "rows": len(rows),
        "primary_rows": sum(r["source_type"] == "primary" for r in rows),
        "secondary_rows": sum(r["source_type"] == "secondary" for r in rows),
        "press_only_rows": sum(r["press_only"] == "true" for r in rows),
        "periods": sorted({r["period"] for r in rows}),
        "metrics": sorted({r["metric"] for r in rows}),
        "sources": sorted({r["source"] for r in rows}),
        "series_stats": series_stats(rows),
        "figures": [f["file"] for f in figures],
        "limitations": LIMITATIONS,
        "method": "Descriptive statistics on published aggregates only. Derived values are labelled derived. No forecast headline; no causal claim.",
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
    trs = "\n".join(
        "<tr>" + "".join(f"<td>{html.escape(str(r[k]))}</td>" for k in
        ["period", "metric", "segment", "value", "unit", "source_type", "press_only"]) +
        f'<td><a href="{html.escape(r["source_url"])}">{html.escape(r["source"])}</a></td></tr>'
        for r in rows)
    figs = "\n".join(f"<figure>{f['svg']}<figcaption>{html.escape(f['title'])}</figcaption></figure>"
                      for f in figures)
    lims = "".join(f"<li>{html.escape(x)}</li>" for x in LIMITATIONS)
    dash = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(TITLE)}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:980px;margin:2rem auto;padding:0 1rem;color:#0f2a43;line-height:1.55}}
table{{border-collapse:collapse;width:100%;font-size:.82rem}}td,th{{border:1px solid #cbd5e1;padding:.35rem;text-align:left;vertical-align:top}}
figure{{margin:1.5rem 0}}svg{{max-width:100%;height:auto}} .badge{{background:#0d9488;color:#fff;padding:.15rem .5rem;border-radius:.4rem}}</style>
</head><body>
<h1>{html.escape(TITLE)}</h1>
<p><span class="badge">Fully real data</span> Published Saudi public aggregates only; no simulated layer.
{results['rows']} sourced rows ({results['primary_rows']} primary, {results['secondary_rows']} secondary,
{results['press_only_rows']} press-only). One source URL per row.</p>
<h2>Headline</h2><p>{html.escape(HEADLINE)}</p>
{figs}
<h2>Limitations</h2><ul>{lims}</ul>
<h2>Data and sources</h2>
<table><thead><tr><th>Period</th><th>Metric</th><th>Segment</th><th>Value</th><th>Unit</th>
<th>Source type</th><th>Press only</th><th>Source</th></tr></thead><tbody>{trs}</tbody></table>
<p>Method: descriptive statistics only. No forecast headline; no causal claim.
Derived values are labelled derived in reports/results.json.</p>
</body></html>
"""
    (ROOT / "dashboard").mkdir(exist_ok=True)
    (ROOT / "dashboard" / "index.html").write_text(dash, encoding="utf-8")
    print(f"{TITLE}: {results['rows']} rows "
          f"({results['primary_rows']} primary, {results['secondary_rows']} secondary, "
          f"{results['press_only_rows']} press-only); wrote results.json, "
          f"{len(figures)} figures, dashboard/index.html")


if __name__ == "__main__":
    main()
