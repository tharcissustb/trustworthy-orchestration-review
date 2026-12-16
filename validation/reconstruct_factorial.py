"""Expanded factorial experiment reconstructed from the archived canonical model and the documented design; not the original execution archive."""
import copy,csv,json,statistics,math,sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root/'mobility'))
from simulate import CFG,simulate
P=dict(zip(['None','F','L','G','FL','FG','LG','FLG'],[(0,0,0),(1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,0,1),(0,1,1),(1,1,1)]))
settings=['nominal','latency low','latency high','outage short','outage long','compound','deadline low','deadline high']; out=root/'expanded_factorial';out.mkdir(exist_ok=True)
rows=[]; summaries=[]; configs={}; episodes=[]
for name in settings:
 c=copy.deepcopy(CFG)
 if name in ('latency low','latency high','compound'):c['latency_distribution']['scale_seconds']=(.1 if name=='latency low' else .3)/2
 if name in ('outage short','outage long','compound'):
  for o in c['cloud_outages']:o['duration_steps']=20 if name=='outage short' else 80
 if name=='compound':
  c['sensor_error_distribution']['sigma_m']=.5
  for b in c['lead_vehicle_braking']:b['lead_speed_mps']=7
 if name in ('deadline low','deadline high'):c['deadline_seconds']=.12 if name=='deadline low' else .25
 configs[name]=c
 for p,mode in P.items():
  subset=[]
  for seed in range(1,101):
   tr,r,ep=simulate(seed,c,mode);r=dict(scenario=name,policy=p,**r,deficit_m_s=.1*sum(max(0,t['safe_gap_m']-t['gap_pre_m']) for t in tr),planned_adverse_fraction=(sum(bool(t['unsafe_gap'] or t['contact']) for t in tr)+(300-len(tr) if r['contact_run'] else 0))/300);subset.append(r);rows.append(r);episodes.extend(dict(scenario=name,policy=p,seed=seed,**e) for e in ep)
  s=dict(scenario=name,policy=p,contact_runs=sum(r['contact_run'] for r in subset),gate_interventions=sum(round(r['blocked_rate']*r['active_steps']) for r in subset),worst_gap_m=min(r['minimum_gap_m'] for r in subset))
  for k in subset[0]:
   if k not in ('scenario','policy','seed'):
    v=[r[k] for r in subset if r[k] is not None];s[k]=statistics.fmean(v) if v else None
  summaries.append(s)
 print(name,flush=True)
def save(n,r):
 with (out/n).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
save('seed_results.csv',rows);save('summary.csv',summaries);save('recovery_episodes.csv',episodes);(out/'scenario_configurations.json').write_text(json.dumps(configs,indent=2))
lookup={(r['scenario'],r['policy'],r['seed']):r for r in rows}; legacy=dict(zip(['Baseline','Freshness only','Fallback only','Gate only','Full'],['None','F','L','G','FLG']));ncheck=bad=0
for fn in ['nominal_seed.csv','sensitivity_seed.csv']:
 for old in csv.DictReader((root/'mobility'/'outputs'/fn).open()):
  r=lookup[old.get('scenario','nominal').replace('_',' '),legacy[old['policy']],int(old['seed'])]
  for k,v in old.items():
   if k in ('scenario','policy','seed'):continue
   ncheck+=1;a=r[k];bad+=not ((a is None and v=='') or (a is not None and v!='' and math.isclose(a,float(v),rel_tol=1e-12,abs_tol=1e-12)))
expected='0/16.71 2/43.41 0/21.07 0/16.71 0/23.77 2/43.39 0/21.04 0/23.77;0/17.20 0/49.95 0/21.48 0/17.20 0/24.20 0/49.89 0/21.47 0/24.20;0/16.85 23/38.92 0/21.82 0/16.86 0/23.18 23/39.04 0/21.71 0/23.18;0/24.05 1/26.37 0/22.60 0/23.46 0/23.55 1/26.37 0/22.34 0/23.55;0/15.74 3/53.14 0/21.17 0/15.74 0/23.66 3/53.16 0/21.16 0/23.66;0/18.52 100/25.74 0/25.46 0/18.41 0/21.61 100/25.82 0/25.15 0/21.38'.split(';');expected+= [expected[0]]*2
checks=[]
for s,e in zip(summaries,' '.join(expected).split()):
 a=f"{s['contact_runs']}/{100*s['unsafe_gap_rate']:.2f}";checks.append(dict(scenario=s['scenario'],policy=s['policy'],expected=e,reconstructed=a,match=a==e))
save('published_table_comparison.csv',checks)
nd=dm=0
for r in rows:
 if r['scenario'].startswith('deadline'):
  a=lookup['nominal',r['policy'],r['seed']]
  for k,v in r.items():
   if k not in ('scenario','policy','seed','deadline_rate'):nd+=1;dm+=v!=a[k]
contrasts=[]
for name in settings[:6]:
 for metric in ('planned_adverse_fraction','unsafe_gap_rate'):
  for sub in [(0,),(1,),(2,),(0,1),(0,2),(1,2),(0,1,2)]:
   d=np.array([sum(math.prod(2*P[p][j]-1 for j in sub)*lookup[name,p,s][metric] for p in P)/4 for s in range(1,101)]);rng=np.random.default_rng(20261211);lo,hi=np.percentile(d[rng.integers(0,100,(5000,100))].mean(axis=1),[2.5,97.5]);contrasts.append(dict(scenario=name,metric=metric,factors=''.join('FLG'[j] for j in sub),mean=float(d.mean()),ci_low=float(lo),ci_high=float(hi)))
save('factorial_contrasts.csv',contrasts)
d=np.array([lookup['compound','FLG',s]['unsafe_gap_rate']-lookup['compound','FL',s]['unsafe_gap_rate'] for s in range(1,101)]);rng=np.random.default_rng(20261211);ci=np.percentile(d[rng.integers(0,100,(5000,100))].mean(axis=1),[2.5,97.5]);report=dict(runs=len(rows),behavioral_runs=4800,diagnostic_runs=1600,historical_fields_checked=ncheck,historical_mismatches=bad,published_pairs_checked=len(checks),published_pairs_matched=sum(x['match'] for x in checks),diagnostic_fields_checked=nd,diagnostic_mismatches=dm,compound_full_minus_FL_pp=[100*d.mean(),100*ci[0],100*ci[1]])
(out/'verification.json').write_text(json.dumps(report,indent=2));print(report)

assert len(rows)==6400 and ncheck==52500 and bad==0 and len(checks)==64 and all(x["match"] for x in checks) and nd==25600 and dm==0, report
