"""One B25 twelve-CPU-second classification on exactly four fresh R1 parents."""

import resource
import signal
import time

CPU_LIMIT = 12
WORK_LIMIT = 9.0


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT, CPU_LIMIT))

import hashlib
import json
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = Path(__file__).with_suffix(".json")
SELECTED = [80, 263, 282, 23]
SCOPE_NAME = "spectral_quadratic_field_tail_scope.json"
SCOPE_SHA256 = "822bf3379bd143565cd5f6a148f6580d9473b387a73b88a186fb8d05377e63f9"
SCOPE_PRODUCER_SHA256 = "c06962368292306f28af9ff455857dce3c6e88f6685f280f1428c6f0ce30c9e6"
EXPECTED_PENDING = [296, 586, 778, 1042]
result = {
    "scope": "B25 one complete-scope classification attempt on only sources 80,263,282,23; all B24 eighteen and B23 twenty artifacts inherited unchanged; no LP or parent exclusion decision",
    "complete": False, "assessment_complete": False, "independent_audit_complete": False,
    "selected_source_id": SELECTED, "candidate": [], "input_sha256": {},
    "active_source_id": None, "failure": None,
    "budget_whole_process_cpu_seconds": CPU_LIMIT,
    "working_cpu_deadline_seconds_including_import": WORK_LIMIT,
    "new_square_decisions_run": False, "integer_or_polynomial_factorization_run": False,
    "linear_programs_run": False, "parent_exclusions_decided": False,
    "uses_parent_union_as_feasibility_domain": False, "combines_alternative_branches": False,
    "class_or_leaf_count_truncation_used": False,
    "incomplete_parent_discarded": False,
    "scope_file": SCOPE_NAME, "scope_sha256": SCOPE_SHA256,
    "inherited_assumption": "Irreducibility, multiplicity, interlacing, R1 parity and support exclusions are inherited through the frozen B22 six-file summary, B23 twenty-artifact collection and B24 eighteen-artifact collection plus their bound metadata and support audits",
}
cache = {}


def read(name, expected=None):
    if name not in cache:
        raw = (WORK / name).read_bytes()
        cache[name] = (json.loads(raw) if name.endswith(".json") else raw, hashlib.sha256(raw).hexdigest())
    value, sha = cache[name]
    assert expected is None or sha == expected, name
    result["input_sha256"][name] = sha
    return value


