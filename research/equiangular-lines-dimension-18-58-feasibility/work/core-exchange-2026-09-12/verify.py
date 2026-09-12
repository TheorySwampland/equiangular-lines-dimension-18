"""Exact finite verification of the five-exception core-exchange certificate.

The proof that these operators represent every applicable line system is in
proof.md. This script does not decide general 58-line existence.
"""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import hashlib
import json
import time

HERE = Path(__file__).resolve().parent


def transpose(A):
    return [list(row) for row in zip(*A)]


def multiply(A, B):
    return [[sum(x*y for x, y in zip(a, b)) for b in zip(*B)] for a in A]


def trace(A):
    return sum(A[i][i] for i in range(len(A)))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def determinant(A):
    M = [[F(x) for x in row] for row in A]
    out = F(1)
    for j in range(len(M)):
        p = next((i for i in range(j, len(M)) if M[i][j]), None)
        if p is None:
            return F(0)
        if p != j:
            M[p], M[j] = M[j], M[p]
            out = -out
        q = M[j][j]
        out *= q
        for i in range(j+1, len(M)):
            a = M[i][j]/q
            for k in range(j+1, len(M)):
                M[i][k] -= a*M[j][k]
    return out


def psd_rank(A):
    M = [[F(x) for x in row] for row in A]
    rank = 0
    for k in range(len(M)):
        a = M[k][k]
        if a < 0:
            return False, None
        if a == 0:
            if any(M[k][j] for j in range(k+1, len(M))):
                return False, None
        else:
            rank += 1
            for i in range(k+1, len(M)):
                for j in range(i, len(M)):
                    M[j][i] = M[i][j] = M[i][j]-M[k][i]*M[k][j]/a
    return True, rank


def inverse(A):
    n = len(A)
    M = [[F(x) for x in row]+[F(i == j) for j in range(n)]
         for i, row in enumerate(A)]
    for j in range(n):
        p = next(i for i in range(j, n) if M[i][j])
        M[j], M[p] = M[p], M[j]
        a = M[j][j]
        M[j] = [x/a for x in M[j]]
        for i in range(n):
            if i != j:
                a = M[i][j]
                M[i] = [x-a*y for x, y in zip(M[i], M[j])]
    return [row[n:] for row in M]


def exception_gram(labels):
    m = 5+len(labels)
    B = [[0]*m for _ in range(m)]
    for i in range(m):
        B[i][i] = 5
        for j in range(i):
            if i < 5:
                v = -1
            elif j < 5:
                v = -1 if j == labels[i-5] else 1
            else:
                v = 1
            B[i][j] = B[j][i] = v
    return B


def coefficients():
    B = exception_gram(list(range(5)))
    assert psd_rank(B) == (True, 9)
    z = [1]*5+[0]*5
    U = [[[F(0)]*10 for _ in range(10)] for _ in range(4)]
    for i in range(10):
        for j in range(10):
            U[0][i][j] = z[i]*z[j]
            U[1][i][j] = int(i == j and i < 5)
            U[2][i][j] = int(i == j and i >= 5)
            U[3][i][j] = int(abs(i-j) == 5)
    UB = [multiply(u, B) for u in U]
    Q = [[F(0)]*5 for _ in range(5)]
    Q[0][0] = 18
    for i in range(4):
        Q[0][i+1] = Q[i+1][0] = trace(UB[i])
        for j in range(4):
            Q[i+1][j+1] = trace(multiply(UB[i], UB[j]))
    expected = [[18,5,25,25,-10], [5,25,5,45,30],
                [25,5,145,25,-90], [25,45,25,145,-10],
                [-10,30,-90,-10,260]]
    assert Q == expected
    a = [F(46,3), -F(1), F(2,3), F(1,3), F(2,3)]
    A2 = sum(a[i]*Q[i][j]*a[j] for i in range(5) for j in range(5))
    assert A2 == 4712
    for x in range(49):
        FA = dot(a, [290,98,410,410,8*x-196])
        assert FA == 4628+F(16*x,3)
        assert 4756-2*FA+A2 == F(4,3)*(159-8*x)
    assert 4756-2*(4628+F(16*20,3))+A2 == -F(4,3)
    assert 159//8 == 19
    return B, Q, a


