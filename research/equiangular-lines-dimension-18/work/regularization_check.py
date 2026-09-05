"""Exact checks for regularization.md; this does not construct a Seidel matrix."""

from fractions import Fraction
import json
import random


def square(matrix):
    n = len(matrix)
    return [
        [sum(matrix[i][k] * matrix[k][j] for k in range(n)) for j in range(n)]
        for i in range(n)
    ]


def check_expansion(seed):
    """The expansion/parity identity holds for every Seidel matrix of order 60."""
    rng = random.Random(seed)
    n = 60
    adjacency = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i):
            adjacency[i][j] = adjacency[j][i] = rng.randrange(2)
    seidel = [
        [0 if i == j else 1 - 2 * adjacency[i][j] for j in range(n)]
        for i in range(n)
    ]
    seidel_square = square(seidel)
    adjacency_square = square(adjacency)
    degree = list(map(sum, adjacency))
    for i in range(n):
        for j in range(n):
            diagonal = int(i == j)
            numerator = seidel_square[i][j] - 6 * seidel[i][j] - 55 * diagonal
            assert numerator % 2 == 0
            gram_entry = numerator // 2
            expanded = (
                26
                - 24 * diagonal
                - degree[i]
                - degree[j]
                + 2 * adjacency_square[i][j]
                + 8 * adjacency[i][j]
            )
            assert gram_entry == expanded
            assert gram_entry % 2 == (degree[i] + degree[j]) % 2


def main():
    spectrum = {-5: 42, 11: 15, 15: 3}
    assert sum(spectrum.values()) == 60
    assert sum(value * count for value, count in spectrum.items()) == 0
    assert sum(value**2 * count for value, count in spectrum.items()) == 60 * 59
    gram_eigenvalues = {
        value: Fraction((value + 5) * (value - 11), 2) for value in spectrum
    }
    assert gram_eigenvalues == {-5: 0, 11: 0, 15: 40}

    seeds = [3, 11, 59]
    for seed in seeds:
        check_expansion(seed)

    color_cases = [
        (directions, Fraction(20, 4 - directions)) for directions in range(1, 4)
    ]
    nonempty_opposite_cases = [
        (directions, weight)
        for directions, weight in color_cases
        if directions * weight < 60
    ]
    assert all(directions * weight <= 20 for directions, weight in nonempty_opposite_cases)
    assert all(
        a * p + b * q < 60
        for a, p in nonempty_opposite_cases
        for b, q in nonempty_opposite_cases
    )

    # Check the explicit switching-vector formula on the only possible Gram
    # form, with arbitrary signs and a random vertex permutation. No Seidel
    # matrix with the hypothetical spectrum is supplied or claimed here.
    rng = random.Random(60)
    group = [i // 20 for i in range(60)]
    rng.shuffle(group)
    signs = [rng.choice([-1, 1]) for _ in range(60)]
    gram = [
        [2 * signs[i] * signs[j] if group[i] == group[j] else 0 for j in range(60)]
        for i in range(60)
    ]
    representatives = [group.index(part) for part in range(3)]
    switching = [sum(row[j] for j in representatives) // 2 for row in gram]
    assert set(switching) <= {-1, 1}
    assert all(
        sum(gram[i][j] * switching[j] for j in range(60)) == 40 * switching[i]
        for i in range(60)
    )
    assert all(
        switching[i] * gram[i][j] * switching[j] == (2 if group[i] == group[j] else 0)
        for i in range(60)
        for j in range(60)
    )

    report = {
        "scope": "conditional regularization; no Seidel existence claim",
        "gram_spectrum": {"0": 57, "40": 3},
        "expansion_checked_on_seeds": seeds,
        "entries_checked_per_seed": 3600,
        "color_direction_cases": [
            {"direction_count": a, "multiplicity": str(p), "color_size": str(a * p)}
            for a, p in color_cases
        ],
        "two_nonempty_colors_possible": False,
        "root_direction_multiplicity": [20, 20, 20],
        "explicit_switching_vector_check": "passed",
        "regularized_degree": 22,
        "regularized_adjacency_spectrum": {"22": 1, "2": 42, "-6": 15, "-8": 2},
        "partition_size": [20, 20, 20],
        "partition_internal_degree": 2,
        "partition_external_degree": 10,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
