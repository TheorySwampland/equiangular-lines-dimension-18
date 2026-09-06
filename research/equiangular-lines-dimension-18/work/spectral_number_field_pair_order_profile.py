"""Only order and mod-two pair obstructions on the 19 field survivors.

All square roots are reconstructed from frozen rational-polynomial witnesses.
No Sage, new square-root decision, LP, graph search or parent exclusion is used.
Pairs with equal deletion types mean two distinct matrix coordinates.
"""

import time

STARTED_CPU = time.process_time()

import signal

CPU_LIMIT = 6.0


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired


OLD_HANDLER = signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(CPU_LIMIT - (time.process_time() - STARTED_CPU), 0.001))

from fractions import Fraction
import hashlib
import json
from math import comb, gcd
from pathlib import Path


def trim(poly):
    poly = list(poly)
    while poly and poly[-1] == 0:
        poly.pop()
    return poly


def multiply(left, right):
    if not left or not right:
        return []
    answer = [Fraction(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            answer[i + j] += a * b
    return trim(answer)


def divide(poly, divisor):
    remainder = trim([Fraction(value) for value in poly])
    quotient = [Fraction(0)] * max(0, len(remainder) - len(divisor) + 1)
    while len(remainder) >= len(divisor):
        shift = len(remainder) - len(divisor)
        leading = remainder[-1] / divisor[-1]
        quotient[shift] += leading
        for j, coefficient in enumerate(divisor):
            remainder[shift + j] -= leading * coefficient
        remainder = trim(remainder)
    return trim(quotient), remainder


def mod(poly, q):
    return divide(poly, q)[1]


def exact_quotient(poly, q):
    quotient, remainder = divide(poly, q)
    assert not remainder
    return quotient


def vector(poly, degree):
    return [[poly[i].numerator, poly[i].denominator] if i < len(poly) else [0, 1]
            for i in range(degree)]


def unvector(poly, degree):
    assert len(poly) == degree
    assert all(type(a) is int and type(b) is int and b > 0 and gcd(a, b) == 1 for a, b in poly)
    return trim([Fraction(a, b) for a, b in poly])


def original_polynomial(descending, degree):
    assert len(descending) == degree + 1 and descending[0] == 1
    result = [Fraction(0)] * (degree + 1)
    for j, coefficient in enumerate(reversed(descending)):
        assert type(coefficient) is int
        for k in range(j + 1):
            result[k] += coefficient * 2 ** (degree - j) * comb(j, k) * (-11) ** (j - k)
    assert result[-1] == 1
    return result


def integral_parity(poly, degree):
    assert all(value.denominator == 1 for value in poly)
    return [int(poly[i]) % 2 if i < len(poly) else 0 for i in range(degree)]


def mod_two_gcd_degree(q):
    bits = sum((int(value) % 2) << j for j, value in enumerate(q))
    derivative = sum(((bits >> j) & 1) << (j - 1) for j in range(1, len(q), 2))
    left, right = bits, derivative
    while right:
        remainder = left
        while remainder.bit_length() >= right.bit_length():
            remainder ^= right << (remainder.bit_length() - right.bit_length())
        left, right = right, remainder
    return left.bit_length() - 1


def run(result):
    work = Path(__file__).parent
    expected = {
        "spectral_number_field_squareclass_screen.md": "4248d6d44ae3f48e45b487c0c52a8f68c7da8980cc92ad1995fe4ff5b15460a5",
        "spectral_number_field_squareclass_screen.py": "a1ce0ed87b0300c2e492ba7ab473c79c723cd6821634a9f5f41b0aedb0b17367",
        "spectral_number_field_squareclass_screen_profile.json": "ca3fb58fa43964bf0ffdf4961017ac5c6cacfe70a21f46c032b1278c1355d266",
        "spectral_number_field_squareclass_screen.json": "d48d591fb9504d5559689b48e733624f40d2d3be566bd6a2c1f45d2f2cdb2ce3",
        "spectral_number_field_squareclass_screen_audit.py": "43cd567cadef8d14a2951142520b3370dee6e4929e70cb7da3bbfe382346cfee",
        "spectral_number_field_squareclass_screen_audit.json": "6a75309beffd73b095daadc218515843e01a31f635f44cfccc838acc9220a311",
    }
    raw = {name: (work / name).read_bytes() for name in expected}
    assert {name: hashlib.sha256(data).hexdigest() for name, data in raw.items()} == expected
    result["input_sha256"].update(expected)
    screen = json.loads(raw["spectral_number_field_squareclass_screen.json"])
    audit = json.loads(raw["spectral_number_field_squareclass_screen_audit.json"])
    assert screen["assessment_complete"] and audit["audit_complete"]
    assert screen["retained_source_id"] == audit["retained_source_id"] and len(screen["retained_source_id"]) == 19
    assert screen["rational_witness_count"] == audit["rational_witness_count"] == 20
    assert screen["retained_union_type_count"] == audit["retained_union_type_count"] == 226
    assert audit["verified_input_sha256"]["spectral_number_field_squareclass_screen.json"] == expected["spectral_number_field_squareclass_screen.json"]
    selected = [row for row in screen["candidate"] if not row["excluded"]]
    result["selected_source_id"] = [row["source_id"] for row in selected]
    result["selected_parent_count"] = 19
    result["selected_branch_count"] = 20
    result["selected_union_type_count"] = 226
    for parent in selected:
        source_id = parent["source_id"]
        result["active_source_id"] = source_id
        started = time.process_time()
        for file_key, hash_key in (("ordinary_record_file", "ordinary_record_sha256"),
                                   ("old_norm_record_file", "old_norm_record_sha256")):
            name, digest = parent[file_key], parent[hash_key]
            data = (work / name).read_bytes()
            assert hashlib.sha256(data).hexdigest() == digest == audit["verified_input_sha256"][name]
            raw[name] = data
            result["input_sha256"][name] = digest
        ordinary = json.loads(raw[parent["ordinary_record_file"]])
        old_norm = json.loads(raw[parent["old_norm_record_file"]])["candidate"]
        assert ordinary["complete"] and old_norm["complete"] and old_norm["source_id"] == source_id
        minimal = [Fraction(value) for value in reversed(old_norm["minimal_polynomial_descending"])]
        q = [Fraction(value) for value in reversed(parent["factor_polynomial_descending"])]
        degree, deletion_degree = len(q) - 1, len(minimal) - 2
        assert q[-1] == minimal[-1] == 1 and degree == parent["factor_degree"]
        assert mod(minimal, q) == []
        other_factor = exact_quotient(minimal, q)
        assert mod(other_factor, [5, 1]) == []
        diagonal_polynomial = minimal[1:]
        numerator_at_one = minimal[:]
        numerator_at_one[0] -= sum(minimal)
        divided_at_one = exact_quotient(numerator_at_one, [-1, 1])
        parity_polynomial = trim([divided_at_one[i] - diagonal_polynomial[i]
                                  for i in range(len(diagonal_polynomial))])
        parity_remainder = mod(parity_polynomial, q)
        parity_target = integral_parity(parity_remainder, degree)
        diagonal_remainder = mod(diagonal_polynomial, q)
        assert integral_parity(diagonal_remainder, degree) == parity_target
        h = {index: original_polynomial(ordinary["deck"][index], deletion_degree)
             for index in parent["retained_union_deletion_index"]}
        values = {index: mod(poly, q) for index, poly in h.items()}
        assert all(values.values())
        diagonal_checks = [{"deletion_index": index,
                            "full_polynomial_parity_compatible": integral_parity(h[index], deletion_degree + 1)
                            == integral_parity(diagonal_polynomial, deletion_degree + 1)} for index in sorted(h)]
        branches = []
        for old_branch in parent["branch"]:
            for subbranch in old_branch["subbranch"]:
                if subbranch["configuration"]["status"] != "rationally feasible":
                    continue
                class_index = subbranch["number_field_class_index"]
                group = old_branch["permitted_class_block"][class_index]
                allowed = subbranch["allowed_deletion_index"]
                assert old_branch["number_field_partition_certified"] and not old_branch["conservative_whole_branch_fallback"]
                assert old_branch["zero_deletion_index"] == []
                assert group["positive_deletion_index"] == allowed
                representative = group["representative_deletion_index"]
                beta = {representative: [Fraction(1)]}
                root_source = {representative: None}
                for position, comparison in enumerate(old_branch["comparison"]):
                    index = comparison["deletion_index"]
                    if (comparison["is_square_in_number_field"] and index in allowed
                            and comparison["representative_deletion_index"] == representative):
                        assert index not in beta
                        beta[index] = unvector(comparison["square_root_ascending_rational_coefficient"], degree)
                        root_source[index] = position
                assert set(beta) == set(allowed)
                for index in allowed:
                    assert mod(multiply(values[representative], multiply(beta[index], beta[index])), q) == values[index]
                partial = {index: mod(multiply(values[representative], beta[index]), q) for index in allowed}
                pairs = []
                for left_position, left in enumerate(allowed):
                    for right in allowed[left_position:]:
                        gamma = mod(multiply(partial[left], beta[right]), q)
                        assert gamma
                        assert mod(multiply(gamma, gamma), q) == mod(multiply(values[left], values[right]), q)
                        if left == right:
                            assert gamma == values[left]
                        noninteger = next((j for j, value in enumerate(gamma) if value.denominator != 1), None)
                        integral = noninteger is None
                        parity = integral_parity(gamma, degree) if integral else None
                        mismatch = next((j for j in range(degree) if parity[j] != parity_target[j]), None) if integral else None
                        compatible = integral and mismatch is None
                        pairs.append({"left_deletion_index": left, "right_deletion_index": right,
                                      "same_type_at_two_distinct_coordinates": left == right,
                                      "product_square_root_ascending_rational_coefficient": vector(gamma, degree),
                                      "belongs_to_Z_theta": integral,
                                      "first_noninteger_coefficient_index": noninteger,
                                      "mod_two_coefficient": parity,
                                      "mod_two_compatible": mismatch is None if integral else None,
                                      "first_mod_two_mismatch_coefficient_index": mismatch,
                                      "pair_compatible_with_order_and_mod_two": compatible})
                branches.append({"old_joint_class_index": old_branch["old_joint_class_index"],
                                 "number_field_class_index": class_index,
                                 "representative_deletion_index": representative,
                                 "allowed_deletion_index": allowed, "zero_deletion_index": [],
                                 "frozen_root_comparison_index": [[index, root_source[index]] for index in allowed],
                                 "pair": pairs,
                                 "unordered_pair_count_including_same_type": len(pairs),
                                 "different_type_pair_count": sum(not pair["same_type_at_two_distinct_coordinates"] for pair in pairs),
                                 "order_forbidden_pair_count": sum(not pair["belongs_to_Z_theta"] for pair in pairs),
                                 "mod_two_forbidden_integral_pair_count": sum(pair["mod_two_compatible"] is False for pair in pairs),
                                 "forbidden_pair_count": sum(not pair["pair_compatible_with_order_and_mod_two"] for pair in pairs),
                                 "same_type_capacity_at_most_one_deletion_index": [pair["left_deletion_index"] for pair in pairs
                                    if pair["same_type_at_two_distinct_coordinates"] and not pair["pair_compatible_with_order_and_mod_two"]]})
        assert sorted({index for branch in branches for index in branch["allowed_deletion_index"]}) == parent["retained_union_deletion_index"]
        result["candidate"].append({"source_id": source_id, "complete": True,
                                    "ordinary_record_file": parent["ordinary_record_file"],
                                    "ordinary_record_sha256": parent["ordinary_record_sha256"],
                                    "old_norm_record_file": parent["old_norm_record_file"],
                                    "old_norm_record_sha256": parent["old_norm_record_sha256"],
                                    "factor_polynomial_descending": parent["factor_polynomial_descending"],
                                    "minimal_polynomial_descending": old_norm["minimal_polynomial_descending"],
                                    "factor_mod_two_gcd_with_derivative_degree": mod_two_gcd_degree(q),
                                    "off_diagonal_parity_polynomial_ascending": [int(value) for value in parity_polynomial],
                                    "off_diagonal_parity_remainder_mod_q": parity_target,
                                    "diagonal_parity_polynomial_ascending": [int(value) for value in diagonal_polynomial],
                                    "diagonal_parity_check": diagonal_checks,
                                    "diagonal_and_off_diagonal_parity_agree_mod_q": True,
                                    "branch": branches,
                                    "elapsed_cpu_seconds": time.process_time() - started})
    assert len(result["candidate"]) == 19
    assert sum(len(row["branch"]) for row in result["candidate"]) == 20
    assert sum(len(row["diagonal_parity_check"]) for row in result["candidate"]) == 226
    result["active_source_id"] = None
    result["assessment_complete"] = True


def main():
    destination = Path(__file__).with_suffix(".json")
    assert not destination.exists(), "Frozen output cannot be overwritten"
    result = {"scope": "Only 19 frozen field-screen survivors, their 20 retained branches and 226 allowed types",
              "assessment_complete": False, "active_source_id": None, "candidate": [], "input_sha256": {},
              "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "cpu_limit_seconds_including_import": CPU_LIMIT,
              "uses_sage_or_new_square_root_decisions": False,
              "linear_programs_run": False, "graph_search_run": False,
              "integer_count_search_run": False, "parent_exclusions_decided": False,
              "pair_root_method": "Frozen beta_i certificates give gamma_ij=h_rep*beta_i*beta_j modulo original-variable q",
              "order_definition": "Z[theta], original integer eigenvalue variable theta; not the maximal order or normalized-variable order",
              "mod_two_definition": "Full canonical remainder in F_2[x]/(q mod 2), including nilpotents",
              "same_type_pair_semantics": "Two different matrix coordinates with equal deletion type, not a matrix diagonal entry"}
    try:
        run(result)
    except BudgetExpired:
        result["interrupted_by_cpu_limit"] = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, OLD_HANDLER)
    branches = [branch for row in result["candidate"] for branch in row["branch"]]
    result["completed_parent_count"] = len(result["candidate"])
    result["completed_branch_count"] = len(branches)
    result["completed_source_id"] = [row["source_id"] for row in result["candidate"]]
    result["pending_source_id"] = [source_id for source_id in result.get("selected_source_id", [])
                                   if source_id not in result["completed_source_id"]]
    for key in ("unordered_pair_count_including_same_type", "different_type_pair_count", "order_forbidden_pair_count",
                "mod_two_forbidden_integral_pair_count", "forbidden_pair_count"):
        result[key] = sum(branch[key] for branch in branches)
    result["same_type_capacity_at_most_one_type_count"] = sum(len(branch["same_type_capacity_at_most_one_deletion_index"]) for branch in branches)
    result["diagonal_parity_incompatible_type_count"] = sum(not check["full_polynomial_parity_compatible"]
        for row in result["candidate"] for check in row["diagonal_parity_check"])
    result["elapsed_cpu_seconds_including_import"] = time.process_time() - STARTED_CPU
    destination.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("candidate", "input_sha256")}, indent=2))
    for row in result["candidate"]:
        print("PARENT", row["source_id"], [(b["old_joint_class_index"], len(b["allowed_deletion_index"]),
              b["order_forbidden_pair_count"], b["mod_two_forbidden_integral_pair_count"],
              len(b["same_type_capacity_at_most_one_deletion_index"])) for b in row["branch"]])


if __name__ == "__main__":
    main()
