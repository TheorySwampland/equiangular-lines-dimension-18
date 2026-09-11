"""Certified derivative-tree enumeration of squarefree real integer polynomials.

Floating roots propose rational brackets only. Exact integer signs and degree
certify coverage; exact SymPy isolation is the fallback. Repeated derivative
roots cannot occur in a squarefree all-real completion.
"""
from fractions import Fraction as F
from math import comb,ceil,floor,isfinite
import numpy as np
import sympy as sp
import json,time,argparse
from pathlib import Path
X=sp.Symbol('x'); DEN=1<<30

def value(p,num,den=1):
    y=p[0];d=den
    for a in p[1:]: y=y*num+a*d;d*=den
    return y

def bracket(p):
    d=len(p)-1
    if d>=2 and p[-1]==0 and p[-2]==0:return None,False
    roots=np.roots(p)
    good=all(abs(z.imag)<1e-7 and isfinite(z.real) for z in roots)
    if good:
        centers=sorted(round(z.real*DEN) for z in roots)
        for rad in (4,64,1024,16384):
            ends=[(c-rad,c+rad) for c in centers]
            if any(b>=c for (a,b),(c,e) in zip(ends,ends[1:])):continue
            if all(value(p,a,DEN)*value(p,b,DEN)<0 for a,b in ends):
                return ends,False
    intervals=sp.Poly.from_list(p,X).intervals(eps=sp.Rational(1,DEN))
    if sum(mult for iv,mult in intervals)!=d or any(mult!=1 for iv,mult in intervals):return None,True
    return [(int(sp.floor(a*DEN)),int(sp.ceiling(b*DEN))) for (a,b),mult in intervals],True

def integer_critical_bounds(p,ab):
    # Both bounds have common denominator DEN**degree; no rounded arithmetic.
    a,b=ab;lo=hi=p[0];dp=1
    for c in p[1:]:
        dp*=DEN
        vs=(lo*a,lo*b,hi*a,hi*b);lo=min(vs)+c*dp;hi=max(vs)+c*dp
    return lo,hi,dp

def enum(n,T,Q,out):
    assert (T*T-Q)%2==0
    start=time.monotonic();nodes=[0]*(n+1);bad=[0]*(n+1);fall=[0]*(n+1);leaves=[];allrr=[]
    def dfs(pre):
        j=len(pre)-1;nodes[j]+=1
        cur=[a*comb(n-i,j-i) for i,a in enumerate(pre)]
        rr,fb=bracket(cur);fall[j]+=int(fb)
        if rr is None:bad[j]+=1;return
        if j==n:
            allrr.append(pre[:])
            if sp.Poly.from_list(pre,X).is_irreducible:leaves.append(pre[:])
            return
        k=j+1;U=[a*comb(n-i,k-i) for i,a in enumerate(pre)]+[0]
        lows=[];ups=[]
        for i,iv in enumerate(rr,1):
            lo,hi,dp=integer_critical_bounds(U,iv)
            if (k-i)%2==0:lows.append(-(hi//dp))
            else:ups.append((-lo)//dp)
        L=max(lows);R=min(ups)
        for a in range(L,R+1):dfs(pre+[a])
        if j==3: print(n,T,Q,'prefix',pre,'nodes',sum(nodes),'leaf',len(leaves),'s',round(time.monotonic()-start,2),flush=True)
    dfs([1,-T,(T*T-Q)//2])
    ans={'degree':n,'trace':T,'square_trace':Q,'scope':'Complete irreducible monic totally real polynomials for specified first three coefficients','complete':True,'nodes':nodes,'nonreal_or_repeated':bad,'exact_isolation_fallbacks':fall,'squarefree_real_count':len(allrr),'irreducible_count':len(leaves),'polynomials':sorted(leaves),'seconds':time.monotonic()-start}
    Path(out).write_text(json.dumps(ans,indent=2)+'\n');print({k:v for k,v in ans.items() if k!='polynomials'},flush=True)
    return ans
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('n',type=int);ap.add_argument('T',type=int);ap.add_argument('Q',type=int);ap.add_argument('--out',default='factors.json');a=ap.parse_args();enum(a.n,a.T,a.Q,a.out)
