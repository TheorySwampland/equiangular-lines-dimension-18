"""Exact 57-line witness and exhaustive extension check; Python standard library.

Run with: uv run --no-project research/equiangular-lines-dimension-18/work/lower_verify.py
The emitted certificate uses integer rows W; the actual line vectors are W/sqrt(72).
"""

from fractions import Fraction
from itertools import combinations, permutations, product
from math import lcm
from pathlib import Path
import json


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def row_basis(matrix):
    echelon = []
    index = []
    for i, row in enumerate(matrix):
        v = list(map(Fraction, row))
        for pivot, old in echelon:
            f = v[pivot]
            if f:
                v = [a - f * b for a, b in zip(v, old)]
        pivot = next((j for j, a in enumerate(v) if a), None)
        if pivot is not None:
            f = v[pivot]
            echelon.append((pivot, [a / f for a in v]))
            index.append(i)
    return index


def inverse(matrix):
    n = len(matrix)
    a = [list(map(Fraction, row)) + [Fraction(i == j) for j in range(n)]
         for i, row in enumerate(matrix)]
    for j in range(n):
        pivot = next(i for i in range(j, n) if a[i][j])
        a[j], a[pivot] = a[pivot], a[j]
        f = a[j][j]
        a[j] = [x / f for x in a[j]]
        for i in range(n):
            if i != j and a[i][j]:
                f = a[i][j]
                a[i] = [x - f * y for x, y in zip(a[i], a[j])]
    return [row[n:] for row in a]


def clique_check():
    """Enumerate every clique by increasing vertex order (40 vertices)."""
    vertices = [(frozenset(s), e) for s in combinations(range(6), 3) for e in (-1, 1)]
    adjacency = []
    for s, e in vertices:
        adjacency.append(sum(1 << j for j, (t, f) in enumerate(vertices)
                             if 3 - len(s & t) + (e != f) in (2, 3)))
    counts = [0] * 41
    def visit(candidates, size):
        counts[size] += 1
        while candidates:
            bit = candidates & -candidates
            candidates ^= bit
            visit(candidates & adjacency[bit.bit_length() - 1], size + 1)
    visit((1 << len(vertices)) - 1, 0)
    maximum = max(i for i, count in enumerate(counts) if count)
    assert maximum == 7 and counts[7] == 960
    c1 = [(s, -1) for s in ((0, 2, 4), (0, 3, 5), (1, 2, 5), (1, 3, 4))]
    c2 = c1 + [(s, 1) for s in ((0, 1, 5), (1, 2, 3), (3, 4, 5))]
    c1 += [(s, 1) for s in ((0, 1, 2), (2, 3, 4), (0, 4, 5))]
    orbit = []
    for clique, flip in product((c1, c2), (-1, 1)):
        orbit.append({tuple(sorted((tuple(sorted(p[x] for x in s)), e * flip)
                                   for s, e in clique)) for p in permutations(range(6))})
    assert [len(o) for o in orbit] == [240] * 4
    assert len(set.union(*orbit)) == counts[7]
    return {"vertex_count": 40, "clique_number": maximum,
            "clique_count_by_size": counts[:maximum + 1],
            "S6_orbit_size": [len(o) for o in orbit]}


def coset_check():
    """Minimum squared norm subject to the switching-root pairing being one."""
    table = []
    for a, b, c in product(range(6), range(2), range(2)):
        if (a + b + c) % 2 == 0:
            minimum = None  # The switching-root pairing is even in this coset.
        else:
            m = [(a + 3 * b) % 6, (a + 3 * c) % 6, a]
            minimum = sum((Fraction(x * (6 - x), 6) for x in m), Fraction(1, 2))
            minimum += Fraction(c + b + ((b + c) % 2), 2)
        table.append({"a_b_c": [a, b, c], "minimum_norm_with_root_pairing_one":
                      None if minimum is None else str(minimum)})
    allowed = [r["a_b_c"] for r in table
               if r["minimum_norm_with_root_pairing_one"] is not None
               and Fraction(r["minimum_norm_with_root_pairing_one"]) <= 3]
    assert allowed == [[0, 0, 1], [0, 1, 0], [1, 0, 0], [3, 1, 1], [5, 0, 0]]
    return {"index_of_root_sublattice": 24, "lattice_discriminant": 6,
            "coset_bound": table, "allowed_coset": allowed,
            "norm_three_vector_count_with_root_pairing_one": 672}


