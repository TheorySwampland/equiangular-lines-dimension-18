"""Independently audit the frozen Euler mod-four pair profile.

Only saved roots are reduced.  The lower frozen audit certifies their squares.
No producer imports, root decisions, LP, graph search, or parent exclusions.
"""

import resource
import signal


def process_cpu():
    usage = resource.getrusage(resource.RUSAGE_SELF)
    return usage.ru_utime + usage.ru_stime


CPU_LIMIT_SECONDS = 1.5


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired


OLD_HANDLER = signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(CPU_LIMIT_SECONDS - process_cpu(), 0.001))

import hashlib
import json
from pathlib import Path


WORK = Path(__file__).resolve().parent
EXPECTED = {
    "spectral_number_field_pair_mod4.md": "206afb2bb50fc6a51f851daf03f2b66b356329daf1b1256e7883614f66e7e2df",
    "spectral_number_field_pair_order_profile.py": "b0dae50d2ae9277a05e093acdfa79dd39c1dfbadf129ae2d3bf9da96c8ef2419",
    "spectral_number_field_pair_order_profile.json": "4d6b48eaffd3bd76380680e41981a41718587d9470d7f8fc04ee6d69193947db",
    "spectral_number_field_pair_order_audit.py": "470191d4c331c900fdccbabb2109c0e2101c9df0e3ddde1edd956522f3a4e555",
    "spectral_number_field_pair_order_audit.json": "a44fdfca7d7c9095b8b929c90974408a0159d842908856246404270ee6525565",
    "spectral_number_field_pair_mod4_profile.py": "61fdfb813220c833921a9fb3f9cf65fe5fb8e744b975e3cafda84bf5b4312ff3",
    "spectral_number_field_pair_mod4_profile.json": "45d72b2d1cc901a4946d657480877340afee586206cd2ef54572b6a88212fad1",
}
SOURCE_IDS = [41, 60, 126, 111, 181, 103, 168, 69, 82, 94,
              237, 174, 1519, 447, 660, 230, 258, 256, 510]
PAIR_COUNT_KEY = "unordered_pair_count_including_same_type"
COUNT_KEYS = [PAIR_COUNT_KEY, "mod_four_forbidden_integral_pair_count",
              "newly_forbidden_pair_count", "newly_forbidden_different_type_pair_count"]


def horner_remainder(coefficient, q, modulus=None):
    """Multiply by x inside the full monic quotient; retain nilpotents."""
    degree = len(q) - 1
    assert degree > 0 and q[-1] == 1
    value = [0] * degree
    for entry in reversed(coefficient):
        leading = value[-1]
        shifted = [entry] + value[:-1]
        value = [shifted[j] - leading * q[j] for j in range(degree)]
        if modulus is not None:
            value = [entry % modulus for entry in value]
    return value


def independent_polynomial_sums(minimal):
    """Expand each monomial m_k*x^k as sum x^(k-1-j)*S^j."""
    degree = len(minimal) - 1
    a = [0] * (degree - 1)
    d = [0] * (degree - 1)
    for k in range(2, degree + 1):
        for j in range(1, k):
            exponent = k - 1 - j
            if j % 2:
                a[exponent] += minimal[k]
            if j >= 2:
                d[exponent] += minimal[k] * (1 if j % 2 == 0 else 2)
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    while len(d) > 1 and d[-1] == 0:
        d.pop()
    return a, d


def branch_key(branch):
    return branch["old_joint_class_index"], branch["number_field_class_index"]


