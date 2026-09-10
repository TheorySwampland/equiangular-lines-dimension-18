"""Exact normalized-derivative prefix enumeration, stopping before full spectra.

Integer coefficients; outward rational interval bounds; every retained prefix
is independently checked by real-root isolation with multiplicities. This
experiment intentionally stops at degree 6 or 7, not degree 17.
"""
from pathlib import Path
import json,math,time,itertools
from fractions import Fraction as F
import sympy as s
P=Path(__file__).resolve().parent;x=s.symbols('x');N=17

def normalized(prefix):
 d=len(prefix)-1
 return s.Poly(sum(int(a)*math.comb(N-j,d-j)*x**(d-j) for j,a in enumerate(prefix)),x)

def interval_eval(co,iv):
 lo,hi=map(F,iv);a=b=F(0)
 for v in co:
  q=[a*lo,a*hi,b*lo,b*hi];a=min(q)+int(v);b=max(q)+int(v)
 return a,b

def extensions(prefix):
 d=len(prefix)-1;Q=normalized(prefix)
 roots=Q.intervals(eps=s.Rational(1,10**16))
 if sum(m for _,m in roots)!=d:return []
 U=normalized(prefix+[0]);lower=[];upper=[];i=0
 for (a,b),mult in roots:
  lo,hi=interval_eval(U.all_coeffs(),(a,b));bound=(-hi,-lo)
  for _ in range(mult):
   i+=1
   (lower if (d+1-i)%2==0 else upper).append(bound)
 L=max(v[0] for v in lower);U0=min(v[1] for v in upper)
 return list(range(math.ceil(L),math.floor(U0)+1))

def patterns():
 out=set()
 for bits in itertools.product(range(2),repeat=8):
  h=list(bits)+[1];a=[0]*18
  for i in range(9):
   for j in range(9):a[i+j]+=h[i]*h[j];a[i+j+1]+=2*h[i]*h[j]
  out.add(tuple(v%4 for v in a[::-1]))
 return out

def enumerate_prefix(T=18214,stop=6):
 st=time.monotonic();pat=patterns();prefix=[2,-7,-4,18257-T]
 levels={3:[prefix]};counts={3:1}
 for d in range(4,stop+1):
  valid={a[:d+1] for a in pat};out=[]
  for pre in levels[d-1]:
   for a in extensions(pre):
    cur=pre+[a]
    if tuple(v%4 for v in cur) not in valid:continue
    # This exact test also handles repeated roots and conservative boundaries.
    if sum(m for _,m in normalized(cur).intervals())==d:out.append(cur)
  levels[d]=out;counts[d]=len(out)
  print('degree',d,'count',len(out),'seconds',time.monotonic()-st,flush=True)
 result={'T':T,'stop_degree':stop,'complete_for_stated_prefix_scope':True,'scope':'Degree-17 F prefix, fixed first four coefficients, all normalized derivatives through stop degree real rooted, and extendable to the same-root modulo-4 form. NOT complete spectra or line configurations.','counts':counts,'prefixes':levels[stop],'seconds':time.monotonic()-st}
 (P/f'prefix-T{T}-d{stop}.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--T',type=int,default=18214);p.add_argument('--stop',type=int,default=6);a=p.parse_args();enumerate_prefix(a.T,a.stop)
