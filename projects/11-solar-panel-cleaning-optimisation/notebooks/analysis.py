"""Project 11 analysis — real NASA POWER daily weather + published capacity/soiling studies.
No simulated plant, no invented soiling/cost series: cleaning intervals are quoted from the
published Sakaka study; weather-risk stats are computed from the real daily series."""
import json
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
df=pd.read_csv(ROOT/"data/published_aggregates.csv",dtype={"period":str})
nasa=pd.read_csv(ROOT/"data/nasa_power_daily_real.csv",parse_dates=["date"])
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

def longest_dry(s):
    best=cur=0
    for v in s:
        cur=cur+1 if v<1.0 else 0; best=max(best,cur)
    return best
sites={}
for site,g in nasa.sort_values("date").groupby("site"):
    yrs=g.groupby(g.date.dt.year).ghi_kwh_m2_day.sum()
    sites[site]={"days":int(len(g)),"annual_ghi_kwh_m2":{str(k):round(float(v),1) for k,v in yrs.items()},
     "mean_annual_ghi_kwh_m2":round(float(yrs.mean()),1),"mean_temp_c":round(float(g.temperature_c.mean()),2),
     "mean_annual_rain_mm":round(float(g.groupby(g.date.dt.year).precipitation_mm_day.sum().mean()),1),
     "dry_days_lt1mm_share_pct":round(100*float((g.precipitation_mm_day<1).mean()),1),
     "longest_dry_spell_days":int(longest_dry(g.precipitation_mm_day)),
     "hot_days_tmax_ge45_per_year":round(float((g.temperature_max_c>=45).sum())/3,1),
     "windy_days_ws10m_ge6_per_year":round(float((g.wind_speed_10m_ms>=6).sum())/3,1),
     "low_ghi_days_lt3_per_year":round(float((g.ghi_kwh_m2_day<3).sum())/3,1),
     "monthly_mean_ghi":{str(k):round(float(v),2) for k,v in g.groupby(g.date.dt.month).ghi_kwh_m2_day.mean().items()}}
cap=df[df.metric=="installed_solar_pv_capacity_irena"].sort_values("period")
res={"project":"11-solar-panel-cleaning-optimisation",
 "scope":"Real NASA POWER daily weather (4 Saudi sites, 2023-2025) + published solar capacity (GASTAT/IRENA via secondary) + published soiling studies. No simulated plant operations; no cleaning-cost optimisation without plant data.",
 "audit":audit(df),"nasa_power":{"rows":int(len(nasa)),"sites":sorted(nasa.site.unique()),
  "date_min":str(nasa.date.min().date()),"date_max":str(nasa.date.max().date()),
  "source_type":"primary","distinct_api_urls":int(nasa.source_url.nunique())},
 "weather_risk_by_site":sites,
 "installed_solar_pv_mw_irena":{r.period:float(r.value) for r in cap.itertuples()},
 "published_soiling":{r.metric:float(r.value) for r in df.itertuples() if "soiling" in r.metric or "cleaning_interval" in r.metric or "sandstorm" in r.metric or "attenuation" in r.metric},
 "forecast":"No single forecast headline and no single optimal interval: published Sakaka intervals differ by method (15d dry / 30d wet / 18d yearly mechanised).",
 "limitations":["NASA POWER is gridded satellite/reanalysis, not ground pyranometer or plant SCADA data; site coordinates are point extracts.",
 "Capacity rows are secondary transcriptions of GASTAT/IRENA (flagged press-only); IRENA 2025 may be provisional.",
 "Soiling figures come from published studies at specific sites/periods (Sakaka 2020-2024; review ranges; 2016 Arabian Peninsula modelling) — they are not measurements at the four weather sites and must not be applied as site soiling rates.",
 "Dry-spell/wind/heat counts are weather-risk proxies computed from real daily data, not dust-event or soiling measurements; no causal claim that wind caused soiling.",
 "A cleaning schedule for a real plant needs measured soiling ratio, cleaning cost, water limits and tariff — none published here, so none invented."]}
