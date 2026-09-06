#!/usr/bin/env python3
"""Exact finite checks for the conditional K=5 big-pillar bound 13.

Only Python's standard library is used.  No author calculation is imported.
The geometric and integrality reductions are proved in the sibling Markdown.
Use --write to write the sibling certificate; otherwise print it to stdout.
"""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from heapq import heapify, heappop, heappush
from itertools import combinations, product
import json
from pathlib import Path
from time import process_time


PAIR = tuple(combinations(range(5), 2))
BIG = tuple(tuple(-1 if i in pair else 1 for i in range(5)) for pair in PAIR)
SMALL = tuple(tuple(-1 if i == a else 1 for i in range(5)) for a in range(5))
EXTENDED_BIG = tuple(sigma + (-1,) for sigma in BIG)
EXTENDED_SMALL = tuple(sigma + (-3,) for sigma in SMALL)


def projection_dot(sigma, tau):
    return Q(sum(a * b for a, b in zip(sigma, tau)) + sum(sigma) * sum(tau), 6)


def moment(m, n):
    s = sum(m)
    weights = [m[a] + m[b] for a, b in PAIR]
    direct = sum(t * t for t in n) + 2 * sum(w * t for w, t in zip(weights, n))
    direct += 3 * (s * s + sum(t * t for t in m))
    squares = sum((t + w) ** 2 for w, t in zip(weights, n)) + 2 * s * s
    assert direct == squares
    return direct


def minimum_k(M):
    residue = M % 3
    return residue if residue else (0 if M % 9 == 0 else 3)


def frame_limit(s):
    return Q(4374 + 648 * s - 2 * s * s, 13)


