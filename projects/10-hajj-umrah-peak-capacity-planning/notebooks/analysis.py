"""Project 10 analysis: queueing, staffing (Erlang-C), scenarios, forecast.
Published aggregates are real (sourced); operations are simulated and labelled.
"""
import json, math
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
ROOT=Path(__file__).resolve().parents[1]
rng=np.random.default_rng(42)

pub=pd.read_csv(ROOT/"data/published_aggregates.csv")
raw=pd.read_csv(ROOT/"data/operations_hourly_simulated.csv")
log=[f"raw rows {len(raw)}"]
df=raw.drop_duplicates(subset=["day","period","hour"]).copy(); log.append(f"after dedupe {len(df)}")
# x10 typo: arrivals > 6x period-hour median
med=df.groupby(["period","hour"]).guest_arrivals.transform("median")
bad=df.guest_arrivals>6*med; log.append(f"arrivals typos fixed {int(bad.sum())}")
df.loc[bad,"guest_arrivals"]=med[bad]
log.append(f"missing wait_p90 imputed {int(df.wait_p90_min.isna().sum())} (period-hour median)")
df["wait_p90_min"]=df.wait_p90_min.fillna(df.groupby(["period","hour"]).wait_p90_min.transform("median"))
print("\n".join(log))

daily=df.groupby(["day","period"],as_index=False).agg(guests=("guest_arrivals","sum"),
    peak_hour_guests=("guest_arrivals","max"),wait_p90_max=("wait_p90_min","max"),
    within15=("pct_within_15min","mean"),occ=("occupancy_pct","max"),bus_wait_max=("bus_wait_min","max"))
by_period=daily.groupby("period").agg(days=("day","count"),guests_day=("guests","mean"),
    peak_hour=("peak_hour_guests","mean"),wait_p90=("wait_p90_max","median"),
    within15=("within15","mean"),occ=("occ","median"),bus_wait=("bus_wait_max","median")).round(1)
order=["Normal Umrah","Ramadan early","Ramadan last 10 nights","Eid","Hajj build-up","Hajj peak days"]
by_period=by_period.reindex(order)
print(by_period)

peak_row=df.loc[df.guest_arrivals.idxmax()]
# bootstrap CI for peak-period daily guests
peak_daily=daily[daily.period=="Hajj peak days"].guests.values
boot=[rng.choice(peak_daily,len(peak_daily),replace=True).mean() for _ in range(2000)]
peak_ci=[float(np.percentile(boot,2.5)),float(np.percentile(boot,97.5))]
# tests
a=daily[daily.period=="Normal Umrah"].guests; b=daily[daily.period=="Ramadan last 10 nights"].guests
mw=stats.mannwhitneyu(b,a,alternative="greater"); r_rb=1-2*mw.statistic/(len(a)*len(b))
kw=stats.kruskal(*[g.guests.values for _,g in daily.groupby("period")])
rho=stats.spearmanr(df.guest_arrivals,df.wait_p90_min)
# Little's law check at peak hour: L = lambda * W
lam=float(peak_row.checkin_parties); W=float(peak_row.wait_p50_min)/60
little={"lambda_parties_h":round(lam,1),"W_hours_p50":round(W,3),
        "L_implied_parties":round(lam*W,1),"queue_observed_parties":float(peak_row.queue_parties_end)}

def erlang_c(c,lam,mu):
    """P(wait>0) for M/M/c; lam,mu per hour."""
    a=lam/mu
    if c<=a: return 1.0
    s=sum(a**k/math.factorial(k) for k in range(c))
    last=a**c/math.factorial(c)*(c/(c-a))
    return last/(s+last)
def p_wait_gt(c,lam,mu,t_min):
    return min(1.0,erlang_c(c,lam,mu)*math.exp(-(c*mu-lam)*t_min/60))
def required_desks(lam,mu=60/8,t=15,target=0.10):
    c=int(lam/mu)+1
    while p_wait_gt(c,lam,mu,t)>target and c<300: c+=1
    return c
