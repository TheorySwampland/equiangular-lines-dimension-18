"""Exhaustive eight-point switching classes and bounded odd-unit tests.
The coefficient-box search is not a complete CVP solver. All obstructions
are explicit integer norm-one combinations. Exact LDL decides local PSD.
"""
from pathlib import Path
import sys,json,time,itertools,hashlib
from fractions import Fraction as F
import numpy as np
from scipy.optimize import linprog
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'route-reset-2026-09-10'))
from local_moment_probe import matrix,encode,classes
from verify_local_moment_witness import psd_ldl

def run(radius=2):
 st=time.monotonic();orb=json.loads((P/'orbits8.json').read_text());old=classes(7)
 stored=json.loads((P/'orbits7.json').read_text());assert stored['representatives']==old['reps'] and stored['orbit_sizes']==old['sizes']
 vec=[]
 for c in itertools.product(range(-radius,radius+1),repeat=8):
  if sum(c)%2 and next((v for v in c if v),0)>0:vec.append(c)
 V=np.array(vec,dtype=np.int64);rows=[];checked=0
 for idx,mask in enumerate(orb['representatives']):
  S=matrix(8,mask);G=S+5*np.eye(8,dtype=np.int64);counts=[0]*54
  for j in range(8):
   sub=np.delete(np.delete(S,j,axis=0),j,axis=1);counts[int(old['ids'][encode(sub)])]+=1
  ok,det=psd_ldl([[F(int(v)) for v in r] for r in G])
  r={'index':idx,'mask':mask,'seven_subsets':counts,'locally_psd':ok}
  if ok and not counts[39]:
   sq=np.einsum('ni,ij,nj->n',V,G,V,optimize=True);checked+=len(V)
   hits=np.flatnonzero(sq==1)
   if len(hits):
    c=V[hits[0]];r['new_odd_unit']=list(map(int,c));assert sum(c)%2 and int(c@G@c)==1
  r['admissible_for_current_test']=bool(ok and not counts[39] and 'new_odd_unit' not in r)
  rows.append(r)
 witnesses=json.loads((P.parent/'hybrid-2026-09-11'/'count-witnesses.json').read_text())
 tests={}
 for name,y in witnesses['counts'].items():
  allowed=[r for r in rows if r['admissible_for_current_test']];A=np.array([r['seven_subsets'] for r in allowed],dtype=float).T
  b=8*np.array(y[30:84],dtype=float)/sum(y[30:84])
  lp=linprog(np.zeros(len(allowed)),A_eq=A,b_eq=b,bounds=(0,None),method='highs')
  test={'numeric_success':bool(lp.success),'numeric_status':int(lp.status),'message':lp.message}
  if lp.success:
   supp=np.flatnonzero(lp.x>1e-10);test['support']=[allowed[j]['index'] for j in supp];test['weights']=lp.x[supp].tolist();test['max_equality_error']=float(max(abs(A@lp.x-b)))
  tests[name]=test
 result={'scope':'Full eight-point orbit/PSD coverage; bounded norm-one coefficient search; marginal LP is numerical until rationalized','order':8,'class_count':len(rows),'psd_count':sum(r['locally_psd'] for r in rows),'inherited_unit_forbidden':sum(r['locally_psd'] and r['seven_subsets'][39]>0 for r in rows),'new_unit_forbidden_count':sum('new_odd_unit' in r for r in rows),'admissible_count':sum(r['admissible_for_current_test'] for r in rows),'coefficient_radius':radius,'coefficient_vectors_per_matrix':len(V),'tested_quadratic_forms':checked,'witness_extensions':tests,'rows':rows,'seconds':time.monotonic()-st}
 (P/'hypermetric-probe.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2));return result
if __name__=='__main__':run()