def integer_moment_limit(s):
    bound = frame_limit(s)
    allowed = [M for M in range(bound.numerator // bound.denominator + 1)
               if M % 2 == s % 2 and M + minimum_k(M) <= bound]
    return max(allowed)


def minimum_allocation(m, lower=None, support=None):
    """Exact minimum of M with these count lower bounds and allowed support.

    The objective increments are 2(n_A+w_A)+1.  Taking the smallest available
    increment is globally exact because each coordinate's increments increase.
    Zero counts outside support are fixed, with their w_A^2 term retained.
    """
    n = list(lower if lower is not None else (0,) * 10)
    support = tuple(range(10)) if support is None else tuple(support)
    if any(n[j] and j not in support for j in range(10)):
        return None
    remaining = 54 - sum(m) - sum(n)
    if remaining < 0 or (remaining and not support):
        return None
    weights = [m[a] + m[b] for a, b in PAIR]
    queue = [(2 * (n[j] + weights[j]) + 1, j) for j in support]
    heapify(queue)
    for _ in range(remaining):
        increment, j = heappop(queue)
        n[j] += 1
        heappush(queue, (increment + 2, j))
    return moment(m, n), n


def rank_mod_3(rows):
    rows = [[x % 3 for x in row] for row in rows]
    rank = 0
    for column in range(len(rows[0])):
        pivot = next((i for i in range(rank, len(rows)) if rows[i][column]), None)
        if pivot is None:
            continue
        rows[pivot], rows[rank] = rows[rank], rows[pivot]
        inv = 1 if rows[rank][column] == 1 else 2
        rows[rank] = [(inv * x) % 3 for x in rows[rank]]
        for i in range(len(rows)):
            if i != rank:
                factor = rows[i][column]
                rows[i] = [(a - factor * b) % 3 for a, b in zip(rows[i], rows[rank])]
        rank += 1
    return rank


def exact_identity_checks():
    # Testing basis vectors, their doubles, and pairwise sums determines this
    # homogeneous quadratic identity coefficient by coefficient.
    signs = BIG + SMALL
    P = [[projection_dot(sigma, tau) for tau in signs] for sigma in signs]
    assert all((3 * x).denominator == 1 and int(3 * x) % 2 for row in P for x in row)
    assert [P[i][i] for i in range(15)] == [Q(1)] * 10 + [Q(7, 3)] * 5
    samples = [[0] * 15]
    for i in range(15):
        for a in (1, 2):
            counts = [0] * 15
            counts[i] = a
            samples.append(counts)
        for j in range(i + 1, 15):
            counts = [0] * 15
            counts[i] = counts[j] = 1
            samples.append(counts)
    for counts in samples:
        n, m = counts[:10], counts[10:]
        actual = sum(counts[i] * counts[j] * P[i][j] ** 2
                     for i in range(15) for j in range(15))
        expected = Q(sum(counts) ** 2 + 8 * moment(m, n), 9)
        assert actual == expected
    assert all(sum(sigma) == 0 for sigma in EXTENDED_BIG + EXTENDED_SMALL)
    assert rank_mod_3(EXTENDED_BIG) == 5
    assert (54 * 3 + 2 * (54 * 53 // 2)) % 4 == 0
    # tr(F^2), tr(core-frame^2), and the fixed core/outside cross contribution.
    assert 59 * 25 + 59 * 58 == 4897
    assert 1 + 4 * 36 == 145
    assert 145 + 2 * 54 * 5 + Q(54**2, 9) == 1009
    for s in range(1, 6):
        assert Q(9, 8) * (4897 - 1009 - (Q(216) - Q(4 * s, 3)) ** 2 / 13) == frame_limit(s)
    return {
        "quadratic_identity_samples": len(samples),
        "projection_gram_times_three": [[int(3 * x) for x in row] for row in P],
        "extended_big_signs": EXTENDED_BIG,
        "extended_small_signs": EXTENDED_SMALL,
        "extended_big_rank_mod_3": 5,
    }


def small_patterns():
    allowed = set()
    for m in product(range(4), repeat=5):
        if not 1 <= sum(m) <= 5 or sum(t >= 2 for t in m) > 1:
            continue
        if sum(Q(t, 6 - t) for t in m) <= 1:
            allowed.add(tuple(sorted(m, reverse=True)))
    ordered = sorted(allowed, key=lambda m: (sum(m), tuple(-t for t in m)))
    assert len(ordered) == 9
    return ordered


def allocation_checks():
    rows = []
    survivors_at_14 = []
    for m in small_patterns():
        s = sum(m)
        limit = integer_moment_limit(s)
        maxima, minimizers = [], []
        for target in range(10):
            for value in range(54 - s, -1, -1):
                lower = [0] * 10
                lower[target] = value
                answer = minimum_allocation(m, lower)
                if answer[0] <= limit:
                    maxima.append(value)
                    minimizers.append({"M": answer[0], "n": answer[1]})
                    break
            lower = [0] * 10
            lower[target] = 14
            answer = minimum_allocation(m, lower)
            if answer[0] <= limit:
                survivors_at_14.append({"m": m, "target_pair": PAIR[target],
                                        "minimum_M": answer[0], "minimizer": answer[1]})
        feasible_support_count = Counter()
        support_witness = {}
        for size in range(1, 11):
            for support in combinations(range(10), size):
                lower = [int(j in support) for j in range(10)]
                answer = minimum_allocation(m, lower, support)
                if answer[0] <= limit:
                    feasible_support_count[size] += 1
                    support_witness.setdefault(size, {"M": answer[0], "n": answer[1]})
        minimum_support = min(feasible_support_count)
        rows.append({
            "m": m, "small_total": s, "big_total": 54 - s,
            "weight": [m[a] + m[b] for a, b in PAIR],
            "M_limit": limit,
            "max_big_count_from_scalar_frame_bound": maxima,
            "max_big_count_after_14_exclusion": [min(13, x) for x in maxima],
            "max_count_minimizers": minimizers,
            "minimum_nonempty_big_pillars_from_scalar_bound": minimum_support,
            "minimum_support_witness": support_witness[minimum_support],
            "feasible_support_count": dict(sorted(feasible_support_count.items())),
        })
    assert len(survivors_at_14) == 1
    survivor = survivors_at_14[0]
    assert tuple(survivor["m"]) == (2, 1, 1, 0, 0)
    assert tuple(survivor["target_pair"]) == (3, 4)
    assert max(max(row["max_big_count_from_scalar_frame_bound"]) for row in rows) == 14
    return {"pair_order_zero_based": PAIR, "pattern": rows, "survivor_at_14": survivors_at_14}


def exceptional_checks():
    m = (2, 1, 1, 0, 0)
    weight = [m[a] + m[b] for a, b in PAIR]
    assert weight == [3, 3, 2, 2, 2, 1, 1, 1, 1, 0]
    assert integer_moment_limit(4) == 532
    candidates = []
    histogram = Counter()
    for z in product(range(4, 8), repeat=9):
        if sum(z) != 52 or sum(t * t for t in z) > 304:
            continue
        n = tuple(z[j] - weight[j] for j in range(9)) + (14,)
        assert min(n) >= 1 and sum(n) == 50
        M = moment(m, n)
        assert M == sum(t * t for t in z) + 228
        possible_k = [k for k in range(4) if k % 3 == M % 3
                      and (k != 0 or M % 9 == 0) and M + k <= frame_limit(4)]
        assert (M, possible_k) in ((530, [2]), (532, [1]))
        k = possible_k[0]
        W = [[sum(n[j] * EXTENDED_BIG[j][a] * EXTENDED_BIG[j][b] for j in range(10))
              + sum(m[j] * EXTENDED_SMALL[j][a] * EXTENDED_SMALL[j][b] for j in range(5))
              for b in range(6)] for a in range(6)]
        assert all(sum(row) == 0 and all(x % 2 == 0 for x in row) for row in W)
        assert all(sum((x // 2) ** 2 for x in row) % 2 == 0 for row in W)
        constant_rows = [a for a in range(6) if len({x % 3 for x in W[a]}) == 1]
        orthogonal_rows = [a for a in range(6)
                           if all(sum(x * y for x, y in zip(W[a], sigma)) % 3 == 0
                                  for sigma in EXTENDED_BIG)]
        assert constant_rows == orthogonal_rows
        required = 6 - 2 * k
        assert len(constant_rows) < required
        histogram[(M, len(constant_rows))] += 1
        candidates.append({"n": n, "M": M, "k": k,
                           "constant_row_mod_3": constant_rows,
                           "required_zero_rows": required, "excluded": True})
    assert len(candidates) == 549
    assert histogram == Counter({(530, 0): 36, (532, 0): 477, (532, 1): 24, (532, 2): 12})
    return {
        "m": m, "fixed_pair_zero_based": [3, 4], "fixed_count": 14,
        "z_box": [4, 7], "z_sum": 52, "z_square_sum_max": 304,
        "box_size": 4**9, "candidate_count": len(candidates),
        "histogram": [{"M": M, "constant_rows_mod_3": r, "count": count}
                      for (M, r), count in sorted(histogram.items())],
        "candidate": candidates,
        "all_excluded": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    started = process_time()
    identity = exact_identity_checks()
    allocation = allocation_checks()
    exceptional = exceptional_checks()
    path = Path(__file__)
    related = (path, path.with_suffix(".md"), path.with_name("pillar_five_small.py"),
               path.with_name("pillar_five_small.md"), path.with_name("pillar_five_small.json"))
    certificate = {
        "status": "complete_pass",
        "claim": "Conditional on 59 lines, angle 1/5, rank <= 18 and K=5, every big pillar has at most 13 vectors.",
        "limitation": "Necessary restrictions only; the entire K=5 branch is not excluded.",
        "source_sha256": {p.name: sha256(p.read_bytes()).hexdigest() for p in related},
        "frame_M_limit": {str(s): integer_moment_limit(s) for s in range(1, 6)},
        "frame_bound_rational": {str(s): str(frame_limit(s)) for s in range(1, 6)},
        "identity": identity,
        "allocation": allocation,
        "exceptional_14": exceptional,
        "single_process_cpu_seconds": process_time() - started,
    }
    serialized = json.dumps(certificate, indent=2, ensure_ascii=False) + "\n"
    if args.write:
        path.with_suffix(".json").write_text(serialized)
        print(json.dumps({"status": certificate["status"],
                          "M_limit": certificate["frame_M_limit"],
                          "minimum_support": [r["minimum_nonempty_big_pillars_from_scalar_bound"]
                                              for r in allocation["pattern"]],
                          "exceptional_count": exceptional["candidate_count"],
                          "cpu_seconds": certificate["single_process_cpu_seconds"]}))
    else:
        print(serialized, end="")


if __name__ == "__main__":
    main()
