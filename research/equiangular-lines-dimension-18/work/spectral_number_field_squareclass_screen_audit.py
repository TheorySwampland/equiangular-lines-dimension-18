"""Independent standard-library audit of the frozen B19 field screen.

Only the 22 prior survivors, their 24 feasible norm branches and 329 allowed
types are evaluated. No producer, Sage, prior executable audit or LP solver is
imported. Prior factor irreducibility and exclusions are inherited by hash.
"""

import time

STARTED_CPU = time.process_time()

import signal

CPU_LIMIT = 3.0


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


def exact_quotient(a, b):
    quotient, remainder = divide(a, b)
    assert not remainder
    return quotient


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


def integer_remainder(poly, q):
    assert q[-1] == 1
    result = trim(poly)
    while len(result) >= len(q):
        offset, value = len(result) - len(q), result[-1]
        for j, coefficient in enumerate(q):
            result[offset + j] -= value * coefficient
        result = trim(result)
    return result


def bareiss(matrix):
    work = [row[:] for row in matrix]
    n, sign, previous = len(work), 1, 1
    for k in range(n - 1):
        pivot_row = next((i for i in range(k, n) if work[i][k]), None)
        if pivot_row is None:
            return 0
        if pivot_row != k:
            work[k], work[pivot_row] = work[pivot_row], work[k]
            sign = -sign
        pivot = work[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                numerator = pivot * work[i][j] - work[i][k] * work[k][j]
                assert numerator % previous == 0
                work[i][j] = numerator // previous
            work[i][k] = 0
        previous = pivot
    return sign * work[-1][-1]


def discriminant(q):
    degree = len(q) - 1
    q_prime = derivative(q)
    columns = []
    for j in range(degree):
        remainder = integer_remainder([0] * j + q_prime, q)
        columns.append(remainder + [0] * (degree - len(remainder)))
    matrix = [[columns[j][i] for j in range(degree)] for i in range(degree)]
    return (-1) ** (degree * (degree - 1) // 2) * bareiss(matrix)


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


def rebuild_target(meta, simple_q):
    minimal = [Fraction(value) for value in reversed(meta["minimal_polynomial_descending"])]
    product = [Fraction(5), Fraction(1)]
    factors = []
    dimension = meta["distinct_eigenvalue_count"]
    weighted_degree = 41
    for factor in meta["factor"]:
        poly = [Fraction(value) for value in reversed(factor["polynomial_descending"])]
        assert poly[-1] == 1 and len(poly) - 1 == factor["degree"]
        assert type(factor["multiplicity"]) is int and factor["multiplicity"] > 0
        assert factor["simple"] == (factor["multiplicity"] == 1)
        product = multiply(product, poly)
        factors.append((poly, factor["multiplicity"]))
        weighted_degree += factor["multiplicity"] * factor["degree"]
    assert product == minimal and len(minimal) == dimension + 1 and weighted_degree == 59
    target_original = scale(exact_quotient(minimal, [5, 1]), 41)
    for poly, multiplicity in factors:
        target_original = add(target_original, scale(
            multiply(derivative(poly), exact_quotient(minimal, poly)), multiplicity))
    assert len(target_original) == dimension and target_original[-1] == 59
    assert mod(target_original, simple_q) == mod(derivative(minimal), simple_q) != []
    degree = dimension - 1
    normalized = [Fraction(0)] * dimension
    for j, coefficient in enumerate(target_original):
        for k in range(j + 1):
            normalized[k] += coefficient * comb(j, k) * 2 ** k * 11 ** (j - k) / 2 ** degree
    return list(reversed(normalized)), target_original


def same_rational_class(a, b):
    assert a > 0 and b > 0
    common = gcd(a, b)
    return isqrt(a // common) ** 2 == a // common and isqrt(b // common) ** 2 == b // common


def is_odd_prime(p):
    return type(p) is int and p >= 3 and p % 2 == 1 and all(p % d for d in range(3, isqrt(p) + 1, 2))


def verify_comparison(comparison, data):
    q, degree = data["q"], data["degree"]
    index, representative = comparison["deletion_index"], comparison["representative_deletion_index"]
    top, bottom = data["value"][index], data["value"][representative]
    assert top and bottom
    ratio = from_vector(comparison["ratio_ascending_rational_coefficient"], degree)
    assert ratio
    if representative not in data["inverse"]:
        data["inverse"][representative] = inverse(bottom, q)
    assert mod(multiply(top, data["inverse"][representative]), q) == ratio
    assert mod(multiply(bottom, ratio), q) == top
    square, certified = comparison["is_square_in_number_field"], comparison["independent_certificate_available"]
    assert type(square) is bool and type(certified) is bool
    assert comparison["elapsed_cpu_seconds"] >= comparison["exact_square_decision_cpu_seconds"] >= 0
    if square:
        beta = from_vector(comparison["square_root_ascending_rational_coefficient"], degree)
        assert certified and mod(multiply(beta, beta), q) == ratio
        assert not mod(add(top, scale(multiply(bottom, multiply(beta, beta)), -1)), q)
        return "square", None
    certificate = comparison["odd_prime_nonsquare_certificate"]
    if certificate is None:
        assert not certified
        return "unknown", None
    assert certified
    p, point = certificate["prime"], certificate["root"]
    assert is_odd_prime(p) and p < 258 and type(point) is int and 0 <= point < p
    assert data["discriminant"] % p != 0 and evaluate(q, point) % p == 0
    q_prime_residue = int(evaluate(derivative(q), point)) % p
    assert q_prime_residue
    denominator_lcm = lcm(*(coefficient.denominator for coefficient in ratio))
    assert denominator_lcm % p != 0
    numerator = evaluate(data["original"][index], point) % p
    denominator = evaluate(data["original"][representative], point) % p
    assert numerator and denominator
    residue = numerator * pow(denominator, -1, p) % p
    direct = sum(coefficient.numerator * pow(coefficient.denominator, -1, p)
                 * pow(point, j, p) for j, coefficient in enumerate(ratio)) % p
    assert direct == residue and pow(residue, (p - 1) // 2, p) == p - 1
    expected = {"prime": p, "root": point, "factor_derivative_residue": q_prime_residue,
                "numerator_residue": numerator, "denominator_residue": denominator,
                "ratio_residue": residue, "euler_power_residue": p - 1,
                "ratio_coefficient_denominator_lcm": denominator_lcm}
    assert certificate == expected
    return "nonsquare", {"deletion_index": index, "representative_deletion_index": representative, **expected}


def verify_configuration(configuration, allowed, deck, target):
    dimension = len(target)
    assert target[0] == 59 and allowed == sorted(set(allowed))
    assert all(type(index) is int and 0 <= index < len(deck) and len(deck[index]) == dimension for index in allowed)
    if configuration["status"] == "infeasible":
        certificate = configuration["certificate"]
        assert len(certificate) == dimension and all(type(value) is int for value in certificate)
        columns = [sum(a * b for a, b in zip(certificate, deck[index])) for index in allowed]
        assert all(value >= 0 for value in columns)
        margin = sum(a * b for a, b in zip(certificate, target))
        assert margin < 0 and margin == Fraction(configuration["margin"])
        return {"status": "infeasible", "verified_allowed_column_count": len(columns),
                "minimum_column_evaluation": min(columns) if columns else None, "margin": str(margin)}
    assert configuration["status"] == "rationally feasible"
    witness = configuration["witness"]
    indices = [row[0] for row in witness]
    counts = [Fraction(row[1]) for row in witness]
    assert len(indices) == len(set(indices)) and all(type(index) is int and index in allowed for index in indices)
    assert all(value > 0 for value in counts) and sum(counts) == 59
    assert all(sum(value * deck[index][j] for index, value in zip(indices, counts)) == wanted
               for j, wanted in enumerate(target))
    return {"status": "rationally feasible", "verified_target_coefficient_count": dimension,
            "positive_support_size": len(indices), "fractional_witness": any(value.denominator != 1 for value in counts)}


def run(result):
    work = Path(__file__).parent
    expected = {
        "spectral_number_field_squareclass_screen.py": "a1ce0ed87b0300c2e492ba7ab473c79c723cd6821634a9f5f41b0aedb0b17367",
        "spectral_number_field_squareclass_screen_profile.json": "ca3fb58fa43964bf0ffdf4961017ac5c6cacfe70a21f46c032b1278c1355d266",
        "spectral_number_field_squareclass_screen.json": "d48d591fb9504d5559689b48e733624f40d2d3be566bd6a2c1f45d2f2cdb2ce3",
    }
    raw = {}

    def verify(name, digest):
        if name not in raw:
            raw[name] = (work / name).read_bytes()
        assert hashlib.sha256(raw[name]).hexdigest() == digest, name
        if name in result["verified_input_sha256"]:
            assert result["verified_input_sha256"][name] == digest
        result["verified_input_sha256"][name] = digest
        return raw[name]

    for name, digest in expected.items():
        verify(name, digest)
    screen = json.loads(raw["spectral_number_field_squareclass_screen.json"])
    profile = json.loads(raw["spectral_number_field_squareclass_screen_profile.json"])
    assert screen["stage"] == "screen" and profile["stage"] == "profile"
    assert profile["linear_programs_run"] is False and profile["parent_exclusions_decided"] is False
    for output in (screen, profile):
        assert output["assessment_complete"] and output["active_source_id"] is None
        assert output["pending_source_id"] == [] and output["completed_parent_count"] == 22
        assert output["producer_sha256"] == expected["spectral_number_field_squareclass_screen.py"]
        assert output["integer_count_search_run"] is False and output["numerical_square_root_used"] is False
        assert output["all_old_infeasible_norm_branches_inherited_from_frozen_audit"] is True
        for name, digest in output["input_sha256"].items():
            verify(name, digest)
    assert all(screen["input_sha256"][name] == digest for name, digest in profile["input_sha256"].items())
    old_manifest = json.loads(raw["spectral_resultant_squareclass_screen.json"])
    old_audit = json.loads(raw["spectral_resultant_squareclass_screen_audit.json"])
    assert old_manifest["assessment_complete"] and old_manifest["fragment_complete"]
    assert old_audit["audit_complete"] and old_audit["audited_assessment_complete"]
    for key in ("artifact_sha256", "input_sha256", "independent_helper_sha256", "profile_precedent_sha256"):
        for name, digest in old_audit[key].items():
            verify(name, digest)
    metadata = {row["source_id"]: row for row in json.loads(raw["spectral_resultant_squareclass_profile.json"])["candidate"]}
    old_selected = [row for row in old_manifest["candidate"] if not row["excluded"]]
    selected = [row["source_id"] for row in old_selected]
    assert len(selected) == len(set(selected)) == 22
    assert sorted(selected) == old_manifest["retained_source_id"] == old_audit["retained_source_id"]
    for output in (screen, profile):
        assert output["selected_source_id"] == output["completed_source_id"] == selected
        assert [row["source_id"] for row in output["candidate"]] == selected
        assert output["selected_parent_count"] == 22 and output["old_feasible_branch_count"] == 24
        assert output["old_feasible_branch_type_union_count"] == 329
        assert output["inherited_excluded_norm_source_id"] == old_manifest["excluded_source_id"]
    assert old_manifest["rationally_feasible_joint_class_count"] == old_audit["verified_rational_witness_count"] == 24
    assert old_manifest["deletion_type_count_after_feasible_joint_class_union"] == old_audit["deletion_type_count_after_feasible_joint_class_union"] == 329
    total = {"old_feasible_branch_count": 0, "old_allowed_union_type_count": 0, "subbranch_count": 0,
             "comparison_count": 0, "positive_square_certificate_count": 0, "negative_residue_certificate_count": 0,
             "profile_comparison_reuse_count": 0, "conservative_whole_branch_fallback_count": 0,
             "farkas_certificate_count": 0, "rational_witness_count": 0, "farkas_allowed_column_count": 0,
             "exact_phase_one_solve_count": 0, "inherited_primal_count": 0,
             "retained_union_type_count": 0, "fractional_rational_witness_count": 0}
    for row, current, cost_profile in zip(old_selected, screen["candidate"], profile["candidate"]):
        source_id = row["source_id"]
        result["active_source_id"] = source_id
        assert current["complete"] and cost_profile["complete"]
        for name_key, digest_key, audit_key in (("record_file", "record_sha256", "checkpoint_sha256"),
                                               ("ordinary_record_file", "ordinary_record_sha256", "ordinary_record_sha256")):
            verify(row[name_key], row[digest_key])
            assert old_audit[audit_key][row[name_key]] == row[digest_key]
        assert current["old_norm_record_file"] == row["record_file"]
        assert current["old_norm_record_sha256"] == row["record_sha256"]
        assert current["ordinary_record_file"] == row["ordinary_record_file"]
        assert current["ordinary_record_sha256"] == row["ordinary_record_sha256"]
        wrapper = json.loads(raw[row["record_file"]])
        old = wrapper["candidate"]
        ordinary = json.loads(raw[row["ordinary_record_file"]])
        assert wrapper["complete"] and old["complete"] and not old["excluded"] and ordinary["complete"]
        assert wrapper["source_id"] == old["source_id"] == source_id
        assert old["ordinary_record_file"] == row["ordinary_record_file"] and old["ordinary_record_sha256"] == row["ordinary_record_sha256"]
        assert len(old["factor_profile"]) == row["simple_factor_count"] == 1
        meta = metadata[source_id]
        assert meta["ordinary_record_file"] == row["ordinary_record_file"] and meta["ordinary_record_sha256"] == row["ordinary_record_sha256"]
        assert old["minimal_polynomial_descending"] == meta["minimal_polynomial_descending"]
        assert old["distinct_eigenvalue_count"] == meta["distinct_eigenvalue_count"]
        part = old["factor_profile"][0]
        factor = part["factor"]
        assert factor in meta["factor"] and factor["simple"] and factor["multiplicity"] == 1
        assert factor["degree"] in (3, 4, 5, 6) and meta["high_degree_only"]
        q = factor["polynomial_descending"][::-1]
        assert q[-1] == 1 and all(type(coefficient) is int for coefficient in q)
        disc = discriminant(q)
        assert disc != 0
        for output in (current, cost_profile):
            assert output["factor_polynomial_descending"] == factor["polynomial_descending"]
            assert output["factor_degree"] == len(q) - 1 and output["factor_discriminant"] == disc
        target, target_original = rebuild_target(meta, q)
        assert target == [Fraction(value) for value in ordinary["target"]]
        deck = ordinary["deck"]
        assert len(deck) == row["deletion_deck_size"] == old["deletion_deck_size"]
        feasible = [j for j, branch in enumerate(old["joint_class"])
                    if branch["configuration"]["status"] == "rationally feasible"]
        assert feasible == old["rationally_feasible_joint_class_index"] == current["old_feasible_joint_class_index"]
        assert len(feasible) == row["rationally_feasible_joint_class_count"] == cost_profile["old_feasible_branch_count"]
        assert [branch["old_joint_class_index"] for branch in current["branch"]] == feasible
        union = sorted({index for j in feasible for index in old["joint_class"][j]["allowed_deletion_index"]})
        assert union == old["deletion_index_after_feasible_joint_class_union"] == current["old_allowed_union_deletion_index"]
        assert len(union) == row["deletion_type_count_after_feasible_joint_class_union"] == cost_profile["allowed_union_type_count"]
        original_h = {index: original_polynomial(deck[index], len(target) - 1) for index in union}
        values = {index: mod(poly, q) for index, poly in original_h.items()}
        assert all(bool(values[index]) == bool(part["diagonal"][index]["resultant"]) for index in union)
        assert part["zero_deletion_index"] == [] and all(values.values())
        data = {"q": q, "degree": len(q) - 1, "discriminant": disc,
                "original": original_h, "value": values, "inverse": {}}
        cached_comparison = cost_profile["comparison"]
        assert cost_profile["old_joint_class_index"] == feasible[0]
        first_allowed = old["joint_class"][feasible[0]]["allowed_deletion_index"]
        first_positive = [index for index in first_allowed if values[index]]
        assert len(first_positive) >= 2
        assert (cached_comparison["deletion_index"], cached_comparison["representative_deletion_index"]) == (first_positive[1], first_positive[0])
        parent = {"source_id": source_id, "audit_complete": True, "factor_degree": len(q) - 1,
                  "factor_discriminant": disc, "rebuilt_full_target_descending": [str(value) for value in target],
                  "simple_factor_target_residue_nonzero": True, "old_feasible_joint_class_index": feasible,
                  "old_allowed_union_type_count": len(union), "zero_wildcard_type_count": 0, "branch": []}
        parent_solver = parent_inherited = parent_reused = 0
        retained, old_norm_representatives = set(), []
        for new_branch in current["branch"]:
            old_index = new_branch["old_joint_class_index"]
            old_branch = old["joint_class"][old_index]
            allowed = old_branch["allowed_deletion_index"]
            assert allowed == sorted(set(allowed))
            assert new_branch["old_allowed_deletion_index"] == allowed
            assert new_branch["old_compatible_class_index_by_factor"] == old_branch["compatible_class_index_by_factor"]
            assert new_branch["factor_index"] == 0 and len(old_branch["compatible_class_index_by_factor"]) == 1
            norm_index = old_branch["compatible_class_index_by_factor"][0]
            norm_group = part["compatible_class"][norm_index]
            zero = [index for index in allowed if not values[index]]
            positive = [index for index in allowed if values[index]]
            assert allowed == sorted(norm_group["positive_deletion_index"] + part["zero_deletion_index"])
            assert new_branch["zero_deletion_index"] == zero == [] and positive
            norm_representative = norm_group["representative_absolute_resultant"]
            assert all(same_rational_class(abs(part["diagonal"][index]["resultant"]), norm_representative) for index in positive)
            assert all(not same_rational_class(norm_representative, value) for value in old_norm_representatives)
            old_norm_representatives.append(norm_representative)
            old_witness_audit = verify_configuration(old_branch["configuration"], allowed, deck, target)
            assert old_witness_audit["status"] == "rationally feasible"
            classes, negative_certificates = [], []
            cursor = positive_count = negative_count = reused_count = 0
            fallback = False
            for index in positive:
                chosen = None
                for class_index, group in enumerate(classes):
                    representative = group["representative_deletion_index"]
                    comparison = new_branch["comparison"][cursor]
                    cursor += 1
                    assert (comparison["deletion_index"], comparison["representative_deletion_index"]) == (index, representative)
                    should_reuse = (old_index == cost_profile["old_joint_class_index"]
                                    and index == cached_comparison["deletion_index"]
                                    and representative == cached_comparison["representative_deletion_index"])
                    assert comparison["reused_profile_comparison"] is should_reuse
                    if should_reuse:
                        assert {key: value for key, value in comparison.items() if key != "reused_profile_comparison"} == cached_comparison
                        reused_count += 1
                    outcome, certificate = verify_comparison(comparison, data)
                    if outcome == "unknown":
                        fallback = True
                        break
                    if outcome == "square":
                        positive_count += 1
                        chosen = class_index
                        break
                    negative_count += 1
                    negative_certificates.append(certificate)
                if fallback:
                    break
                if chosen is None:
                    chosen = len(classes)
                    classes.append({"representative_deletion_index": index, "positive_deletion_index": []})
                classes[chosen]["positive_deletion_index"].append(index)
            if fallback:
                classes = [{"representative_deletion_index": None, "positive_deletion_index": positive}]
            assert cursor == len(new_branch["comparison"])
            assert new_branch["conservative_whole_branch_fallback"] is fallback
            assert new_branch["number_field_partition_certified"] is (not fallback)
            assert classes == new_branch["permitted_class_block"]
            assert len(classes) == len(new_branch["subbranch"])
            assert sorted(index for group in classes for index in group["positive_deletion_index"]) == positive
            checked_subbranches = []
            for class_index, (group, subbranch) in enumerate(zip(classes, new_branch["subbranch"])):
                subset = sorted(group["positive_deletion_index"] + zero)
                assert subbranch["number_field_class_index"] == class_index and subbranch["allowed_deletion_index"] == subset
                if fallback:
                    assert subset == allowed and len(classes) == 1
                checked = verify_configuration(subbranch["configuration"], subset, deck, target)
                old_support = {index for index, value in old_branch["configuration"]["witness"]}
                if old_support <= set(subset):
                    assert subbranch["configuration_origin"] == "inherited old primal, all coefficients reverified"
                    assert subbranch["configuration"] == old_branch["configuration"]
                    parent_inherited += 1
                else:
                    assert subbranch["configuration_origin"] == "new exact phase-one solve, full coefficient certificate verified"
                    parent_solver += 1
                if checked["status"] == "infeasible":
                    total["farkas_certificate_count"] += 1
                    total["farkas_allowed_column_count"] += checked["verified_allowed_column_count"]
                else:
                    total["rational_witness_count"] += 1
                    total["fractional_rational_witness_count"] += checked["fractional_witness"]
                    retained.update(subset)
                checked_subbranches.append({"number_field_class_index": class_index,
                                            "allowed_deletion_index": subset, **checked})
            parent["branch"].append({"old_joint_class_index": old_index, "old_allowed_type_count": len(allowed),
                                     "complete_class_coverage_verified": True, "greedy_comparison_order_verified": True,
                                     "conservative_whole_branch_fallback": fallback,
                                     "permitted_class_size": [len(group["positive_deletion_index"]) for group in classes],
                                     "positive_square_certificate_count": positive_count,
                                     "negative_residue_certificate_count": negative_count,
                                     "verified_negative_residue_certificate": negative_certificates,
                                     "profile_comparison_reuse_count": reused_count, "subbranch": checked_subbranches})
            total["subbranch_count"] += len(classes)
            total["comparison_count"] += cursor
            total["positive_square_certificate_count"] += positive_count
            total["negative_residue_certificate_count"] += negative_count
            total["profile_comparison_reuse_count"] += reused_count
            total["conservative_whole_branch_fallback_count"] += fallback
            parent_reused += reused_count
        retained = sorted(retained)
        assert parent_reused == 1
        assert retained == current["retained_union_deletion_index"]
        excluded = all(subbranch["status"] == "infeasible" for branch in parent["branch"] for subbranch in branch["subbranch"])
        assert current["excluded"] == excluded == (not retained)
        assert current["exact_phase_one_solve_count"] == parent_solver and current["inherited_primal_count"] == parent_inherited
        parent.update({"retained_union_deletion_index": retained, "excluded": excluded,
                       "inherited_primal_count": parent_inherited, "exact_phase_one_solve_count": parent_solver})
        result["candidate"].append(parent)
        total["old_feasible_branch_count"] += len(feasible)
        total["old_allowed_union_type_count"] += len(union)
        total["retained_union_type_count"] += len(retained)
        total["exact_phase_one_solve_count"] += parent_solver
        total["inherited_primal_count"] += parent_inherited
    assert total["old_feasible_branch_count"] == screen["completed_old_feasible_branch_count"] == 24
    assert total["old_allowed_union_type_count"] == 329
    for key in total:
        if key not in ("old_feasible_branch_count", "old_allowed_union_type_count", "farkas_allowed_column_count", "fractional_rational_witness_count"):
            assert total[key] == screen[key], key
    assert (total["subbranch_count"], total["farkas_certificate_count"], total["rational_witness_count"],
            total["comparison_count"], total["positive_square_certificate_count"], total["negative_residue_certificate_count"],
            total["profile_comparison_reuse_count"], total["conservative_whole_branch_fallback_count"],
            total["retained_union_type_count"]) == (64, 44, 20, 370, 265, 105, 22, 0, 226)
    excluded = sorted(row["source_id"] for row in result["candidate"] if row["excluded"])
    retained = sorted(row["source_id"] for row in result["candidate"] if not row["excluded"])
    assert excluded == screen["excluded_source_id"] == [266, 324, 1191]
    assert retained == screen["retained_source_id"] and len(retained) == 19
    assert not set(excluded) & set(old_manifest["excluded_source_id"])
    assert screen["preceding_profile_cpu_seconds"] == profile["elapsed_cpu_seconds_including_import"]
    assert screen["preceding_profile_maximum_comparison_cpu_seconds"] == max(row["comparison"]["elapsed_cpu_seconds"] for row in profile["candidate"])
    result.update(total)
    result.update({"selected_source_id": selected, "excluded_source_id": excluded, "retained_source_id": retained,
                   "inherited_prior_excluded_parent_count": len(old_manifest["excluded_source_id"]),
                   "profile_cpu_seconds": profile["elapsed_cpu_seconds_including_import"],
                   "screen_cpu_seconds": screen["elapsed_cpu_seconds_including_import"],
                   "active_source_id": None, "audit_complete": True})


def main():
    destination = Path(__file__).with_suffix(".json")
    assert not destination.exists(), "Frozen audit output cannot be overwritten"
    result = {"audit_complete": False, "active_source_id": None, "candidate": [], "verified_input_sha256": {},
              "scope": "Only 22 frozen norm survivors, all 24 old feasible branches and their 329 allowed types",
              "cpu_limit_seconds_including_import": CPU_LIMIT,
              "imports_producer_sage_prior_audit_or_lp_solver": False, "linear_programs_run": False,
              "number_field_factorization_used": False, "new_prime_search_run": False,
              "numerical_square_roots_or_real_embeddings_used": False,
              "factor_irreducibility_and_true_multiplicity_source": "Frozen prior factor and norm-screen audit hash chain",
              "old_infeasible_norm_branch_source": "All prior full-coefficient Farkas exclusions inherited from the frozen norm-screen audit",
              "real_projection_sign_scope": "No new embedding-sign calculation; original spectrum and deletion interlacing are inherited from the frozen source audit",
              "full_target_method": "G=41*m/(x+5)+sum_j r_j*q_j-prime*m/q_j; exact quotient and binomial normalization G(2*t+11)/2^(deg(m)-1)",
              "positive_certificate_method": "Fraction extended Euclidean inverse and beta-squared congruence modulo q",
              "negative_certificate_method": "Independent primality, exact discriminant, simple residue root, denominator unit, and Euler nonsquare checks",
              "negative_certificate_justification": "The simple root lifts by Hensel to Q_p and embeds K there. Nonzero numerator and denominator residues make the ratio a p-adic unit. A square root in K would also be a p-adic unit and would give a square residue, contradicting Euler's criterion.",
              "coverage_method": "Reconstruct all old feasible branch lists and exact greedy partitions; a missing negative certificate retains its entire old branch including every zero wildcard"}
    try:
        run(result)
    except BudgetExpired:
        result["interrupted_by_cpu_limit"] = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, OLD_HANDLER)
    result["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result["elapsed_cpu_seconds_including_import"] = time.process_time() - STARTED_CPU
    destination.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("candidate", "verified_input_sha256")}, indent=2))


if __name__ == "__main__":
    main()
