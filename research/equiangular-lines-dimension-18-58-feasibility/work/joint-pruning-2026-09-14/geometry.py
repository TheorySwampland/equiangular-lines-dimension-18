"""Exact C12/common-one-dimensional-residual geometry.

Adapted from pinned joint-pipeline-2026-09-13/common_matrix.py and pipeline.py.
No static result table supplies the candidates. Graphs are freshly reconstructed.
"""
from pathlib import Path
from math import lcm
from collections import Counter
import sys, json, time, hashlib
import numpy as np
import sympy as sp
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'route-review-2026-09-12'))
from exact import psd_rank
from completion import maximum_clique,reorder

def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
def core():
 G=np.zeros((18,18),dtype=np.int64);G[:6,:6]=6*np.eye(6,dtype=np.int64)-1
 s=np.array([1,1,1,-1,-1,-1]);G[:6,6:]=s[:,None];G[6:,:6]=s[None,:]
 for i in range(12):
  for j in range(12):G[6+i,6+j]=4*(i==j)+1-2*((i-j)%12 in (1,11))
 return G.tolist()
def extend(G,h):return [list(row)+[int(x)] for row,x in zip(G,h)]+[list(map(int,h))+[5]]
def positions(G):
 ok,r=psd_rank(G)
 if not ok or r>18:raise ValueError('invalid Gram')
 assert all(G[i][i]==5 and all(abs(G[i][j])==1 for j in range(i)) for i in range(len(G)))
 S=sp.Matrix(G);basis=list(S.rref()[1]);B=S.extract(basis,basis);Ri=B.inv();D=lcm(*(int(x.q) for x in Ri))
 C=sp.matrix2numpy(D*Ri,dtype=np.int64);assert B*sp.Matrix(C.tolist())==D*sp.eye(r)
 assert r*r*max(map(abs,map(int,C.flat)))<2**60
 ids=np.arange(1<<(r-1),dtype=np.uint64)
 V=np.c_[np.ones(len(ids),np.int64),1-2*((ids[:,None]>>np.arange(r-1,dtype=np.uint64))&1).astype(np.int64)]
 Y=V@C;d=5*D-np.einsum('ij,ij->i',V,Y);keep=d==0 if r==18 else d>=0
 V=V[keep];d=d[keep];ids=ids[keep]
 CK=C@np.array(S.extract(basis,range(len(G))).tolist(),np.int64)
 assert r*max(map(abs,map(int,CK.flat)))<2**60
 H=V@CK;keep=(abs(H)==D).all(axis=1);H=H[keep]//D
 return dict(rank=r,basis=basis,C=C,D=D,V=V[keep],d=d[keep],ids=ids[keep],H=H)
def graph(P):
 assert P['rank']==17
 V=P['V'];d=P['d'];H=P['H'];pos=np.flatnonzero(d>0)
 V=np.r_[V,V[pos]];H=np.r_[H,H[pos]];d=np.r_[d,d[pos]];orient=np.r_[np.ones(len(P['d']),np.int64),-np.ones(len(pos),np.int64)]
 Q=V@P['C']@V.T;D=P['D'];mx=D+max(map(abs,map(int,Q.flat)));md=int(d.max());assert mx*mx<2**62 and md*md<2**62
 prod=d[:,None]*d[None,:];sg=orient[:,None]*orient[None,:];signs=np.zeros(Q.shape,dtype=np.int8)
 for s in (-1,1):
  diff=s*D-Q;ok=(diff*diff==prod)&((prod==0)|(np.sign(diff)==sg));signs[ok]=s
 np.fill_diagonal(signs,0)
 assert np.array_equal(signs,signs.T)
 return dict(V=V,H=H,d=d,orient=orient,signs=signs,adj=signs!=0)
def key(h):
 h=list(map(int,h));s=[1,1,1,-1,-1,-1];q=sum(a*b for a,b in zip(h[:6],s))
 if q<0:h=[-x for x in h];q=-q
 if q==6:
  assert h[6:]==[1]*12;return ('same',)
 assert q==2 and h[6:].count(-1)==4
 c=h[6:];return ('other',)+min(tuple(c[(a+e*j)%12] for j in range(12)) for a in range(12) for e in (-1,1))
