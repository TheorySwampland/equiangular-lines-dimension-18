"""Independent audit of the fixed pair order and mod-two profile.

All saved gamma values are checked directly by gamma squared = h_i h_j
in the original-variable quotient. The verifier does not reconstruct gamma
by the producer's product of three field elements. Beta provenance is checked
once per type. Complete mod-two polynomial remainders retain nilpotents.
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
from itertools import combinations_with_replacement
import json
from math import gcd
from pathlib import Path


def trim(poly):
    result = list(poly)
    while result and result[-1] == 0:
        result.pop()
    return result


def add(a, b):
    return trim([(a[j] if j < len(a) else 0) + (b[j] if j < len(b) else 0)
                 for j in range(max(len(a), len(b)))])


def multiply(a, b):
    if not a or not b:
        return []
    result = [0] * (len(a) + len(b) - 1)
    for i, left in enumerate(a):
        for j, right in enumerate(b):
            result[i + j] += left * right
    return trim(result)


def divide_monic(poly, divisor):
    assert divisor and divisor[-1] == 1
    remainder = trim(poly)
    quotient = [0] * max(0, len(remainder) - len(divisor) + 1)
    while len(remainder) >= len(divisor):
        shift, value = len(remainder) - len(divisor), remainder[-1]
        quotient[shift] += value
        for j, coefficient in enumerate(divisor):
            remainder[shift + j] -= value * coefficient
        remainder = trim(remainder)
    return trim(quotient), remainder


def mod(poly, q):
    return divide_monic(poly, q)[1]


def exact_quotient(poly, divisor):
    quotient, remainder = divide_monic(poly, divisor)
    assert not remainder
    return quotient


def field_vector(vector, degree):
    assert len(vector) == degree
    assert all(type(n) is int and type(d) is int and d > 0 and gcd(n, d) == 1 for n, d in vector)
    return trim([n if d == 1 else Fraction(n, d) for n, d in vector])


def reconstruct_h(descending, degree):
    """Scaled Horner expansion, independently of binomial reconstruction."""
    assert len(descending) == degree + 1 and descending[0] == 1
    assert all(type(coefficient) is int for coefficient in descending)
    result = [1]
    for step, coefficient in enumerate(descending[1:], 1):
        result = multiply(result, [-11, 1])
        result[0] += coefficient * 2 ** step
    assert len(result) == degree + 1 and result[-1] == 1
    return result


def parity(poly):
    assert all(Fraction(coefficient).denominator == 1 for coefficient in poly)
    return trim([int(coefficient) % 2 for coefficient in poly])


def parity_vector(poly, degree):
    result = parity(poly)
    assert len(result) <= degree
    return result + [0] * (degree - len(result))


def remainder_mod_two(poly, divisor):
    remainder, divisor = parity(poly), parity(divisor)
    assert divisor and divisor[-1] == 1
    while len(remainder) >= len(divisor):
        shift = len(remainder) - len(divisor)
        for j, coefficient in enumerate(divisor):
            remainder[shift + j] ^= coefficient
        remainder = trim(remainder)
    return remainder


def gcd_mod_two(poly):
    left = parity(poly)
    right = trim([(j * int(poly[j])) % 2 for j in range(1, len(poly))])
    while right:
        left, right = right, remainder_mod_two(left, right)
    return left


def run(result):
    work = Path(__file__).parent
    expected = {
        "spectral_number_field_pair_order_profile.py": "b0dae50d2ae9277a05e093acdfa79dd39c1dfbadf129ae2d3bf9da96c8ef2419",
        "spectral_number_field_pair_order_profile.json": "4d6b48eaffd3bd76380680e41981a41718587d9470d7f8fc04ee6d69193947db",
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
    profile = json.loads(raw["spectral_number_field_pair_order_profile.json"])
    assert profile["assessment_complete"] and profile["active_source_id"] is None and profile["pending_source_id"] == []
    assert profile["producer_sha256"] == expected["spectral_number_field_pair_order_profile.py"]
    for key in ("uses_sage_or_new_square_root_decisions", "linear_programs_run", "graph_search_run",
                "integer_count_search_run", "parent_exclusions_decided"):
        assert profile[key] is False
    assert profile["same_type_pair_semantics"] == "Two different matrix coordinates with equal deletion type, not a matrix diagonal entry"
    for name, digest in profile["input_sha256"].items():
        verify(name, digest)
    screen = json.loads(raw["spectral_number_field_squareclass_screen.json"])
    prior_audit = json.loads(raw["spectral_number_field_squareclass_screen_audit.json"])
    assert screen["assessment_complete"] and prior_audit["audit_complete"]
    assert prior_audit["auditor_sha256"] == profile["input_sha256"]["spectral_number_field_squareclass_screen_audit.py"]
    assert prior_audit["verified_input_sha256"]["spectral_number_field_squareclass_screen.json"] == profile["input_sha256"]["spectral_number_field_squareclass_screen.json"]
    assert screen["retained_source_id"] == prior_audit["retained_source_id"] and len(screen["retained_source_id"]) == 19
    assert screen["rational_witness_count"] == prior_audit["rational_witness_count"] == 20
    assert screen["retained_union_type_count"] == prior_audit["retained_union_type_count"] == 226
    selected = [row for row in screen["candidate"] if not row["excluded"]]
    source_ids = [row["source_id"] for row in selected]
    assert source_ids == profile["selected_source_id"] == profile["completed_source_id"]
    assert [row["source_id"] for row in profile["candidate"]] == source_ids
    assert profile["selected_parent_count"] == profile["completed_parent_count"] == len(selected) == 19
    assert profile["selected_branch_count"] == profile["completed_branch_count"] == 20
    assert profile["selected_union_type_count"] == 226
    total = {"branch_count": 0, "type_count": 0, "unordered_pair_count_including_same_type": 0,
             "different_type_pair_count": 0, "same_type_pair_count": 0, "order_forbidden_pair_count": 0,
             "mod_two_forbidden_integral_pair_count": 0, "forbidden_pair_count": 0,
             "same_type_capacity_at_most_one_type_count": 0, "diagonal_parity_incompatible_type_count": 0,
             "verified_beta_type_count": 0}
    for current, parent in zip(profile["candidate"], selected):
        source_id = parent["source_id"]
        result["active_source_id"] = source_id
        assert current["complete"] and parent["complete"] and not parent["excluded"]
        for file_key, digest_key in (("ordinary_record_file", "ordinary_record_sha256"),
                                     ("old_norm_record_file", "old_norm_record_sha256")):
            assert current[file_key] == parent[file_key] and current[digest_key] == parent[digest_key]
            verify(parent[file_key], parent[digest_key])
            assert prior_audit["verified_input_sha256"][parent[file_key]] == parent[digest_key]
        ordinary = json.loads(raw[parent["ordinary_record_file"]])
        wrapper = json.loads(raw[parent["old_norm_record_file"]])
        norm = wrapper["candidate"]
        assert ordinary["complete"] and wrapper["complete"] and norm["complete"]
        assert wrapper["source_id"] == norm["source_id"] == source_id
        assert current["factor_polynomial_descending"] == parent["factor_polynomial_descending"]
        assert current["minimal_polynomial_descending"] == norm["minimal_polynomial_descending"]
        q = current["factor_polynomial_descending"][::-1]
        minimal = current["minimal_polynomial_descending"][::-1]
        assert all(type(value) is int for value in q + minimal) and q[-1] == minimal[-1] == 1
        degree, deletion_degree = len(q) - 1, len(minimal) - 2
        assert degree == parent["factor_degree"] and degree in (3, 4, 5)
        assert len(norm["factor_profile"]) == 1
        factor = norm["factor_profile"][0]["factor"]
        assert factor["polynomial_descending"] == current["factor_polynomial_descending"]
        assert factor["simple"] and factor["multiplicity"] == 1
        assert q != [5, 1]
        remaining = exact_quotient(exact_quotient(minimal, q), [5, 1])
        assert multiply(multiply([5, 1], q), remaining) == minimal
        assert minimal[0] % 2 == 0 and sum(minimal) % 2 == 0
        diagonal = minimal[1:]
        off_diagonal = [0] * (len(minimal) - 2)
        for exponent in range(2, len(minimal)):
            for power in range(exponent - 1):
                off_diagonal[power] += minimal[exponent]
        off_diagonal = trim(off_diagonal)
        assert current["off_diagonal_parity_polynomial_ascending"] == off_diagonal
        assert current["diagonal_parity_polynomial_ascending"] == diagonal
        assert parity(add(off_diagonal, diagonal)) == parity(multiply(q, remaining))
        target = parity_vector(remainder_mod_two(off_diagonal, q), degree)
        assert target == current["off_diagonal_parity_remainder_mod_q"]
        assert remainder_mod_two(diagonal, q) == remainder_mod_two(off_diagonal, q)
        assert current["diagonal_and_off_diagonal_parity_agree_mod_q"] is True
        q_gcd = gcd_mod_two(q)
        assert len(q_gcd) - 1 == current["factor_mod_two_gcd_with_derivative_degree"]
        union = parent["retained_union_deletion_index"]
        assert union == sorted(set(union))
        original = {index: reconstruct_h(ordinary["deck"][index], deletion_degree) for index in union}
        values = {index: mod(poly, q) for index, poly in original.items()}
        assert all(values.values())
        diagonal_checks = [{"deletion_index": index, "full_polynomial_parity_compatible": parity(original[index]) == parity(diagonal)}
                           for index in union]
        assert diagonal_checks == current["diagonal_parity_check"]
        assert all(check["full_polynomial_parity_compatible"] for check in diagonal_checks)
        expected_branches = [(old_branch, subbranch) for old_branch in parent["branch"]
                             for subbranch in old_branch["subbranch"]
                             if subbranch["configuration"]["status"] == "rationally feasible"]
        assert [(branch["old_joint_class_index"], branch["number_field_class_index"]) for branch in current["branch"]] == [
            (old_branch["old_joint_class_index"], subbranch["number_field_class_index"]) for old_branch, subbranch in expected_branches]
        checked_parent = {"source_id": source_id, "audit_complete": True, "factor_degree": degree,
                          "factor_mod_two_gcd_with_derivative_ascending": q_gcd,
                          "factor_mod_two_is_squarefree": len(q_gcd) == 1,
                          "off_diagonal_parity_remainder_mod_q": target,
                          "off_diagonal_sum_formula_verified": True,
                          "x_plus_five_factor_proves_self_parity_redundancy": True,
                          "full_diagonal_parity_checked_type_count": len(union), "branch": []}
        covered = []
        for saved, (old_branch, subbranch) in zip(current["branch"], expected_branches):
            class_index = subbranch["number_field_class_index"]
            group = old_branch["permitted_class_block"][class_index]
            allowed = subbranch["allowed_deletion_index"]
            assert old_branch["number_field_partition_certified"] and not old_branch["conservative_whole_branch_fallback"]
            assert old_branch["zero_deletion_index"] == saved["zero_deletion_index"] == []
            assert group["positive_deletion_index"] == allowed == saved["allowed_deletion_index"]
            assert allowed == sorted(set(allowed)) and set(allowed) <= set(union)
            representative = group["representative_deletion_index"]
            assert saved["representative_deletion_index"] == representative and representative in allowed
            root_source = {representative: None}
            beta = {representative: [1]}
            for position, comparison in enumerate(old_branch["comparison"]):
                index = comparison["deletion_index"]
                if (index in allowed and comparison["is_square_in_number_field"]
                        and comparison["representative_deletion_index"] == representative):
                    assert index not in root_source and comparison["independent_certificate_available"]
                    root_source[index] = position
                    beta[index] = field_vector(comparison["square_root_ascending_rational_coefficient"], degree)
            assert set(root_source) == set(allowed)
            assert saved["frozen_root_comparison_index"] == [[index, root_source[index]] for index in allowed]
            for index in allowed:
                assert mod(multiply(values[representative], multiply(beta[index], beta[index])), q) == values[index]
            expected_pairs = list(combinations_with_replacement(allowed, 2))
            assert [(pair["left_deletion_index"], pair["right_deletion_index"]) for pair in saved["pair"]] == expected_pairs
            assert len(expected_pairs) == len(allowed) * (len(allowed) + 1) // 2
            counters = {"unordered_pair_count_including_same_type": len(expected_pairs), "different_type_pair_count": 0,
                        "order_forbidden_pair_count": 0, "mod_two_forbidden_integral_pair_count": 0, "forbidden_pair_count": 0}
            capped = []
            same_type_count = 0
            for pair, (left, right) in zip(saved["pair"], expected_pairs):
                same_type = left == right
                assert pair["same_type_at_two_distinct_coordinates"] is same_type
                gamma = field_vector(pair["product_square_root_ascending_rational_coefficient"], degree)
                assert gamma
                assert mod(multiply(gamma, gamma), q) == mod(multiply(values[left], values[right]), q)
                if same_type:
                    assert gamma == values[left]
                    same_type_count += 1
                else:
                    counters["different_type_pair_count"] += 1
                first_noninteger = next((j for j, value in enumerate(gamma) if Fraction(value).denominator != 1), None)
                integral = first_noninteger is None
                actual_parity = parity_vector(remainder_mod_two(gamma, q), degree) if integral else None
                mismatch = next((j for j in range(degree) if actual_parity[j] != target[j]), None) if integral else None
                parity_ok = mismatch is None if integral else None
                compatible = integral and parity_ok
                assert pair["belongs_to_Z_theta"] is integral
                assert pair["first_noninteger_coefficient_index"] == first_noninteger
                assert pair["mod_two_coefficient"] == actual_parity and pair["mod_two_compatible"] is parity_ok
                assert pair["first_mod_two_mismatch_coefficient_index"] == mismatch
                assert pair["pair_compatible_with_order_and_mod_two"] is compatible
                counters["order_forbidden_pair_count"] += not integral
                counters["mod_two_forbidden_integral_pair_count"] += parity_ok is False
                counters["forbidden_pair_count"] += not compatible
                if same_type and not compatible:
                    capped.append(left)
            assert same_type_count == len(allowed)
            for key, value in counters.items():
                assert saved[key] == value
                total[key] += value
            assert capped == saved["same_type_capacity_at_most_one_deletion_index"] == []
            checked_parent["branch"].append({"old_joint_class_index": saved["old_joint_class_index"],
                                             "number_field_class_index": class_index,
                                             "allowed_type_count": len(allowed), "complete_pair_coverage_verified": True,
                                             "verified_beta_source_type_count": len(allowed),
                                             "same_type_pair_count": same_type_count,
                                             "same_type_capacity_at_most_one_deletion_index": capped, **counters})
            total["branch_count"] += 1
            total["same_type_pair_count"] += same_type_count
            total["same_type_capacity_at_most_one_type_count"] += len(capped)
            total["verified_beta_type_count"] += len(allowed)
            covered.extend(allowed)
        assert sorted(set(covered)) == union and len(covered) == len(union)
        total["type_count"] += len(union)
        total["diagonal_parity_incompatible_type_count"] += sum(not check["full_polynomial_parity_compatible"] for check in diagonal_checks)
        result["candidate"].append(checked_parent)
    assert total["branch_count"] == 20 and total["type_count"] == total["verified_beta_type_count"] == 226
    for key in ("unordered_pair_count_including_same_type", "different_type_pair_count", "order_forbidden_pair_count",
                "mod_two_forbidden_integral_pair_count", "forbidden_pair_count", "same_type_capacity_at_most_one_type_count",
                "diagonal_parity_incompatible_type_count"):
        assert total[key] == profile[key]
    assert total["unordered_pair_count_including_same_type"] == 1938 and total["different_type_pair_count"] == 1712
    assert total["same_type_pair_count"] == 226
    assert all(total[key] == 0 for key in ("order_forbidden_pair_count", "mod_two_forbidden_integral_pair_count", "forbidden_pair_count",
                                         "same_type_capacity_at_most_one_type_count", "diagonal_parity_incompatible_type_count"))
    result.update(total)
    result.update({"selected_source_id": source_ids, "selected_parent_count": 19,
                   "producer_cpu_seconds": profile["elapsed_cpu_seconds_including_import"],
                   "active_source_id": None, "audit_complete": True})


def main():
    destination = Path(__file__).with_suffix(".json")
    assert not destination.exists(), "Frozen audit output cannot be overwritten"
    result = {"audit_complete": False, "active_source_id": None, "candidate": [], "verified_input_sha256": {},
              "scope": "Frozen 19 field-screen survivors, 20 retained branches and 226 types; subsequent parallel exclusions do not change this scope",
              "cpu_limit_seconds_including_import": CPU_LIMIT,
              "imports_producer_sage_or_prior_audit": False, "new_square_root_decisions_used": False,
              "linear_programs_run": False, "graph_search_run": False, "integer_count_search_run": False,
              "parent_exclusions_decided": False,
              "gamma_certificate_method": "Direct exact gamma-squared congruence to h_i*h_j modulo original integer q",
              "gamma_sign_scope": "Each saved value is verified as one of the two square roots; its sign relative to the stored beta convention is immaterial for these order and mod-two checks",
              "h_reconstruction_method": "Integer scaled Horner recurrence in x-11",
              "off_diagonal_parity_method": "Independent coefficient sum: sum over l>=2 of m_l times (1+x+...+x^(l-2))",
              "mod_two_method": "Polynomial-list division in the complete F_2[x]/q quotient; no reduction to distinct roots",
              "order_definition": "Membership in original-variable Z[theta] means integer canonical power-basis coefficients, independently of maximality",
              "same_type_semantics": "Repeated deletion type at two distinct coordinates; a failing self-type pair would only impose count at most one",
              "self_parity_redundancy": "Every selected h has full diagonal parity d. The other minimal factor contains x+5, so c+d vanishes modulo q and 2; therefore all self-type pairs must pass."}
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
