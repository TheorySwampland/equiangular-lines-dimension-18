"""All slot-pattern fourth-order traceless tensors on <=3 projective lines.

Includes non-fully-symmetric components omitted by the previous Harm_4 probe.
All six pair contractions of these invariant features are symmetric matrices.
The exact O(d)-equivariant projection is I-C*(CC*)^+C, splitting traceless
symmetric rank-two contraction images from their scalar traces.
"""
from pathlib import Path
import sys,json,time,pickle
from fractions import Fraction as F
from itertools import combinations,permutations
from math import comb,lcm
from functools import lru_cache
import numpy as np
import sympy as sp
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/'route-reset-2026-09-10';sys.path.insert(0,str(OLD))
from local_moment_probe import classes,edges,matrix
PAIRS=list(combinations(range(4),2));REST=[tuple(i for i in range(4) if i not in p) for p in PAIRS]
WORDS4=[(0,0,0,0)]
WORDS31=[tuple(1 if j==i else 0 for j in range(4)) for i in range(4)]
WORDS22=[(0,0,1,1),(0,1,0,1),(0,1,1,0)]
WORDS211=[]
for p in PAIRS:
 w=[None]*4;w[p[0]]=w[p[1]]=0;remaining=[j for j in range(4) if w[j] is None];w[remaining[0]]=1;w[remaining[1]]=2;WORDS211.append(tuple(w))
FEATURES=[(1,0,WORDS4[0])]+[(2,0,w) for w in WORDS4+WORDS31+WORDS22]+[(3,s,w) for s in (1,-1) for w in WORDS4+WORDS31+WORDS22+WORDS211]

@lru_cache(None)
def projection(d=18):
 A=sp.Matrix([[d if p==q else int(len(set(p)&set(q))==1) for q in PAIRS] for p in PAIRS]);Ai=A.inv()
 B=sp.Matrix([[d if (p==q or set(p).isdisjoint(q)) else 1 for q in PAIRS] for p in PAIRS]);Bp=B.pinv()
 assert A*Ai==sp.eye(6) and B*Bp*B==B and Bp*B*Bp==Bp
 # tracefree kernel raw - Ai * trace_inner + ((Ai-Bp)/d)*scalar_trace_product
 C=(Ai-Bp)/d;den=lcm(*(F(z).denominator for z in list(Ai)+list(C)))
 return den,np.array(Ai*den,dtype=np.int64),np.array(C*den,dtype=np.int64),Ai,Bp

def atoms(S,inds,sigma,word):
 n=len(S);occ=[word.count(i) for i in range(max(word)+1)];k=len(occ)
 choices=list(permutations(inds,k));A=[];W=[]
 ev=np.ones(n,dtype=np.int64)
 if sigma:
  i,j,k0=inds;ev=(S[:,i,j]*S[:,j,k0]*S[:,k0,i]==sigma).astype(np.int64)
 odd=[i for i,num in enumerate(occ) if num%2]
 assert len(odd) in (0,2)
 for choice in choices:
  A.append(tuple(choice[i] for i in word));W.append(ev if not odd else ev*S[:,choice[odd[0]],choice[odd[1]]])
 return np.array(A,dtype=int),np.array(W,dtype=np.int64).T

def contractions(H,A,W):
 n,m,_=H.shape;C=np.zeros((n,6,m,m),dtype=np.int64)
 for p,((i,j),(k,l)) in enumerate(zip(PAIRS,REST)):
  for z,a in enumerate(A):C[:,p,a[k],a[l]]+=W[:,z]*H[:,a[i],a[j]]
 assert np.array_equal(C,C.swapaxes(-1,-2)), 'symmetric-contraction domain is required'
 tr=np.einsum('xpij,xij->xp',C,H)
 return C,tr

def raw_kernel(H,A,AW,B,BW):
 P=np.ones((len(H),len(A),len(B)),dtype=np.int64)
 for j in range(4):P*=H[:,A[:,j,None],B[None,:,j]]
 return np.einsum('xi,xij,xj->x',AW,P,BW,optimize=True)

