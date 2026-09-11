"""Independent actual-matrix controls; no 58-line construction is claimed.

The full infinite statements are proved in proof.md. This module does not
import the main finite-case checker or its allowed-pair tables.
"""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from random import Random
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'prime-cofactor-2026-09-11'))
from rational import mm,transpose,rank,rank_mod,kernel_projector,submatrix,charpoly
from low_domain import det


def gram(V):return [[sum(a*b for a,b in zip(v,w)) for w in V] for v in V]

def residue_controls():
    rng=Random(2026091116);tests=0;matrices=0
    for sigma in (1,3):
        for n in range(3,9):
            for trial in range(3):
                # Positive-semidefinite integral H=sigma aa^T+4 BB^T.
                a=[rng.randint(-2,2) for _ in range(n)];a[0]=1
                B=[[rng.randint(-1,1) for _ in range(3)] for _ in range(n)]
                H=[[sigma*a[i]*a[j]+4*sum(x*y for x,y in zip(B[i],B[j])) for j in range(n)] for i in range(n)]
                for k in range(1,min(n,4)+1):
                    subsets=list(combinations(range(n),k))
                    for _ in range(min(20,len(subsets)**2)):
                        I=rng.choice(subsets);J=rng.choice(subsets)
                        assert det(submatrix(H,I,J))%4**(k-1)==0;tests+=1
                inv=pow(H[0][0],-1,4)
                assert all((H[i][j]-inv*H[i][0]*H[0][j])%4==0 for i in range(n) for j in range(n))
                matrices+=1
    # All principal 2x2 minors vanish, but mixed minors need not.
    B=[[1,1,1],[1,1,-1],[1,-1,1]]
    assert all(det(submatrix(B,I,I))==0 for I in combinations(range(3),2))
    assert det(submatrix(B,[0,1],[0,2]))==-2
    return {'positive_integral_gram_matrices':matrices,'mixed_minor_checks':tests,
            'principal_only_countercontrol':{'matrix':B,'mixed_minor':-2,'psd_not_asserted':True}}


def actual_seidel():
    rng=Random(580816);matrices=0;projectors=0;rows=0
    for n in (3,4,5,6,7,8):
        for mode in range(5):
            S=[[int(i!=j) for j in range(n)] for i in range(n)]
            if mode:
                for i,j in combinations(range(n),2):
                    if rng.random()<mode/8:S[i][j]=S[j][i]=-1
            matrices+=1
            # Integer eigenspaces allow independent rational Gram checks.
            cp=charpoly(S)
            for theta in range(-n,n+1):
                v=F(0)
                for c in cp:v=v*theta+c
                if v or theta+5<=0:continue
                A=[[S[i][j]-theta*int(i==j) for j in range(n)] for i in range(n)]
                P=kernel_projector(A);lam=theta+5
                K=[[lam*x for x in row] for row in P]
                G=[[S[i][j]+5*int(i==j) for j in range(n)] for i in range(n)]
                assert mm(K,K)==[[lam*x for x in row] for row in K]
                assert mm(G,K)==[[lam*x for x in row] for row in K]
                for i in range(n):
                    g=K[i][i]
                    assert sum(K[i][j]**2 for j in range(n) if i!=j)==(lam-g)*g
                    assert sum(S[i][j]*K[i][j] for j in range(n) if i!=j)==(lam-5)*g
                    rows+=1
                projectors+=1
    assert projectors>20
    return {'actual_Seidel_matrices':matrices,'rational_spectral_projectors':projectors,'row_identity_pairs':rows,
            'scope':'Small actual matrices; no 58-dimensional realization or PSD for every S+5I is asserted.'}


def all_even_projection_control():
    # 32 root vectors, 16 signed spinor vectors, 10 zero vectors. Physical
    # vectors are rows of V/sqrt(2). This is a tight *projection-only* model.
    had=[[1]]
    for _ in range(3):had=[r+r for r in had]+[r+[-x for x in r] for r in had]
    V=[]
    for i in range(8):
        v=[0]*8;v[i]=2;V.extend([v[:] for _ in range(4)])
    V.extend([sign*x for x in row] for row in had for sign in (1,-1))
    V.extend([[0]*8 for _ in range(10)])
    Q=gram(V);assert all(x%2==0 for row in Q for x in row)
    K=[[x//2 for x in row] for row in Q]
    assert len(K)==58 and rank(K)==8 and rank_mod(K,2)==2
    C=mm(transpose(V),V);assert C==[[32*int(i==j) for j in range(8)] for i in range(8)]
    assert mm(K,K)==[[16*x for x in row] for row in K]
    counts={g:sum(K[i][i]==g for i in range(58)) for g in (0,2,4)}
    assert counts=={0:10,2:32,4:16}
    # Integral coordinate basis of A1^8 plus its half-sum: determinant 64.
    D=[[2*int(i==j) for j in range(8)] for i in range(8)]
    for i in range(7):D[i][7]=D[7][i]=1
    D[7][7]=4;assert det(D)==64
    coeff=[[F(v[i]-v[7],2) for i in range(7)]+[F(v[7])] for v in V]
    assert all(x.denominator==1 for row in coeff for x in row)
    assert mm(mm(coeff,D),transpose(coeff))==K
    checks=0
    for k in range(1,9):
        subs=list(combinations(range(8),k))
        for I in subs:
            for J in subs:
                assert det(submatrix(D,I,J))%2**max(0,k-2)==0;checks+=1
    # Cauchy--Binet extends this all-minor divisibility to K (and hence H=2K).
    # However opposite norm-four vectors cannot have residual norm one and
    # original inner product +/-1. Thus this is NOT a line configuration.
    assert K[32][33]==-4
    assert min(abs(s-K[32][33]) for s in (-1,1))==3>1
    return {'projection_only':True,'counts':counts,'rank':8,'frame_constant':16,'binary_rank':2,
       'integral_lattice_basis_determinant':64,'basis_mixed_minors_verified':checks,
       'full_compound_divisibility_follows_by_Cauchy_Binet':True,
       'cannot_extend_to_original_lines':'Opposite norm-four projections require residual inner product of absolute value >=3 but residual norms are 1.'}


def twenty_eight_line_control():
    # sqrt(2)*(e_i+e_j-1/4*1) for all 2-subsets of eight coordinates.
    subsets=list(combinations(range(8),2));V=[]
    for I in subsets:V.append([4*int(j in I)-1 for j in range(8)])
    Q=gram(V);assert all(x%8==0 for row in Q for x in row)
    G=[[x//8 for x in row] for row in Q]
    assert len(G)==28 and rank(G)==7
    assert all(G[i][i]==3 for i in range(28))
    assert all(abs(G[i][j])==1 for i in range(28) for j in range(i))
    assert mm(G,G)==[[12*x for x in row] for row in G]
    return {'actual_line_count':28,'rank':7,'squared_norm':3,'absolute_off_diagonal':1,
            'scope':'Attainment control only; the upper bound in dimension ten is a separately cited theorem.'}


def run():
    return {'verified':True,'modular_controls':residue_controls(),'Seidel_controls':actual_seidel(),
       'all_even_projection_control':all_even_projection_control(),'classical_bound_attainment':twenty_eight_line_control()}
if __name__=='__main__':
    import json
    print(json.dumps(run(),indent=2))