def run():
    scope = read(SCOPE_NAME, SCOPE_SHA256)
    read("spectral_quadratic_field_tail_scope.py", SCOPE_PRODUCER_SHA256)
    assert scope["scope_complete"] and scope["producer_sha256"] == SCOPE_PRODUCER_SHA256
    assert scope["selected_source_id"] == SELECTED and scope["all_pair_comparison_bound"] == 106495
    assert scope["selected_disjoint_from_preceding_completed_and_excluded_verified"]
    assert scope["selected_disjoint_from_source_120_verified"]
    assert not scope["new_square_decisions_run"] and not scope["linear_programs_run"]
    for name, expected in scope["input_sha256"].items():
        read(name, expected)
    assert len(scope["frozen_b23_artifact_sha256"]) == 20
    for name, sha in scope["frozen_b23_artifact_sha256"].items():
        assert result["input_sha256"][name] == sha
    b22_names = {name for name in result["input_sha256"] if name.startswith("spectral_exclusion_summary_quadratic")}
    assert len(b22_names) == 6
    assert len(scope["frozen_b24_artifact_sha256"]) == 18
    for name, sha in scope["frozen_b24_artifact_sha256"].items():
        assert result["input_sha256"][name] == sha
    previous = read("spectral_quadratic_field_remaining_profile.json")
    assert previous["assessment_complete"] and previous["failure"] is None and not previous["pending_source_id"]
    assert previous["collection_completed_source_id"] == scope["preceding_completed_source_id"]
    domain = previous["full_r1_quadratic_domain_source_id"]
    assert len(domain) == 28 and set(SELECTED) <= set(previous["collection_pending_source_id"])
    assert set(SELECTED).isdisjoint(scope["preceding_completed_source_id"])
    assert set(SELECTED).isdisjoint(scope["preceding_excluded_source_id"] + [120])
    assert sorted(set(domain) - set(scope["preceding_completed_source_id"]) - set(SELECTED)) == EXPECTED_PENDING
    result["preceding_completed_source_id"] = scope["preceding_completed_source_id"]
    result["preceding_excluded_source_id"] = scope["preceding_excluded_source_id"]
    result["preceding_profile_recomputed"] = False
    result["frozen_b23_artifact_sha256"] = scope["frozen_b23_artifact_sha256"]
    result["frozen_b24_artifact_sha256"] = scope["frozen_b24_artifact_sha256"]
    result["preceding_profile_file"] = "spectral_quadratic_field_remaining_profile.json"
    result["preceding_profile_sha256"] = scope["frozen_b24_artifact_sha256"][result["preceding_profile_file"]]
    result["cartesian_signature_bound"] = scope["cartesian_signature_bound"]
    result["live_joint_leaf_bound"] = scope["live_joint_leaf_bound"]
    result["cartesian_allowed_index_entry_bound"] = scope["cartesian_allowed_index_entry_bound"]
    result["full_r1_quadratic_domain_source_id"] = domain
    result["out_of_pilot_domain_source_id"] = sorted(set(domain) - set(SELECTED))
    result["all_pair_comparison_bound"] = scope["all_pair_comparison_bound"]
    metadata = {r["source_id"]: r for r in read("spectral_resultant_squareclass_profile.json")["candidate"]}
    support = read("spectral_projection_support.json")
    support_rows = {r["source_id"]: r for r in support["candidate"]}
    expected_rows = {r["source_id"]: r for r in scope["candidate"]}

    def read_bound(name):
        expected = support["input_sha256"][name]
        assert scope["input_sha256"][name] == expected
        value = read(name, expected)
        return value, expected

    # This helper has no import execution and is bound before this import.
    from spectral_quadratic_field_extension import classify_parent

    for sid in SELECTED:
        result["active_source_id"] = sid
        meta, sup, expected = metadata[sid], support_rows[sid], expected_rows[sid]
        ordinary, sha = read_bound(meta["ordinary_record_file"])
        assert sha == meta["ordinary_record_sha256"] == expected["ordinary_record_sha256"]
        result["new_square_decisions_run"] = True
        row = classify_parent(meta, sup, ordinary, read_bound)
        assert row["complete"] and row["source_id"] == sid
        assert row["minimal_polynomial_descending"] == expected["minimal_polynomial_descending"]
        assert row["inherited_union_deletion_index"] == expected["inherited_union_deletion_index"]
        assert len(row["branch"]) == len(expected["branch"])
        assert len(row["quadratic_factor"]) == len(expected["quadratic_factor"])
        for factor, before in zip(row["quadratic_factor"], expected["quadratic_factor"]):
            assert all(factor[k] == v for k, v in before.items() if k != "factor_index_in_support")
        for branch, before in zip(row["branch"], expected["branch"]):
            assert all(branch[k] == before[k] for k in ("inherited_branch_index", "support_case_index", "family", "source_file", "source_sha256", "projection_joint_class_index", "allowed_deletion_index"))
            assert sum(len(p["comparison"]) for p in branch["factor_partition"]) <= before["all_pair_comparison_bound"]
        assert row["support_rejected_branch"] == [{k: v for k, v in b.items() if k != "source_sha256"} for b in expected["support_rejected_branch"]]
        for branch, before in zip(row["branch"], expected["branch"]):
            for part, inventory in zip(branch["factor_partition"], before["factor_support_inventory"]):
                assert part["factor_polynomial_descending"] == inventory["factor_polynomial_descending"]
                assert len(part["positive_deletion_index"]) == inventory["positive_type_count"]
                assert len(part["zero_deletion_index"]) == inventory["zero_type_count"]
            assert len(branch["joint_class"]) <= before["live_joint_leaf_bound"]
            assert len(branch["joint_class"]) + len(branch["omitted_joint_class"]) <= before["cartesian_signature_bound"]
            assert sum(len(leaf["allowed_deletion_index"]) for leaf in branch["joint_class"] + branch["omitted_joint_class"]) <= before["joint_leaf_weighted_type_bound"]
        result["candidate"].append(row)
    assert len(result["candidate"]) == 4
    result["active_source_id"] = None


