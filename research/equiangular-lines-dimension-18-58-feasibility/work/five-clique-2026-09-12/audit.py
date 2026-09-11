"""Independent coefficient audit by ALL 720 orderings of each six-point matrix.

The primary generator contracts unordered subsets and orbit sizes. This
checker instead counts ordered four-root/two-extension flags directly,
uses a separately inverted physical Gram (diagonal 5), and compares all
208 quadratic coefficients. SymPy is optional for this audit only.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb
from pathlib import Path
import copy
import json
import time
import sympy as sp
from model import blocks, quadratic_coefficients
from verify import check_certificate

HERE = Path(__file__).resolve().parent


def signed_matrix(n, mask):
    S = [[0 if i == j else 1 for j in range(n)] for i in range(n)]
    k = 0
    for i in range(1, n):
        for j in range(i+1, n):
            S[i][j] = S[j][i] = -1 if mask & (1 << k) else 1
            k += 1
    return S


def rooted(S, p):
    orient = [1] + [S[p[0]][i] for i in p[1:]]
    return [[orient[i]*orient[j]*S[p[i]][p[j]] for j in range(len(p))]
            for i in range(len(p))]


def bits(S, n):
    return sum((S[i][j] == -1) * 2**k
               for k, (i, j) in enumerate(combinations(range(1, n), 2)))


def vector_type(S, v):
    return sum((S[v][i] == -1) * 2**(3-i) for i in range(1, 4))


def physical_geometry(mask):
    S = signed_matrix(4, mask)
    B = sp.Matrix([[5 if i == j else S[i][j] for j in range(4)] for i in range(4)])
    Bi = B.inv()
    us = [sp.Matrix([1, *x]) for x in product((1, -1), repeat=3)]
    inner = [[F((u.T*Bi*v)[0]) for v in us] for u in us]
    return inner, [(5-inner[i][i])/5 for i in range(8)]


def run():
    start = time.monotonic()
    data = json.loads((HERE/'certificate.json').read_text())
    reps = data['representatives']
    geom = {a: physical_geometry(a) for a in (0, 1, 7)}
    all_orbits, coefficient_checks, ordered_flags = [], 0, 0
    independent_rows = [[F(0)]*16 for _ in data['terms']]
    for cid, rep in enumerate(reps):
        S = signed_matrix(6, rep)
        hist, orbit = Counter(), set()
        for p in permutations(range(6)):
            T = rooted(S, p)
            orbit.add(bits(T, 6))
            a = bits(T, 4)
            if a in geom:
                hist[a, vector_type(T, 4), vector_type(T, 5), T[4][5]] += 1
            ordered_flags += 1
        assert min(orbit) == rep and len(orbit) == data['orbit_sizes'][cid]
        assert all(not (orbit & old) for old in all_orbits)
        all_orbits.append(orbit)
        for tindex, term in enumerate(data['terms']):
            anchor, k = term['anchor_mask'], term['degree']
            proj, norm = geom[anchor]
            z = term['vector']
            z0, w = (z[0], z[1:]) if k == 0 else (0, z)
            value = F(0)
            for (a, i, j, sign), count in hist.items():
                if a != anchor:
                    continue
                t = (sign - proj[i][j])/5
                h = F(1) if k == 0 else t if k == 1 else (14*t*t-norm[i]*norm[j])/13
                expr = F(w[i]**2)*norm[i]**k/54 + F(53, 54)*w[i]*w[j]*h
                if k == 0:
                    expr += z0*z0 + 2*z0*w[i]
                value += F(count, 720)*expr
            independent_rows[tindex][cid] = value
            primary = quadratic_coefficients(blocks()[anchor, k], list(map(F, z)))[cid]
            assert primary == value, (cid, tindex)
            coefficient_checks += 1
    assert set.union(*all_orbits) == set(range(1024))
    coefficients = [sum(F(term['weight'])*independent_rows[i][j]
                        for i, term in enumerate(data['terms'])) for j in range(16)]
    assert list(map(str, coefficients)) == data['coefficients']

    # Each six-point Gram 5I+S is PSD by diagonal dominance. For N=6,
    # test all nine forms on every one of these actual configurations.
    # A real symmetric matrix is PSD iff det(tI+M) has nonnegative
    # coefficients: a negative eigenvalue would give a positive root.
    psd_checks = 0
    for B in blocks(6).values():
        for A in B:
            M = sp.Matrix(A)
            assert M == M.T
            assert all(x >= 0 for x in (-M).charpoly().all_coeffs())
            psd_checks += 1
    # Also an actual 18-line all-positive Gram, 4I+J, in dimension 18.
    for B in blocks(18).values():
        M = sp.Matrix(B[0])
        assert all(x >= 0 for x in (-M).charpoly().all_coeffs())
        psd_checks += 1

    # Make sure gaps, signs and structural exclusions are really checked.
    attacks = []
    changed = copy.deepcopy(data)
    for term in changed['terms']:
        term['weight'] = '0'
    attacks.append(('zero_all_weights', changed))
    changed = copy.deepcopy(data)
    changed['terms'][0]['weight'] = '-1'
    attacks.append(('negative_sos_weight', changed))
    changed = copy.deepcopy(data)
    changed['forbidden_representatives'] = changed['forbidden_representatives'][:-1]
    attacks.append(('omit_a_forbidden_type', changed))
    changed = copy.deepcopy(data)
    changed['orbit_sizes'][0] += 1
    attacks.append(('corrupt_orbit_mass', changed))
    rejected = []
    for name, changed in attacks:
        try:
            check_certificate(changed)
        except (ValueError, AssertionError):
            rejected.append(name)
        else:
            raise AssertionError('Mutation accepted: '+name)

    result = {'verified': True, 'coefficient_method': 'Direct ordered-six flags, independent physical Gram inversion',
              'permutations_checked': ordered_flags, 'quadratic_coefficients_compared': coefficient_checks,
              'normalized_masks_partitioned': 1024,
              'actual_configuration_psd_checks': psd_checks,
              'mutations_rejected': rejected, 'seconds': time.monotonic()-start,
              'scope': 'Independent implementation and finite controls; not a Lean formalization or a different mathematical proof.'}
    (HERE/'independent-audit.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    return result


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
