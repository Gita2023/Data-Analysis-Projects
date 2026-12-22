"""Project 12 analysis — published tourism/hotel aggregates only. No simulated hotel panel."""
import json
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
df=pd.read_csv(ROOT/"data/published_aggregates.csv",dtype={"period":str})
# --- shared helpers: SVG figures + standalone dashboard (no simulated data) ---
import html as _html, json as _json
COLORS=["#2dd4bf","#38bdf8","#fbbf24","#f87171","#a78bfa","#34d399"]
def _esc(s): return _html.escape(str(s))
def bar_svg(title, labels, series, ylabel=""):
    """series: list of (name, [values])"""
    W,H,pl,pr,pt,pb=760,420,70,20,46,64
    vals=[v for _,vs in series for v in vs if v is not None]
    lo=min(0,min(vals)); hi=max(vals)*1.12 if max(vals)>0 else 1
    def Y(v): return pt+(hi-v)/(hi-lo)*(H-pt-pb)
    n=len(labels); gw=(W-pl-pr)/max(n,1); bw=gw/(len(series)+0.6)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui,sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#0b1c2c"/><text x="{pl}" y="26" fill="#f1f5f9" font-size="17" font-weight="700">{_esc(title)}</text>',
         f'<text x="{pl}" y="42" fill="#a8bdd1" font-size="11">{_esc(ylabel)}</text>']
    for i in range(5):
        v=lo+(hi-lo)*i/4; y=Y(v)
        out.append(f'<line x1="{pl}" y1="{y:.1f}" x2="{W-pr}" y2="{y:.1f}" stroke="#274b6d"/><text x="{pl-6}" y="{y+4:.1f}" fill="#a8bdd1" font-size="10" text-anchor="end">{v:,.3g}</text>')
    for i,lab in enumerate(labels):
        for j,(name,vs) in enumerate(series):
            v=vs[i]
            if v is None: continue
            x=pl+i*gw+0.3*bw+j*bw; y=Y(max(v,0)) if lo>=0 else Y(v); h=abs(Y(v)-Y(0))
            out.append(f'<rect x="{x:.1f}" y="{min(y,Y(0)):.1f}" width="{bw*0.88:.1f}" height="{h:.1f}" fill="{COLORS[j%len(COLORS)]}"><title>{_esc(name)} { _esc(lab)}: {v:,.4g}</title></rect>')
        out.append(f'<text x="{pl+i*gw+gw/2:.1f}" y="{H-pb+18}" fill="#a8bdd1" font-size="10" text-anchor="middle">{_esc(lab)}</text>')
    lx=pl
    for j,(name,_) in enumerate(series):
        out.append(f'<rect x="{lx}" y="{H-24}" width="12" height="12" fill="{COLORS[j%len(COLORS)]}"/><text x="{lx+16}" y="{H-14}" fill="#f1f5f9" font-size="11">{_esc(name)}</text>')
        lx+=16+len(name)*7+22
    out.append('</svg>'); return "\n".join(out)
