"""Independent exact controls from actual matrices, including boundary failures."""
from fractions import Fraction as F
from random import Random
from itertools import combinations
from math import prod
from arithmetic import *
from low_exact import disc4

def valuation(c,p):
 c=abs(int(c));assert c
 k=0
 while c%p==0:c//=p;k+=1
 return k

def pseudodet(a):
 r=len(rref(a)[1]);n=len(a)
 return sum(det([[a[i][j] for j in ids] for i in ids]) for ids in combinations(range(n),r))

def resultant(f,g):
 # descending coefficients, Sylvester determinant
 m,n=len(f)-1,len(g)-1;rows=[]
 for j in range(n):rows.append([0]*j+list(f)+[0]*(n-1-j))
 for j in range(m):rows.append([0]*j+list(g)+[0]*(m-1-j))
 return det(rows)

def prime_controls():
 rng=Random(5803);done=[];rank_hist={0:0,1:0}
 for n in range(3,9):
  for r in range(1,n):
   for trial in range(10):
    U=[[int(i==j) if i<r else rng.choice((-1,0,1)) for j in range(r)] for i in range(n)]
    A=[[0]*r for _ in range(r)]
    for i in range(r):
     A[i][i]=rng.choice((-2,-1,1,2,3))
     for j in range(i):A[i][j]=A[j][i]=rng.choice((-1,0,1))
    da=det(A)
    if not da:continue
    B=mm(mm(U,A),transpose(U));c=pseudodet(B);Q=mm(transpose(U),U)
    assert c==det(Q)*da
    P=kernel_projection(B)
    assert mm(P,P)==P and not any(v for row in mm(B,P) for v in row)
    H=integral(scale(P,abs(c)))
    for p in (3,5,7):
     if valuation(c,p)!=1:continue
     rr=rank_mod(H,p);assert rr<=1;rank_hist[rr]+=1
     assert all((H[i][j]*H[i][j]-H[i][i]*H[j][j])%p==0 for i in range(n) for j in range(n))
     done.append({'n':n,'rank':r,'prime':p,'pseudo_determinant':str(c),'modular_projection_rank':rr})
 # Valuation one is essential: the two J3 blocks give rank two after multiplying P by 3.
 B=[[int(i//3==j//3) for j in range(6)] for i in range(6)]
 P=kernel_projection(B)
 assert pseudodet(B)==9 and rank_mod(integral(scale(P,3)),3)==2
 assert rank_hist[0] and rank_hist[1]
 return {'verified':True,'instances':len(done),'rank_counts':rank_hist,'cases':done,
 'valuation_two_countercontrol':{'pseudodeterminant':9,'rank_mod3_of_3P':2}}

def row_controls():
 rng=Random(5816);matrices=projections=rows=pairs=0
 for n in (1,2,4,6,8):
  for sample in range(8):
   S=[[0]*n for _ in range(n)]
   for i in range(n):
    for j in range(i):S[i][j]=S[j][i]=1 if sample==0 else rng.choice((-1,1))
   G=[[F(S[i][j]+5*(i==j)) for j in range(n)] for i in range(n)]
   if not psd(G):continue
   matrices+=1
   for lam in range(1,n+5):
    B=[[G[i][j]-lam*(i==j) for j in range(n)] for i in range(n)]
    if len(rref(B)[1])==n:continue
    P=kernel_projection(B);K=scale(P,lam);projections+=1
    assert mm(K,K)==scale(K,lam) and mm(G,K)==scale(K,lam)
    for i in range(n):
     g=K[i][i];assert 0<=g<=5
     assert sum(S[i][j]*K[i][j] for j in range(n) if i!=j)==(lam-5)*g
     assert sum(K[i][j]**2 for j in range(n) if i!=j)==lam*g-g*g
     if g==5:assert 5*lam==n+24
     if g==4 and all(v.denominator==1 and int(v)%2==0 for v in K[i]):assert lam==6
     rows+=1
     for j in range(n):
      assert K[i][j]**2<=g*K[j][j]
      assert (G[i][j]-K[i][j])**2<=(5-g)*(5-K[j][j]);pairs+=1
 return {'verified':True,'actual_psd_Seidel_Grams':matrices,'rational_spectral_projections':projections,'exact_row_pairs':rows,'two_projection_Cauchy_checks':pairs}

def graph_and_discriminant_controls():
 # Petersen adjacency, independently counts paths of length 2.
 verts=list(combinations(range(5),2));A=[[int(not set(a)&set(b)) for b in verts] for a in verts];A2=mm(A,A)
 assert all(sum(row)==3 for row in A)
 assert A2==[[2*(i==j)-A[i][j]+1 for j in range(10)] for i in range(10)]
 rng=Random(2121)
 for _ in range(200):
  a,b,c,d=[rng.randrange(-8,9) for i in range(4)]
  assert disc4(a,b,c,d)==resultant([1,a,b,c,d],[4,3*a,2*b,c])
 return {'verified':True,'actual_graph':'Petersen','common_neighbor_counts':[0,1],'quartic_discriminant_sylvester_checks':200}

def run():return {'prime_rank':prime_controls(),'row_identities':row_controls(),'graph_and_factor':graph_and_discriminant_controls()}
if __name__=='__main__':
 import json
 r=run();print(json.dumps(r,indent=2))
