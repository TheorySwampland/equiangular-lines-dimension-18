"""Complete root-free exclusion of (-5)^40, 11^16, 12 +/- sqrt(41).

The only inputs are its integer characteristic factors. No algebraic roots,
old deletion table, numerical optimizer or integer-spectrum assumption is used.
"""
from math import isqrt
from fractions import Fraction as F
from itertools import combinations
from exact import *

def norm_form(poly):
 a=poly[:]
 if any(a[k]%2 for k in range(1,len(a),2)):return False
 h=[a[k]%2 for k in range(0,len(a),2)]
 return all(v%4==0 for v in sub(a,mul([-1,2],mul(h,h))))

def compositions(n,k):
 if k==1:
  yield (n,);return
 for a in range(1,n-k+2):
  for tail in compositions(n-a,k-1):yield (a,)+tail

def low_distinct_classification():
 integer=[]
 for k in (1,2,3):
  for roots in combinations(range(-4,5),k):
   for ms in compositions(18,k):
    if sum(r*m for r,m in zip(roots,ms))==1 and sum(r*r*m for r,m in zip(roots,ms))==21:integer.append([list(roots),list(ms)])
 assert integer==[[[-4,0,1],[1,12,5]],[[-2,-1,1],[1,7,10]],[[-1,1,2],[9,8,1]]]
 noninteger=[]
 # P=(t-a)^l (t^2-s*t+b)^m, l+2m=18. A pure cubic power
 # would have multiplicity 6, incompatible with total trace 1.
 for m in range(1,10):
  ell=18-2*m
  for a in range(-4,5):
   if ell==0:continue # m=9 would divide the trace 1.
   if (1-ell*a)%m or (21-ell*a*a)%m:continue
   tr=(1-ell*a)//m;sq=(21-ell*a*a)//m
   if sq<3 or (tr*tr-sq)%2:continue
   b=(tr*tr-sq)//2;disc=tr*tr-4*b
   if disc<=0 or isqrt(disc)**2==disc:continue
   noninteger.append({'linear_root':a,'linear_mult':ell,'quadratic':[b,-tr,1],'quadratic_mult':m})
 assert noninteger==[{'linear_root':0,'linear_mult':16,'quadratic':[-10,-1,1],'quadratic_mult':1}]
 return {'integer_patterns':integer,'noninteger_patterns':noninteger,'total':4,'scope':'Entire basic moment domain with <=3 distinct roots of P, equivalently <=4 distinct Seidel eigenvalues. Three integer cases are excluded by inherited proofs, not re-proved here.'}

def run():
 q=[-10,-1,1];f=mul([0,1],mul([8,1],q));assert f==[0,-80,-18,7,1]
 # D=(t+8)^39 t^15 has residue t^54 modulo 4.
 D=mul(power([8,1],39),[0]*15+[1]);assert [c%4 for c in D]==[0]*54+[1]
 types=[];matrices=[];box=range(-1024,1025)
 for a in box:
  h=[a,-24,3,2]
  if not norm_form([0]*54+h):continue
  if not psd(bezout(f,h)):continue
  types.append(a);M=row_gram(f,h);assert psd(M) and M[-1][-1]==57;matrices.append(M)
 expected=[a for a in range(-47,1) if a%4 in (0,3)]
 assert types==expected and len(types)==24
 # Different direct proof of the interlacing interval using Q at rational
 # integers and the exact quadratic relation; no rounded sqrt(41) involved.
 assert 6*6<41<7*7
 target=scale(add(add(scale(exact_div(f,[8,1]),40),scale(exact_div(f,[0,1]),16)),mul(exact_div(f,q),derivative(q))),2)
 assert target==[-2560,-1392,174,116]
 # Without type a=-45 the sum of all 58 constants would be >=58*(-44).
 assert types[0]==-45 and types[1]==-44 and -2560<58*(-44)
 square_norm_candidates=[];square_remainder_candidates=[];records=[]
 for a in types:
  A=5*a+260;B=a+56 # (t+5)(t+a+50) modulo t^2-t-10.
  assert divmod_poly(mul([5,1],[a+50,1]),q)[1]==[A,B]
  norm=A*A+A*B-10*B*B;assert norm>=0;r=isqrt(norm)
  rec={'constant':a,'norm':int(norm),'integer_square_norm':r*r==norm}
  if r*r==norm:
   square_norm_candidates.append(a)
   candidates=[F(2*A+B+sign*2*r,41) for sign in (-1,1)]
   rec['candidate_u_squared']=list(map(str,candidates))
   # A square in Z[t]/q has square root u*t+v with u,v integers.
   if any(z.denominator==1 and z>=0 and isqrt(int(z))**2==z for z in candidates):square_remainder_candidates.append(a)
  records.append(rec)
 assert square_norm_candidates==[-45,-41]
 assert square_remainder_candidates==[-45]
 # Hence every point adjacent to a forced a=-45 point has the same type.
 assert 58*(-45)!=-2560
 # Exact ordinary-deletion witness: the new obstruction is genuinely beyond
 # the single-deletion moment and congruence conditions.
 assert -45 in types and -40 in types
 weights={-45:48,-40:10}
 assert sum(weights.values())==58 and sum(a*w for a,w in weights.items())==-2560
 return {'verified':True,'seidel_polynomial_factors':'(x+5)^40 (x-11)^16 (x^2-24*x+103)','basic_polynomial_factors':'t^16(t^2-t-10)','deletion_box_points':len(box),'deletion_types':types,'ordinary_deletion_integer_witness':{str(k):str(v) for k,v in weights.items()},'forced_type':-45,'simple_factor_square_checks':records,'permitted_neighbor_types':square_remainder_candidates,'forced_constant_sum':58*(-45),'required_constant_sum':-2560,'whole_noninteger_parent_excluded':True,'new_integer_parent_exclusions':0,'low_distinct_classification':low_distinct_classification()}

if __name__=='__main__':
 import json
 print(json.dumps(run(),indent=2))
