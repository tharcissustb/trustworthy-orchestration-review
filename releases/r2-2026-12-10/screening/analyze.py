"""Analyze final adjudicated audit CSV. Requires scipy. No missing outcomes accepted."""
import csv,sys
from scipy.stats import hypergeom
from collections import Counter
key=list(csv.DictReader(open(sys.argv[1],encoding='utf-8-sig'))); final=list(csv.DictReader(open(sys.argv[2],encoding='utf-8-sig')))
assert len(key)==500 and len(final)==500
m={r['audit_id']:r['final_outcome'] for r in final}; assert len(m)==500 and set(m)=={r['audit_id'] for r in key}
assert set(m.values())<= {'Eligible_new','Eligible_existing','Ineligible','Unresolved'}
def bounds(N,n,k,alpha):
 # exact equal-tailed inversion of finite-population hypergeometric tests
 lo=next(K for K in range(N+1) if hypergeom.sf(k-1,N,K,n)>=alpha/2)
 hi=next(K for K in range(N,-1,-1) if hypergeom.cdf(k,N,K,n)>=alpha/2)
 return lo,hi
L=U=lo_total=hi_total=0
for s in ['Exclude','Uncertain']:
 rows=[r for r in key if r['stratum']==s]; n=len(rows); N=int(rows[0]['population']); c=Counter(m[r['audit_id']] for r in rows); k=c['Eligible_new']+c['Eligible_existing']; u=c['Unresolved']; lo=bounds(N,n,k,.05)[0]; hi=bounds(N,n,k+u,.05)[1]; print(s,dict(c), 'observed-to-possible fraction',k/n,(k+u)/n,'95% conservative interval',lo/N,hi/N); L+=N*k/n; U+=N*(k+u)/n; lo_total+=bounds(N,n,k,.025)[0]; hi_total+=bounds(N,n,k+u,.025)[1]
print('Weighted observed-to-possible fraction', L/13840,U/13840,'estimated count range',L,U,'simultaneous conservative 95% interval',lo_total/13840,hi_total/13840)
