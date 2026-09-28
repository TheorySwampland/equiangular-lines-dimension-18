#!/usr/bin/env python3
"""Exact 2-adic checks for a hypothetical 59-line Seidel matrix.

The deductions in this file are unconditional once a 59-by-59 Seidel matrix
with angle 1/5 is assumed.  The optional integer-root enumeration is imported
from ``spectral_59.py`` and is deliberately reported only as a conditional
diagnostic: Seidel eigenvalues need not be integers.
"""

from __future__ import annotations

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from math import comb


N = 59
M = 41
R = 18


def v2(value: int) -> int:
    """Return the 2-adic valuation, with ``v2(0)=infinity`` represented by 10**9."""
    if value == 0:
        return 10**9
    value = abs(value)
    out = 0
    while value % 2 == 0:
        value //= 2
        out += 1
    return out


def poly_mul(left: list[int], right: list[int]) -> list[int]:
    out = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            out[i + j] += a * b
    return out


def poly_from_roots(roots: list[int] | tuple[int, ...]) -> list[int]:
    """Return descending coefficients of ``prod(x-root)``."""
    out = [1]
    for root in roots:
        out = poly_mul(out, [1, -root])
    return out


def substitute_minus_five(coefficients: list[int]) -> list[int]:
    """Return coefficients of ``p(y-5)`` for descending ``p`` coefficients."""
    degree = len(coefficients) - 1
    out = [0] * (degree + 1)
    for index, coefficient in enumerate(coefficients):
        power = degree - index
        for j in range(power + 1):
            out[degree - j] += coefficient * comb(power, j) * (-5) ** (power - j)
    return out


def seidel_mod2_coefficients() -> list[int]:
    """Coefficients of ``x*(x+1)^58`` modulo 2, in descending order."""
    # S is congruent to J+I over F_2.  For odd N, J is idempotent, with
    # characteristic polynomial x(x+1)^(N-1); adding I swaps the two factors.
    return [comb(58, k) % 2 for k in range(59)] + [0]


def residual_mod2_coefficients() -> list[int]:
    """Coefficients of phi modulo 2 after removing (x+5)^41."""
    # In F_2, (x+5)^41=(x+1)^41 and x(x+1)^58/(x+1)^41=x(x+1)^17.
    return [1, 1] + [0] * 14 + [1, 1, 0]


def check_coefficient_pattern() -> None:
    full = seidel_mod2_coefficients()
    assert len(full) == 60 and full[0] == 1 and full[1] == 0 and full[-1] == 0
    residual = residual_mod2_coefficients()
    assert len(residual) == 19
    assert residual == [comb(17, k) % 2 for k in range(18)] + [0]


def check_h_shift_pattern() -> list[int]:
    """Return the mod-2 coefficients of the degree-18 nonzero H factor."""
    # phi(x) = x(x+1)^17; put x=y-5=y+1 in F_2.
    # Hence psi(y)=phi(y-5)=y^17(y+1)=y^18+y^17.
    coefficients = [1, 1] + [0] * 17
    assert len(coefficients) == 19
    return coefficients


def check_integer_root_diagnostic() -> tuple[int, int]:
    """Count integer-root moment multisets before/after the 2-adic filter.

    This function intentionally does not claim that integral roots are
    necessary.  It is a small reproducibility check for the stronger,
    conditional integer-spectrum experiment already documented in
    ``work/spectral-59.md``.
    """
    path = Path(__file__).with_name("spectral_59.py")
    spec = spec_from_file_location("spectral_59", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    spectra = module.integer_multisets_full_rank()
    retained = 0
    for roots in spectra:
        # The conditional integer roots are the residual Seidel roots.  The
        # nonzero H roots are roots+5, so the coefficients below are psi.
        coefficients = poly_from_roots(tuple(root + 5 for root in roots))
        if all(v2(c) >= k - 1 for k, c in enumerate(coefficients) if k):
            retained += 1
    return len(spectra), retained


def main() -> None:
    check_coefficient_pattern()
    psi_mod2 = check_h_shift_pattern()
    total, retained = check_integer_root_diagnostic()
    print("Assuming a 59-line Seidel matrix with angle 1/5:")
    print("  chi_S mod 2 = x*(x+1)^58")
    print("  phi mod 2   = x*(x+1)^17 = x^18+x^17+x^2+x")
    print("  psi mod 2   = y^17*(y+1) = y^18+y^17")
    print("  every coefficient c_k of psi satisfies v2(c_k) >= k-1 (1 <= k <= 18)")
    print(f"Conditional integer-root multisets: {total}; 2-adically retained: {retained}")


if __name__ == "__main__":
    main()
