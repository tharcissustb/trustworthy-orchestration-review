"""Reproduce the historical reconstruction and restricted substitutions, not new independent coding."""
from pathlib import Path
import csv,collections,random,json,math,sys
R=Path(__file__).resolve().parents[1];P=R/'protocol'
def read(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
base={x['study_id']:[int(x['archived_P'+str(i)]) for i in range(1,9)] for x in read(R/'data/study_map.csv')}
a={k:v[:] for k,v in base.items()};b={k:v[:] for k,v in base.items()};c={k:v[:] for k,v in base.items()};rows=read(P/'paired_mechanism_codes.csv');assert len(rows)==128
ks=sorted({r['study_id'] for r in rows},key=lambda s:next(r['bib_key'] for r in rows if r['study_id']==s));assert len(ks)==16
for r in rows:
 i=int(r['mechanism'][1:])-1;k=r['study_id'];a[k][i]=int(r['coder1']);b[k][i]=int(r['coder2']);assert int(r['consensus'])==base[k][i]
assert sum(r['provenance']=='Recorded disagreement' for r in rows)==54
assert sum(r['provenance']=='Inferred equal pair from final map' for r in rows)==74
adj=collections.Counter('Coder 1' if r['consensus']==r['coder1'] else 'Coder 2' if r['consensus']==r['coder2'] else 'Neither' for r in rows if r['coder1']!=r['coder2']);assert adj=={'Coder 1':3,'Coder 2':47,'Neither':4}
def stats(p,binary=False):
 if binary:p=[(int(x>0),int(y>0)) for x,y in p]
 n=len(p);ca=collections.Counter(x for x,y in p);cb=collections.Counter(y for x,y in p);obs=sum(abs(x-y) for x,y in p)/n;exp=sum(abs(x-y)*nx*ny for x,nx in ca.items() for y,ny in cb.items())/n**2
 return sum(x==y for x,y in p)/n,1-obs/exp if exp else None
rng=random.Random(20261207);boots=[[rng.choice(ks) for _ in ks] for _ in range(5000)]
def pairs(k,p):return [(a[x][i],b[x][i]) for x in k for i in p]
def ci(v):
 v=sorted(x for x in v if x is not None);return [v[int(.025*(len(v)-1))],v[int(.975*(len(v)-1))],len(v)] if v else [None,None,0]
result={}
for label,ps in [('All',range(8))]+[(f'P{i+1}',[i]) for i in range(8)]:
 p=pairs(ks,ps);exact,k=stats(p);be,bk=stats(p,True);co=collections.Counter(p);result[label]={'n':len(p),'exact':exact,'weighted_kappa':k,'weighted_interval':ci([stats(pairs(z,ps))[1] for z in boots]),'binary_exact':be,'binary_kappa':bk,'binary_interval':ci([stats(pairs(z,ps),True)[1] for z in boots]),'confusion_matrix':[[co[x,y] for y in range(4)] for x in range(4)]}
q=result['All'];assert math.isclose(q['weighted_kappa'],.3932371221,abs_tol=1e-9) and math.isclose(q['binary_kappa'],.480598529,abs_tol=1e-9) and q['exact']==74/128 and q['binary_exact']==96/128
cand=read(P/'candidate_mechanism_codes.csv');assert len(cand)==256
for r in cand:
 k=r['study_id'];i=int(r['mechanism'][1:])-1;assert base[k][i]==int(r['archived_code']);c[k][i]=int(r['candidate_code'])
assert sum(r['archived_code']==r['candidate_code'] for r in cand)==168 and sum((r['archived_code']!='0')==(r['candidate_code']!='0') for r in cand)==184
sub={};com=[]
for label,mat in [('consensus',base),('coder1_substitution',a),('coder2_substitution',b),('32_study_candidate',c)]:
 sub[label]={}
 for mech,indices in [('All',range(8))]+[(f'P{i+1}',[i]) for i in range(8)]:
  count=collections.Counter(x[i] for x in mat.values() for i in indices);sub[label][mech]={'absent':count[0],'proposed':count[1],'implemented':count[2],'evaluated':count[3],'positive':sum(count[i] for i in [1,2,3])}
 for indices in [(1,6),(2,6),(4,7),(5,0,6)]:com.append([label,'+'.join(f'P{i+1}' for i in indices),sum(all(v[i]>0 for i in indices) for v in mat.values())])
assert [(sub[x]['All']['evaluated'],sub[x]['All']['positive']) for x in sub]==[(126,250),(136,265),(126,257),(134,290)]
report={'mechanism_reliability':result,'adjudication':dict(adj),'restricted_substitutions':sub,'candidate_matches':168,'candidate_binary_matches':184,'scope':'Conditional historical reconstruction; 74 equal pairs inferred, no new independent human coding.'}
if '--write' in sys.argv:
 (P/'reliability_results.json').write_text(json.dumps(report,indent=2)+'\n')
 with (P/'mechanism_cooccurrence.csv').open('w',newline='') as f:w=csv.writer(f);w.writerow(['scenario','combination','support']);w.writerows(com)
else:
 assert json.loads((P/'reliability_results.json').read_text())==report
 assert list(csv.reader((P/'mechanism_cooccurrence.csv').open()))[1:]==[[str(x) for x in r] for r in com]
print('PASS: 128 conditional historical pairs, 54 disagreements, 74 inferred pairs, 256 candidate judgments, published reliability and restricted substitutions.')
