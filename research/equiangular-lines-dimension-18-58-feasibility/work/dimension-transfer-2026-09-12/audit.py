"""Optional independent arithmetic audit using SymPy and NumPy.

Binary order replaces Gray traversal; a combinatorial 72-vector formula
replaces reconstruction by the inverse Gram. Small-core flats are generated
from all subsets, rather than iterative span extension.
"""
from itertools import combinations
from pathlib import Path
from fractions import Fraction as F
import json,time
import numpy as np
import sympy as sp
import transfer
import capacity

HERE=Path(__file__).resolve().parent


def natural_signatures(G, core, basis):
    B=sp.Matrix([[G[i][j] for j in basis]for i in basis])
    R=B.inv();den=int(sp.ilcm(*[int(x.q)for x in R]))
    C=np.array(R*den,dtype=np.int64)
    n=len(basis)
    bits=np.arange(1<<(n-1),dtype=np.int64)[:,None]
    V=np.column_stack([np.ones(len(bits),dtype=np.int64),1-2*((bits >> np.arange(n-1))&1)])
    T=np.array([[G[i][j]for j in core]for i in basis],dtype=np.int64)
    # Bounds cover BOTH dense products, not only final entries.
    bound=n*n*int(np.max(np.abs(C)))*max(1,int(np.max(np.abs(T))))
    assert bound<2**63
    Y=V@C;norm=np.sum(Y*V,axis=1);pairs=Y@T
    good=(norm<=5*den)&np.all(np.abs(pairs)==den,axis=1)
    return {(tuple(map(int,b)),F(int(q),den)) for b,q in zip(V[good],norm[good])}


def explicit_lifts():
    """Three A5 blocks; non-transversal triples for pairs 12,34,56."""
    out=[]
    for block in range(3):
        for I in combinations(range(6),3):
            I=set(I)
            if not any({2*j,2*j+1} <= I for j in range(3)):
                continue
            for mode in (0,1):
                w=[0]*24
                for j in range(6):w[6*block+j]=-3 if j in I else 3
                tail=[3]*3 if mode==0 else [1]*3
                tail[block]=0 if mode==0 else 4
                for j,a in enumerate(tail):w[18+2*j]=a;w[19+2*j]=-a
                out.append(tuple(w))
    assert len(set(out))==72
    return set(out)


def run():
    started=time.monotonic();W,G=transfer.build()
    I17=[i for i,w in enumerate(W)if w[18]+w[20]+w[22]==0]
    signature_checks=[]
    all_lifts=None
    for I in (list(range(36)),I17):
        basis=transfer.basis_indices(G,I)
        raw,C,den,ball=transfer.projection_candidates(G,I,basis)
        actual={(b,q)for b,q,y in raw}
        assert natural_signatures(G,I,basis)==actual
        signature_checks.append({'core_size':len(I),'basis_size':len(basis),'full_signatures':1<<(len(basis)-1),'accepted':len(actual)})
        if len(I)==48:
            all_lifts=set()
            for b,q,y in raw:
                projected=[F(sum(W[basis[i]][j]*y[i]for i in range(17)),den)for j in range(24)]
                for sign in (-1,1):
                    v=tuple(sign*x+(2*(-1)**(j%2)if j>=18 else 0)for j,x in enumerate(projected))
                    all_lifts.add(v)
    assert all_lifts==explicit_lifts()
    for w in all_lifts:
        assert sum(x*x for x in w)==90
        assert all(abs(sum(a*b for a,b in zip(w,W[i])))==18 for i in I17)
    # Direct rank check for the 37-line mixed-block control.
    basic=transfer.run(include_benchmark=False)
    mixed=basic['tight_core']['mixed_37th_W_vector']
    assert sp.Matrix(W[:36]+[mixed]).rank()==16
    flat_checks=[]
    for k in (1,2,3):
        B=capacity.core(k)
        types=[(1,)+s for s in __import__('itertools').product((-1,1),repeat=4)]
        rows=[tuple(r)for r in B]+types
        expected,counts=capacity.flats(rows)
        spans={()};subsets=1
        for d in range(1,5):
            for I in combinations(range(21),d):
                R,p=sp.Matrix([rows[i]for i in I]).rref()
                spans.add(tuple(tuple(F(R[i,j])for j in range(5))for i in range(len(p))))
                subsets+=1
        assert spans==set(expected)
        flat_checks.append({'template':k,'all_subsets_rank_at_most_four':subsets,'distinct_spans':len(spans)})
    b=sp.Symbol('b');plus=6+(56-b)/3;minus=4+b/2
    expression=sp.expand(576*(4756-plus**2-minus**2-(290-plus-minus)**2/16))
    assert expression==-209*b*b+10304*b-78848
    pair_count=0;equality_controls=0
    for d,I in [(15,list(range(36))),(16,[i for i,w in enumerate(W)if w[18]==0 and w[20]+w[22]==0]),(17,I17),(18,list(range(57)))]:
        for i,j in combinations(I,2):
            b=sum(G[i][h]!=G[i][j]*G[j][h]for h in I if h not in(i,j))
            bound=transfer.universal_pair_bound(len(I),d,b)
            assert bound<=len(I)*(len(I)+24)
            if d==15:
                assert bound==len(I)*(len(I)+24)
                equality_controls+=1
            pair_count+=1
    result={'verified':True,'scope':'Independent finite algebra and completeness checks; no global core-forcing theorem',
            'signature_checks':signature_checks,'independently_parametrized_lifts':72,
            'core_capacity_span_audits':flat_checks,'actual_pair_compression_checks':pair_count,
            'tight_frame_equality_checks':equality_controls,'symbolic_quadratic_checks':1,
            'seconds':time.monotonic()-started}
    (HERE/'audit-result.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
if __name__=='__main__':print(json.dumps(run(),indent=2))
