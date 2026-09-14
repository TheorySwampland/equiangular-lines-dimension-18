"""Rebuild the complete low-degree, square-trace<=12 irreducible library.
Adapted from remote small-norm-2026-09-11/low_exact.py, blob
f013aea88aa1331a67810763717ac951e4a40304; tightened budget, no cached factors.
"""
from math import isqrt
from functools import lru_cache
import time

def ev(p,t):
    v=0
    for c in p:v=v*t+c
    return v

def divisors(n):
    n=abs(n);assert n
    return sorted({s*d for d in range(1,isqrt(n)+1) if n%d==0 for d in (d,n//d) for s in (-1,1)})

def reducible(p):
    ds=divisors(p[-1])
    if any(ev(p,t)==0 for t in ds):return True
    if len(p)==4:return False
    _,a,b,c,d=p
    for v in ds:
        z=d//v
        if z!=v:
            num=c-a*v;den=z-v
            if num%den:continue
            u=num//den;w=a-u
            if u*w+v+z==b:return True
        elif c==a*v:
            delta=a*a-4*(b-2*v)
            if delta>=0 and isqrt(delta)**2==delta and (a+isqrt(delta))%2==0:return True
    return False

def disc4(a,b,c,d):
    return (256*d**3-192*a*c*d*d-128*b*b*d*d+144*b*c*c*d-27*c**4
        +144*a*a*b*d*d-6*a*a*c*c*d-80*a*b*b*c*d+18*a*b*c**3
        +16*b**4*d-4*b**3*c*c-27*a**4*d*d+18*a**3*b*c*d
        -4*a**3*c**3-4*a*a*b**3*d+a*a*b*b*c*c)

@lru_cache(None)
def library(bound=12):
    ps={(1,-r) for r in range(-isqrt(bound),isqrt(bound)+1)};boxes={2:0,3:0,4:0}
    for degree in (2,3,4):
        for Q in range(1,bound+1):
            for a in range(-isqrt(degree*Q),isqrt(degree*Q)+1):
                if a*a>=degree*Q or (a*a-Q)%2:continue
                b=(a*a-Q)//2
                if degree==2:
                    boxes[2]+=1;delta=a*a-4*b
                    if delta>0 and isqrt(delta)**2!=delta:ps.add((1,a,b))
                elif degree==3:
                    B=isqrt(Q**3//27)
                    for c in range(-B,B+1):
                        boxes[3]+=1
                        if not c:continue
                        delta=a*a*b*b-4*b**3-4*a**3*c-27*c*c+18*a*b*c
                        if delta<=0:continue
                        p=(1,a,b,c)
                        if not reducible(p):ps.add(p)
                else:
                    C=isqrt(Q**3//4);D=Q*Q//16
                    for c in range(-C,C+1):
                        p1=-a;p3=-a*Q+a*b-3*c
                        for d in range(-D,D+1):
                            boxes[4]+=1
                            if not d:continue
                            p4=-a*p3-b*Q-c*p1-4*d
                            H3=(4*Q-p1*p1)*p4-4*p3*p3+2*p1*Q*p3-Q**3
                            if H3<=0 or disc4(a,b,c,d)<=0:continue
                            p=(1,a,b,c,d)
                            if not reducible(p):ps.add(p)
    return sorted(ps,key=lambda p:(len(p),p)),boxes

if __name__=='__main__':
    start=time.monotonic();L,b=library();print('LOW',len(L),[sum(len(f)==k+1 for f in L) for k in range(1,5)],b,'seconds',time.monotonic()-start)
