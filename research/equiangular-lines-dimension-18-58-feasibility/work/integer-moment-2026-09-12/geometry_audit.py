"""Independent geometry, polynomial-coefficient and exact-arithmetic audit.

Uses SymPy only here. Default verification is Python standard-library only.
This is implementation independence, not a second mathematical theorem.
"""
from pathlib import Path
from itertools import combinations, product
from fractions import Fraction as F
from math import factorial, comb, prod
from functools import lru_cache
import copy
import hashlib
import json
import random
import time
import sympy as sp
import exact_model as main

HERE=Path(__file__).resolve().parent


def independent_forbidden(G):
    """Enumerate a negative clique by its least vertex and a switched graph."""
    n=len(G)
    for a in range(n-4):
        vertices=list(range(a+1,n)); orient={b:-G[a][b] for b in vertices}
        adj={b:{c for c in vertices if c>b and orient[b]*orient[c]*G[b][c]==-1} for b in vertices}
        for b in vertices:
            for c in adj[b]:
                for d in adj[b]&adj[c]:
                    for e in adj[b]&adj[c]&adj[d]:
                        core=(a,b,c,d,e);weights=(1,orient[b],orient[c],orient[d],orient[e]);used=set()
                        for z in range(n):
                            if z in core:continue
                            row=[w*G[v][z] for w,v in zip(weights,core)];v=sum(row)
                            if abs(v)==5:return True
                            if abs(v)==3:
                                key=next(i for i,t in enumerate(row) if t*v<0)
                                if key in used:return True
                                used.add(key)
    return False


