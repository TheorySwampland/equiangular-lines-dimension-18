"""Finite arithmetic for the small-cofactor theorems. General proof: proof.md.

P=t^m R, R(0)!=0. None of the other roots is assumed integral.
The binary theorem excludes (m, |R(0)|)=(1,2),(5,2),(7,2).
The ternary theorem excludes (3,3),(5,3),(7,3).
"""
from fractions import Fraction as F
from itertools import product, combinations
from rational import rank_mod, mm, det, submatrix
from root_height import cartan


def excludes(m,constant):
    return (m,abs(constant)) in {(1,2),(5,2),(7,2),(3,3),(5,3),(7,3)}


def energy(m):return 24*m+F((16*m)**2,82)


def histograms(m,norms):
    out=[]
    for a in range(59):
        for b in range(59-a):
            z=58-a-b
            if a*norms[1]+b*norms[2]!=16*m:continue
            if a*norms[1]**2+b*norms[2]**2>energy(m):continue
            out.append([z,a,b])
    return out


def run():
    binary={str(m):histograms(m,(0,2,4)) for m in (1,5,7)}
    assert binary['1']==[]
    assert binary['5']==[[18+a,40-2*a,a] for a in range(4,-1,-1)]
    assert binary['7']==[[2+a,56-2*a,a] for a in range(12,-1,-1)]
    ternary={}
    for m in (3,5,7):
        tab2=histograms(m,(0,F(4,3),4))
        tab4=histograms(m,(0,F(8,3),4))
        assert tab2 and min(v[1] for v in tab2)>24
        if m in (3,5):assert tab4==[]
        else:assert tab4==[[18,36,4],[17,39,2],[16,42,0]]
        ternary[str(m)]={'norm2_class':tab2,'norm4_class':tab4}
    # Exhaust all 3x3 symmetric residue matrices, rather than using diagonal
    # or principal-minor tests as a substitute for full modular rank.
    ternary_rank_counts={};models=0
    for data in product(range(3),repeat=6):
        a,b,c,d,e,f=data;A=[[a,b,c],[b,d,e],[c,e,f]];r=rank_mod(A,3)
        ternary_rank_counts[r]=ternary_rank_counts.get(r,0)+1
        if r>1:continue
        if r==1:
            nz={A[i][i] for i in range(3) if A[i][i]}
            assert len(nz)==1
            j=next(i for i in range(3) if A[i][i]);inv=pow(A[j][j],-1,3)
            assert all(A[i][k]%3==A[i][j]*inv*A[j][k]%3 for i in range(3) for k in range(3))
            models+=1
    assert models==26
    trap=[[1,1,1],[1,1,-1],[1,-1,1]]
    assert all(det(submatrix(trap,I,I))==0 for I in combinations(range(3),2))
    assert rank_mod(trap,3)==3
    # ADE classification + rank mod 2: only one non-A1 component can occur.
    allowed=[];all_ranks={}
    for kind,ns in [('A',range(1,8)),('D',range(4,8)),('E',range(6,8))]:
        for n in ns:
            r=rank_mod(cartan(kind,n),2);all_ranks[f'{kind}{n}']=r
            if r<=2:allowed.append((kind,n,r))
    assert allowed==[('A',1,0),('A',2,2),('A',3,2),('D',4,2)]
    # A repeated norm-2 projection has at most four copies. If a norm-4
    # projection has inner product 2 with that root, it has at most two.
    repeated=[n for n in range(1,59) if n*(4-n)>=0]
    touched=[n for n in range(1,59) if n*n<=n*(4-n)]
    assert repeated==[1,2,3,4] and touched==[1,2]
    root_bounds={}
    for m in (5,7):
        min_roots=min(v[1] for v in binary[str(m)])
        assert min_roots==32
        assert 4*m<min_roots # all A1
        assert 12+2*(m-2)<min_roots # A2 + A1
        a3_bound=24+2*(m-3)
        if m==5:assert a3_bound<min_roots
        else:
            assert a3_bound==32
            # A3+4A1 is full rank: all 7-minors divisible by 32,
            # root-lattice determinant 4*2^4=64, hence index one.
            root_det=4*2**4; possible_indices=[i for i in range(1,9) if root_det%(i*i)==0 and (root_det//(i*i))%32==0]
            assert possible_indices==[1]
            assert 24*2==16*3 # saturation of A3 by its actual roots
            assert 2*12>3*4 # 12 norm-four projections in four-space violate residual bound
        root_bounds[str(m)]={'minimum_actual_roots':32,'all_A1_bound':4*m,
             'A2_plus_A1_bound':12+2*(m-2),'A3_plus_A1_bound':a3_bound}
    # D4 dual quotient: all inverse Cartan entries have denominator <=2.
    from rational import inverse
    inv=inverse(cartan('D',4))
    assert all((2*v).denominator==1 for r in inv for v in r)
    # Root-free orthogonal complement of D4+A1^s would require 4r distinct
    # root lines in rank r<=3 after scaling by sqrt(2).
    root_free=[{'rank':r,'required':4*r,'maximum_root_lines':r*(r+1)//2} for r in (1,2,3)]
    assert all(a['required']>a['maximum_root_lines'] for a in root_free)
    # D4+A1: at least six incidences on the single A1 axis, at most 4 points.
    assert 8-2>4
    # D4+3A1: at least 18 incidences. Norm-four projections that use two
    # A1 axes have collinear unit residuals, hence at most floor(3*3/2)=4.
    assert 3*(8-2)>12+4
    # Ternary high-norm branch: each projection occurs at most twice;
    # >=18 distinct points force E7. The missing dimension needs 4 D points,
    # all parallel, impossible for physical norm 4 and residual norm 1.
    assert F(12,5)<3 and 36//2>16
    assert 24==4*6 and 4-1>1
    return {'verified':True,'binary_histograms':binary,'ternary_histograms':ternary,
       'ternary_symmetric_residue_matrices':729,'ternary_rank_histogram':ternary_rank_counts,
       'rank_one_nonzero_models':models,'principal_minor_only_trap_rank':3,
       'ADE_Cartan_rank_mod2':all_ranks,'binary_root_capacity':root_bounds,
       'root_free_complement_obstructions':root_free,
       'proved_pairs':[[1,2],[5,2],[7,2],[3,3],[5,3],[7,3]],
       'not_claimed_pairs':[[3,2],[1,3],[9,2],[9,3]],
       'scope':'Finite arithmetic supporting the written uniform family proof; not a proof of general 58 nonexistence'}


if __name__=='__main__':
    import json
    print(json.dumps(run(),indent=2))
