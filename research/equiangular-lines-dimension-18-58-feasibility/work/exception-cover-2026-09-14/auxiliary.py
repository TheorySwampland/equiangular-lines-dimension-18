"""Reverify the pinned global-transfer auxiliary function in exact rationals.
The bound is inherited, not claimed as a new inequality. JSON contains only
integer polynomials, positive rational weights and rational isolating boxes.
"""
from fractions import Fraction as F
from pathlib import Path
import sys,json
from functools import lru_cache
import sympy as sp
HERE=Path(__file__).resolve().parent
from polynomial import moments,multiply,power
from rational_log import log_bounds
X=sp.Symbol('x')

def interval(p,a,b):
    lo=hi=F(p[0])
    for c in p[1:]:
        v=(lo*a,lo*b,hi*a,hi*b);lo=min(v)+c;hi=max(v)+c
    return lo,hi

def log_scaled(x):
    x=F(x);k=0
    while x<1:x*=2;k-=1
    while x>2:x/=2;k+=1
    l,u=log_bounds(x,60);a,b=log_bounds(F(2),60)
    return (l+k*a,u+k*b) if k>=0 else (l+k*b,u+k*a)

def verify():
    data=json.loads((HERE/'auxiliary.json').read_text());den=data['weight_denominator']
    ps=[sp.Poly.from_list(p,X) for p in data['polynomials']]
    total=sp.prod(p.as_expr() for p in ps)
    num=sp.Poly(den*total-sum(w*sp.div(sp.Poly(total,X),p)[0].as_expr()*p.diff().as_expr() for p,w in zip(ps,data['weights_numerator'])),X)
    assert list(map(int,num.all_coeffs()))==data['derivative_numerator']
    assert all(w>0 for w in data['weights_numerator'])
    bounds=[];end=F(0)
    for iv in data['critical_intervals']:
        a,b=map(F,iv);assert end<a<b;end=b
        assert num.eval(sp.Rational(a.numerator,a.denominator))*num.eval(sp.Rational(b.numerator,b.denominator))<0
        lo=a
        for p,w in zip(data['polynomials'],data['weights_numerator']):
            l,u=interval(p,a,b);assert l*u>0
            _,logu=log_scaled(max(abs(l),abs(u)));lo-=F(w,den)*logu
        assert lo>F(7,4);bounds.append(int(lo*10**12))
    assert len(bounds)==num.degree()==22
    return {'critical_points':len(bounds),'lower_bounds':bounds,'bound':'7/4','inherited':True}

@lru_cache(None)
def library():
    data=json.loads((HERE/'auxiliary.json').read_text());lib={}
    for p in data['polynomials']:
        f=sp.Poly.from_list(p,X).as_expr().subs(X,X**2)
        for q,m in sp.Poly(f,X).factor_list()[1]:
            assert q.LC()==1 and q.is_irreducible
            co=tuple(map(int,q.all_coeffs()));n=q.degree();ss=moments(list(co),n)
            for k in range(n+1,19):ss.append(-sum(co[i]*ss[k-i] for i in range(1,n+1)))
            assert q.count_roots(-5,5)==n
            lib[co]={'polynomial':list(co),'degree':n,'trace':ss[1],'square_trace':ss[2],'moments':ss}
    return sorted(lib.values(),key=lambda r:(r['degree'],r['polynomial']))

if __name__=='__main__':
    v=verify();print('VERIFIED',v['critical_points'],min(v['lower_bounds'])/10**12)
    L=library();print('FACTORS',len(L));print(json.dumps(L,indent=2))
