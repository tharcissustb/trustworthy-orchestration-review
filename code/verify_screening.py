"""Reproduce sample membership and provisional categories; not a miss-rate estimator."""
from pathlib import Path
import csv,collections,random
R=Path(__file__).resolve().parents[1]
def read(p):
 with (R/p).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
f=read('data/deduplicated_records.csv');g=collections.defaultdict(list)
for r in f:g[r['structured_filter_recommendation']].append(r)
assert {k:len(v) for k,v in g.items()}=={'Exclude':12281,'Uncertain':1559,'Advance':757}
rng=random.Random(20261209);sel=[]
for k,n in [('Exclude',300),('Uncertain',200)]:
 group=sorted(g[k],key=lambda x:int(x['candidate_id']));sel.extend((k,r,len(group),n) for r in rng.sample(group,n))
rng.shuffle(sel);a=read('protocol/screening_audit.csv');assert len(a)==500
for i,((k,r,N,n),s) in enumerate(zip(sel,a),1):assert (s['audit_id'],s['candidate_id'],s['stratum'],int(s['population']),int(s['sample_size']))==(f'A{i:03}',r['candidate_id'],k,N,n)
assert collections.Counter(x['provisional_group'] for x in a)=={'Potential inclusion':16,'Candidate exclusion':56,'Unresolved':428};assert {x['audit_id'] for x in a if x['provisional_group']=='Potential inclusion'}=={x['audit_id'] for x in read('protocol/screening_followup.csv')}
print('PASS: 500 reproduced sample identities; 16 potential inclusions, 56 candidate exclusions, 428 unresolved. No validated miss rate.')
