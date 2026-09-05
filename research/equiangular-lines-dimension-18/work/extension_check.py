"""Independently audit an integer Gram matrix and enumerate extension projections.

Usage: uv run --no-project <this-file> <certificate.json> [--prefix N] [--output PATH]
Uses only the Python standard library; all decisions use integer or rational arithmetic.
"""

import argparse
from collections import Counter
from fractions import Fraction as Q
import json
from math import lcm
from pathlib import Path


def gram_basis(g):
    """Symmetric elimination both proves PSD and selects a positive principal basis."""
    a = [[Q(x) for x in row] for row in g]
    n = len(a)
    remaining = list(range(n))
    basis = []
    pivots = []
    while remaining:
        assert all(a[i][i] >= 0 for i in remaining), "Gram is not PSD"
        k = next((i for i in remaining if a[i][i]), None)
        if k is None:
            assert all(a[i][j] == 0 for i in remaining for j in remaining), "Gram is not PSD"
            break
        remaining.remove(k)
        p = a[k][k]
        pivots.append(p)
        basis.append(k)
        for i in remaining:
            for j in remaining:
                a[i][j] -= a[i][k] * a[k][j] / p
    return basis, pivots


def invert(a):
    n = len(a)
    m = [[Q(x) for x in row] + [Q(i == j) for j in range(n)] for i, row in enumerate(a)]
    for i in range(n):
        # Positive definite principal matrices have nonzero leading pivots.
        q = m[i][i]
        assert q > 0
        m[i] = [v / q for v in m[i]]
        for j in range(n):
            if j != i:
                q = m[j][i]
                m[j] = [v - q * w for v, w in zip(m[j], m[i])]
    return [row[n:] for row in m]


def enumerate_projection(g):
    n = len(g)
    assert all(len(row) == n for row in g)
    assert all(type(x) is int for row in g for x in row)
    assert all(g[i][j] == g[j][i] for i in range(n) for j in range(n))
    assert all(g[i][i] == 5 for i in range(n))
    assert all(abs(g[i][j]) == 1 for i in range(n) for j in range(i))
    basis, pivots = gram_basis(g)
    r = len(basis)
    inv = invert([[g[i][j] for j in basis] for i in basis])
    d = lcm(*(x.denominator for row in inv for x in row))
    m = [[int(d * x) for x in row] for row in inv]
    h = [[sum(g[i][basis[k]] * m[k][j] for k in range(r)) for j in range(r)] for i in range(n)]
    # This identity certifies that the selected vectors span the entire input.
    assert all(sum(h[i][k] * g[basis[k]][j] for k in range(r)) == d * g[i][j]
               for i in range(n) for j in range(n))
    signs = [1] * r
    ms = [sum(row) for row in m]
    hs = [sum(row) for row in h]
    norm = sum(ms)
    feasible = []
    compatible_norm = Counter()
    for step in range(1 << (r - 1)):
        if step:
            # Reflected Gray order fixes the first basis sign and changes one other sign.
            k = (step & -step).bit_length()
            delta = -2 * signs[k]
            norm += 2 * delta * ms[k] + 4 * m[k][k]
            signs[k] = -signs[k]
            ms = [x + delta * row[k] for x, row in zip(ms, m)]
            hs = [x + delta * row[k] for x, row in zip(hs, h)]
        if all(abs(x) == d for x in hs):
            q = Q(norm, d)
            compatible_norm[str(q)] += 1
            if norm <= 5 * d:
                feasible.append({"basis_sign": signs[:], "sign": [x // d for x in hs],
                                 "projection_norm": str(q)})
    return {"line_count": n, "rank": r, "psd_pivot": [str(x) for x in pivots],
            "basis_index": basis, "inverse_denominator": d, "scaled_inverse": m,
            "profiles_checked": 1 << (r - 1),
            "compatible_projection_norm_count": dict(sorted(compatible_norm.items())),
            "same_span_extension_count": sum(x["projection_norm"] == "5" for x in feasible),
            "feasible_projection": feasible}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", type=Path)
    parser.add_argument("--prefix", type=int)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = json.loads(args.certificate.read_text())
    g = data["Gram"]
    if args.prefix is not None:
        g = [row[:args.prefix] for row in g[:args.prefix]]
    result = enumerate_projection(g)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items()
                      if k not in ("scaled_inverse", "feasible_projection", "psd_pivot")}, indent=2))


if __name__ == "__main__":
    main()
