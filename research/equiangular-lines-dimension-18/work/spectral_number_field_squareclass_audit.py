"""Independent certificate audit of only the frozen number-field examples.

Standard-library rational polynomial arithmetic checks every square witness,
unramified residue obstruction, class membership and exact real sign. No Sage,
producer import, number-field factorization, LP or new prime search is used.
"""

import time

STARTED_CPU = time.process_time()

import signal

CPU_LIMIT = 2.0


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired


OLD_HANDLER = signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(CPU_LIMIT - (time.process_time() - STARTED_CPU), 0.001))

from fractions import Fraction
import hashlib
import json
from math import comb, gcd, isqrt, lcm
from pathlib import Path


def trim(poly):
    result = list(poly)
    while result and result[-1] == 0:
        result.pop()
    return result


def add(a, b):
    return trim([(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)
                 for i in range(max(len(a), len(b)))])


def scale(poly, value):
    return trim([value * coefficient for coefficient in poly])


def multiply(a, b):
    if not a or not b:
        return []
    result = [0] * (len(a) + len(b) - 1)
    for i, left in enumerate(a):
        for j, right in enumerate(b):
            result[i + j] += left * right
    return trim(result)


def divide(a, b):
    assert b
    remainder = trim([Fraction(value) for value in a])
    quotient = [Fraction(0)] * max(0, len(a) - len(b) + 1)
    while remainder and len(remainder) >= len(b):
        shift = len(remainder) - len(b)
        value = remainder[-1] / b[-1]
        quotient[shift] += value
        for j, coefficient in enumerate(b):
            remainder[shift + j] -= value * coefficient
        remainder = trim(remainder)
    return trim(quotient), remainder


def mod(poly, q):
    return divide(poly, q)[1]


def inverse(poly, q):
    previous, current = q, poly
    old_coefficient, coefficient = [], [Fraction(1)]
    while current:
        quotient, remainder = divide(previous, current)
        previous, current = current, remainder
        old_coefficient, coefficient = coefficient, add(
            old_coefficient, scale(multiply(quotient, coefficient), -1))
    assert len(previous) == 1 and previous[0]
    result = mod(scale(old_coefficient, 1 / previous[0]), q)
    assert mod(multiply(poly, result), q) == [1]
    return result


def derivative(poly):
    return trim([i * poly[i] for i in range(1, len(poly))])


def evaluate(poly, point):
    result = 0
    for coefficient in reversed(poly):
        result = result * point + coefficient
    return result


def from_vector(vector, degree):
    assert len(vector) == degree
    assert all(type(n) is int and type(d) is int and d > 0 and gcd(n, d) == 1
               for n, d in vector)
    return trim([Fraction(n, d) for n, d in vector])


def original_polynomial(descending, degree):
    assert len(descending) == degree + 1 and descending[0] == 1
    result = [0] * (degree + 1)
    for j, coefficient in enumerate(reversed(descending)):
        assert type(coefficient) is int
        for k in range(j + 1):
            result[k] += coefficient * 2 ** (degree - j) * comb(j, k) * (-11) ** (j - k)
    assert result[-1] == 1
    return result


