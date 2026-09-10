"""All scalar (T-fixed)*pattern equations supported on at most seven points.

The only new size-four degree of freedom is computed in three redundant
four-point orbit equations. Their construction is independent of optimization.
"""
from pathlib import Path
import sys,json,time
from fractions import Fraction as F
from math import comb
from functools import lru_cache
import numpy as np
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/'route-reset-2026-09-10';sys.path.insert(0,str(OLD))
from local_moment_probe import classes,edges,matrix

@lru_cache(None)
def coefficients(N=59):
 cs={m:classes(m) for m in range(1,8)};offsets={};nv=0
 for m,c in cs.items():offsets[m]=nv;nv+=len(c['reps'])
 mean=[[F(0)]*nv for _ in range(3)];joint=[[F(0)]*nv for _ in range(3)]
 for c in range(3):mean[c][offsets[4]+c]=F(cs[4]['sizes'][c],1<<len(edges(4)))
 for r in range(4):
  m=7-r;B=tuple(range(r))+tuple(range(3,m));S=np.stack([matrix(m,mask) for mask in range(1<<len(edges(m)))]);sgn=S[:,0,1]*S[:,1,2]*S[:,2,0];masks=np.zeros(len(S),dtype=np.int64)
  for k,(i,j) in enumerate(edges(4)):
   masks|=(S[:,B[i],B[j]]*S[:,B[0],B[i]]*S[:,B[0],B[j]]<0).astype(np.int64)<<k
  bclasses=cs[4]['ids'][masks]
  weight=F(comb(3,r)*comb(N-3,4-r),comb(N,4)*(1<<len(edges(m))))
  for c in range(3):
   counts=np.bincount(cs[m]['ids'][(sgn==1)&(bclasses==c)],minlength=len(cs[m]['reps']))
   for j,num in enumerate(counts):joint[c][offsets[m]+j]+=weight*int(num)
 return mean,joint

def equations(T,N=59):
 mean,joint=coefficients(N);z=F(T,comb(N,3))
 return [[a-z*b for a,b in zip(J,M)] for J,M in zip(joint,mean)]

def check(path):
 js=json.loads(Path(path).read_text());T=js['triangle_count'];x=[F(v) for m in range(1,8) for v in js['relative_densities'][str(m)]];res=[sum(c*v for c,v in zip(row,x)) for row in equations(T,js['N'])]
 return {'triangle_count':T,'covariance_triangle_four_point_orbit':[str(v) for v in res],'passed':all(v==0 for v in res)}
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('witness');a=p.parse_args();print(json.dumps(check(a.witness),indent=2))
