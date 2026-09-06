"""Exact root-span projections for all five surviving three-bad patterns."""

from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json
import time


def inverse(matrix):
    n = len(matrix)
    a = [[Q(x) for x in row] + [Q(i == j) for j in range(n)]
         for i, row in enumerate(matrix)]
    determinant = Q(1)
    for i in range(n):
        pivot = next((j for j in range(i, n) if a[j][i]), None)
        if pivot is None:
            return None, Q(0)
        if pivot != i:
            a[i], a[pivot] = a[pivot], a[i]
            determinant = -determinant
        d = a[i][i]
        determinant *= d
        a[i] = [x / d for x in a[i]]
        for j in range(n):
            if j != i:
                d = a[j][i]
                a[j] = [x - d * y for x, y in zip(a[j], a[i])]
    return [row[n:] for row in a], determinant


def mul(matrix, vector):
    return tuple(sum(x * y for x, y in zip(row, vector)) for row in matrix)


def dot(left, matrix, right):
    return sum(x * y for x, y in zip(left, mul(matrix, right)))


def gram(vectors, matrix):
    return [[dot(x, matrix, y) for y in vectors] for x in vectors]


def data(alpha, beta):
    edges = [(0, i + 1) for i in range(3) for _ in range(alpha[i])]
    edges += [tuple(j + 1 for j in range(3) if j != i)
              for i in range(3) for _ in range(beta[i])]
    k = [[2 * (i == j) for j in range(8)] for i in range(8)]
    for j, edge in enumerate(edges):
        for i in edge:
            k[i][4 + j] = k[4 + j][i] = 1
    basis = []
    for i in range(8):
        test = basis + [i]
        if inverse([[k[a][b] for b in test] for a in test])[0] is not None:
            basis = test
    g = [[k[a][b] for b in basis] for a in basis]
    gi, _ = inverse(g)
    generators = [mul(gi, [k[j][i] for j in basis]) for i in range(8)]
    roots = set(generators)
    pending = list(roots)
    pairings = [mul(g, root) for root in generators]
    while pending:
        root = pending.pop()
        for generator, pairing in zip(generators, pairings):
            inner = sum(x * y for x, y in zip(root, pairing))
            new = tuple(x - inner * y for x, y in zip(root, generator))
            if new not in roots:
                roots.add(new)
                pending.append(new)
    anchors = [tuple(sum(generators[j][i] for j in range(4)) / 2
                     - root[i] + sign * generators[7][i] / 2
                     for i in range(len(basis)))
               for root, sign in [(x, 1) for x in generators[:4]]
               + [(x, -1) for x in generators[4:7]]]
    h = [[2 * x for x in row] for row in gram(anchors, g)]
    hi, determinant = inverse(h)
    assert hi is not None
    raw_profiles = []
    for tail in product((-1, 1), repeat=6):
        signs = (1,) + tail
        coefficients = mul(hi, signs)
        projection = tuple(sum(coefficients[j] * anchors[j][i] for j in range(7))
                           for i in range(len(basis)))
        norm = 2 * dot(projection, g, projection)
        raw_profiles.append({"signs": signs, "anchor_projection_squared_norm": str(norm)})
    profiles = []
    for normal in range(5):
        fixed = [Q(0)] * 5
        fixed[normal] = Q(-1 if normal == 0 else 1)
        choices = (-1, 0) if normal in (0, 4) else (0, 1)
        for cvalues in product(choices, repeat=3):
            values = fixed[:4] + list(cvalues) + fixed[4:]
            projection = mul(gi, [values[i] for i in basis])
            if any(dot(projection, g, generators[i]) != values[i] for i in range(8)):
                continue
            norm = 2 * dot(projection, g, projection)
            if norm > 5:
                continue
            if any(dot(projection, g, root).denominator != 1
                   or abs(dot(projection, g, root)) > 1 for root in roots):
                continue
            signs = tuple(2 * dot(projection, g, anchor) for anchor in anchors)
            assert all(abs(x) == 1 for x in signs)
            profiles.append({"normal_class": normal, "root_pairings": [int(x) for x in values],
                             "signs": [int(x) for x in signs],
                             "projection_basis_coordinates": [str(x) for x in projection],
                             "projection_squared_norm": str(norm),
                             "residual_squared_norm": str(5 - norm)})
    sizes = [13 - sum(beta)] + [11 + beta[i] - sum(alpha) + alpha[i] for i in range(3)]
    sizes += [9 - sum(beta) + sum(alpha)]
    return {"alpha": alpha, "beta": beta, "edges": edges, "good_sizes": sizes,
            "root_span_rank": len(basis), "root_count": len(roots),
            "root_basis_indices": basis, "root_basis_gram": g,
            "anchor_gram": [[int(x) for x in row] for row in h], "anchor_rank": 7, "anchor_determinant": int(determinant),
            "all_64_anchor_profiles": raw_profiles, "root_compatible_profiles": profiles,
            "profile_counts_by_normal_class": [sum(p["normal_class"] == i for p in profiles) for i in range(5)],
            "profile_norm_counts": {str(norm): sum(Q(p["projection_squared_norm"]) == norm for p in profiles)
                                    for norm in sorted({Q(p["projection_squared_norm"]) for p in profiles})}}


def main():
    start = time.process_time()
    patterns = [((0, 0, 0), (1, 1, 1)), ((0, 1, 1), (1, 0, 0)),
                ((0, 0, 2), (0, 0, 1)), ((0, 0, 1), (1, 0, 1)),
                ((0, 1, 1), (0, 1, 0))]
    result = [data(*pattern) for pattern in patterns]
    report = {"scope": "All 64 anchor sign profiles; root-span necessary profiles under the five known normal classes.",
              "patterns": result, "cpu_seconds": time.process_time() - start}
    Path(__file__).with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"cpu_seconds": report["cpu_seconds"], "patterns": [
        {key: row[key] for key in ("alpha", "beta", "good_sizes", "root_span_rank", "root_count",
                                  "anchor_determinant", "profile_counts_by_normal_class", "profile_norm_counts")}
        for row in result]}, indent=2))


if __name__ == "__main__":
    main()
