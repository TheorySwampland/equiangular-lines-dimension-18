"""Exact common Gram interfaces for the minimal-four-exception branch.

All integer array arithmetic has explicit pre-operation bounds. A geometric
resource guard is an error/OPEN condition, never an exclusion certificate.
"""
from __future__ import annotations
from itertools import combinations, combinations_with_replacement, product
from math import comb, isqrt, lcm
from pathlib import Path
import hashlib, json, sys
import numpy as np
import sympy as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'route-review-2026-09-12'))
import exact


def require(test: bool, message: str) -> None:
    if not test:
        raise ValueError(message)


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, separators=(',', ':')).encode()).hexdigest()


def core(a_count: int = 4, b_count: int = 2) -> list[list[int]]:
    """Nine-point anchor + a_count A and b_count B, all mutual products +1.

    Natural labels: c_0,...,c_4,x_0,...,x_3. The A and B columns to
    the nine anchor points are (1,1,1,-1,-1;-1,1,1,1) and
    (1,1,-1,1,-1;-1,1,1,1), respectively. Normalize the first row.
    """
    require(a_count >= 0 and b_count >= 0, 'negative multiplicity')
    n = 9 + a_count + b_count
    G = [[5 if i == j else 1 for j in range(n)] for i in range(n)]
    for i in range(5):
        for j in range(5):
            G[i][j] = 6 * int(i == j) - 1
        for j in range(4):
            G[i][5+j] = G[5+j][i] = 1 - 2 * int(i == j)
    columns = [[1,1,1,-1,-1,-1,1,1,1]] * a_count + [[1,1,-1,1,-1,-1,1,1,1]] * b_count
    for j, column in enumerate(columns, 9):
        for i, entry in enumerate(column):
            G[i][j] = G[j][i] = entry
    signs = [1] + G[0][1:]
    return [[signs[i] * signs[j] * G[i][j] for j in range(n)] for i in range(n)]


def checked_array(values) -> np.ndarray:
    flat = [int(x) for row in values for x in row]
    require(all(abs(x) < 2**60 for x in flat), 'integer array bound')
    return np.asarray(values, dtype=np.int64)


def validate(K: list[list[int]]) -> int:
    n = len(K)
    require(n > 0 and all(len(row) == n for row in K), 'non-square Gram')
    require(all(type(x) is int for row in K for x in row), 'Gram entries must be integers')
    require(all(K[i][i] == 5 for i in range(n)), 'wrong norms')
    require(all(K[i][j] == K[j][i] and abs(K[i][j]) == 1 for i in range(n) for j in range(i)), 'wrong inner products')
    ok, rank = exact.psd_rank(K)
    require(ok and 1 <= rank <= 18, 'Gram must be PSD of admissible rank')
    return rank


def positions(K: list[list[int]], main_only: bool = True) -> dict:
    r = validate(K)
    if main_only:
        require([row[:9] for row in K[:9]] == core(0, 0), 'wrong specified anchor')
    S = sp.Matrix(K)
    basis = list(S.rref()[1])
    require(len(basis) == r and basis[0] == 0, 'independent basis error')
    B = S.extract(basis, basis)
    R = B.inv()
    D = lcm(*(int(x.q) for x in R))
    C = checked_array((D * R).tolist())
    require(B * sp.Matrix(C.tolist()) == D * sp.eye(r), 'inverse identity')
    bound = max(abs(int(x)) for x in C.flat)
    require(r * r * bound < 2**60 and 5 * D < 2**60, 'quadratic overflow guard')
    labels = np.arange(1 << (r-1), dtype=np.int64)
    V = np.c_[np.ones(len(labels), dtype=np.int64), 1 - 2 * ((labels[:,None] >> np.arange(r-1)) & 1)]
    d = 5 * D - np.einsum('ij,ij->i', V @ C, V)
    keep = (d == 0) if r == 18 else (d >= 0)
    V, d = V[keep], d[keep]
    require(r * 5 * bound < 2**60, 'dependent-column product overflow')
    CK = C @ checked_array(S.extract(basis, range(len(K))).tolist())
    require(r * max(abs(int(x)) for x in CK.flat) < 2**60, 'dependent-column evaluation overflow')
    H = V @ CK
    keep = (np.abs(H) == D).all(axis=1)
    V, d, H = V[keep], d[keep], H[keep] // D
    if main_only:
        keep = np.abs(H[:,0] - H[:,1:5].sum(axis=1)) == 1
        V, d, H = V[keep], d[keep], H[keep]
    return {'K':K, 'rank':r, 'basis':basis, 'C':C, 'D':D, 'V':V, 'H':H, 'd':d}


def squarefree(n: int) -> int:
    require(n > 0, 'nonpositive square class')
    result, p = 1, 2
    while p * p <= n:
        parity = 0
        while n % p == 0:
            n //= p
            parity ^= 1
        if parity:
            result *= p
        p += 1
    return result * n


