"""Independent exact checks of an emitted general-polynomial artifact.

Real-rootedness is checked by rational Sturm sequences, not AA root isolation.
This validates emitted polynomials and the finite factor-case cover. It cannot
turn a partial derivative enumeration into a complete one.
"""

import argparse
from collections import Counter
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import time

from sage.all import QQ, PolynomialRing


def gf2_product(left, right):
    answer = 0
    while right:
        if right & 1:
            answer ^= left
        left <<= 1
        right >>= 1
    return answer


def independent_cases():
    cases = []
    odd_power_mask = sum(1 << power for power in range(1, 18, 2))
    for zero in range(17):
        for degree in range(1, 18 - zero):
            if 118 * degree > 324 * zero + 317:
                continue
            unit = 17 - zero - degree
            multiplier = 1 << zero
            for _ in range(unit):
                multiplier = gf2_product(multiplier, 3)
            for plus in range(unit + 1):
                minus = unit - plus
                trace = F(7, 2) - plus + minus
                square = F(65, 4) - unit
                if degree * square < trace * trace:
                    continue
                if degree == 1:
                    if trace * trace != square:
                        continue
                    prefix = [2, int(-2 * trace)]
                else:
                    prefix = [2, int(-2 * trace), int(trace * trace - square)]
                expected_prefix = 0
                for value in prefix:
                    expected_prefix = expected_prefix * 2 + value % 2
                compatible = False
                # Directly multiply every possible residue R; do not use the
                # enumerator's parametrization by square roots modulo 2.
                for lower_bits in range(1 << (degree - 1)):
                    residue = (1 << (degree - 1)) + lower_bits
                    if residue >> (degree - len(prefix) + 1) != expected_prefix:
                        continue
                    if gf2_product(multiplier, residue) & odd_power_mask == 0:
                        compatible = True
                        break
                if compatible:
                    cases.append({
                        "zero": zero, "plus_one": plus, "minus_one": minus,
                        "degree": degree, "prefix": prefix,
                    })
    return sorted(cases, key=lambda item: (
        item["degree"], item["zero"], item["plus_one"], item["minus_one"]
    ))


def variation(signs):
    return sum(first != second for first, second in zip(signs, signs[1:]))


def assert_all_real(polynomial):
    squarefree = polynomial // polynomial.gcd(polynomial.derivative())
    chain = [squarefree, squarefree.derivative()]
    while chain[-1]:
        remainder = -(chain[-2] % chain[-1])
        if not remainder:
            break
        chain.append(remainder)
    positive_signs = [1 if item.leading_coefficient() > 0 else -1 for item in chain]
    negative_signs = [
        sign * (-1) ** item.degree() for sign, item in zip(positive_signs, chain)
    ]
    assert variation(negative_signs) - variation(positive_signs) == squarefree.degree()


