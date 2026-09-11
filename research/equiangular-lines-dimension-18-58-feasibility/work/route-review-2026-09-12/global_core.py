"""Finite verification supporting the universal negative-four and five-core reductions.

The unlimited-size combinatorial/Gram arguments are in proof.md; this file
checks all exact local coefficients and a genuine 57-line control.
"""
from fractions import Fraction as F
from itertools import product
from exact import mul,trans,inv,det,psd_rank,rank_mod,submatrix
from construction import build

def run():
    n=57;r=17
    assert (144-4*r)*n-r*(140+5*r)==507>0
    # The smallest n for the strict triangle-free obstruction is 51, N=52.
    assert next(n for n in range(1,100) if (144-4*r)*n>r*(140+5*r))==51
    graphs=[]
    for neighbours in (1,2,3):
        A=[[0]*4 for _ in range(4)]
        for i,j in ((0,1),(0,2),(1,2)):A[i][j]=A[j][i]=1
        for i in range(neighbours):A[i][3]=A[3][i]=1
        H=[[2*int(i==j)-A[i][j]+F(2,5) for j in range(4)] for i in range(4)]
        assert psd_rank(H)==(True,4)
        G=[[5]+[1]*4]+[[1]+[5*int(i==j)+(1-2*A[i][j])*int(i!=j) for j in range(4)] for i in range(4)]
        assert psd_rank(G)==(True,5)
        assert det(G)==80*det(H)
        Hi=inv(H);types=[];pair_count=0;forced=0
        for b in product((0,1),repeat=4):
            c=[F(2,5)-x for x in b];u=mul([c],Hi)[0]
            a=F(12,5)-sum(x*y for x,y in zip(u,c));assert a>=0
            types.append((b,c,u,a))
        for b,c,u,a in types:
            for bb,cc,uu,aa in types:
                z=sum(x*y for x,y in zip(u,cc))
                allowed=[e for e in (0,1) if (F(2,5)-e-z)**2<=a*aa]
                pair_count+=bool(allowed);forced+=len(allowed)==1
        graphs.append({'outside_triangle_neighbour_count':neighbours,'adjacency':A,
          'original_core_gram':G,'gram_determinant':int(det(G)),
          'allowed_neighbourhood_types':len(types),'zero_residual_types':sum(a==0 for b,c,u,a in types),
          'compatible_ordered_type_pairs':pair_count,'forced_ordered_type_pairs':forced,
          'residual_dimension_for_58':13})
    # Canonical eight sign types relative to a four-element negative clique.
    C=[[6*int(i==j)-1 for j in range(4)] for i in range(4)];Ci=inv(C)
    sig=[[1]+list(s) for s in product((-1,1),repeat=3)]
    proj=mul(mul(sig,Ci),trans(sig))
    U0=[[-3*x for x in row] for row in proj]
    assert all(x.denominator==1 for row in U0 for x in row)
    assert rank_mod(U0,3)==3
    norms=sorted(set(15+U0[i][i] for i in range(8)));assert norms==[9,12,13]
    # Actual 57-line example; anchor projection is NOT a spectral projection.
    W,G=build();sign=[1]+G[0][1:]
    G=[[G[i][j]*sign[i]*sign[j] for j in range(57)] for i in range(57)]
    sign0=[-1]+[1]*56;G=[[G[i][j]*sign0[i]*sign0[j] for j in range(57)] for i in range(57)]
    core=[0,1,7,11];assert submatrix(G,core)==C
    rest=[i for i in range(57) if i not in core];T=submatrix(G,core,rest)
    proj=mul(mul(trans(T),Ci),T);Gout=submatrix(G,rest)
    Q=[[F(a)-b for a,b in zip(x,y)] for x,y in zip(Gout,proj)]
    U=[[3*x for x in row] for row in Q]
    assert all(x.denominator==1 for row in U for x in row)
    assert psd_rank(U)==(True,14) and rank_mod(U,3)==3
    cross=mul(T,Q)
    assert any(x for row in cross for x in row)
    from collections import Counter
    return {'universal_reduction_arithmetic_verified':True,'triangle_free_gap':507,
      'negative_four_forced_from_N':52,'five_core_templates':graphs,
      'eight_type_norms':list(map(int,norms)),'eight_type_residue_rank_mod3':3,
      'actual_57_anchor_control':{'negative_core_indices':core,'projected_rank':14,
       'projected_rank_mod3':3,'norm_counts':dict(Counter(int(U[i][i]) for i in range(len(U)))),
       'anchor_span_not_frame_invariant':True}}