def graph_groups(P: dict):
    r, D, C = P['rank'], P['D'], P['C']
    require(r in (17, 18), 'residual dimension exceeds one: use joint Gram branching')
    if r == 18:
        groups = [0]
        classes = np.zeros(len(P['d']), dtype=np.int64)
    else:
        cache = {int(d): squarefree(int(d)) if d else 0 for d in set(P['d'])}
        classes = np.array([cache[int(d)] for d in P['d']], dtype=np.int64)
        groups = sorted(set(map(int, classes)) - {0})
    for c in groups:
        inds = np.flatnonzero((classes == c) | (classes == 0))
        V, H, d = P['V'][inds], P['H'][inds], P['d'][inds]
        orient = np.ones(len(d), dtype=np.int64)
        if r == 17:
            pos = np.flatnonzero(d > 0)
            V, H = np.r_[V, V[pos]], np.r_[H, H[pos]]
            orient, d = np.r_[orient, -np.ones(len(pos), dtype=np.int64)], np.r_[d, d[pos]]
        n = len(V)
        require(n <= 10000, 'graph resource guard; branch must remain OPEN')
        w = np.array([int(o) * isqrt(int(v) // c) if c else 0 for o,v in zip(orient,d)], dtype=np.int64)
        require(all(c * int(x)**2 == int(v) for x,v in zip(w,d)), 'wrong radical coordinates')
        maxd = max(map(int,d), default=0)
        require(r*r*max(abs(int(x)) for x in C.flat) + maxd < 2**60, 'inner product overflow guard')
        numerators = V @ C @ V.T + c * np.outer(w, w)
        A = np.abs(numerators) == D
        np.fill_diagonal(A, False)
        require(np.array_equal(A, A.T), 'asymmetric compatibility graph')
        adj = [sum(1 << int(j) for j in np.flatnonzero(row)) for row in A]
        yield {'class':int(c), 'V':V, 'H':H, 'd':d, 'w':w, 'orient':orient, 'adj':adj,
               'graph_hash':digest([str(x) for x in adj]), 'position_hash':digest([H.tolist(),w.tolist(),c,D])}


def quotas(K, H) -> list[dict]:
    """Only valid under the stated global minimum of four exceptions."""
    S = np.array(K, dtype=np.int64)
    V = np.asarray(H, dtype=np.int64)
    out = []
    for ids in combinations(range(len(K)), 5):
        signs = np.array([1] + [-int(S[ids[0], j]) for j in ids[1:]], dtype=np.int64)
        if not np.array_equal(signs[:,None]*S[np.ix_(ids,ids)]*signs[None,:], 6*np.eye(5,dtype=np.int64)-1):
            continue
        fixed = int(np.count_nonzero(np.abs(S[:,ids] @ signs) == 3))
        lower = 4 - fixed
        if lower <= 0:
            continue
        members = np.flatnonzero(np.abs(V[:,ids] @ signs) == 3)
        out.append({'ids':list(ids), 'signs':signs.tolist(), 'fixed':fixed, 'lower':lower,
                    'mask':sum(1 << int(i) for i in members)})
    return out


def joint_triples(P: dict, max_raw: int = 200000) -> dict:
    """Complete multiset/sign branching on three required exception lines."""
    options = [q for q in quotas(P['K'], P['H']) if q['lower'] >= 3]
    require(options, 'no certified mandatory triple available')
    q = min(options, key=lambda a:(a['mask'].bit_count(), a['ids']))
    ids = [i for i in range(len(P['V'])) if q['mask'] >> i & 1]
    raw = 8 * comb(len(ids) + 2, 3)
    require(raw <= max_raw, 'joint branching guard; subtree must remain OPEN')
    V, d, C, D = P['V'][ids], P['d'][ids], P['C'], P['D']
    Q = V @ C @ V.T
    counts = {'raw':0, 'pair_psd':0, 'rank0':0, 'rank1':0, 'rank2':0, 'rank3':0}
    result = []
    for i,j,k in combinations_with_replacement(range(len(ids)), 3):
        a,b,c = map(int, d[[i,j,k]])
        for signs in product((-1,1), repeat=3):
            counts['raw'] += 1
            u, v, w = signs[0]*D-int(Q[i,j]), signs[1]*D-int(Q[i,k]), signs[2]*D-int(Q[j,k])
            minors = (a*b-u*u, a*c-v*v, b*c-w*w)
            if min(minors) < 0:
                continue
            counts['pair_psd'] += 1
            det = a*b*c + 2*u*v*w - a*w*w - b*v*v - c*u*u
            if det < 0:
                continue
            rank = 3 if det else (2 if any(minors) else (1 if a+b+c else 0))
            if rank + P['rank'] > 18:
                continue
            counts['rank'+str(rank)] += 1
            result.append({'types':[i,j,k], 'signs':list(signs), 'residual_rank':rank})
    require(counts['raw'] == raw, 'incomplete multiset domain')
    return {'quota':{k:v for k,v in q.items() if k != 'mask'}, 'type_indices':ids, 'counts':counts, 'triples':result}


def extend_triple(P: dict, branch: dict, triple: dict) -> list[list[int]]:
    indices = [branch['type_indices'][i] for i in triple['types']]
    H = P['H'][indices].tolist()
    a,b,c = triple['signs']
    tail = [[5,a,b],[a,5,c],[b,c,5]]
    K = [list(row) + [h[i] for h in H] for i,row in enumerate(P['K'])]
    K.extend(h + tail[i] for i,h in enumerate(H))
    require(validate(K) == P['rank'] + triple['residual_rank'], 'joint rank mismatch')
    return K
