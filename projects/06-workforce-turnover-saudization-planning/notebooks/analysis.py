"""A-to-Z analysis: workforce turnover & Saudization planning (SIMULATED data).

Fairness: nationality is used ONLY for Saudization ratio accounting.
The early-exit model uses job/process features only — nationality and gender
are excluded predictors (gender is not even in the dataset).
"""
import json, re
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams["svg.hashsalt"] = "ormita-analytics-lab"
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, accuracy_score, precision_score, recall_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

ROOT=Path(__file__).resolve().parents[1]; END=pd.Timestamp('2025-12-31')
plt.rcParams.update({'figure.facecolor':'white','axes.facecolor':'white','text.color':'#0f2a43',
 'axes.labelcolor':'#0f2a43','xtick.color':'#475569','ytick.color':'#475569','axes.edgecolor':'#274b6d','savefig.facecolor':'white'})
TEAL,BLUE,AMBER='#2dd4bf','#38bdf8','#fbbf24'

raw=pd.read_csv(ROOT/'data/employees_simulated.csv',parse_dates=['hire_date','exit_date'])
log=[f'Raw rows: {len(raw)}']
df=raw.drop_duplicates('employee_id').copy(); log.append(f'After de-duplication: {len(df)}')
for c in ['salary_vs_market_pct','overtime_hours_month','commute_km','training_hours_year']:
    n=df[c].isna().sum(); df[c]=df[c].fillna(df[c].median()); log.append(f'Imputed {n} missing {c} with median')
out=df.salary_sar>3*df.groupby('level').salary_sar.transform('median'); log.append(f'Fixed {out.sum()} salary x10 outliers with level median')
df['salary_sar']=df.salary_sar.astype(float); df.loc[out,'salary_sar']=df.groupby('level').salary_sar.transform('median')[out]
df['exited']=df.exit_date.notna(); df['active']=~df.exited
df['tenure_m']=(df.exit_date.fillna(END)-df.hire_date).dt.days/30.44
print('\n'.join(log))

def wilson(k,n):
    if n==0: return (0,0)
    p=k/n; z=1.96; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return (float(c-h),float(c+h))

# Monthly headcount & Saudization ratio
months=pd.date_range('2023-01-31','2025-12-31',freq='ME')
snap=[]
for m in months:
    act=df[(df.hire_date<=m)&(df.exit_date.isna()|(df.exit_date>m))]
    s=(act.nationality_group=='Saudi').sum()
    snap.append(dict(month=str(m.date()),headcount=len(act),saudi=int(s),ratio_pct=100*s/len(act) if len(act) else 0))
snap=pd.DataFrame(snap)
# Annual turnover 2025: exits / average monthly headcount
exits25=df[df.exit_date.dt.year==2025]
avg_hc=snap[snap.month.str.startswith('2025')].headcount.mean()
turnover25=100*len(exits25)/avg_hc
def group_turnover(g):
    e=exits25[exits25.nationality_group==g]
    hc=[len(df[(df.hire_date<=m)&(df.exit_date.isna()|(df.exit_date>m))&(df.nationality_group==g)]) for m in months if m.year==2025]
    return 100*len(e)/np.mean(hc)
# Early exit among hires with >=12m observation
obs=df[df.hire_date<=END-pd.Timedelta(days=365)].copy()
obs['early6']=obs.exited&(obs.tenure_m<6); obs['early12']=obs.exited&(obs.tenure_m<12)
early6,early12=100*obs.early6.mean(),100*obs.early12.mean()
# Turnover cost scenario: 50% of annual salary per exit (stated assumption)
cost25=float((exits25.salary_sar*12*0.5).sum())
kpis=dict(n_employees=int(len(df)),active=int(df.active.sum()),saudi_active=int(((df.nationality_group=='Saudi')&df.active).sum()),
 ratio_dec2025=float(snap.ratio_pct.iloc[-1]),ratio_jan2023=float(snap.ratio_pct.iloc[0]),
 turnover_2025_pct=float(turnover25),turnover_saudi_pct=float(group_turnover('Saudi')),
 turnover_nonsaudi_pct=float(group_turnover('Non-Saudi')),early6_pct=float(early6),early12_pct=float(early12),
 median_tenure_leavers=float(df[df.exited].tenure_m.median()),exits_2025=int(len(exits25)),
 turnover_cost_2025_sar=cost25,turnover_ci=[100*x for x in wilson(len(exits25),int(round(avg_hc)))])
print(kpis)

# Kaplan-Meier retention by hire cohort year
def km(sub,times=(3,6,12,24)):
    out={}
    for t in times:
        # KM product over event times <=t
        surv=1.0
        events=sorted(sub.loc[sub.exited&(sub.tenure_m<=t),'tenure_m'].unique())
        for e in events:
            at_risk=(sub.tenure_m>=e).sum(); d=((sub.tenure_m==e)&sub.exited).sum()
            if at_risk: surv*=1-d/at_risk
        out[str(t)]=float(100*surv)
    return out
