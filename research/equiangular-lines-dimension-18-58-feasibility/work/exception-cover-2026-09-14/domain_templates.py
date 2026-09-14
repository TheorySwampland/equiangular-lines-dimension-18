"""Domain-specific compositions of the already certified auxiliary function.
A factor can only be declared impossible by explicit degree/trace/square-trace
conditions, the 7/4 bound on its coprime complement, or base exceptions.
"""
from pathlib import Path
from functools import lru_cache
import json,sympy as sp
from auxiliary import library,X
from polynomial import moments
HERE=Path(__file__).resolve().parent
QS=[[1,0],[1,0,-1],[1,0,-2],[1,0,-3],[1,0,-3,0],[1,0,-4,0,2],[1,0,-3,0,1],[1,1,-1],[1,-1,-1],[1,1,-2,-1],[1,-1,-2,1],[1,0,-2,1],[1,0,-2,-1],[1,-1,-3,1,1],[1,1,-3,-1,1]]

@lru_cache(None)
def data(poly):
    P=sp.Poly.from_list(poly,X);out=[]
    for f,e in P.factor_list()[1]:
        f=f.monic();co=tuple(f.all_coeffs());n=f.degree()
        if any(a.q!=1 for a in co):out.append({'nonintegral':True});continue
        co=tuple(map(int,co));s=moments(co,n)
        if n==1:s.append(s[1]**2)
        out.append({'poly':co,'degree':n,'trace':s[1],'square_trace':s[2],'totally_real':f.count_roots(-5,5)==n})
    return out

@lru_cache(None)
def compositions(q):
    p=sp.Poly.from_list(q,X).as_expr();aux=json.loads((HERE/'auxiliary.json').read_text())['polynomials']
    out=[]
    for f in aux:
        F=sp.Poly.from_list(f,X).as_expr().subs(X,p*p)
        out.extend(data(tuple(map(int,sp.Poly(F,X).all_coeffs()))))
    return out

@lru_cache(None)
def can_divide(f_tuple,dom):
    # The tuple is only the polynomial; recompute all mathematical metadata.
    f=sp.Poly.from_list(f_tuple,X);d=f.degree();n,T,Q=dom
    if d>n:return False
    if f_tuple in {tuple(a['polynomial']) for a in library()}:return False
    if f.count_roots(-5,5)!=d:return False
    s=moments(list(f_tuple),d)
    if d==1:s.append(s[1]**2)
    r,t,q=n-d,T-s[1],Q-s[2]
    if r==0:return t==q==0
    return q>=0 and 4*q>7*r and t*t<=r*q and (t*t-q)%2==0

def impossible(f,dom):
    return f.get('nonintegral') or not can_divide(f['poly'],dom)

def additional(domain):
    dom=tuple(domain);rows=[]
    for q in QS:
        mode=-1
        if all(impossible(f,dom) for f in data(tuple(q))):
            mode=0;adj=[]
            for v in (-1,1):
                qq=list(q);qq[-1]+=v;adj.extend(data(tuple(qq)))
            if all(impossible(f,dom) for f in adj):mode=1
        if all(impossible(f,dom) for f in compositions(tuple(q))):mode=2
        if mode>=0:rows.append({'q':q,'mode':mode})
    return rows

if __name__=='__main__':
    import time
    t=time.monotonic()
    for dom in [(11,1,21),(10,1,21)]:print(dom,additional(dom),'seconds',time.monotonic()-t,flush=True)
