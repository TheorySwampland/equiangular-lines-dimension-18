#!/usr/bin/env python3
"""Exact verification of the 57-line construction from arXiv:2606.10421v1.

The script uses only ``fractions.Fraction`` and checks the construction in the
26 ambient coordinates (three A_5 blocks followed by four A_1 blocks).  The
cyclic Latin square of order six is used for the 36-vector block.  The three
7-vector blocks may independently use either of the two clique representatives
``c1`` and ``c2`` from Proposition 5.1 of the source paper.

No floating point arithmetic is used.  The vectors ``q = 2u-rho`` are the
unnormalized line representatives: q.q = 10, q_i.q_j = +/-2, and division by
sqrt(2) gives norm 5 and off-diagonal inner products +/-1.
"""

from __future__ import annotations

from itertools import product
from fractions import Fraction as F


ZERO6 = (F(0),) * 6
ZERO2 = (F(0),) * 2


def cat(*blocks: tuple[F, ...]) -> tuple[F, ...]:
    """Concatenate coordinate blocks."""

    return tuple(entry for block in blocks for entry in block)


def sub(a: tuple[F, ...], b: tuple[F, ...]) -> tuple[F, ...]:
    return tuple(x - y for x, y in zip(a, b))


def scale(k: int, a: tuple[F, ...]) -> tuple[F, ...]:
    return tuple(k * x for x in a)


def dot(a: tuple[F, ...], b: tuple[F, ...]) -> F:
    return sum((x * y for x, y in zip(a, b)), F(0))


def alpha5(i: int) -> tuple[F, ...]:
    """The minimum representative alpha_5^(i), with i in {1,...,6}."""

    if not 1 <= i <= 6:
        raise ValueError("alpha5 index must be in 1..6")
    return tuple(F(-5, 6) if coordinate + 1 == i else F(1, 6) for coordinate in range(6))


ALPHA5 = alpha5(6)
ALPHA1 = (F(1, 2), F(-1, 2))


def alpha_I(I: tuple[int, int, int] | set[int]) -> tuple[F, ...]:
    """alpha_I = 1/2(sum outside I e_j - sum inside I e_j)."""

    I = set(I)
    if len(I) != 3 or not I <= set(range(1, 7)):
        raise ValueError("I must be a 3-subset of {1,...,6}")
    return tuple(F(-1, 2) if coordinate + 1 in I else F(1, 2) for coordinate in range(6))


def signed_alpha1(sign: int) -> tuple[F, ...]:
    if sign not in (-1, 1):
        raise ValueError("sign must be +/-1")
    return tuple(sign * x for x in ALPHA1)


# The four blocks after the A_5 blocks are A_1 blocks.  This is the ordering
# used in equations (4.1)--(4.3) of the source.
RHO = cat(ZERO6, ZERO6, ZERO6, ZERO2, ZERO2, ZERO2, scale(2, ALPHA1))
BETA0 = cat(ALPHA5, ALPHA5, ALPHA5, ZERO2, ZERO2, ZERO2, ALPHA1)
BETA1 = cat(scale(3, ALPHA5), ZERO6, ZERO6, ZERO2, ALPHA1, ALPHA1, ALPHA1)
BETA2 = cat(ZERO6, scale(3, ALPHA5), ZERO6, ALPHA1, ZERO2, ALPHA1, ALPHA1)
BETA3 = cat(ZERO6, ZERO6, scale(3, ALPHA5), ALPHA1, ALPHA1, ZERO2, ALPHA1)


def x0(i: int, j: int, k: int) -> tuple[F, ...]:
    """x_{i,j,k} in beta_0 + Lambda."""

    return cat(alpha5(i), alpha5(j), alpha5(k), ZERO2, ZERO2, ZERO2, ALPHA1)


def xi(block: int, I: tuple[int, int, int], epsilon: int, epsilon2: int = 1) -> tuple[F, ...]:
    """x^(block)_{I,epsilon,epsilon2}, for block in {1,2,3}."""

    aI = alpha_I(I)
    e1 = signed_alpha1(epsilon)
    e2 = signed_alpha1(epsilon2)
    if block == 1:
        return cat(aI, ZERO6, ZERO6, ZERO2, e1, e2, ALPHA1)
    if block == 2:
        return cat(ZERO6, aI, ZERO6, e2, ZERO2, e1, ALPHA1)
    if block == 3:
        return cat(ZERO6, ZERO6, aI, e1, e2, ZERO2, ALPHA1)
    raise ValueError("block must be 1, 2, or 3")


# Proposition 5.1 representatives.  Each entry is (3-subset, sign), and the
# canonical switching representative has the second sign fixed to +1.
PASCH = (
    ((1, 3, 5), -1),
    ((1, 4, 6), -1),
    ((2, 3, 6), -1),
    ((2, 4, 5), -1),
)
C1 = PASCH + (
    ((1, 2, 3), 1),
    ((3, 4, 5), 1),
    ((1, 5, 6), 1),
)
C2 = PASCH + (
    ((1, 2, 6), 1),
    ((2, 3, 4), 1),
    ((4, 5, 6), 1),
)