cohorts={}
for y in [2022,2023,2024]:
    sub=df[df.hire_date.dt.year==y]
    if len(sub)>50: cohorts[str(y)]=dict(n=int(len(sub)),retention=km(sub))
dept_ret={}
for d,sub in df.groupby('department'):
    dept_ret[d]=dict(n=int(len(sub)),early12_pct=float(100*obs[obs.department==d].early12.mean()) if (obs.department==d).any() else None,
                     retention12=km(sub,(12,))['12'],turnover_share_exits=float(100*(exits25.department==d).mean()))
exit_reasons=(df[df.exited].exit_reason.value_counts(normalize=True)*100).round(1).to_dict()

# Statistics
lev,st=obs[obs.early12],obs[~obs.early12]
mw=stats.mannwhitneyu(lev.salary_vs_market_pct,st.salary_vs_market_pct,alternative='two-sided')
r_rb=1-2*mw.statistic/(len(lev)*len(st))
ct=pd.crosstab(obs.department,obs.early12); chi=stats.chi2_contingency(ct)
cramers=np.sqrt(chi[0]/(len(obs)*(min(ct.shape)-1)))
tests=dict(salary_leavers_median=float(lev.salary_vs_market_pct.median()),salary_stayers_median=float(st.salary_vs_market_pct.median()),
 mw_p=float(mw.pvalue),rank_biserial=float(r_rb),chi_dept_p=float(chi[1]),cramers_v=float(cramers),
 spearman_overtime_exit=float(stats.spearmanr(obs.overtime_hours_month,obs.early12).statistic),
 spearman_span_exit=float(stats.spearmanr(obs.manager_span,obs.early12).statistic),
 spearman_onboarding_exit=float(stats.spearmanr(obs.onboarding_score,obs.early12).statistic))

# Early-exit model: process features ONLY (no nationality, no gender)
num=['salary_vs_market_pct','manager_span','overtime_hours_month','training_hours_year','commute_km','onboarding_score']
X=pd.get_dummies(obs[num+['department','level','contract_type','city']],columns=['department','level','contract_type','city'],drop_first=True,dtype=float)
y=obs.early12.astype(int)
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.25,random_state=42,stratify=y)
model=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,class_weight='balanced'))
model.fit(Xtr,ytr); prob=model.predict_proba(Xte)[:,1]; pred=(prob>=.5).astype(int)
coef=model.named_steps['logisticregression'].coef_[0]
# odds ratio per +1 SD for numeric, per category vs baseline for dummies (scaled approx)
odds={c:float(np.exp(v)) for c,v in zip(X.columns,coef)}
top_odds=dict(sorted(odds.items(),key=lambda kv:-abs(np.log(kv[1])))[:10])
obs=obs.assign(risk=model.predict_proba(X)[:,1])
obs['band']=pd.cut(obs.risk,[0,.22,.42,1],labels=['Low','Medium','High'])
bands={}
for b,sub in obs.groupby('band',observed=True):
    bands[str(b)]=dict(n=int(len(sub)),early12_pct=float(100*sub.early12.mean()))
model_res=dict(auc=float(roc_auc_score(yte,prob)),accuracy=float(accuracy_score(yte,pred)),
 baseline=float(max(yte.mean(),1-yte.mean())),precision=float(precision_score(yte,pred,zero_division=0)),
 recall=float(recall_score(yte,pred)),odds_ratios=top_odds,bands=bands,
 excluded_features=['nationality_group','gender (not collected)'])

# Nitaqat scenarios (illustrative thresholds; real bands vary by activity/size via Developed Nitaqat formula)
act=df[df.active]; S0=int((act.nationality_group=='Saudi').sum()); T0=len(act); N0=T0-S0
# monthly exit rates from 2025 exits / avg headcount /12
def monthly_rate(g):
    hc=np.mean([len(df[(df.hire_date<=m)&(df.exit_date.isna()|(df.exit_date>m))&(df.nationality_group==g)]) for m in months if m.year==2025])
    return len(exits25[exits25.nationality_group==g])/hc/12
rs,rn=monthly_rate('Saudi'),monthly_rate('Non-Saudi')
def scenario(name,retention_gain,extra_saudi_hires,saudi_hire_share=.40):
    S,N=float(S0),float(N0); series=[]
    for m in range(1,13):
        es,en=S*rs*(1-retention_gain),N*rn*(1-retention_gain)
        S-=es; N-=en; total_exits=es+en
        S+=total_exits*saudi_hire_share+extra_saudi_hires
        N+=total_exits*(1-saudi_hire_share)
        series.append(dict(month=m,saudi=round(S),total=round(S+N),ratio_pct=100*S/(S+N)))
    return dict(name=name,series=series,final_ratio=series[-1]['ratio_pct'])