# staffing table: representative peak-season day profile (Hajj peak mean by hour)
prof=df[df.period=="Hajj peak days"].groupby("hour").agg(parties=("checkin_parties","mean"),
    desks=("desks_open","mean"),wait90=("wait_p90_min","median")).round(1)
staffing=[]
for h,row in prof.iterrows():
    req=required_desks(row.parties)
    staffing.append(dict(hour=int(h),parties_h=float(row.parties),desks_rostered=float(row.desks),
        desks_required_15min=req,wait_p90_median=float(row.wait90),
        p_wait_gt15_rostered=round(p_wait_gt(max(int(row.desks),1),row.parties,60/8,15)*100,1)))
peak_hour_staff=max(staffing,key=lambda x:x["parties_h"])

def simulate(desk_mult=1.0,peak_desk_add=0,smooth=0.0,digital=0.0,bus_mult=1.0):
    """Fluid re-simulation of check-in + bus queues under a scenario."""
    d=df.sort_values(["day","hour"]).copy()
    arr=d.checkin_parties.values.astype(float).copy()
    if smooth>0:  # shift share of each hour's arrivals to neighbouring hours
        arr=arr*(1-smooth)+smooth*0.5*(np.roll(arr,1)+np.roll(arr,-1))
    svc=8.0*(1-0.55*digital)  # digital pre-check-in cuts desk service time
    desks=d.desks_open.values*desk_mult+np.where(d.period.isin(["Ramadan last 10 nights","Hajj peak days"]),peak_desk_add,0)
    cap=desks*60/svc; q=0.0; waits=[]; 
    bus_q=0.0; bus_waits=[]
    for i in range(len(d)):
        q=max(0.0,q+arr[i]-cap[i]); waits.append(q/cap[i]*60)
        bd=d.bus_demand_guests.values[i]; bc=d.bus_capacity_guests_h.values[i]*bus_mult
        bus_q=max(0.0,bus_q+bd-bc); bus_waits.append(bus_q/bc*60)
    waits=np.array(waits); peak_mask=d.period.isin(["Ramadan last 10 nights","Hajj peak days"]).values
    return dict(wait_p90_peak_min=round(float(np.percentile(waits[peak_mask],90)),1),
        wait_max_min=round(float(waits.max()),1),
        hours_wait_gt30=int((waits>30).sum()),
        bus_wait_p90_peak_min=round(float(np.percentile(np.array(bus_waits)[peak_mask],90)),1))
scenarios={
 "Baseline (current roster/fleet)":simulate(),
 "+16 desks on peak-period days":simulate(peak_desk_add=16),
 "Stagger arrivals (smooth 25% of peak hours)":simulate(smooth=0.25),
 "Digital pre-check-in 40% adoption":simulate(digital=0.40),
 "+20% buses":simulate(bus_mult=1.20),
 "Combined: +16 desks + stagger + digital 40% +20% buses":simulate(peak_desk_add=16,smooth=0.25,digital=0.40,bus_mult=1.20),
}
# bottleneck: utilisation at peak hour
desk_util=float(peak_row.checkin_parties/(peak_row.desks_open*60/8))
bus_util=float(peak_row.bus_demand_guests/peak_row.bus_capacity_guests_h)
# forecast: Umrah abroad path 16.92M (2024) -> 30M (2030): required CAGR; scenarios
cagr=(30/16.92)**(1/6)-1
forecast={str(y):round(16.92*(1+cagr)**(y-2024),2) for y in range(2025,2031)}
results=dict(
 published=pub.to_dict("records"), cleaning_log=log,
 by_period=by_period.reset_index().to_dict("records"),
 total_guests=int(df.guest_arrivals.sum()), days=int(df.day.nunique()),
 peak_hour=dict(period=str(peak_row.period),hour=int(peak_row.hour),guests=int(peak_row.guest_arrivals),
   parties=float(peak_row.checkin_parties),desks=int(peak_row.desks_open),
   wait_p90=float(peak_row.wait_p90_min),occupancy=float(peak_row.occupancy_pct)),
 peak_daily_ci=[round(x) for x in peak_ci],
 tests=dict(mannwhitney_last10_vs_normal_p=float(mw.pvalue),rank_biserial=round(float(r_rb),3),
   kruskal_p=float(kw.pvalue),spearman_arrivals_wait90=round(float(rho.statistic),3)),
 little_law=little, staffing_peak_day=staffing, peak_hour_staffing=peak_hour_staff,
 utilisation_peak_hour=dict(desks=round(desk_util,3),buses=round(bus_util,3)),
 scenarios=scenarios, umrah_cagr_required=round(float(cagr)*100,2), umrah_path_m=forecast,
 service_level_overall=round(float(df.pct_within_15min.mean()),1),
 wait_percentiles=dict(p50=round(float(df.wait_p50_min.median()),1),
   p90_peak_periods=round(float(df[df.period.isin(order[2:])].wait_p90_min.median()),1)))
