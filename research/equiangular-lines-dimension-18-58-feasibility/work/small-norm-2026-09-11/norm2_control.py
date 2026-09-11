"""Exact residual obstruction control, NOT a 58-line construction.

56 E7 root directions after removing seven orthogonal directions give an
integral even Gram K=16P of rank seven. Adding two zero vectors satisfies
one of the remaining norm-two projection populations. A Seidel sign matrix
can also meet every diagonal GK relation, but fails the full matrix relation.
"""
from itertools import combinations,product
from random import Random
from arithmetic import *

def run():
 roots=set()
 for i,j in combinations(range(8),2):
  for s,t in product((-2,2),repeat=2):
   v=[0]*8;v[i]=s;v[j]=t
   if v[6]+v[7]==0:roots.add(tuple(v))
 for v in product((-1,1),repeat=8):
  if sum(x==-1 for x in v)%2==0 and v[6]+v[7]==0:roots.add(tuple(v))
 assert len(roots)==126
 canon=lambda v: next(x for x in v if x)>0
 lines={v for v in roots if canon(v)}
 remove=[]
 for i,j in ((0,1),(2,3),(4,5)):
  for sign in (-2,2):
   v=[0]*8;v[i]=2;v[j]=sign;remove.append(tuple(v))
 remove.append((0,0,0,0,0,0,2,-2))
 assert all(dot(a,b)==0 for a,b in combinations(remove,2))
 assert len(lines)==63 and set(remove)<=lines
 R=sorted(lines-set(remove))+[(0,)*8]*2
 assert len(R)==58
 K=[[F(dot(a,b),4) for b in R] for a in R]
 K=integral(K);assert set(K[i][i] for i in range(58))=={0,2}
 # Independently check the ambient tight frame and the Gram identity.
 F8=mm(transpose(R),R)
 normal=[0]*6+[1,1]
 assert F8==[[64*(i==j)-32*normal[i]*normal[j] for j in range(8)] for i in range(8)]
 assert mm(K,K)==scale(K,16)
 assert len(rref(K)[1])==7 and sum(K[i][i]==2 for i in range(58))==56
 # Find three edge-disjoint perfect matchings in the nonorthogonality graph.
 # Randomness only proposes the finite witness; all degrees are checked.
 rng=Random(580207);used=set();matchings=[]
 for stage in range(3):
  found=None
  for attempt in range(1000):
   order=list(range(56));rng.shuffle(order);unmatched=set(order);pairs=[]
   for a in order:
    if a not in unmatched:continue
    choices=[b for b in sorted(unmatched-{a}) if K[a][b] and tuple(sorted((a,b))) not in used]
    if not choices:break
    b=rng.choice(choices);unmatched.remove(a);unmatched.remove(b);pairs.append(tuple(sorted((a,b))))
   if not unmatched:found=pairs;break
  assert found is not None
  used.update(found);matchings.append(sorted(found))
 assert len(used)==84 and all(sum(i in pair for pair in used)==3 for i in range(56))
 S=[[0]*58 for _ in range(58)]
 for i in range(58):
  for j in range(i):
   sign=K[i][j] if K[i][j] else 1
   if (j,i) in used:sign=-sign
   assert sign in (-1,1);S[i][j]=S[j][i]=sign
 G=[[S[i][j]+5*(i==j) for j in range(58)] for i in range(58)]
 GK=mm(G,K);res=sub(GK,scale(K,16))
 assert all(res[i][i]==0 for i in range(58))
 violations=[(i,j,v) for i,row in enumerate(res) for j,v in enumerate(row) if v]
 assert violations
 for i in range(58):
  assert sum(S[i][j]*K[i][j] for j in range(58) if j!=i)==11*K[i][i]
  for j in range(58):
   assert K[i][j]**2<=K[i][i]*K[j][j]
   assert (G[i][j]-K[i][j])**2 <= (5-K[i][i])*(5-K[j][j])
 return {'verified':True,'meaning':'Feasible projection/diagonal-row submodel only; NOT a 58-line construction or a norm-two polynomial realization',
  'projection_rank':7,'projection_frame_constant':16,'norm_count':{'0':2,'2':56,'4':0},
  'ambient_coordinates_times2':R,'three_matchings':matchings,
  'integer_Gram_and_all_pair_Cauchy_checks':True,'all_58_diagonal_GK_relations':True,
  'full_GK_relation':False,'first_failure':list(violations[0]),'offdiagonal_failures':len(violations)}

if __name__=='__main__':
 import json
 print(json.dumps(run(),indent=2))
