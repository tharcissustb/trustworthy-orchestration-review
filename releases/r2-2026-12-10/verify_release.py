from pathlib import Path
import csv, json, hashlib, collections as C, subprocess, tempfile, argparse, sys
R=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--baseline',type=Path);args=p.parse_args()
def read(n):
 with (R/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
for line in (R/'SHA256SUMS.txt').read_text().splitlines():
 h,n=line.split('  ',1);assert sha(R/n)==h,n
m=json.loads((R/'release_manifest.json').read_text());c=m['counts'];assert c['assessed']==c['full_text_excluded']+c['eligible_database_reports']==524;assert c['eligible_database_reports']==c['cross_route_rediscoveries']+c['new_database_inclusions'];assert c['included']==c['complementary_inclusions']+c['new_database_inclusions']==120
x=read('citation_crosswalk.csv');assert len(x)==len({r['manuscript_citation_key'] for r in x})==len({r['doi'] for r in x})==120
s=read('screening/provisional_reconciliation.csv');assert len(s)==len({r['Audit ID'] for r in s})==500;assert all(not r['Author final eligibility'].strip() for r in s);print('Screening status:',C.Counter(r['Priority group (not final eligibility)'] for r in s));print('Strata:',C.Counter(r['Stratum (internal)'] for r in s))
a=read('reliability/paired_codes.csv');assert len(a)==128 and sum(r['coder1']==r['coder2'] for r in a)==74
b=read('reliability/candidate_codes.csv');assert len(b)==len({(r['blind_id'],r['mechanism']) for r in b})==256;assert sum(r['archived_code']==r['AI_candidate_code'] for r in b)==168;assert sum((int(r['archived_code'])>0)==(int(r['AI_candidate_code'])>0) for r in b)==184
for scope,mec,scenario,support,evaluated in [('full120','All','archived',250,126),('full120','All','AI_candidate_substitution',290,134)]:
 row=next(r for r in read('reliability/candidate_sensitivity.csv') if (r['scope'],r['mechanism'],r['scenario'])==(scope,mec,scenario));assert int(row['support'])==support and int(row['evaluated'])==evaluated
subprocess.run([sys.executable,'verify.py'],cwd=R/'validation/REV03',check=True)
if args.baseline:
 baseline=args.baseline.resolve();assert sha(baseline)==m['baseline_workbook_sha256'],'Wrong baseline workbook version'
 with tempfile.TemporaryDirectory() as tmp:
  q=Path(tmp);subprocess.run([sys.executable,str(R/'reliability/analyze.py'),str(baseline),str(q/'reliability')],check=True)
  for n in ['reliability.csv','paired_codes.csv','maturity_sensitivity.csv','cooccurrence.csv','confusion_matrices.csv']:
   assert sha(q/'reliability'/n)==sha(R/'reliability'/n),n
  subprocess.run([sys.executable,str(R/'screening/sample.py'),str(baseline),str(q/'screening')],check=True)
  with (q/'screening/sample_key.csv').open(newline='') as f: fresh=list(csv.DictReader(f))
  archived=read('screening/sample_ids.csv');fields=['audit_id','candidate_id','stratum','population','sample_size','inclusion_probability','doi'];assert [{k:r[k] for k in fields} for r in fresh]==archived
 print('PASS: original reliability and random-sample selection reproduced against the exact baseline.')
print('PASS: staged companion integrity and aggregate checks. Not an independent assessment of study-level eligibility or coding.')