fig=ROOT/"reports/figures"; fig.mkdir(parents=True,exist_ok=True); charts=[]
names=list(sites)
s1=bar_svg("Mean annual GHI by site (NASA POWER 2023-2025)",names,[("kWh/m2/year",[sites[s]["mean_annual_ghi_kwh_m2"] for s in names])],"real daily data summed by year, averaged")
(fig/"site_ghi.svg").write_text(s1); charts.append(("Solar resource by site",s1,"All four sites exceed 2,000 kWh/m2/yr in the real NASA POWER series."))
months=[str(m) for m in range(1,13)]
s2=line_svg("Monthly mean daily GHI by site",months,[(s,[sites[s]["monthly_mean_ghi"][m] for m in months]) for s in names],"kWh/m2/day")
(fig/"monthly_ghi.svg").write_text(s2); charts.append(("Seasonality of GHI",s2,"Summer peak and winter trough drive when soiling losses cost most energy — a weather fact, not a soiling measurement."))
s3=bar_svg("Weather-risk proxies by site",names,[("Longest dry spell (days)",[sites[s]["longest_dry_spell_days"] for s in names]),
 ("Hot days Tmax>=45C /yr",[sites[s]["hot_days_tmax_ge45_per_year"] for s in names]),
 ("Windy days WS>=6m/s /yr",[sites[s]["windy_days_ws10m_ge6_per_year"] for s in names])],"computed from real daily NASA POWER data")
(fig/"weather_risk.svg").write_text(s3); charts.append(("Weather-risk proxies",s3,"Long dry spells mean rain rarely resets soiling; proxies only — dust itself is not measured here."))
s4=bar_svg("Installed solar PV capacity, Saudi Arabia (IRENA via secondary)",list(res["installed_solar_pv_mw_irena"]),
 [("MW",list(res["installed_solar_pv_mw_irena"].values()))],"MW; 2025 may be provisional")
(fig/"solar_capacity.svg").write_text(s4); charts.append(("Published solar capacity",s4,"Capacity roughly doubled in each of 2024 and 2025 on published figures — cleaning demand scales with fleet size."))
(ROOT/"reports/results.json").write_text(json.dumps(res,indent=2))
rows=[[s,f"{sites[s]['mean_annual_ghi_kwh_m2']:,.0f}",sites[s]["mean_temp_c"],sites[s]["mean_annual_rain_mm"],
 sites[s]["longest_dry_spell_days"],sites[s]["hot_days_tmax_ge45_per_year"],sites[s]["windy_days_ws10m_ge6_per_year"]] for s in names]
write_dashboard(ROOT/"dashboard/index.html","Solar Cleaning Risk: Real Weather, Published Soiling Evidence",
 "Fully real data: NASA POWER daily weather for Sakaka, Riyadh, NEOM area and Jeddah (2023-2025, API URL on every row), published Saudi solar capacity, and peer-reviewed soiling studies. No simulated plant; published Sakaka cleaning intervals are quoted, not re-optimised.",
 [("NASA daily rows",f"{len(nasa):,}","4 sites x 1,096 days"),("Solar PV 2025 (IRENA)","11,882 MW","secondary, may be provisional"),
  ("Sakaka soiling loss (published)","5-20%","2020-2024 study range"),("Sourced aggregate rows",str(len(df)),f"{res['audit']['primary_rows']} primary / {res['audit']['secondary_rows']} secondary")],
 charts,[("Weather-risk summary by site (real NASA POWER)",["Site","GHI kWh/m2/yr","Mean temp C","Rain mm/yr","Longest dry spell d","Hot days/yr","Windy days/yr"],rows)],
 source_list(df)+[("NASA POWER Daily API (per-site request URL on every daily row)","https://power.larc.nasa.gov/docs/services/api/","primary")],
 res["limitations"],"ORMITA Analytics Lab · Project 11 · NASA retrieved 2026-12-20, aggregates 2026-12-22 · No single optimal interval claimed")
print(json.dumps(res["audit"]),res["nasa_power"])
