"""Necessary COMMON square-class conditions for rank-one conjugate projectors.

For a simple irreducible factor q, h_i(alpha)*h_j(alpha) must be a square
in Q(alpha). Therefore their integer field norms have a square product.
Only this necessary norm test is used: passing does NOT prove a field square.
"""
from __future__ import annotations
from math import isqrt
from fractions import Fraction as F
import sympy as sp
from deletion import X,configuration

def determinant(A):
    A=[r[:] for r in A];n=len(A);prev=1;sg=1
    for k in range(n-1):
        if A[k][k]==0:
            z=next((i for i in range(k+1,n) if A[i][k]),None)
            if z is None:return 0
            A[k],A[z]=A[z],A[k];sg=-sg
        p=A[k][k]
        for i in range(k+1,n):
            for j in range(k+1,n):
                v,r=divmod(A[i][j]*p-A[i][k]*A[k][j],prev)
                if r:raise ValueError('Nonexact Bareiss division')
                A[i][j]=v
        prev=p
        for i in range(k+1,n):A[i][k]=0
    return sg*A[-1][-1]

def norm_function(q):
    q=list(map(int,q));d=len(q)-1
    def shift(v):
        top=v[-1];return [0,*v[:-1]] if not top else [a-top*b for a,b in zip([0,*v[:-1]],reversed(q[1:]))]
    basis=[]
    for k in range(d):
        v=[int(i==k) for i in range(d)];columns=[]
        for j in range(d):columns.append(v);v=shift(v)
        basis.append(list(map(list,zip(*columns))))
    def norm(p):
        v=[0]*d
        for a in p:v=shift(v);v[0]+=int(a)
        M=[[sum(v[k]*basis[k][i][j] for k in range(d)) for j in range(d)] for i in range(d)]
        return determinant(M)
    return norm

def norm_groups(norms):
    reps=[];groups=[]
    for v in norms:
        if not v:groups.append(-1);continue
        hits=[i for i,r in enumerate(reps) if v*r>=0 and isqrt(v*r)**2==v*r]
        if len(hits)>1:raise ValueError('Duplicate norm class')
        if hits:groups.append(hits[0])
        else:groups.append(len(reps));reps.append(v)
    return groups,reps

def joint_configuration(record,basic,*,max_supports=10000):
    if not record['complete']:return {'status':'OPEN_DECK'}
    if not record['deck']:return {'status':'EXCLUDED_EMPTY_DECK','branches':[]}
    P=sp.Poly.from_list(basic,X)
    factors=[q for q,m in P.factor_list()[1] if m==1]
    entries=[];supports={tuple(range(len(record['deck']))):[]}
    for q in factors:
        norm=norm_function(q.all_coeffs());norms=[norm(h) for h in record['deck']]
        groups,reps=norm_groups(norms);entries.append({'factor':list(map(int,q.all_coeffs())),'norms':norms,'groups':groups,'representatives':reps})
        following={}
        for support,choices in supports.items():
            present=sorted({groups[i] for i in support if groups[i]>=0})
            # At least one line has nonzero projection on this eigenspace.
            for c in present:
                sub=tuple(i for i in support if groups[i] in (-1,c))
                following.setdefault(sub,choices+[c])
        supports=following
        if len(supports)>max_supports:
            return {'status':'OPEN_CLASS_FRONTIER','factors':entries,'support_count':len(supports),'supports':[{'indices':list(a),'choices':b} for a,b in supports.items()]}
    branches=[];all_closed=True
    for support,choices in sorted(supports.items()):
        child=dict(record,deck=[record['deck'][i] for i in support]);test=configuration(child)
        branches.append({'indices':list(support),'choices':choices,'certificate':test})
        if not test['status'].startswith('EXCLUDED'):all_closed=False
    return {'status':'EXCLUDED_JOINT_NORM' if all_closed else 'NECESSARY_CONFIGURATION_REMAINS','factors':entries,'branches':branches,'support_count':len(supports)}