def pair_kernel(H,atomA,atomB,d=18):
 A,AW=atomA;B,BW=atomB;CA,ta=contractions(H,A,AW);CB,tb=contractions(H,B,BW)
 den,AI,CO,*_=projection(d)
 raw=raw_kernel(H,A,AW,B,BW)
 # matrix contractions after multiplication by Gram matrices on both sides
 C= np.einsum('pq,xqij->xpij',AI,CA,optimize=True)
 HC=np.einsum('xik,xpkl,xlj->xpij',H,C,H,optimize=True)
 trace=np.einsum('xpij,xpij->x',HC,CB,optimize=True)
 scalar=np.einsum('xp,pq,xq->x',ta,CO,tb,optimize=True)
 return den*raw-trace+scalar

@lru_cache(None)
def histograms(d=18):
 cs={m:classes(m) for m in range(1,7)};result=[];den,AI,CO,*_=projection(d);beg=time.monotonic()
 # group overlap patterns, sharing all contraction evaluations
 for a in range(1,4):
  fa=[(i,s,w) for i,(k,s,w) in enumerate(FEATURES) if k==a]
  for b in range(a,4):
   fb=[(i,s,w) for i,(k,s,w) in enumerate(FEATURES) if k==b]
   for r in range(min(a,b)+1):
    m=a+b-r;IA=tuple(range(a));IB=tuple(range(r))+tuple(range(a,m))
    S=np.stack([matrix(m,mask) for mask in range(1<<len(edges(m)))]);H=S+5*np.eye(m,dtype=np.int64)
    AA=[atoms(S,IA,s,w) for i,s,w in fa];BB=[atoms(S,IB,s,w) for i,s,w in fb]
    ca=[contractions(H,*v) for v in AA];cb=[contractions(H,*v) for v in BB]
    transformed=[]
    for C,t in ca:
     AC=np.einsum('pq,xqij->xpij',AI,C,optimize=True)
     HC=np.einsum('xik,xpkl,xlj->xpij',H,AC,H,optimize=True)
     transformed.append((HC,np.einsum('xp,pq->xq',t,CO,optimize=True)))
    for fi,(i,sa,wa) in enumerate(fa):
     HC,tc=transformed[fi]
     for fj,(j,sb,wb) in enumerate(fb):
      if j<i:continue
      BC,bt=cb[fj]
      value=den*raw_kernel(H,*AA[fi],*BB[fj])-np.einsum('xpij,xpij->x',HC,BC,optimize=True)+np.einsum('xp,xp->x',tc,bt)
      hist=[sum(map(int,value[cs[m]['ids']==z])) for z in range(len(cs[m]['reps']))]
      result.append((i,j,a,b,r,m,hist))
    print('mixed block overlap',a,b,r,'seconds',time.monotonic()-beg,flush=True)
 return result

def events(N=59,d=18):
 den=625*projection(d)[0]
 for i,j,a,b,r,m,h in histograms(d):
  weight=F(comb(a,r)*comb(N-a,b-r),comb(N,b)*(1<<len(edges(m)))*den)
  yield i,j,m,weight,h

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
 return {'passes':ok,'detail':detail,'features':FEATURES,'matrix':[list(map(str,row)) for row in K],'minimum_float_eigenvalue':float(np.linalg.eigvalsh(np.array(K,dtype=float))[0])}
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('witness');p.add_argument('--out',default='mixed4-check.json');a=p.parse_args();t=time.monotonic()
 result=exact_check(a.witness);result['seconds']=time.monotonic()-t;Path(a.out).write_text(json.dumps(result,indent=2)+'\n')
 with open(HERE/'mixed4-cache.pkl','wb') as f:pickle.dump({'histograms':histograms(18),'coefficient_block':coefficient_block()},f)
 print({k:v for k,v in result.items() if k not in ['matrix','features']})