def signatures_and_pivots(B):
    accepted = 0
    pivot_tests = 0
    I = list(range(9))
    D = [[B[i][j] for j in I] for i in I]
    Di = inverse(D)
    kinds = {}
    for T in combinations(range(5), 2):
        first = [-1 if i in T else 1 for i in range(5)]
        for second in product((-1,1), repeat=5):
            b = first+list(second)
            if sum(second) != 3:
                continue
            accepted += 1
            j = second.index(-1)
            bb = b[:9]
            c = [dot(row, bb) for row in Di]
            assert [dot([B[k][i] for i in I], c) for k in range(10)] == b
            projection = dot(bb, c)
            expected = F(13,5) if j in T else F(9,5)
            assert projection == expected
            kinds[str(expected)] = kinds.get(str(expected), 0)+1
            assert dot(first, second) == -1+4*int(j in T)
            for a in range(5):
                u = [1]*5+[0]*5
                u[a] -= 1
                u[5+a] -= 1
                value = dot(u, b)
                assert abs(value) == (3 if (j == a and a in T) else 1)
                pivot_tests += 1
    assert accepted == 50 and kinds == {'13/5':20,'9/5':30}
    for a in range(5):
        ids = [i for i in range(5) if i != a]+[5+a]
        sg = [1]*4+[-1]
        assert all(B[ids[i]][ids[j]]*sg[i]*sg[j] == -1
                   for i in range(5) for j in range(i))
        u = [1]*5+[0]*5
        u[a] -= 1
        u[5+a] -= 1
        counts = [abs(dot(u, [B[i][j] for i in range(10)])) for j in range(10)]
        assert counts.count(3) == 1 and counts[a] == 3
    return {'signature_box':320, 'compatible_signatures':accepted,
            'projection_norm_counts':kinds, 'point_pivot_tests':pivot_tests,
            'negative_five_pivot_grams':5}


def exception_shapes():
    allowed = set()
    for n in product(range(4), repeat=5):
        if not 1 <= sum(n) <= 5:
            continue
        if sum(F(x,6-x) for x in n) > 1:
            continue
        if sum(x >= 2 for x in n) >= 2:
            continue  # The independently stated odd-unit obstruction.
        shape = tuple(sorted((x for x in n if x), reverse=True))
        allowed.add(shape)
    assert {p for p in allowed if sum(p) == 5} == {(1,1,1,1,1)}
    remaining = sorted(p for p in allowed if 2 <= sum(p) <= 4)
    assert remaining == [(1,1),(1,1,1),(1,1,1,1),(2,),(2,1),(2,1,1),(3,)]
    # A negative pair of differently labeled exceptions gives x+y-z of norm one.
    B = exception_gram([0,1])
    B[5][6] = B[6][5] = -1
    c = [-1]*5+[1,1]
    assert dot(c, [dot(row,c) for row in B]) == 1 and sum(c)%2
    B9 = exception_gram([0,0,1,1])
    u = [2,2,3,3,3,-1,-1,-1,-1]
    assert dot(u,[dot(row,u) for row in B9]) == 1 and sum(u)%2
    return {'two_double_pillars_odd_unit_checked':True, 'count_boxes':4**5, 'shapes_before_core_exchange':list(map(list,sorted(allowed))),
            'selected_core_shapes_after_six_case_reduction':list(map(list,remaining)),
            'negative_exception_pair_odd_unit_checked':True}


def merged_pillar_counts():
    def rec(total, length, lower, squared):
        if length == 0:
            if total == 0:
                yield ()
            return
        for a in range(lower, min(19,total//length)+1):
            rem, k = total-a, length-1
            if k:
                q,r = divmod(rem,k)
                bound = (k-r)*q*q+r*(q+1)**2
            else:
                bound = 0 if rem == 0 else 10000
            if squared+a*a+bound > 364:
                continue
            for tail in rec(rem,k,a,squared+a*a):
                yield (a, *tail)
    base = list(rec(52,10,0,0))
    joint = [a for a in base if sum(F(n,27-n) for n in a) <= F(13,5)]
    old = [a for a in joint if sum(n*n for n in a) <= 358]
    new = [a for a in old if sum(n*n for n in a) <= 356]
    assert [len(base),len(joint),len(old),len(new)] == [4357,2530,2529,2522]
    assert max(max(a) for a in new) == 12
    assert min(sum(n>0 for n in a) for a in new) == 8
    return {'scope':'Unordered necessary sizes, not labeled pillars or line systems',
            'base':len(base),'joint':len(joint),'remote_before_merge':len(old),
            'after_inherited_coupling_merge':len(new),
            'removed_by_old_coupling_result':list(map(list,[a for a in old if a not in new])),
            'maximum_pillar':12, 'minimum_nonempty_pillars':8,
            'candidate_list_sha256':hashlib.sha256(json.dumps(new,separators=(',',':')).encode()).hexdigest()}


def run():
    start = time.monotonic()
    B,Q,a = coefficients()
    result = {'verified_finite_checks':True,
              'scope':'Universal five-to-four exception core exchange and inherited bound consolidation; not general 58 nonexistence',
              'operator_gram':Q, 'operator_coefficients':list(map(str,a)),
              'operator_norm_squared':4712,
              'certificate_identity':'||F-A||_F^2 = (4/3)(159-8x)',
              'x_at_most':19, 'selected_core_exceptions_at_most':4,
              'signatures':signatures_and_pivots(B),
              'exception_shapes':exception_shapes(),
              'merged_pillar_sizes':merged_pillar_counts(),
              'general_58_decided':False, 'new_complete_spectra_excluded':0,
              'status_58':'active','status_59_optimization':'pending',
              'seconds':time.monotonic()-start}
    return result


if __name__ == '__main__':
    result = run()
    (HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=2,default=str))
