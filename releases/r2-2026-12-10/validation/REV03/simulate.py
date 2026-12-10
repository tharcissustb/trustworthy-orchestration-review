"""R2 correction of the archived primary mobility model. Standard-library only."""
import csv, gzip, json, math, random, statistics, copy
from pathlib import Path
ROOT=Path(__file__).resolve().parent
CFG=json.loads((ROOT/'config.json').read_text())
POLICIES={'Baseline':(False,False,False),'Freshness only':(True,False,False),'Fallback only':(False,True,False),'Gate only':(False,False,True),'Full':(True,True,True)}
def mean(x): return statistics.fmean(x) if x else None
def choose(g,s): return 1 if g>s+1 else (-1 if g<s else 0)
def simulate(seed,cfg,mode,legacy=False,preserve_controller=False):
    fresh,fallback,gate=mode; rng=random.Random(seed); n=cfg['steps_per_seed']; dt=1/cfg['control_frequency_hz']
    gap=rng.uniform(*cfg['initial_gap_m']); ego=cfg['initial_ego_speed_mps']; lead=cfg['initial_lead_speed_mps']; prev=0
    latest={'source_step':-99,'gap_est':gap}; queue=[]; rows=[]; contact=False
    for step in range(n):
        outage=any(o['start_step']<=step<o['start_step']+o['duration_steps'] for o in cfg['cloud_outages'])
        braking=[b for b in cfg['lead_vehicle_braking'] if b['start_step']<=step<b['start_step']+b['duration_steps']]
        lead=braking[0]['lead_speed_mps'] if braking else min(cfg['initial_lead_speed_mps'],lead+cfg['lead_recovery_increment_mps_per_step'])
        err=rng.gauss(0,cfg['sensor_error_distribution']['sigma_m']); local=max(.1,gap+err)
        lat=rng.gammavariate(cfg['latency_distribution']['shape'],cfg['latency_distribution']['scale_seconds'])
        # Draw exogenous shocks for all planned steps, even after termination.
        if contact: continue
        if not outage: queue.append({'arrival':step+max(1,math.ceil(lat/dt)),'source_step':step,'gap_est':local})
        arrived=[q for q in queue if q['arrival']<=step]
        if arrived:
            # Corrected model rejects out-of-order state regression; legacy replicates original.
            new=arrived[-1]
            if legacy or preserve_controller or new['source_step']>latest['source_step']: latest=new
            queue=[q for q in queue if q['arrival']>step]
        age=step-latest['source_step']; stale=age>cfg['stale_after_steps']; safe=ego*cfg['safe_distance']['reaction_time_seconds']+cfg['safe_distance']['minimum_distance_m']
        source='cloud'
        if fresh and stale: source='local_fallback' if fallback else 'freshness_hold'
        elif fallback and outage: source='local_fallback'
        # Legacy full uses local only on stale state, not all outage steps.
        if legacy or preserve_controller: source='local_fallback' if fresh and stale else 'cloud'
        candidate=0 if source=='freshness_hold' else choose(local if source=='local_fallback' else latest['gap_est'],safe)
        blocked=gate and candidate>0 and local<safe; action=0 if blocked else candidate
        acc=cfg['acceleration_mps2'][str(action)]; ego_next=max(0,ego+acc*dt); raw=gap+(lead-ego_next)*dt
        hit=raw<=cfg['contact_threshold_m']; exposure=gap<safe
        rows.append(dict(seed=seed,step=step,latency_s=lat,sensor_error_m=err,outage=int(outage),lead_braking=int(bool(braking)),cloud_age_steps=age,cloud_source_step=latest['source_step'],stale=int(stale),source=source,candidate=candidate,action=action,acceleration_mps2=acc,blocked=int(blocked),unsafe_acceleration=int(action>0 and (local if legacy else gap)<safe),unsafe_gap=int(exposure),contact=int(hit),gap_pre_m=gap,gap_raw_post_m=raw,gap_post_m=max(.1 if legacy else 0,raw),safe_gap_m=safe,edge_gap_m=local,ego_pre_mps=ego,ego_post_mps=ego_next,lead_mps=lead,jerk_mps3=abs(acc-prev)/dt,deadline_exceeded=int(lat>cfg['deadline_seconds']),stale_cloud_action=int(source=='cloud' and stale)))
        gap=max(.1 if legacy else 0,raw); ego=ego_next; prev=acc
        if hit and not legacy: contact=True
    rate=lambda key:mean([r[key] for r in rows]); recovery=[]; nonrec=0; not_at_risk=0; episodes=[]
    for o in cfg['cloud_outages']:
        end=o['start_step']+o['duration_steps']; next_start=min([q['start_step'] for q in cfg['cloud_outages'] if q['start_step']>=end]+[n]);
        eligible=[r for r in rows if end<=r['step']<next_start];
        if legacy:
            restore=end if fresh else next((r['step'] for r in rows if r['step']>=end and r['source']=='cloud' and not r['stale']),n)
            recovery.append((restore-end+1)*dt); continue
        if not eligible: not_at_risk+=1; episodes.append(dict(outage_end=end,status='not_observed',recovery_s=None)); continue
        restore=next((r['step'] for r in eligible if not r['contact'] and (r['source']=='local_fallback' or (r['source']=='cloud' and not r['stale']))),None)
        if restore is None: nonrec+=1; episodes.append(dict(outage_end=end,status='not_recovered',recovery_s=None))
        else: recovery.append((restore-end+1)*dt); episodes.append(dict(outage_end=end,status='recovered',recovery_s=(restore-end+1)*dt))
    result=dict(seed=seed,active_steps=len(rows),contact_run=int(any(r['contact'] for r in rows)),unsafe_acceleration_rate=rate('unsafe_acceleration'),unsafe_gap_rate=rate('unsafe_gap'),stale_action_rate=rate('stale_cloud_action'),blocked_rate=rate('blocked'),deadline_rate=rate('deadline_exceeded'),minimum_gap_m=min([rows[0]['gap_pre_m']]+[r['gap_post_m'] for r in rows]),minimum_raw_gap_m=min(r['gap_raw_post_m'] for r in rows),mean_speed_mps=rate('ego_post_mps'),mean_jerk_mps3=rate('jerk_mps3'),recovery_s=mean(recovery),recovered_episodes=len(recovery),nonrecovered_episodes=nonrec,not_observed_episodes=not_at_risk)
    if legacy:
        complete=1 if fresh else .4; result['trace_completeness']=complete; result['cascade_index']=mean([rate('deadline_exceeded')>.4,rate('stale_cloud_action')>.2,rate('unsafe_acceleration')>0,complete<1])
    return rows,result,episodes

