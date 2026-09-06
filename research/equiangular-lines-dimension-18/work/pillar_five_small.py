"""Exact checks for pillar_five_small.md; no graph realization search.

Run from the repository root with uv run <path-to-this-file> [--write].
The optional flag writes only the adjacent pillar_five_small.json certificate.
"""

from __future__ import annotations

import argparse
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, product
import json
from pathlib import Path
from time import perf_counter


def add(*vectors):
    return tuple(map(sum, zip(*vectors)))


def scale(c, vector):
    return tuple(c * x for x in vector)


def dot(gram, left, right):
    return sum(
        left[i] * gram[i][j] * right[j]
        for i in range(len(gram)) if left[i]
        for j in range(len(gram)) if right[j]
    )


def basis(n, i):
    return tuple(int(j == i) for j in range(n))


def psd_rank(gram):
    """Exact symmetric elimination, including the zero-pivot PSD criterion."""
    a = [list(map(Q, row)) for row in gram]
    pivots = []
    for i in range(len(a)):
        pivot = a[i][i]
        assert pivot >= 0
        if pivot == 0:
            assert all(a[i][j] == 0 for j in range(i + 1, len(a)))
            continue
        pivots.append(pivot)
        for j in range(i + 1, len(a)):
            for k in range(j, len(a)):
                a[j][k] -= a[j][i] * a[i][k] / pivot
                a[k][j] = a[j][k]
    return len(pivots), pivots


def inverse(matrix):
    n = len(matrix)
    a = [list(map(Q, row)) + [Q(i == j) for j in range(n)]
         for i, row in enumerate(matrix)]
    for i in range(n):
        pivot_row = next(j for j in range(i, n) if a[j][i])
        a[i], a[pivot_row] = a[pivot_row], a[i]
        pivot = a[i][i]
        a[i] = [v / pivot for v in a[i]]
        for j in range(n):
            if j != i:
                c = a[j][i]
                a[j] = [x - c * y for x, y in zip(a[j], a[i])]
    return [row[n:] for row in a]


def small_model(counts):
    """Basis order: r, five core y, one b per small vector."""
    labels = [i for i, count in enumerate(counts) for _ in range(count)]
    n = 6 + len(labels)
    gram = [[0] * n for _ in range(n)]
    gram[0][0] = 2
    for i in range(5):
        gram[i + 1][i + 1] = 3
        gram[0][i + 1] = gram[i + 1][0] = 1
    for j, label in enumerate(labels):
        gram[6 + j][6 + j] = 2
        gram[6 + j][1 + label] = gram[1 + label][6 + j] = 1
    r = basis(n, 0)
    core = [basis(n, i + 1) for i in range(5)]
    roots = [basis(n, j + 6) for j in range(len(labels))]
    w = add(*core, scale(-2, r))
    small = [add(w, scale(-1, b)) for b in roots]
    return gram, r, core, roots, w, small, labels


def distributions():
    old = []
    allowed = []
    for ascending in combinations_with_replacement(range(4), 5):
        counts = tuple(reversed(ascending))
        if not sum(counts):
            continue
        if sum(Q(m, 6 - m) for m in counts) <= 1:
            old.append(counts)
            if sum(m >= 2 for m in counts) <= 1:
                allowed.append(counts)
    old.sort(key=lambda c: (sum(c), c), reverse=False)
    allowed.sort(key=lambda c: (sum(c), c), reverse=False)
    expected = {
        (1,), (2,), (1, 1), (3,), (2, 1), (1, 1, 1),
        (2, 1, 1), (1, 1, 1, 1), (1, 1, 1, 1, 1),
    }
    assert {tuple(m for m in c if m) for c in allowed} == expected
    assert set(old) - set(allowed) == {(2, 2, 0, 0, 0)}
    return old, allowed


