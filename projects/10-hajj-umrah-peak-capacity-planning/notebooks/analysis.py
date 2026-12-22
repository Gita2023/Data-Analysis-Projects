"""Project 10 analysis — published GASTAT/SPA Hajj-Umrah aggregates only. No simulated operations layer."""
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

def val(metric,period):
    d=df[(df.metric==metric)&(df.period==str(period))]
    return float(d.value.iloc[0]) if len(d) else None
hajj={y:val("Hajj pilgrims total",y) for y in ["2023","2024","2025","2026"]}
ext25=val("Hajj pilgrims external",2025); air25=val("Hajj pilgrims arriving by air",2025)
um_abroad={y:val("Umrah performers from abroad",y) for y in ["2023","2024"]}
um_total24=val("Umrah performers total incl domestic",2024); target=val("Umrah performers from abroad target",2030)
trains=val("Haramain trains",2026); seats=val("Haramain seats per train",2026); season_seats=val("Haramain Hajj-season seats offered 1-20 Dhu Al-Qidah",2026)
# arithmetic on published values only, labelled derived
gap_to_target=target-um_abroad["2024"]; required_cagr=(target/um_abroad["2024"])**(1/6)-1
res={"project":"10-hajj-umrah-peak-capacity-planning",
 "scope":"Published aggregates only: GASTAT Hajj counts, Umrah counts and Vision 2030 target, Haramain published capacity. No hourly/queue simulation — no published hourly demand series exists in the sources.",
 "audit":audit(df),"hajj_pilgrims_total":hajj,
 "hajj_change_2024_2025_pct":round(100*(hajj["2025"]/hajj["2024"]-1),2),
 "hajj_2025_external_share_pct":round(100*ext25/hajj["2025"],2),
 "hajj_2025_air_share_of_external_pct":round(100*air25/ext25,2),
 "umrah_from_abroad":um_abroad,"umrah_total_incl_domestic_2024":um_total24,
 "umrah_domestic_implied_2024_derived":um_total24-um_abroad["2024"],
 "vision2030_umrah_from_abroad_target":target,"gap_2024_to_target":gap_to_target,
 "required_cagr_2024_2030_pct_derived":round(100*required_cagr,2),
 "haramain":{"trains":trains,"seats_per_train":seats,"fleet_seats_one_departure_wave_derived":trains*seats,
 "hajj_season_seats_offered_1_20_dhu_al_qidah_2026":season_seats,
 "season_seats_per_hajj_pilgrim_2026_derived":round(season_seats/hajj["2026"],3)},
 "forecast":"No single forecast headline: the 30M figure is a policy target, not a forecast; required CAGR is arithmetic, labelled derived.",
 "limitations":["Only 13 published aggregate rows; Hajj 2023/2024 and Umrah rows are secondary/press-only transcriptions (flagged), GASTAT 2025 and SPA rows are primary.",
 "Hajj is a fixed-date peak (~1.7-1.8M) while Umrah is year-round and an order of magnitude larger; the two must not be added into one capacity number without a calendar model, which published aggregates do not support.",
 "No published hourly arrival, queue or wait-time series was sourced, so peak-hour capacity and waiting times are not estimated.",
 "Derived figures (domestic Umrah residual, required CAGR, seats per pilgrim) are arithmetic on published values, not published statistics.",
 "2026 Hajj total is secondary-flagged; re-verify against the GASTAT primary release before operational use."]}
fig=ROOT/"reports/figures"; fig.mkdir(parents=True,exist_ok=True); charts=[]
s1=bar_svg("Hajj pilgrims (published totals)",list(hajj),[("Pilgrims (millions)",[v/1e6 for v in hajj.values()])],"millions; 2026 secondary-flagged")
(fig/"hajj_pilgrims.svg").write_text(s1); charts.append(("Hajj pilgrims",s1,f"2025 total fell {abs(res['hajj_change_2024_2025_pct'])}% vs 2024; external pilgrims were {res['hajj_2025_external_share_pct']}% of the 2025 total."))
s2=bar_svg("Umrah performers from abroad vs 2030 target",["2023","2024","2030 target"],[("Millions",[um_abroad["2023"]/1e6,um_abroad["2024"]/1e6,target/1e6])],"millions/year; target is policy, not forecast")
(fig/"umrah_vs_target.svg").write_text(s2); charts.append(("Umrah vs Vision target",s2,f"Closing the 2024 gap needs ~{res['required_cagr_2024_2030_pct_derived']}%/yr compound growth (derived arithmetic)."))
s3=bar_svg("Umrah 2024: from abroad vs domestic (derived residual)",["2024"],[("From abroad (M)",[um_abroad["2024"]/1e6]),("Domestic residual (M)",[(um_total24-um_abroad["2024"])/1e6])],"millions; domestic = published total minus published abroad")
(fig/"umrah_mix_2024.svg").write_text(s3); charts.append(("Umrah mix 2024",s3,"Domestic performers are the larger share of the published 2024 total."))
s4=bar_svg("Haramain published capacity",["Fleet seats (35x417)","Season seats offered"],[("Seats (thousands)",[trains*seats/1e3,season_seats/1e3])],"thousand seats; season = 1-20 Dhu Al-Qidah 2026 (SPA)")
(fig/"haramain_capacity.svg").write_text(s4); charts.append(("Haramain capacity",s4,f"Season seats offered equal {res['haramain']['season_seats_per_hajj_pilgrim_2026_derived']} per 2026 Hajj pilgrim (derived; not all pilgrims use the train)."))
(ROOT/"reports/results.json").write_text(json.dumps(res,indent=2))
rows=[[m,p,f"{float(v):,.0f}",u,t] for m,p,v,u,t in zip(df.metric,df.period,df.value,df.unit,df.source_type)]
write_dashboard(ROOT/"dashboard/index.html","Hajj & Umrah Peak Capacity: Published Counts vs the 2030 Target",
 "Fully real published data: GASTAT Hajj counts, published Umrah counts, the Vision 2030 Umrah target and SPA Haramain capacity. No simulated hourly operations layer — published aggregates do not support queue or wait-time estimates.",
 [("Hajj 2025",f"{hajj['2025']/1e6:.2f}M",f"{res['hajj_change_2024_2025_pct']}% vs 2024"),("Umrah from abroad 2024",f"{um_abroad['2024']/1e6:.1f}M","vs 30M 2030 target"),
  ("Required CAGR to target",f"{res['required_cagr_2024_2030_pct_derived']}%/yr","derived arithmetic, not a forecast"),("Sourced rows",str(len(df)),f"{res['audit']['primary_rows']} primary / {res['audit']['secondary_rows']} secondary")],
 charts,[("All published aggregates",["Metric","Period","Value","Unit","Source type"],rows)],
 source_list(df),res["limitations"],"ORMITA Analytics Lab · Project 10 · Sources retrieved 2026-12-20 · Target is policy, not a forecast")
print(json.dumps(res["audit"]),res["required_cagr_2024_2030_pct_derived"])