(ROOT/"reports/results.json").write_text(json.dumps(results,indent=1))

# --- SVG figures (hand-rolled, no external assets) ---
def bars(path,title,labels,values,color="#0f766e",unit=""):
    W,H=760,380; mx=max(max(values)*1.15,1); bw=(W-120)/len(values)
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="sans-serif">',
       f'<rect width="{W}" height="{H}" fill="#ffffff"/><text x="30" y="32" font-size="17" font-weight="bold">{title}</text>']
    for i,(l,v) in enumerate(zip(labels,values)):
        h=(H-110)*v/mx; x=60+i*bw
        s.append(f'<rect x="{x:.0f}" y="{H-70-h:.0f}" width="{bw*0.62:.0f}" height="{h:.0f}" fill="{color}"/>')
        s.append(f'<text x="{x+bw*0.31:.0f}" y="{H-78-h:.0f}" font-size="12" text-anchor="middle">{v:,.0f}{unit}</text>')
        s.append(f'<text x="{x+bw*0.31:.0f}" y="{H-48}" font-size="11" text-anchor="middle">{l}</text>')
    s.append("</svg>"); Path(path).write_text("\n".join(s))
short=["Normal","Ramadan\nearly","Last 10","Eid","Hajj\nbuild-up","Hajj peak"]
bars(ROOT/"reports/figures/guests_by_period.svg","Guest arrivals per day by period (simulated)",
     [s.replace("\n"," ") for s in short],by_period.guests_day.tolist())
bars(ROOT/"reports/figures/wait_p90_by_period.svg","Median daily-max check-in wait p90, minutes (simulated)",
     [s.replace("\n"," ") for s in short],by_period.wait_p90.tolist(),color="#b45309")
hp=df[df.period=="Hajj peak days"].groupby("hour").guest_arrivals.mean()
bars(ROOT/"reports/figures/hourly_profile_peak.svg","Hajj peak days: guest arrivals by hour (simulated)",
     [f"{h:02d}" for h in hp.index],hp.round(0).tolist(),color="#1d4ed8")
bars(ROOT/"reports/figures/scenario_wait.svg","Scenario: peak-period wait p90, minutes (simulated)",
     ["Baseline","+16 desks","Stagger","Digital 40%","+20% buses","Combined"],
     [v["wait_p90_peak_min"] for v in scenarios.values()],color="#7c3aed")

# dashboard injection
dash=ROOT/"dashboard/index.html"
if dash.exists():
    html=dash.read_text()
    start=html.index("const DATA = ")+len("const DATA = "); end=html.index(";\n",start)
    dash.write_text(html[:start]+json.dumps(results)+html[end:])
print(json.dumps({k:results[k] for k in ["total_guests","peak_hour","utilisation_peak_hour",
  "peak_hour_staffing","scenarios","umrah_cagr_required","service_level_overall"]},indent=1))
