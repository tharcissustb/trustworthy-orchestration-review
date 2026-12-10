import csv,sys,zipfile,xml.etree.ElementTree as E,random,collections,hashlib,pathlib,json
p=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2]); out.mkdir(exist_ok=True,parents=True)
z=zipfile.ZipFile(p); ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'; s=[''.join(x.itertext()) for x in E.fromstring(z.read('xl/sharedStrings.xml'))] if 'xl/sharedStrings.xml' in z.namelist() else []
def rows(i):
 rr=[]
 for r in E.fromstring(z.read(f'xl/worksheets/sheet{i}.xml')).find(ns+'sheetData'):
  rr.append({c.attrib['r'].rstrip('0123456789'): (s[int(c.findtext(ns+'v'))] if c.attrib.get('t')=='s' else ''.join(c.find(ns+'is').itertext()) if c.find(ns+'is') is not None else c.findtext(ns+'v')) for c in r})
 return [{v:r.get(k) for k,v in rr[3].items() if v} for r in rr[4:] if r.get('A')]
a=rows(6); groups=collections.defaultdict(list)
for r in a: groups[r['structured_filter_recommendation']].append(r)
print({k:len(v) for k,v in groups.items()}); assert len(a)==14597 and len({r['candidate_id'] for r in a})==14597
assert len(groups['Exclude'])==12281 and len(groups['Uncertain'])==1559
rng=random.Random(20261209); selected=[]
for k,n in [('Exclude',300),('Uncertain',200)]:
 g=sorted(groups[k],key=lambda r:int(r['candidate_id'])); selected.extend((k,r,len(g),n) for r in rng.sample(g,n))
rng.shuffle(selected)
fields=['audit_id','candidate_id','stratum','population','sample_size','inclusion_probability','original_reason','title','authors','publication_year','publication_date','publication_title','doi','url','content_type','abstract']
data=[]
for i,(k,r,N,n) in enumerate(selected,1):
 d={f:r.get(f) for f in fields}; d.update(audit_id=f'A{i:03}',stratum=k,population=N,sample_size=n,inclusion_probability=n/N,original_reason=r['structured_filter_reason']); data.append(d)
with (out/'sample_key.csv').open('w') as f:
 w=csv.DictWriter(f,fields); w.writeheader(); w.writerows(data)
with (out/'criteria.csv').open('w') as f:
 c=rows(7); w=csv.DictWriter(f,list(c[0]));w.writeheader();w.writerows(c)
meta={'source':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'seed':20261209,'counts':{k:len(v) for k,v in groups.items()},'sample_missing_abstract':dict(collections.Counter(d['stratum'] for d in data if not (d['abstract'] or '').strip())),'sample_missing_doi':dict(collections.Counter(d['stratum'] for d in data if not (d['doi'] or '').strip()))}; (out/'manifest.json').write_text(json.dumps(meta,indent=2));print(meta)
