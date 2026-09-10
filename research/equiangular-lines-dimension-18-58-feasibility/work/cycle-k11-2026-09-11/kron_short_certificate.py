"""Standard-library control of the rational Kron formulas and C14 obstruction.

The proof for all lengths n>=9 is in proof-kron.md; finite checks here do not
replace that proof. No Seidel spectral list or numerical eigensolver is used.
"""
from fractions import Fraction as F
from itertools import product
import json

def matmul(A,B):return [[sum(a*b for a,b in zip(row,col)) for col in zip(*B)] for row in A]
def transpose(A):return list(map(list,zip(*A)))
def psd_rank(A):
 B=[[F(v) for v in row] for row in A];r=0
 for k in range(len(B)):
  p=B[k][k]
  if p<0:return False,None
  if not p:
   if any(B[k][j] for j in range(k+1,len(B))):return False,None
   continue
  r+=1
  for i in range(k+1,len(B)):
   for j in range(i,len(B)):B[i][j]=B[j][i]=B[i][j]-B[k][i]*B[k][j]/p
 return True,r

def kron(gaps):
 K=[[F(0)]*4 for _ in range(4)]
 for i,g in enumerate(gaps):
  j=(i+1)%4;w=F(2,g);K[i][i]+=w;K[j][j]+=w;K[i][j]-=w;K[j][i]-=w
 return K

def run():
 roots=[]
 for a,b,c in product(range(-2,3),repeat=3):
  if a+b+c!=-2:continue
  Y=[[2,a,b,c],[a,2,c,b],[b,c,2,a],[c,b,a,2]]
  if psd_rank(Y)[0]:roots.append(Y)
 assert len(roots)==15
 H=[[F(v,2) for v in row] for row in [[1,1,1,1],[1,1,-1,-1],[1,-1,1,-1],[1,-1,-1,1]]]
 formula_tests=0
 for u,v in product(range(1,21),repeat=2):
  d=F(2,u)+F(2,v);e=F(2,v)-F(2,u)
  expected=[[0,0,0,0],[0,d,e,0],[0,e,4+d,0],[0,0,0,4]]
  assert matmul(transpose(H),matmul(kron((1,u,1,v)),H))==expected
  for a in range(3):assert (d-2*a)*(d+2*a)-e*e==F(16,u*v)-4*a*a
  formula_tests+=1
 for Y in roots:
  Q=matmul(transpose(H),matmul(Y,H));assert all(Q[i][j]==0 for i in range(4) for j in range(4) if i!=j)
  assert Q[0][0]==0 and sum(Q[i][i] for i in range(1,4))==8
  assert all(Q[i][i].denominator==1 and Q[i][i]%2==0 for i in range(1,4))
 # Independent complete ordered-gap finite check of C14.
 checked=0;diag_possible=0;survivors=0
 for a,b,c in product(range(1,12),repeat=3):
  d=14-a-b-c
  if d<1:continue
  gaps=(a,b,c,d);K=kron(gaps)
  if all(K[i][i]>=2 for i in range(4)):
   diag_possible+=1
   assert any(gaps[i]==gaps[(i+2)%4]==1 for i in range(4))
  for Y in roots:
   checked+=1;ok,r=psd_rank([[K[i][j]-Y[i][j] for j in range(4)] for i in range(4)])
   if ok and r<=1:survivors+=1
 assert checked==4290 and survivors==0
 return {'verified':True,'C14_ordered_gap_root_checks':checked,'C14_diagonal_possible_ordered_gaps':diag_possible,'C14_rank_survivors':survivors,'rational_Hadamard_formula_controls':formula_tests,'root_Gram_count':15,'scope':'Finite cross-check plus rational identities; general n>=9 theorem proved separately.'}
if __name__=='__main__':print(json.dumps(run(),indent=2))
