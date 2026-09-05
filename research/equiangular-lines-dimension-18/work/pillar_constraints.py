"""Exact arithmetic checks for the conditional pillar bounds.

Run from the repository root with:
    uv run research/equiangular-lines-dimension-18/work/pillar_constraints.py

Only Python's standard library is required. This checks the finite sign-pattern
and arithmetic parts of pillar-route.md; it does not decide existence of 59 lines.
"""

from fractions import Fraction as F
from itertools import combinations, product
import json


def balanced_patterns():
    """One representative of each 3+3- pattern modulo global negation."""
    return [
        tuple(1 if i in plus else -1 for i in range(6))
        for tail in combinations(range(1, 6), 2)
        for plus in [(0,) + tail]
    ]


def partition(total, length, least=0):
    """Nondecreasing integer count vectors, including zero entries."""
    if length == 1:
        if total >= least:
            yield (total,)
        return
    for first in range(least, total // length + 1):
        for rest in partition(total - first, length - 1, first):
            yield (first,) + rest


def rank_mod_three(rows):
    matrix = [[x % 3 for x in row] for row in rows]
    pivot_row = 0
    for column in range(len(matrix[0])):
        candidates = [
            i for i in range(pivot_row, len(matrix)) if matrix[i][column]
        ]
        if not candidates:
            continue
        chosen = candidates[0]
        matrix[pivot_row], matrix[chosen] = matrix[chosen], matrix[pivot_row]
        inverse = matrix[pivot_row][column]  # Both 1 and 2 are self-inverse.
        matrix[pivot_row] = [(inverse * x) % 3 for x in matrix[pivot_row]]
        for row in range(len(matrix)):
            if row != pivot_row:
                coefficient = matrix[row][column]
                matrix[row] = [
                    (a - coefficient * b) % 3
                    for a, b in zip(matrix[row], matrix[pivot_row])
                ]
        pivot_row += 1
        if pivot_row == len(matrix):
            break
    return pivot_row


def main():
    patterns = balanced_patterns()
    assert len(patterns) == 10
    dot_values = {
        sum(a * b for a, b in zip(patterns[i], patterns[j]))
        for i in range(10)
        for j in range(i)
    }
    assert dot_values == {-2, 2}
    assert all(sum(s) == 0 for s in patterns)
    deleted_class_ranks = [
        rank_mod_three(
            [[patterns[j][i] for j in range(10) if j != deleted] for i in range(6)]
        )
        for deleted in range(10)
    ]
    assert deleted_class_ranks == [5] * 10
    outer_product_rank = rank_mod_three(
        [[s[a] * s[b] for s in patterns] for a in range(6) for b in range(a, 6)]
    )
    assert outer_product_rank == 10
    assert all(
        sum(2 * s[a] * s[b] for s in patterns) % 3 == 2
        for a in range(6)
        for b in range(6)
    )

    # The 5-pillar small classes: direct enumeration of the exact PSD criterion.
    small_counts = [
        counts
        for counts in product(range(4), repeat=5)
        if sum(F(m, 6 - m) for m in counts) <= 1
    ]
    assert max(map(sum, small_counts)) == 5
    assert [c for c in small_counts if sum(c) == 5] == [(1, 1, 1, 1, 1)]

    # The 6-pillar frame bound with 59 lines in ambient dimension at most 18.
    n = 59
    m = n - 6
    total_trace_square = n * (n + 24)
    lower_d_trace_square = F((4 * m) ** 2, 13)
    preliminary_s_bound = (
        9 * (total_trace_square - lower_d_trace_square) - 10153
    ) / 8
    assert preliminary_s_bound == F(4558, 13)
    preliminary_integer_bound = max(
        s for s in range(int(preliminary_s_bound) + 1) if s % 2 == m % 2
    )
    assert preliminary_integer_bound == 349

    extremal_s = 349
    h_trace_square = F(10153 + 8 * extremal_s, 9)
    c_norm_square_upper = (
        total_trace_square - h_trace_square - lower_d_trace_square
    ) / 2
    different_pillar_pairs = (m * m - extremal_s) // 2
    assert different_pillar_pairs % 3 == 0
    assert c_norm_square_upper == F(28, 39)
    assert c_norm_square_upper < F(4, 3)
    assert h_trace_square == F(4315, 3)
    assert h_trace_square.denominator != 1

    # Rational invariance plus algebraic integrality excludes S = 349.
    # The C block has squared norm 4k/9, with k = S - 1 modulo 3.
    next_s = 347
    next_k_bound = F(36464 - 104 * next_s, 104)
    possible_k = [
        k for k in range(int(next_k_bound) + 1) if k % 3 == (next_s - 1) % 3
    ]
    assert possible_k == [1]
    assert 6 * F(4 * possible_k[0], 9) == F(8, 3)
    # Four zero w_a force W = 2J over F_3. The verified rank and trace
    # identities force all counts to be 2 mod 3, and thus S = 1 mod 9.
    all_counts_two_residue_s = (10 * 4 + 12 * ((m - 20) // 3)) % 9
    assert all_counts_two_residue_s == 1
    assert next_s % 9 != all_counts_two_residue_s
    final_s_bound = 345
    admissible_counts = [
        c for c in partition(m, 10) if sum(x * x for x in c) <= final_s_bound
    ]
    assert admissible_counts
    assert min(sum(x > 0 for x in c) for c in admissible_counts) == 9
    assert max(max(c) for c in admissible_counts) == 12

    report = {
        "scope": "necessary conditions only; no 59-line existence decision",
        "balanced_sign_class_count": len(patterns),
        "distinct_class_sign_dot_products": sorted(dot_values),
        "k6_sign_rank_after_deleting_any_class_mod_3": deleted_class_ranks,
        "k6_sign_outer_product_rank_mod_3": outer_product_rank,
        "k5_small_pillar_total_maximum": 5,
        "k5_small_pillar_count_at_total_five": [1, 1, 1, 1, 1],
        "k6_frame_preliminary_sum_square_bound": str(preliminary_s_bound),
        "k6_s349_c_norm_square_upper": str(c_norm_square_upper),
        "k6_s349_h_trace_square_noninteger": str(h_trace_square),
        "k6_s347_forced_c_norm_square": "4/9",
        "k6_s347_contradiction": "all counts = 2 mod 3 force S = 1 mod 9",
        "k6_sum_square_bound": final_s_bound,
        "k6_nonempty_pillar_minimum": 9,
        "k6_individual_pillar_maximum": 12,
        "k6_unordered_count_patterns_passing_bound": len(admissible_counts),
        "k6_pattern_with_maximum_pillar": next(
            c for c in admissible_counts if max(c) == 12
        ),
        "relative_bound_in_dimension_17": str(F(24 * 17, 25 - 17)),
        "norm_one_orthogonal_case_cardinality_maximum": 55,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
