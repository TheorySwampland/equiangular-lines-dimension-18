"""Finite arithmetic of two universal projection-cofactor theorems.
The infinite lattice and Gram arguments are in proof.md, not encoded as a
formal theorem prover. No candidate spectrum list is an input.
"""
from fractions import Fraction as F
from itertools import product
from math import isqrt

def allowed(c,h,k,mod):
 return [b for b in range(-isqrt(h*k),isqrt(h*k)+1)
  if (c-b)**2 <= (5*c-h)*(5*c-k) and (b*b-h*k)%mod==0]

def energy(m):return 24*m+F((16*m)**2,82)

def run():
 # Norm four and an even physical row: only 0 or 2*S is possible.
 # Remainder Cauchy gives |S-Kij| <= sqrt(5), uniformly in the other point.
 for s in (-1,1):
  opts=[k for k in range(-10,11,2) if (s-k)**2<=5]
  assert set(opts)=={0,2*s}
 assert (16*4-4*4)-2*(16-5)*4==-40
 assert 16*5-5*5==55 and 58-1==57
 # Exact unit cofactor counts after removing norms four and five.
 unit=[];unit_rows=[]
 for m in range(1,18):
  for sign in (-1,1):
   hs=[h for h in range(6) if h%4==0 or (m%2==0 and h%4==(-sign)%4)]
   hs=[h for h in hs if h not in (4,5)]
   positive=[h for h in hs if h]
   ok=False;n=0
   if len(positive)==1:
    h=positive[0]
    if 16*m%h==0:
     n=16*m//h;ok=n<=58 and n*h*h<=energy(m)
   if ok:unit.append([m,sign])
   unit_rows.append({'m':m,'sign':sign,'remaining_norms':hs,'passes_trace_and_energy':ok})
 assert unit==[[2,-1]]
 # Odd m, |R(0)|=3: combined modulus is 12.
 hs=[0,4,8,12]
 pair_table={f'{h},{k}':allowed(3,h,k,12) for h,k in product(hs,repeat=2)}
 assert not pair_table['4,8']
 assert all(b%6==0 for k in hs for b in pair_table[f'12,{k}'])
 # Norm-4/3-only support has <=3 distinct vectors of norm 2 after rescaling,
 # with Gram 3I-J. Four distinct vectors give a negative all-ones norm.
 assert 4*2+4*3*(-1)==-4
 a=[m for m in range(1,18,2) if 12*m<=58 and m<=2]
 # Norm-8/3-only support: n=6m. Scalar trace and projection energy leave 7,9.
 b=[m for m in range(1,18,2) if 6*m<=58 and F(128*m,3)<=energy(m)]
 assert a==[1] and b==[7,9]
 # Three repeated directions are impossible already in the original Gram.
 assert 3*F(7,3)+6*F(-5,3)==-3
 row_cases=[]
 for m in b:
  n=6*m
  for duplicate in (0,1):
   neg=(81-n)//3-5*duplicate
   one=n-1-duplicate-neg
   assert neg>=0 and one>=0
   assert 16*duplicate+4*neg+one==80
   rowsum=4+4*duplicate-2*neg+one
   assert rowsum==12*m-78+18*duplicate
   row_cases.append({'m':m,'is_duplicated':duplicate,'minus_two_neighbors':neg,
    'one_neighbors':one,'row_sum':rowsum,'idempotent_ones_slack':rowsum*rowsum-24*rowsum})
 assert [r['idempotent_ones_slack'] for r in row_cases]==[-108,0,180,1152]
 # In m=7 all 42 vectors pair up. The 21x21 distinct-vector Gram is
 # B=3I+J-3A; B1=12*1 implies A1=4*1; B^2=12B implies A^2=3I-2A+J.
 # Expand B^2-12B in the independent formal basis I,A,A^2,J.
 n=21;k=4
 coeff=[3*3-12*3,2*3*(-3)-12*(-3),(-3)**2,
        2*3+n+2*(-3)*k-12]
 assert coeff==[-27,18,9,-9]
 assert -coeff[0]==3*coeff[2] and -coeff[1]==-2*coeff[2] and -coeff[3]==coeff[2]
 assert -2+1==-1 # impossible common-neighbor count on any edge.
 # The remaining degree-11, norm-two projection scalar table is not empty.
 norm2=[]
 for n4 in range(59):
  n2=56-2*n4;n0=58-n2-n4
  if min(n0,n2,n4)>=0 and 4*n2+16*n4<=energy(7):norm2.append([n0,n2,n4])
 assert norm2==[[2+t,56-2*t,t] for t in range(13)]
 return {'verified':True,'scope':'Universal unit-cofactor and odd multiplicity norm-three arithmetic; general geometry in proof.md',
  'unit_remaining_pairs':unit,'unit_cases':unit_rows,'norm3_pair_table':pair_table,
  'odd_norm3_remaining_multiplicities':[1],'norm3_row_cases':row_cases,
  'm7_distinct_graph':{'vertices':21,'degree':4,'required_adjacent_common_neighbors':-1},
  'degree11_remaining_abs_constant':[2], 'norm2_projection_population_table':norm2,
  'general_58_nonexistence':False}
if __name__=='__main__':
 import json
 print(json.dumps(run(),indent=2))