def run(result):
    raw = {}
    for name, expected in EXPECTED.items():
        raw[name] = (WORK / name).read_bytes()
        assert hashlib.sha256(raw[name]).hexdigest() == expected, name
    lower = json.loads(raw["spectral_number_field_pair_order_profile.json"])
    lower_audit = json.loads(raw["spectral_number_field_pair_order_audit.json"])
    author = json.loads(raw["spectral_number_field_pair_mod4_profile.json"])
    assert lower["assessment_complete"] and lower_audit["audit_complete"]
    assert author["assessment_complete"] and author["active_source_id"] is None
    assert lower["producer_sha256"] == EXPECTED["spectral_number_field_pair_order_profile.py"]
    assert lower_audit["auditor_sha256"] == EXPECTED["spectral_number_field_pair_order_audit.py"]
    assert author["producer_sha256"] == EXPECTED["spectral_number_field_pair_mod4_profile.py"]
    assert author["input_sha256"] == {k: EXPECTED[k] for k in EXPECTED if "mod4_profile" not in k}
    for document in (lower, lower_audit, author):
        assert document["selected_source_id"] == SOURCE_IDS
        assert [row["source_id"] for row in document["candidate"]] == SOURCE_IDS
    for document in (lower, author):
        assert document["completed_source_id"] == SOURCE_IDS and not document["pending_source_id"]
    assert (lower["selected_parent_count"], lower["selected_branch_count"],
            lower["selected_union_type_count"], lower[PAIR_COUNT_KEY]) == (19, 20, 226, 1938)
    assert (lower_audit["selected_parent_count"], lower_audit["branch_count"],
            lower_audit["type_count"], lower_audit[PAIR_COUNT_KEY],
            lower_audit["different_type_pair_count"], lower_audit["same_type_pair_count"]) == (19, 20, 226, 1938, 1712, 226)
    for flag in ("new_square_root_decisions_used", "linear_programs_run", "graph_search_run",
                 "maximal_clique_search_run", "integer_count_search_run", "parent_exclusions_decided"):
        assert author[flag] is False, flag
    assert author["new_parent_exclusions_claimed"] == []
    verified = dict(EXPECTED)
    for name, digest in lower["input_sha256"].items():
        assert lower_audit["verified_input_sha256"][name] == digest
        assert hashlib.sha256((WORK / name).read_bytes()).hexdigest() == digest, name
        verified[name] = digest
    assert lower_audit["verified_input_sha256"] == {
        "spectral_number_field_pair_order_profile.py": EXPECTED["spectral_number_field_pair_order_profile.py"],
        "spectral_number_field_pair_order_profile.json": EXPECTED["spectral_number_field_pair_order_profile.json"],
        **lower["input_sha256"],
    }
    result["verified_input_sha256"] = verified
    total = {key: 0 for key in COUNT_KEYS}
    total_types = total_branches = self_pairs = zero_roots = 0
    total_caps = 0
    for old, new, old_audit in zip(lower["candidate"], author["candidate"], lower_audit["candidate"]):
        result["active_source_id"] = old["source_id"]
        assert old["complete"] and old_audit["audit_complete"]
        for field in ("ordinary_record", "old_norm_record"):
            assert verified[old[field + "_file"]] == old[field + "_sha256"]
        q = old["factor_polynomial_descending"][::-1]
        minimal = old["minimal_polynomial_descending"][::-1]
        assert all(type(entry) is int for entry in q + minimal)
        assert q[-1] == minimal[-1] == 1 and not any(horner_remainder(minimal, q))
        a, d = independent_polynomial_sums(minimal)
        a_mod = horner_remainder(a, q, 4)
        d_mod = horner_remainder(d, q, 4)
        targets = {edge: [(y + edge * x) % 4 for x, y in zip(a_mod, d_mod)] for edge in (1, -1)}
        cosets = sorted(set(tuple(sign * value % 4 for value in targets[edge])
                            for edge in (1, -1) for sign in (1, -1)))
        assert all([value % 2 for value in row] == old["off_diagonal_parity_remainder_mod_q"] for row in cosets)
        assert len(old["branch"]) == len(new["branch"]) == len(old_audit["branch"])
        assert len({branch_key(branch) for branch in old["branch"]}) == len(old["branch"])
        rebuilt_branches = []
        audited_branches = []
        for source_branch, target_branch, certified_branch in zip(old["branch"], new["branch"], old_audit["branch"]):
            assert branch_key(source_branch) == branch_key(target_branch) == branch_key(certified_branch)
            assert certified_branch["complete_pair_coverage_verified"]
            allowed = source_branch["allowed_deletion_index"]
            assert allowed == sorted(set(allowed)) and all(type(index) is int for index in allowed)
            coverage = [(i, j) for i in allowed for j in allowed if i <= j]
            assert [(pair["left_deletion_index"], pair["right_deletion_index"]) for pair in source_branch["pair"]] == coverage
            rebuilt_pairs = []
            for saved in source_branch["pair"]:
                left, right = saved["left_deletion_index"], saved["right_deletion_index"]
                equal_type = left == right
                assert saved["same_type_at_two_distinct_coordinates"] is equal_type
                root = saved["product_square_root_ascending_rational_coefficient"]
                assert len(root) == len(q) - 1
                assert all(len(entry) == 2 and type(entry[0]) is type(entry[1]) is int and entry[1] == 1 for entry in root)
                assert saved["belongs_to_Z_theta"] and saved["mod_two_compatible"]
                assert saved["pair_compatible_with_order_and_mod_two"]
                residue = [entry[0] % 4 for entry in root]
                matching = []
                for sign in (1, -1):
                    signed = [sign * entry % 4 for entry in residue]
                    for edge in (1, -1):
                        if signed == targets[edge]:
                            matching.append([sign, edge])
                compatible = len(matching) != 0
                rebuilt_pairs.append({
                    "left_deletion_index": left, "right_deletion_index": right,
                    "same_type_at_two_distinct_coordinates": equal_type,
                    "product_square_root_ascending_rational_coefficient": root,
                    "belongs_to_Z_theta": True,
                    "previous_order_and_mod_two_compatible": True,
                    "mod_four_coefficient": residue,
                    "matching_root_sign_and_Seidel_entry_sign": matching,
                    "mod_four_compatible": compatible,
                    "pair_compatible_with_order_and_mod_four": compatible,
                    "newly_forbidden_by_mod_four": not compatible,
                })
                self_pairs += equal_type
                zero_roots += not any(entry[0] for entry in root)
            caps = [row["left_deletion_index"] for row in rebuilt_pairs
                    if row["same_type_at_two_distinct_coordinates"] and not row["mod_four_compatible"]]
            forbidden = sum(not row["mod_four_compatible"] for row in rebuilt_pairs)
            forbidden_different = sum(not row["mod_four_compatible"] and not row["same_type_at_two_distinct_coordinates"] for row in rebuilt_pairs)
            rebuilt_branch = {key: source_branch[key] for key in (
                "old_joint_class_index", "number_field_class_index", "representative_deletion_index",
                "allowed_deletion_index", "zero_deletion_index")}
            rebuilt_branch.update({
                "pair": rebuilt_pairs, PAIR_COUNT_KEY: len(coverage),
                "mod_four_forbidden_integral_pair_count": forbidden,
                "newly_forbidden_pair_count": forbidden,
                "newly_forbidden_different_type_pair_count": forbidden_different,
                "same_type_capacity_at_most_one_deletion_index": caps,
            })
            assert rebuilt_branch == target_branch, (old["source_id"], branch_key(source_branch))
            assert certified_branch["allowed_type_count"] == certified_branch["same_type_pair_count"] == len(allowed)
            assert certified_branch[PAIR_COUNT_KEY] == len(coverage)
            rebuilt_branches.append(rebuilt_branch)
            audited_branches.append({
                "old_joint_class_index": source_branch["old_joint_class_index"],
                "number_field_class_index": source_branch["number_field_class_index"],
                "allowed_type_count": len(allowed), "complete_pair_coverage_verified": True,
                "all_saved_roots_copied_without_change": True,
                "all_pair_fields_independently_verified": True,
                **{key: rebuilt_branch[key] for key in COUNT_KEYS},
                "same_type_capacity_at_most_one_deletion_index": caps,
            })
            for key in COUNT_KEYS:
                total[key] += rebuilt_branch[key]
            total_branches += 1
            total_types += len(allowed)
            total_caps += len(caps)
        rebuilt_parent = {key: old[key] for key in (
            "source_id", "ordinary_record_file", "ordinary_record_sha256", "old_norm_record_file",
            "old_norm_record_sha256", "factor_polynomial_descending", "minimal_polynomial_descending")}
        rebuilt_parent.update({
            "complete": True, "A_polynomial_ascending": a, "D_polynomial_ascending": d,
            "A_remainder_mod_q_and_four": a_mod, "D_remainder_mod_q_and_four": d_mod,
            "target_for_positive_Seidel_entry": targets[1],
            "target_for_negative_Seidel_entry": targets[-1],
            "allowed_unsigned_root_mod_four_coset": [list(row) for row in cosets],
            "branch": rebuilt_branches,
        })
        assert rebuilt_parent == new, old["source_id"]
        result["candidate"].append({
            "source_id": old["source_id"], "audit_complete": True,
            "factor_degree": len(q) - 1,
            "exact_A_and_D_polynomials_verified": True,
            "full_quotient_mod_four_cosets_verified": True,
            "branch": audited_branches,
        })
    assert (total_branches, total_types, total[PAIR_COUNT_KEY], self_pairs) == (20, 226, 1938, 226)
    assert author["completed_parent_count"] == 19 and author["completed_branch_count"] == total_branches
    assert author["completed_type_count"] == total_types
    assert author["same_type_capacity_at_most_one_type_count"] == total_caps
    for key in COUNT_KEYS:
        assert author[key] == total[key], key
    result.update(total)
    result.update({
        "selected_source_id": SOURCE_IDS, "selected_parent_count": 19,
        "branch_count": total_branches, "type_count": total_types,
        "same_type_pair_count": self_pairs,
        "different_type_pair_count": total[PAIR_COUNT_KEY] - self_pairs,
        "zero_saved_root_count": zero_roots,
        "same_type_capacity_at_most_one_type_count": total_caps,
        "producer_cpu_seconds_including_import_before_result_write": author["process_cpu_seconds_including_import_before_result_write"],
    })
    for name, digest in EXPECTED.items():
        assert hashlib.sha256((WORK / name).read_bytes()).hexdigest() == digest, name
    result["active_source_id"] = None
    result["audit_complete"] = True


