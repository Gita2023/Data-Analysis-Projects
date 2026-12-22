"""Project 09 analysis — published Mawani aggregates only. No simulated layer, no forecast headline."""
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

def get(metric,segment="Mawani-supervised ports"):
    d=df[(df.metric==metric)&(df.segment==segment)].sort_values("period")
    return d.period.tolist(),[float(v) for v in d.value]
years,total=get("container_throughput_total"); _,imp=get("container_imports"); _,exp=get("container_exports"); _,trans=get("container_transshipment")
gateway=[i+e for i,e in zip(imp,exp)]; share=[100*t/x for t,x in zip(trans,total)]
comp_err=[round(i+e+t-x) for i,e,t,x in zip(imp,exp,trans,total)]
months,mtotal=get("container_throughput_total_monthly"); _,mtrans=get("container_transshipment_monthly")
# align transshipment months
tm=df[df.metric=="container_transshipment_monthly"].set_index("period").value
mshare=[round(100*float(tm[m])/v,2) if m in tm.index else None for m,v in zip(months,mtotal)]
m2025=[(m,v) for m,v in zip(months,mtotal) if m.startswith("2025-")]
sum2025=sum(v for _,v in m2025); annual2025=total[years.index("2025")]
res={"project":"09-saudi-ports-throughput-monitor","scope":"Published Mawani national aggregates (annual 2022-2025, monthly 2024-02..2026-01 as published); per-port throughput not published by Mawani, so no port layer",
 "audit":audit(df),"annual":{"years":years,"total_teu":total,"imports_teu":imp,"exports_teu":exp,"transshipment_teu":trans,
 "gateway_teu":gateway,"transshipment_share_pct":[round(s,2) for s in share],"component_sum_minus_total_teu":comp_err,
 "yoy_total_pct":[None]+[round(100*(total[i]/total[i-1]-1),2) for i in range(1,len(total))],
 "gateway_change_2023_2025_pct":round(100*(gateway[3]/gateway[1]-1),2),
 "transshipment_change_2023_2025_pct":round(100*(trans[3]/trans[1]-1),2)},
 "monthly":{"months":months,"total_teu":mtotal,"transshipment_share_pct":mshare,
 "sum_2025_monthly_teu":sum2025,"annual_2025_teu":annual2025,
 "monthly_vs_annual_2025_gap_pct":round(100*(sum2025/annual2025-1),3),
 "peak_month_2025":max(m2025,key=lambda x:x[1]),"trough_month_2025":min(m2025,key=lambda x:x[1]),
 "peak_trough_ratio_2025":round(max(v for _,v in m2025)/min(v for _,v in m2025),3)},
 "forecast":"No single forecast headline: four annual points across a structural break cannot support one.",
 "limitations":["Most rows are secondary/press-only transcriptions of Mawani releases (flagged per row); SPA rows are primary.",
 "Mawani publishes national totals, not audited per-port TEU; no port split is estimated here.",
 "Two monthly splits as printed do not reconcile (Feb 2024 components exceed total by 40,000 TEU; Oct 2025 exports leave a 128,515 TEU residual) — kept as published, flagged in source text.",
 "2024 SPA-printed total (7,521,085) differs by 221 TEU from the component sum / later releases (7,521,306).",
 "Cargo tonnage scope differs between the 2024 and 2025 releases; tonnage is tabulated, not trended.",
 "Association only: no causal claim about why transshipment fell."]}
fig=ROOT/"reports/figures"; fig.mkdir(parents=True,exist_ok=True)
charts=[]
s1=bar_svg("Mawani TEU by type (annual)",years,[("Gateway (imports+exports)",[g/1e6 for g in gateway]),("Transshipment",[t/1e6 for t in trans])],"million TEU, published")
(fig/"annual_teu_mix.svg").write_text(s1); charts.append(("Annual TEU mix",s1,f"Gateway grew {res['annual']['gateway_change_2023_2025_pct']}% 2023-2025 while transshipment fell {abs(res['annual']['transshipment_change_2023_2025_pct'])}%."))
s2=line_svg("Transshipment share of Mawani TEU",years,[("Annual share %",share)],"% of total TEU")
(fig/"transshipment_share.svg").write_text(s2); charts.append(("Transshipment share",s2,f"Share fell from {share[1]:.1f}% (2023) to {share[3]:.1f}% (2025)."))
s3=bar_svg("Published monthly Mawani TEU",months,[("Total TEU",[v/1e3 for v in mtotal])],"thousand TEU; only months Mawani published in the compiled releases")
(fig/"monthly_teu.svg").write_text(s3); charts.append(("Monthly TEU (published months)",s3,f"2025 peak/trough ratio {res['monthly']['peak_trough_ratio_2025']}x (Dec vs Feb)."))
s4=line_svg("Monthly transshipment share",months,[("Share %",mshare)],"% of monthly TEU")
(fig/"monthly_transshipment_share.svg").write_text(s4); charts.append(("Monthly transshipment share",s4,"Monthly share stayed near the low-20s % through 2025."))
(ROOT/"reports/results.json").write_text(json.dumps(res,indent=2))
rows=[[y,f"{t:,.0f}",f"{g:,.0f}",f"{tr:,.0f}",f"{s:.1f}%"] for y,t,g,tr,s in zip(years,total,gateway,trans,share)]
write_dashboard(ROOT/"dashboard/index.html","Saudi Ports Throughput Monitor: Gateway Strength, Transshipment Risk",
 "Fully real published data: Mawani national container aggregates, annual 2022-2025 and published months to Jan 2026. Every row carries one source URL plus primary/secondary and press-only flags. No simulated port layer; Mawani does not publish audited per-port TEU.",
 [("2025 total TEU",f"{annual2025/1e6:.2f}M","+10.6% YoY, below 2023 peak"),("Transshipment share 2025",f"{share[3]:.1f}%",f"vs {share[1]:.1f}% in 2023"),
  ("Gateway growth 2023-25",f"+{res['annual']['gateway_change_2023_2025_pct']}%","imports + exports"),("Sourced rows",str(len(df)),f"{res['audit']['primary_rows']} primary / {res['audit']['secondary_rows']} secondary")],
 charts,[("Published annual table",["Year","Total TEU","Gateway TEU","Transshipment TEU","Trans. share"],rows)],
 source_list(df),res["limitations"],"ORMITA Analytics Lab · Project 09 · Sources retrieved 2026-12-20 · No forecast headline (four annual points, structural break)")
print(json.dumps(res["audit"]),res["annual"]["transshipment_share_pct"],res["monthly"]["monthly_vs_annual_2025_gap_pct"])