def strong_congruence(polynomial):
    """Independent polynomial-arithmetic version of the strengthened filter."""
    t = polynomial.parent().gen()
    root = sum((int(polynomial[2 * index]) % 2) * t**index for index in range(9))
    difference = polynomial - root**2
    if any(int(difference[index]) % (4 if index % 2 == 0 else 2) for index in range(18)):
        return False
    parent = (t + 2) ** 41 * (t - 6) * polynomial(t - 6)
    coefficient = [int(parent[59 - index]) for index in range(8)]
    assert coefficient[:3] == [2, -59, 0]
    assert coefficient[4] % 2 == 0
    return (
        coefficient[5] % 2 == (coefficient[3] // 2) % 2
        and coefficient[7] % 2 == (
            coefficient[4] // 2 + int(coefficient[3] % 4 == 2)
        ) % 2
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("artifact", type=Path)
    parser.add_argument("--compare", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    raw = args.artifact.read_bytes()
    artifact = json.loads(raw)
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    strengthened = "Euler coefficient" in artifact["scope"]
    if "case" in artifact:
        assert artifact["case"] == independent_cases()
        assert len(artifact["case"]) == 377
    seen = set()
    by_residual_degree = Counter()
    by_zero_multiplicity = Counter()
    started = time.monotonic()
    for index, entry in enumerate(artifact["polynomial"], 1):
        coefficient = entry["coefficient"]
        assert all(type(value) is int for value in coefficient)
        assert len(coefficient) == 18 and coefficient[:3] == [2, -7, -4]
        assert all(coefficient[item] % 2 == 0 for item in range(0, 18, 2))
        full = ring(list(reversed(coefficient)))
        if strengthened:
            assert strong_congruence(full)
        remainder = full
        multiplicity = []
        for root in (0, 1, -1):
            count = 0
            while remainder(root) == 0:
                remainder //= t - root
                count += 1
            multiplicity.append(count)
        zero, plus, minus = multiplicity
        degree = remainder.degree()
        assert degree + zero + plus + minus == 17
        assert degree <= (324 * zero + 317) // 118
        assert degree <= 13
        if "residual_coefficient" in entry:
            assert remainder == ring(list(reversed(entry["residual_coefficient"])))
            assert [zero, plus, minus] == [
                entry["zero_multiplicity"], entry["plus_one_multiplicity"], entry["minus_one_multiplicity"]
            ]
        assert_all_real(remainder)
        key = tuple(coefficient)
        assert key not in seen
        seen.add(key)
        by_residual_degree[int(degree)] += 1
        by_zero_multiplicity[zero] += 1
        if index % 5000 == 0:
            print("Exactly validated:", index, "polynomials", flush=True)
    assert len(seen) == artifact["polynomial_count"]
    if artifact["complete"]:
        assert not artifact.get("frontier")
    compared = None
    if args.compare:
        other = json.loads(args.compare.read_text())
        other_set = {
            tuple(entry["coefficient"]) for entry in other["polynomial"]
            if not strengthened or strong_congruence(ring(list(reversed(entry["coefficient"]))))
        }
        if artifact["complete"]:
            assert other_set <= seen
        compared = {"other_count": len(other_set), "overlap_count": len(seen & other_set)}
    integer_source = Path(__file__).with_name("upper_integer_spectrum.json")
    integral = json.loads(integer_source.read_text())
    integral_polynomials = set()
    for item in integral["candidate"]:
        expected = ring(2)
        removed_eleven = False
        for root_text, multiplicity in item["spectrum"].items():
            root = int(root_text)
            if root == -5:
                assert multiplicity == 41
                continue
            shifted = QQ(root - 11) / 2
            if root == 11:
                multiplicity -= 1
                removed_eleven = True
            expected *= (t - shifted) ** multiplicity
        assert removed_eleven
        if not strengthened or strong_congruence(expected):
            integral_polynomials.add(tuple(int(value) for value in reversed(expected.list())))
    if not strengthened:
        assert len(integral_polynomials) == 28
    if artifact["complete"]:
        assert integral_polynomials <= seen
    report = {
        "artifact": args.artifact.name,
        "artifact_sha256": hashlib.sha256(raw).hexdigest(),
        "artifact_declares_complete": artifact["complete"],
        "emitted_polynomial_checked": len(seen),
        "all_real_root_check": "exact QQ Sturm variation at both infinities, after removing repeated factors",
        "finite_factor_case_check": "independent enumeration and direct GF(2) multiplication",
        "case_count": 377 if "case" in artifact else None,
        "integer_spectrum_overlap": len(seen & integral_polynomials),
        "integer_spectrum_expected_in_current_scope": len(integral_polynomials),
        "independent_partial_overlap": compared,
        "count_by_residual_degree": dict(sorted(by_residual_degree.items())),
        "count_by_zero_multiplicity": dict(sorted(by_zero_multiplicity.items())),
        "elapsed_seconds": time.monotonic() - started,
        "scope_limit": (
            "Output validity and factor-case coverage checked; enumeration completeness also relies "
            "on the independently audited traversal and its final empty frontier"
            if artifact["complete"] else
            "Output validity and factor-case coverage checked; partial input remains partial"
        ),
    }
    if args.output:
        args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
