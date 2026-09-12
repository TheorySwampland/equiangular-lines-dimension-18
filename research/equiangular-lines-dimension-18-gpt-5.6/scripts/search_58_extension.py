#!/usr/bin/env python3
"""Exact exhaustive test for a 58th line extending the canonical 57 set.

The 57 affine vectors are imported from :mod:`verify_57`.  After switching,
``q=2u-rho`` has squared norm 10 and pair products ``+/-2``.  A putative
58th vector q' must therefore lie in the same 18-dimensional span and have
inner product +/-2 with every existing q.  Choose an independent basis
``b[0],...,b[17]`` from the existing q's.  The first 18 target products are
then an arbitrary sign vector ``2*s``.  Exact inversion of the 18x18 Gram
matrix reconstructs q'; all 2^18 sign patterns are enumerated with integer
arithmetic (the transformed product matrix has denominator 3).

This is an exhaustive search *within the fixed canonical 57-line
construction*.  A negative result does not rule out a different 58/59-line
configuration.  No floating point arithmetic or external package is used.
"""

from __future__ import annotations

from fractions import Fraction as Q
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify_57  # noqa: E402


def dot(a, b):
    return sum((x * y for x, y in zip(a, b)), Q(0))


def independent_basis(vectors):
    """Return 18 independent vectors and their source indices, exactly."""
    rows = []
    pivots = []
    indices = []
    for index, vector in enumerate(vectors):
        row = list(vector)
        for old, pivot in zip(rows, pivots):
            if row[pivot]:
                factor = row[pivot] / old[pivot]
                for column in range(pivot, len(row)):
                    row[column] -= factor * old[column]
        pivot = next((j for j, value in enumerate(row) if value), None)
        if pivot is None:
            continue
        scale = row[pivot]
        rows.append([value / scale for value in row])
        pivots.append(pivot)
        indices.append(index)
        if len(rows) == 18:
            break
    assert len(rows) == 18
    return [vectors[index] for index in indices], indices


def inverse(matrix):
    n = len(matrix)
    augmented = [list(matrix[i]) + [Q(int(i == j)) for j in range(n)]
                 for i in range(n)]
    for column in range(n):
        pivot = next((i for i in range(column, n)
                      if augmented[i][column]), None)
        assert pivot is not None
        augmented[column], augmented[pivot] = augmented[pivot], augmented[column]
        scale = augmented[column][column]
        augmented[column] = [value / scale for value in augmented[column]]
        for row in range(n):
            if row != column and augmented[row][column]:
                factor = augmented[row][column]
                augmented[row] = [x - factor * y
                                  for x, y in zip(augmented[row], augmented[column])]
    return [row[n:] for row in augmented]


def signs(mask, n=18):
    return tuple(1 if (mask >> i) & 1 else -1 for i in range(n))


def main():
    affine, labels = verify_57.build()
    rho = verify_57.RHO
    q = [tuple(2 * x - y for x, y in zip(vector, rho)) for vector in affine]
    assert len(q) == 57 and all(dot(x, x) == 10 for x in q)
    assert all(dot(q[i], q[j]) in (Q(-2), Q(2))
               for i in range(57) for j in range(i))

    basis, basis_indices = independent_basis(q)
    gram = [[dot(x, y) for y in basis] for x in basis]
    gram_inverse = inverse(gram)

    # P[j,k] is the product <sum_i (2*s_i)(G^-1)_{ik} b_k, q_j>.
    # Entries lie in (1/3) Z; scale by 3 for enumeration.
    products = [[dot(qj, bi) for bi in basis] for qj in q]
    transform = [[2 * sum(products[j][i] * gram_inverse[i][k]
                          for i in range(18)) for k in range(18)]
                 for j in range(57)]
    assert all((3 * value).denominator == 1 for row in transform for value in row)
    transform3 = [[int(3 * value) for value in row] for row in transform]

    feasible = []
    for mask in range(1 << 18):
        sign = signs(mask)
        target = [sum(transform3[j][k] * sign[k] for k in range(18))
                  for j in range(57)]
        # target = 3 * <q',q_j>; required products are exactly +/-2.
        if all(value in (-6, 6) for value in target):
            coefficients = [2 * sum(gram_inverse[i][j] * sign[j]
                                     for j in range(18)) for i in range(18)]
            candidate = tuple(sum(coefficients[i] * basis[i][k]
                                  for i in range(18)) for k in range(26))
            feasible.append((mask, candidate, dot(candidate, candidate)))

    norm10 = [entry for entry in feasible if entry[2] == 10]
    duplicates = [entry for entry in norm10
                  if entry[1] in q or tuple(-x for x in entry[1]) in q]
    novel = [entry for entry in norm10 if entry not in duplicates]

    print("basis_indices=" + repr(basis_indices))
    print("sign_patterns=" + str(1 << 18))
    print("product_transform_scale=3")
    print("pairwise_feasible_patterns=" + str(len(feasible)))
    print("feasible_norm10_patterns=" + str(len(norm10)))
    print("existing_line_duplicates=" + str(len(duplicates)))
    print("novel_norm10_extensions=" + str(len(novel)))
    if feasible:
        print("feasible_norms=" + repr(sorted({entry[2] for entry in feasible})))

    # A valid extension must occur in ``novel``.  The assertion is the
    # reported result for this canonical construction.
    assert not novel


if __name__ == "__main__":
    main()
