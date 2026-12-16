"""Verify analytical counts, source identities, and workbook consistency."""
from pathlib import Path
import csv,collections
from openpyxl import load_workbook
R=Path(__file__).resolve().parents[1]
def read(p):
 with (R/p).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
m=read('data/study_map.csv'); r=read('data/analytical_counts.csv'); d=read('protocol/sensitivity_changes.csv'); e={'Experiment','Simulation','Case study','Field deployment','Dataset/benchmark'}
assert len(m)==len({x['study_id'] for x in m})==120
fields=[k[9:] for k in m[0] if k.startswith('archived_')]
changes={(x['study_id'],k,x['archived_'+k],x['scenario_'+k]) for x in m for k in fields if x['archived_'+k]!=x['scenario_'+k]}
assert changes=={(x['study_id'],x['field'],x['archived'],x['conditional']) for x in d} and len(changes)==58 and len({x[0] for x in changes})==25
n=0
for row in r:
 for version,col in [('archived','archived_count'),('scenario','sensitivity_count')]:
  sub=[x for x in m if row['scope']=='All' or x[version+'_type'] in e]; k=row['indicator']; s=row['score_or_presence']; v=len(sub) if k=='N' else sum(int(x[version+'_'+k])>0 if s=='positive' else x[version+'_'+k]==s for x in sub); assert v==int(row[col]),(row,version,v); n+=1
assert n==328
for row in read('data/mechanism_combinations.csv'):
 k=row['combination'].split('+'); a,b=[sum(all(int(x[v+'_'+p])>0 for p in k) for x in m) for v in ('archived','scenario')];assert (a,b)==(int(row['archived']),int(row['conditional']))
w=load_workbook(R/'outputs/TRUSTWORTHY_ORCHESTRATION_REVIEW_EVIDENCE_WORKBOOK.xlsx',read_only=True,data_only=True)
rows=list(w['Study_Map'].values);assert tuple(m[0])==rows[0];assert len(rows)==121
for a,b in zip(m,rows[1:]):assert tuple(a.values())==tuple(str(x) if x is not None else '' for x in b)
q=list(w['12_QUALITY_APPRAISAL'].values)[4:124];assert len(q)==120;assert all(sum(x[2:8])==x[8] and x[9]==('High' if x[8]>=9 else 'Moderate' if x[8]>=6 else 'Low') for x in q);assert collections.Counter(x[9] for x in q)=={'High':115,'Moderate':3,'Low':2}
inc=list(w['09_INCLUDED_STUDIES'].values)[4:124];ev=list(w['11_EVIDENCE_MAP'].values)[4:124];assert len(inc)==len(ev)==120; assert {x[1] for x in inc}=={x[0] for x in ev}=={x[0] for x in q};by={x[0]:x for x in ev}
for x,y in zip(inc,m):
 assert x[0]==y['study_id'];assert x[10]==y['archived_type'];z=by[x[1]];assert tuple(str(v) for v in z[3:20])==tuple(y['archived_'+k] for k in fields if k!='type')
assert len(read('data/raw_search_occurrences.csv'))==20930;dedup=read('data/deduplicated_records.csv');assert len(dedup)==len({x['candidate_id'] for x in dedup})==14597
assert len(read('references/source_register.csv'))==142;assert len(read('references/citation_crosswalk.csv'))==120;assert collections.Counter(x['document'] for x in read('references/citation_evidence.csv'))=={'manuscript.tex':302,'supplement.tex':47}
assert not any(c.data_type=='e' for s in w for row in s.iter_rows() for c in row)
print('PASS: 120 study records; 328 distribution and 8 combination checks; 58 conditional changes; 115/3/2 appraisal bands; retrieval-frame and source counts; workbook/CSV agreement.')
