"""Check only frozen pair roots against the proved Euler mod-four cosets.

No new square roots, graph search, clique search, LP, or parent exclusion.
The configured CPU cap is not a measured CPU usage estimate.
"""

import resource
import signal


def total_cpu():
    usage = resource.getrusage(resource.RUSAGE_SELF)
    return usage.ru_utime + usage.ru_stime


CPU_LIMIT_SECONDS = 1.5


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired


OLD_HANDLER = signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(CPU_LIMIT_SECONDS - total_cpu(), 0.001))

from hashlib import sha256
import json
from math import gcd
from pathlib import Path


WORK = Path(__file__).resolve().parent
EXPECTED = {
    "spectral_number_field_pair_mod4.md": "206afb2bb50fc6a51f851daf03f2b66b356329daf1b1256e7883614f66e7e2df",
    "spectral_number_field_pair_order_profile.py": "b0dae50d2ae9277a05e093acdfa79dd39c1dfbadf129ae2d3bf9da96c8ef2419",
    "spectral_number_field_pair_order_profile.json": "4d6b48eaffd3bd76380680e41981a41718587d9470d7f8fc04ee6d69193947db",
    "spectral_number_field_pair_order_audit.py": "470191d4c331c900fdccbabb2109c0e2101c9df0e3ddde1edd956522f3a4e555",
    "spectral_number_field_pair_order_audit.json": "a44fdfca7d7c9095b8b929c90974408a0159d842908856246404270ee6525565",
}


def trim(poly):
    while len(poly) > 1 and poly[-1] == 0:
        poly.pop()
    return poly


def remainder(poly, q):
    """Canonical integer remainder; the divisor is monic."""
    assert q[-1] == 1
    answer = list(poly)
    for top in range(len(answer) - 1, len(q) - 2, -1):
        coefficient = answer[top]
        for j, value in enumerate(q):
            answer[top - len(q) + 1 + j] -= coefficient * value
    degree = len(q) - 1
    return (answer[:degree] + [0] * degree)[:degree]


def cosets(minimal, q):
    """Here b_j is the coefficient tail minimal[j+1:]."""
    degree = len(minimal) - 1
    odd = [0] * (degree - 1)
    constant = [0] * (degree - 1)
    for j in range(1, degree):
        b_j = minimal[j + 1:]
        if j % 2:
            for k, value in enumerate(b_j):
                odd[k] += value
        weight = 1 if j >= 2 and j % 2 == 0 else 2 if j >= 3 and j % 2 else 0
        for k, value in enumerate(b_j):
            constant[k] += weight * value
    return trim(odd), trim(constant), [x % 4 for x in remainder(odd, q)], [x % 4 for x in remainder(constant, q)]


