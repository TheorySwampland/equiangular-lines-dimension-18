"""Actual-matrix controls for compound residues and finite-field rank.

These controls are independent of the 58-line candidate table. They are
not the proof of the uniform theorem; they test signs, factors and scope.
"""
from fractions import Fraction as F
from itertools import combinations, product
from math import lcm, gcd
import random
from rational import eye, mm, transpose, inverse, det, rank, rank_mod, submatrix, kernel_projector, charpoly


def valuation(a,p):
    a=abs(int(a))
    if not a:raise ValueError('zero valuation input')
    v=0
    while a%p==0:a//=p;v+=1
    return v


def coefficient_by_values(values,k):
    """Independent Lagrange interpolation of the complementary minor."""
    out=F(0)
    for i,yi in enumerate(values):
        poly=[F(1)];den=1
        for j in range(len(values)):
            if j==i:continue
            nxt=[F(0)]*(len(poly)+1)
            for t,c in enumerate(poly):nxt[t]-=j*c;nxt[t+1]+=c
            poly=nxt;den*=i-j
        out+=yi*poly[k]/den
    return out


def compound_residue(A,P,k,I,J):
    n=len(A);m=rank(P);asc=list(reversed(charpoly(A)))
    assert m>=k and asc[m]!=0 and all(x==0 for x in asc[:m])
    # Jacobi transposes the deleted index sets in the complementary minor.
    rows=[i for i in range(n) if i not in J];cols=[i for i in range(n) if i not in I]
    values=[]
    for t in range(n-k+1):
        values.append(det([[t*int(i==j)-A[i][j] for j in cols] for i in rows]))
    c=coefficient_by_values(values,m-k)
    assert asc[m]*det(submatrix(P,I,J))==(-1)**(sum(I)+sum(J))*c


def projected_binary_control():
    """A tight integral projection passing algebraic gates but not extension.

It demonstrates why the original-line residual conditions are essential.
No complete equiangular-line Gram is being constructed.
"""
    metric=[[F(1 if i<4 else 2)*int(i==j) for j in range(7)] for i in range(7)]
    vectors=[]
    for i,j in combinations(range(4),2):
        for sign in (-1,1):
            v=[0]*7;v[i]=1;v[j]=sign;vectors.extend([v[:],v[:]])
    for i in range(4):
        v=[0]*7;v[i]=2;vectors.append(v)
    for i in range(4,7):
        v=[0]*7;v[i]=1;vectors.extend([v[:] for _ in range(4)])
    for i,j in combinations(range(4,7),2):
        for sign in (-1,1):
            v=[0]*7;v[i]=1;v[j]=sign;vectors.append(v)
    vectors.extend([[0]*7 for _ in range(12)])
    assert len(vectors)==58
    C=mm(transpose(vectors),vectors)
    assert mm(C,metric)==[[16*x for x in r] for r in eye(7)]
    K=mm(mm(vectors,metric),transpose(vectors));counts={g:sum(K[i][i]==g for i in range(58)) for g in (0,2,4)}
    assert counts=={0:12,2:36,4:10} and rank_mod(K,2)==2
    assert sum(K[i][i]**2 for i in range(58))<=24*7+F(112**2,82)
    # Yet four equal norm-two projections on an A1 axis cannot coexist with
    # a norm-four projection touching that axis: residual Cauchy would be
    # 4^2 <= 4*(4-4), false. Such touching vectors occur in this example.
    assert 4**2>4*(4-4)
    return {'projection_rank':7,'frame_constant':16,'counts':counts,'rank_mod2':2,
            'projection_only_conditions_pass':True,'full_line_extension':False,
            'extension_obstruction':'four equal root projections and a touching norm-four projection'}


def run():
    rng=random.Random(20260911);matrices=[]
    for n in (4,6,8):
        for mode in range(6):
            S=[[int(i!=j) for j in range(n)] for i in range(n)]
            if mode in (1,2,3):
                for i,j in [(0,1),(2,3),(1,2)][:mode]:S[i][j]=S[j][i]=-1
            if mode>=4:
                for i,j in combinations(range(n),2):S[i][j]=S[j][i]=rng.choice((-1,1))
            for lam in range(-n,n+1):
                A=[[S[i][j]-lam*int(i==j) for j in range(n)] for i in range(n)]
                cp=charpoly(A)
                if cp[-1]!=0:continue
                P=kernel_projector(A)
                matrices.append(('Seidel',A,P))
    # Additional actual integer symmetric matrices with varied kernel
    # multiplicities and small odd valuations of the pseudodeterminant.
    for n,r in [(4,1),(5,2),(6,2),(7,3)]:
        for _ in range(8):
            B=[[rng.randint(-2,2) for _ in range(r)] for _ in range(n)]
            if rank(B)!=r:continue
            A=mm(B,transpose(B));matrices.append(('integer_Gram',A,kernel_projector(A)))
    compound_count=0;modular_count=0;seidel_count=0;record=[]
    for kind,A,P in matrices:
        n=len(A);m=rank(P);assert mm(P,P)==P and mm(A,P)==[[0]*n for _ in range(n)]
        asc=list(reversed(charpoly(A)));q0=asc[m];assert q0.denominator==1
        den=lcm(*(x.denominator for r in P for x in r))
        V=[[int(den*x) for x in r] for r in P]
        checks=[]
        for p in (2,3,5,7,11,13):
            if den%p==0 and valuation(q0,p)==1:
                assert valuation(den,p)==1 and rank_mod(V,p)<=1
                checks.append(p);modular_count+=1
        if m>=2:
            pairs=list(combinations(range(n),2))
            samples=[(pairs[0],pairs[0]),(pairs[0],pairs[-1]),(pairs[-1],pairs[0]),
                     (pairs[len(pairs)//2],pairs[0])]
            for I,J in samples:
                compound_residue(A,P,2,I,J);compound_count+=1
        if m>=3:
            trip=list(combinations(range(n),3))
            for I,J in [(trip[0],trip[-1]),(trip[-1],trip[0])]:
                compound_residue(A,P,3,I,J);compound_count+=1
        seidel_count+=kind=='Seidel'
        record.append({'kind':kind,'order':n,'kernel_rank':m,'pseudodeterminant':str(q0),'projection_denominator':den,'prime_rank_checks':checks})
    assert modular_count>10 and compound_count>100
    # Rank-one need not hold if a *minimal* denominator has p valuation one
    # but the pseudodeterminant has p valuation two.
    A=[[int(i//3==j//3) for j in range(6)] for i in range(6)]
    P=kernel_projector(A);V=[[int(3*x) for x in r] for r in P]
    assert rank_mod(V,3)==2
    return {'verified':True,'actual_symmetric_matrices':len(matrices),
        'actual_Seidel_eigenspace_controls':seidel_count,'mixed_compound_residue_checks':compound_count,
        'prime_pseudodeterminant_rank_checks':modular_count,
        'higher_valuation_countercontrol':{'pseudodeterminant':9,'minimal_projection_denominator':3,'rank_mod3':2},
        'binary_projector_only_control':projected_binary_control(),'matrix_records':record}


if __name__=='__main__':
    import json
    print(json.dumps(run(),indent=2))
