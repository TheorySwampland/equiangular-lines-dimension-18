"""Complete signature tests for six-core + triangle-pillar + C12-pillar.

Discovery/finite execution. Exact integer arithmetic with checked int64
bounds for batched products. Full-rank and codimension-one cases included.
"""
from pathlib import Path
from itertools import product
from collections import Counter
from fractions import Fraction as F
from math import lcm
import sys,json,time,hashlib,subprocess
import numpy as np
import sympy as sp
from triangle_pair import partitions,psd_rank_int
H=Path(__file__).parent

def canonical_colors(c):
 def norm(v):
  mp={};return tuple(mp.setdefault(a,len(mp)) for a in v)
 n=len(c);return min(norm(tuple(c[(s+e*i)%n] for i in range(n))) for s in range(n) for e in (-1,1))

def seeds():
 n=12;out={};A=[[int((i-j)%n in (1,n-1)) for j in range(n)] for i in range(n)]
 for c in partitions([1]*n):
  P=[[18*int(i==j)-9*A[i][j]-3*int(c[i]==c[j])+1 for j in range(n)] for i in range(n)]
  rank=psd_rank_int([r[:-1] for r in P[:-1]])
  if rank is not None:
   key=canonical_colors(c);out[key]=rank+7 # core5 + triangle2 + Schur rank
 return out

def gram(c):
 n=21;G=[[5*int(i==j) for j in range(n)] for i in range(n)]
 for i in range(6):
  for j in range(6):G[i][j]=6*int(i==j)-1
 s=[1,1,1,-1,-1,-1];t=[1,1,-1,1,-1,-1]
 for i in range(6):
  for j in range(3):G[i][6+j]=G[6+j][i]=s[i]
  for j in range(12):G[i][9+j]=G[9+j][i]=t[i]
 for i in range(3):
  for j in range(3):G[6+i][6+j]=6*int(i==j)-1
 for i in range(12):
  for j in range(12):G[9+i][9+j]=4*int(i==j)+1-2*int((i-j)%12 in (1,11))
 for i in range(3):
  for j in range(12):G[6+i][9+j]=G[9+j][6+i]=1-2*int(c[j]==i)
 return G

def generate(G):
 S=sp.Matrix(G);basis=list(S.rref()[1]);r=len(basis);B=S.extract(basis,basis);R=B.inv();D=int(sp.ilcm(*(x.q for x in R)));C=np.array((D*R).tolist(),np.int64)
 assert r<=18 and r in (17,18)
 assert r*r*int(np.max(abs(C)))<2**60
 vv=np.arange(1<<(r-1),dtype=np.uint64);V=np.c_[np.ones(len(vv),np.int64),1-2*((vv[:,None]>>np.arange(r-1,dtype=np.uint64))&1).astype(np.int64)]
 Y=V@C;norm=np.einsum('ij,ij->i',Y,V)
 keep=(norm==5*D) if r==18 else (norm<=5*D)
 V=V[keep];norm=norm[keep];extra=[i for i in range(21) if i not in basis]
 assert 5*r*int(np.max(abs(C)))<2**60
 check=C@np.array(S.extract(basis,extra).tolist(),np.int64)
 assert r*int(np.max(abs(check)))<2**60
 keep=(abs(V@check)==D).all(axis=1);V=V[keep];norm=norm[keep]
 d=5*D-norm
 if r==18:sign=np.ones(len(V),np.int64)
 else:
  pos=np.flatnonzero(d>0);V=np.r_[V,V[pos]];d=np.r_[d,d[pos]];sign=np.r_[np.ones(len(d)-len(pos),np.int64),-np.ones(len(pos),np.int64)]
 n=len(V);assert n<5000,('Candidate graph too large',n)
 assert r*r*int(np.max(abs(C)))<2**60
 Q=V@C@V.T
 assert (D+int(np.max(abs(Q))) if n else D)**2<2**62 and (int(d.max()) if n else 0)**2<2**62
 if r==18:adj=abs(Q)==D
 else:
  normprod=d[:,None]*d[None,:];orient=sign[:,None]*sign[None,:];adj=np.zeros((n,n),bool)
  for s in (-1,1):
   diff=s*D-Q;adj|=(diff*diff==normprod)&((normprod==0)|(np.sign(diff)==orient))
 np.fill_diagonal(adj,False);assert np.array_equal(adj,adj.T)
 return basis,D,C,V,d,sign,adj

def color_graph(adj):
 n=len(adj);colors=[-1]*n;uncolored=set(range(n));seen=[set() for _ in range(n)];deg=adj.sum(axis=1).tolist();neighbors=[np.flatnonzero(r).tolist() for r in adj]
 while uncolored:
  v=max(uncolored,key=lambda i:(len(seen[i]),deg[i],-i));colors[v]=next(c for c in range(n) if c not in seen[v]);uncolored.remove(v)
  for j in neighbors[v]:
   if j in uncolored:seen[j].add(colors[v])
 assert all(colors[i]!=colors[j] for i in range(n) for j in neighbors[i])
 return colors

def main():
 st=time.monotonic();ss=seeds();print('DIHEDRAL_ORBITS',len(ss),Counter(ss.values()),flush=True);rows=[]
 outdir=H/'completion-data';outdir.mkdir(exist_ok=True)
 for k,(col,expectedrank) in enumerate(sorted(ss.items())):
  G=gram(col);basis,D,C,V,d,sg,adj=generate(G);assert len(basis)==expectedrank
  print('GRAPH',k,'rank',len(basis),'vertices',len(V),'edges',int(adj.sum())//2,flush=True);colors=color_graph(adj);upper=max(colors,default=-1)+1
  row={'id':k,'cycle_colors':col,'seed_rank':len(basis),'basis':basis,'inverse_denominator':D,'vertices':len(V),'edges':int(adj.sum())//2,'greedy_coloring_upper':upper,'signature_sha256':hashlib.sha256(json.dumps(V.tolist(),separators=(',',':')).encode()).hexdigest()}
  if upper<37:row['target_37_excluded']=True;row['color_certificate']=colors
  else:
   path=outdir/f'graph-{k}.txt';edge=np.argwhere(np.triu(adj,1));path.write_text(f'{len(V)} {len(edge)}\n'+''.join(f'{i} {j}\n' for i,j in edge)+'0\n')
   # Search starts from the validated empty clique, not an invented lower bound.
   r=subprocess.run([str(H/'clique_search'),str(path),'10','0','37'],capture_output=True,text=True,check=True);res=json.loads(r.stdout);row['search']=res;row['target_37_excluded']=bool(res['complete'] and not res['found_target'])
  rows.append(row);print(row if len(str(row))<2000 else {a:b for a,b in row.items() if a!='color_certificate'},flush=True)
  (H/'cycle-triangle-completion.json').write_text(json.dumps({'complete_core_orbits':len(ss),'finished_orbits':len(rows),'results':rows,'seconds':time.monotonic()-st},indent=2))
if __name__=='__main__':main()
