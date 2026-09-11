"""Two exact 36-line tight cores and all compatible core projections.

The cyclic core is inherited as a known construction; the S3 Latin-square
core is built separately. This is NOT a classification of all 36-line ETFs.
"""
from pathlib import Path
from itertools import permutations
from fractions import Fraction as F
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'dimension-transfer-2026-09-12'))
from transfer import build,basis_indices,projection_candidates
from exact import mul,trans,submatrix,psd_rank


def core_data(W):
    M=mul(W,trans(W))
    assert all(x%18==0 for row in M for x in row)
    G=[[x//18 for x in row]for row in M]
    assert len(G)==36 and psd_rank(G)==(True,15)
    assert all(G[i][i]==5 and all(abs(G[i][j])==1 for j in range(i))for i in range(36))
    assert mul(G,G)==[[12*x for x in row]for row in G]
    B=basis_indices(G,range(36))
    proposals,C,D,ball=projection_candidates(G,range(36),B)
    vectors=[]
    for signature,q,y in proposals:
        assert q==3
        v=tuple(F(sum(W[B[i]][j]*y[i] for i in range(15)),D)for j in range(18))
        assert all(x.denominator==1 for x in v)
        vectors.append(tuple(map(int,v)))
    assert len(vectors)==len(set(vectors))
    H=[]
    for u in vectors:
        row=[]
        for v in vectors:
            inner=sum(a*b for a,b in zip(u,v))
            assert inner%6==0
            row.append(inner//6)
        H.append(row)
    # Independent check of the general signature-even-distance argument.
    sig=[]
    for v in vectors:
        raw=[sum(a*b for a,b in zip(v,w)) for w in W]
        assert all(abs(x)==18 for x in raw)
        r=[x//18 for x in raw]
        assert all(abs(x)==1 for x in r)
        assert mul(G,[[x]for x in r])==[[12*x]for x in r]
        sig.append(r)
    for i in range(len(sig)):
        for j in range(i):
            d=sum(a!=b for a,b in zip(sig[i],sig[j]))
            assert d%2==0 and 8<=d<=28
            assert H[i][j]==9-d//2
    return {'W':W,'gram':G,'basis':B,'vectors':vectors,'scaled_projection_gram':H,
            'all_signatures':1<<14,'inverse_denominator':D}


def cores():
    W57,G57=build()
    cyclic=core_data([w[:18] for w in W57[:36]])
    assert len(cyclic['vectors'])==84
    group=list(permutations(range(3)))
    W=[]
    for i,p in enumerate(group):
        for j,q in enumerate(group):
            k=group.index(tuple(p[q[t]]for t in range(3)))
            w=[1]*18
            for b,a in enumerate((i,j,k)):
                w[6*b+a]=-5
            W.append(w)
    nonabelian=core_data(W)
    assert len(nonabelian['vectors'])==30
    universe=set(cyclic['vectors'])
    for v in nonabelian['vectors']:
        assert v in universe or tuple(-x for x in v)in universe
    # Attainment controls for both cores, not a new discovery of 57 lines.
    Wother=[w+[0]*6 for w in W]+W57[36:]
    for system in (W57,Wother):
        gram=mul(system,trans(system))
        assert all(x%18==0 for row in gram for x in row)
        gram=[[x//18 for x in row]for row in gram]
        assert psd_rank(gram)==(True,18)
        assert all(gram[i][i]==5 and all(abs(gram[i][j])==1 for j in range(i))for i in range(57))
    return cyclic,nonabelian
