"""Rational/integer audit for the rank-three tight-frame parity obstruction.

This checks every finite arithmetic case in the proof and real positive
controls. It is not a proof-assistant formalization of the lattice arguments.
Only the Python standard library is used; no optimization or cycle search.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product, permutations
from math import gcd,isqrt


def inverse(A):
    n=len(A);B=[[F(A[i][j]) for j in range(n)]+[F(i==j) for j in range(n)] for i in range(n)]
    for j in range(n):
        r=next(i for i in range(j,n) if B[i][j])
        B[j],B[r]=B[r],B[j];q=B[j][j];B[j]=[v/q for v in B[j]]
        for i in range(n):
            if i!=j:
                q=B[i][j];B[i]=[a-q*b for a,b in zip(B[i],B[j])]
    return [r[n:] for r in B]


def dot(x,G,y):
    return sum(x[i]*G[i][j]*y[j] for i in range(len(x)) for j in range(len(y)))


def check_control(name,G,vectors,M=72):
    """Vectors are integer coordinates in a specified integral lattice basis."""
    Gi=inverse(G);n=len(G)
    assert all(G[i][j]==G[j][i] for i in range(n) for j in range(n))
    # All three control Grams are explicitly positive by principal minors.
    assert G[0][0]>0 and G[0][0]*G[1][1]-G[0][1]**2>0
    det=(G[0][0]*(G[1][1]*G[2][2]-G[1][2]**2)
         -G[0][1]*(G[0][1]*G[2][2]-G[1][2]*G[0][2])
         +G[0][2]*(G[0][1]*G[1][2]-G[1][1]*G[0][2]))
    assert det>0
    covariance=[[sum(v[i]*v[j] for v in vectors) for j in range(n)] for i in range(n)]
    assert covariance==[[M*Gi[i][j] for j in range(n)] for i in range(n)]
    norms=[dot(v,G,v) for v in vectors];assert set(norms)<={0,1,4,5} and 1 in norms
    D=[v for v,q in zip(vectors,norms) if q==4]
    assert all(sum(v[j] for v in D)==0 for j in range(n))
    assert all(dot(v,G,w)%2==0 for v in D for w in vectors)
    counts=Counter(norms);assert (counts[4]+counts[5])%2==0
    return {'name':name,'basis_gram':G,'vector_count':len(vectors),
            'norm_counts':dict(counts),'frame_scalar':M,'D_balanced':True,
            'half_D_pairs_integrally':True,'C_plus_D_even':True,
            'meaning':'A real frame meeting the other hypotheses; odd count is absent'}


def run():
    if not __debug__:
        raise RuntimeError('Assertions must remain enabled')
    M=72
    # Complete small coordinate patterns for the ordinary integral case.
    patterns={n:[v for v in product(range(-2,3),repeat=3) if sum(x*x for x in v)==n]
              for n in (1,4,5)}
    assert [len(patterns[n]) for n in (1,4,5)]==[6,6,24]
    assert all(sum(v[i]*v[j] for i in range(3) for j in range(i))==0
               for n in (1,4) for v in patterns[n])
    assert all(sum(v[i]*v[j] for i in range(3) for j in range(i))%4==2
               for v in patterns[5])
    # If two unit lattice directions split off, the remaining generator has
    # integer square d<=5 and d|M. The class d=2 cannot support any vector.
    unary=[]
    for d in range(1,6):
        rows=[]
        for a,b,c in product(range(-2,3),repeat=3):
            if not c:continue
            norm=a*a+b*b+d*c*c
            if norm not in (1,4,5):continue
            if norm==4 and (a%2 or b%2):continue  # half-D condition
            rows.append((a,b,c,norm))
        if d==2:assert not rows
        if d==3:
            assert len(rows)==8 and all(n==5 and abs(a)==abs(b)==abs(c)==1 for a,b,c,n in rows)
        unary.append({'d':d,'divides_frame_scalar':M%d==0,'allowed_nonzero_patterns':rows})
    # General balanced-sign congruence is in the proof. Check all balanced
    # sign pairs of sizes 4 and 8, with no probability or tolerance.
    balanced_checks=0
    for n in (4,8):
        signs=[v for v in product((-1,1),repeat=n) if sum(v)==0]
        for u in signs:
            for v in signs:
                assert sum(a*b for a,b in zip(u,v))%4==n%4
                balanced_checks+=1
    assert M//3==24 and (M//3)%4==0
    # A pair of norm 4 and 5 vectors has Gram determinant 20-c^2. Include
    # every square index, not an unjustified assumption that the pair is a
    # lattice basis.
    binary=[]
    for c in range(5):
        D=20-c*c
        possibilities=[{'index':j,'determinant':D//(j*j)}
                       for j in range(1,isqrt(D)+1) if D%(j*j)==0]
        survives=[r for r in possibilities if M*M%r['determinant']==0]
        assert bool(survives)==(c in (2,4))
        binary.append({'inner_product':c,'pair_determinant':D,
                       'all_square_index_possibilities':possibilities,
                       'surviving_determinants':survives})
    # Independent bounded cross-check of the two universal mod-four coordinate
    # arguments. All vectors of norm <=5 in the dual of the chosen pair lie
    # within |pairing(v,r)|<=4, |pairing(w,r)|<=5 by Cauchy.
    coordinate_checks=[]
    for c in (2,4):
        points=[]
        for a,b in product(range(-4,5),range(-5,6)):
            if c==2:x,y=F(a,2),F(2*b-a,4)
            else:x,y=F(a,2),F(b-a)
            q=x*x+y*y
            if q.denominator==1 and 0<=q<=5:
                assert x.denominator==y.denominator==1
                points.append([a,b,str(x),str(y),str(q)])
        coordinate_checks.append({'c':c,'tested_pairings':99,'integer_norm_points':points})
    # Check the arithmetic coverage for all admissible frame scalars <=720.
    tested_M=[]
    for m in range(12,721,12):
        if gcd(m,5*11*19)!=1:continue
        assert (m//2)%2==0 and (m//3)%4==0 and (2*m)%5!=0
        assert all(m*m%r['determinant']!=0 for case in binary
                   if case['inner_product'] in (0,1,3)
                   for r in case['all_square_index_possibilities'])
        tested_M.append(m)
    # Real frames are positive controls; they satisfy every listed geometric
    # hypothesis except the deliberately inconsistent odd C+D condition.
    vectors=patterns[5][:]
    for i in range(3):
        e=[0,0,0];e[i]=1;vectors += [e[:]]*16
        e[i]=2;vectors += [e[:],[-x for x in e]]*2
    controls=[check_control('ordinary_Z3',[[1,0,0],[0,1,0],[0,0,1]],vectors)]
    vectors=list(product((-1,1),repeat=3))*3+[(1,0,0)]*48+[(0,1,0)]*48
    controls.append(check_control('two_units_and_norm3',[[1,0,0],[0,1,0],[0,0,3]],vectors))
    roots=[(1,0),(-1,0),(0,1),(0,-1),(1,-1),(-1,1)]
    vectors=[(a,b,c) for a in (-1,1) for b,c in roots]*3+[(1,0,0)]*36
    controls.append(check_control('one_unit_and_scaled_A2',[[1,0,0],[0,4,2],[0,2,4]],vectors))
    return {'verified':True,'frame_scalar':M,'general_scalar_hypotheses':'12|M and gcd(M,1045)=1',
            'ordinary_pattern_counts':{str(n):len(patterns[n]) for n in patterns},
            'unary_cases':unary,'balanced_sign_pair_checks':balanced_checks,
            'binary_discriminant_cases':binary,'coordinate_checks':coordinate_checks,
            'admissible_scalar_arithmetic_controls':tested_M,'real_frame_controls':controls,
            'scope':'Finite arithmetic and positive controls; the infinite lattice argument is a written proof, not Lean formalization'}

if __name__=='__main__':
    import json
    print(json.dumps(run(),indent=2))
