"""Independently audit the complete local-graph pair-lattice certificate.

Run from the repository root:
    UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/local_graph_pair_lattice_audit.py

Uses exact rational LDL ellipsoid recursion, without importing the generating
program. Only local_graph_pair_lattice_audit.json is written. This validates
local norm-one enumeration, not full graph realization.
"""

import hashlib
import json
from itertools import combinations_with_replacement
from fractions import Fraction as Q
from math import isqrt
from pathlib import Path
from time import monotonic


def ellipsoid(G):
    n = len(G)
    L = [[Q(int(i == j)) for j in range(n)] for i in range(n)]
    diag = []
    for i in range(n):
        di = Q(G[i][i]) - sum(L[i][s] ** 2 * diag[s] for s in range(i))
        assert di > 0
        diag.append(di)
        for j in range(i + 1, n):
            L[j][i] = (
                Q(G[j][i])
                - sum(L[j][s] * L[i][s] * diag[s] for s in range(i))
            ) / di
    assert all(
        Q(G[i][j]) == sum(L[i][s] * diag[s] * L[j][s] for s in range(n))
        for i in range(n)
        for j in range(n)
    )
    point = [0] * n
    result = []

    def descend(i, remaining):
        if i < 0:
            if remaining == 0:
                result.append(tuple(point))
            return
        center = sum(L[j][i] * point[j] for j in range(i + 1, n))
        p, q = center.numerator, center.denominator
        radius2 = remaining / diag[i] * q * q
        bound = isqrt(radius2.numerator // radius2.denominator)
        low = -((bound + p) // q)
        high = (bound - p) // q
        for value in range(low, high + 1):
            term = diag[i] * (value + center) ** 2
            assert term <= remaining
            point[i] = value
            descend(i - 1, remaining - term)

    descend(n - 1, Q(1))
    return result


def run_audit(path_to_json):
    start = monotonic()
    raw = Path(path_to_json).read_bytes()
    data = json.loads(raw)
    assert data["complete"] is True
    ranges = {726: (21, 30), 727: (22, 29), 728: (22, 28), 729: (23, 27), 730: (24, 26)}
    expected = {(edges, first, second, adjacency)
                for edges, (low, high) in ranges.items()
                for first, second in combinations_with_replacement(range(low, high + 1), 2)
                for adjacency in range(2)}
    actual = [(row["edges"], *row["degree"], row["adjacency"]) for row in data["case"]]
    assert len(actual) == len(set(actual)) == 280 and set(actual) == expected
    checked = singular = leaves = nonempty = 0
    for row in data["case"]:
        assert monotonic() - start < 10
        k = row["k"]
        t, u = (25 - d for d in row["degree"])
        a = row["adjacency"]
        D = 10 * k - 2
        f = lambda z: 24 * k - 5 - 2 * z - 5 * z * z
        c = 4 * k - 1 - t - u - 5 * t * u - a * D
        psd = f(t) >= 0 and f(u) >= 0 and f(t) * f(u) >= c * c
        assert psd == row["PSD"]
        if not psd:
            continue
        G = row["gram"]
        assert G == [[2, 1, 0, 1, 1], [1, 3, -1, 1, 1],
                     [0, -1, 2 * k, t, u], [1, 1, t, 3, 1 - a],
                     [1, 1, u, 1 - a, 3]]
        ix = row["basis_indices"]
        B = [[G[i][j] for j in ix] for i in ix]
        assert B == row["basis_gram"]
        if len(ix) == 4:
            singular += 1
            v = row["integral_relation"]
            omitted = set(range(5)) - set(ix)
            assert len(omitted) == 1 and abs(v[next(iter(omitted))]) == 1
            assert all(sum(G[i][j] * v[j] for j in range(5)) == 0 for i in range(5))
        else:
            assert ix == list(range(5)) and row["integral_relation"] is None
        found = []
        for x in ellipsoid(B):
            full = [0] * 5
            for i, v in zip(ix, x):
                full[i] = v
            assert sum(
                full[i] * G[i][j] * full[j]
                for i in range(5)
                for j in range(5)
            ) == 1
            found.append(tuple(full))
        assert sorted(found) == sorted(
            tuple(x) for x in row["norm_one_vectors_in_integral_basis"]
        ), (row["edges"], row["degree"], a)
        checked += 1
        leaves += len(found)
        nonempty += bool(found)
        assert bool(found) == (row["status"] == "excluded_by_norm_one")
    assert (checked, singular, nonempty, leaves) == (224, 6, 10, 40)
    return {
        "complete": True,
        "certificate_sha256": hashlib.sha256(raw).hexdigest(),
        "pair_cases_checked": len(actual),
        "PSD_cases_checked": checked,
        "singular_relations_checked": singular,
        "norm_one_cases": nonempty,
        "norm_one_vectors_in_integral_bases": leaves,
        "elapsed_seconds": round(monotonic() - start, 4),
        "method": "Independent exact rational LDL ellipsoid recursion; no author module imported",
    }


if __name__ == "__main__":
    path = Path(__file__).with_name("local_graph_pair_lattice.json")
    report = run_audit(path)
    Path(__file__).with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
