"""Independent finite audit of cycle/triangle coverage and candidate graphs.

Primary: restricted-growth coloring tree, fraction-free PSD, SymPy inverse,
binary-order signatures. Audit: choose two unordered color classes, Fraction
Schur complements/inverse, Gray-order signatures, and graph-entry checks.
The same signature characterization and target-clique theorem are shared.
No claim of independent mathematical theories or formal verification.
"""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
from collections import Counter
from math import lcm
import json,time,subprocess,random,hashlib
import numpy as np
from cycle_triangle_completion import generate,gram,canonical_colors
from verify import executable,write_graph,graph_hash
HERE=Path(__file__).resolve().parent

def f_psd(M):
 A=[list(map(F,row)) for row in M];rank=0
 for k in range(len(A)):
  pivot=A[k][k]
  if pivot<0:return None
  if not pivot:
   if any(A[k][j] for j in range(k+1,len(A))):return None
   continue
  rank+=1
  for i in range(k+1,len(A)):
   for j in range(i,len(A)):
    A[i][j]-=A[k][i]*A[k][j]/pivot;A[j][i]=A[i][j]
 return rank

def inverse(A):
 n=len(A);M=[[F(x) for x in row]+[F(i==j) for j in range(n)] for i,row in enumerate(A)]
 for k in range(n):
  p=next(i for i in range(k,n) if M[i][k]);M[k],M[p]=M[p],M[k]
  v=M[k][k];M[k]=[x/v for x in M[k]]
  for i in range(n):
   if i!=k:
    v=M[i][k];M[i]=[x-v*y for x,y in zip(M[i],M[k])]
 return [row[n:] for row in M]

def independent_colors():
 for rest in combinations(range(1,12),3):
  first={0,*rest};other=sorted(set(range(12))-first)
  for rest2 in combinations(other[1:],3):
   second={other[0],*rest2}
   yield tuple(0 if i in first else 1 if i in second else 2 for i in range(12))

def independent_orbit(c):
 # Canonical unordered sets of positions; no restricted-growth normalization.
 orbit=[]
 for step in (-1,1):
  for shift in range(12):
   cc=[c[(shift+step*j)%12] for j in range(12)]
   parts=tuple(sorted(tuple(i for i,x in enumerate(cc) if x==color) for color in range(3)))
   orbit.append(parts)
 return min(orbit)

def independent_candidates(G,basis):
 r=len(basis);B=[[G[i][j] for j in basis] for i in basis];R=inverse(B)
 D=lcm(*(a.denominator for row in R for a in row));C=np.array([[int(D*a) for a in row] for row in R],np.int64)
 assert 5*r*r*int(abs(C).max())<2**60
 idx=np.arange(1<<(r-1),dtype=np.uint64);g=idx^(idx>>1)
 V=np.c_[np.ones(len(g),np.int64),1-2*((g[:,None]>>np.arange(r-1,dtype=np.uint64))&1).astype(np.int64)]
 Y=V@C;norm=np.sum(Y*V,axis=1)
 keep=(norm==5*D) if r==18 else norm<=5*D;V=V[keep];norm=norm[keep]
 full=np.array([[G[i][j] for j in range(21)] for i in basis],np.int64)
 b=(V@C)@full;keep=np.all(abs(b)==D,axis=1);V=V[keep];norm=norm[keep]
 records=[]
 for v,t in zip(V.tolist(),norm.tolist()):
  delta=5*D-t;records.append((tuple(v),delta,1))
  if delta>0 and r==17:records.append((tuple(v),delta,-1))
 return R,D,records

def brute(adj):
 n=len(adj);best=0
 for mask in range(1<<n):
  if mask.bit_count()<=best:continue
  ids=[i for i in range(n) if mask>>i&1]
  if all(adj[i,j] for i,j in combinations(ids,2)):best=len(ids)
 return best

