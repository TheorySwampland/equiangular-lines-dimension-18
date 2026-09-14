"""Independent rational polynomial helpers and exact derivative-tree handoffs.

Coefficient lists are descending. Matrices use Fraction; root isolation is
SymPy's exact rational isolation, not the C++ dyadic / floating proposal path.
"""
from __future__ import annotations
from fractions import Fraction as F
from math import comb,gcd,lcm,ceil,floor
import time
import sympy as sp
X=sp.Symbol('x')


def multiply(a,b):
    c=[0]*(len(a)+len(b)-1)
    for i,u in enumerate(a):
        for j,v in enumerate(b):c[i+j]+=u*v
    return c


def power(a,k):
    b=[1]
    for _ in range(k):b=multiply(b,a)
    return b


def divides(a,b):
    if len(a)>len(b):return False
    r=list(b)
    for i in range(len(b)-len(a)+1):
        z=r[i]
        for j,c in enumerate(a):r[i+j]-=z*c
    return not any(r)


def moments(pre,n):
    s=[n]
    for k in range(1,len(pre)):
        s.append(-k*pre[k]-sum(pre[i]*s[k-i] for i in range(1,k)))
    return s


def quotient_prefix(pre,ff,d):
    r=[1]
    for k in range(1,min(len(pre)-1,d)+1):
        r.append(pre[k]-sum(ff[i]*r[k-i] for i in range(1,min(k,len(ff)-1)+1)))
    if d<len(pre) and multiply(ff,r)[:len(pre)]!=pre:return None
    return r


def real_poly(p):
    f=sp.Poly.from_list(p,X)
    if f.degree()==0:return True
    if f.eval(-5)==0 or f.eval(5)==0:return False
    return sum(m for (a,b),m in f.intervals() if a>-5 and b<5)==f.degree() if f.degree()==1 else f.count_roots(-5,5)==f.sqf_part().degree()


def psd_witness(A):
    n=len(A);M=[[F(x) for x in row] for row in A];U=[[F(i==j) for j in range(n)] for i in range(n)]
    def cert(v):
        den=lcm(*(x.denominator for x in v));v=[int(x*den) for x in v];g=gcd(*v);v=[x//g for x in v]
        assert sum(v[i]*A[i][j]*v[j] for i in range(n) for j in range(n))<0
        return v
    for k in range(n):
        q=M[k][k]
        if q<0:return cert(U[k])
        if not q:
            for j in range(k+1,n):
                b=M[k][j]
                if b:
                    t=(abs(M[j][j])+1)/(2*b)
                    return cert([a-t*c for a,c in zip(U[j],U[k])])
            continue
        old=list(M[k])
        for i in range(k+1,n):
            U[i]=[a-old[i]*b/q for a,b in zip(U[i],U[k])]
            for j in range(i,n):M[j][i]=M[i][j]=M[i][j]-old[i]*old[j]/q
    return None


def reject(pre,n):
    s=moments(pre,n);k=(len(s)-1)//2
    mats=[('H',[[s[i+j] for j in range(k+1)] for i in range(k+1)])]
    k=(len(s)-2)//2
    for name,sign in [('upper',-1),('lower',1)]:
        mats.append((name,[[5*s[i+j]+sign*s[i+j+1] for j in range(k+1)] for i in range(k+1)]))
    for name,A in mats:
        v=psd_witness(A)
        if v is not None:return {'matrix':name,'vector':v,'value':sum(v[i]*A[i][j]*v[j] for i in range(len(v)) for j in range(len(v)))}
    return None


def children(n,pre):
    j=len(pre)-1
    if not 2<=j<=n:raise ValueError('invalid derivative prefix')
    cur=[a*comb(n-i,j-i) for i,a in enumerate(pre)]
    p=sp.Poly.from_list(cur,X,domain=sp.QQ)
    if not real_poly(cur):return {'kind':'reject','reason':'nonreal_or_outside_support'}
    if j==n:return {'kind':'leaf'}
    k=j+1;U=[a*comb(n-i,k-i) for i,a in enumerate(pre)]+[0]
    h=sp.gcd(p,p.diff()).sqf_part()
    if h.degree()>0:
        r=sp.Poly.from_list(U,X,domain=sp.QQ).rem(h)
        if r.degree()>0:return {'kind':'reject','reason':'inconsistent_repeated_root'}
        a=-r.eval(0)
        if a.q!=1:return {'kind':'reject','reason':'noninteger_forced_constant'}
        return {'kind':'split','lo':int(a),'hi':int(a),'reason':'repeated_root'}
    lows=[];ups=[]
    for i,((a,b),mult) in enumerate(p.intervals(eps=sp.Rational(1,10**14)),1):
        assert mult==1;a=F(a);b=F(b);lo=hi=F(U[0])
        for c in U[1:]:
            vv=[lo*a,lo*b,hi*a,hi*b];lo=min(vv)+c;hi=max(vv)+c
        if (k-i)%2==0:lows.append(ceil(-hi))
        else:ups.append(floor(-lo))
    L=max(lows);R=min(ups)
    return {'kind':'split','lo':L,'hi':R,'reason':'critical_interval'} if L<=R else {'kind':'reject','reason':'empty_interval'}


def exact_finish(n,pre,cuts=(),budget=100000,seconds=30):
    pending=[list(pre)];leaves=[];events=[];retained=set();cuts=set(map(tuple,cuts));start=time.monotonic()
    while pending and len(events)<budget and time.monotonic()-start<seconds:
        p=pending[-1]
        hit=next((tuple(p[:j]) for j in range(3,len(p)+1) if tuple(p[:j]) in cuts),None)
        if hit is not None:
            pending.pop();retained.add(hit);continue
        result=children(n,p);pending.pop();events.append({'prefix':p,**result})
        if result['kind']=='leaf':leaves.append(p)
        elif result['kind']=='split':pending.extend(p+[a] for a in range(result['hi'],result['lo']-1,-1))
    return {'input':pre,'leaves':leaves,'open':pending,'retained_cuts':sorted(retained),'events':events,'complete_outside_cuts':not pending}