def check_core_and_root_identity(allowed):
    rows = []
    formal_large_cases = 0
    for counts in allowed:
        gram, r, core, roots, w, small, labels = small_model(counts)
        pair = lambda x, y: dot(gram, x, y)
        rank, _ = psd_rank(gram)
        s = len(roots)
        total_b = add(*roots)
        h = add(scale(2, w), scale(-1, total_b), scale(-1, r))
        assert pair(w, w) == 3 and pair(w, r) == 1
        assert all(pair(w, y) == 1 for y in core)
        assert all(pair(w, z) == 2 and pair(z, z) == 3 for z in small)
        assert all(pair(z, zz) == 1 for z, zz in combinations(small, 2))
        assert pair(h, h) == 10 - 2 * s
        assert pair(h, r) == 0 and all(pair(h, b) == 0 for b in roots)
        assert [pair(h, y) for y in core] == [1 - m for m in counts]
        if s == 4:
            v = add(w, scale(-1, h))
            assert pair(v, v) == 3
            assert pair(v, r) == 1 and pair(v, h) == -1
            assert [pair(v, y) for y in core] == list(counts)
        if s == 5:
            assert pair(h, h) == 0

        doubled = counts.index(2) if 2 in counts else None
        f = None
        if doubled is not None:
            local_b = [b for b, a in zip(roots, labels) if a == doubled]
            other_b = [b for b, a in zip(roots, labels) if a != doubled]
            u = add(w, core[doubled], scale(-1, r),
                    *[scale(-1, b) for b in local_b])
            f = add(u, *[scale(-1, b) for b in other_b])
            assert pair(u, u) == pair(f, f) == 2
            assert pair(w, u) == 1

        triple_relation = None
        if 3 in counts:
            a = counts.index(3)
            triple_relation = add(w, core[a], scale(-1, r), scale(-1, total_b))
            assert pair(triple_relation, triple_relation) == 0

        for negative_pair in combinations(range(5), 2):
            epsilon = [int(i not in negative_pair) for i in range(5)]
            for bits in product(range(2), repeat=s):
                # These are formal pairings; their existence is not asserted.
                x_row = (1, *epsilon, *bits)
                xp = lambda vector: sum(a * b for a, b in zip(x_row, vector))
                t = sum(bits)
                assert xp(w) == 1 and xp(h) == 1 - t
                assert [xp(z) for z in small] == [1 - b for b in bits]
                if s == 4:
                    assert xp(v) == t
                if f is not None:
                    assert xp(f) == epsilon[doubled] - t
                if triple_relation is not None:
                    assert xp(triple_relation) == epsilon[counts.index(3)] - t
                formal_large_cases += 1
        rows.append({"count": counts, "affine_small_model_rank": rank})
    return {"distribution": rows, "formal_large_pairing_case_count": formal_large_cases}


def check_unit_certificate():
    gram, r, core, roots, w, _, _ = small_model((2, 2, 0, 0, 0))
    ua = add(w, core[0], scale(-1, r), scale(-1, roots[0]), scale(-1, roots[1]))
    ub = add(w, core[1], scale(-1, r), scale(-1, roots[2]), scale(-1, roots[3]))
    pair = lambda x, y: dot(gram, x, y)
    unit = add(w, scale(-1, ua), scale(-1, ub))
    assert pair(ua, ua) == pair(ub, ub) == 2
    assert pair(ua, ub) == -1 and pair(w, ua) == pair(w, ub) == 1
    assert pair(unit, unit) == 1
    # Independent three-vector identity for two small vectors with affine pairing 0.
    forbidden = [[3, 2, 2], [2, 3, 0], [2, 0, 3]]
    assert dot(forbidden, (1, -1, -1), (1, -1, -1)) == 1
    return {"two_doubled_pillar_unit_basis": ["r", "y0", "y1", "y2", "y3", "y4", "b0", "b1", "b2", "b3"],
            "two_doubled_pillar_unit_coefficient": unit,
            "unit_norm_squared": 1,
            "all_small_positive_unit_identity_checked": True}


def normalize(signs):
    orientation = 1 if sum(signs) > 0 else -1
    return tuple(orientation * x for x in signs)


def check_switch():
    cases = 0
    for a in range(5):
        old_core_a = tuple(1 if i == a else -1 for i in range(5))
        assert normalize(old_core_a) == tuple(-1 if i == a else 1 for i in range(5))
        cases += 1
        for b in range(5):
            # All distinct small representatives have original pairing +1.
            signs = [-1 if i == b else 1 for i in range(5)]
            signs[a] = -1
            negative = {i for i, sign in enumerate(normalize(signs)) if sign == -1}
            assert negative == ({a} if a == b else {a, b})
            cases += 1
        for negative_pair in combinations(range(5), 2):
            for original_pairing in (-1, 1):
                signs = [-1 if i in negative_pair else 1 for i in range(5)]
                signs[a] = -original_pairing
                negative = {i for i, sign in enumerate(normalize(signs)) if sign == -1}
                is_new_small = len(negative) == 1
                assert is_new_small == (a in negative_pair and original_pairing == -1)
                if is_new_small:
                    assert negative == set(negative_pair) - {a}
                cases += 1
    return {"normalized_sign_case_count": cases,
            "new_small_count": "m'_a=m_a; m'_b=# {x in large {a,b}: (z,x)_original=-1}"}