scenarios=[scenario('Current turnover, replacement hiring 40% Saudi',0,0),
 scenario('Improved retention (-30% exits), same hiring',.30,0),
 scenario('Improved retention + 20 extra Saudi hires/month',.30,20)]
thresholds={'Low Green (illustrative)':30,'Mid Green (illustrative)':35,'High Green (illustrative)':40,'Platinum (illustrative)':50}
def hires_needed(target_pct,S=S0,T=T0):
    t=target_pct/100
    return max(0,int(np.ceil((t*T-S)/(1-t)))) if t<1 else None
needed={k:hires_needed(v) for k,v in thresholds.items()}

results=dict(data_label='SIMULATED HR data - no real people or company',cleaning_log=log,kpis=kpis,
 cohorts=cohorts,department=dept_ret,exit_reasons_pct=exit_reasons,tests=tests,model=model_res,
 ratio_trend=snap.to_dict('records'),scenarios=scenarios,illustrative_thresholds=thresholds,
 saudi_hires_needed_now=needed,monthly_exit_rates=dict(saudi=float(rs),non_saudi=float(rn)),
 fairness='Nationality used only for Saudization ratio accounting; excluded from risk model. Gender not collected.')
(ROOT/'reports').mkdir(exist_ok=True); (ROOT/'reports/figures').mkdir(exist_ok=True)
(ROOT/'reports/results.json').write_text(json.dumps(results,indent=1))

# Figures (SVG)
fig,ax=plt.subplots(figsize=(7,4))
for y,c in cohorts.items():
    xs=[0,3,6,12,24]; ys=[100]+[c['retention'][str(t)] for t in (3,6,12,24)]
    ax.plot(xs,ys,marker='o',label=f'{y} cohort (n={c["n"]})')
ax.set_xlabel('Months since hire'); ax.set_ylabel('Retention % (Kaplan-Meier)'); ax.legend(facecolor='white'); ax.grid(alpha=.25)
fig.tight_layout(); fig.savefig(ROOT/'reports/figures/retention_curves.svg', metadata={"Date": None}); plt.close(fig)
fig,ax=plt.subplots(figsize=(7,4)); ds=sorted(dept_ret,key=lambda d:-dept_ret[d]['early12_pct'])
ax.barh(ds,[dept_ret[d]['early12_pct'] for d in ds],color=TEAL); ax.set_xlabel('Early exit <12m %')
fig.tight_layout(); fig.savefig(ROOT/'reports/figures/early_exit_by_department.svg', metadata={"Date": None}); plt.close(fig)
fig,ax=plt.subplots(figsize=(7,4))
ax.plot(range(len(snap)),snap.ratio_pct,color=BLUE,marker='o',ms=3,label='Actual (simulated history)')
for sc,col in zip(scenarios,[AMBER,TEAL,'#f472b6']):
    ax.plot(range(len(snap)-1,len(snap)+12),[snap.ratio_pct.iloc[-1]]+[s['ratio_pct'] for s in sc['series']],'--',color=col,label=sc['name'])
for lab,v in thresholds.items(): ax.axhline(v,color='#64748b',ls=':',lw=1); ax.text(0,v+.4,lab,fontsize=7,color='#475569')
ax.set_ylabel('Saudization ratio %'); ax.legend(facecolor='white',fontsize=7); ax.grid(alpha=.25)
fig.tight_layout(); fig.savefig(ROOT/'reports/figures/saudization_ratio_scenarios.svg', metadata={"Date": None}); plt.close(fig)
fig,ax=plt.subplots(figsize=(7,4)); items=sorted(top_odds.items(),key=lambda kv:kv[1])
ax.barh([k.replace('_',' ') for k,_ in items],[v for _,v in items],color=BLUE); ax.axvline(1,color=AMBER)
ax.set_xlabel('Odds ratio for early exit (<12m)'); fig.tight_layout(); fig.savefig(ROOT/'reports/figures/early_exit_odds_ratios.svg', metadata={"Date": None}); plt.close(fig)

# Dashboard injection
dash=ROOT/'dashboard/index.html'
if dash.exists():
    html=dash.read_text()
    html=re.sub(r'/\*DATA_START\*/.*?/\*DATA_END\*/','/*DATA_START*/\nconst DATA = '+json.dumps(results)+';\n/*DATA_END*/',html,flags=re.S)
    dash.write_text(html)
print(json.dumps({k:kpis[k] for k in ['turnover_2025_pct','early12_pct','ratio_dec2025']},indent=1))
print('Model AUC',round(model_res['auc'],3),'bands',bands)
print('Scenarios final ratios',[round(s['final_ratio'],1) for s in scenarios])
