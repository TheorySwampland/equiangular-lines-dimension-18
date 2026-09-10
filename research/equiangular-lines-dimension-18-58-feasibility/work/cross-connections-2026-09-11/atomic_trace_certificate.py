"""Rational-only, dimension-free obstruction to unit-mass spectral moments.

For any finite real spectrum, Q=sum q(lambda)^2 and B=sum lambda*q(lambda)^2.
If q is positive and increasing on [b,infinity), Q<q(b)^2 and B>b*Q cannot
both hold. This checks a certificate, not the full 59-line problem.
"""
from fractions import Fraction as F
from math import comb,ceil
import json,random

MOMENTS=[18,7,65,-5,1649,-253,46841,-6853]
QPOLY=[0,-1,5,1]  # ascending coefficients: x^3+5*x^2-x
THRESHOLD=F(16,3)

def mul(a,b):
 c=[F(0)]*(len(a)+len(b)-1)
 for i,u in enumerate(a):
  for j,v in enumerate(b):c[i+j]+=u*v
 return c

def evaluate(a,x):
 v=F(0)
 for c in a[::-1]:v=v*x+c
 return v

def shift(a,b):return [sum(F(a[j])*comb(j,i)*b**(j-i) for j in range(i,len(a))) for i in range(len(a))]
def pair(a,m):return sum(F(u)*F(v) for u,v in zip(a,m))

def check(m=MOMENTS):
 q=QPOLY;b=THRESHOLD;qq=mul(q,q);Q=pair(qq,m);B=pair([0]+qq,m);qb=evaluate(q,b)
 shifted=shift(q,b)
 assert shifted==[F(7792,27),F(413,3),F(21),F(1)]
 assert all(x>0 for x in shifted)  # q(b+s) positive, strictly increasing, s>=0
 assert Q==82353 and B==439243
 assert qb*qb-Q==F(679927,729) and B-b*Q==27
 assert Q>0 and Q<qb*qb and B>b*Q
 # Control the inequality on real spectra, including repeated eigenvalues.
 rng=random.Random(5918);controls=0
 for n in (1,2,4,18,59):
  for _ in range(40):
   roots=[F(rng.randrange(-32,33),rng.randrange(1,8)) for _ in range(n)]
   mm=[sum(t**j for t in roots) for j in range(8)]
   a=pair(qq,mm);c=pair([0]+qq,mm)
   assert a>=qb*qb or c<=b*a
   controls+=1
 normalized_lower=F(18)*qb*qb/Q
 return {'verified':True,'scope':'Specified seven moments cannot be traces of powers of any real symmetric matrix; not a complete 59-line nonexistence proof',
  'moments':m,'polynomial_ascending':q,'threshold':str(b),'shifted_polynomial_ascending':list(map(str,shifted)),
  'Q':str(Q),'B':str(B),'q_at_threshold':str(qb),'threshold_square':str(qb*qb),
  'square_gap':str(qb*qb-Q),'weighted_tail_gap':str(B-b*Q),
  'necessary_disjunction':{'Q_at_least':str(qb*qb),'or_3B_minus_16Q_at_most':0},
  'equal_weight_quadrature_lower_bound_for_normalized_moments':str(normalized_lower),
  'equal_weight_node_lower_integer':ceil(normalized_lower),'rational_spectrum_controls':controls,
  'uses_characteristic_polynomial_integrality':False,'uses_root_isolation':False}

if __name__=='__main__':print(json.dumps(check(),ensure_ascii=False,indent=2))