def construction():
    """Cyclic Latin square and the paper's c1 Pasch clique in every component."""
    pasch = [(s, -1) for s in ((0, 2, 4), (0, 3, 5), (1, 2, 5), (1, 3, 4))]
    pasch += [(s, 1) for s in ((0, 1, 2), (2, 3, 4), (0, 4, 5))]
    affine6 = []
    for i in range(6):
        for j in range(6):
            row = []
            for k in (i, j, (i + j) % 6):
                row += [1 - 6 * (h == k) for h in range(6)]
            row += [0] * 6 + [3, -3]
            affine6.append(row)
    for component in range(3):
        for subset, sign in pasch:
            row = [0] * 26
            row[6 * component:6 * (component + 1)] = [3 - 6 * (h in subset) for h in range(6)]
            scalar = ((0, sign, 1), (1, 0, sign), (sign, 1, 0))[component]
            for k, s in enumerate(scalar):
                row[18 + 2 * k:20 + 2 * k] = [3 * s, -3 * s]
            row[24:26] = [3, -3]
            affine6.append(row)
    rho6 = [0] * 24 + [6, -6]
    w = [[2 * x - r for x, r in zip(row, rho6)] for row in affine6]
    gram = []
    for i, row in enumerate(w):
        products = [dot(row, other) for other in w]
        assert products[i] == 360
        assert all(x in (-72, 72) for j, x in enumerate(products) if i != j)
        gram.append([x // 72 for x in products])
    basis = row_basis(w)
    assert len(w) == 57 and len(basis) == 18
    return w, gram, basis


def extension_check(gram, basis):
    """Check every 2^17 sign profile up to global reversal using exact arithmetic.

    If b is the inner-product vector with a basis, the unique projected extension
    has norm q=b^T B^-1 b. An extension in the same dimension needs q=5;
    an extension in some larger dimension needs q<=5.
    """
    n = len(basis)
    bgram = [[gram[i][j] for j in basis] for i in basis]
    inv = inverse(bgram)
    denominator = lcm(*(x.denominator for row in inv for x in row))
    numerator = [[int(x * denominator) for x in row] for row in inv]
    assert all(sum(bgram[i][k] * numerator[k][j] for k in range(n))
               == denominator * (i == j) for i in range(n) for j in range(n))
    # Maps a sign profile to all old-line inner products, with common denominator.
    product_map = [[sum(gram[i][basis[k]] * numerator[k][j] for k in range(n))
                    for j in range(n)] for i in range(len(gram))]
    signs = [1] * n
    transformed = [sum(row) for row in numerator]
    qnum = sum(transformed)
    norm_candidates = 0
    feasible = []
    for iteration in range(1 << (n - 1)):
        if iteration:
            j = (iteration & -iteration).bit_length()  # Gray-code bit, fixing bit zero.
            old_sign = signs[j]
            qnum += -4 * old_sign * transformed[j] + 4 * numerator[j][j]
            signs[j] = -old_sign
            for k in range(n):
                transformed[k] -= 2 * old_sign * numerator[k][j]
        if qnum <= 5 * denominator:
            norm_candidates += 1
            products = [dot(row, signs) for row in product_map]
            if all(x in (-denominator, denominator) for x in products):
                assert qnum == dot(signs, transformed)
                feasible.append({"basis_sign": list(signs), "norm": str(Fraction(qnum, denominator)),
                                 "all_sign": [x // denominator for x in products]})
    histogram = {}
    for row in feasible:
        histogram[row["norm"]] = histogram.get(row["norm"], 0) + 1
    assert histogram == {"4": 18}, histogram
    return {"basis_index_zero_based": basis, "basis_gram_inverse_denominator": denominator,
            "basis_gram_inverse_numerator": numerator,
            "sign_profiles_up_to_negation": 1 << (n - 1),
            "profiles_with_projected_norm_at_most_five": norm_candidates,
            "compatible_projected_norm_histogram_up_to_negation": histogram,
            "same_dimension_extension_count": 0, "feasible_projection": feasible}


def main():
    w, gram, basis = construction()
    result = {"construction": "cyclic Latin square S[i,j]=(i+j) mod 6, and c1 in all three Pasch components",
              "line_count": len(w), "rank": len(basis), "line_vector_scale": "W / sqrt(72)",
              "norm": 5, "absolute_off_diagonal_inner_product": 1, "W": w, "Gram": gram,
              "pasch_clique_check": clique_check(), "coset_check": coset_check(),
              "extension_check": extension_check(gram, basis)}
    path = Path(__file__).with_name("lower_certificate.json")
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"line_count": result["line_count"], "rank": result["rank"],
                      "clique_check": result["pasch_clique_check"],
                      "extension_norm_histogram": result["extension_check"]["compatible_projected_norm_histogram_up_to_negation"],
                      "same_dimension_extension_count": 0,
                      "certificate": str(path)}, indent=2))


if __name__ == "__main__":
    main()
