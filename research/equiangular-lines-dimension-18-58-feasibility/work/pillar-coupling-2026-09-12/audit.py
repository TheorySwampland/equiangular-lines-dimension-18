"""Independent finite and actual-coordinate audit of pillar coupling.

Gram cases are made directly as signed blocks rather than from the
primary coordinate loop. The ternary census uses a different signature
order and NumPy integers. Actual 57-line controls are computed from the
inherited exact seed, not from hypothetical 58-line moment data.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import hashlib
import json
import random
import sys
import time
import numpy as np
import sympy as sp
import verify as primary

HERE = Path(__file__).resolve().parent
SEED = HERE.parent / 'route-review-2026-09-12'


def cases(k):
    out = set()
    def add(A):
        assert sum(A[i][i] for i in range(6)) == 4*k
        assert all(sum(row) == 0 for row in A)
        out.add(tuple(v for row in A for v in row))
    def signed_block(A, indices, positive, norm):
        for i in indices:
            for j in indices:
                A[i][j] = norm*(1 if (i in positive)==(j in positive) else -1)
    if k == 3:
        for plus in combinations(range(6),3):
            A=[[0]*6 for _ in range(6)]
            signed_block(A,range(6),plus,2);add(A)
    if k == 4:
        for i,j in combinations(range(6),2):
            A=[[0]*6 for _ in range(6)]
            signed_block(A,(i,j),(i,),8);add(A)
    if k == 5:
        for i,j in combinations(range(6),2):
            rest=[v for v in range(6) if v not in (i,j)]
            for plus in combinations(rest,2):
                A=[[0]*6 for _ in range(6)]
                signed_block(A,(i,j),(i,),6)
                signed_block(A,rest,plus,2);add(A)
    if k == 6:
        for plus in combinations(range(6),3):
            A=[[0]*6 for _ in range(6)]
            signed_block(A,range(6),plus,4);add(A)
        for i,j in combinations(range(6),2):
            rest=[v for v in range(6) if v not in (i,j)]
            for plus in combinations(rest,2):
                A=[[0]*6 for _ in range(6)]
                signed_block(A,(i,j),(i,),4)
                signed_block(A,rest,plus,4);add(A)
        def match(rem, pairs):
            if not rem:
                A=[[0]*6 for _ in range(6)]
                for i,j in pairs:signed_block(A,(i,j),(i,),4)
                add(A);return
            i=rem[0]
            for j in rem[1:]:match([v for v in rem if v not in (i,j)],pairs+[(i,j)])
        match(list(range(6)),[])
        for I in combinations(range(6),3):
            A=[[0]*6 for _ in range(6)]
            for i in I:
                for j in I:A[i][j]=8 if i==j else -4
            add(A)
    return out


def independent_census():
    # Natural combination order, reversed relative to the primary sign loop.
    signs=np.array([[1 if i in (0,*J) else -1 for i in range(6)]
                    for J in combinations(range(1,6),2)],dtype=np.int64)
    order=[tuple(map(int,s)) for s in signs]
    old_order=list(primary.SIG)
    lookup={k:cases(k) for k in (3,4,5,6)}
    for k in lookup:
        assert lookup[k] == {g for g,u in primary.small_coset_grams(k)}
    targets={k:{} for k in lookup}
    for k,pool in lookup.items():
        for g in pool:
            targets[k].setdefault(tuple(-x%3 for x in g),[]).append(g)
    tested=Counter();hits=Counter();survivors=set()
    # Vectorized tensor contractions in fixed-size exact int64 arithmetic.
    rr=np.array(list(product(range(3),repeat=10)),dtype=np.int64)[::-1]
    rr=rr[np.sum(rr,axis=1)%3==1]
    tensors=np.einsum('ai,aj->aij',signs,signs)
    Ws=np.einsum('ra,aij->rij',rr,tensors)%3
    W2s=np.einsum('rij,rjk->rik',Ws,Ws)%3
    q=np.sum(rr*rr,axis=1)%3
    for a,W2,qq in zip(rr,W2s,q):
        key=tuple(map(int,W2.ravel()))
        for k in lookup:
            if (k+1)%3!=qq:continue
            tested[k]+=1
            for g in targets[k].get(key,[]):
                hits[k]+=1
                canonical=tuple(int(a[order.index(s)]) for s in old_order)
                survivors.add((canonical,g))
    assert dict(tested)=={3:6561,4:6642,5:6480,6:6561}
    assert [hits[k] for k in (3,4,5,6)]==[0,0,0,30]
    pstats, psurvivors=primary.residue_census()
    assert survivors=={(tuple(r['residues']),tuple(primary.flat(primary.gram(r['u']))))
                       for r in psurvivors}
    # A canonical six-row realization; all 15 pairings were separately checked
    # by the primary complete survivor list.
    Z=sp.Matrix([[2,0,0],[-2,0,0],[0,2,0],[0,-2,0],[0,0,2],[0,0,-2]])
    S=sp.Matrix(signs.tolist());lengths=[sum(x*x for x in row) for row in (S*Z).tolist()]
    cubes=[]
    for val in (0,2):
        a=[val if z==16 else 1 for z in lengths]
        W=S.T*sp.diag(*a)*S
        A=W-60*sp.eye(6)+10*sp.ones(6)
        M=A.row_join(2*Z).col_join((2*Z.T).row_join(sp.zeros(3)))
        tr=int(sp.trace(M**3));cubes.append(tr)
        assert tr%9 in (3,6)
    assert cubes==[-868800,-361536]
    return {'independent_short_gram_counts':{k:len(v) for k,v in lookup.items()},
            'ternary_vectors_by_energy':dict(tested),
            'compatible_pairs_by_energy':{k:hits[k] for k in (3,4,5,6)},
            'exact_cubic_trace_representatives':cubes,
            'int64_safety_bound':int(6*20**2),
            'statement':'All numeric census arrays are bounded integer arrays; no floating arithmetic.'}


def seed_controls():
    if not (SEED/'construction.py').is_file():
        raise FileNotFoundError('Required read-only route-review seed dependency missing')
    sys.path.insert(0,str(SEED))
    from construction import build
    W0,G=build();G=sp.Matrix(G)
    core5=[0,1,7,11,12]
    orient5=[1]+[-int(G[core5[0],i]) for i in core5[1:]]
    B=sp.diag(*orient5)*G.extract(core5,core5)*sp.diag(*orient5)
    assert B==6*sp.eye(5)-sp.ones(5)
    pairing=[sum(orient5[a]*G[core5[a],i] for a in range(5)) for i in range(57)]
    sixth=next(i for i in range(57) if i not in core5 and abs(pairing[i])==5)
    core=core5+[sixth];orient=orient5+[-int(pairing[sixth])//5]
    assert all(x in (-1,1) for x in orient)
    orient=list(map(int,orient))
    B6=sp.diag(*orient)*G.extract(core,core)*sp.diag(*orient)
    assert B6==6*sp.eye(6)-sp.ones(6)
    outer=[i for i in range(57) if i not in core]
    ds=[int(orient[0]*G[core[0],i]) for i in outer]
    T=sp.Matrix([[ds[j]*orient[a]*G[i,core[a]] for a in range(6)]
                 for j,i in enumerate(outer)])
    E=sp.diag(*ds)*G.extract(outer,outer)*sp.diag(*ds)
    tests=[]
    for n in (1,2,5,13,25,40,51):
        t=T[:n,:];e=E[:n,:n];W=t.T*t
        Q=e-t*t.T/6;R=3*Q/2;U=t.T*R*t
        assert all(x.q==1 for x in R) and set(R.diagonal())=={6}
        assert all(sum(t.row(i))==0 for i in range(n))
        assert U*sp.ones(6,1)==sp.zeros(6,1)
        assert all(int(x)%3==0 for x in U+W*W)
        for i,j in combinations(range(6),2):
            assert (U[i,i]+U[j,j]-2*U[i,j])%8==0
        k=sp.trace(U)/4;assert k.q==1
        counts=Counter(tuple(t.row(i)) for i in range(n))
        V=sum(x*x for x in counts.values())
        assert V+k<=27*n-sp.Rational(5*n*n,13)
        assert int(k-V+n*n)%3==0
        # Core-coordinate frame identities from the genuine Gram, no random
        # surrogate weights. This is the exact C energy and H block.
        H=6*(sp.eye(6)-sp.ones(6)/6)+W/6
        H2=sp.trace(H*H)
        assert H2==180+12*n+sp.Rational(n*n+8*V,9)
        D2=sp.trace(Q*Q)
        F2=(n+6)*(n+30)
        assert H2+2*sp.trace(U)/9+D2==F2
        tests.append({'outer_points':n,'total_lines':n+6,'pillar_square_sum':V,
                      'coupling_k':int(k),'coupling_energy':str(sp.trace(U)/9),
                      'budget_slack':str(27*n-sp.Rational(5*n*n,13)-V-k)})
    return {'known_seed_line_count':57,'seed_rank':18,'six_core_indices':core,
            'subconfiguration_tests':tests,
            'seed_dependency_sha256':{f:hashlib.sha256((SEED/f).read_bytes()).hexdigest()
                                      for f in ('construction.py','exact.py')},
            'scope':'Actual positive controls only; the 58-specific gap is not imposed on smaller sets.'}


def algebra_controls():
    rng=random.Random(531358);counts=0
    for n in (2,3,4,5,6,8):
        for trial in range(4):
            V=sp.Matrix([[rng.randrange(-2,3) for j in range(n)] for i in range(4)])
            Fm=V*V.T;G=V.T*V
            for k in (1,2,3):
                assert sp.trace(Fm**k)==sp.trace(G**k);counts+=1
            assert sp.trace((6*(Fm-16*sp.eye(4)))**3)%216==0
    # Explicitly check the noncommutative cubic-trace congruence by direct
    # multiplication on dense symmetric integer matrices, including zeros.
    cyclic=0
    for size in (3,6,9):
        for _ in range(8):
            A=sp.Matrix(size,size,lambda i,j:rng.randrange(-3,4));A=A+A.T
            E=sp.Matrix(size,size,lambda i,j:rng.randrange(-3,4));E=E+E.T
            assert sp.trace((A+3*E)**3)-sp.trace(A**3)==9*sp.trace(A*A*E)+27*sp.trace(A*E*E)+27*sp.trace(E**3)
            cyclic+=1
    # Scalar frame moment feasibility does NOT guarantee rowwise feasibility.
    n=[1,1,1,4,7,7,7,7,7,10]
    assert sum(n)==52 and sum(x*x for x in n)==364
    assert F(9940+8*364,9)+3328==4756
    row_errors=[F(8*a+106,9)+64-82 for a in n]
    assert any(x for x in row_errors)
    return {'gram_frame_power_trace_checks':counts,'cubic_cyclic_expansions':cyclic,
            'scalar_boundary_countercontrol':{'counts':n,'passes_total_moments':True,
                 'fails_required_individual_rows':True,'row_errors':list(map(str,row_errors))}}


def run():
    st=time.monotonic()
    result={'verified':True,'scope':'Independent arithmetic and actual-coordinate controls; general proof remains in proof.md.',
            'census':independent_census(),'actual_seed':seed_controls(),
            'algebra':algebra_controls(),
            'general_58_decided':False,'seconds':time.monotonic()-st}
    (HERE/'independent-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    return result

if __name__=='__main__':
    print(json.dumps(run(),ensure_ascii=False,indent=2))
