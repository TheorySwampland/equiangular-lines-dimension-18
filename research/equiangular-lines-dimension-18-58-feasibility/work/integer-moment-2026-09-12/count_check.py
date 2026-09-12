"""Exact certification of all Z-linear orbit-count two-consecutive-root cuts.

No LLL or floating point is used for verification.  A supplied unimodular
basis is checked, then ALL vectors in a rational covariance ellipsoid of
radius squared 1/4 are enumerated by exact LDL recursion.  Vectors outside
this ellipsoid automatically satisfy the specified family of inequalities.
This does not characterize the full multivariate integer moment polytope.
"""
from fractions import Fraction as F
from itertools import product
from math import isqrt
from pathlib import Path
import json
from exact_model import geometry, load_probabilities


def matmul(A,B):
    return [[sum(x*y for x,y in zip(a,b)) for b in zip(*B)] for a in A]


def determinant(A):
    A=[list(map(F,row)) for row in A]; n=len(A); d=F(1)
    for k in range(n):
        p=next((j for j in range(k,n) if A[j][k]),None)
        if p is None:return F(0)
        if p!=k:A[p],A[k]=A[k],A[p]; d=-d
        a=A[k][k];d*=a
        for i in range(k+1,n):
            b=A[i][k]/a
            for j in range(k+1,n):A[i][j]-=b*A[k][j]
    return d


def orbit_moments(p,q):
    _,types,_,_,_,maps=geometry()
    groups=sorted({tuple(sorted({mp[i] for mp in maps})) for i in range(len(types))})
    ids={i:k for k,g in enumerate(groups) for i in g}
    assert len(groups)==10 and len(ids)==104
    mu=[49*sum(p[i] for i in g) for g in groups]
    M=[[F(0) for _ in groups] for _ in groups]
    for i,a in enumerate(mu):M[i][i]=a
    for (i,j,s),v in q.items():
        a,b=ids[i],ids[j];M[a][b]+=2352*v
        if i!=j:M[b][a]+=2352*v
    assert sum(mu)==49
    assert all(sum(row)==49*mu[i] for i,row in enumerate(M))
    C=[[M[i][j]-mu[i]*mu[j] for j in range(10)] for i in range(10)]
    assert all(sum(row)==0 for row in C)
    return groups,mu,M,C


def ldl(G):
    n=len(G);L=[[F(i==j) for j in range(n)] for i in range(n)];D=[]
    assert all(G[i][j]==G[j][i] for i in range(n) for j in range(n))
    for i in range(n):
        d=G[i][i]-sum(L[i][k]**2*D[k] for k in range(i));assert d>0
        D.append(d)
        for j in range(i+1,n):
            L[j][i]=(G[j][i]-sum(L[j][k]*L[i][k]*D[k] for k in range(i)))/d
    assert matmul([[L[i][j]*D[j] for j in range(n)] for i in range(n)],list(zip(*L)))==G
    return L,D


