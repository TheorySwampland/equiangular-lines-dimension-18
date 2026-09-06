"""Exact eight-anchor projections and the finite high-weight compatibility test."""

from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import json
import time


def add(*vectors):
    return [sum(entries) for entries in zip(*vectors)]


def scale(c, vector):
    return [c * x for x in vector]


def dot(left, right):
    return sum(x * y for x, y in zip(left[:8], right[:8])) + 2 * left[8] * right[8]


def invert(matrix):
    n = len(matrix)
    a = [[Q(x) for x in row] + [Q(i == j) for j in range(n)]
         for i, row in enumerate(matrix)]
    determinant = Q(1)
    for i in range(n):
        pivot = next(j for j in range(i, n) if a[j][i])
        if pivot != i:
            a[i], a[pivot] = a[pivot], a[i]
            determinant = -determinant
        d = a[i][i]
        determinant *= d
        a[i] = [x / d for x in a[i]]
        for j in range(n):
            if j != i:
                c = a[j][i]
                a[j] = [x - c * y for x, y in zip(a[j], a[i])]
    return [row[n:] for row in a], determinant


def main():
    start = time.process_time()
    f = []
    for i in range(4):
        root = [Q(0)] * 9
        root[2 * i], root[2 * i + 1] = Q(1), Q(-1)
        f.append(root)
    q = [Q(0)] * 8 + [Q(1)]
    c = []
    # A2, A3, D2, D3; the underlying vertex cycle is 0--2--1--3--0.
    for positive, negative in [(0, 5), (6, 1), (2, 7), (4, 3)]:
        root = [Q(0)] * 9
        root[positive], root[negative] = Q(1), Q(-1)
        c.append(root)
    u = scale(Q(1, 2), add(*f))
    anchors = [add(u, scale(-1, root), scale(Q(1, 2), q)) for root in f]
    anchors += [add(u, scale(-1, root), scale(Q(-1, 2), q)) for root in c]
    gram = [[2 * dot(x, y) for y in anchors] for x in anchors]
    inverse, determinant = invert(gram)
    assert determinant == 2 ** 16
    profiles = []
    for tail in product((-1, 1), repeat=7):
        signs = (1,) + tail
        coefficients = [sum(inverse[i][j] * signs[j] for j in range(8)) for i in range(8)]
        projection = [sum(coefficients[i] * anchors[i][j] for i in range(8)) for j in range(9)]
        norm = 2 * dot(projection, projection)
        if norm > 5:
            continue
        root_pairings = [dot(projection, root) for root in f + c + [q]]
        if any(t.denominator != 1 or abs(t) > 1 for t in root_pairings):
            continue
        if any((projection[i] - projection[j]).denominator != 1
               or abs(projection[i] - projection[j]) > 1 for i, j in combinations(range(8), 2)):
            continue
        normal = [dot(projection, f[0])] + [-dot(projection, root) for root in f[1:]] + [dot(projection, q)]
        class_index = next((i for i in range(5) if normal == [Q((-1 if j < 4 else 1) * (i == j))
                                                           for j in range(5)]), None)
        assert class_index is not None
        if norm == 1:
            kind, sign, support = "q", 1, []
        else:
            minimum = min(projection[:8])
            support = [i for i in range(8) if projection[i] > minimum]
            sign = 1
            if len(support) > 4:
                support = [i for i in range(8) if i not in support]
                sign = -1
            kind = {1: "low", 3: "high"}[len(support)]
            assert norm == {"low": Q(7, 4), "high": Q(15, 4)}[kind]
        profiles.append({"id": len(profiles), "signs": signs,
                         "projection_in_root_coordinates": [str(x) for x in projection],
                         "projection_squared_norm": str(norm), "residual_squared_norm": str(5 - norm),
                         "normal_class": class_index, "kind": kind,
                         "canonical_switch": sign, "support": support})
    assert [sum(p["kind"] == kind for p in profiles) for kind in ("q", "low", "high")] == [1, 8, 8]
    high = [p for p in profiles if p["kind"] == "high"]
    high_tests = {}
    for count in (4, 5):
        survivors = []
        for subset in combinations(range(8), count):
            for tail in product((0, 1), repeat=count - 1):
                colors = (0,) + tail
                valid = True
                for a, b in combinations(range(count), 2):
                    overlap = len(set(high[subset[a]]["support"]) & set(high[subset[b]]["support"]))
                    if (overlap == 0 and colors[a] != colors[b]) or (overlap == 2 and colors[a] == colors[b]):
                        valid = False
                        break
                if valid:
                    class_counts = [sum(high[i]["normal_class"] == j for i in subset) for j in range(5)]
                    survivors.append({"profile_ids": [high[i]["id"] for i in subset],
                                      "colors": colors, "normal_class_counts": class_counts})
        high_tests[str(count)] = {"subset_count": len(list(combinations(range(8), count))),
                                  "survivors": survivors, "survivor_count": len(survivors)}
    report = {"scope": "Exact root-compatible projections; high residual equality classes only.",
              "anchor_gram": [[int(x) for x in row] for row in gram],
              "anchor_rank": 8, "anchor_determinant": int(determinant),
              "sign_profiles_examined": 128, "root_compatible_profile_count": len(profiles),
              "profiles": profiles, "high_subsets": high_tests,
              "cpu_seconds": time.process_time() - start}
    Path(__file__).with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("anchor_gram", "profiles")}, indent=2))


if __name__ == "__main__":
    main()
