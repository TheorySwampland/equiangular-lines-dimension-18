"""Search explicit norm-one odd integral combinations in local Seidel Grams.

An exhibited combination is an exact obstruction to extension beyond
floor(3*(d-1)/2) lines. The finite coefficient search is not a completeness
claim for all odd integral combinations.
"""
from pathlib import Path
import sys,json,time,itertools,hashlib
from fractions import Fraction as F
import numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'route-reset-2026-09-10'))
from local_moment_probe import classes,matrix
from verify_local_moment_witness import psd_ldl

def run(radius=2):
 start=time.monotonic();results=[];total=0;counts={}
 for m in range(3,8):
  c=classes(m)
  vectors=np.array([v for v in itertools.product(range(-radius,radius+1),repeat=m) if sum(v)%2 and next((x for x in v if x),0)>0],dtype=np.int64)
  for idx,mask in enumerate(c['reps']):
   H=matrix(m,mask)+5*np.eye(m,dtype=np.int64)
   if not psd_ldl([[F(int(x)) for x in r] for r in H])[0]:continue
   q=np.einsum('ni,ij,nj->n',vectors,H,vectors,optimize=True);total+=len(vectors)
   v=vectors[q==1]
   if len(v):
    v=sorted(v.tolist(),key=lambda z:(sum(abs(x) for x in z),z))[0]
    assert sum(v)%2 and int(np.array(v)@H@np.array(v))==1
    results.append({'points':m,'class_index':idx,'mask':mask,'coefficients':v,'gram':H.tolist(),'unit_pairings':(H@np.array(v)).tolist()})
  counts[m]=sum(r['points']==m for r in results)
 out={'exact_obstructions':results,'coefficient_radius':radius,'tested_quadratic_forms':total,'counts_by_points':counts,'complete_search_all_integer_combinations':False,'seconds':time.monotonic()-start}
 (P/'odd-unit-obstructions.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));return out
if __name__=='__main__':run()