def main():
    destination = Path(__file__).with_suffix(".json")
    assert not destination.exists(), "Frozen audit output must not be overwritten"
    result = {
        "audit_complete": False, "active_source_id": None, "candidate": [],
        "configured_cpu_limit_seconds_including_import": CPU_LIMIT_SECONDS,
        "auditor_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "imports_producer_or_prior_audit": False, "new_square_root_decisions_used": False,
        "linear_programs_run": False, "graph_search_run": False,
        "maximal_clique_search_run": False, "integer_count_search_run": False,
        "parent_exclusions_decided": False, "new_parent_exclusions_claimed": [],
        "root_certification_dependency": "The frozen independent pair-order audit certifies gamma squared; this audit preserves each saved original-variable root exactly",
        "coefficient_method": "Expand every monomial of m(x) into x^(k-1-j) S^j and collect Euler residues",
        "quotient_method": "Horner multiplication by x modulo full monic q and four, retaining nilpotents",
        "root_sign_scope": "Each pair independently tests both root signs and both Seidel entry signs; no global sign realization is claimed",
        "same_type_semantics": "Equal deletion types at distinct coordinates; failure only caps multiplicity at one",
        "timing_method": "RUSAGE_SELF user plus system from process creation; external time separately measures completion",
    }
    try:
        run(result)
    except BudgetExpired:
        result["interrupted_by_cpu_limit"] = True
    result["process_cpu_seconds_including_import_before_result_write"] = process_cpu()
    with destination.open("x") as output:
        json.dump(result, output, indent=2)
        output.write("\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("candidate", "verified_input_sha256")}, indent=2))
    print("MEASURED_RUSAGE_CPU_AFTER_RESULT_WRITE", process_cpu())


if __name__ == "__main__":
    try:
        main()
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, OLD_HANDLER)