if __name__ == "__main__":
    assert not OUTPUT.exists(), "One authorized classification run; output must never be overwritten"
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, WORK_LIMIT - time.process_time()))
    try:
        run()
        signal.setitimer(signal.ITIMER_PROF, 0)
        result["complete"] = result["assessment_complete"] = True
    except BudgetExpired:
        result["complete"] = result["assessment_complete"] = False
        result["failure"] = "Whole-process working CPU budget expired; no incomplete parent or truncated class collection is certified"
        result["incomplete_parent_discarded"] = result["active_source_id"] is not None
    except Exception as exc:
        result["complete"] = result["assessment_complete"] = False
        result["failure"] = type(exc).__name__ + ": " + str(exc)
        result["incomplete_parent_discarded"] = result["active_source_id"] is not None
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        result["completed_source_id"] = [r["source_id"] for r in result["candidate"]]
        result["pending_source_id"] = [i for i in SELECTED if i not in result["completed_source_id"]]
        result["collection_completed_source_id"] = sorted(set(result.get("preceding_completed_source_id", [])) | set(result["completed_source_id"]))
        result["collection_pending_source_id"] = sorted(set(result.get("full_r1_quadratic_domain_source_id", [])) - set(result["collection_completed_source_id"]))
        result["collection_classification_complete"] = len(result["collection_completed_source_id"]) == 28
        branches = [b for r in result["candidate"] for b in r["branch"]]
        parts = [p for b in branches for p in b["factor_partition"]]
        comparisons = [c for p in parts for c in p["comparison"]]
        result["completed_parent_count"] = len(result["candidate"])
        result["completed_quadratic_factor_count"] = sum(len(r["quadratic_factor"]) for r in result["candidate"])
        result["inherited_branch_count"] = len(branches)
        result["support_rejected_branch_count"] = sum(len(r["support_rejected_branch"]) for r in result["candidate"])
        result["inherited_union_type_count"] = sum(len(r["inherited_union_deletion_index"]) for r in result["candidate"])
        result["inherited_branch_weighted_type_count"] = sum(len(b["allowed_deletion_index"]) for b in branches)
        result["factor_and_branch_weighted_type_count"] = sum(len(p["zero_deletion_index"]) + len(p["positive_deletion_index"]) for p in parts)
        result["field_class_count"] = sum(len(p["class"]) for p in parts)
        result["joint_leaf_count_before_lp"] = sum(len(b["joint_class"]) for b in branches)
        result["omitted_all_zero_joint_leaf_count"] = sum(len(b["omitted_joint_class"]) for b in branches)
        result["joint_leaf_weighted_type_count_before_lp"] = sum(len(c["allowed_deletion_index"]) for b in branches for c in b["joint_class"])
        result["square_comparison_count"] = len(comparisons)
        result["positive_square_certificate_count"] = sum(c["is_square_in_field"] for c in comparisons)
        result["negative_square_certificate_count"] = sum(not c["is_square_in_field"] for c in comparisons)
        result["zero_factor_type_count"] = sum(len(p["zero_deletion_index"]) for p in parts)
        result["completed_cartesian_signature_count"] = result["joint_leaf_count_before_lp"] + result["omitted_all_zero_joint_leaf_count"]
        result["completed_cartesian_allowed_index_entry_count"] = sum(len(leaf["allowed_deletion_index"]) for b in branches for leaf in b["joint_class"] + b["omitted_joint_class"])
        result["counts_cover_completed_parents_only"] = not result["complete"]
        result["partial_checkpoint_written"] = not result["complete"]
        result["checkpoint_kind"] = "complete_parent_records_only; incomplete parent work is not claimed as a classification"
        result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        result["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({k: v for k, v in result.items() if k not in ("candidate", "input_sha256", "frozen_b23_artifact_sha256", "frozen_b24_artifact_sha256")}, indent=2))
        print(json.dumps({"elapsed_cpu_seconds_including_import_and_artifact_output": time.process_time()}))
