"""Exact test of all core-span capacity inequalities for three five-line cores.

The witnesses below are INTEGER TYPE COUNTS, not Gram completions. This
finite relaxation cannot exclude any of the three universal templates.
"""
from fractions import Fraction as F
from itertools import product, combinations
from transfer import inv, mul, trans

POPULATIONS = {
    1: [2,1,2,2,1,3,3,8,2,2,6,6,6,5,2,2],
    2: [2,1,1,2,1,3,3,8,0,4,4,8,8,4,4,0],
    3: [1,0,0,6,0,6,5,5,0,5,5,5,5,5,5,0],
}
EXPECTED_FLATS = {1:[1,21,200,792,1037], 2:[1,21,200,771,882], 3:[1,21,200,690,640]}
# f-dimensional projected feature span plus the 13-dimensional residual.
CAPACITY = {0:26, 1:28, 2:36, 3:40, 4:48}


def reduce_row(basis, row):
    out = list(map(F, row))
    for v in basis:
        pivot = next(i for i,x in enumerate(v) if x)
        c = out[pivot]
        if c:
            out = [x-c*y for x,y in zip(out,v)]
    return out


def extend(basis, row):
    row = reduce_row(basis, row)
    if not any(row):
        return basis
    pivot = next(i for i,x in enumerate(row) if x)
    scale = row[pivot]
    row = tuple(x/scale for x in row)
    new = [tuple(x-v[pivot]*y for x,y in zip(v,row)) for v in basis]+[row]
    return tuple(sorted(new,key=lambda v:next(i for i,x in enumerate(v) if x)))


def flats(rows):
    """All distinct row spans of rank at most four, including closure sets."""
    known = {():0}
    layer = [()]
    counts = [1]
    for rank in range(1,5):
        new = {}
        for pre in layer:
            for i,row in enumerate(rows):
                if known[pre] >> i & 1:
                    continue
                key = extend(pre,row)
                assert len(key) == rank
                if key in new:
                    continue
                mask = sum(1 << j for j,v in enumerate(rows) if not any(reduce_row(key,v)))
                new[key] = mask
        known.update(new)
        layer = list(new)
        counts.append(len(layer))
    return known,counts


def core(k):
    B = [[4*int(i==j)+1 for j in range(5)] for i in range(5)]
    for i,j in ((1,2),(1,3),(2,3)):
        B[i][j]=B[j][i]=-1
    for i in range(k):
        B[i+1][4]=B[4][i+1]=-1
    return B


def run():
    results=[]
    types=[(1,)+s for s in product((-1,1),repeat=4)]
    for k in (1,2,3):
        B=core(k)
        rows=[tuple(r) for r in B]+types
        fs,counts=flats(rows)
        assert counts == EXPECTED_FLATS[k]
        n=POPULATIONS[k]
        assert sum(n)==53 and all(isinstance(v,int) and v>=0 for v in n)
        weights=[1]*5+n
        slacks=[]
        for span,mask in fs.items():
            used=sum(w for i,w in enumerate(weights) if mask>>i&1)
            slack=CAPACITY[len(span)]-used
            assert slack>=0
            slacks.append(slack)
        P=mul(mul(types,inv(B)),trans(types))
        g=[P[i][i] for i in range(16)]
        for i in range(16):
            if g[i]>1:
                assert n[i]*(g[i]-1)<=4
            for j in range(i+1,16):
                if n[i] and n[j]:
                    assert any((s-P[i][j])**2 <= (5-g[i])*(5-g[j]) for s in (-1,1))
        trace=25+sum(a*b for a,b in zip(n,g))
        lower=145+10*sum(n)+sum(n[i]*n[j]*P[i][j]**2 for i in range(16) for j in range(16))+(290-trace)**2/13
        assert lower<=4756
        bs=[]
        for i,j in combinations(range(5),2):
            b=sum(B[h][i]!=B[i][j]*B[h][j] for h in range(5) if h not in (i,j))
            b+=sum(c for t,c in zip(types,n) if t[i]!=B[i][j]*t[j])
            assert 10<=b<=39
            bs.append(b)
        results.append({'template':k,'core_gram':B,'population':n,'proper_flat_counts_by_rank':counts,
                        'capacity_inequalities_checked':len(fs),'minimum_capacity_slack':min(slacks),
                        'trace_square_lower_bound':str(lower),'available_trace_square':4756,
                        'pair_disagreement_counts':bs,'integer_population_passes':True})
    return {'verified':True,'scope':'All core-span capacity inequalities, elementary pillar bounds, pair Cauchy and core moments; NOT full Gram or residual rank feasibility',
            'external_upper_bounds_by_dimension':{13:26,14:28,15:36,16:40,17:48},'templates':results,
            'templates_excluded_by_this_finite_relaxation':0}

if __name__=='__main__':
    import json
    print(json.dumps(run(),indent=2))