@lru_cache(None)
def polynomial(k):
    """k! C_k^(7/2), homogenized, via its explicit finite sum."""
    out=[]
    for j in range(k//2+1):
        poch=prod((F(7,2)+i for i in range(k-j)),start=F(1))
        coeff=F((-1)**j*factorial(k)*2**(k-2*j),factorial(j)*factorial(k-2*j))*poch
        assert coeff.denominator==1
        out.append(int(coeff))
    return out


def value(k,t,u):
    return sum(c*t**(k-2*j)*u**j for j,c in enumerate(polynomial(k)))


def run():
    start=time.monotonic();data=json.loads((HERE/'witness.json').read_text());p,q=main.load_probabilities(data)
    B=[[5 if i==j else -1 for j in range(9)] for i in range(9)]
    for i in range(5,9):
        for j in range(5):B[i][j]=B[j][i]= -1 if i-5==j else 1
        for j in range(5,9):B[i][j]=5 if i==j else 1
    inv=sp.Matrix(B).inv();assert sp.Matrix(B).det()==32000
    natural=[]
    for mask in range(512):
        v=tuple(1-2*((mask>>i)&1) for i in range(9))
        if sum(v[:5])!=1:continue
        vv=sp.Matrix(v)
        if (vv.T*inv*vv)[0]<=5:natural.append(v)
    B0,types,V,A,U,maps=main.geometry();assert B==B0 and set(natural)==set(V)
    R=sp.Matrix.hstack(*map(sp.Matrix,V));AA=5*R.T*inv*R
    assert AA.tolist()==A
    allowed=[];domains=0
    for i in range(104):
        for j in range(i,104):
            for sign in (-1,1):
                # Direct determinant of the independently computed 2x2 Schur block.
                g=F(AA[i,i],5);h=F(AA[j,j],5);t=F(sign)-F(AA[i,j],5)
                if (5-g)*(5-h)-t*t<0:continue
                domains+=1
                G=[row+[V[i][k],V[j][k]] for k,row in enumerate(B)]+[list(V[i])+[5,sign],list(V[j])+[sign,5]]
                if not independent_forbidden(G):allowed.append((i,j,sign))
    raw,expected=main.domain();assert domains==len(raw) and allowed==expected
    structural=main.structural_check(p,q,allowed)
    keys={(5*s-A[i][j],U[i]*U[j]) for i,j,s in q if U[i] and U[j]}
    coefficients=0
    for t,u in keys:
        v0,v1=1,7*t
        assert value(0,t,u)==v0 and value(1,t,u)==v1;coefficients+=2
        for k in range(2,40):
            v0,v1=v1,(2*k+5)*t*v1-(k-1)*(k+5)*u*v0
            assert v1==value(k,t,u);coefficients+=1
    # Check the exact matrices, independently evaluate every distinct angle.
    kernel_cache={(k,t,u):value(k,t,u) for k in range(1,40) for t,u in keys}
    active=[i for i,u in enumerate(U) if u];index={i:j for j,i in enumerate(active)}
    D=sp.ilcm(*(z.denominator for z in [*p,*q.values()]));D=int(D)
    compared_entries=0
    for k,M in main.moments(p,q,39):
        if k==0:continue
        N=[[0]*len(active) for _ in active]
        ck=prod(range(7,k+7))
        for i in active:N[index[i]][index[i]]=ck*U[i]**k*int(D*p[i])
        for (i,j,s),prob in q.items():
            if not prob or not(U[i] and U[j]):continue
            val=48*int(prob*D)*kernel_cache[k,5*s-A[i][j],U[i]*U[j]]
            N[index[i]][index[j]]+=val
            if i!=j:N[index[j]][index[i]]+=val
        assert N==M;compared_entries+=len(N)**2
    # Integral envelope moments from the beta-function recurrence, independently
    # using double factorials rather than the verifier's sequential updates.
    angle_squares={F(t*t,u) for t,u in keys if t*t<u}
    integral_checks=0
    for z in angle_squares:
        a=F(0)
        for j in range(21):
            moment=F(prod(range(1,2*j,2)),prod(range(8,8+2*j,2)))
            a+=comb(20,j)*z**(20-j)*(1-z)**j*moment
        b=sum(F(comb(20,j))*z**(20-j)*(1-z)**j*F(sp.rf(F(1,2),j)/sp.rf(4,j)) for j in range(21))
        assert a==b;integral_checks+=1
    # Fraction-free positivity algorithm compared against exact principal
    # minors on randomly generated rational/integer matrices, including
    # indefinite inputs and a matrix with a negative eigenvalue but positive determinant.
    rng=random.Random(5809);pd_controls=0
    for n in range(1,7):
        for _ in range(12):
            X=sp.Matrix(n,n,lambda i,j:rng.randrange(-3,4));P=X.T*X+sp.eye(n)
            for M in (P,P-2*P[0,0]*sp.diag(1,*([0]*(n-1)))):
                good=all(M[:k,:k].det()>0 for k in range(1,n+1))
                try:main.positive_definite([list(map(int,row)) for row in M.tolist()]);actual=True
                except ValueError:actual=False
                assert good==actual;pd_controls+=1
    # Actual nine-dimensional integer vectors: finite harmonic Gram PSD.
    actual_controls=0
    for _ in range(5):
        xs=[[rng.randrange(-2,3) for j in range(9)] for i in range(4)]
        gram=[[sum(a*b for a,b in zip(x,y)) for y in xs] for x in xs]
        for k in range(1,7):
            H=sp.Matrix(4,4,lambda i,j:value(k,gram[i][j],gram[i][i]*gram[j][j]))
            assert all(H.extract(ids,ids).det()>=0 for r in range(1,5) for ids in combinations(range(4),r))
            actual_controls+=1
    # Test rejection of damage to input cardinality, probabilities or moments.
    attacks=[]
    d=copy.deepcopy(data);d['N']=57;attacks.append(('wrong_cardinality',d))
    d=copy.deepcopy(data);d['point_orbits'][0]['p']='-1';attacks.append(('negative_probability',d))
    d=copy.deepcopy(data);d['point_orbits'][0]['p']=str(F(d['point_orbits'][0]['p'])+F(1,10**10));attacks.append(('broken_normalization',d))
    d=copy.deepcopy(data)
    for rec in d['pair_orbits']:
        if F(rec['p'])>0:rec['p']=str(F(rec['p'])+F(1,10**10));break
    attacks.append(('broken_pair_marginal',d));rejected=[]
    for name,d in attacks:
        try:
            pp,qq=main.load_probabilities(d);main.structural_check(pp,qq,allowed)
        except (AssertionError,ValueError):rejected.append(name)
        else:raise AssertionError('Damaged input accepted: '+name)
    result={'verified':True,'anchor_determinant':32000,'natural_sign_boxes':512,
            'matching_single_types':len(natural),'matching_pair_domain':len(allowed),
            'polynomial_values_compared':coefficients,'matrix_entries_compared':compared_entries,
            'exact_integral_envelopes_compared':integral_checks,'positive_definite_controls':pd_controls,
            'actual_integer_vector_harmonic_controls':actual_controls,'mutations_rejected':rejected,
            'shared_components':'Probability decoder, exact affine checks and final positivity algorithm; geometry and kernel formula independently rebuilt.',
            'scope':'Independent construction/coefficient audit and finite controls; does not repeat all 40 large determinant computations or establish actual 58-line realization.',
            'witness_sha256':hashlib.sha256((HERE/'witness.json').read_bytes()).hexdigest(),
            'seconds':time.monotonic()-start}
    (HERE/'independent-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    return result

if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,indent=2))
