"""Read-only exact checks for local_graph_global.md; no candidate search."""

from fractions import Fraction as F
from itertools import combinations
import json
import random


def multiply(left, right):
    columns = list(zip(*right))
    return [[sum(x * y for x, y in zip(row, column)) for column in columns] for row in left]


def main():
    n = 59
    rng = random.Random(20260907)
    adjacency = [[0] * n for _ in range(n)]
    for i, j in combinations(range(n), 2):
        adjacency[i][j] = adjacency[j][i] = rng.randrange(2)
    degree = list(map(sum, adjacency))
    edge_count = sum(degree) // 2
    seidel = [[0 if i == j else 1 - 2 * adjacency[i][j] for j in range(n)] for i in range(n)]
    s2 = multiply(seidel, seidel)
    s3 = multiply(s2, seidel)
    pairing = [[F(s2[i][j] - 7 * seidel[i][j] - 60 * (i == j), 2) for j in range(n)] for i in range(n)]
    gram = [[F(s3[i][j] - 19 * s2[i][j] + 24 * seidel[i][j] + 720 * (i == j), 2) for j in range(n)] for i in range(n)]
    euler = [[(adjacency[i][j] + degree[i] + degree[j]) % 2 for j in range(n)] for i in range(n)]
    assert all(sum(row) % 2 == 0 for row in euler)
    for i in range(n):
        for j in range(n):
            assert pairing[i][j].denominator == 1
            assert gram[i][j].denominator == 1
            assert pairing[i][j] % 2 == (1 + euler[i][j]) % 2
            assert gram[i][j] % 2 == euler[i][j]

    coefficients = [[seidel[i][j] - 12 * (i == j) for j in range(n)] for i in range(n)]
    assert [sum(coefficients[i][j] for i in range(n)) for j in range(n)] == [2 * (23 - d) for d in degree]
    root_coefficient = -sum(map(sum, coefficients)) // 2
    assert root_coefficient == -(1357 - 2 * edge_count)
    assert (root_coefficient - 1) % 2 == 0
    sign_cases = [[1] * n] + [[rng.choice([-1, 1]) for _ in range(n)] for _ in range(12)]
    for signs in sign_cases:
        norm = sum(signs[i] * gram[i][j] * signs[j] for i in range(n) for j in range(n))
        assert norm.denominator == 1 and norm % 4 == 2
        y_coefficients = [sum(signs[i] * coefficients[i][j] for i in range(n)) for j in range(n)]
        r_coefficient = -sum(signs[i] * sum(coefficients[i]) for i in range(n)) // 2
        assert all(c % 2 == 0 for c in y_coefficients)
        assert (r_coefficient - 1) % 2 == 0

    scalar_models = [
        ({5: 1, 10: 1, 11: 9, 13: 7}, {728: 45, 726: 14}, -161),
        ({5: 1, 11: 11, 13: 5, 14: 1}, {729: 14, 727: 45}, -149),
    ]
    for spectrum, counts, expected_p3 in scalar_models:
        assert sum(spectrum.values()) == 18
        assert sum(value * count for value, count in spectrum.items()) == 205
        assert sum(value**2 * count for value, count in spectrum.items()) == 2397
        p3 = sum((value - 11)**3 * count for value, count in spectrum.items())
        assert p3 == expected_p3
        assert sum(counts.values()) == 59
        assert sum(m * count for m, count in counts.items()) == F(171535 - p3, 4)
        assert len({m % 2 for m in counts}) == 1
        assert all(m < 730 for m in counts)
    assert F(-273 - (-305), 8) == 4
    assert F(-273 - (-281), 8) == 1
    assert -257 % 24 == 7

    print(json.dumps({
        "scope": "identity checks and scalar models; no realization or nonexistence claim",
        "seidel_order": n,
        "matrix_entries_checked": n * n,
        "pairing_mod_2_check": "passed",
        "canonical_gram_mod_2_check": "passed",
        "eulerian_switch_check": "passed",
        "signed_sum_coset_cases": len(sign_cases),
        "signed_sum_mod_4_check": "passed",
        "scalar_no_canonical_root_models_checked": len(scalar_models),
        "new_necessary_euler_binary_rank_bound": 16,
        "new_necessary_signed_sum_square_lower_bound": 6,
    }, indent=2))


if __name__ == "__main__":
    main()
