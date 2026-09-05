"""Complete five-generator local-lattice audit for base sizes 726 through 730.

Standard library only; no production enumerator is imported. The 280 ordered
choices here consist of an unordered degree pair and one adjacency bit. All
positive-semidefinite cases receive a complete norm-one inverse-Gram-box
search. Singular cases have a unit-coefficient integral relation, so deleting
that generator preserves the generated lattice exactly.

Run from the repository root:
    UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/local_graph_pair_lattice.py

Only local_graph_pair_lattice.json is written. This is a necessary-condition
audit of local sublattices, not an enumeration of complete 59-line candidates.
"""

from collections import Counter
from fractions import Fraction as Q
import hashlib
from itertools import combinations_with_replacement, product
import json
from math import gcd, isqrt, lcm, prod
from pathlib import Path
import time


DEGREE_RANGE = {726: (21, 30), 727: (22, 29), 728: (22, 28),
                729: (23, 27), 730: (24, 26)}


def reduced_row_echelon(matrix):
    rows = [[Q(value) for value in row] for row in matrix]
    pivots = []
    position = 0
    for column in range(len(rows[0])):
        pivot = next((i for i in range(position, len(rows)) if rows[i][column]), None)
        if pivot is None:
            continue
        rows[position], rows[pivot] = rows[pivot], rows[position]
        scale = rows[position][column]
        rows[position] = [value / scale for value in rows[position]]
        for i in range(len(rows)):
            if i != position:
                scale = rows[i][column]
                rows[i] = [x - scale * y for x, y in zip(rows[i], rows[position])]
        pivots.append(column)
        position += 1
        if position == len(rows):
            break
    return rows, pivots


def inverse(matrix):
    size = len(matrix)
    augmented = [row + [int(i == j) for j in range(size)]
                 for i, row in enumerate(matrix)]
    rows, pivots = reduced_row_echelon(augmented)
    assert pivots == list(range(size))
    result = [row[size:] for row in rows]
    assert all(sum(matrix[i][k] * result[k][j] for k in range(size)) == (i == j)
               for i in range(size) for j in range(size))
    return result


def norm(matrix, coefficients):
    return sum(a * b * matrix[i][j] for i, a in enumerate(coefficients)
               for j, b in enumerate(coefficients))


def pair_gram(k, t, u, adjacency):
    return [[2, 1, 0, 1, 1], [1, 3, -1, 1, 1],
            [0, -1, 2 * k, t, u], [1, 1, t, 3, 1 - adjacency],
            [1, 1, u, 1 - adjacency, 3]]


def f(k, t):
    return 24 * k - 5 - 2 * t - 5 * t * t


def cross(k, t, u, adjacency):
    return 4 * k - 1 - t - u - 5 * t * u - adjacency * (10 * k - 2)