def cyclic_latin(i: int, j: int) -> int:
    """A 1-based cyclic Latin square S_ij = i+j-1 (mod 6)."""

    return ((i - 1 + j - 1) % 6) + 1


def build_vectors(
    clique_choices: tuple[
        tuple[tuple[int, int, int], int], ...
    ] | None = None,
):
    """Build 36 + 7 + 7 + 7 affine vectors and their four block labels."""

    if clique_choices is None:
        clique_choices = (C1, C1, C1)
    omega0 = [x0(i, j, cyclic_latin(i, j)) for i in range(1, 7) for j in range(1, 7)]
    omega123 = [
        [xi(block, I, epsilon) for I, epsilon in clique]
        for block, clique in zip((1, 2, 3), clique_choices)
    ]
    return omega0 + omega123[0] + omega123[1] + omega123[2], (omega0, *omega123)


def is_A5(v: tuple[F, ...]) -> bool:
    """Membership in A_5 = {integer 6-tuples of coordinate sum zero}."""

    return all(x.denominator == 1 for x in v) and sum(v, F(0)) == 0


def is_A1(v: tuple[F, ...]) -> bool:
    """Membership in A_1 = {integer 2-tuples of coordinate sum zero}."""

    return all(x.denominator == 1 for x in v) and sum(v, F(0)) == 0


def in_lambda_difference(v: tuple[F, ...], beta: tuple[F, ...]) -> bool:
    """Check v-beta in Lambda=A_5^3 A_1^4 exactly."""

    d = sub(v, beta)
    blocks = (d[0:6], d[6:12], d[12:18], d[18:20], d[20:22], d[22:24], d[24:26])
    return all(is_A5(block) for block in blocks[:3]) and all(is_A1(block) for block in blocks[3:])


def rank(matrix: list[list[F]]) -> int:
    """Exact row rank by Fraction Gaussian elimination."""

    a = [row[:] for row in matrix]
    rows = len(a)
    columns = len(a[0]) if rows else 0
    pivot_row = 0
    for column in range(columns):
        pivot = next((r for r in range(pivot_row, rows) if a[r][column]), None)
        if pivot is None:
            continue
        a[pivot_row], a[pivot] = a[pivot], a[pivot_row]
        pivot_value = a[pivot_row][column]
        a[pivot_row] = [entry / pivot_value for entry in a[pivot_row]]
        for r in range(rows):
            if r != pivot_row and a[r][column]:
                factor = a[r][column]
                a[r] = [x - factor * y for x, y in zip(a[r], a[pivot_row])]
        pivot_row += 1
        if pivot_row == rows:
            break
    return pivot_row


def main() -> None:
    # Check the generator relation beta_3 = 3 beta_0 - beta_1 - beta_2 modulo
    # Lambda before checking the 57-vector instances.
    assert in_lambda_difference(BETA3, sub(sub(scale(3, BETA0), BETA1), BETA2))
    for choices in product((C1, C2), repeat=3):
        vectors, blocks = build_vectors(choices)
        verify_mixed(vectors, blocks, choices)


def verify_mixed(
    vectors: list[tuple[F, ...]] | tuple[tuple[F, ...], ...],
    blocks: tuple[list[tuple[F, ...]], ...],
    choices: tuple[tuple[tuple[int, int, int], int], ...],
) -> None:
    """Verification for independently chosen C_1,C_2,C_3."""

    vectors = list(vectors)
    omega0, omega1, omega2, omega3 = blocks
    assert len(vectors) == 57 and len(set(vectors)) == 57
    assert all(len(v) == 26 for v in vectors)
    assert all(in_lambda_difference(v, BETA0) for v in omega0)
    assert all(in_lambda_difference(v, beta) for block, beta in zip((omega1, omega2, omega3), (BETA1, BETA2, BETA3)) for v in block)
    assert tuple(len(block) for block in blocks) == (36, 7, 7, 7)
    assert dot(RHO, RHO) == 2
    assert all(dot(v, v) == 3 and dot(RHO, v) == 1 for v in vectors)
    affine_off_diagonal = [dot(vectors[i], vectors[j]) for i in range(57) for j in range(i + 1, 57)]
    assert set(affine_off_diagonal) <= {F(0), F(1)}
    q = [sub(scale(2, v), RHO) for v in vectors]
    assert all(dot(RHO, w) == 0 and dot(w, w) == 10 for w in q)
    q_off_diagonal = [dot(q[i], q[j]) for i in range(57) for j in range(i + 1, 57)]
    assert set(q_off_diagonal) == {F(-2), F(2)}
    assert len(set(q)) == 57 and not (set(q) & {scale(-1, w) for w in q})
    line_gram = [[dot(q[i], q[j]) / 2 for j in range(57)] for i in range(57)]
    assert all(line_gram[i][i] == 5 for i in range(57))
    assert rank(line_gram) == 18
    for block in blocks[1:]:
        assert all(dot(block[i], block[j]) in (F(0), F(1)) for i in range(7) for j in range(i + 1, 7))
    names = "/".join("c1" if c == C1 else "c2" for c in choices)
    print(f"C=({names}): 57 vectors; affine Gram off-diagonal {{0,1}}; line-Gram rank 18")


if __name__ == "__main__":
    main()
