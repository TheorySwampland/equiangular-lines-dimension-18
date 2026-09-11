"""Known 57-line seed, independently implemented in integral coordinates.

From Munemasa--Szoelloesi--Yoshino, arXiv:2606.10421v1, equations
(4.1)--(4.3), Proposition 5.1 and Theorem 6.1. We use cyclic Latin square
and C1 in all three Pasch blocks. W=3(2u-rho), G=W W^T/18.
This seed is not claimed new, nor assumed to contain every possible 58 set.
"""
from exact import mul,trans,psd_rank

C1=[((1,3,5),-1),((1,4,6),-1),((2,3,6),-1),((2,4,5),-1),
    ((1,2,3),1),((3,4,5),1),((1,5,6),1)]
BASIS=[0,1,2,3,4,5,6,7,8,9,10,11,12,18,24,36,40,43]
EXTRA_CORE=[38,50,21,32,47,54]

def build():
    W=[]
    for i in range(6):
        for j in range(6):
            k=(i+j)%6;v=[1]*18+[0]*6
            for b,a in enumerate((i,j,k)):v[6*b+a]=-5
            W.append(v)
    for b in range(3):
        for inds,e in C1:
            v=[0]*24
            for j in range(6):v[6*b+j]=-3 if j+1 in inds else 3
            for a,s in (((1,e),(2,1)),((0,1),(2,e)),((0,e),(1,1)))[b]:
                v[18+2*a]=3*s;v[19+2*a]=-3*s
            W.append(v)
    WW=mul(W,trans(W));assert all(x%18==0 for row in WW for x in row)
    G=[[x//18 for x in row] for row in WW]
    assert len(G)==57 and all(G[i][i]==5 for i in range(57))
    assert all(abs(G[i][j])==1 for i in range(57) for j in range(i))
    assert psd_rank(G)==(True,18)
    return W,G