def complete_short_vectors(gram, determinant):
    keep = list(range(5))
    relation = None
    if determinant == 0:
        rows, pivots = reduced_row_echelon(gram)
        assert len(pivots) == 4
        free = next(i for i in range(5) if i not in pivots)
        relation = [Q(int(i == free)) for i in range(5)]
        for i, pivot in enumerate(pivots):
            relation[pivot] = -rows[i][free]
        denominator = lcm(*(value.denominator for value in relation))
        relation = [int(value * denominator) for value in relation]
        divisor = gcd(*relation)
        relation = [value // divisor for value in relation]
        assert all(sum(a * b for a, b in zip(row, relation)) == 0 for row in gram)
        omitted = next(i for i, value in enumerate(relation) if abs(value) == 1)
        keep = [i for i in range(5) if i != omitted]
    basis_gram = [[gram[i][j] for j in keep] for i in keep]
    dual = inverse(basis_gram)
    assert all(dual[i][i] > 0 for i in range(len(keep)))
    # Dual Cauchy-Schwarz: a norm-one coefficient obeys c_i^2 <= (G^-1)_ii.
    bounds = [isqrt(dual[i][i].numerator // dual[i][i].denominator)
              for i in range(len(keep))]
    vectors = []
    for coefficients in product(*(range(-bound, bound + 1) for bound in bounds)):
        if norm(basis_gram, coefficients) != 1:
            continue
        lifted = [0] * 5
        for i, value in zip(keep, coefficients):
            lifted[i] = value
        assert norm(gram, lifted) == 1
        vectors.append(lifted)
    return {"integral_relation": relation, "basis_indices": keep,
            "basis_gram": basis_gram, "inverse_gram_box_bound": bounds,
            "coordinate_box_point_count": prod(2 * bound + 1 for bound in bounds),
            "norm_one_vectors_in_integral_basis": vectors,
            "complete_norm_one_search": True}


def class_count_bound(edge_count, allowed):
    k = 731 - edge_count
    denominator = 10 * k - 2
    low, high = DEGREE_RANGE[edge_count]
    bounds = {}
    records = []
    for degree in range(low, high + 1):
        t = 25 - degree
        coefficient = cross(k, t, t, 0)
        bound = min(58, (2 * denominator) // (-coefficient)) if coefficient < 0 else 58
        if not allowed[(degree, degree)]:
            bound = min(bound, 1)
        bounds[degree] = bound
        records.append({"degree": degree, "class_sum_J_coefficient": str(Q(coefficient, denominator)),
                        "count_upper_bound": bound})
    conditional = []
    for anchor in range(low, high + 1):
        t = 25 - anchor
        if f(k, t) == 0:
            continue
        for degree in range(low, high + 1):
            if degree == anchor:
                continue
            possibilities = allowed[tuple(sorted((anchor, degree)))]
            if len(possibilities) != 1:
                continue
            adjacency = possibilities[0]
            u = 25 - degree
            beta = (Q(cross(k, u, u, 0))
                    - Q(cross(k, t, u, adjacency) ** 2, f(k, t))) / denominator
            count_bound = int(Q(2) // (-beta)) if beta < 0 else None
            if beta == 0 or (count_bound is not None and count_bound < bounds[degree]):
                conditional.append({"existing_vertex_degree": anchor, "target_class_degree": degree,
                                    "forced_adjacency": adjacency, "beta": str(beta),
                                    "count_upper_bound": count_bound,
                                    "edge_bound": "2*e <= 2*n + beta*n^2"})
    return {"unconditional": records, "conditional_improvement": conditional}


def verify_relation_and_count():
    # Each coefficient relation is checked against the relevant original Gram.
    specifications = [(726, 21, 24, 1, [-1, -1, -1, 2, 1]),
                      (726, 24, 30, 1, [-1, 0, 1, 0, 2]),
                      (726, 26, 30, 0, [-1, 0, 1, 0, 2]),
                      (728, 28, 28, 0, [-1, 0, 1, 1, 1]),
                      (729, 27, 27, 1, [-1, 0, 1, 1, 1])]
    for edges, first, second, adjacency, relation in specifications:
        gram = pair_gram(731 - edges, 25 - first, 25 - second, adjacency)
        assert all(sum(x * y for x, y in zip(row, relation)) == 0 for row in gram)

    families = [
        (726, "degree21 adjacent to degree24", range(21),
         lambda q: {21: 1, 24: 14 + q, 25: 23 - q, 26: 20 - q, 27: q}),
        (728, "two degree28 vertices", range(29),
         lambda q: {24: q, 25: 56 - 2 * q, 26: q, 28: 2}),
        (729, "two adjacent degree27 vertices", range(27),
         lambda q: {24: q, 25: 52 - 2 * q, 26: q + 4, 27: 2}),
        (729, "four degree27 vertices", range(28),
         lambda q: {24: q, 25: 54 - 2 * q, 26: q, 27: 4}),
        (728, "degree22 present and four degree27 vertices", range(18),
         lambda q: {22: 1, 24: q, 25: 52 - 2 * q, 26: q + 1, 27: 4}),
    ]
    reports = []
    for edges, condition, parameters, counts in families:
        for parameter in parameters:
            count = counts(parameter)
            assert min(count.values()) >= 0
            assert sum(count.values()) == 58
            assert sum(degree * number for degree, number in count.items()) == 2 * edges
        reports.append({"edges": edges, "condition": condition,
                        "parameter_interval": [min(parameters), max(parameters)],
                        "count_at_parameter_zero": counts(0),
                        "count_change_per_parameter": {degree: counts(1)[degree] - count
                                                       for degree, count in counts(0).items()},
                        "all_handshake_checks_passed": True})
    return reports


def main():
    started = time.monotonic()
    directory = Path(__file__).resolve().parent
    previous_raw = (directory / "local_graph_low_rank.json").read_bytes()
    previous = json.loads(previous_raw)
    for edges, (low, high) in DEGREE_RANGE.items():
        assert previous["allowed_degree"][str(edges)] == list(range(low, high + 1))
    cases = []
    summaries = []
    for edges, (low, high) in DEGREE_RANGE.items():
        k = 731 - edges
        denominator = 10 * k - 2
        allowed = {}
        for first, second in combinations_with_replacement(range(low, high + 1), 2):
            allowed[(first, second)] = []
            t, u = 25 - first, 25 - second
            assert f(k, t) >= 0 and f(k, u) >= 0
            for adjacency in range(2):
                gram = pair_gram(k, t, u, adjacency)
                identities = [([-1, -1, -1, 1, 1], 5 + 2 * k - 2 * (t + u) - 2 * adjacency),
                              ([-1, 0, 1, -1, 2], 11 + 2 * k - 2 * t + 4 * u + 4 * adjacency),
                              ([-2, 0, 1, 1, 2], 15 + 2 * k + 2 * t + 4 * u - 4 * adjacency),
                              ([0, -1, -2, 1, 1], 3 + 8 * k - 4 * (t + u) - 2 * adjacency)]
                assert all(norm(gram, coefficient) == value for coefficient, value in identities)
                off = cross(k, t, u, adjacency)
                numerator = f(k, t) * f(k, u) - off * off
                assert numerator % denominator == 0
                determinant = numerator // denominator
                closed = (4 * (14 * k - 3 - t - u - 3 * t * t + t * u - 3 * u * u)
                          if adjacency == 0 else
                          6 * (9 * k - 2 - t - u - 2 * t * t - t * u - 2 * u * u))
                assert determinant == closed
                record = {"edges": edges, "k": k, "degree": [first, second],
                          "adjacency": adjacency, "gram": gram,
                          "schur_numerator": [[f(k, t), off], [off, f(k, u)]],
                          "schur_denominator": denominator, "determinant": determinant,
                          "PSD": numerator >= 0}
                if numerator < 0:
                    record["status"] = "excluded_by_PSD"
                else:
                    record.update(complete_short_vectors(gram, determinant))
                    witnesses = record["norm_one_vectors_in_integral_basis"]
                    # Retain the original bounded search for comparison with the full box.
                    small = [list(c) for c in product(range(-2, 3), repeat=5)
                             if norm(gram, c) == 1]
                    assert bool(small) == bool(witnesses)
                    record["bounded_cube_radius"] = 2
                    record["bounded_cube_norm_one_vectors"] = small
                    record["status"] = "excluded_by_norm_one" if witnesses else "survives_local_tests"
                    if not witnesses:
                        allowed[(first, second)].append(adjacency)
                cases.append(record)
        summaries.append({"edges": edges,
                          "forbidden_coexistence": [list(pair) for pair, choices in allowed.items() if not choices],
                          "forced_nonadjacency": [list(pair) for pair, choices in allowed.items() if choices == [0]],
                          "forced_adjacency": [list(pair) for pair, choices in allowed.items() if choices == [1]],
                          "class_count": class_count_bound(edges, allowed)})
    status = Counter(row["status"] for row in cases)
    assert len(cases) == 280
    assert dict(status) == {"excluded_by_PSD": 56, "survives_local_tests": 214,
                            "excluded_by_norm_one": 10}
    assert sum(row.get("coordinate_box_point_count", 0) for row in cases) == 14676
    report = {"complete": True,
              "scope": "All five-generator local lattices for the current one-vertex degree ranges and edges 726..730; not a full graph enumeration",
              "generator_order": ["r", "y0", "a0", "yi", "yj"],
              "degree_source_sha256": hashlib.sha256(previous_raw).hexdigest(),
              "case_count": len(cases), "status_count": dict(status),
              "complete_inverse_gram_box_point_count": 14676,
              "singular_case_count": sum(row["PSD"] and row["determinant"] == 0 for row in cases),
              "norm_one_exclusion": [{"edges": row["edges"], "degree": row["degree"],
                                      "adjacency": row["adjacency"],
                                      "witness": row["bounded_cube_norm_one_vectors"][0]}
                                     for row in cases if row["status"] == "excluded_by_norm_one"],
              "degree_pair_summary": summaries,
              "singular_and_equality_count_family": verify_relation_and_count(),
              "case": cases, "elapsed_seconds": time.monotonic() - started}
    Path(__file__).with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items()
                      if key in ["complete", "case_count", "status_count",
                                 "complete_inverse_gram_box_point_count", "singular_case_count",
                                 "norm_one_exclusion", "elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
