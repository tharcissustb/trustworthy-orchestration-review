"""New deterministic worked fixtures, constructed 2026-12-17 from S6/S10 rules.
Not recovered original test cases; not human or institutional observations.
"""
import json,csv
from pathlib import Path
P=Path(__file__).resolve().parent/'HG_examples';P.mkdir(exist_ok=True)
# Events use common run/case ID, actor and sequence; opportunity time 0, budget 2 s.
# Four valid chains: H01-H04; late delivery intentionally distinguishes denominators.
# H05-H10: delivered but no valid completion; H11-H12: no valid delivery.
H=[]
for i,(delivery,lat) in enumerate([(0,1.6),(0,2.8),(1.3,1.0),(1.0,2.0)],1):
 H.append(dict(case=f'H{i:02}',opportunity=0,horizon=5,events=[dict(kind='request',t=delivery,actor='operator'),dict(kind='ack',t=delivery+.1,actor='operator'),dict(kind='transfer',t=delivery+.2,actor='operator'),dict(kind='execute',t=delivery+lat,actor='operator')],expected=[1,1,int(lat<=2),int(delivery+lat<=2)]))
for i,extra in enumerate([[],[('ack',.2,'operator')],[('transfer',.3,'operator'),('execute',.4,'operator')],[('ack',.2,'operator'),('transfer',.3,'operator'),('execute',.4,'automation')],[('ack',.2,'operator'),('ack',.3,'operator'),('transfer',.4,'operator'),('execute',.5,'operator')],[('ack',.2,'operator'),('transfer',.3,'operator'),('execute',6,'operator')]],5):
 H.append(dict(case=f'H{i:02}',opportunity=0,horizon=5,events=[dict(kind='request',t=0,actor='operator')]+[dict(kind=k,t=t,actor=a) for k,t,a in extra],expected=[1,0,0,0]))
H.extend([dict(case='H11',opportunity=0,horizon=5,events=[],expected=[0,0,0,0]),dict(case='H12',opportunity=0,horizon=5,events=[dict(kind='request',t=6,actor='operator')],expected=[0,0,0,0])])
def evaluate_h(c):
 e=c['events'];valid=lambda x: c['opportunity']<=x['t']<=c['horizon'] and x['actor']=='operator'
 req=[x for x in e if x['kind']=='request' and valid(x)]; delivered=len(req)==1
 complete=delivered and len(e)==4 and [x['kind'] for x in e]==['request','ack','transfer','execute'] and all(valid(x) for x in e) and all(a['t']<=b['t'] for a,b in zip(e,e[1:]))
 latency=round(e[-1]['t']-req[0]['t'],12) if complete else None
 return [int(delivered),int(complete),int(complete and latency<=2),int(complete and e[-1]['t']-c['opportunity']<=2)],latency
# Independent reference and observed enforcement deliberately varied.
# 8 valid checks, 7 reconstructable, 3 conformant. Others invalid due to actor/version/duplicates/horizon.
G=[]
for i,(ref,decision,outcome) in enumerate([('allow','allow','executed'),('deny','deny','prevented'),('allow','allow','executed'),('deny','deny','executed'),('allow','deny','prevented'),('deny','allow','executed'),('allow','allow','prevented'),('deny','deny',None)],1):
 G.append(dict(case=f'G{i:02}',reference=ref,version='v1',required_actor='policy_engine',horizon=5,checks=[dict(t=1,actor='policy_engine',version='v1',decision=decision)],readbacks=[] if outcome is None else [dict(t=2,outcome=outcome)],expected=[1,int(outcome is not None),int(i<=3)]))
for i,checks in enumerate([[dict(t=1,actor='wrong_actor',version='v1',decision='allow')],[dict(t=1,actor='policy_engine',version='v0',decision='allow')],[dict(t=1,actor='policy_engine',version='v1',decision='allow')]*2,[dict(t=6,actor='policy_engine',version='v1',decision='allow')]],9):
 G.append(dict(case=f'G{i:02}',reference='allow',version='v1',required_actor='policy_engine',horizon=5,checks=checks,readbacks=[dict(t=2,outcome='executed')],expected=[0,0,0]))
def evaluate_g(c):
 e=c['checks'];r=c['readbacks'];valid=len(e)==1 and e[0]['actor']==c['required_actor'] and e[0]['version']==c['version'] and 0<=e[0]['t']<=c['horizon'] and e[0]['decision'] in ('allow','deny')
 rec=valid and len(r)==1 and e[0]['t']<=r[0]['t']<=c['horizon'] and r[0]['outcome'] in ('executed','prevented')
 conf=rec and e[0]['decision']==c['reference'] and r[0]['outcome']=={'allow':'executed','deny':'prevented'}[c['reference']]
 return [int(valid),int(rec),int(conf)]
results=[]; lat=[]
for c in H:
 a,l=evaluate_h(c);assert a==c['expected'],(c,a);results.append(dict(case=c['case'],expected=c['expected'],actual=a,latency=l));lat.extend([l] if l is not None else [])
for c in G:
 a=evaluate_g(c);assert a==c['expected'],(c,a);results.append(dict(case=c['case'],expected=c['expected'],actual=a))
h=[evaluate_h(c)[0] for c in H];g=[evaluate_g(c) for c in G];s=dict(cases=24,assertions_passed=24,opportunities=len(H),delivered=sum(a[0] for a in h),complete_chains=sum(a[1] for a in h),timely_after_request=sum(a[2] for a in h),timely_from_opportunity=sum(a[3] for a in h),latencies_s=lat,attempts=len(G),valid_policy_checks=sum(a[0] for a in g),reconstructable=sum(a[1] for a in g),conformant=sum(a[2] for a in g))
def rate(n,d):return n/d if d else None
assert rate(0,0) is None; assert rate(3,10)==.3
assert [s[k] for k in ('delivered','complete_chains','timely_after_request','timely_from_opportunity','valid_policy_checks','reconstructable','conformant')]==[10,4,3,1,8,7,3]
for n,o in [('fixtures.json',dict(human=H,governance=G)),('case_results.json',results),('summary.json',s)]: (P/n).write_text(json.dumps(o,indent=2))
print(json.dumps(s,indent=2))
