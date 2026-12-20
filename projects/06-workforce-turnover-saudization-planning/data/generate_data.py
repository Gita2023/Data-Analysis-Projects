"""Generate SIMULATED HR data for workforce turnover & Saudization planning.

No real people or company. Nationality group exists ONLY for Saudization ratio
accounting. In this simulation Saudi hires face a higher outside-option hazard
(a labour-market/pay assumption, stated openly); nationality is excluded from
the early-exit risk model in analysis.py.
"""
import numpy as np, pandas as pd
from pathlib import Path
rng=np.random.default_rng(42)
OUT=Path(__file__).parent
N=2400; END=pd.Timestamp('2025-12-31')
depts=['Operations','Engineering','Sales','Customer Service','Finance','HR/Admin','IT','Logistics']
dept_p=[.24,.16,.14,.14,.07,.06,.07,.12]
roles={'Operations':'Field Operations','Engineering':'Engineering','Sales':'Sales','Customer Service':'Support','Finance':'Finance','HR/Admin':'Corporate','IT':'Technology','Logistics':'Logistics'}
cities=['Riyadh','Jeddah','Dammam/Khobar','Makkah','Madinah']; city_p=[.42,.22,.16,.11,.09]
levels=['Entry','Mid','Senior','Lead','Manager']; level_p=[.34,.36,.18,.08,.04]
base_salary={'Entry':5500,'Mid':9000,'Senior':14000,'Lead':19000,'Manager':26000}
rows=[]
for i in range(N):
    dept=rng.choice(depts,p=dept_p); level=rng.choice(levels,p=level_p); city=rng.choice(cities,p=city_p)
    saudi=rng.random()<0.40
    hire=pd.Timestamp('2021-01-01')+pd.Timedelta(days=int(rng.integers(0,1826)))  # 2021-2025
    if hire>END: hire=END-pd.Timedelta(days=int(rng.integers(0,365)))
    salary_vs_market=float(np.clip(rng.normal(0,14),-38,38))  # %
    # Saudi hires paid closer to market on average in sim, but more outside options
    if saudi: salary_vs_market+=4
    salary=base_salary[level]*(1+salary_vs_market/100)*float(rng.lognormal(0,.08))
    span=int(np.clip(rng.normal(9,4),3,22)); overtime=float(np.clip(rng.normal(14,10),0,55))
    training=float(np.clip(rng.normal(22,14),0,70)); commute=float(np.clip(rng.lognormal(2.6,.65),2,85))
    onboarding=float(np.clip(rng.normal(65,20),5,100))  # onboarding quality score
    contract=rng.choice(['Permanent','Fixed-term'],p=[.82,.18])
    perf=rng.choice(['Below','Meets','Exceeds'],p=[.14,.64,.22])
    # monthly hazard
    logit=-4.55
    logit+= -0.028*salary_vs_market + 0.020*overtime + 0.045*(span-9) + 0.009*commute
    logit+= -0.010*training -0.012*(onboarding-65)
    logit+= {'Customer Service':.45,'Sales':.38,'Operations':.28,'Logistics':.22,'Engineering':0,'IT':.05,'Finance':-.15,'HR/Admin':-.1}[dept]
    logit+= {'Entry':.35,'Mid':.1,'Senior':-.1,'Lead':-.25,'Manager':-.4}[level]
    if contract=='Fixed-term': logit+=.25
    if saudi: logit+=.38  # outside-options assumption (see README); NOT a model feature
    p_month=1/(1+np.exp(-logit))
    max_months=int((END-hire).days//30)
    exit_month=None
    for m in range(1,max_months+1):
        # hazard peaks months 3-12, falls after
        mult=1.5 if m<=3 else 1.35 if m<=12 else 0.85 if m<=24 else 0.65
        if rng.random()<min(p_month*mult,.6):
            exit_month=m; break
    if exit_month:
        exit_date=hire+pd.Timedelta(days=int(exit_month*30.44+rng.integers(0,20)))
        if exit_date>END: exit_date=None; tenure=(END-hire).days/30.44
        else: tenure=(exit_date-hire).days/30.44
    else:
        exit_date=None; tenure=(END-hire).days/30.44
    if exit_date is not None:
        reasons=['Better offer','Pay','Workload','Manager','Relocation','Contract end','Personal']
        w=np.array([.30,.20,.15,.10,.08,.09,.08],dtype=float)
        if salary_vs_market<-10: w[1]+=0.18
        if overtime>28: w[2]+=0.16
        if span>14: w[3]+=0.10
        if contract=='Fixed-term': w[5]+=0.16
        reason=rng.choice(reasons,p=w/w.sum())
    else: reason=''
    rows.append(dict(employee_id=f'SIM-{i+1:04d}',hire_date=hire.date(),exit_date=exit_date.date() if exit_date is not None else '',
        department=dept,role_family=roles[dept],level=level,city=city,
        nationality_group='Saudi' if saudi else 'Non-Saudi',
        salary_sar=round(salary),salary_vs_market_pct=round(salary_vs_market,1),
        manager_span=span,overtime_hours_month=round(overtime,1),training_hours_year=round(training,1),
        commute_km=round(commute,1),onboarding_score=round(onboarding),contract_type=contract,
        performance_band=perf,tenure_months=round(tenure,1),exit_reason=reason))
df=pd.DataFrame(rows)
# documented messy data
messy=pd.concat([df,df.sample(25,random_state=1)],ignore_index=True)
for col,n in [('salary_vs_market_pct',35),('overtime_hours_month',30),('commute_km',25),('training_hours_year',20)]:
    idx=rng.choice(messy.index,n,replace=False); messy.loc[idx,col]=np.nan
idx=rng.choice(messy.index,8,replace=False); messy.loc[idx,'salary_sar']=messy.loc[idx,'salary_sar']*10
messy.to_csv(OUT/'employees_simulated.csv',index=False)
print(f'Wrote {len(messy)} raw rows ({len(df)} employees + duplicates/missing/outliers) to employees_simulated.csv')
print('SIMULATED DATA - no real people or company.')
