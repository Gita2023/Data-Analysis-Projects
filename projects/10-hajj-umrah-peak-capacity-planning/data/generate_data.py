"""Generate Project 10 data.

Published aggregates are transcribed with sources. Operational microdata are
SIMULATED for a synthetic composite peak season (Ramadan + Hajj stress periods
combined for planning; not a real calendar and not any real operator's data).
No pilgrim profiling: only aggregate flows, queues, buses, rooms and staffing.
"""
import numpy as np, pandas as pd
from pathlib import Path
rng=np.random.default_rng(42)
OUT=Path(__file__).parent
RETRIEVED="2026-12-20"

published=pd.DataFrame([
 # metric, period, value, unit, source, url
 ["Hajj pilgrims total","2023",1845045,"pilgrims","GASTAT Hajj statistics (via secondary summary)","https://en.annahar.com/en/313049/hajj-from-a-thousand-to-18-million-how-did-saudi-arabia-regain-the-largest-human-gathering"],
 ["Hajj pilgrims total","2024",1833164,"pilgrims","GASTAT Hajj statistics (via secondary summary)","https://en.annahar.com/en/313049/hajj-from-a-thousand-to-18-million-how-did-saudi-arabia-regain-the-largest-human-gathering"],
 ["Hajj pilgrims total","2025",1673230,"pilgrims","GASTAT Hajj Statistics Publication 2025","https://www.stats.gov.sa/documents/d/guest/hajj-report-1446h-en"],
 ["Hajj pilgrims external","2025",1506576,"pilgrims","GASTAT Hajj Statistics Publication 2025","https://www.stats.gov.sa/documents/d/guest/hajj-report-1446h-en"],
 ["Hajj pilgrims arriving by air","2025",1435017,"pilgrims","GASTAT Hajj Statistics Publication 2025","https://www.stats.gov.sa/documents/d/guest/hajj-report-1446h-en"],
 ["Hajj pilgrims total","2026",1707301,"pilgrims","GASTAT via Arab News reporting (secondary)","https://wadanago.com/blog/hajj-2026-1447-in-numbers-pilgrim-statistics"],
 ["Umrah performers from abroad","2023",13560000,"performers","Pilgrim Experience Program figures via Qoyod report (secondary)","https://www.qoyod.com/wp-content/uploads/2026/06/serving-pilgrims-vision-2030-qoyod-en.pdf"],
 ["Umrah performers from abroad","2024",16920000,"performers","Pilgrim Experience Program figures via Qoyod report (secondary)","https://www.qoyod.com/wp-content/uploads/2026/06/serving-pilgrims-vision-2030-qoyod-en.pdf"],
 ["Umrah performers total incl domestic","2024",35802452,"performers","GASTAT via Qoyod report (secondary)","https://www.qoyod.com/wp-content/uploads/2026/06/serving-pilgrims-vision-2030-qoyod-en.pdf"],
 ["Umrah performers from abroad target","2030",30000000,"performers/year","Vision 2030 / Pilgrim Experience Program target","https://www.qoyod.com/wp-content/uploads/2026/06/serving-pilgrims-vision-2030-qoyod-en.pdf"],
 ["Haramain trains","2026",35,"trains","Saudi Press Agency","https://www.spa.gov.sa/en/N2584378"],
 ["Haramain seats per train","2026",417,"seats","Saudi Press Agency","https://www.spa.gov.sa/en/N2584378"],
 ["Haramain Hajj-season seats offered 1-20 Dhu Al-Qidah","2026",2210000,"seats","Saudi Press Agency","https://www.spa.gov.sa/en/N2584378"],
],columns=["metric","period","value","unit","source","source_url"])
published["retrieved"]=RETRIEVED
published.to_csv(OUT/"published_aggregates.csv",index=False)