def short_vectors(G,radius=F(1,4)):
    """ALL nonzero integer columns v with v^T G v <= radius; both signs."""
    L,D=ldl(G);n=len(G);v=[0]*n;out=[];nodes=0
    def rec(i,remaining):
        nonlocal nodes
        nodes+=1
        if i<0:
            if any(v):out.append(tuple(v))
            return
        center=-sum(L[j][i]*v[j] for j in range(i+1,n))
        r2=remaining/D[i]
        # A proved upper bound for sqrt(r2), and a deliberately enlarged
        # interval about floor(center); exact cost tests decide inclusion.
        R=isqrt(r2.numerator//r2.denominator)+1
        c=center.numerator//center.denominator
        for a in range(c-R-1,c+R+2):
            cost=D[i]*(F(a)-center)**2
            if cost<=remaining:
                v[i]=a;rec(i-1,remaining-cost)
    rec(n-1,radius)
    assert len(out)==len(set(out)) and all(tuple(-x for x in v) in out for v in out)
    return out,nodes


def linear_gap(u,mu,M):
    mean=sum(a*b for a,b in zip(u,mu));a=mean.numerator//mean.denominator
    second=sum(u[i]*u[j]*M[i][j] for i in range(len(u)) for j in range(len(u)))
    return second-(2*a+1)*mean+a*(a+1),mean,a


def all_integer_cuts(mu,M,C,T):
    active=[i for i,a in enumerate(mu) if a]
    free=active[:-1];n=len(free)
    assert len(T)==n and all(len(row)==n for row in T)
    assert all(not mu[i] and all(not x for x in M[i]) for i in range(10) if i not in active)
    assert all(type(x) is int for row in T for x in row)
    assert abs(determinant(T))==1
    Q=[[C[i][j] for j in free] for i in free]
    G=matmul(matmul(T,Q),list(zip(*T)))
    vs,nodes=short_vectors(G)
    records=[]
    for v in vs:
        u=[0]*10
        for j,a in enumerate(free):u[a]=sum(v[i]*T[i][j] for i in range(n))
        u=tuple(u)
        if next(x for x in u if x)<0:continue
        var=sum(u[i]*u[j]*C[i][j] for i in range(10) for j in range(10))
        assert 0<var<=F(1,4)
        gap,mean,a=linear_gap(u,mu,M)
        assert gap>=0,(u,gap)
        records.append({'weights':u,'threshold':a,'mean':str(mean),'variance':str(var),'gap':str(gap)})
    assert 2*len(records)==len(vs)
    # All omitted integer vectors have variance > 1/4 >= f(1-f).
    # Adding an integer to every weight changes X by the fixed integer 49c,
    # so last-weight zero represents ALL integral coefficient vectors.
    return {'all_integer_weights_on_10_orbit_counts':True,
            'all_integer_thresholds':True,'quotient_dimension':n,'deterministic_zero_orbits':[i for i in range(10) if i not in active],
            'unimodular_determinant':str(determinant(T)),
            'ellipsoid_radius_squared':'1/4','enumeration_nodes':nodes,
            'nonzero_short_vectors_both_signs':len(vs),'up_to_sign':len(records),
            'minimum_short_vector_gap':str(min(F(r['gap']) for r in records)),
            'short_vectors':records,
            'scope':'Only E[(u.N-a)(u.N-a-1)] >= 0, u integral on ten invariant orbit counts. Not all integer-valued quadratic polynomials or joint count realizability.'}


def finite_checks(p,q):
    groups,mu,M,C=orbit_moments(p,q)
    gaps=[]
    for mask in range(1,1023):
        u=[int(mask>>i&1) for i in range(10)]
        gap,_,_=linear_gap(u,mu,M);assert gap>=0;gaps.append(gap)
    typed=[]
    for i in range(104):
        a=49*p[i];b=a+2352*sum(q.get((i,i,s),F(0)) for s in (-1,1));k=a.numerator//a.denominator
        typed.append(b-(2*k+1)*a+k*(k+1))
    assert min(typed)>=0
    return {'orbit_sizes':list(map(len,groups)),'means':list(map(str,mu)),
            'orbit_union_tests':len(gaps),'minimum_union_gap':str(min(gaps)), 'minimum_nontrivial_union_gap':str(min(g for g in gaps if g>0)),
            'individual_type_tests':104,'minimum_individual_type_gap':str(min(typed))}


def run():
    H=Path(__file__).parent;w=json.loads((H/'witness.json').read_text())
    p,q=load_probabilities(w);groups,mu,M,C=orbit_moments(p,q)
    T=json.loads((H/'lattice-transform.json').read_text())
    return {'verified':True,'finite':finite_checks(p,q),'infinite':all_integer_cuts(mu,M,C,T)}

if __name__=='__main__':
    result=run();print(json.dumps(result,indent=2))
    Path(__file__).with_name('count-verification.json').write_text(json.dumps(result,indent=2)+'\n')
