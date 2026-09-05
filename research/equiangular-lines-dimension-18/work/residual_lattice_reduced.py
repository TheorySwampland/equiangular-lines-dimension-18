#!/usr/bin/env python3
"""Exact rank-at-most-three even-lattice norm-six shell enumeration.

The coverage proof is in residual_lattice_reduced.md.  No floating-point
arithmetic or third-party dependency is used.  Run with uv run as documented
there; the default JSON output is adjacent to this script.
"""

from collections import Counter
from itertools import combinations_with_replacement, product
import json
from math import isqrt
from pathlib import Path
import sys


def determinant(g):
    if len(g) == 1:
        return g[0][0]
    if len(g) == 2:
        return g[0][0] * g[1][1] - g[0][1] * g[1][0]
    return (g[0][0] * (g[1][1] * g[2][2] - g[1][2] * g[2][1])
            - g[0][1] * (g[1][0] * g[2][2] - g[1][2] * g[2][0])
            + g[0][2] * (g[1][0] * g[2][1] - g[1][1] * g[2][0]))


def inner(g, x, y):
    return sum(x[i] * g[i][j] * y[j] for i in range(len(g)) for j in range(len(g)))


def diagonal_cofactor(g):
    result = []
    for i in range(len(g)):
        minor = [[g[j][k] for k in range(len(g)) if k != i]
                 for j in range(len(g)) if j != i]
        result.append(determinant(minor) if minor else 1)
    return result


def shell(g, norm):
    # Cauchy--Schwarz against the dual basis gives x_i^2 <= norm*(G^-1)_ii.
    det = determinant(g)
    bounds = [isqrt(norm * c // det) for c in diagonal_cofactor(g)]
    vectors = [x for x in product(*(range(-b, b + 1) for b in bounds))
               if inner(g, x, x) == norm]
    return bounds, vectors


def candidates(rank):
    for diag in combinations_with_replacement((2, 4, 6), rank):
        pairs = [(i, j) for i in range(rank) for j in range(i + 1, rank)]
        for off in product(*(range(-diag[i] // 2, diag[i] // 2 + 1) for i, _ in pairs)):
            g = [[diag[i] if i == j else 0 for j in range(rank)] for i in range(rank)]
            for (i, j), value in zip(pairs, off):
                g[i][j] = g[j][i] = value
            # Sylvester's criterion uses the leading principal minors.
            if all(determinant([row[:k] for row in g[:k]]) > 0 for k in range(1, rank + 1)):
                yield g


def a3_basis(g):
    """Find columns of a unimodular P with P^t G P the A3 Cartan matrix."""
    target = [[2, -1, 0], [-1, 2, -1], [0, -1, 2]]
    _, roots = shell(g, 2)
    for x, y, z in product(roots, repeat=3):
        if inner(g, x, y) != -1 or inner(g, x, z) != 0 or inner(g, y, z) != -1:
            continue
        columns = [x, y, z]
        p = [list(row) for row in zip(*columns)]
        transformed = [[inner(g, columns[i], columns[j]) for j in range(3)] for i in range(3)]
        if abs(determinant(p)) == 1 and transformed == target:
            return p
    raise AssertionError(f"No A3 certificate for {g}")


def main():
    result = {
        "arithmetic": "exact integers only",
        "norm": 6,
        "coverage": "greedy successive-minimum basis lemma in rank at most three",
        "rank": {},
    }
    for rank in (1, 2, 3):
        records = []
        histogram = Counter()
        diagonal_summary = {}
        for g in candidates(rank):
            bounds, vectors = shell(g, 6)
            count = len(vectors)
            record = {"gram": g, "determinant": determinant(g),
                      "coordinate_bound": bounds, "shell_count": count}
            if rank == 3 and count > 18:
                assert count == 24
                assert [g[i][i] for i in range(3)] == [2, 2, 2]
                assert determinant(g) == 4
                record["a3_basis_matrix"] = a3_basis(g)
                record["shell"] = vectors
            records.append(record)
            histogram[count] += 1
            key = ",".join(str(g[i][i]) for i in range(rank))
            diagonal_summary.setdefault(key, Counter())[count] += 1
        result["rank"][str(rank)] = {
            "candidate_count": len(records),
            "shell_count_histogram": dict(sorted(histogram.items())),
            "maximum": max(histogram),
            "diagonal_summary": {
                key: {"candidate_count": sum(value.values()), "maximum": max(value),
                      "histogram": dict(sorted(value.items()))}
                for key, value in diagonal_summary.items()
            },
            "candidate": records,
        }
    assert [result["rank"][str(r)]["candidate_count"] for r in (1, 2, 3)] == [3, 26, 990]
    assert [result["rank"][str(r)]["maximum"] for r in (1, 2, 3)] == [2, 6, 24]
    assert result["rank"]["3"]["shell_count_histogram"] == {
        0: 31, 2: 44, 4: 216, 6: 266, 8: 247, 10: 106, 12: 58, 18: 6, 24: 16,
    }
    destination = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_suffix(".json")
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    for rank, data in result["rank"].items():
        print(f"rank {rank}: {data['candidate_count']} candidates; "
              f"maximum {data['maximum']}; histogram {data['shell_count_histogram']}")
    print(f"Output: {destination}")


if __name__ == "__main__":
    main()
