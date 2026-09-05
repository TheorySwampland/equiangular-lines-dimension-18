"""Exact arithmetic certificate for spectral_factor_bound.md.

Optionally audit the factor-degree restriction on a general-enumeration JSON
artifact. This does not certify real-rootedness or enumeration completeness.
"""

import argparse
from collections import Counter
from fractions import Fraction
import json
from math import factorial
from pathlib import Path


def multiply(left, right):
    """Multiply polynomials represented by descending integer coefficients."""
    result = [0] * (len(left) + len(right) - 1)
    for i, value_left in enumerate(left):
        for j, value_right in enumerate(right):
            result[i + j] += value_left * value_right
    return result


def divide_linear(coefficient, root):
    """Return quotient and remainder on division by t - root."""
    quotient = [coefficient[0]]
    for value in coefficient[1:-1]:
        quotient.append(value + root * quotient[-1])
    return quotient, coefficient[-1] + root * quotient[-1]


def remove_root(coefficient, root):
    coefficient = list(coefficient)
    multiplicity = 0
    while len(coefficient) > 1:
        quotient, remainder = divide_linear(coefficient, root)
        if remainder:
            break
        coefficient = quotient
        multiplicity += 1
    return coefficient, multiplicity


def unique_polynomial():
    coefficient = [2, 1]
    for _ in range(10):
        coefficient = multiply(coefficient, [1, -1])
    for _ in range(6):
        coefficient = multiply(coefficient, [1, 1])
    return coefficient


def verify_certificate():
    exponential_lower = sum(
        (Fraction(10**k, factorial(k)) for k in range(19)), Fraction()
    )
    rational_threshold = Fraction(7**7 * 3**3, 2**10)
    assert exponential_lower == Fraction(1314680481773, 60118443)
    assert rational_threshold == Fraction(22235661, 1024)
    assert exponential_lower - rational_threshold == Fraction(
        9459494939729, 61561285632
    )
    assert exponential_lower > rational_threshold
    assert multiply([2, -1], [4, -7]) == [8, -18, 7]
    logarithm_lower = Fraction(2, 3) + Fraction(2, 81)
    assert logarithm_lower == Fraction(56, 81)
    assert Fraction(5, 4) * logarithm_lower - Fraction(1, 2) == Fraction(59, 162)
    assert Fraction(5, 2) * logarithm_lower - Fraction(3, 4) == Fraction(317, 324)

    quadratic = []
    for b in range(-3, 4):
        if b % 2 == 0 or b * b > 10:
            continue
        c = (b * b - 5) // 4
        coefficient = [2, b, c]
        assert Fraction(b * b, 4) - c == Fraction(5, 4)
        roots_at_unit = []
        for root in (-1, 1):
            quotient, remainder = divide_linear(coefficient, root)
            if not remainder:
                assert multiply(quotient, [1, -root]) == coefficient
                roots_at_unit.append(root)
        assert roots_at_unit
        quadratic.append({"b": b, "c": c, "unit_root": roots_at_unit})
    assert len(quadratic) == 4

    coefficient = unique_polynomial()
    assert len(coefficient) == 18 and coefficient[:3] == [2, -7, -4]
    assert coefficient[-1] == 1
    spectrum = {-5: 41, 9: 6, 10: 1, 11: 1, 13: 10}
    assert sum(spectrum.values()) == 59
    assert sum(value * count for value, count in spectrum.items()) == 0
    assert sum(value * value * count for value, count in spectrum.items()) == 59 * 58
    return {
        "certificate": "passed",
        "arithmetic": "integer and Fraction only",
        "quadratic_case": quadratic,
        "unique_nonzero_constant_polynomial": coefficient,
        "seidel_spectrum": spectrum,
    }


def audit_enumeration(path):
    artifact = json.loads(path.read_text())
    count_by_zero_multiplicity = Counter()
    no_zero_count = 0
    expected = unique_polynomial()
    for entry in artifact["polynomial"]:
        coefficient = entry["coefficient"]
        assert len(coefficient) == 18 and coefficient[:3] == [2, -7, -4]
        remainder, z = remove_root(coefficient, 0)
        remainder, u = remove_root(remainder, 1)
        remainder, v = remove_root(remainder, -1)
        degree = len(remainder) - 1
        assert degree + z + u + v == 17
        assert degree <= (324 * z + 317) // 118, coefficient
        if z == 0:
            assert coefficient == expected, coefficient
            no_zero_count += 1
        count_by_zero_multiplicity[z] += 1
    return {
        "source": str(path),
        "source_declares_complete": artifact.get("complete"),
        "polynomial_checked": sum(count_by_zero_multiplicity.values()),
        "nonzero_constant_polynomial_count": no_zero_count,
        "count_by_zero_multiplicity": dict(sorted(count_by_zero_multiplicity.items())),
        "structural_bound": "passed",
        "scope_limit": "real-rootedness and enumeration completeness not audited",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("enumeration_json", nargs="?", type=Path)
    args = parser.parse_args()
    result = verify_certificate()
    if args.enumeration_json:
        result["enumeration_audit"] = audit_enumeration(args.enumeration_json)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
