"""Exact short-vector audit in the four-generator local affine lattice.

Standard library only. Every search box follows from the inverse Gram matrix.
This is a local necessary-condition certificate, not a 59-line enumeration.
"""

from fractions import Fraction as Q
from itertools import product
import json
from math import isqrt
from pathlib import Path


def inverse(matrix):
    size = len(matrix)
    rows = [[Q(value) for value in row] + [Q(i == j) for j in range(size)]
            for i, row in enumerate(matrix)]
    for col in range(size):
        pivot = next(i for i in range(col, size) if rows[i][col])
        rows[pivot], rows[col] = rows[col], rows[pivot]
        scale = rows[col][col]
        rows[col] = [value / scale for value in rows[col]]
        for i in range(size):
            if i != col:
                scale = rows[i][col]
                rows[i] = [a - scale * b for a, b in zip(rows[i], rows[col])]
    result = [row[size:] for row in rows]
    assert all(sum(Q(matrix[i][k]) * result[k][j] for k in range(size)) == (i == j)
               for i in range(size) for j in range(size))
    return result


def norm(matrix, coefficient):
    return sum(coefficient[i] * matrix[i][j] * coefficient[j]
               for i in range(len(matrix)) for j in range(len(matrix)))


def vectors_of_norm(matrix, target):
    gram_inverse = inverse(matrix)
    # Dual Cauchy--Schwarz: c_i^2 <= target * (G^-1)_ii.
    bounds = [isqrt((target * gram_inverse[i][i]).numerator
                   // (target * gram_inverse[i][i]).denominator)
              for i in range(len(matrix))]
    vectors = [list(c) for c in product(*(range(-b, b + 1) for b in bounds))
               if norm(matrix, c) == target]
    return bounds, vectors


def main():
    records = []
    allowed = {}
    for k in range(1, 7):
        edge_count = 731 - k
        allowed[str(edge_count)] = []
        for degree in range(58):
            t = 25 - degree
            if (1 + 5 * t) ** 2 > 120 * k - 24:
                continue
            gram = [[2, 1, 0, 1], [1, 3, -1, 1],
                    [0, -1, 2 * k, t], [1, 1, t, 3]]
            determinant = 24 * k - 5 - 2 * t - 5 * t * t
            assert determinant >= 0
            if determinant:
                search_gram = gram
                lift = lambda c: c
                relation = None
            else:
                assert (k, t) == (5, -5)
                relation = [1, 0, -1, -2]
                assert all(sum(a * b for a, b in zip(row, relation)) == 0 for row in gram)
                # a_0 = r - 2 y_i is integral: the generated lattice has the
                # independent basis (r, y_0, y_i), not merely the same Q-span.
                search_gram = [[2, 1, 1], [1, 3, 1], [1, 1, 3]]
                lift = lambda c: [c[0], c[1], 0, c[2]]
            bounds_one, short = vectors_of_norm(search_gram, 1)
            bounds_two, roots = vectors_of_norm(search_gram, 2)
            short = [lift(c) for c in short]
            perpendicular_roots = [lift(c) for c in roots
                                   if sum(a * b for a, b in zip(search_gram[0], c)) == 0]
            assert all(norm(gram, c) == 1 for c in short)
            assert all(norm(gram, c) == 2 and 2 * c[0] + c[1] + c[3] == 0
                       for c in perpendicular_roots)
            if not short:
                allowed[str(edge_count)].append(degree)
            records.append({
                "edges": edge_count, "k": k, "degree": degree, "t": t,
                "gram": gram, "determinant": determinant,
                "integral_relation": relation,
                "norm_one_search_bounds": bounds_one,
                "norm_one_vectors": short,
                "norm_two_search_bounds": bounds_two,
                "roots_perpendicular_to_r": perpendicular_roots,
            })
    expected = {"725": list(range(21, 31)), "726": list(range(21, 31)),
                "727": list(range(22, 30)), "728": list(range(22, 29)),
                "729": list(range(23, 28)), "730": list(range(24, 27))}
    assert allowed == expected
    forbidden = sorted((row["edges"], row["degree"]) for row in records
                       if row["norm_one_vectors"])
    assert forbidden == [(725, 20), (727, 21), (729, 28), (730, 27)]
    # Explicit newly excluded norm-one witnesses, avoiding reliance on search.
    for k, t in ((4, 4), (6, 5)):
        gram = [[2, 1, 0, 1], [1, 3, -1, 1], [0, -1, 2 * k, t], [1, 1, t, 3]]
        assert norm(gram, [-1, -1, -1, 2]) == 9 + 2 * k - 4 * t == 1
    # The singular branch has one degree-30 vertex, and its remaining degree
    # counts follow from pairings with a_0 = r - 2 y_i.
    assert 30 + 30 * 24 + 27 * 26 == 2 * 726
    output = {
        "scope": "Complete norm-one and perpendicular-root search in each local four-generator lattice only",
        "arithmetic": "integer Gram matrices, Fraction inverse, exact dual-coordinate boxes",
        "case_count": len(records), "forbidden_edge_degree_pairs": forbidden,
        "allowed_degree": dict(sorted(allowed.items())),
        "m726_degree30_branch": {"24": 30, "26": 27, "30": 1},
        "case": records, "status": "all_assertions_passed",
    }
    destination = Path(__file__).with_suffix(".json")
    destination.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items() if key != "case"}, indent=2))


if __name__ == "__main__":
    main()
