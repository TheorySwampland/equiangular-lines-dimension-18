from fractions import Fraction as F
from itertools import combinations,product
from math import isqrt,prod
import json
from pathlib import Path

def pairs(c,h,k,mod):
 return [b for b in range(-isqrt(h*k),isqrt(h*k)+1) if (c-b)**2 <= (5*c-h)*(5*c-k) and (b*b-h*k)%mod==0]

def row_test(c,h,bs):
 # inequalities for the exact convex hull of (b,b^2), plus range.
 n=57;s=11*h;q=16*c*h-h*h
 if not bs:return False
 if not n*bs[0]<=s<=n*bs[-1]:return False
 if q>(bs[0]+bs[-1])*s-n*bs[0]*bs[-1]:return False
 return all(q-(a+b)*s+n*a*b>=0 for a,b in zip(bs,bs[1:]))

def cliques(c,m,sign,mod):
 hs=[h for h in range(5*c+1) if h%4==0 or (m%2==0 and h%4==(-sign)%4)]
 edges={(a,b):pairs(c,a,b,mod) for a,b in product(hs,repeat=2)}
 out=set()
 for mask in range(1,1<<len(hs)):
  H=[v for i,v in enumerate(hs) if mask>>i&1]
  if any(not edges[a,b] for a,b in combinations(H,2)):continue
  while True:
   G=[h for h in H if h==0 or row_test(c,h,sorted(set(b for k in H for b in edges[h,k])))]
   if H==G:break
   H=G
  if H:out.add(tuple(H))
 return [list(H) for H in sorted(out) if not any(set(H)<set(J) for J in out)]

def populations(c,m,H):
 # Complete exact recursion for <=5 norm types.
 target=16*c*m;Q=24*m*c*c+F((16*c*m)**2,82)
 ans=[]
 def rec(i,n,s,q,v):
  if q>Q:return
  if not H[i]*n<=target-s<=H[-1]*n:return
  if i==len(H)-1:
   h=H[i]
   if s+n*h==target and q+n*h*h<=Q:ans.append(v+[n])
   return
  for k in range(n+1):rec(i+1,n-k,s+k*H[i],q+k*H[i]**2,v+[k])
 if H:rec(0,58,0,0,[])
 return ans

def run():
 out=[]
 for c in (1,2,3):
  for m in range(1,18):
   for sign in (-1,1):
    if c==3:mod=12
    else:mod=4
    cs=cliques(c,m,sign,mod);ans=[]
    for H in cs:
     ps=populations(c,m,H)
     if ps:ans.append({'norm_numerators':H,'populations':ps})
    if ans:print(c,m,sign,[(a['norm_numerators'],len(a['populations'])) for a in ans],flush=True)
    out.append({'c':c,'m':m,'sign':sign,'modulus':mod,'cliques_after_row_test':cs,'surviving':ans})
 Path(__file__).with_name('norm-probe.json').write_text(json.dumps(out,indent=2)+'\n')
 return out
if __name__=='__main__':run()