def orbits(P):
 out={}
 for i,h in enumerate(P['H']):out.setdefault(key(h),[]).append(i)
 G=np.array(core());s=np.array([1,1,1,-1,-1,-1])
 for ids in out.values():
  rep=P['H'][ids[0]];rep=rep*(1 if rep[:6]@s>0 else -1)
  for i in ids:
   h=P['H'][i];h=h*(1 if h[:6]@s>0 else -1);perm=[]
   for start in (0,3):
    avail=list(range(start,start+3))
    for j in range(start,start+3):a=next(a for a in avail if h[a]==rep[j]);avail.remove(a);perm.append(a)
   perm+=next([6+(a+e*j)%12 for j in range(12)] for a in range(12) for e in (-1,1) if all(h[6+(a+e*j)%12]==rep[6+j] for j in range(12)))
   assert np.array_equal(G[np.ix_(perm,perm)],G) and np.array_equal(h[perm],rep)
 return sorted(out.items())
def classes(d):
 def sf(x):
  z=1
  for p,e in sp.factorint(int(x)).items():
   if e%2:z*=int(p)
  return z if x else 0
 m={int(x):sf(x) for x in set(d)};return np.array([m[int(x)] for x in d],np.int64)
def bitrows(A):return [int.from_bytes(np.packbits(row,bitorder='little').tobytes(),'little') for row in A]
def color(A):
 # Existing saturation-degree static upper bound.
 n=len(A);cols=[-1]*n;remain=set(range(n));seen=[set() for _ in range(n)];nb=[np.flatnonzero(row).tolist() for row in A]
 while remain:
  v=max(remain,key=lambda i:(len(seen[i]),len(nb[i]),-i));cols[v]=next(c for c in range(n) if c not in seen[v]);remain.remove(v)
  for j in nb[v]:
   if j in remain:seen[j].add(cols[v])
 assert all(cols[i]!=cols[j] for i in range(n) for j in nb[i]);return cols

def generate():
 start=time.monotonic();K=core();P0=positions(K);assert P0['rank']==16 and len(P0['H'])==1594
 orb=orbits(P0);assert len(orb)==12
 cache=HERE/'run';cache.mkdir(exist_ok=True);rows=[]
 for k,(label,ids) in enumerate(orb):
  K1=extend(K,P0['H'][ids[0]]);P=positions(K1);Q=graph(P);cl=classes(Q['d']);groups=[]
  assert not np.any(Q['adj'] & (Q['d'][:,None]>0)&(Q['d'][None,:]>0)&(cl[:,None]!=cl[None,:]))
  for c in sorted(set(map(int,cl))-{0}):
   use=np.flatnonzero((cl==0)|(cl==c));A=Q['adj'][np.ix_(use,use)];co=color(A);ub=max(co,default=-1)+1
   # all pillars are already oriented with first core inner product +1
   H=Q['H'][use];pillar=H[:,:6];labels=sorted(set(map(tuple,pillar.tolist())))
   caps=[]
   for lab in labels:
    pidx=np.flatnonzero((pillar==lab).all(axis=1));a=A[np.ix_(pidx,pidx)];bits,order=reorder(bitrows(a),list(range(len(a))))
    mc,nodes=maximum_clique(bits,[]);caps.append(dict(label=lab,vertices=len(a),capacity=len(mc),nodes=nodes))
   gr=dict(square_class=c,positions=len(use),colors=ub,pillar_caps=caps,capacity_sum=sum(x['capacity'] for x in caps));groups.append(gr)
   if ub>=39:
    np.savez_compressed(cache/f'graph-{k}-{c}.npz',adj=A,signs=Q['signs'][np.ix_(use,use)],H=H,V=Q['V'][use],d=Q['d'][use],orient=Q['orient'][use],old_ids=use,C=P['C'],D=P['D'],K=K1)
    print('OPEN',k,c,len(use),'color',ub,'capacities',[x['capacity'] for x in caps],sum(x['capacity'] for x in caps),flush=True)
  rows.append(dict(orbit=k,anchor=P0['H'][ids[0]].tolist(),orbit_size=len(ids),positions=len(Q['d']),groups=groups))
  (cache/'geometry.json').write_text(json.dumps(dict(rows=rows,seconds=time.monotonic()-start),indent=2)+'\n')
 print('DONE',time.monotonic()-start,flush=True)
if __name__=='__main__':generate()
