"""Independent signature-key probability decoder, inherited from post-barrier review.
No geometric array indices or the main probability decoder are used.
"""
from fractions import Fraction as F
from itertools import permutations
def key(t):
    return tuple(t[0]), tuple(t[1])

def transform(t, perm):
    neg, signs = t
    extended = (*perm, 4)
    out = [0] * 4
    for i in range(4):
        out[perm[i]] = signs[i]
    return tuple(sorted(extended[i] for i in neg)), tuple(out)

def inverse(B):
    n = len(B)
    M = [[F(x) for x in row] + [F(i == j) for j in range(n)] for i, row in enumerate(B)]
    determinant = F(1)
    for j in range(n):
        pivot = next(i for i in range(j, n) if M[i][j])
        if pivot != j:
            M[pivot], M[j] = M[j], M[pivot]
            determinant = -determinant
        v = M[j][j]
        determinant *= v
        M[j] = [x / v for x in M[j]]
        for i in range(n):
            if i != j:
                v = M[i][j]
                M[i] = [a - v*b for a, b in zip(M[i], M[j])]
    return [row[n:] for row in M], determinant

def decode(data):
    perms = list(permutations(range(4)))
    p, q = {}, {}
    for record in data['point_orbits']:
        for perm in perms:
            a = transform(key(record['type']), perm)
            value = F(record['p'])
            if a in p:
                assert p[a] == value
            p[a] = value
    for record in data['pair_orbits']:
        for perm in perms:
            a = transform(key(record['left']), perm)
            b = transform(key(record['right']), perm)
            a, b = sorted((a, b))
            k = a, b, record['sign']
            value = F(record['p'])
            if k in q:
                assert q[k] == value
            q[k] = value
    assert all(x >= 0 for x in p.values()) and all(x >= 0 for x in q.values())
    assert sum(p.values()) == 1
    types = sorted(p)
    orbits, seen = [], set()
    for a in types:
        if a not in seen:
            orbit = sorted({transform(a, perm) for perm in perms})
            orbits.append(orbit)
            seen.update(orbit)
    assert len(types) == 104 and len(orbits) == 10
    def at(a, b):
        a, b = sorted((a, b))
        return sum(q.get((a, b, sign), F(0)) for sign in (-1, 1))
    for a in types:
        assert sum(at(a, b) for b in types) == p[a]
    return types, orbits, p, q, at

