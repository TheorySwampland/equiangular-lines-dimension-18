"""Exact fixed-parent entry, independently reduced to four pairs of integers.

No full spectrum list, cycle labels, optimizer, or previous verifier is read.
The general determinant and spectral arguments are proved in proof.md.
"""
from fractions import Fraction as F
from itertools import product
from math import prod
import random

ROOTS = (-8, -2, -1, 0, 1)
MULTIPLICITIES = (40, 3, 1, 6, 8)


def multiply(a, b):
    """Ascending coefficient convention."""
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] += x*y
    return out


def power(a, n):
    out = [1]
    for _ in range(n):
        out = multiply(out, a)
    return out


def evaluate(a, t):
    value = 0
    for c in reversed(a):
        value = value*t + c
    return value


def congruent(a, b, modulus=4):
    n = max(len(a), len(b))
    return all(((a[i] if i < len(a) else 0) -
                (b[i] if i < len(b) else 0)) % modulus == 0
               for i in range(n))


def norm57(a):
    """Q = (-1+2t)h^2 mod 4, with h the binary lift of sqrt(Q mod 2)."""
    if any(a[i] % 2 for i in range(1, len(a), 2)):
        return False
    h = [a[i] % 2 for i in range(0, len(a), 2)]
    return congruent(a, multiply([-1, 2], multiply(h, h)))


def matmul(A, B):
    return [[sum(x*y for x, y in zip(row, col)) for col in zip(*B)]
            for row in A]


def run():
    if not __debug__:
        raise RuntimeError('Assertions must remain enabled')
    # Cancellation of the forced square factors reduces the norm condition to
    # (t-1) h = (-1+2t) r^2, r monic quadratic modulo two.
    residues = []
    for a, b in product(range(4), repeat=2):
        left = multiply([-1, 1], [b, a, 9, 9, 2])
        good = any(congruent(left, multiply([-1, 2],
                    multiply([v, u, 1], [v, u, 1])))
                   for u, v in product(range(2), repeat=2))
        if good:
            residues.append((a, b))
    assert residues == [(0, 0), (3, 1)]
    forced = [1]
    for t, multiplicity in zip(ROOTS, MULTIPLICITIES):
        forced = multiply(forced, power([-t, 1], multiplicity-1))
    rows = []
    for a, b in product(range(-6, 3), range(-8, 1)):
        polynomial = [b, a, 9, 9, 2]
        weights = [F(evaluate(polynomial, t),
                     2*prod(t-u for u in ROOTS if u != t)) for t in ROOTS]
        direct = norm57(multiply(forced, polynomial))
        assert direct == ((a % 4, b % 4) in residues)
        # The box follows analytically from b<=0, b>=a-2, b<=2a+4.
        if b > 0 or b < a-2 or b > 2*a+4 or not direct:
            continue
        assert min(weights) >= 0 and weights[0] > 0
        assert [sum(w*t**j for w, t in zip(weights, ROOTS))
                for j in range(3)] == [F(1), F(-11, 2), F(89, 2)]
        rows.append({'a': a, 'b': b,
                     'weights': list(map(str, weights)),
                     'U_norm': str(72*weights[1]),
                     'V_norm': str(32*weights[3])})
    assert [(r['a'], r['b']) for r in rows] == [(-5, -7), (-4, -4), (-1, -3), (0, 0)]
    assert [r['U_norm'] for r in rows] == ['1', '0', '5', '4']
    assert [r['V_norm'] for r in rows] == ['7', '4', '3', '0']
    for k in range(1, 16):
        counts = (k, 15-k, 44-k, k-1)
        for j, required in enumerate(MULTIPLICITIES):
            assert sum(c*F(row['weights'][j]) for c, row in zip(counts, rows)) == required
        assert counts[0] > 0 and counts[2]+counts[3] == 43
    # The three independent equations determine all counts from k=n_A.
    # n_B+n_D=14, n_A+n_C=44, n_A-n_D=1.
    assert all(F(row['weights'][2]) == F(v,14) for row,v in zip(rows,(0,1,0,1)))
    for lam in (-5, 7, 9, 11, 13):
        U = F(-(lam+5)*(lam-9)*(lam-11)*(lam-13), 8)
        V = F(-(lam+5)*(lam-7)*(lam-9)*(lam-13), 8)
        E9term = 28 if lam == 9 else 0
        M = (lam+5)-F((lam+5)*(lam-11),2)-E9term
        assert U == (72 if lam == 7 else 0)
        assert V == (32 if lam == 11 else 0)
        assert 2*M == U+V
    # Unbounded Python integer controls supplement, not replace, the general
    # even-order four-factor divisibility proof. No int64 overflow is possible.
    rng = random.Random(20260911072)
    controls = 0
    for n in (2, 4, 8, 58):
        for _ in range(3):
            S = [[0]*n for _ in range(n)]
            for i in range(n):
                for j in range(i):
                    S[i][j] = S[j][i] = rng.choice((-1,1))
            H = [[S[i][j]+5*(i==j) for j in range(n)] for i in range(n)]
            H2=matmul(H,H);H3=matmul(H2,H);H4=matmul(H2,H2)
            assert all(x%2==0 for row in H2 for x in row)
            assert all(x%4==0 for row in H3 for x in row)
            assert all(x%8==0 for row in H4 for x in row)
            F4 = [[int(i==j) for j in range(n)] for i in range(n)]
            for a in (-5,9,11,13):
                F4=matmul(F4,[[S[i][j]-a*(i==j) for j in range(n)] for i in range(n)])
            assert all(x%8==0 for row in F4 for x in row)
            controls += 1
    return {'verified': True, 'parent_spectrum': {'-5':40,'7':3,'9':1,'11':6,'13':8},
            'complete_tail_box_points': 81, 'allowed_residues': residues,
            'complete_types': rows, 'parameter_range':[1,15],
            'count_family':['k','15-k','44-k','k-1'], 'C_plus_D':43,
            'U_scale':72,'U_rank':3,'V_scale':32,'V_rank':6,
            'four_factor_integer_controls':controls,
            'scope':'Exact four-type entry only; general arguments are in proof.md'}

if __name__=='__main__':
    import json
    print(json.dumps(run(),indent=2))