# --- Simulated operations: one large hotel/transport operator cluster ---
# 75-day composite peak season. Base ~4,200 guest arrivals/day normal Umrah,
# scaled by period. Calibration anchor: 16.92M foreign Umrah in 2024 implies
# ~46k/day nationally; this cluster is a small share, stated as assumption.
periods=[("Normal Umrah",30,1.00),("Ramadan early",15,1.45),("Ramadan last 10 nights",10,2.30),
         ("Eid",5,1.60),("Hajj build-up",10,2.00),("Hajj peak days",5,2.85)]
# hourly arrival profile: flight-bank surges
profile=np.array([.030,.045,.040,.025,.015,.012,.020,.038,.052,.048,.040,.038,
                  .045,.055,.065,.058,.045,.040,.038,.045,.060,.068,.058,.042])
profile=profile/profile.sum()
ROOMS=18000; DESKS_MAX=46; BUSES=18; BUS_CAP=45; BUS_CYCLE_H=1.25
rows=[]; day=0; queue=0.0; bus_queue=0.0; occupied=ROOMS*0.55
for pname,ndays,mult in periods:
    for _ in range(ndays):
        day+=1
        daily=4200*mult*rng.lognormal(0,0.07)
        # departures free rooms; length of stay ~6 nights normal, longer at peak
        occupied=max(0,occupied-occupied/(4+1.5*(mult-1)))
        for h in range(24):
            guests=rng.poisson(daily*profile[h])
            parties=guests/2.2  # check-in transactions
            # staffing roster: follows expected profile but capped, thin at night
            shift_base=14 if h<6 else 30 if h<14 else 36 if h<20 else 40
            desks=int(np.clip(round(shift_base*min(mult,1.30)),7,DESKS_MAX))
            staff=desks+int(rng.integers(6,14))  # + concierge/transport staff
            service_min=8.0*rng.lognormal(0,0.08)  # per party
            capacity=desks*60/service_min  # parties/hour
            queue=max(0.0,queue+parties-capacity)
            wait_min=(queue/max(capacity,1))*60
            # individual wait distribution around fluid estimate
            waits=rng.lognormal(mean=np.log(max(wait_min,1.5)+2),sigma=0.55,size=max(int(parties),1))
            # buses: 68% of guests need a transfer this hour
            bus_demand=guests*0.68
            bus_cap_h=BUSES*BUS_CAP/BUS_CYCLE_H*(0.82 if h in (7,8,17,18,19) else 1.0)  # traffic
            bus_queue=max(0.0,bus_queue+bus_demand-bus_cap_h)
            bus_wait=(bus_queue/max(bus_cap_h,1))*60
            occupied=min(ROOMS,occupied+guests/2.2*0.92)
            rows.append(dict(day=day,period=pname,hour=h,guest_arrivals=guests,
                checkin_parties=round(parties,1),desks_open=desks,staff_on_shift=staff,
                service_min_per_party=round(service_min,2),queue_parties_end=round(queue,1),
                wait_p50_min=round(float(np.median(waits)),1),wait_p90_min=round(float(np.percentile(waits,90)),1),
                wait_p99_min=round(float(np.percentile(waits,99)),1),
                pct_within_15min=round(float((waits<=15).mean()*100),1),
                bus_demand_guests=round(bus_demand),bus_capacity_guests_h=round(bus_cap_h),
                bus_queue_guests_end=round(bus_queue),bus_wait_min=round(bus_wait,1),
                rooms_occupied=round(occupied),rooms_total=ROOMS,
                occupancy_pct=round(occupied/ROOMS*100,1),
                delay_incidents=int(rng.poisson(0.25*mult))))
ops=pd.DataFrame(rows)
# documented mess: duplicates, missing waits, one x10 typo
mess=pd.concat([ops,ops.sample(24,random_state=1)],ignore_index=True)
mess.loc[mess.sample(30,random_state=2).index,"wait_p90_min"]=np.nan
i=mess.sample(1,random_state=3).index[0]; mess.loc[i,"guest_arrivals"]*=10
mess.to_csv(OUT/"operations_hourly_simulated.csv",index=False)
print(f"published rows={len(published)} ops raw={len(mess)} days={day} guests={ops.guest_arrivals.sum():,}")