def line_svg(title, labels, series, ylabel=""):
    W,H,pl,pr,pt,pb=760,420,70,20,46,64
    vals=[v for _,vs in series for v in vs if v is not None]
    lo=min(vals); hi=max(vals); pad=(hi-lo)*0.12 or 1; lo-=pad; hi+=pad
    def X(i): return pl+i*(W-pl-pr)/max(len(labels)-1,1)
    def Y(v): return pt+(hi-v)/(hi-lo)*(H-pt-pb)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui,sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#0b1c2c"/><text x="{pl}" y="26" fill="#f1f5f9" font-size="17" font-weight="700">{_esc(title)}</text>',
         f'<text x="{pl}" y="42" fill="#a8bdd1" font-size="11">{_esc(ylabel)}</text>']
    for i in range(5):
        v=lo+(hi-lo)*i/4; y=Y(v)
        out.append(f'<line x1="{pl}" y1="{y:.1f}" x2="{W-pr}" y2="{y:.1f}" stroke="#274b6d"/><text x="{pl-6}" y="{y+4:.1f}" fill="#a8bdd1" font-size="10" text-anchor="end">{v:,.3g}</text>')
    step=max(1,len(labels)//12)
    for i,lab in enumerate(labels):
        if i%step==0: out.append(f'<text x="{X(i):.1f}" y="{H-pb+18}" fill="#a8bdd1" font-size="10" text-anchor="middle">{_esc(lab)}</text>')
    for j,(name,vs) in enumerate(series):
        pts=" ".join(f"{X(i):.1f},{Y(v):.1f}" for i,v in enumerate(vs) if v is not None)
        out.append(f'<polyline points="{pts}" fill="none" stroke="{COLORS[j%len(COLORS)]}" stroke-width="2.5"/>')
        for i,v in enumerate(vs):
            if v is not None: out.append(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="3.5" fill="{COLORS[j%len(COLORS)]}"><title>{_esc(name)} {_esc(labels[i])}: {v:,.4g}</title></circle>')
    lx=pl
    for j,(name,_) in enumerate(series):
        out.append(f'<rect x="{lx}" y="{H-24}" width="12" height="12" fill="{COLORS[j%len(COLORS)]}"/><text x="{lx+16}" y="{H-14}" fill="#f1f5f9" font-size="11">{_esc(name)}</text>')
        lx+=16+len(name)*7+22
    out.append('</svg>'); return "\n".join(out)
def write_dashboard(path, title, subtitle, kpis, charts, tables, sources, limitations, footer):
    """kpis: [(label,value,note)]; charts: [(heading, svg, takeaway)]; tables: [(heading, [cols], [[cells]])]; sources: [(name,url,type)]"""
    k="".join(f'<div class="card"><div class="kpi-label">{_esc(a)}</div><div class="kpi-value">{_esc(b)}</div><div class="kpi-note">{_esc(c)}</div></div>' for a,b,c in kpis)
    ch="".join(f'<div class="card"><h2>{_esc(h)}</h2>{svg}<p class="takeaway">{_esc(t)}</p></div>' for h,svg,t in charts)
    tb=""
    for h,cols,rows in tables:
        tb+=f'<section class="card wide"><h2>{_esc(h)}</h2><table><tr>'+"".join(f"<th>{_esc(c)}</th>" for c in cols)+"</tr>"
        for r in rows: tb+="<tr>"+"".join(f"<td>{_esc(c)}</td>" for c in r)+"</tr>"
        tb+="</table></section>"
    src="".join(f'<li>{_esc(n)} ({_esc(t)}) — <a href="{_esc(u)}">{_esc(u)}</a></li>' for n,u,t in sources)
    lim="".join(f"<li>{_esc(x)}</li>" for x in limitations)
    doc=f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{_esc(title)}</title><style>
:root{{--bg:#0b1c2c;--surface:#12293f;--text:#f1f5f9;--muted:#a8bdd1;--accent:#2dd4bf;--border:#274b6d;--radius:14px}}
*{{box-sizing:border-box;margin:0;padding:0}}body{{font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--text);line-height:1.55;padding:24px}}
.wrap{{max-width:1150px;margin:0 auto}}h1{{font-size:1.6rem;margin-bottom:6px}}.subtitle{{color:var(--muted);max-width:92ch}}
.badge{{display:inline-block;background:#06281f;border:1px solid var(--accent);color:var(--accent);border-radius:999px;padding:3px 14px;font-size:.85rem;font-weight:600;margin-top:12px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:14px;margin:18px 0}}
.card{{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:18px}}
.kpi-label{{color:var(--muted);font-size:.85rem}}.kpi-value{{font-size:1.45rem;font-weight:700;margin:4px 0}}.kpi-note{{font-size:.85rem;color:var(--muted)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:14px;margin-bottom:14px}}h2{{font-size:1.08rem;margin-bottom:10px}}
.takeaway{{color:var(--accent);font-size:.93rem;margin-top:10px}}table{{width:100%;border-collapse:collapse;font-size:.9rem}}
th,td{{text-align:left;padding:7px 6px;border-bottom:1px solid var(--border)}}th{{color:var(--muted)}}.wide{{margin-bottom:14px}}
a{{color:#38bdf8;word-break:break-all}}ul{{margin-left:18px}}footer{{color:var(--muted);font-size:.85rem;margin-top:22px;border-top:1px solid var(--border);padding-top:14px}}
svg{{width:100%;height:auto}}@media(max-width:560px){{body{{padding:14px}}h1{{font-size:1.3rem}}}}</style></head>
<body><div class="wrap"><header><h1>{_esc(title)}</h1><p class="subtitle">{_esc(subtitle)}</p>
<span class="badge">Fully real published data · no simulated layer · per-row sources</span></header>
<section class="kpis">{k}</section><section class="grid">{ch}</section>{tb}
<section class="card wide"><h2>Sources (one URL per data row in the CSV)</h2><ul>{src}</ul></section>
<section class="card wide"><h2>Limitations</h2><ul>{lim}</ul></section>
<footer>{_esc(footer)}</footer></div></body></html>"""
    path.parent.mkdir(parents=True,exist_ok=True); path.write_text(doc,encoding="utf-8")
def source_list(df):
    s=df.drop_duplicates(["source","source_url","source_type"]).sort_values(["source_type","source"])
    return [(r.source,r.source_url,r.source_type) for r in s.itertuples()]
def audit(df):
    return {"rows":int(len(df)),"primary_rows":int((df.source_type=="primary").sum()),
            "secondary_rows":int((df.source_type=="secondary").sum()),
            "press_only_rows":int((df.press_only.astype(str).str.lower()=="true").sum()),
            "distinct_source_urls":int(df.source_url.nunique()),"simulated_layer":False}

def val(metric,segment,period):
    d=df[(df.metric==metric)&(df.segment==segment)&(df.period==str(period))]
    return float(d.value.iloc[0]) if len(d) else None
occ_q4_25=val("Hotel room occupancy","Saudi Arabia","2025-Q4"); occ_q4_24=val("Hotel room occupancy","Saudi Arabia","2024-Q4")
adr_q4_25=val("Hotel average daily room rate","Saudi Arabia","2025-Q4"); adr_q4_24=val("Hotel average daily room rate","Saudi Arabia","2024-Q4")
# derived RevPAR identity on published GASTAT values, labelled derived
revpar_q4_25=round(occ_q4_25/100*adr_q4_25,1); revpar_q4_24=round(occ_q4_24/100*adr_q4_24,1)
regions={}
for reg in ["Makkah region","Madinah region","Riyadh region"]:
    regions[reg]={"rooms":val("Rooms, all licensed facilities",reg,2025),
     "occupancy_pct":val("Occupancy, all licensed facilities",reg,2025),
     "adr_sar":val("ADR, all licensed facilities",reg,2025),
     "revpar_sar_published":val("RevPAR, all licensed facilities",reg,2025)}
    o,a=regions[reg]["occupancy_pct"],regions[reg]["adr_sar"]
    regions[reg]["revpar_identity_check_sar"]=round(o/100*a,1) if o and a else None
stock=val("Quality hotel stock","Saudi Arabia","2025-09"); pipeline=val("Rooms under construction or advanced planning","Saudi Arabia","2026-02")
planned=val("Planned hotel rooms, all stages","Saudi Arabia","2026-02")
res={"project":"12-hotel-revpar-new-supply",
 "scope":"Published aggregates only: GASTAT tourism establishments, DataSaudi, Knight Frank supply/pipeline, and secondary JLL/Ministry/AJ&Co reporting (flagged). No simulated hotel panel; definitions differ by source and are never blended.",
 "audit":audit(df),
 "gastat_q4":{"occupancy_pct":{"2024-Q4":occ_q4_24,"2025-Q4":occ_q4_25},
  "adr_sar":{"2024-Q4":adr_q4_24,"2025-Q4":adr_q4_25},
  "revpar_sar_derived_identity":{"2024-Q4":revpar_q4_24,"2025-Q4":revpar_q4_25},
  "revpar_change_pct_derived":round(100*(revpar_q4_25/revpar_q4_24-1),2)},
 "regions_2025_secondary":regions,
 "supply":{"quality_stock_rooms_2025_09":stock,"under_construction_or_advanced_2026_02":pipeline,
  "planned_all_stages_2026_02":planned,"pipeline_vs_stock_pct_derived":round(100*pipeline/stock,1)},
 "tourists_2025_million":{"total":val("Tourists, inbound + domestic","Saudi Arabia",2025),
  "inbound":val("Inbound tourists","Saudi Arabia",2025),"domestic":val("Domestic tourists","Saudi Arabia",2025)},
 "forecast":"No single RevPAR forecast headline: published sources disagree on level by definition (GASTAT vs Knight Frank quality set vs licensed-facility set), so a blended forecast would be invented precision.",
 "limitations":["Occupancy/ADR/RevPAR levels are not comparable across sources: GASTAT licensed establishments, Knight Frank quality stock, and AJ&Co/Hotelier secondary sets cover different universes — compare within a source only.",
 "36 of 60 rows are secondary/press-only (flagged per row); re-verify against primary releases before investment use.",
 "Pipeline rooms are announced/planned supply, not openings; timing and completion are not published per project here.",
 "Derived RevPAR (occupancy x ADR) is an identity on published rounded inputs, so small differences vs published RevPAR are rounding.",
 "No causal claim that new supply caused ADR/RevPAR moves; both are reported as published co-movement only."]}
fig=ROOT/"reports/figures"; fig.mkdir(parents=True,exist_ok=True); charts=[]
s1=bar_svg("GASTAT Q4 occupancy and ADR",["2024-Q4","2025-Q4"],[("Occupancy %",[occ_q4_24,occ_q4_25]),("ADR SAR/10",[adr_q4_24/10,adr_q4_25/10])],"primary GASTAT; ADR scaled /10 for display")
(fig/"gastat_q4_occupancy_adr.svg").write_text(s1); charts.append(("GASTAT Q4: occupancy up, ADR down",s1,f"Derived RevPAR fell {abs(res['gastat_q4']['revpar_change_pct_derived'])}% (SAR {revpar_q4_24} to {revpar_q4_25}) despite higher occupancy."))
regs=list(regions)
s2=bar_svg("2025 RevPAR by region (secondary, all licensed facilities)",regs,[("RevPAR SAR",[regions[r]["revpar_sar_published"] for r in regs]),
 ("Occupancy % x3",[regions[r]["occupancy_pct"]*3 for r in regs])],"AJ&Co analysis of Ministry data; occupancy scaled x3")
(fig/"revpar_by_region.svg").write_text(s2); charts.append(("RevPAR by region 2025",s2,"Madinah leads on occupancy; Makkah carries by far the most rooms at the lowest occupancy."))
s3=bar_svg("Quality stock vs pipeline (Knight Frank)",["Stock Sep 2025","Under constr./advanced","Planned all stages"],
 [("Rooms (thousands)",[stock/1e3,pipeline/1e3,planned/1e3])],"thousand rooms, published")
(fig/"supply_pipeline.svg").write_text(s3); charts.append(("Supply pipeline",s3,f"Rooms under construction/advanced planning equal {res['supply']['pipeline_vs_stock_pct_derived']}% of current quality stock (derived ratio)."))
cities=["Makkah","Jeddah","Madinah"]
s4=bar_svg("City ADR and occupancy 2025 (JLL via secondary)",cities,
 [("ADR SAR/10",[val("Hotel ADR, city average",c,2025)/10 if val("Hotel ADR, city average",c,2025) else val("Hotel ADR, city average (Ministry of Tourism-based, indicative)",c,2025)/10 for c in cities]),
  ("Occupancy %",[val("Hotel occupancy, city average",c,2025) for c in cities])],"secondary reporting; ADR scaled /10")
(fig/"city_adr_occupancy.svg").write_text(s4); charts.append(("City ADR vs occupancy",s4,"Madinah: highest occupancy, lowest ADR of the three western cities (secondary JLL figures)."))
(ROOT/"reports/results.json").write_text(json.dumps(res,indent=2))
rows=[[r,f"{regions[r]['rooms']:,.0f}",f"{regions[r]['occupancy_pct']:.0f}%",f"{regions[r]['adr_sar']:,.0f}",f"{regions[r]['revpar_sar_published']:,.0f}"] for r in regs]
write_dashboard(ROOT/"dashboard/index.html","Hotel RevPAR & New Supply: Published Occupancy, ADR and Pipeline",
 "Fully real published data: GASTAT Q4 tourism establishments, DataSaudi tourist counts, Knight Frank quality stock/pipeline, plus flagged secondary city/region reporting. No simulated hotel panel; sources use different universes and are never blended.",
 [("GASTAT occupancy 2025-Q4",f"{occ_q4_25}%",f"vs {occ_q4_24}% a year earlier"),("GASTAT ADR 2025-Q4",f"SAR {adr_q4_25:,.0f}",f"vs SAR {adr_q4_24:,.0f}"),
  ("Derived RevPAR change",f"{res['gastat_q4']['revpar_change_pct_derived']}%","occupancy x ADR identity"),("Sourced rows",str(len(df)),f"{res['audit']['primary_rows']} primary / {res['audit']['secondary_rows']} secondary")],
 charts,[("Regions 2025 — all licensed facilities (secondary)",["Region","Rooms","Occupancy","ADR SAR","RevPAR SAR"],rows)],
 source_list(df),res["limitations"],"ORMITA Analytics Lab · Project 12 · Sources retrieved 2026-12-20 · No blended RevPAR forecast")
print(json.dumps(res["audit"]),res["gastat_q4"])
