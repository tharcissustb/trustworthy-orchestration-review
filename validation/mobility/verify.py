"""Check nominal artifacts against trace-level definitions and historical means."""
import csv,gzip,math,collections
from pathlib import Path
from simulate import CFG,POLICIES,simulate,mean
R=Path(__file__).resolve().parent/'outputs'
def read(n):
 op=gzip.open if n.endswith('.gz') else open
 with op(R/n,'rt',newline='') as f:return list(csv.DictReader(f))
def close(a,b):assert math.isclose(float(a),float(b),rel_tol=1e-10,abs_tol=1e-12),(a,b)
s=read('nominal_seed.csv'); t=read('nominal_trace.csv.gz'); e=read('recovery_episodes.csv');g=collections.defaultdict(list)
assert len(s)==500 and len(e)==1000
for r in t:g[r['policy'],r['seed']].append(r)
assert len(g)==500
for q in s:
 rr=g[q['policy'],q['seed']];assert len(rr)==int(q['active_steps']);assert [int(r['step']) for r in rr]==list(range(len(rr)))
 last=-1000
 for r in rr:
  gap=float(r['gap_pre_m']);safe=float(r['safe_gap_m']);raw=float(r['gap_raw_post_m']);action=int(r['action']);edge=float(r['edge_gap_m']);age=int(r['cloud_source_step']);assert age>=last;last=age
  assert int(r['unsafe_gap'])==int(gap<safe);assert int(r['unsafe_acceleration'])==int(action>0 and gap<safe);assert int(r['contact'])==int(raw<=0);assert int(r['blocked'])==int(POLICIES[q['policy']][2] and int(r['candidate'])>0 and edge<safe)
  close(r['gap_post_m'],max(0,raw))
 assert sum(int(r['contact']) for r in rr)==int(q['contact_run']);assert len(rr)==300 or int(rr[-1]['contact'])==1
 for k,j in [('unsafe_gap_rate','unsafe_gap'),('unsafe_acceleration_rate','unsafe_acceleration'),('blocked_rate','blocked'),('stale_action_rate','stale_cloud_action')]:close(q[k],mean([int(r[j]) for r in rr]))
 close(q['minimum_gap_m'],min([float(rr[0]['gap_pre_m'])]+[float(r['gap_post_m']) for r in rr]))
 ee=[x for x in e if x['policy']==q['policy'] and x['seed']==q['seed']];assert len(ee)==2
 for x in ee:
  end=int(x['outage_end']);next_start=min([o['start_step'] for o in CFG['cloud_outages'] if o['start_step']>=end]+[300]);eligible=[r for r in rr if end<=int(r['step'])<next_start];restore=next((r for r in eligible if int(r['contact'])==0 and (r['source']=='local_fallback' or (r['source']=='cloud' and int(r['stale'])==0))),None)
  assert x['status']==('not_observed' if not eligible else 'not_recovered' if restore is None else 'recovered')
  if restore:close(x['recovery_s'],(int(restore['step'])-end+1)/10)
 # independent shock pairing on overlapping steps
 bb=g['Baseline',q['seed']]
 for a,b in zip(rr,bb):close(a['latency_s'],b['latency_s']);close(a['sensor_error_m'],b['sensor_error_m'])
legacy=read('legacy_primary_seed.csv')
keys=['unsafe_acceleration_rate','deadline_rate','stale_action_rate','blocked_rate','cascade_index','recovery_s','trace_completeness']
for p,expected in [('Baseline',[.0053,.5054333333333334,.589,0,.8375,.3415,.4]),('Full',[0,.5054333333333334,0,2/30000,.25,.1,1])]:
 for k,v in zip(keys,expected):close(mean([float(x[k]) for x in legacy if x['policy']==p]),v)
assert len(read('sensitivity_seed.csv'))==3000
# Deadline parameter is diagnostic only: identical behavior except deadline count.
ss=read('sensitivity_seed.csv');a={(x['policy'],x['seed']):x for x in ss if x['scenario']=='deadline_low'}
for x in ss:
 if x['scenario']=='deadline_high':
  for k in x:
   if k not in ('scenario','deadline_rate'):assert x[k]==a[x['policy'],x['seed']][k]
print(f'PASS: {len(t)} active nominal steps, 500 seed records, 1000 recovery episodes, 3000 sensitivity runs; historical primary-comparison means reproduced (legacy Table IX; distinct from revised Table VII).')

replay=read('reconstructed_replay_summary.csv')
expected=[(.0033333333333333,.5883333333333334,0,1.4062597979996183,12.928842666666654,.4320666666666666,.3315,0), (0,0,0,0,12.08288133333332,3.4562666666666666,.3315,0),(.0162333333333333,.2628666666666666,0,8.191562365402712,12.506121333333315,.9429333333333334,.3315,0),(.0001666666666666,.5883333333333334,.0033,1.4062597979996183,12.92840533333332,.4347999999999999,.3315,0),(0,0,0,7.500022365402672,11.875515333333317,2.297066666666667,.1,0)]
for row,vals in zip(replay,expected):
 for k,v in zip(['violation_rate','stale_action_rate','blocked_rate','minimum_gap_m','mean_speed_mps','mean_jerk_mps3','recovery_s','nonrecovered'],vals):close(row[k],v)
assert int(replay[1]['contact_runs'])==100
print('PASS: all 40 historical ablation means reproduced (legacy Table X; distinct from revised Table VIII); freshness-only contact in 100/100 legacy runs.')
