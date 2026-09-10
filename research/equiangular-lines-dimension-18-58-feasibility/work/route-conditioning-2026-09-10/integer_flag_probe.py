"""Bounded MILP probe for integral global small-pattern counts.

Not a proof unless the returned integers pass the separate exact checks. No
numerical infeasibility status is a certificate. This bounded pilot checks
integer equalities only; semidefinite cuts have not yet been integrated.
"""
from pathlib import Path
import json,sys,time
from fractions import Fraction as F
from math import comb,lcm,gcd
from functools import reduce
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
import scipy.linalg as la
import condition_exact as exact
import condition_probe as probe
HERE=Path(__file__).resolve().parent

def count_model(T=18214):
 cs,ids,rows=exact.equations(T,localize=True);n=len(ids)
 scale=np.zeros(n);srat=[None]*n
 for m,c in cs.items():
  for i,size in enumerate(c['sizes']):srat[ids[m,i]]=F(1<<((m-1)*(m-2)//2),comb(59,m)*size)
 ints=[]
 for row in rows:
  new=[a*b for a,b in zip(row[:-1],srat)]+[-row[-1]];d=lcm(*(x.denominator for x in new));rr=[int(x*d) for x in new];g=reduce(gcd,rr);rr=[x//g for x in rr] if g else rr
  if any(rr):ints.append(rr)
 return cs,ids,srat,ints

def run(source,out='integer-flag-result.json',seconds=30,radius=10000):
 js=json.loads(Path(source).read_text());T=js['triangle_count'];cs,ids,sc,rows=count_model(T);n=len(ids);xold=np.array([float(F(v)) for m in range(1,8) for v in js['relative_densities'][str(m)]]);scale=np.array(sc,dtype=float);yold=xold/scale
 A=np.array([r[:-1] for r in rows],dtype=float);b=-np.array([r[-1] for r in rows],dtype=float);norm=np.maximum(1.,np.max(abs(A),axis=1));A/=norm[:,None];b/=norm
 # independent rows for MILP numerical stability, but final checker uses all.
 _,R,piv=la.qr(A.T,mode='economic',pivoting=True);rank=int(np.linalg.matrix_rank(A));ind=piv[:rank];A=A[ind];b=b[ind]
 lo=np.maximum(0,np.floor(yold-radius));hi=np.ceil(yold+radius)
 # global fixed totals and impossible Gram patterns are explicitly bounded.
 for m,c in cs.items():
  for j,size in enumerate(c['sizes']):hi[ids[m,j]]=min(hi[ids[m,j]],comb(59,m))
 start=time.monotonic()
 # Closest integral point in a scaled L-infinity count neighborhood.
 cc=np.r_[np.zeros(n),1.];deviation=np.maximum(1.,np.sqrt(yold))
 E=np.column_stack([A,np.zeros(len(A))]);upper=np.column_stack([np.eye(n),-deviation]);lower=np.column_stack([-np.eye(n),-deviation])
 result=milp(cc,integrality=np.r_[np.ones(n),0],bounds=Bounds(np.r_[lo,0],np.r_[hi,np.inf]),constraints=[LinearConstraint(E,b,b),LinearConstraint(np.vstack([upper,lower]),-np.inf,np.r_[yold,-yold])],options={'time_limit':seconds,'mip_rel_gap':.05,'presolve':True})
 answer={'status':int(result.status),'message':str(result.message),'seconds':time.monotonic()-start,'triangle_count':T,'max_abs_coefficient':max(abs(v) for r in rows for v in r[:-1]),'equation_count':len(rows),'equation_rank':rank,'count_radius':radius,'proof_status':'numerical MILP probe only'}
 if result.x is not None:
  y=[int(round(v)) for v in result.x[:-1]];res=[sum(a*v for a,v in zip(row[:-1],y))+row[-1] for row in rows];answer['exact_equation_residuals']=res;answer['equations_exact']=not any(res);answer['counts']=y;answer['x']=[str(c*v) for c,v in zip(sc,y)];answer['relative_densities']={str(m):[str(sc[ids[m,i]]*y[ids[m,i]]) for i in range(len(c['reps']))] for m,c in cs.items()};answer['class_representatives']={str(m):c['reps'] for m,c in cs.items()};answer.update({k:js[k] for k in ['N','dimension','max_points','harmonic_degree','localize','mixed_tensor4','symmetric_tensor6','scope']})
 Path(out).write_text(json.dumps(answer,indent=2)+'\n');print({k:v for k,v in answer.items() if k not in ['counts','x','relative_densities','class_representatives','exact_equation_residuals']});return answer
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('witness');p.add_argument('--seconds',type=float,default=30);p.add_argument('--radius',type=int,default=10000);p.add_argument('--out',default='integer-flag-result.json');a=p.parse_args();run(a.witness,a.out,a.seconds,a.radius)