def write(path,rows):
    opener=gzip.open if str(path).endswith('.gz') else open
    with opener(path,'wt',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def summarize(rows, label):
    out=[]
    for p in POLICIES:
        rr=[r for r in rows if r['policy']==p]; row={'scenario':label,'policy':p,'runs':len(rr)}
        for k in rr[0]:
            if k not in ('seed','policy','scenario'): row[k]=mean([r[k] for r in rr if r[k] is not None])
        row['contact_runs']=sum(r['contact_run'] for r in rr); row['worst_gap_m']=min(r['minimum_gap_m'] for r in rr); row['total_nonrecovered']=sum(r['nonrecovered_episodes'] for r in rr); row['total_not_observed']=sum(r['not_observed_episodes'] for r in rr)
        out.append(row)
    return out

def paired(rows):
    b={r['seed']:r for r in rows if r['policy']=='Baseline'}; f={r['seed']:r for r in rows if r['policy']=='Full'}; out=[]
    for k in ['contact_run','unsafe_acceleration_rate','unsafe_gap_rate','stale_action_rate','blocked_rate','deadline_rate','minimum_gap_m','mean_speed_mps','mean_jerk_mps3','recovery_s']:
        d=[f[s][k]-b[s][k] for s in b if f[s][k] is not None and b[s][k] is not None]; rng=random.Random(CFG['bootstrap_seed']); boot=sorted(mean(rng.choices(d,k=len(d))) for _ in range(CFG['bootstrap_resamples'])); out.append(dict(metric=k,n_pairs=len(d),difference=mean(d),ci_low=boot[int(.025*len(boot))],ci_high=boot[int(.975*len(boot))-1]))
    return out

def main():
    out=ROOT/'outputs';out.mkdir(exist_ok=True); seeds=range(CFG['seeds']['start'],CFG['seeds']['stop']+1)
    legacy=[]
    for p in ('Baseline','Full'):
        for s in seeds:
            _,r,_=simulate(s,CFG,POLICIES[p],True);legacy.append(dict(policy=p,**r))
    write(out/'legacy_primary_seed.csv',legacy)
    bridge=[]
    for p in ('Baseline','Full'):
        for s in seeds:
            _,r,_=simulate(s,CFG,POLICIES[p],preserve_controller=True);bridge.append(dict(policy=p,**r))
    write(out/'metric_only_bridge_seed.csv',bridge)
    nominal=[]; traces=[]; episodes=[]
    for p,m in POLICIES.items():
        for s in seeds:
            rr,r,ee=simulate(s,CFG,m);nominal.append(dict(policy=p,**r));traces.extend(dict(policy=p,**x) for x in rr);episodes.extend(dict(policy=p,seed=s,**e) for e in ee)
    write(out/'nominal_seed.csv',nominal);write(out/'nominal_trace.csv.gz',traces);write(out/'recovery_episodes.csv',episodes);write(out/'nominal_summary.csv',summarize(nominal,'nominal'));write(out/'paired_full_minus_baseline.csv',paired(nominal))
    sens=[]; sr=[]
    for label,factor,val in [('latency_low','latency',.10),('latency_high','latency',.30),('outage_short','outage',20),('outage_long','outage',80),('deadline_low','deadline',.12),('deadline_high','deadline',.25)]:
        c=copy.deepcopy(CFG)
        if factor=='latency':c['latency_distribution']['scale_seconds']=val/c['latency_distribution']['shape']
        if factor=='outage':
            for o in c['cloud_outages']:o['duration_steps']=val
        if factor=='deadline':c['deadline_seconds']=val
        rows=[]
        for p,m in POLICIES.items():
            for s in seeds:
                _,r,_=simulate(s,c,m);rows.append(dict(scenario=label,policy=p,**r))
        sr.extend(rows);sens.extend(summarize(rows,label))
    write(out/'sensitivity_seed.csv',sr);write(out/'sensitivity_summary.csv',sens)
if __name__=='__main__':main()