def run():
 start=time.monotonic();raw=0;passed=[];orbits={};counts=Counter()
 for c in independent_colors():
  raw+=1
  P=[[18*int(i==j)-9*int((i-j)%12 in (1,11))-3*int(c[i]==c[j])+1 for j in range(12)] for i in range(12)]
  r=f_psd(P)
  if r is not None:
   passed.append(c);counts[r+7]+=1;orbits.setdefault(independent_orbit(c),c)
 assert raw==5775 and len(passed)==506 and len(orbits)==33
 publication=json.loads((HERE/'verification.json').read_text())
 assert publication['all33_target37_excluded']
 assert set(orbits)=={independent_orbit(r['cycle_colors']) for r in publication['results']}
 direct_pair_checks=0;signature_boxes=0;edgeentries=0;checks=[]
 for rec in publication['results']:
  c=rec['cycle_colors'];G=gram(c);assert f_psd(G)==rec['physical_core_rank']
  bs,D,C,V,d,sg,adj=generate(G)
  R,D2,rr=independent_candidates(G,bs);assert D2==D
  vv=[(tuple(v),int(dd),int(ss)) for v,dd,ss in zip(V,d,sg)]
  assert set(vv)==set(rr) and len(vv)==len(rr)==len(set(rr))
  signature_boxes+=1<<(len(bs)-1)
  # Reconstruct all edges with exact integer squared-normal equations,
  # in the independent Gray ordering and independently inverted matrix.
  index={v:i for i,v in enumerate(vv)};rr.sort(key=lambda z:index[z])
  if rr:
   U=np.array([v for v,dd,ss in rr],np.int64);delta=np.array([dd for v,dd,ss in rr],np.int64);ori=np.array([ss for v,dd,ss in rr],np.int64)
   Ri=np.array([[int(x*D) for x in row] for row in R],np.int64)
   T=(U@Ri)@U.T;Q=delta[:,None]*delta[None,:];sign=ori[:,None]*ori[None,:]
   assert (D+int(abs(T).max()))**2<2**62 and int(delta.max())**2<2**62
   A=np.zeros_like(adj)
   for s in (-1,1):
    z=s*D-T;A|=(z*z==Q)&((Q==0)|(np.sign(z)==sign))
   np.fill_diagonal(A,False);assert np.array_equal(A,adj)
   rng=random.Random(rec['id'])
   # Unbounded Python/Fraction arithmetic separately checks representative entries.
   for k in range(min(120,len(rr)**2)):
    i=rng.randrange(len(rr));j=rng.randrange(len(rr))
    if i==j:continue
    b,dd,ss=rr[i];c2,ee,tt=rr[j]
    proj=sum(F(b[a])*R[a][z]*c2[z] for a in range(len(bs)) for z in range(len(bs)))
    legal=any((F(s)-proj)**2==F(dd*ee,D*D) and (not dd*ee or ((F(s)-proj)>0)==(ss*tt>0)) for s in (-1,1))
    assert legal==bool(adj[i,j]);direct_pair_checks+=1
  assert graph_hash(adj)==rec['graph_sha256'];edgeentries+=len(adj)**2
  if rec['method']=='explicit_coloring':
   col=rec['coloring'];assert len(col)==len(adj)
   assert max(col,default=-1)<37 and all(col[i]!=col[j] for i,j in np.argwhere(np.triu(adj,1)))
  checks.append({'id':rec['id'],'positions':len(rr),'graph_sha256':graph_hash(adj)})
 program=executable();rng=random.Random(58);control=HERE/'generated/control.txt';small=0
 for n in range(0,11):
  for trial in range(8):
   A=np.zeros((n,n),bool)
   for i,j in combinations(range(n),2):A[i,j]=A[j,i]=rng.randrange(4)!=0 if trial<4 else rng.randrange(4)==0
   maximum=brute(A);write_graph(control,A)
   for target in sorted(set([max(1,maximum),maximum+1])):
    z=json.loads(subprocess.run([str(program),str(control),str(target),'20','1000000'],capture_output=True,text=True,check=True).stdout)
    assert z['complete'] and z['found_target']==(maximum>=target)
    if z['found_target']:
     ids=z['clique'];assert len(ids)>=target and len(set(ids))==len(ids) and all(A[i,j] for i,j in combinations(ids,2))
    small+=1
 out={'verified':True,'independent_balanced_colorings':raw,'independent_psd_colorings':len(passed),'independent_dihedral_orbits':len(orbits),'rank_histogram':dict(counts),
      'gray_signature_boxes':signature_boxes,'full_graph_entries_reconstructed':edgeentries,'unbounded_fraction_pair_checks':direct_pair_checks,
      'core_graphs_audited':checks,'small_graph_decisions_compared_to_all_subsets':small,
      'shared_components':'Same core Gram construction and final mathematical clique criterion; independent balanced-partition enumeration, rational PSD/inverse, Gray signature order and per-entry arithmetic. Large clique search not independently repeated here; all five complete searches are in the default verification.',
      'seconds':time.monotonic()-start}
 (HERE/'independent-audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));return out
if __name__=='__main__':run()
