"""Independent actual-matrix controls for root-free cofactor transfer.

Faddeev-LeVerrier supplies the entire adjugate from actual matrices. Its rows
are compared with the coefficient Bezout formula, including irrational spectra.
"""
from fractions import Fraction as F
from random import Random
from exact import *

def mm(A,B):
 return [[sum(a*b for a,b in zip(row,col)) for col in zip(*B)] for row in A]

def char_adjugate(T):
 n=len(T);I=[[F(i==j) for j in range(n)] for i in range(n)];C=I;coeff=[F(1)];adj=[C]
 for k in range(1,n+1):
  TC=mm(T,C);a=-sum(TC[i][i] for i in range(n))/k;coeff.append(a)
  C=[[TC[i][j]+a*I[i][j] for j in range(n)] for i in range(n)]
  if k<n:adj.append(C)
 assert all(x==0 for row in C for x in row)
 return integral(coeff[::-1]),[[[adj[k][i][j] for k in reversed(range(n))] for j in range(n)] for i in range(n)]

def run():
 rng=Random(230911);cases=[];row_checks=pair_checks=hermite_checks=irrational_cases=0
 for n in (2,4,6,8):
  for sample in range(5):
   S=[[0]*n for _ in range(n)]
   for i in range(n):
    for j in range(i):S[i][j]=S[j][i]=1 if sample==0 else rng.choice((-1,1))
   T=[[F(S[i][j]-11*(i==j),2) for j in range(n)] for i in range(n)]
   chi,adj=char_adjugate(T);D=gcd_poly(chi,derivative(chi));f=integral(exact_div(chi,D));D=integral(D);e=len(f)-1
   A=[[integral(exact_div(scale(adj[i][j],2),D)) for j in range(n)] for i in range(n)]
   # A rational algebraic integer is an integer. If these divisions do not
   # exhaust chi, an irrational root really occurs in this control matrix.
   rem=chi
   for r in range(-11,12):
    while len(rem)>1 and evaluate(rem,r)==0:rem=integral(exact_div(rem,[-r,1]))
   irrational=len(rem)>1;irrational_cases+=irrational
   simple=integral(exact_div(f,gcd_poly(f,D)))
   for i in range(n):
    h=A[i][i];assert len(h)==e and h[-1]==2 and psd(bezout(f,h))
    M=row_gram(f,h);other=[[0]*(e-1) for _ in range(e-1)]
    for j in range(n):
     if j==i:continue
     b=A[i][j];assert len(b)==e-1 and b[-1]==S[i][j]
     for u in range(e-1):
      for v in range(e-1):other[u][v]+=b[u]*b[v]
     g=sub(mul(h,A[j][j]),mul(b,b));assert all(t%4==0 for t in g)
     assert divmod_poly(g,simple)[1]==[0]
     pair_checks+=1
     if i==0:assert psd(hermite(f,g));hermite_checks+=1
    assert M==other and M[-1][-1]==n-1;row_checks+=1
   cases.append({'n':n,'sample':sample,'radical_degree':e,'has_irrational_eigenvalues':irrational,'repeated_factor_degree':len(D)-1})
 assert irrational_cases>0
 return {'verified':True,'actual_matrices':len(cases),'irrational_spectrum_matrices':irrational_cases,'full_row_gram_identities':row_checks,'pair_mod4_and_simple_factor_checks':pair_checks,'root_free_Hermite_sign_checks':hermite_checks,'cases':cases,'scope':'Actual small Seidel matrices, not 58-line constructions. General theorem is proved in proof.md.'}

if __name__=='__main__':
 import json
 print(json.dumps(run(),indent=2))
