"""Independent standard-library audit of the frozen B20 field extension.

Only 50 norm-extension survivors and their 63 original feasible leaves are
refined. Overlapping leaves retain their full projection and support identity.
Arithmetic helpers are copied from the independently audited B19 verifier;
no producer, Sage, prior executable audit or LP solver is imported.
"""

import time

STARTED_CPU = time.process_time()

import signal

CPU_LIMIT = 5.0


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
    fixed = {
        "spectral_number_field_squareclass_extension.py": "e6393d38be2a7eb2dc68cc532c4fe5998efc84f6163593fc4d5676fb13a67cb2",
        "spectral_number_field_squareclass_extension_profile.json": "831a07ef61410a24c92ff0b4e58f798cdf5fd08bd5c76b9c7422909e01afd0ed",
        "spectral_number_field_squareclass_extension.json": "90bbe2ae55b8857d9165b9a106ff7591ccaf7ce2522876e1bc2e472ab1a0aca8",
        "spectral_resultant_squareclass_extension.json": "0d7ca710ef8cc5150489b155c85795807e829ca8fb3f88c5d75355635122d1b2",
        "spectral_resultant_squareclass_extension_audit.json": "064bbd387e682681aff9e00beff25394d61fc970b35eb1bc4ec73bed475f1ec7",
    }
    raw, actual_sha, parsed = {}, {}, {}

    def verify(name, expected):
        if name not in raw:
            raw[name] = (work / name).read_bytes()
            actual_sha[name] = hashlib.sha256(raw[name]).hexdigest()
        assert actual_sha[name] == expected, name
        if name in result["verified_input_sha256"]:
            assert result["verified_input_sha256"][name] == expected
        result["verified_input_sha256"][name] = expected
        return raw[name]

    def document(name):
        if name not in parsed:
            parsed[name] = json.loads(raw[name])
        return parsed[name]

    for name, expected in fixed.items():
        verify(name, expected)
    screen = document("spectral_number_field_squareclass_extension.json")
    profile = document("spectral_number_field_squareclass_extension_profile.json")
    norm_manifest = document("spectral_resultant_squareclass_extension.json")
    norm_audit = document("spectral_resultant_squareclass_extension_audit.json")
    assert screen["stage"] == "screen" and profile["stage"] == "profile"
    assert profile["linear_programs_run"] is False and profile["parent_exclusions_decided"] is False
    for output in (screen, profile):
        assert output["assessment_complete"] and output["active_source_id"] is None
        assert output["pending_source_id"] == [] and output["completed_parent_count"] == 50
        assert output["producer_sha256"] == fixed["spectral_number_field_squareclass_extension.py"]
        for key in ("numerical_square_root_used", "integer_count_search_run", "uses_parent_union_as_lp_domain",
                    "support_moment_intervals_added_to_lp"):
            assert output[key] is False
        assert output["only_simple_high_degree_factor_refined"] is True
        assert output["all_old_projection_and_norm_exclusions_inherited_from_frozen_audit"] is True
        for name, expected in output["input_sha256"].items():
            verify(name, expected)
    assert screen["input_sha256"] == {
        **profile["input_sha256"],
        "spectral_number_field_squareclass_extension_profile.json": fixed["spectral_number_field_squareclass_extension_profile.json"]}
    assert norm_manifest["assessment_complete"] and norm_manifest["fragment_complete"]
    assert norm_audit["audit_complete"] and norm_audit["audited_assessment_complete"]
    assert norm_audit["artifact_sha256"]["spectral_resultant_squareclass_extension.json"] == fixed["spectral_resultant_squareclass_extension.json"]
    for key in ("artifact_sha256", "input_sha256", "independent_arithmetic_and_profile_sha256"):
        for name, expected in norm_audit[key].items():
            verify(name, expected)
    support = document("spectral_projection_support.json")
    support_audit = document("spectral_projection_support_audit.json")
    assert support["complete"] and support_audit["audit_complete"] and support_audit["failure"] is None
    assert support_audit["branch_source_coverage_and_ordinary_index_binding_checked"]
    assert support_audit["source_sha256"] == actual_sha["spectral_projection_support.json"]
    assert support_audit["verified_input_sha256"] == support["input_sha256"]
    support_rows = {row["source_id"]: row for row in support["candidate"]}
    metadata = {row["source_id"]: row for row in document("spectral_resultant_squareclass_profile.json")["candidate"]}
    norm_audited_rows = {row["source_id"]: row for row in norm_audit["candidate"]}
    selected = [row for row in norm_manifest["candidate"] if not row["excluded"]]
    selected_ids = [row["source_id"] for row in selected]
    assert len(selected_ids) == len(set(selected_ids)) == 50
    assert sorted(selected_ids) == norm_manifest["retained_source_id"] == norm_audit["retained_source_id"]
    assert norm_manifest["completed_rationally_feasible_joint_class_count"] == norm_audit["rationally_feasible_joint_class_count"] == 63
    assert norm_manifest["completed_deletion_type_count_after_feasible_joint_class_union"] == norm_audit["deletion_type_count_after_feasible_joint_class_union"] == 1070
    for output in (screen, profile):
        assert output["selected_source_id"] == output["completed_source_id"] == selected_ids
        assert [row["source_id"] for row in output["candidate"]] == selected_ids
        assert output["selected_parent_count"] == 50 and output["old_feasible_norm_leaf_count"] == 63
        assert output["old_feasible_norm_union_type_count"] == 1070
        assert output["old_feasible_norm_leaf_weighted_type_count"] == 1265
        assert output["inherited_norm_excluded_source_id"] == norm_manifest["excluded_source_id"]
    for old in (norm_manifest, norm_audit):
        assert old["uses_inherited_branch_union_as_lp_domain"] is False
        assert old["support_moment_intervals_added_to_lp"] is False
    total = {"old_feasible_norm_leaf_count": 0, "old_feasible_norm_union_type_count": 0,
             "old_feasible_norm_leaf_weighted_type_count": 0, "subbranch_count": 0,
             "comparison_count": 0, "positive_square_certificate_count": 0, "negative_residue_certificate_count": 0,
             "profile_comparison_reuse_count": 0, "conservative_whole_leaf_fallback_count": 0,
             "farkas_certificate_count": 0, "rational_witness_count": 0, "farkas_allowed_column_count": 0,
             "exact_phase_one_solve_count": 0, "inherited_primal_count": 0,
             "retained_union_type_count": 0, "retained_leaf_weighted_type_count": 0,
             "fractional_rational_witness_count": 0, "verified_projection_identity_leaf_count": 0}
    projection_cache = {}
    for row, current, cost in zip(selected, screen["candidate"], profile["candidate"]):
        source_id = row["source_id"]
        result["active_source_id"] = source_id
        assert row["complete"] and current["complete"] and cost["complete"]
        for name_key, digest_key, audit_key in (("record_file", "record_sha256", "checkpoint_sha256"),
                                               ("ordinary_record_file", "ordinary_record_sha256", "ordinary_record_sha256")):
            verify(row[name_key], row[digest_key])
            assert norm_audit[audit_key][row[name_key]] == row[digest_key]
        assert current["old_norm_record_file"] == row["record_file"] and current["old_norm_record_sha256"] == row["record_sha256"]
        assert current["ordinary_record_file"] == row["ordinary_record_file"] and current["ordinary_record_sha256"] == row["ordinary_record_sha256"]
        wrapper = document(row["record_file"])
        norm = wrapper["candidate"]
        ordinary = document(row["ordinary_record_file"])
        assert wrapper["complete"] and norm["complete"] and ordinary["complete"] and not norm["excluded"]
        assert wrapper["source_id"] == norm["source_id"] == source_id
        ordinary_identity = (row["ordinary_record_file"], row["ordinary_record_sha256"])
        assert (norm["ordinary_record_file"], norm["ordinary_record_sha256"]) == ordinary_identity
        meta = metadata[source_id]
        assert (meta["ordinary_record_file"], meta["ordinary_record_sha256"]) == ordinary_identity
        assert norm["minimal_polynomial_descending"] == current["minimal_polynomial_descending"] == meta["minimal_polynomial_descending"]
        assert norm["distinct_eigenvalue_count"] == meta["distinct_eigenvalue_count"]
        assert row["simple_high_degree_factor_count"] == len(norm["factor_profile"]) == 1
        part = norm["factor_profile"][0]
        factor = part["factor"]
        assert [f for f in meta["factor"] if f["simple"] and f["degree"] >= 3] == [factor]
        assert factor["multiplicity"] == 1 and factor["degree"] in (3, 4, 5) and not meta["high_degree_only"]
        q = factor["polynomial_descending"][::-1]
        assert q[-1] == 1 and all(type(value) is int for value in q)
        disc = discriminant(q)
        assert disc != 0
        for output in (current, cost):
            assert output["factor_polynomial_descending"] == factor["polynomial_descending"]
            assert output["factor_degree"] == len(q) - 1 and output["factor_discriminant"] == disc
        target, target_original = rebuild_target(meta, q)
        assert target == [Fraction(value) for value in ordinary["target"]]
        deck = ordinary["deck"]
        assert len(deck) == row["deletion_deck_size"] == norm["deletion_deck_size"]
        support_parent = support_rows[source_id]
        assert support_parent["complete"] and not support_parent["parent_excluded"] and not support_parent["ordinary_support_excluded"]
        assert (support_parent["ordinary_record_file"], support_parent["ordinary_record_sha256"]) == ordinary_identity
        assert support_parent["case"][0]["family"] == "ordinary" and support_parent["case"][0]["excluded"] is False
        assert support_parent["case"][0]["allowed_deletion_index"] == list(range(len(deck)))
        inherited, removed, seen_identity = [], [], set()
        for case_index, case in enumerate(support_parent["case"][1:], 1):
            family, source_name, projection_index = case["family"], case["source_file"], case["joint_class_index"]
            identity = family, source_name, projection_index
            assert family in ("rank_one", "rank_two") and identity not in seen_identity
            seen_identity.add(identity)
            if case["excluded"]:
                removed.append({"support_case_index": case_index, "family": family,
                                "source_file": source_name, "joint_class_index": projection_index})
                continue
            inherited.append({"support_case_index": case_index, "family": family,
                              "source_file": source_name, "source_sha256": support["input_sha256"][source_name],
                              "joint_class_index": projection_index, "allowed_deletion_index": case["allowed_deletion_index"],
                              "ordinary_record_file": ordinary_identity[0], "ordinary_record_sha256": ordinary_identity[1],
                              "ordinary_allowed_columns_checked_equal": True})
        assert inherited == norm["inherited_branch"] and removed == norm["support_excluded_inherited_branch"]
        assert len(inherited) == row["inherited_branch_count"]
        assert len(removed) == row["support_rejected_old_projection_branch_count"]
        assert len(inherited) + len(removed) == support_parent["projection_branch_count"]
        assert norm_audited_rows[source_id]["inherited_branch_coverage_complete"]
        assert norm_audited_rows[source_id]["factor_certificate_coverage_complete"]
        feasible = [j for j, leaf in enumerate(norm["joint_class"])
                    if leaf["configuration"]["status"] == "rationally feasible"]
        assert feasible == sorted(set(feasible)) and feasible
        assert feasible == norm["rationally_feasible_joint_class_index"] == current["old_feasible_norm_joint_class_index"]
        assert len(feasible) == row["rationally_feasible_joint_class_count"] == cost["old_feasible_norm_leaf_count"]
        assert [branch["norm_joint_class_index"] for branch in current["branch"]] == feasible
        union = sorted({index for j in feasible for index in norm["joint_class"][j]["allowed_deletion_index"]})
        assert union == norm["deletion_index_after_feasible_joint_class_union"] == current["old_allowed_union_deletion_index"]
        assert len(union) == row["deletion_type_count_after_feasible_joint_class_union"] == cost["old_union_type_count"]
        original_h = {index: original_polynomial(deck[index], len(target) - 1) for index in union}
        values = {index: mod(poly, q) for index, poly in original_h.items()}
        assert all(bool(values[index]) == bool(part["diagonal"][index]["resultant"]) for index in union)
        assert part["zero_deletion_index"] == [] and all(values.values())
        data = {"q": q, "degree": len(q) - 1, "discriminant": disc,
                "original": original_h, "value": values, "inverse": {}}
        cached_comparison = cost["comparison"]
        assert cost["norm_joint_class_index"] == feasible[0]
        first_positive = [index for index in norm["joint_class"][feasible[0]]["allowed_deletion_index"] if values[index]]
        assert len(first_positive) >= 2
        assert (cached_comparison["deletion_index"], cached_comparison["representative_deletion_index"]) == (first_positive[1], first_positive[0])
        checked_parent = {"source_id": source_id, "audit_complete": True, "factor_degree": len(q) - 1,
                          "factor_discriminant": disc, "rebuilt_full_target_descending": [str(value) for value in target],
                          "simple_factor_target_residue_nonzero": True, "old_feasible_norm_joint_class_index": feasible,
                          "old_union_type_count": len(union), "zero_wildcard_type_count": 0,
                          "support_to_compact_inherited_index_map_verified": True, "branch": []}
        parent_solver = parent_inherited = parent_reused = parent_weighted = 0
        retained = set()
        for branch in current["branch"]:
            norm_index = branch["norm_joint_class_index"]
            old_leaf = norm["joint_class"][norm_index]
            compact_index = old_leaf["inherited_branch_index"]
            assert type(compact_index) is int and 0 <= compact_index < len(inherited)
            projection = inherited[compact_index]
            identity = {"inherited_branch_index": compact_index, "support_case_index": projection["support_case_index"],
                        "family": projection["family"], "source_file": projection["source_file"],
                        "source_sha256": projection["source_sha256"],
                        "projection_joint_class_index": projection["joint_class_index"]}
            assert branch["inherited_projection_identity"] == identity
            if norm_index == cost["norm_joint_class_index"]:
                assert cost["inherited_projection_identity"] == identity
            source_name, source_digest = projection["source_file"], projection["source_sha256"]
            verify(source_name, source_digest)
            assert norm_audit["verified_consumed_inherited_input_sha256"][source_name] == source_digest
            if source_name not in projection_cache:
                source_document = document(source_name)
                if isinstance(source_document["candidate"], list):
                    rows = source_document["candidate"]
                    projection_cache[source_name] = {item["source_id"]: item for item in rows}
                    assert len(projection_cache[source_name]) == len(rows)
                else:
                    assert source_document["complete"]
                    projection_cache[source_name] = {source_document["source_id"]: source_document["candidate"]}
            old_projection = projection_cache[source_name][source_id]
            assert old_projection["source_id"] == source_id and not old_projection["excluded"]
            previous_identity = ((old_projection["record_file"], old_projection["record_sha256"])
                                 if projection["family"] == "rank_one" else
                                 (old_projection["ordinary_record_file"], old_projection["ordinary_record_sha256"]))
            assert previous_identity == ordinary_identity
            projection_index = projection["joint_class_index"]
            assert type(projection_index) is int and 0 <= projection_index < len(old_projection["joint_class"])
            original_group = old_projection["joint_class"][projection_index]
            support_case = support_parent["case"][projection["support_case_index"]]
            assert support_case["excluded"] is False
            assert original_group["configuration"]["status"] == "rationally feasible"
            assert original_group["allowed_deletion_index"] == projection["allowed_deletion_index"] == support_case["allowed_deletion_index"]
            previous = document(previous_identity[0])
            assert previous["target"] == ordinary["target"] and len(previous["deck"]) == len(deck)
            assert all(previous["deck"][index] == deck[index] for index in projection["allowed_deletion_index"])
            allowed = old_leaf["allowed_deletion_index"]
            assert allowed == sorted(set(allowed)) and set(allowed) <= set(projection["allowed_deletion_index"])
            assert branch["old_allowed_deletion_index"] == allowed and branch["simple_high_factor_index"] == 0
            assert branch["norm_compatible_class_index_by_high_factor"] == old_leaf["compatible_class_index_by_factor"]
            assert len(old_leaf["compatible_class_index_by_factor"]) == 1
            norm_class = old_leaf["compatible_class_index_by_factor"][0]
            assert type(norm_class) is int and 0 <= norm_class < len(part["compatible_class"])
            expected_allowed = [index for index in projection["allowed_deletion_index"]
                                if part["diagonal"][index]["resultant"] == 0
                                or part["diagonal"][index]["compatible_group_index"] == norm_class]
            assert expected_allowed == allowed
            zero = [index for index in allowed if not values[index]]
            positive = [index for index in allowed if values[index]]
            assert branch["zero_deletion_index"] == zero == [] and positive
            norm_representative = part["compatible_class"][norm_class]["representative_absolute_resultant"]
            assert all(same_rational_class(abs(part["diagonal"][index]["resultant"]), norm_representative) for index in positive)
            assert verify_configuration(old_leaf["configuration"], allowed, deck, target)["status"] == "rationally feasible"
            classes, negative_certificates = [], []
            cursor = positive_count = negative_count = reused_count = 0
            fallback = False
            for index in positive:
                chosen = None
                for class_index, group in enumerate(classes):
                    representative = group["representative_deletion_index"]
                    comparison = branch["comparison"][cursor]
                    cursor += 1
                    assert (comparison["deletion_index"], comparison["representative_deletion_index"]) == (index, representative)
                    should_reuse = (norm_index == cost["norm_joint_class_index"]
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
            assert cursor == len(branch["comparison"])
            assert branch["conservative_whole_leaf_fallback"] is fallback
            assert branch["number_field_partition_certified"] is (not fallback)
            assert classes == branch["permitted_class_block"]
            assert len(classes) == len(branch["subbranch"])
            assert sorted(index for group in classes for index in group["positive_deletion_index"]) == positive
            checked_subbranches = []
            for class_index, (group, subbranch) in enumerate(zip(classes, branch["subbranch"])):
                subset = sorted(group["positive_deletion_index"] + zero)
                assert subbranch["number_field_class_index"] == class_index and subbranch["allowed_deletion_index"] == subset
                if fallback:
                    assert len(classes) == 1 and subset == allowed
                checked = verify_configuration(subbranch["configuration"], subset, deck, target)
                old_support = {index for index, value in old_leaf["configuration"]["witness"]}
                if old_support <= set(subset):
                    assert subbranch["configuration_origin"] == "inherited norm-leaf primal, all coefficients reverified"
                    assert subbranch["configuration"] == old_leaf["configuration"]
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
                    total["retained_leaf_weighted_type_count"] += len(subset)
                    retained.update(subset)
                checked_subbranches.append({"number_field_class_index": class_index,
                                            "allowed_deletion_index": subset, **checked})
            checked_parent["branch"].append({"norm_joint_class_index": norm_index,
                                             "inherited_projection_identity": identity,
                                             "old_allowed_type_count": len(allowed),
                                             "full_projection_source_and_support_case_binding_verified": True,
                                             "complete_class_coverage_verified": True, "greedy_comparison_order_verified": True,
                                             "conservative_whole_leaf_fallback": fallback,
                                             "permitted_class_size": [len(group["positive_deletion_index"]) for group in classes],
                                             "positive_square_certificate_count": positive_count,
                                             "negative_residue_certificate_count": negative_count,
                                             "verified_negative_residue_certificate": negative_certificates,
                                             "profile_comparison_reuse_count": reused_count,
                                             "subbranch": checked_subbranches})
            total["subbranch_count"] += len(classes)
            total["comparison_count"] += cursor
            total["positive_square_certificate_count"] += positive_count
            total["negative_residue_certificate_count"] += negative_count
            total["profile_comparison_reuse_count"] += reused_count
            total["conservative_whole_leaf_fallback_count"] += fallback
            total["verified_projection_identity_leaf_count"] += 1
            parent_reused += reused_count
            parent_weighted += len(allowed)
        retained = sorted(retained)
        assert parent_reused == 1 and retained == current["retained_union_deletion_index"]
        excluded = all(leaf["status"] == "infeasible" for branch in checked_parent["branch"] for leaf in branch["subbranch"])
        assert current["excluded"] == excluded == (not retained)
        assert current["exact_phase_one_solve_count"] == parent_solver and current["inherited_primal_count"] == parent_inherited
        checked_parent.update({"old_leaf_weighted_type_count": parent_weighted,
                               "retained_union_deletion_index": retained, "excluded": excluded,
                               "inherited_primal_count": parent_inherited, "exact_phase_one_solve_count": parent_solver})
        result["candidate"].append(checked_parent)
        total["old_feasible_norm_leaf_count"] += len(feasible)
        total["old_feasible_norm_union_type_count"] += len(union)
        total["old_feasible_norm_leaf_weighted_type_count"] += parent_weighted
        total["retained_union_type_count"] += len(retained)
        total["exact_phase_one_solve_count"] += parent_solver
        total["inherited_primal_count"] += parent_inherited
    assert total["old_feasible_norm_leaf_count"] == screen["completed_old_feasible_norm_leaf_count"] == 63
    assert total["old_feasible_norm_union_type_count"] == 1070 and total["old_feasible_norm_leaf_weighted_type_count"] == 1265
    for key in total:
        if key not in ("farkas_allowed_column_count", "fractional_rational_witness_count", "verified_projection_identity_leaf_count"):
            assert total[key] == screen[key], key
    assert (total["subbranch_count"], total["farkas_certificate_count"], total["rational_witness_count"],
            total["comparison_count"], total["positive_square_certificate_count"], total["negative_residue_certificate_count"],
            total["profile_comparison_reuse_count"], total["conservative_whole_leaf_fallback_count"],
            total["retained_union_type_count"], total["retained_leaf_weighted_type_count"]) == (202, 158, 44, 1797, 1063, 734, 50, 0, 631, 710)
    assert total["verified_projection_identity_leaf_count"] == 63
    excluded = sorted(row["source_id"] for row in result["candidate"] if row["excluded"])
    retained = sorted(row["source_id"] for row in result["candidate"] if not row["excluded"])
    assert excluded == screen["excluded_source_id"] == [240, 382, 431, 432, 463, 517, 589, 590, 603, 620, 924, 1177, 1237]
    assert retained == screen["retained_source_id"] and len(retained) == 37
    assert not set(excluded) & set(norm_manifest["excluded_source_id"])
    assert screen["preceding_profile_cpu_seconds"] == profile["elapsed_cpu_seconds_including_import"]
    assert screen["preceding_profile_maximum_comparison_cpu_seconds"] == max(row["comparison"]["elapsed_cpu_seconds"] for row in profile["candidate"])
    result.update(total)
    result.update({"selected_source_id": selected_ids, "excluded_source_id": excluded, "retained_source_id": retained,
                   "inherited_prior_norm_excluded_parent_count": len(norm_manifest["excluded_source_id"]),
                   "profile_cpu_seconds": profile["elapsed_cpu_seconds_including_import"],
                   "screen_cpu_seconds": screen["elapsed_cpu_seconds_including_import"],
                   "active_source_id": None, "audit_complete": True})


def main():
    destination = Path(__file__).with_suffix(".json")
    assert not destination.exists(), "Frozen audit output cannot be overwritten"
    result = {"audit_complete": False, "active_source_id": None, "candidate": [], "verified_input_sha256": {},
              "scope": "Only 50 frozen mixed-factor norm-extension survivors and all 63 feasible leaves; 1070 union types and 1265 leaf-weighted types",
              "cpu_limit_seconds_including_import": CPU_LIMIT,
              "imports_producer_sage_prior_audit_or_lp_solver": False, "linear_programs_run": False,
              "number_field_factorization_used": False, "new_prime_search_run": False,
              "numerical_square_roots_or_real_embeddings_used": False,
              "uses_parent_union_as_lp_domain": False, "support_moment_intervals_added_to_lp": False,
              "factor_irreducibility_and_true_multiplicity_source": "Frozen factor-profile and norm-extension audit hash chain",
              "old_infeasible_branch_source": "Projection, support and norm exclusions inherited from the frozen norm-extension audit; no old mathematical screen is rerun",
              "full_target_method": "G=41*m/(x+5)+sum_j r_j*q_j-prime*m/q_j; exact quotient and binomial normalization G(2*t+11)/2^(deg(m)-1)",
              "positive_certificate_method": "Fraction extended Euclidean inverse and beta-squared congruence modulo q",
              "negative_certificate_method": "Independent primality, exact discriminant, simple residue root, denominator unit and Euler nonsquare checks",
              "negative_certificate_justification": "A saved simple root lifts by Hensel to Q_p and embeds K there. The ratio is a p-adic unit. A square root in K would be a unit and yield a square residue, contradicting the saved Euler value.",
              "identity_method": "Each norm leaf j maps through its compact inherited index k to the original support case and family/source-file/source-SHA/projection-joint index; allowed columns are compared to the actual source record",
              "coverage_method": "All 63 original norm leaves retain separate domains, including overlaps. Exact greedy class partitions cover each complete allowed list. A missing negative certificate would keep the whole original leaf with all zero wildcards.",
              "real_sign_scope": "No new real-embedding calculation; original spectrum and deletion interlacing are inherited from the frozen source audit"}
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
