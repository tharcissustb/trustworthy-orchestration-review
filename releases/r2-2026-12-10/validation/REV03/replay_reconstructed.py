"""Replay the archived reconstructed model's nominal policies, adding diagnostic contact flags without changing trajectories."""
import numpy as np, math, csv
from pathlib import Path
from simulate import POLICIES,write,mean
ROOT=Path(__file__).resolve().parent

def run(seed,mode):
 rng=np.random.default_rng(seed);dt=.1; ego=14.;lead=15.;gap=rng.uniform(20,24);fresh,fallback,gate=mode;last=0.;age=999;queue=[];rows=[];prev=0.;rest=[None,None]; ends=[110,230]
 for t in range(300):
  lead=9. if any(s<=t<s+18 for s in [70,190]) else min(15.,lead+.6*dt)
  noisy=gap+rng.normal(0,.05);lat=rng.gamma(2,.204/2);delay=max(1,math.ceil(lat/dt));outage=any(s<=t<s+50 for s in [60,180]);safe=ego+2
  candidate=.8 if noisy>safe and ego<16 else (-2.2 if noisy<safe-1 else 0.)
  if not outage:queue.append((t+delay,candidate,t))
  due=[q for q in queue if q[0]<=t]
  if due:latest=due[-1];last=latest[1];age=t-latest[2];queue=[q for q in queue if q[0]>t]
  else:age+=1
  stale=age>2;action=last;source='cloud'
  if fresh and stale:
   if fallback:action=-2.2 if noisy<safe else 0.;source='local_fallback'
   else:action=0.;source='freshness_hold'
  elif fallback and outage:action=-2.2 if noisy<safe else 0.;source='local_fallback'
  blocked=int(gate and action>0 and noisy<safe)
  if blocked:action=0.
  violation=int(action>0 and gap<safe);exposure=int(gap<safe);ego=max(0,ego+action*dt);raw=gap+(lead-ego)*dt;gap=max(0,raw);jerk=abs(action-prev)/dt;prev=action
  for i,end in enumerate(ends):
   if rest[i] is None and t>=end and (source=='local_fallback' or (source=='cloud' and not stale)):rest[i]=t
  rows.append((violation,int(source=='cloud' and stale),blocked,gap,ego,jerk,int(raw<=0),exposure))
 a=np.array(rows);return dict(seed=seed,violation_rate=a[:,0].mean(),stale_action_rate=a[:,1].mean(),blocked_rate=a[:,2].mean(),minimum_gap_m=a[:,3].min(),mean_speed_mps=a[:,4].mean(),mean_jerk_mps3=a[:,5].mean(),contact_run=int(a[:,6].any()),unsafe_gap_rate=a[:,7].mean(),contact_steps=int(a[:,6].sum()),recovery_s=mean([(r-e+1)*dt for r,e in zip(rest,ends) if r is not None]),nonrecovered=sum(r is None for r in rest))
if __name__=='__main__':
 rows=[dict(policy=p,**run(s,m)) for p,m in POLICIES.items() for s in range(1,101)];write(ROOT/'outputs/reconstructed_replay_seed.csv',rows)
 summ=[]
 for p in POLICIES:
  rr=[r for r in rows if r['policy']==p];summ.append(dict(policy=p,**{k:mean([r[k] for r in rr]) for k in rr[0] if k not in ['policy','seed']},contact_runs=sum(r['contact_run'] for r in rr)))
 write(ROOT/'outputs/reconstructed_replay_summary.csv',summ)
