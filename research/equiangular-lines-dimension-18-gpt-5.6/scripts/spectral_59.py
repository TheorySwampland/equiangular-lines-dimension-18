#!/usr/bin/env python3
"""Elementary exact spectral filters for a hypothetical 59-line set in R^18.

This is deliberately a *necessary-condition* checker, not a nonexistence
proof.  It uses only the definitions and statements recorded in the locked
input source ``arxiv-2206.04267v2/source/arXivJV.tex``.  For n=59>d=18,
Neumann's observation in that source restricts the common angle to 1/a with
odd a (provided n>2d).  The relative bound then leaves a=3 or 5; the source's
Lemmens--Seidel value N_{1/3}(18)=34 excludes a=3, so a putative 59-set has
angle 1/5.

For alpha=1/5 and Seidel matrix S, G=I+S/5 is positive semidefinite of rank
at most 18.  If m is the multiplicity of -5 in S, the remaining r=59-m
eigenvalues mu_i satisfy exact trace and trace-square equations.  The script
checks the basic Cauchy moment obstruction for every m and enumerates integer
multisets for the full-rank case m=41.  Integrality of the residual spectrum
is *not* implied in general; that enumeration is therefore explicitly marked
as conditional.
"""

from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
from math import isqrt


N = 59
D = 18
TR_S2 = N * (N - 1)  # diagonal-zero +/-1 Seidel matrix


def residual_moments(a: int, m: int) -> tuple[int, int, int]:
    """Return (r, sum(mu), sum(mu^2)) after removing m copies of -a."""
    r = N - m
    return r, a * m, TR_S2 - a * a * m


def cauchy_surplus(a: int, m: int) -> Fraction:
    """sum(mu_i^2) - sum(mu_i)^2/r (or zero for r=0)."""
    r, s1, s2 = residual_moments(a, m)
    if r == 0:
        return Fraction(s2) if s1 == 0 else Fraction(-1)
    return Fraction(r * s2 - s1 * s1, r)


def gram_cauchy_gap(a: int) -> int:
    """Integer numerator of the Gram Cauchy gap for rank 18.

    For G=I+S/a, tr(G)=N and tr(G^2)=N+TR_S2/a^2.  Multiplying
    ``D*tr(G^2)-tr(G)^2`` by ``a^2`` gives this integer.
    """
    return D * (a * a * N + TR_S2) - a * a * N * N


def basic_filter() -> list[dict[str, object]]:
    """Return all (a,m) surviving the real-moment Cauchy test."""
    rows = []
    # PSD rank <= D forces m >= N-D.  We retain all larger m values so the
    # moment test itself can display the rank-deficient cases.
    for a in range(1, 60, 2):
        for m in range(N - D, N + 1):
            r, s1, s2 = residual_moments(a, m)
            if s2 < 0:
                continue
            if r == 0:
                ok = s1 == 0 and s2 == 0
            else:
                ok = r * s2 >= s1 * s1
            if ok:
                rows.append({"a": a, "minus_a_mult": m, "residual_dim": r,
                             "sum": s1, "sum_sq": s2,
                             "cauchy_surplus": cauchy_surplus(a, m)})
    return rows


def integer_multisets_full_rank(a: int = 5, m: int = 41) -> list[tuple[int, ...]]:
    """Enumerate residual *integer* spectra (conditional diagnostic).

    The residual roots are constrained to integers >=1.  This is stronger than
    what follows from a real Seidel matrix and is only useful as a transparent
    finite diagnostic.  A root bound 69 follows from sum-of-squares=2397.
    """
    r, s1, s2 = residual_moments(a, m)
    if not (r and s1 >= 0 and s2 >= 0):
        return []
    vmax = isqrt(s2)

    @lru_cache(maxsize=None)
    def count(v: int, left: int, sm: int, sq: int) -> int:
        if left == 0:
            return int(sm == 0 and sq == 0)
        if v > vmax or sm < left * v or sq < left * v * v:
            return 0
        # Cauchy lower bound for the remaining squares.
        if sm * sm > left * sq:
            return 0
        ans = 0
        for c in range(min(left, sm // v) + 1):
            ns, nq, nl = sm - c * v, sq - c * v * v, left - c
            if nl == 0:
                ans += int(ns == 0 and nq == 0)
            elif ns >= nl * (v + 1) and ns * ns <= nl * nq:
                ans += count(v + 1, nl, ns, nq)
        return ans

    out: list[tuple[int, ...]] = []

    def recover(v: int, left: int, sm: int, sq: int, acc: tuple[int, ...]) -> None:
        if left == 0:
            if sm == 0 and sq == 0:
                out.append(acc)
            return
        if v > vmax or sm < left * v or sq < left * v * v:
            return
        if sm * sm > left * sq:
            return
        for c in range(min(left, sm // v) + 1):
            ns, nq, nl = sm - c * v, sq - c * v * v, left - c
            nxt = acc + (v,) * c
            if nl == 0:
                if ns == 0 and nq == 0:
                    out.append(nxt)
            elif ns >= nl * (v + 1) and ns * ns <= nl * nq and count(v + 1, nl, ns, nq):
                recover(v + 1, nl, ns, nq, nxt)

    recover(1, r, s1, s2, ())
    return out


def main() -> None:
    print(f"N={N}, d={D}, tr(S^2)={TR_S2}")
    rows = basic_filter()
    print("Cauchy-surviving (odd a, m>=N-d):")
    for row in rows:
        print(" ", row)
    print("\nThe source's fixed-angle result removes a=3; a=5 is the only relevant case.")
    r, s1, s2 = residual_moments(5, 41)
    print(f"a=5,m=41: residual r={r}, sum={s1}, sum_sq={s2}, "
          f"surplus={cauchy_surplus(5,41)}")
    print(f"Gram Cauchy gap numerator (a=5): {gram_cauchy_gap(5)} "
          f"(actual gap={Fraction(gram_cauchy_gap(5), 18 * 25)})")
    sols = integer_multisets_full_rank()
    print(f"Conditional integer residual spectra: {len(sols)}")
    print("first five:")
    for x in sols[:5]:
        print(" ", x)


if __name__ == "__main__":
    main()