def check_s4_equality():
    result = []
    for counts, expected in [((1, 1, 1, 1, 0), [(0, 4), (1, 4), (2, 4), (3, 4)]),
                             ((2, 1, 1, 0, 0), [(3, 4)] * 3)]:
        gram, r, core, roots, w, _, _ = small_model(counts)
        total_b = add(*roots)
        h = add(scale(2, w), scale(-1, total_b), scale(-1, r))
        v = add(w, scale(-1, h))
        sum_family = add(scale(4, v), scale(-1, total_b))
        target = [dot(gram, sum_family, y) for y in core]
        assert target == [3 * m for m in counts]
        if 2 in counts:
            a = counts.index(2)
            target[a] -= 3  # The norm-3 family also contains core y_a.
        found = []
        family_size = 3 if 2 in counts else 4
        for pairs in combinations_with_replacement(list(combinations(range(5), 2)), family_size):
            values = [sum(i not in p for p in pairs) for i in range(5)]
            if values == target:
                found.append(list(pairs))
        assert found == [expected]
        result.append({"count": counts, "t2_big_upper_bound": family_size,
                       "equality_big_pillar_multiset": expected,
                       "equality_root_sum": "sum(d)=sum(b)"})
    return result


def check_local_211():
    counts = (2, 1, 1, 0, 0)
    gram, r, core, roots, _, small, _ = small_model(counts)
    rank, pivots = psd_rank(gram)
    assert rank == 10
    m = [[(4, 5, 5, 6, 6)[i] * int(i == j) - 1 for j in range(5)]
         for i in range(5)]
    assert psd_rank(m)[0] == 5
    mi = inverse(m)
    diagonal = [mi[i][i] for i in range(5)]
    assert diagonal == [Q(4), Q(13, 5), Q(13, 5), Q(11, 6), Q(11, 6)]
    # Schur complement of r and the four b coordinates is exactly M/2.
    noncore = [0, 6, 7, 8, 9]
    for i in range(5):
        for j in range(5):
            schur = Q(gram[i + 1][j + 1]) - sum(
                Q(gram[i + 1][k] * gram[k][j + 1], 2) for k in noncore)
            assert schur == Q(m[i][j], 2)

    parity_cases = 0
    for a in product(range(4), repeat=5):
        total = sum(a)
        q = dot(m, a, a)
        p = 2 * (a[0] % 2) + a[1] % 2 + a[2] % 2 + total % 2
        if p == 0:
            assert q % 4 == 0
        if p == 1 and total % 2 == 0:
            assert q % 4 == 3
        parity_cases += 1
    unit_candidates = []
    for aa in (-2, 0, 2):
        for last in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            a = (aa, 0, 0, *last)
            q = dot(m, a, a)
            assert q >= 5
            unit_candidates.append({"a": a, "quadratic_value": q})

    representatives = core + small
    original = [[2 * dot(gram, x, y) - 1 for y in representatives]
                for x in representatives]
    assert psd_rank(original)[0] == 9
    assert all(original[i][i] == 5 for i in range(9))
    assert all(original[i][j] in (-1, 1) for i, j in combinations(range(9), 2))
    clique_counts = {}
    for size in range(1, 10):
        clique_counts[size] = sum(
            all(original[i][j] * original[j][k] * original[k][i] == -1
                for i, j, k in combinations(subset, 3))
            for subset in combinations(range(9), size))
    assert max(size for size, n in clique_counts.items() if n) == 5
    return {"scope": "local nine-line model only; no 59-line extension is asserted",
            "affine_gram": gram, "affine_rank": rank,
            "affine_positive_pivot": [str(p) for p in pivots],
            "original_gram": original, "original_rank": 9,
            "minimum_norm_squared": 2, "M": m,
            "M_inverse_diagonal": [str(x) for x in diagonal],
            "parity_residue_case_count": parity_cases,
            "unit_reduction_candidate": unit_candidates,
            "switching_negative_clique_count_by_size": clique_counts,
            "maximum_switching_negative_clique": 5}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write the adjacent JSON certificate")
    args = parser.parse_args()
    started = perf_counter()
    old, allowed = distributions()
    result = {
        "status": "exact checks passed; partial K=5 necessary conditions",
        "assumption": ["59 lines in dimension at most 18, angle 1/5", "maximum switching negative clique K=5",
                       "affine lattice has no norm-one vector", "already established N(18)<=59 for s>=1"],
        "small_total_range": [1, 5],
        "positive_small_partition_before_unit_exclusion": old,
        "allowed_positive_small_partition": allowed,
        "identity_check": check_core_and_root_identity(allowed),
        "unit_certificate": check_unit_certificate(),
        "switch_check": check_switch(),
        "s4_equality_check": check_s4_equality(),
        "local_211_countermodel": check_local_211(),
    }
    source = Path(__file__).resolve()
    result["source_sha256"] = {p.name: sha256(p.read_bytes()).hexdigest()
                               for p in (source, source.with_suffix(".md"))}
    result["elapsed_seconds"] = perf_counter() - started
    encoded = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        destination = source.with_suffix(".json")
        destination.write_text(encoded)
        print(json.dumps({"output": str(destination), "status": result["status"],
                          "elapsed_seconds": result["elapsed_seconds"]}, ensure_ascii=False))
    else:
        print(encoded, end="")


if __name__ == "__main__":
    main()
