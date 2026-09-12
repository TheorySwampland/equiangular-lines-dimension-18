"""Exact seven-point coefficient generator for a finite-model witness.

Uses complete switching orbits, exact marginal probabilities, and rooted
Gram kernels. No-six is a structural hypothesis; unit vectors are excluded
only by the separately proved odd-unit obstruction.
"""
from pathlib import Path
import sys, json, time, pickle, math
from fractions import Fraction as F
from itertools import product, combinations
from functools import lru_cache
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'five-clique-2026-09-12'))
from model import classes, matrix, encode, append, inverse, negative_cliques, psd_rank

@lru_cache(None)
def marginals(top=7):
    reps=classes(top)[0];out={}
    for m in (4,5,6,7):
        rp,sz,lab=classes(m)
        for i in range(len(rp)):out[m,i]=[F(0)]*len(reps)
        for j,r in enumerate(reps):
            S=matrix(top,r)
            for I in combinations(range(top),m):
                c=lab[encode([[S[a][b] for b in I] for a in I])]
                out[m,c][j]+=F(1,math.comb(top,m)*sz[c])
    return out

def density(S):
    n=len(S);return marginals()[n,classes(n)[2][encode(S)]]

@lru_cache(None)
def geometry(k,anchor):
    S=matrix(k,anchor)
    Gi=inverse([[5*int(i==j)+S[i][j] for j in range(k)] for i in range(k)])
    ts=[[1]+list(v) for v in product((1,-1),repeat=k-1)]
    proj=[[sum(F(u[i]*v[j],5)*Gi[i][j] for i in range(k) for j in range(k)) for v in ts] for u in ts]
    ns=[1-proj[i][i] for i in range(len(ts))]
    return S,ts,proj,ns

def kernel(deg,t,a,b,dimension):
    if deg==0:return F(1)
    if deg==1:return t
    if deg==2:return (dimension*t*t-a*b)/(dimension-1)
    if deg==3:return ((dimension+2)*t**3-3*a*b*t)/(dimension-1)
    raise ValueError(deg)

def make(N=58,maxdeg=2):
    t0=time.monotonic();nv=len(classes(7)[0]);out={}
    for k in (4,5):
        for anchor in classes(k)[0]:
            S,ts,pr,ns=geometry(k,anchor);n=len(ts);c=N-k
            mass=density(S);mu=[density(append(S,u)) for u in ts]
            pairs={(i,j,s):density(append(S,u,v,s)) for i,u in enumerate(ts) for j,v in enumerate(ts) for s in (1,-1)}
            for degree in range(maxdeg+1):
                off=int(degree==0);dim=n+off
                B=[[[F(0) for j in range(dim)] for i in range(dim)] for v in range(nv)]
                if off:
                    for v in range(nv):
                        B[v][0][0]=mass[v]
                        for i in range(n):B[v][0][i+1]=B[v][i+1][0]=mu[i][v]
                for i in range(n):
                    for v in range(nv):B[v][i+off][i+off]+=mu[i][v]*ns[i]**degree/c
                    for j in range(n):
                        for s in (1,-1):
                            coeff=F(c-1,c)*kernel(degree,F(s,5)-pr[i][j],ns[i],ns[j],18-k)
                            if not coeff:continue
                            row=pairs[i,j,s]
                            for v in range(nv):
                                if row[v]:B[v][i+off][j+off]+=row[v]*coeff
                out[k,anchor,degree]=B
    return out

