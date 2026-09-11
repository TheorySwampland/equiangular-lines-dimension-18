"""Rational-only verification of a global logarithmic auxiliary inequality.

Numerics discovered the weights; verification uses 22 rational sign brackets,
polynomial degree exhaustion, interval Horner, and a bounded logarithm series.
No optimization, algebraic-number library or root-isolation library is used.
"""
from pathlib import Path
from fractions import Fraction as F
import json
from exact import *
HERE=Path(__file__).resolve().parent

def log_unit(v):
 assert 1<=v<=2
 z=(v-1)/(v+1);total=F(0);term=z
 for k in range(40):total+=2*term/(2*k+1);term*=z*z
 return total,total+2*term/(81*(1-z*z))

L2=log_unit(F(2))
def log_bounds(v):
 assert v>0
 k=0
 while v<1:v*=2;k-=1
 while v>2:v/=2;k+=1
 lo,hi=log_unit(v)
 return (lo+k*L2[0],hi+k*L2[1]) if k>=0 else (lo+k*L2[1],hi+k*L2[0])

def cosine_polynomial(p):
 m=(p-1)//2;C0=[2];C1=[0,1];R=add([1],C1)
 for k in range(2,m+1):C0,C1=C1,sub(mul([0,1],C1),C0);R=add(R,C1)
 return R

def run():
 cert=json.loads((HERE/'auxiliary-certificate.json').read_text())
 polys=[v[::-1] for v in cert['polynomials']];weights=cert['weights_numerator'];den=cert['weight_denominator']
 assert weights==[610,498,204,134,58,47,100,15,15,9] and den==1000
 D=[1]
 for p in polys:D=mul(D,p)
 N=scale(D,den)
 for c,p in zip(weights,polys):N=sub(N,scale(mul(exact_div(D,p),derivative(p)),c))
 N=integral(N);assert N[::-1]==cert['derivative_numerator'] and len(N)-1==22
 previous=F(0);bounds=[]
 for row in cert['critical_intervals']:
  lo,hi=map(F,row['interval']);assert previous<lo<hi and evaluate(N,lo)*evaluate(N,hi)<0
  previous=hi;low=lo;up=hi
  for c,p in zip(weights,polys):
   a,b=interval(p,lo,hi);assert a*b>0
   mn,mx=sorted((abs(a),abs(b)))
   low-=F(c,den)*log_bounds(mx)[1];up-=F(c,den)*log_bounds(mn)[0]
  assert low>F(7,4)
  assert int(low*10**6)==row['lower_floor_1e6']
  assert int(up*10**6)+1==row['upper_ceil_1e6']
  bounds.append(int(low*10**6))
 assert len(bounds)==22
 # Exact exceptional-factor identities. Only the sixth polynomial can have
 # an irreducible t-factor of degree >=5; that factor must have degree eight.
 factorizations=[[[0,1],[0,1]],[[-1,1],[1,1]],[[-1,-1,1],[-1,1,1]],[[1,-2,-1,1],[-1,-2,1,1]],[[1,1,-3,-1,1],[1,-1,-3,1,1]],[[1,0,-8,0,14,0,-7,0,1]],[[-2,0,1]],[[1,0,-4,0,1]],[[2,0,-4,0,1]],[[5,0,-5,0,1]]]
 for p,fs in zip(polys,factorizations):
  target=[0]*(2*len(p)-1);target[::2]=p;q=[1]
  for f in fs:q=mul(q,f)
  assert q==target
 # Q_6(y) mod 2 = y^4+y^3+1 is irreducible: exhaust all monic
 # possible factors of degree 1 and 2 by elementary F_2 division.
 q=[1,0,0,1,1]
 for d in (1,2):
  for mask in range(1<<d):
   f=[(mask>>i)&1 for i in range(d)]+[1];a=q[:]
   for k in range(4-d,-1,-1):
    if a[k+d]:
     for j,b in enumerate(f):a[k+j]^=b
   assert any(a[:d])
 # Sharpness examples from prime cyclotomic polynomials (irreducibility
 # is proved in proof.md by Eisenstein after shifting Phi_p).
 examples=[]
 for p in (11,13,23):
  R=cosine_polynomial(p);m=len(R)-1
  # Independent Laurent substitution, checked as an ordinary polynomial.
  subpoly=[0]
  for k,c in enumerate(R):subpoly=add(subpoly,scale([0]*(m-k)+power([1,0,1],k),c))
  assert subpoly==[1]*p
  neg=scale([c*(-1)**k for k,c in enumerate(R)],(-1)**m)
  examples.append((p,R,neg))
 R23=examples[2][2];P=[0]*7+R23;assert newton(P,2)==[18,1,21]
 Ptwo=mul([0]*6+[-1,1],mul(examples[0][1],examples[1][2]));assert newton(Ptwo,2)==[18,1,21]
 return {'verified':True,'critical_points_exhausted_by_degree':22,'log_series_terms':40,'certified_lower_bound':'7/4','minimum_interval_lower_floor_1e6':min(bounds),'largest_irreducible_degree':11,'total_degree_of_factors_above_four_at_most':11,'possible_high_degree_patterns':[[d] for d in range(5,12)]+[[5,5],[5,6]],'sharp_degree11_example_ascending':P,'sharp_5_6_example_ascending':Ptwo,'scope':'All monic totally real degree-18 integer polynomials with trace 1 and square trace 21; no Seidel realizability assertion for examples.'}

if __name__=='__main__':print(json.dumps(run(),indent=2))
