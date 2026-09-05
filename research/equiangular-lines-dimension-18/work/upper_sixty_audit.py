"""Independently audit the 44 degree-12 candidates with rational Sturm counts.

Run from the repository root:
    UV_CACHE_DIR=/tmp/equiangular-uv-cache uv run --offline python \
        research/equiangular-lines-dimension-18/work/upper_sixty_audit.py

Only the Python standard library is used.  This verifies the saved output,
including root multiplicities; enumeration completeness follows separately
from the normalized-derivative algorithm in upper_sixty_enum.py.  This audit
does not use Sage, algebraic-real arithmetic, or the saved factor strings.
"""

from fractions import Fraction
import json
from pathlib import Path


def strip_leading_zero(polynomial):
    """Descending coefficient order; represent the zero polynomial by [0]."""
    while len(polynomial) > 1 and polynomial[0] == 0:
        polynomial = polynomial[1:]
    return polynomial


def remainder(dividend, divisor):
    dividend = strip_leading_zero(dividend[:])
    divisor = strip_leading_zero(divisor)
    assert divisor != [0]
    while dividend != [0] and len(dividend) >= len(divisor):
        scale = dividend[0] / divisor[0]
        for index, coefficient in enumerate(divisor):
            dividend[index] -= scale * coefficient
        dividend = strip_leading_zero(dividend)
    return dividend


def derivative(polynomial):
    return [
        coefficient * (len(polynomial) - 1 - index)
        for index, coefficient in enumerate(polynomial[:-1])
    ] or [Fraction(0)]


def polynomial_gcd(first, second):
    while second != [0]:
        first, second = second, remainder(first, second)
    return [coefficient / first[0] for coefficient in first]


def sign_variation(signs):
    return sum(first != second for first, second in zip(signs, signs[1:]))


def distinct_real_root_count(polynomial):
    """Sturm's theorem on the whole real line, using exact endpoint signs.

    The Euclidean Sturm sequence also counts distinct roots when the input
    has repeated roots: its common gcd factor multiplies every nonzero term
    by the same endpoint sign and hence does not change sign variations.
    """
    assert len(polynomial) > 1
    sequence = [polynomial, derivative(polynomial)]
    while True:
        next_polynomial = [
            -coefficient
            for coefficient in remainder(sequence[-2], sequence[-1])
        ]
        if next_polynomial == [0]:
            break
        sequence.append(next_polynomial)
    positive_infinity = [1 if term[0] > 0 else -1 for term in sequence]
    negative_infinity = [
        sign * (-1 if (len(term) - 1) % 2 else 1)
        for sign, term in zip(positive_infinity, sequence)
    ]
    return sign_variation(negative_infinity) - sign_variation(positive_infinity)


def real_root_count_with_multiplicity(polynomial):
    """A root of multiplicity m occurs in m successive gcd levels."""
    count = 0
    while len(polynomial) > 1:
        count += distinct_real_root_count(polynomial)
        polynomial = polynomial_gcd(polynomial, derivative(polynomial))
    return count


def main():
    path = Path(__file__).with_name("upper_sixty_polynomial.json")
    result = json.loads(path.read_text())
    assert result["complete"] is True
    coefficients = [tuple(item["coefficient"]) for item in result["polynomial"]]
    assert result["polynomial_count"] == len(coefficients) == len(set(coefficients)) == 44
    for index, coefficient in enumerate(coefficients, 1):
        assert len(coefficient) == 13, (index, "incorrect degree")
        assert all(type(value) is int for value in coefficient), (index, "noninteger coefficient")
        assert coefficient[:3] == (1, -6, 12), (index, "incorrect initial coefficient")
        root_count = real_root_count_with_multiplicity(list(map(Fraction, coefficient)))
        assert root_count == 12, (index, "not totally real", root_count)
    print("PASS: complete JSON; 44 distinct monic integer polynomials; initial coefficients (1, -6, 12).")
    print("PASS: exact rational Sturm/GCD counts give 12 real roots, with multiplicity, for every polynomial.")


if __name__ == "__main__":
    main()