def run(result):
    raw = {name: (WORK / name).read_bytes() for name in EXPECTED}
    assert {name: sha256(data).hexdigest() for name, data in raw.items()} == EXPECTED
    source = json.loads(raw["spectral_number_field_pair_order_profile.json"])
    audit = json.loads(raw["spectral_number_field_pair_order_audit.json"])
    assert source["assessment_complete"] and audit["audit_complete"]
    assert source["selected_source_id"] == audit["selected_source_id"]
    assert source["completed_source_id"] == source["selected_source_id"] and not source["pending_source_id"]
    assert source["unordered_pair_count_including_same_type"] == audit["unordered_pair_count_including_same_type"] == 1938
    assert source["selected_parent_count"] == audit["selected_parent_count"] == 19
    assert source["selected_branch_count"] == audit["branch_count"] == 20
    assert source["selected_union_type_count"] == audit["type_count"] == 226
    assert audit["verified_input_sha256"]["spectral_number_field_pair_order_profile.json"] == EXPECTED["spectral_number_field_pair_order_profile.json"]
    result["selected_source_id"] = source["selected_source_id"]
    for parent in source["candidate"]:
        result["active_source_id"] = parent["source_id"]
        minimal = list(reversed(parent["minimal_polynomial_descending"]))
        q = list(reversed(parent["factor_polynomial_descending"]))
        assert all(type(x) is int for x in minimal + q) and minimal[-1] == q[-1] == 1
        assert not any(remainder(minimal, q))
        degree = len(q) - 1
        odd, constant, a_mod, d_mod = cosets(minimal, q)
        positive = [(d + a) % 4 for a, d in zip(a_mod, d_mod)]
        negative = [(d - a) % 4 for a, d in zip(a_mod, d_mod)]
        target = {1: positive, -1: negative}
        allowed_cosets = sorted({tuple(sign * value % 4 for value in target[edge])
                                 for sign in [1, -1] for edge in [1, -1]})
        assert all([value % 2 for value in row] == parent["off_diagonal_parity_remainder_mod_q"]
                   for row in allowed_cosets)
        branches = []
        for branch in parent["branch"]:
            allowed = branch["allowed_deletion_index"]
            expected_pairs = [(left, right) for position, left in enumerate(allowed) for right in allowed[position:]]
            assert [(row["left_deletion_index"], row["right_deletion_index"]) for row in branch["pair"]] == expected_pairs
            pairs = []
            for old_pair in branch["pair"]:
                root = old_pair["product_square_root_ascending_rational_coefficient"]
                assert len(root) == degree
                assert all(type(a) is type(b) is int and b > 0 and gcd(a, b) == 1 for a, b in root)
                integral = all(b == 1 for a, b in root)
                assert integral == old_pair["belongs_to_Z_theta"]
                residue = [a % 4 for a, b in root] if integral else None
                matching = [[sign, edge] for sign in [1, -1] for edge in [1, -1]
                            if integral and [sign * a % 4 for a, b in root] == target[edge]]
                compatible = bool(matching) if integral else None
                combined = integral and bool(compatible)
                old_compatible = old_pair["pair_compatible_with_order_and_mod_two"]
                assert not combined or old_compatible
                pairs.append({
                    "left_deletion_index": old_pair["left_deletion_index"],
                    "right_deletion_index": old_pair["right_deletion_index"],
                    "same_type_at_two_distinct_coordinates": old_pair["same_type_at_two_distinct_coordinates"],
                    "product_square_root_ascending_rational_coefficient": root,
                    "belongs_to_Z_theta": integral,
                    "previous_order_and_mod_two_compatible": old_compatible,
                    "mod_four_coefficient": residue,
                    "matching_root_sign_and_Seidel_entry_sign": matching,
                    "mod_four_compatible": compatible,
                    "pair_compatible_with_order_and_mod_four": combined,
                    "newly_forbidden_by_mod_four": old_compatible and not combined,
                })
            capped = [row["left_deletion_index"] for row in pairs
                      if row["same_type_at_two_distinct_coordinates"] and not row["pair_compatible_with_order_and_mod_four"]]
            branches.append({
                "old_joint_class_index": branch["old_joint_class_index"],
                "number_field_class_index": branch["number_field_class_index"],
                "representative_deletion_index": branch["representative_deletion_index"],
                "allowed_deletion_index": allowed,
                "zero_deletion_index": branch["zero_deletion_index"],
                "pair": pairs,
                "unordered_pair_count_including_same_type": len(pairs),
                "mod_four_forbidden_integral_pair_count": sum(row["mod_four_compatible"] is False for row in pairs),
                "newly_forbidden_pair_count": sum(row["newly_forbidden_by_mod_four"] for row in pairs),
                "newly_forbidden_different_type_pair_count": sum(row["newly_forbidden_by_mod_four"] and not row["same_type_at_two_distinct_coordinates"] for row in pairs),
                "same_type_capacity_at_most_one_deletion_index": capped,
            })
        result["candidate"].append({
            "source_id": parent["source_id"], "complete": True,
            "ordinary_record_file": parent["ordinary_record_file"],
            "ordinary_record_sha256": parent["ordinary_record_sha256"],
            "old_norm_record_file": parent["old_norm_record_file"],
            "old_norm_record_sha256": parent["old_norm_record_sha256"],
            "factor_polynomial_descending": parent["factor_polynomial_descending"],
            "minimal_polynomial_descending": parent["minimal_polynomial_descending"],
            "A_polynomial_ascending": odd, "D_polynomial_ascending": constant,
            "A_remainder_mod_q_and_four": a_mod, "D_remainder_mod_q_and_four": d_mod,
            "target_for_positive_Seidel_entry": positive,
            "target_for_negative_Seidel_entry": negative,
            "allowed_unsigned_root_mod_four_coset": allowed_cosets,
            "branch": branches,
        })
    for name, digest in EXPECTED.items():
        assert sha256((WORK / name).read_bytes()).hexdigest() == digest
    result["assessment_complete"] = True
    result["active_source_id"] = None


def main():
    destination = Path(__file__).with_suffix(".json")
    assert not destination.exists(), "A completed artifact must not be overwritten"
    result = {
        "scope": "Only the 19 frozen pair-order parents, 20 branches, 226 types, and all 1938 saved pair roots",
        "assessment_complete": False, "active_source_id": None, "candidate": [],
        "input_sha256": EXPECTED, "producer_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "configured_cpu_limit_seconds_including_import": CPU_LIMIT_SECONDS,
        "timing_method": "RUSAGE_SELF user plus system CPU from process creation; external time also measures process completion",
        "new_square_root_decisions_used": False, "linear_programs_run": False,
        "graph_search_run": False, "maximal_clique_search_run": False,
        "integer_count_search_run": False, "parent_exclusions_decided": False,
        "new_parent_exclusions_claimed": [],
        "root_sign_scope": "Each pair independently tests both signs; no globally consistent sign realization is claimed",
        "same_type_semantics": "A failing off-diagonal pair of equal deletion types only imposes multiplicity at most one",
    }
    try:
        run(result)
    except BudgetExpired:
        result["interrupted_by_cpu_limit"] = True
    branches = [branch for parent in result["candidate"] for branch in parent["branch"]]
    result["completed_source_id"] = [parent["source_id"] for parent in result["candidate"]]
    result["pending_source_id"] = [sid for sid in result.get("selected_source_id", []) if sid not in result["completed_source_id"]]
    result["completed_parent_count"] = len(result["candidate"])
    result["completed_branch_count"] = len(branches)
    result["completed_type_count"] = sum(len(branch["allowed_deletion_index"]) for branch in branches)
    for key in ["unordered_pair_count_including_same_type", "mod_four_forbidden_integral_pair_count", "newly_forbidden_pair_count", "newly_forbidden_different_type_pair_count"]:
        result[key] = sum(branch[key] for branch in branches)
    result["same_type_capacity_at_most_one_type_count"] = sum(len(branch["same_type_capacity_at_most_one_deletion_index"]) for branch in branches)
    if result["assessment_complete"]:
        assert result["completed_source_id"] == result["selected_source_id"] and not result["pending_source_id"]
        assert (result["completed_parent_count"], result["completed_branch_count"], result["completed_type_count"],
                result["unordered_pair_count_including_same_type"]) == (19, 20, 226, 1938)
    result["process_cpu_seconds_including_import_before_result_write"] = total_cpu()
    destination.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ["candidate", "input_sha256"]}, indent=2))
    print("MEASURED_RUSAGE_CPU_AFTER_RESULT_WRITE", total_cpu())


if __name__ == "__main__":
    try:
        main()
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, OLD_HANDLER)
