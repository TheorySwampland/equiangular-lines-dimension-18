"""A sixth-order symmetric traceless joint tensor block on <=3 lines.

No characteristic polynomial enumeration. Pair kernels are exact integers
before the final rational weights. This is not the full degree-six hierarchy.
"""
from pathlib import Path
import sys,json,pickle,time
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations,combinations
from math import comb
import numpy as np
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/'route-reset-2026-09-10';sys.path.insert(0,str(OLD))
from local_moment_probe import matrix,classes,edges
TYPES=[(6,),(5,1),(4,2),(4,1,1),(3,3),(3,2,1),(2,2,2)]
FEATURES=[(a,s,p) for a in range(1,4) for s in ([0] if a<3 else [1,-1]) for p in TYPES if len(p)<=a]

def make_atoms(S,inds,sig,part):
 n=len(S);event=np.ones(n,dtype=np.int64)
 if sig:
  i,j,k=inds;event=(S[:,i,j]*S[:,j,k]*S[:,k,i]==sig).astype(np.int64)
 odd=[i for i,m in enumerate(part) if m%2];assert len(odd) in (0,2);out={}
 for labels in permutations(inds,len(part)):
  atom=tuple(sorted(j for j,num in zip(labels,part) for _ in range(num)))
  weight=event if not odd else event*S[:,labels[odd[0]],labels[odd[1]]]
  out[atom]=out.get(atom,0)+weight
 return out

@lru_cache(None)
def pairsets(k,j):
 # All unordered collections of j disjoint index pairs.
 if j==0:return (((),tuple(range(k))),)
 out=[]
 # Easier choose paired indices and all perfect matchings on them.
 def match(xs):
  if not xs:yield ();return
  a=xs[0]
  for z in range(1,len(xs)):
   b=xs[z]
   for r in match(xs[1:z]+xs[z+1:]):yield ((a,b),)+r
 for pick in combinations(range(k),2*j):
  left=tuple(i for i in range(k) if i not in pick)
  for pairs in match(tuple(pick)):out.append((pairs,left))
 return tuple(out)

def traced(H,atoms,j):
 if j==0:return atoms
 out={}
 for atom,w in atoms.items():
  for pairs,left in pairsets(len(atom),j):
   v=w.copy()
   for a,b in pairs:v*=H[:,atom[a],atom[b]]
   key=tuple(atom[i] for i in left);out[key]=out.get(key,0)+v
 return out

def kernel_engine(H):
 n=len(H)
 @lru_cache(None)
 def permanent(A,B):
  if not A:return np.ones(n,dtype=np.int64)
  if B<A:return permanent(B,A)
  a=A[0];out=np.zeros(n,dtype=np.int64)
  for b in set(B):
   z=B.index(b);out+=B.count(b)*H[:,a,b]*permanent(A[1:],B[:z]+B[z+1:])
  return out
 def inner(A,B):
  out=np.zeros(n,dtype=np.int64)
  for a,aw in A.items():
   for b,bw in B.items():out+=aw*bw*permanent(a,b)
  return out
 return inner

@lru_cache(None)
def histograms(d=18):
 cs={m:classes(m) for m in range(1,7)};result=[];D=(d+8)*(d+6)*(d+4);coeff=[D,-2*(d+6)*(d+4),8*(d+4),-48];beg=time.monotonic()
 assert [len(pairsets(6,j)) for j in range(4)]==[1,15,45,15]
 for a in range(1,4):
  fa=[(i,s,p) for i,(k,s,p) in enumerate(FEATURES) if k==a]
  for b in range(a,4):
   fb=[(i,s,p) for i,(k,s,p) in enumerate(FEATURES) if k==b]
   for r in range(a+1):
    m=a+b-r;IA=tuple(range(a));IB=tuple(range(r))+tuple(range(a,m));S=np.stack([matrix(m,mask) for mask in range(1<<len(edges(m)))]);H=S+5*np.eye(m,dtype=np.int64);inner=kernel_engine(H)
    AA=[make_atoms(S,IA,s,p) for i,s,p in fa];BB=[make_atoms(S,IB,s,p) for i,s,p in fb]
    AT=[[traced(H,A,j) for j in range(4)] for A in AA];BT=[[traced(H,B,j) for j in range(4)] for B in BB]
    for fi,(i,sa,pa) in enumerate(fa):
     for fj,(j,sb,pb) in enumerate(fb):
      if j<i:continue
      values=sum(c*inner(AT[fi][k],BT[fj][k]) for k,c in enumerate(coeff))
      hist=[sum(map(int,values[cs[m]['ids']==z])) for z in range(len(cs[m]['reps']))];result.append((i,j,a,b,r,m,hist))
    print('sym6 overlap',a,b,r,'seconds',time.monotonic()-beg,flush=True)
 return result

def events(N=59,d=18):
 den=720*(d+8)*(d+6)*(d+4)*15625
 for i,j,a,b,r,m,h in histograms(d):
  yield i,j,m,F(comb(a,r)*comb(N-a,b-r),comb(N,b)*(1<<len(edges(m)))*den),h

def coefficient_block(N=59,d=18):
 cs={m:classes(m) for m in range(1,8)};offsets={};nv=0
 for m,c in cs.items():offsets[m]=nv;nv+=len(c['reps'])
 C=np.zeros((nv,len(FEATURES),len(FEATURES)))
 for i,j,m,w,h in events(N,d):
  for z,v in enumerate(h):C[offsets[m]+z,i,j]+=float(w*v)
 for i in range(len(FEATURES)):
  for j in range(i+1,len(FEATURES)):C[:,j,i]=C[:,i,j]
 return C

def exact_check(path):
 from verify_local_moment_witness import psd_ldl
 js=json.loads(Path(path).read_text());values={int(m):list(map(F,v)) for m,v in js['relative_densities'].items()};n=len(FEATURES);K=[[F(0)]*n for _ in range(n)]
 for i,j,m,w,h in events(js['N'],js['dimension']):K[i][j]+=w*sum(v*x for v,x in zip(h,values[m]))
 for i in range(n):
  for j in range(i+1,n):K[j][i]=K[i][j]
 ok,detail=psd_ldl(K)
 return {'passes':ok,'detail':detail,'matrix':[list(map(str,row)) for row in K],'features':FEATURES,'minimum_float_eigenvalue':float(np.linalg.eigvalsh(np.array(K,dtype=float))[0])}
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('witness');p.add_argument('--out',default='symmetric6-check.json');a=p.parse_args();t=time.monotonic()
 result=exact_check(a.witness);result['seconds']=time.monotonic()-t;Path(a.out).write_text(json.dumps(result,indent=2)+'\n')
 with open(HERE/'sym6-cache.pkl','wb') as f:pickle.dump({'histograms':histograms(18),'coefficient_block':coefficient_block()},f)
 print({k:v for k,v in result.items() if k not in ['matrix','features']})