def same_rational_class(a, b):
    assert a > 0 and b > 0
    common = gcd(a, b)
    return isqrt(a // common) ** 2 == a // common and isqrt(b // common) ** 2 == b // common


def prime(p):
    return type(p) is int and p >= 3 and p % 2 and all(p % d for d in range(3, isqrt(p) + 1, 2))


def sturm_sequence(poly):
    sequence = [poly, derivative(poly)]
    while sequence[-1]:
        remainder = mod(sequence[-2], sequence[-1])
        if not remainder:
            break
        sequence.append(scale(remainder, -1))
    assert len(sequence[-1]) == 1
    return sequence


def variations(sequence, point):
    signs = [(value > 0) - (value < 0) for value in (evaluate(poly, point) for poly in sequence) if value]
    return sum(a != b for a, b in zip(signs, signs[1:]))


def root_count(sequence, left, right):
    return variations(sequence, left) - variations(sequence, right)


def interval_evaluate(poly, left, right):
    low = high = Fraction(0)
    for coefficient in reversed(poly):
        product = [low * left, low * right, high * left, high * right]
        low, high = min(product) + coefficient, max(product) + coefficient
    return low, high


def real_sign_audit(q, values, minimal_derivative, allowed, supplied):
    sequence = sturm_sequence(q)
    bound = 1 + max(abs(coefficient) for coefficient in q[:-1])
    pending = [(Fraction(-bound), Fraction(bound))]
    assert root_count(sequence, *pending[0]) == 3
    intervals = []
    while pending:
        left, right = pending.pop()
        count = root_count(sequence, left, right)
        if count == 1:
            intervals.append((left, right))
        elif count:
            middle = (left + right) / 2
            assert evaluate(q, middle) != 0
            pending.extend([(left, middle), (middle, right)])
    intervals.sort()
    signs = {index: [] for index in allowed}
    certificates = []
    polynomials = [minimal_derivative] + [values[index] for index in allowed]
    for left, right in intervals:
        for steps in range(100):
            enclosures = [interval_evaluate(poly, left, right) for poly in polynomials]
            if all(low > 0 or high < 0 for low, high in enclosures):
                break
            middle = (left + right) / 2
            assert evaluate(q, middle) != 0
            if root_count(sequence, left, middle):
                right = middle
            else:
                left = middle
        else:
            raise AssertionError("Exact sign interval did not separate")
        assert root_count(sequence, left, right) == 1
        denominator_sign = 1 if enclosures[0][0] > 0 else -1
        for index, enclosure in zip(allowed, enclosures[1:]):
            signs[index].append((1 if enclosure[0] > 0 else -1) * denominator_sign)
        certificates.append({"left": [left.numerator, left.denominator],
                             "right": [right.numerator, right.denominator],
                             "root_count": 1, "sign_refinement_steps": steps})
    actual = [{"deletion_index": index, "projection_sign_at_increasing_real_roots": signs[index]}
              for index in allowed]
    assert actual == supplied and all(row == [1, 1, 1] for row in signs.values())
    return certificates


def run(result):
    work = Path(__file__).parent
    expected = {
        "spectral_number_field_squareclass_profile.py": "4bc755dcc0864d315e8c801c8fa7fc90a3d894f8d2f0e3edcb226cd7996a7700",
        "spectral_number_field_squareclass_profile.json": "aefe07d53a25bc15dfda2e36816ee570f92a5dbb9e2517df7cf930b262629060",
    }
    raw = {}

    def verify(name, digest):
        data = (work / name).read_bytes()
        assert hashlib.sha256(data).hexdigest() == digest, name
        if name in result["verified_input_sha256"]:
            assert result["verified_input_sha256"][name] == digest
        result["verified_input_sha256"][name] = digest
        return data

    for name, digest in expected.items():
        raw[name] = verify(name, digest)
    profile = json.loads(raw["spectral_number_field_squareclass_profile.json"])
    assert profile["complete"] and profile["active_source_id"] is None
    assert profile["producer_sha256"] == expected["spectral_number_field_squareclass_profile.py"]
    for flag in ("numerical_square_root_used", "linear_programs_run", "count_feasibility_tested", "parent_exclusions_decided"):
        assert profile[flag] is False
    for name, digest in profile["input_sha256"].items():
        raw[name] = verify(name, digest)
    old = json.loads(raw["spectral_resultant_squareclass_profile.json"])
    old_audit = json.loads(raw["spectral_resultant_squareclass_profile_audit.json"])
    assert old["factor_profile_complete"] and old_audit["audit_complete"]
    assert old_audit["illustrative_example_audit_complete"]
    for key in ("artifact_sha256", "input_sha256", "independent_helper_sha256"):
        for name, digest in old_audit[key].items():
            verify(name, digest)
    assert [row["source_id"] for row in old["illustrative_example"]] == [41, 61, 60]
    assert [row["source_id"] for row in profile["example"]] == [41, 61, 60]
    metadata = {row["source_id"]: row for row in old["candidate"]}
    expected_sizes = {41: [[10], [1]], 61: [[6, 1], [5, 1], [1], [1]], 60: [[6], [1, 1]]}
    for example, original in zip(profile["example"], old["illustrative_example"]):
        source_id = example["source_id"]
        result["active_source_id"] = source_id
        meta = metadata[source_id]
        assert example["complete"] and original["complete"]
        assert meta["high_degree_only"] and meta["simple_factor_degree"] == [3]
        for key in ("source_id", "deletion_deck_size", "ordinary_record_file", "ordinary_record_sha256"):
            assert example[key] == original[key]
        record = json.loads(raw[example["ordinary_record_file"]])
        assert record["complete"] and len(record["deck"]) == example["deletion_deck_size"]
        degree = meta["distinct_eigenvalue_count"] - 1
        full_h = [original_polynomial(poly, degree) for poly in record["deck"]]
        q = [Fraction(value) for value in reversed(example["factor_polynomial_descending"])]
        assert len(q) == 4 and q[-1] == 1 and q[0]
        constant = abs(int(q[0]))
        for divisor in range(1, isqrt(constant) + 1):
            if constant % divisor == 0:
                assert all(evaluate(q, candidate) != 0
                           for candidate in (divisor, -divisor, constant // divisor, -constant // divisor))
        d, c, b, _ = q
        discriminant = b * b * c * c - 4 * c ** 3 - 4 * b ** 3 * d - 27 * d * d + 18 * b * c * d
        assert discriminant == example["factor_discriminant"] > 0
        minimal = [Fraction(value) for value in reversed(meta["minimal_polynomial_descending"])]
        assert len(minimal) == degree + 2 and not mod(minimal, q)
        minimal_derivative = mod(derivative(minimal), q)
        assert minimal_derivative
        assert len(original["factor_profile"]) == 1
        part = original["factor_profile"][0]
        factor = part["factor"]
        assert factor in meta["factor"] and factor["simple"] and factor["multiplicity"] == 1
        assert factor["polynomial_descending"] == example["factor_polynomial_descending"]
        values = [mod(poly, q) for poly in full_h]
        zero = [index for index, value in enumerate(values) if not value]
        assert zero == part["zero_deletion_index"] == example["zero_deletion_index"] == []
        norms = [row["resultant"] for row in part["diagonal"]]
        assert len(norms) == len(values)
        assert all(bool(value) == bool(norm) for value, norm in zip(values, norms))
        norm_groups = []
        fixed_norm = factor["derivative_resultant"]
        for index, (norm, row) in enumerate(zip(norms, part["diagonal"])):
            assert row["deletion_index"] == index
            residual, steps = abs(norm), 0
            while (common := gcd(residual, abs(fixed_norm))) > 1:
                residual //= common
                steps += 1
            sign_ok = norm * fixed_norm > 0
            compatible = isqrt(residual) ** 2 == residual
            assert row["sign_matches_derivative_resultant"] == sign_ok
            assert row["square_class_divides_derivative_norm"] == compatible
            assert row["coprime_residual"] == residual and row["gcd_removal_step_count"] == steps
            group_index = None
            if sign_ok and compatible:
                group_index = next((j for j, group in enumerate(norm_groups)
                                    if same_rational_class(abs(norm), group["representative_absolute_resultant"])), None)
                if group_index is None:
                    group_index = len(norm_groups)
                    norm_groups.append({"representative_absolute_resultant": abs(norm),
                                        "positive_deletion_index": [], "allowed_deletion_index_with_zero": []})
                norm_groups[group_index]["positive_deletion_index"].append(index)
                norm_groups[group_index]["allowed_deletion_index_with_zero"].append(index)
            assert row["compatible_group_index"] == group_index
        assert norm_groups == part["compatible_class"]
        assert all(not same_rational_class(left["representative_absolute_resultant"], right["representative_absolute_resultant"])
                   for j, left in enumerate(norm_groups) for right in norm_groups[j + 1:])
        allowed = sorted(index for group in norm_groups for index in group["positive_deletion_index"])
        assert len(allowed) == len(set(allowed)) == example["locally_allowed_deletion_count"]
        sign_intervals = real_sign_audit(q, values, minimal_derivative, allowed, example["exact_real_projection_sign"])
        cursor = positive_count = negative_count = 0
        negative_certificates = []
        inverse_cache = {}
        rebuilt = []
        for norm_index, norm_group in enumerate(norm_groups):
            classes = []
            for index in norm_group["positive_deletion_index"]:
                chosen = None
                for class_index, group in enumerate(classes):
                    representative = group["representative_deletion_index"]
                    comparison = example["comparison"][cursor]
                    cursor += 1
                    assert (comparison["norm_class_index"], comparison["deletion_index"],
                            comparison["representative_deletion_index"]) == (norm_index, index, representative)
                    ratio = from_vector(comparison["ratio_ascending_rational_coefficient"], 3)
                    assert ratio and values[representative]
                    if representative not in inverse_cache:
                        inverse_cache[representative] = inverse(values[representative], q)
                    assert ratio == mod(multiply(values[index], inverse_cache[representative]), q)
                    assert mod(multiply(ratio, values[representative]), q) == values[index]
                    square = comparison["is_square_in_number_field"]
                    assert type(square) is bool
                    if square:
                        beta = from_vector(comparison["square_root_ascending_rational_coefficient"], 3)
                        assert mod(multiply(beta, beta), q) == ratio
                        assert not mod(add(values[index], scale(multiply(values[representative], multiply(beta, beta)), -1)), q)
                        assert comparison["quadratic_factor_degree_and_multiplicity"] == [[1, 1], [1, 1]]
                        positive_count += 1
                        chosen = class_index
                        break
                    certificate = comparison["odd_prime_nonsquare_certificate"]
                    assert certificate is not None
                    p, point = certificate["prime"], certificate["root"]
                    assert prime(p) and type(point) is int and 0 <= point < p
                    assert int(discriminant) % p and evaluate(q, point) % p == 0
                    derivative_residue = int(evaluate(derivative(q), point)) % p
                    assert derivative_residue
                    denominator_lcm = lcm(*(coefficient.denominator for coefficient in ratio))
                    assert denominator_lcm % p
                    top = evaluate(full_h[index], point) % p
                    bottom = evaluate(full_h[representative], point) % p
                    assert top and bottom
                    residue = top * pow(bottom, -1, p) % p
                    reduced_ratio = sum(int(coefficient.numerator) * pow(coefficient.denominator, -1, p)
                                        * pow(point, j, p) for j, coefficient in enumerate(ratio)) % p
                    assert reduced_ratio == residue
                    assert certificate == {"prime": p, "root": point, "numerator_residue": top,
                                           "denominator_residue": bottom, "ratio_residue": residue,
                                           "euler_power_residue": p - 1}
                    assert pow(residue, (p - 1) // 2, p) == p - 1
                    assert comparison["quadratic_factor_degree_and_multiplicity"] == [[2, 1]]
                    negative_count += 1
                    negative_certificates.append({"deletion_index": index,
                                                  "representative_deletion_index": representative,
                                                  "ratio_coefficient_denominator_lcm": denominator_lcm,
                                                  "factor_derivative_residue": derivative_residue,
                                                  **certificate})
                if chosen is None:
                    chosen = len(classes)
                    classes.append({"representative_deletion_index": index, "positive_deletion_index": []})
                classes[chosen]["positive_deletion_index"].append(index)
            for group in classes:
                group["allowed_deletion_index_with_zero"] = sorted(group["positive_deletion_index"] + zero)
            rebuilt.append({"norm_class_index": norm_index,
                            "norm_representative_absolute_resultant": norm_group["representative_absolute_resultant"],
                            "original_positive_deletion_index": norm_group["positive_deletion_index"],
                            "number_field_class": classes, "class_count": len(classes)})
        assert cursor == len(example["comparison"])
        assert rebuilt == example["norm_class"]
        sizes = [[len(group["positive_deletion_index"]) for group in row["number_field_class"]] for row in rebuilt]
        assert sizes == expected_sizes[source_id]
        assert len(rebuilt) == example["norm_class_count"]
        assert sum(len(row) for row in sizes) == example["number_field_class_count"]
        assert example["negative_comparison_without_residue_certificate_count"] == 0
        result["example"].append({"source_id": source_id, "audit_complete": True,
                                  "original_polynomial_and_remainder_count": len(values),
                                  "locally_allowed_deletion_count": len(allowed),
                                  "norm_class_count": len(rebuilt),
                                  "number_field_class_count": sum(len(row) for row in sizes),
                                  "number_field_class_sizes_by_norm_class": sizes,
                                  "positive_square_certificate_count": positive_count,
                                  "negative_residue_certificate_count": negative_count,
                                  "negative_residue_certificate": negative_certificates,
                                  "exact_real_projection_sign_count": 3 * len(allowed),
                                  "exact_real_root_isolating_interval": sign_intervals,
                                  "greedy_comparison_order_and_complete_class_coverage_verified": True})
    result["positive_square_certificate_count"] = sum(row["positive_square_certificate_count"] for row in result["example"])
    result["negative_residue_certificate_count"] = sum(row["negative_residue_certificate_count"] for row in result["example"])
    assert result["positive_square_certificate_count"] == 23 and result["negative_residue_certificate_count"] == 3
    assert sum(row["locally_allowed_deletion_count"] for row in result["example"]) == 34
    result["active_source_id"] = None
    result["audit_complete"] = True


def main():
    result = {"audit_complete": False, "active_source_id": None, "example": [],
              "scope": "Only frozen examples 41, 61, 60; 207 original deletion polynomials and 34 norm-local allowed types",
              "cpu_limit_seconds_including_import": CPU_LIMIT,
              "imports_producer_or_sage": False, "number_field_factorization_used": False,
              "linear_programs_run": False, "count_feasibility_tested": False, "parent_exclusions_decided": False,
              "verified_input_sha256": {},
              "inherited_from_frozen_prior_audit": "Original characteristic multiplicities and integer resultants; this audit rebuilds rational norm-class arithmetic",
              "positive_method": "Fraction polynomial arithmetic, extended Euclidean inverse and square congruence modulo q",
              "negative_method": "Saved odd prime and simple residue root; ratio coefficient denominators and discriminant are prime units; Euler criterion gives a nonsquare",
              "negative_certificate_justification": "The saved simple root of q modulo p lifts by Hensel to a root in Q_p, inducing K into Q_p. Nonzero numerator and denominator residues make alpha a p-adic unit. Any beta in K with beta squared equal to alpha maps to a p-adic unit, so alpha reduces to a square modulo p, contradicting the Euler certificate. Coprimality of the power-basis coefficient denominators and discriminant is additionally checked.",
              "exact_real_sign_method": "Fraction Sturm root isolation and exact rational interval Horner evaluation of h mod q and m-prime mod q"}
    try:
        run(result)
    except BudgetExpired:
        result["interrupted_by_cpu_limit"] = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, OLD_HANDLER)
    result["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result["elapsed_cpu_seconds_including_import"] = time.process_time() - STARTED_CPU
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("verified_input_sha256", "example")}, indent=2))


if __name__ == "__main__":
    main()
