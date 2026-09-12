"""Exact finite audit for the six-clique transverse-energy theorem.

No spectral candidate list, solver status, or floating root enters this
checker. The even-lattice short-coset classification and the relation to
an actual line system are proved in proof.md. This is not a proof that
all 58-line systems are impossible.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from math import comb
from pathlib import Path
import hashlib
import json
import time

HERE = Path(__file__).resolve().parent
SIG = tuple((1, *v) for v in product((1, -1), repeat=5) if sum(v) == -1)


def transpose(A):
    return list(map(list, zip(*A)))


def multiply(A, B):
    return [[sum(x*y for x, y in zip(a, b)) for b in zip(*B)] for a in A]


def gram(A):
    return multiply(A, transpose(A))


def flat(A):
    return tuple(x for r in A for x in r)


def rank_mod(A, p):
    M = [[int(x) % p for x in r] for r in A]
    rank = 0
    for col in range(len(M[0]) if M else 0):
        q = next((i for i in range(rank, len(M)) if M[i][col]), None)
        if q is None:
            continue
        M[rank], M[q] = M[q], M[rank]
        a = pow(M[rank][col], -1, p)
        M[rank] = [x*a % p for x in M[rank]]
        for i in range(rank+1, len(M)):
            a = M[i][col]
            M[i] = [(x-a*y) % p for x, y in zip(M[i], M[rank])]
        rank += 1
    return rank


def small_coset_grams(k):
    """All labeled Gram matrices in the proved k=3,4,5,6 classification.

    Each returned 6x3 realization has integral Euclidean coordinates.
    Duplicates from signed coordinate isometries are removed by its Gram.
    """
    pool = {}
    def add(u):
        U = gram(u)
        assert all(sum(u[i][j] for i in range(6)) == 0 for j in range(3))
        assert sum(U[i][i] for i in range(6)) == 4*k
        pool[flat(U)] = tuple(tuple(r) for r in u)
    if k == 3:
        for sig in SIG:
            add([(a, -a, 0) for a in sig])
    elif k == 4:
        for i, j in combinations(range(6), 2):
            u = [(0,0,0)]*6
            u[i], u[j] = (2,-2,0), (-2,2,0)
            add(u)
    elif k == 5:
        for i, j in combinations(range(6), 2):
            rest = [a for a in range(6) if a not in (i,j)]
            for positive in combinations(rest, 2):
                u = [(1,-1,0) if a in positive else (-1,1,0) for a in range(6)]
                u[i], u[j] = (1,1,-2), (-1,-1,2)
                add(u)
    elif k == 6:
        axes = [(2,0,0),(-2,0,0),(0,2,0),(0,-2,0),(0,0,2),(0,0,-2)]
        for labels in product(range(6), repeat=6):
            u = [axes[a] for a in labels]
            if all(sum(v[j] for v in u) == 0 for j in range(3)):
                add(u)
        for I in combinations(range(6), 3):
            u = [(0,0,0)]*6
            for i, v in zip(I, ((2,-2,0),(0,2,-2),(-2,0,2))):
                u[i] = v
            add(u)
    else:
        raise ValueError('Only the explicitly proved short-energy cases are supported')
    return [(key, pool[key]) for key in sorted(pool)]


def residue_census():
    # W is determined mod 3 by ten multiplicities. The first two count
    # congruences are sum n=52 and k == sum n^2 - 1 (mod 3).
    pools = {k: small_coset_grams(k) for k in (3,4,5,6)}
    target = {}
    for k, pool in pools.items():
        d = defaultdict(list)
        for g, u in pool:
            d[tuple(-x % 3 for x in g)].append((g,u))
        target[k] = d
    stats = {k: {'short_gram_count':len(pools[k]), 'tested_residue_vectors':0,
                 'compatible_pairs':0} for k in pools}
    survivors = []
    ss = [flat([[s[i]*s[j] for j in range(6)] for i in range(6)]) for s in SIG]
    for residues in product(range(3), repeat=10):
        if sum(residues) % 3 != 1:
            continue
        square = sum(x*x for x in residues) % 3
        needed = [k for k in pools if (k+1) % 3 == square]
        if not needed:
            continue
        W = [[sum(residues[a]*ss[a][6*i+j] for a in range(10)) % 3
              for j in range(6)] for i in range(6)]
        W2 = tuple(x % 3 for x in flat(multiply(W,W)))
        for k in needed:
            stats[k]['tested_residue_vectors'] += 1
            for g,u in target[k].get(W2, []):
                stats[k]['compatible_pairs'] += 1
                if k != 6:
                    raise AssertionError('A claimed excluded short energy survived')
                # Every survivor has three orthogonal opposite pairs.
                U = [list(g[6*i:6*i+6]) for i in range(6)]
                assert all(U[i][i] == 4 for i in range(6))
                assert rank_mod(U, 3) == 3
                assert all(sum(U[i][j] == -4 for j in range(6)) == 1 for i in range(6))
                image = multiply(SIG, u)
                lengths = [sum(z*z for z in v) for v in image]
                one = [i for i, v in enumerate(lengths) if v == 16]
                three = [i for i, v in enumerate(lengths) if v == 48]
                assert len(one) == 6 and len(three) == 4
                a = set(residues[i] for i in one)
                assert a in ({0},{2}) and {residues[i] for i in three} == {1}
                survivors.append({'residues':residues, 'u':u,
                                  'single_axis_residue':next(iter(a))})
    assert {k: x['short_gram_count'] for k,x in stats.items()} == {3:10,4:15,5:45,6:90}
    assert [stats[k]['compatible_pairs'] for k in (3,4,5,6)] == [0,0,0,30]
    assert [stats[k]['tested_residue_vectors'] for k in (3,4,5,6)] == [6561,6642,6480,6561]
    return stats, survivors


def zero_coupling_controls():
    # An actual C=0 implies W annihilates all present signatures mod3,
    # stronger than W^2=0. At least eight pillars are occupied.
    ranks = [rank_mod([SIG[i] for i in I],3) for I in combinations(range(10),8)]
    assert ranks == [5]*45
    assert F(52*52,7) > 364
    assert (52-10) % 3 == 0
    assert (10+6*((52-10)//3)) % 9 == 4
    assert 358 % 9 != 4
    assert 52 % 7 != 0  # S=364, C=0 would require every occupied n_i=7.
    return {'eight_signature_spanning_checks':len(ranks),
            'zero_coupling_requires_all_pillars_1_mod_3':True,
            'zero_coupling_V_upper_bound':max(v for v in range(357) if v%2==0 and v%9==4),
            'S364_row_energy_contradiction':True}


def compressed_integer_matrix(residues, u):
    W = multiply(transpose(SIG), [[n*v for v in s] for n,s in zip(residues,SIG)])
    return [[W[i][j]-60*int(i==j)+10 for j in range(6)]
            + [2*v for v in u[i]] for i in range(6)] + [
            [2*u[j][i] for j in range(6)] + [0]*3 for i in range(3)]


def trace_cube(A):
    A3 = multiply(multiply(A,A),A)
    return sum(A3[i][i] for i in range(len(A)))


def boundary_358(survivors):
    assert [k for k in range(7) if (k-357)%3 == 0] == [0,3,6]
    values = Counter()
    for row in survivors:
        M = compressed_integer_matrix(row['residues'], row['u'])
        cube = trace_cube(M)
        assert cube % 9 in (3,6)
        values[row['single_axis_residue'], cube, cube % 9] += 1
    assert values == {(0,-868800,6):15,(2,-361536,3):15}
    # The faithful physical block is 6*(F-16I), with added/removed zero
    # eigenspaces only, so its cube trace is divisible by 6^3=216.
    assert 216 % 9 == 0
    lower = []
    for a in range(14,53):
        q,r = divmod(52-a,9)
        lower.append(a*a+(9-r)*q*q+r*(q+1)**2)
    assert min(lower) == lower[0] == 358 > 356
    assert lower == sorted(lower)
    return {'cubic_trace_obstructions':[
                {'single_axis_residue':a,'cube_trace':t,'mod9':r,'labeled_cases':c}
                for (a,t,r),c in sorted(values.items())],
            'required_trace_divisibility':216,
            'absent_pillars_included':True,
            'sum_of_squares_upper_bound':356,'largest_pillar_at_most':13,
            'occupied_pillars_at_least':8,
            'all_large_pillar_minimums_checked':len(lower)}


def five_core_lattice():
    types = [tuple(-1 if i in A else 1 for i in range(5))
             for a in (0,1,2) for A in combinations(range(5),a)]
    projection = [[F(sum(x*y for x,y in zip(a,b))+sum(a)*sum(b),6)
                   for b in types] for a in types]
    checks = 0
    for i,a in enumerate(types):
        assert F(3,2)*(5-projection[i][i]) in (0,4,6)
        for j,b in enumerate(types):
            for sign in (-1,1):
                x = F(3,2)*(sign-projection[i][j])
                assert x.denominator == 1
                checks += 1
    residue = [[-(sum(x*y for x,y in zip(a,b))+sum(a)*sum(b)) % 3
                for b in types] for a in types]
    assert rank_mod(residue,3)==4
    return {'oriented_sign_types':len(types),'scaled_pair_integrality_checks':checks,
            'universal_residual_norms':[0,4,6],'type_residue_rank_mod3':4}


def run():
    st = time.monotonic()
    assert len(SIG)==10 and all(sum(s)==0 for s in SIG)
    stats, survivors = residue_census()
    payload = json.dumps(survivors,separators=(',',':')).encode()
    result = {'verified_finite_checks':True,
              'scope':'Finite arithmetic for a uniform six-clique coupling and size bound; NOT full 58-line nonexistence',
              'five_core_scaled_lattice':five_core_lattice(),
              'short_coset_census':stats,
              'residue_survivor_sha256':hashlib.sha256(payload).hexdigest(),
              'zero_coupling':zero_coupling_controls(),
              'S358_boundary':boundary_358(survivors),
              'uniform_conclusion':{'six_negative_core':True,'main_points':52,
                                   'sum_squared_pillar_sizes_max':356,
                                   'largest_pillar_max':13,
                                   'coupling_k_zero_or_at_least':6},
              'general_58_decided':False,
              'new_complete_parent_spectra_excluded':0,
              'seconds':time.monotonic()-st}
    (HERE/'finite-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    (HERE/'residue-survivors.json').write_text(json.dumps(survivors,indent=2)+'\n')
    return result

if __name__=='__main__':
    print(json.dumps(run(),ensure_ascii=False,indent=2))
