"""Independent Fraction/Gray/direct-radical reconstruction of C12 graphs.

Does not use geometry.positions or geometry.graph. The certificate graph is
constructed by a different residual formula without squared sign tests.
"""
from pathlib import Path
from fractions import Fraction as F
from math import lcm,isqrt
import argparse,hashlib,json,sys,time
import numpy as np
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent/'route-review-2026-09-12'))
import exact

def independent_core():
 G=[[5*int(i==j) for j in range(18)] for i in range(18)]
 for i in range(6):
  for j in range(6):G[i][j]=5 if i==j else -1
 for i in range(6):
  for j in range(12):G[i][6+j]=G[6+j][i]=1 if i<3 else -1
 for i in range(12):
  for j in range(12):G[6+i][6+j]=5 if i==j else (-1 if (i-j)%12 in (1,11) else 1)
 return G

def indices(G):
 M=[[F(x) for x in row] for row in G];out=[]
 for k in range(len(G)):
  d=M[k][k];assert d>=0
  if not d:
   assert all(x==0 for x in M[k][k:]);continue
  out.append(k)
  for i in range(k+1,len(G)):
   for j in range(i,len(G)):M[j][i]=M[i][j]=M[i][j]-M[k][i]*M[k][j]/d
 return out

def positions(G):
 base=indices(G);r=len(base);B=[[G[i][j] for j in base] for i in base];I=exact.inv(B);D=lcm(*(v.denominator for row in I for v in row));C=[[int(D*v) for v in row] for row in I]
 CK=exact.mul(C,[[G[i][j] for j in range(len(G))] for i in base]);v=[1]*r;y=[sum(row) for row in C];q=sum(y);found=[]
 for k in range(1<<(r-1)):
  if k:
   j=(k&-k).bit_length();d=-2*v[j];q+=2*d*y[j]+d*d*C[j][j]
   for i in range(r):y[i]+=d*C[i][j]
   v[j]=-v[j]
  if q>5*D:continue
  h=[sum(v[i]*CK[i][j] for i in range(r)) for j in range(len(G))]
  if any(abs(x)!=D for x in h):continue
  mask=sum(int(x<0)<<(i-1) for i,x in enumerate(v) if i)
  found.append((mask,v[:],5*D-q,[x//D for x in h]))
 found.sort();return dict(base=base,C=C,D=D,V=[a[1] for a in found],d=[a[2] for a in found],H=[a[3] for a in found])

def squarefree(x):
 if x==0:return 0
 p=2;out=1
 while p*p<=x:
  odd=False
  while x%p==0:odd=not odd;x//=p
  if odd:out*=p
  p+=1
 return out*x

def model(P,c):
 ids=[i for i,x in enumerate(P['d']) if x==0 or squarefree(x)==c];neg=[i for i in ids if P['d'][i]>0];ids2=ids+neg;orient=[1]*len(ids)+[-1]*len(neg)
 W=np.array([P['V'][i] for i in ids2],np.int64);d=[P['d'][i] for i in ids2];R=np.array([s*isqrt(a//c) for s,a in zip(orient,d)],np.int64)
 assert all(c*int(r)**2==a for r,a in zip(R,d))
 C=np.array(P['C'],np.int64);r=len(C);mx=max(abs(v) for row in P['C'] for v in row);mr=max(map(abs,map(int,R)),default=0);assert r*r*mx+c*mr*mr<2**62
 T=W@C@W.T+c*R[:,None]*R[None,:];S=np.zeros(T.shape,np.int8);S[T==P['D']]=1;S[T==-P['D']]=-1;np.fill_diagonal(S,0)
 hh=np.array([P['H'][i] for i in ids2],np.int64)
 return W,R,hh,S

def run(start=0,stop=12):
 from geometry import core,orbits,positions as primary_positions,color
 raw=(H.parent/'route-review-2026-09-12'/'exact.py').read_bytes();assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()=='6c0bfd88aa517947972d5dec03f4c912be76cf91'
 G=independent_core();assert G==core();P0=positions(G);primary=primary_positions(G)
 assert P0['D']==primary['D'] and P0['H']==primary['H'].tolist() and P0['V']==primary['V'].tolist() and P0['d']==primary['d'].tolist()
 assert len(P0['H'])==1594
 orb=orbits(primary);saved=H/'run'/'audit-geometry.json';report=json.loads(saved.read_text()) if saved.exists() else dict(core_signatures=32768,core_positions=1594,records={})
 for k in range(start,stop):
  st=time.monotonic();anchor=P0['H'][orb[k][1][0]];K=[row+[anchor[i]] for i,row in enumerate(G)]+[anchor+[5]];P=positions(K);classes=sorted(set(map(squarefree,P['d']))-{0});groups=[]
  for c in classes:
   V,R,hh,S=model(P,c);colors=color(S!=0);ub=max(colors,default=-1)+1;f=H/'run'/f'graph-{k}-{c}.npz';pairs=len(S)*(len(S)-1)//2
   if f.exists():
    z=np.load(f);assert np.array_equal(z['H'],hh) and np.array_equal(z['V'],V) and np.array_equal(z['signs'],S)
    assert np.array_equal(z['orient'],np.where(R<0,-1,1)) # zeros canonical +1
   else:assert ub<39
   if k==0 and c==1:
    # Every entry checked once more with unbounded Python integers.
    W=V.tolist();YY=exact.mul(W,P['C']);rr=R.tolist()
    for i in range(len(W)):
     for j in range(i):
      a=sum(x*y for x,y in zip(YY[i],W[j]))+rr[i]*rr[j]
      assert int(S[i,j])==(1 if a==P['D'] else -1 if a==-P['D'] else 0)
   groups.append(dict(squareclass=c,vertices=len(S),pair_checks=pairs,colors=ub,compared_published_graph=f.exists()))
  report['records'][str(k)]=dict(signatures=1<<16,retained_signatures=len(P['V']),groups=groups,seconds=time.monotonic()-st)
  report['complete']=len(report['records'])==12
  saved.write_text(json.dumps(report,indent=2)+'\n');print('AUDIT',k,len(P['V']),len(groups),sum(x['pair_checks'] for x in groups),time.monotonic()-st,flush=True)
 return report
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--start',type=int,default=0);ap.add_argument('--stop',type=int,default=12);a=ap.parse_args();run(a.start,a.stop)
