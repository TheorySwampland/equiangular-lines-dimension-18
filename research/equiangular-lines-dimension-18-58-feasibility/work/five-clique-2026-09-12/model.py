"""Exact six-point switching model for a five-negative-clique forcing lemma.

All vectors in the moment formulas have unit norm and angle cosine 1/5.
The verifier needs only Python's standard library. No characteristic
polynomial, historic deletion list, numerical roots or solver is read.
"""
from collections import deque
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import comb


@lru_cache(None)
def edges(n):
    return tuple(combinations(range(1, n), 2))


def matrix(n, mask):
    out = [[int(i != j) for j in range(n)] for i in range(n)]
    for k, (i, j) in enumerate(edges(n)):
        if mask >> k & 1:
            out[i][j] = out[j][i] = -1
    return out


def encode(S):
    return sum((S[i][j] * S[0][i] * S[0][j] < 0) << k
               for k, (i, j) in enumerate(edges(len(S))))


@lru_cache(None)
def classes(n):
    """All switching/permutation classes, with an exhaustive orbit partition."""
    es = edges(n)
    labels = [-1] * (1 << len(es))
    actions = []
    def bit(i, j):
        return 0 if i == 0 or j == 0 or i == j else 1 << es.index(tuple(sorted((i, j))))
    for k in range(n - 1):
        p = list(range(n))
        p[k], p[k + 1] = p[k + 1], p[k]
        actions.append([bit(p[i], p[j]) ^ bit(p[0], p[i]) ^ bit(p[0], p[j])
                        for i, j in es])
    reps, sizes = [], []
    for seed in range(len(labels)):
        if labels[seed] >= 0:
            continue
        cid = len(reps)
        reps.append(seed)
        labels[seed] = cid
        todo, size = deque([seed]), 0
        while todo:
            x = todo.popleft()
            size += 1
            for rows in actions:
                y = sum(((x & r).bit_count() % 2) << k for k, r in enumerate(rows))
                if labels[y] < 0:
                    labels[y] = cid
                    todo.append(y)
        sizes.append(size)
    assert sum(sizes) == len(labels) and min(labels) >= 0
    return tuple(reps), tuple(sizes), tuple(labels)


def inverse(A):
    n = len(A)
    M = [[F(x) for x in row] + [F(i == j) for j in range(n)]
         for i, row in enumerate(A)]
    for k in range(n):
        pivot = next((i for i in range(k, n) if M[i][k]), None)
        if pivot is None:
            raise ValueError('Singular anchor')
        M[k], M[pivot] = M[pivot], M[k]
        a = M[k][k]
        M[k] = [x / a for x in M[k]]
        for i in range(n):
            if i != k:
                a = M[i][k]
                M[i] = [x - a * y for x, y in zip(M[i], M[k])]
    return [r[n:] for r in M]


def append(S, u, v=None, sign=1):
    T = [r + [u[i]] + ([] if v is None else [v[i]]) for i, r in enumerate(S)]
    T.append(u + [0] + ([] if v is None else [sign]))
    if v is not None:
        T.append(v + [sign, 0])
    return T


def negative_cliques(S, k=5):
    return [I for I in combinations(range(len(S)), k)
            if all(S[i][j] * S[I[0]][i] * S[I[0]][j] == -1
                   for i, j in combinations(I[1:], 2))]


@lru_cache(None)
def marginals():
    """Probability of each exact normalized m-mask as a linear form in q_6."""
    out = {}
    for m in (4, 5, 6):
        reps, sizes, labels = classes(m)
        for i in range(len(reps)):
            out[m, i] = [F(0)] * len(classes(6)[0])
        for j, mask in enumerate(classes(6)[0]):
            S = matrix(6, mask)
            for I in combinations(range(6), m):
                c = labels[encode([[S[i][k] for k in I] for i in I])]
                out[m, c][j] += F(1, comb(6, m) * sizes[c])
    return out


def density(S):
    n = len(S)
    return marginals()[n, classes(n)[2][encode(S)]]


@lru_cache(None)
def geometry(anchor):
    S = matrix(4, anchor)
    G = [[F(i == j) + F(S[i][j], 5) for j in range(4)] for i in range(4)]
    Gi = inverse(G)
    types = [[1] + list(v) for v in product((1, -1), repeat=3)]
    proj = [[sum(F(u[i] * v[j], 25) * Gi[i][j] for i in range(4) for j in range(4))
             for v in types] for u in types]
    a = [1 - proj[i][i] for i in range(8)]
    assert min(a) > 0
    return S, types, proj, a


def kernel(k, t, a, b, dim=14):
    if k == 0:
        return F(1)
    if k == 1:
        return t
    if k == 2:
        return (dim * t * t - a * b) / (dim - 1)
    raise ValueError('Only degrees 0, 1, 2 are implemented')


@lru_cache(None)
def blocks(N=58, dimension=18):
    if N < 6 or dimension <= 5:
        raise ValueError('Invalid size or residual dimension')
    nv = len(classes(6)[0])
    answer = {}
    for anchor in classes(4)[0]:
        S, us, proj, norms = geometry(anchor)
        mu = [density(append(S, u)) for u in us]
        mass = density(S)
        c = N - 4
        for k in (0, 1, 2):
            offset = int(k == 0)
            size = 8 + offset
            B = [[[F(0) for _ in range(size)] for _ in range(size)] for _ in range(nv)]
            if offset:
                for v in range(nv):
                    B[v][0][0] = mass[v]
                    for i in range(8):
                        B[v][0][i+1] = B[v][i+1][0] = mu[i][v]
            for i, u in enumerate(us):
                for v in range(nv):
                    B[v][i+offset][i+offset] += mu[i][v] * norms[i]**k / c
                for j, w in enumerate(us):
                    for sign in (1, -1):
                        pair = density(append(S, u, w, sign))
                        h = F(c-1, c) * kernel(k, F(sign, 5)-proj[i][j],
                                             norms[i], norms[j], dimension-4)
                        for v in range(nv):
                            B[v][i+offset][j+offset] += pair[v] * h
            assert all(Bv[i][j] == Bv[j][i] for Bv in B
                       for i in range(size) for j in range(size))
            answer[anchor, k] = B
    return answer


def quadratic_coefficients(B, z):
    if len(z) != len(B[0]):
        raise ValueError('Certificate vector has incorrect length')
    return [sum(z[i] * A[i][j] * z[j] for i in range(len(z)) for j in range(len(z)))
            for A in B]


def psd_rank(A):
    """Exact symmetric LDL test, including every zero-pivot row."""
    n = len(A)
    M = [[F(x) for x in row] for row in A]
    if any(M[i][j] != M[j][i] for i in range(n) for j in range(n)):
        raise ValueError('Non-symmetric input')
    rank = 0
    for k in range(n):
        q = M[k][k]
        if q < 0:
            return False, rank
        if q == 0:
            if any(M[k][j] for j in range(k+1, n)):
                return False, rank
            continue
        rank += 1
        for i in range(k+1, n):
            for j in range(i, n):
                M[j][i] = M[i][j] = M[i][j] - M[k][i] * M[k][j] / q
    return True, rank
