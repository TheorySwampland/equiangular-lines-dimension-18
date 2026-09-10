"""Frame-operator interval localizers, independent of spectral enumeration.

For F=sum_i v_i v_i^T in R^d, tr F=N and tr F^2=N+N(N-1)/25,
Cauchy on the other d-1 eigenvalues proves Q(F)>=0 with
Q(X)=((d-1)tr(F^2)-N^2)I+2NX-dX^2.
Rooted vector sums give localizing matrices supported on <=7 lines.
"""
from pathlib import Path
import sys,json,pickle,time
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from math import comb
import numpy as np
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/'route-reset-2026-09-10';sys.path.insert(0,str(OLD))
from local_moment_probe import classes,matrix,edges,encode

@lru_cache(None)
def histograms():
 cs={m:classes(m) for m in range(1,8)};out=[];beg=time.monotonic()
 for m in range(1,4):
  f=m+(1<<(m-1))
  for aid,anchor in enumerate(cs[m]['reps']):
   for r in range(5):
    n=m+r
    allS=np.stack([matrix(n,mask) for mask in range(1<<len(edges(n)))])
    amasks=np.zeros(len(allS),dtype=np.int64)
    for k,(i,j) in enumerate(edges(m)):amasks|=(allS[:,i,j]<0).astype(np.int64)<<k
    valid=np.flatnonzero(amasks==anchor);S=allS[valid];H=S+5*np.eye(n,dtype=np.int64);batch=len(S)
    C=np.zeros((batch,n,f),dtype=np.int64)
    for i in range(m):C[:,i,i]=1
    for i in range(m,n):
     typ=np.zeros(batch,dtype=np.int64)
     for j in range(1,m):typ|=(S[:,j,i]<0).astype(np.int64)<<(j-1)
     C[np.arange(batch),i,m+typ]=1
    total={p:np.zeros((batch,f,f),dtype=np.int64) for p in range(1,4) if r<=p+1}
    # Inclusion-exclusion extracts paths using every one of the r free labels.
    for take in range(1<<r):
     idx=list(range(m))+[m+j for j in range(r) if (take>>j)&1];sgn=(-1)**(r-take.bit_count());HH=H[:,idx,:][:,:,idx];CC=C[:,idx,:]
     HP=HH.copy()
     for p in range(1,4):
      if p in total:total[p]+=sgn*(CC.swapaxes(-1,-2)@HP@CC)
      HP=HP@HH
    for p,M in total.items():
     hist=np.zeros((len(cs[n]['reps']),f,f),dtype=np.int64)
     np.add.at(hist,cs[n]['ids'][valid],M)
     out.append((m,aid,anchor,r,n,p,hist.tolist()))
    print('frame localizer',m,aid,r,'seconds',time.monotonic()-beg,flush=True)
 return out

def events(N=59,d=18):
 trace2=F(N)+F(N*(N-1),25);coefs=[(d-1)*trace2-N*N,F(2*N),F(-d)]
 for m,aid,anchor,r,n,p,hist in histograms():
  if r>N-m:continue
  f=m+(1<<(m-1));weight=F(comb(N-m,r),5**p*(1<<len(edges(n))))*coefs[p-1]
  for i in range(f):
   for j in range(i,f):
    w=weight/F((N-m)**(int(i>=m)+int(j>=m)))
    yield (m,aid),i,j,n,w,[h[i][j] for h in hist]

def coefficient_blocks(N=59,d=18):
 cs={m:classes(m) for m in range(1,8)};offs={};nv=0
 for m,c in cs.items():offs[m]=nv;nv+=len(c['reps'])
 blocks={(m,i):np.zeros((nv,m+(1<<(m-1)),m+(1<<(m-1)))) for m in range(1,4) for i in range(len(cs[m]['reps']))}
 for key,i,j,n,w,h in events(N,d):
  for c,v in enumerate(h):blocks[key][offs[n]+c,i,j]+=float(w*v)
 for key,B in blocks.items():
  for i in range(B.shape[-1]):
   for j in range(i+1,B.shape[-1]):B[:,j,i]=B[:,i,j]
 return blocks

def exact_check(path):
 from verify_local_moment_witness import psd_ldl
 js=json.loads(Path(path).read_text());vals={int(m):list(map(F,v)) for m,v in js['relative_densities'].items()};cs={m:classes(m) for m in range(1,4)}
 blocks={(m,i):[[F(0)]*(m+(1<<(m-1))) for _ in range(m+(1<<(m-1)))] for m in range(1,4) for i in range(len(cs[m]['reps']))}
 for key,i,j,n,w,h in events(js['N'],js['dimension']):blocks[key][i][j]+=w*sum(v*x for v,x in zip(h,vals[n]))
 result=[]
 for key,B in blocks.items():
  for i in range(len(B)):
   for j in range(i+1,len(B)):B[j][i]=B[i][j]
  ok,detail=psd_ldl(B);result.append({'key':key,'passes':ok,'detail':detail,'minimum_float_eigenvalue':float(np.linalg.eigvalsh(np.array(B,dtype=float))[0]),'matrix':[list(map(str,row)) for row in B]})
 return {'passes':all(v['passes'] for v in result),'blocks':result}
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('witness');p.add_argument('--out',default='frame-localizer-check.json');a=p.parse_args();t=time.monotonic()
 result=exact_check(a.witness);result['seconds']=time.monotonic()-t;Path(a.out).write_text(json.dumps(result,indent=2)+'\n')
 with open(HERE/'frame-cache.pkl','wb') as f:pickle.dump({'histograms':histograms(),'blocks':coefficient_blocks()},f)
 print({'passes':result['passes'],'seconds':result['seconds'],'eigenvalues':[r['minimum_float_eigenvalue'] for r in result['blocks']]})
