#!/usr/bin/env python3
"""Exact verification of the 57-line construction in arXiv:2606.10421v1.

The paper's affine vectors live in R^26 = (R^6)^3 direct sum (R^2)^4.
This script uses Fraction arithmetic only.  It builds the cyclic Latin square
of order six and one of the two Pasch 7-cliques from Proposition 5.1, then
checks all defining inner products, the induced Gram/Seidel spectra, and ranks.

No external package is required (Python >=3.9).
"""

from fractions import Fraction as Q
from itertools import combinations


Z6 = (Q(0),) * 6
Z2 = (Q(0),) * 2
A1 = (Q(1, 2), Q(-1, 2))


def cat(*blocks):
    out = ()
    for block in blocks:
        out += tuple(block)
    return out


def alpha5(i):
    # alpha_5^(i): -5/6 in slot i and 1/6 elsewhere (slots are 1-based).
    return tuple(Q(-5, 6) if k == i else Q(1, 6) for k in range(1, 7))


def alpha_I(I):
    I = set(I)
    return tuple(Q(-1, 2) if k in I else Q(1, 2) for k in range(1, 7))


RHO = cat(Z6, Z6, Z6, Z2, Z2, Z2, (Q(1), Q(-1)))


def x0(i, j, k):
    return cat(alpha5(i), alpha5(j), alpha5(k), Z2, Z2, Z2, A1)


def xi(which, I, e1, e2):
    """x^(which) from Lemma 3.2, with e1,e2 in {+1,-1}."""
    a = tuple(e1 * z for z in A1)
    b = tuple(e2 * z for z in A1)
    if which == 1:
        return cat(alpha_I(I), Z6, Z6, Z2, a, b, A1)
    if which == 2:
        return cat(Z6, alpha_I(I), Z6, b, Z2, a, A1)
    if which == 3:
        return cat(Z6, Z6, alpha_I(I), a, b, Z2, A1)
    raise ValueError(which)


def dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def cyclic_latin6():
    return [[(i + j) % 6 + 1 for j in range(6)] for i in range(6)]


# Four Pasch blocks, followed by one of the two 3-vertex extensions in (5.3).
# The resulting seven (I,epsilon) pairs form a clique in K.
C1 = [
    ({1, 3, 5}, -1), ({1, 4, 6}, -1),
    ({2, 3, 6}, -1), ({2, 4, 5}, -1),
    ({1, 2, 3}, +1), ({3, 4, 5}, +1), ({1, 5, 6}, +1),
]


def build(c1=C1, c2=C1, c3=C1):
    S = cyclic_latin6()
    vectors = []
    labels = []
    for i in range(1, 7):
        for j in range(1, 7):
            vectors.append(x0(i, j, S[i - 1][j - 1]))
            labels.append((0, i, j, S[i - 1][j - 1]))
    for which, clique in enumerate((c1, c2, c3), 1):
        for I, eps in clique:
            vectors.append(xi(which, I, eps, +1))
            labels.append((which, tuple(sorted(I)), eps))
    assert len(vectors) == 57
    return vectors, labels


def rref_rank(rows):
    """Exact row rank over Q."""
    a = [list(row) for row in rows]
    m = len(a)
    n = len(a[0]) if m else 0
    rank = 0
    for col in range(n):
        pivot = next((r for r in range(rank, m) if a[r][col]), None)
        if pivot is None:
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        q = a[rank][col]
        a[rank] = [z / q for z in a[rank]]
        for r in range(m):
            if r != rank and a[r][col]:
                q = a[r][col]
                a[r] = [z - q * y for z, y in zip(a[r], a[rank])]
        rank += 1
        if rank == m:
            break
    return rank


def characteristic_coeffs(M):
    """Return coefficients of det(xI-M), high degree first.

    Faddeev--LeVerrier avoids enumerating principal minors (there are
    2^26 of those for the matrix used here) while remaining exact over Q.
    If ``p(x)=x^n+c_1x^(n-1)+...+c_n``, then
    ``c_k=-tr(M B_(k-1))/k`` and ``B_k=M B_(k-1)+c_k I``.
    """
    n = len(M)
    A = [list(row) for row in M]
    B = [[Q(int(i == j)) for j in range(n)] for i in range(n)]
    coeff = [Q(1)]
    for k in range(1, n + 1):
        AB = [[sum(A[i][t] * B[t][j] for t in range(n))
               for j in range(n)] for i in range(n)]
        ck = -sum(AB[i][i] for i in range(n)) / k
        coeff.append(ck)
        for i in range(n):
            AB[i][i] += ck
        B = AB
    return coeff


def factor_from_roots(roots):
    p = [Q(1)]
    for root, mult in roots:
        for _ in range(mult):
            q = [Q(0)] * (len(p) + 1)
            for i, c in enumerate(p):
                q[i] += c
                q[i + 1] -= c * root
            p = q
    return p


def main():
    vectors, labels = build()
    assert all(dot(u, u) == 3 for u in vectors)
    assert all(dot(u, RHO) == 1 for u in vectors)
    pair_products = [dot(u, v) for u, v in combinations(vectors, 2)]
    assert set(pair_products) <= {Q(0), Q(1)}
    assert len(pair_products) == 57 * 56 // 2

    # tilde(u)=(2u-rho)/sqrt(2); use W=2u-rho, whose Gram is twice the
    # tilde Gram.
    W = [tuple(2 * a - b for a, b in zip(u, RHO)) for u in vectors]
    assert all(dot(w, RHO) == 0 for w in W)
    # The Seidel matrix is (tilde Gram)-5I on the line-index side.
    # The nonzero spectrum is obtained from the 26x26 coordinate matrix W W^T / 2.
    coord = [[sum(W[t][i] * W[t][j] for t in range(len(W))) / 2
              for j in range(26)] for i in range(26)]
    small = [[coord[i][j] - (5 if i == j else 0) for j in range(26)]
             for i in range(26)]
    coeff = characteristic_coeffs(small)
    # Expected factor from Corollary 6.2 for this all-C1 choice.
    # Multiply the three linear factors by x^2 - 19x + 72.
    q = [Q(1)]
    for root, mult in [(Q(-5), 8), (Q(13), 8), (Q(9), 8)]:
        for _ in range(mult):
            nq = [Q(0)] * (len(q) + 1)
            for i, c in enumerate(q):
                nq[i] += c
                nq[i + 1] -= c * root
            q = nq
    nq = [Q(0)] * (len(q) + 2)
    for i, c in enumerate(q):
        nq[i] += c
        nq[i + 1] -= 19 * c
        nq[i + 2] += 72 * c
    assert coeff == nq

    # Rank checks: lines span R^18 after projection to rho^perp; affine vectors
    # (and the switching root) span a 19-dimensional subspace of R^26.
    assert rref_rank(vectors) == 19
    assert rref_rank(vectors + [RHO]) == 19
    assert rref_rank(W) == 18

    print("PASS: 57 vectors; norms={3}; (u,rho)={1}; pair products={0,1}")
    print("PASS: rank(span(u))=19, rank(span(2u-rho))=18")
    print("PASS: Seidel nonzero-coordinate characteristic polynomial =")
    print("      (x+5)^8 (x-13)^8 (x-9)^8 (x^2-19x+72)")
    print("PASS: all 57 induced lines lie in R^18 and have angle arccos(1/5)")


if __name__ == "__main__":
    main()
