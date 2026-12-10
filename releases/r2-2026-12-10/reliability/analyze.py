import csv, sys, zipfile, xml.etree.ElementTree as ET, re, hashlib, random, math, collections, pathlib
N={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
def read_sheet(z,i):
 s=[''.join(t.text or '' for t in x.findall('.//m:t',N)) for x in ET.fromstring(z.read('xl/sharedStrings.xml'))]
 out={}
 for r in ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml')).findall('.//m:row',N):
  d={}
  for c in r.findall('m:c',N):
   v=c.find('m:v',N); t=c.get('t'); k=re.match('[A-Z]+',c.get('r')).group()
   if v is not None: d[k]=s[int(v.text)] if t=='s' else v.text
   elif t=='inlineStr': d[k]=''.join(x.text or '' for x in c.findall('.//m:t',N))
  if d: out[int(r.get('r'))]=d
 return out

def run(source, out):
 out=pathlib.Path(out); out.mkdir(exist_ok=True,parents=True)
 z=zipfile.ZipFile(source); reg=read_sheet(z,10); ev=read_sheet(z,12); rel=read_sheet(z,14); cb=read_sheet(z,11)
 P=[f'P{i}' for i in range(1,9)]; meta={r['B']:r for r in reg.values() if r.get('A','').startswith('S') and r.get('B') and r['A'][1:].isdigit()}; base={r['A']:[int(r[c]) for c in 'MNOPQRST'] for r in ev.values() if r.get('A') in meta}; assert len(base)==len(meta)==120
 dis={(r['B'],r['D']):r for n,r in rel.items() if n>=65 and r.get('D') in P and r.get('F') in '0123' and r.get('G') in '0123'}; keys=sorted({k for k,p in dis}); assert len(dis)==54 and len(keys)==16
 def write(name, rows):
  with (out/name).open('w',newline='',encoding='utf-8') as f:
   w=csv.writer(f);w.writerows(rows)
 matrix=[]; a={k:list(v) for k,v in base.items()}; b={k:list(v) for k,v in base.items()}
 adj=collections.Counter(); detail=[]
 for k in keys:
  for i,p in enumerate(P):
   r=dis.get((k,p)); c=base[k][i]; x,y=(int(r['F']),int(r['G'])) if r else (c,c)
   if r:
    assert c==int(r['O']) and x!=y; adj['Coder 1' if c==x else 'Coder 2' if c==y else 'Neither']+=1
    detail.append([k,p,x,y,c,r.get('H'),r.get('I'),r.get('J'),r.get('L'),r.get('N'),r.get('R')])
   a[k][i]=x;b[k][i]=y;matrix.append([k,p,x,y,c,'Recorded disagreement' if r else 'Inferred agreement from final map',next((n for n,v in rel.items() if v is r),'') if r else ''])
 write('paired_codes.csv',[['bib_key','mechanism','coder1','coder2','consensus','provenance','sheet13_row']]+matrix)
 write('adjudication.csv',[['bib_key','mechanism','coder1','coder2','consensus','coder1_location','coder2_location','coder2_justification','coder1_rationale','coder2_note','decision_date']]+detail)
 write('adjudication_summary.csv',[['outcome','count']]+list(adj.items()))
 def stats(pairs, binary=False):
  if binary:pairs=[(int(x>0),int(y>0)) for x,y in pairs]
  n=len(pairs); ca=collections.Counter(x for x,y in pairs);cc=collections.Counter(y for x,y in pairs); obs=sum(abs(x-y) for x,y in pairs)/n; exp=sum(abs(x-y)*nx*ny for x,nx in ca.items() for y,ny in cc.items())/n**2
  return sum(x==y for x,y in pairs)/n,1-obs/exp if exp else None
 rng=random.Random(20261207); boots=[[rng.choice(keys) for _ in keys] for _ in range(5000)]
 def pairs(ks,ps):return [(a[k][i],b[k][i]) for k in ks for i in ps]
 def ci(vals):
  v=sorted(x for x in vals if x is not None);return (v[int(.025*(len(v)-1))],v[int(.975*(len(v)-1))],len(v)) if v else (None,None,0)
 results=[]; conf=[]
 for label,ps in [('All',range(8))]+[(p,[i]) for i,p in enumerate(P)]:
  q=pairs(keys,ps); exact,kap=stats(q); be,bk=stats(q,True); bs=[stats(pairs(ks,ps)) for ks in boots]; bb=[stats(pairs(ks,ps),True) for ks in boots]; results.append([label,len(q),exact,kap,*ci([x[1] for x in bs]),be,bk,*ci([x[1] for x in bb])]); counts=collections.Counter(q)
  for x in range(4):
   for y in range(4):conf.append([label,x,y,counts[x,y]])
 write('reliability.csv',[['mechanism','n','exact','weighted_kappa','weighted_lo','weighted_hi','valid_bootstrap','binary_exact','binary_kappa','binary_lo','binary_hi','valid_binary_bootstrap']]+results)
 write('confusion_matrices.csv',[['mechanism','coder1','coder2','count']]+conf)
 print('pooled',results[0], 'adjudication',adj)
 rows=[]; combos=[]
 for label,d in [('coder1_substitution',a),('coder2_substitution',b),('consensus',base)]:
  for scope,ks in [('sample',keys),('full',list(base))]:
   for p,ps in [('All',range(8))]+[(p,[i]) for i,p in enumerate(P)]:
    c=collections.Counter(d[k][i] for k in ks for i in ps); n=sum(c[i] for i in [1,2,3]);rows.append([label,scope,p,*[c[i] for i in range(4)],n,c[3]/n if n else None])
  for ids in [(1,6),(2,6),(4,7),(5,0,6)]:combos.append([label,'+'.join(P[i] for i in ids),sum(all(v[i]>0 for i in ids) for v in d.values())])
 write('maturity_sensitivity.csv',[['scenario','scope','mechanism','absent','proposed','implemented','evaluated','nonzero','evaluated_fraction']]+rows);write('cooccurrence.csv',[['scenario','combination','support']]+combos)
 # proportional allocation by largest remainder; separate new sample, not the original 16
 strata=collections.defaultdict(list)
 for k in sorted(set(base)-set(keys)):
  r=meta[k]; route='Complementary' if 'citation' in r['M'].lower() else 'Database'; typ='Secondary' if any(t in r['K'].lower() for t in ['review','conceptual','framework','standard','guidance']) else 'Empirical';strata[(route,typ)].append(k)
 alloc={s:32*len(v)//104 for s,v in strata.items()};rem=32-sum(alloc.values())
 for s in sorted(strata,key=lambda s:(-(32*len(strata[s])%104),s))[:rem]:alloc[s]+=1
 for s in sorted(strata):
  if alloc[s]==0:
   donor=max((t for t in strata if alloc[t]>1),key=lambda t:(alloc[t],t));alloc[donor]-=1;alloc[s]=1
 rng=random.Random(20261207); selection=[]
 for s in sorted(strata):
  v=strata[s]; print(s,len(v),alloc[s]); selection.extend((k,*s,len(v),alloc[s]) for k in rng.sample(v,alloc[s]))
 rng.shuffle(selection); blind=[]; mapping=[]
 for i,(k,route,typ,N,n) in enumerate(selection,1):
  bid=f'B{i:02}';r=meta[k];mapping.append([bid,k,route,typ,N,n,n/N]); blind.append([bid,r['D'],r.get('C',''),r.get('E',''),r.get('H',''),r.get('I',''),r.get('K','')])
 write('PRIVATE_sample_key.csv',[['blind_id','bib_key','route','evidence_group','stratum_N','stratum_n','inclusion_probability']]+mapping)
 write('blind_studies.csv',[['blind_id','title','authors','year','doi','url','reported_design_to_verify']]+blind)
 write('frozen_mechanism_rules.csv',[['mechanism','name','scale','decision_rule','required_evidence','missing_rule']]+[[cb[i].get(c,'') for c in 'ABCDEF'] for i in range(18,26)])
 write('source_manifest.csv',[['source','sha256'],[pathlib.Path(source).name,hashlib.sha256(pathlib.Path(source).read_bytes()).hexdigest()]])
if __name__=='__main__':
 if len(sys.argv)>2:run(sys.argv[1],sys.argv[2])
