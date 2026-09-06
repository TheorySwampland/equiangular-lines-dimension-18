"""B18 frozen-source union of complete, independently reviewed parent exclusions.

The B17 union and its root classification are inherited without rerunning
mathematical checks.  A bounded resultant screen may be incomplete globally:
only complete parent records covered by its independent audit can contribute.
All new proof and independent-audit files are pinned before an output is made.
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import time

from spectral_exclusion_summary_next import Input, indexed, key, sha, unique


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_resultant"
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
BASE = "spectral_exclusion_summary_projection.json"
BASE_AUDIT = "spectral_exclusion_summary_projection_audit.json"
BASE_INPUT = "spectral_exclusion_summary_projection_input.json"
BASE_SHA = "7a69fcd670ab30fc462ddb01300700f05d92fa6e03fde3c41bc9bb6bb6b2d36a"
BASE_AUDIT_SHA = "b26ce412f220e5fe7f8ac180e34f47f3de93c853e10937d93a08480d74396adc"
BASE_INPUT_SHA = "c61f0fe0e3527e59a9cbbf4e70f3681a043461f20351025680118a2844e1ac41"
PAIR = "spectral_pair_projection.json"
PAIR_AUDIT = "spectral_pair_projection_audit.md"
PAIR_DELETION = "spectral_pair_deletion.json"
PAIR_NEXT = "spectral_pair_next.json"
PAIR_NEXT_AUDIT = "spectral_pair_next_audit.md"
PAIR_FILE_SHA = {
    "spectral_pair_projection.py": "edcc4128c78de6a77bccec6c39d78396594ed69b39e215484009cefb18f944cf",
    PAIR: "090a8274bb72d48a8039b624c16d91e7c0e00db03d38aee5f1e0c4431690ac6f",
    "spectral_pair_projection.md": "acdd2a4322b593af35c9cc6e91ffff80743894f84c8abaf545286741bf60989b",
    PAIR_AUDIT: "581d9af0145a2fc6aceb8c9a740416506b4ada8f0730f8a078e05f41ea6b2985",
}
PROFILE = "spectral_resultant_squareclass_profile.json"
PROFILE_AUDIT = "spectral_resultant_squareclass_profile_audit.json"
SCREEN = "spectral_resultant_squareclass_screen.json"
SCREEN_AUDIT = "spectral_resultant_squareclass_screen_audit.json"
SUPPORT = "spectral_projection_support.json"
SUPPORT_AUDIT = "spectral_projection_support_audit.json"
TOP_INPUT = [SOURCE, BASE, BASE_AUDIT, BASE_INPUT, PAIR, PAIR_NEXT,
             PROFILE, PROFILE_AUDIT, SCREEN, SCREEN_AUDIT, SUPPORT, SUPPORT_AUDIT]


def load_baseline(inputs):
    """Bind all twenty-four historical summary files and their frozen inputs."""
    inputs.check(SOURCE, SOURCE_SHA)
    inputs.check(BASE, BASE_SHA)
    inputs.check(BASE_AUDIT, BASE_AUDIT_SHA)
    inputs.check(BASE_INPUT, BASE_INPUT_SHA)
    snapshot = inputs.json(BASE_INPUT)
    if inputs.snapshot is None:
        for name, entry in snapshot["embedded_utf8_file"].items():
            raw = entry["content"].encode()
            assert sha(raw) == entry["sha256"]
            inputs.cache[name] = raw
            inputs.checked_sha256[name] = sha(raw)
    source, base, audit = inputs.json(SOURCE), inputs.json(BASE), inputs.json(BASE_AUDIT)
    assert source["complete"] is True
    assert audit["audit_complete"] is True and audit["freeze_recommended"] is True
    old_files = dict(audit["previous_eighteen_file_sha256"])
    assert len(old_files) == 18
    old_files.update(audit["artifact_sha256"])
    old_files[BASE_AUDIT] = BASE_AUDIT_SHA
    old_files["spectral_exclusion_summary_projection_audit.py"] = audit["audit_script_sha256"]
    assert len(old_files) == 24
    inputs.check_map(old_files)
    assert base["input_sha256"] == snapshot["input_sha256"]
    for name, entry in snapshot["embedded_utf8_file"].items():
        assert sha(entry["content"].encode()) == entry["sha256"] == snapshot["input_sha256"][name]
        inputs.check(name, entry["sha256"])
    for name in snapshot["external_file"]:
        inputs.check(name, snapshot["input_sha256"][name])
    assert base["summary_complete"] is True and base["source_enumeration_complete"] is True
    assert base["source_sha256"] == audit["source_sha256"] == SOURCE_SHA
    coefficient = {i: r["coefficient"] for i, r in enumerate(source["polynomial"], 1)}
    all_id = set(coefficient)
    assert len(all_id) == source["polynomial_count"] == 1718
    keys = {i: key(c) for i, c in coefficient.items()}
    unique(list(keys.values()))
    rows = indexed(base["candidate"], keys)
    assert set(rows) == all_id
    for i, row in rows.items():
        assert row["F_coefficient_descending"] == coefficient[i]
    excluded = unique(base["excluded_source_id"])
    remaining = unique(base["remaining_source_id"])
    assert len(excluded) == base["unconditional_excluded_count"] == audit["unconditional_excluded_count"] == 1141
    assert len(remaining) == base["remaining_count"] == audit["remaining_count"] == 577
    assert excluded | remaining == all_id and not excluded & remaining
    methods = {name: unique(ids) for name, ids in base["method_source_id"].items()}
    assert set.union(*methods.values()) == excluded
    assert sum(map(len, methods.values())) == len(excluded)
    for i, row in rows.items():
        assert row["remain"] == (i in remaining)
        assert set(row["exclusion_method"]) == {name for name, ids in methods.items() if i in ids}
    simple = {i for i, row in rows.items() if row["simple_integer_classification"] == "has-simple-integer-root"}
    no_simple = {i for i, row in rows.items() if row["simple_integer_classification"] == "no-simple-integer-root"}
    assert len(simple) == 289 and len(no_simple) == 353 and not simple & no_simple
    assert remaining <= simple | no_simple
    assert len(remaining & simple) == base["remaining_simple_integer_count"] == 239
    assert len(remaining & no_simple) == base["remaining_no_simple_integer_count"] == 338
    assert base["ordinary_pending_count"] == 0
    assert base["deletion_complete"] is False and base["admissible_deletion_complete"] is True
    return {
        "source": source, "base": base, "audit": audit, "snapshot": snapshot,
        "old_file_sha256": old_files, "coefficient": coefficient, "keys": keys,
        "all_id": all_id, "rows": rows, "excluded": excluded, "remaining": remaining,
        "methods": methods, "simple": simple, "no_simple": no_simple,
    }


def check_ordinary_identity(inputs, baseline, source_id, name, digest):
    """Match an evidence record to the frozen parent by full coefficients."""
    row = baseline["rows"][source_id]
    assert name == row["ordinary_record_file"]
    assert digest == row["ordinary_record_sha256"]
    assert Path(name).stem == baseline["keys"][source_id]
    inputs.check(name, digest)
    ordinary = inputs.json(name)
    assert ordinary["complete"] is True
    assert ordinary["F_coefficient"] == baseline["coefficient"][source_id]
    assert len(ordinary["deck"]) == ordinary["deck_size"]
    return ordinary


def load_pair_projection(inputs, baseline):
    """Bind the full source-9 proof, including both frozen Markdown audits."""
    inputs.check_map(PAIR_FILE_SHA)
    projection = inputs.json(PAIR)
    assert projection["complete"] is True and projection["source_id"] == 9
    assert projection["excluded_source_id"] == [9]
    assert projection["implementation_sha256"] == PAIR_FILE_SHA["spectral_pair_projection.py"]
    inputs.check_map(projection["input_sha256"])
    assert projection["input_sha256"][SOURCE] == SOURCE_SHA
    pair = inputs.json(PAIR_DELETION)
    assert pair["complete"] is True and pair["source_id"] == 9
    assert pair["new_parent_exclusion"] == []
    assert pair["implementation_sha256"] == projection["input_sha256"]["spectral_pair_deletion.py"]
    inputs.check_map(pair["input_sha256"])
    assert pair["input_sha256"][SOURCE] == SOURCE_SHA
    proof_files = dict(PAIR_FILE_SHA)
    for name in ["spectral_pair_deletion.py", PAIR_DELETION,
                 "spectral_pair_deletion.md", "spectral_pair_deletion_audit.md"]:
        proof_files[name] = projection["input_sha256"][name]
    assert len(proof_files) == 8
    inputs.check_map(proof_files)
    ordinary = check_ordinary_identity(inputs, baseline, 9, pair["record_file"], pair["record_sha256"])
    assert pair["deck_index_base"] == projection["deletion_type_index_base"] == 0
    assert pair["deck"] == ordinary["deck"] and pair["target"] == ordinary["target"]
    assert ordinary["deck_size"] == len(pair["deck"]) == 12
    assert len(pair["pair_evidence"]) == 12
    assert all(len(row) == 12 for row in pair["pair_evidence"])
    assert pair["maximal_compatible_type_clique"] == [[1], [2], [3], [6], [7], [8], [0, 4, 5, 9], [10], [11]]
    counts = pair["unique_compatible_integer_count"]
    assert counts == projection["unique_deletion_type_count"] == [0, 0, 0, 0, 30, 1, 0, 0, 0, 28, 0, 0]
    assert pair["selected_type"] == [4, 5, 9] and pair["selected_count"] == [30, 1, 28]
    exclusion = projection["exclusion"]
    assert exclusion["supported_eigenvalue"] == 11
    assert exclusion["supported_eigenspace_dimension"] == 5
    assert exclusion["support_deletion_type"] == [4]
    assert exclusion["principal_order"] == 30 and exclusion["deleted_coordinates"] == 29
    assert exclusion["retained_negative_eigenvalue"] == -5
    assert exclusion["retained_negative_multiplicity_lower_bound"] == 12
    assert exclusion["exact_Seidel_squared_trace"] == 870
    assert exclusion["forced_squared_trace_lower_bound"] == 905
    assert exclusion["strict_contradiction_margin"] == 35
    assert projection["rank_three_auxiliary"]["used_for_exclusion"] is False
    assert 9 in baseline["remaining"] & baseline["no_simple"]
    assert baseline["rows"][9]["rank_two_projection_status"] == "retained"
    assert "audit_complete" not in projection and "audit_complete" not in pair
    return {"excluded": {9}, "projection": projection, "pair": pair,
            "proof_file_sha256": proof_files, "ordinary_record_file": pair["record_file"],
            "ordinary_record_sha256": pair["record_sha256"],
            "audit_completion_mode": "The single-parent JSON records have complete=true but no audit_complete field; the two pinned Markdown audits cover all pair types, the unique compatible count, and the full-parent support contradiction."}


def load_pair_next(inputs, baseline, final_evidence):
    """Bind the direct whole-parent support proof for source 7."""
    names = ["spectral_pair_next.py", PAIR_NEXT, "spectral_pair_next.md", PAIR_NEXT_AUDIT]
    proof_files = {name: final_evidence[name] for name in names}
    inputs.check_map(proof_files)
    result = inputs.json(PAIR_NEXT)
    inputs.check_map(result["input_sha256"])
    assert result["complete"] is True and result["assessment_complete"] is True
    assert result["whole_parent_exclusion"] is True and result["source_id"] == 7
    assert result["selected_source_id"] == result["completed_source_id"] == result["excluded_source_id"] == [7]
    assert result["pending_source_id"] == []
    assert result["implementation_sha256"] == proof_files["spectral_pair_next.py"]
    assert result["input_sha256"][SOURCE] == SOURCE_SHA
    assert result["F_coefficient_descending"] == baseline["coefficient"][7]
    assert result["spectrum_key"] == baseline["keys"][7]
    ordinary_name = result["ordinary_record_file"]
    digest = result["input_sha256"][ordinary_name]
    ordinary = check_ordinary_identity(inputs, baseline, 7, ordinary_name, digest)
    assert result["deletion_index_base"] == 0
    assert result["deck"] == ordinary["deck"] and result["target"] == ordinary["target"]
    assert len(result["deck"]) == ordinary["deck_size"] == 16
    exclusion = result["exclusion"]
    assert exclusion["uses_pair_compatibility"] is False
    assert exclusion["uses_specific_integer_configuration"] is False
    assert exclusion["uses_rank_one_assumption"] is False
    assert exclusion["constant_coefficient_by_type"] == [polynomial[-1] for polynomial in ordinary["deck"]]
    assert exclusion["constant_coefficient_by_type"] == [0, 0, 0, 0, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    assert exclusion["target_constant_coefficient"] == ordinary["target"][-1] == -20
    assert exclusion["forced_nonzero_projection_type"] == 4 and exclusion["forced_support_size"] == 20
    assert exclusion["supported_eigenvalue"] == 11 and exclusion["projector_rank"] == 5
    assert exclusion["retained_minus_five_multiplicity"] == 2
    assert exclusion["exact_Seidel_squared_trace"] == 380
    assert exclusion["forced_squared_trace_lower_bound"] == 655
    assert exclusion["strict_contradiction_margin"] == 275
    assert 7 in baseline["remaining"] & baseline["no_simple"]
    assert "audit_complete" not in result
    return {"excluded": {7}, "result": result, "proof_file_sha256": proof_files,
            "ordinary_record_file": ordinary_name, "ordinary_record_sha256": digest,
            "audit_completion_mode": "The complete single-parent JSON and its pinned independent Markdown audit cover every ordinary deletion type. The direct support contradiction does not rely on the auxiliary pair table or on a chosen integer configuration."}


def load_high_degree_profile(inputs, baseline):
    """Inherit the audited factor profile; do not recompute any factorization."""
    profile, audit = inputs.json(PROFILE), inputs.json(PROFILE_AUDIT)
    assert profile["factor_profile_complete"] is True
    assert audit["audit_complete"] is True and audit["factor_profile_complete"] is True
    inputs.check_map(audit["artifact_sha256"])
    inputs.check_map(audit["independent_helper_sha256"])
    inputs.check_map(profile["input_sha256"])
    assert audit["input_sha256"] == profile["input_sha256"]
    selected = unique(profile["selected_source_id"])
    assert selected == unique(audit["selected_source_id"]) == baseline["remaining"]
    assert profile["selected_count"] == audit["selected_count"] == 577
    assert profile["completed_factor_profile_count"] == audit["completed_factor_profile_count"] == 577
    row = {r["source_id"]: r for r in profile["candidate"]}
    checked = {r["source_id"]: r for r in audit["candidate"]}
    assert len(row) == len(profile["candidate"]) == 577
    assert len(checked) == len(audit["candidate"]) == 577
    assert set(row) == set(checked) == selected
    high_only = set()
    for i, record in row.items():
        verified = checked[i]
        assert verified["complete"] is True
        assert verified["minimal_polynomial_and_factor_product_verified"] is True
        assert record["factor"] == verified["factor"]
        for name in ["simple_factor_count", "simple_factor_degree", "has_simple_integer_root",
                     "has_simple_quadratic_factor", "has_simple_factor_of_degree_at_least_three",
                     "high_degree_only", "deletion_deck_size", "ordinary_record_file", "ordinary_record_sha256"]:
            assert record[name] == verified[name]
        base_row = baseline["rows"][i]
        assert record["ordinary_record_file"] == base_row["ordinary_record_file"]
        assert record["ordinary_record_sha256"] == base_row["ordinary_record_sha256"]
        assert Path(record["ordinary_record_file"]).stem == baseline["keys"][i]
        assert record["has_simple_integer_root"] == (i in baseline["simple"])
        degrees = record["simple_factor_degree"]
        assert len(degrees) == record["simple_factor_count"] > 0
        assert record["high_degree_only"] == all(degree >= 3 for degree in degrees)
        if record["high_degree_only"]:
            high_only.add(i)
    assert len(high_only) == profile["high_degree_only_spectrum_count"] == audit["high_degree_only_spectrum_count"] == 258
    assert high_only <= baseline["remaining"] & baseline["no_simple"]
    assert 9 not in high_only
    return {"profile": profile, "audit": audit, "rows": row, "high_only": high_only}


def load_resultant_screen(inputs, baseline, profile):
    """Accept only frozen checkpoints whose entire parent scope was audited."""
    screen, audit = inputs.json(SCREEN), inputs.json(SCREEN_AUDIT)
    assert audit["audit_complete"] is True
    inputs.check_map(screen["input_sha256"])
    inputs.check_map(audit["artifact_sha256"])
    inputs.check_map(audit["independent_helper_sha256"])
    inputs.check_map(audit["profile_precedent_sha256"])
    inputs.check_map(audit["checkpoint_sha256"])
    inputs.check_map(audit["ordinary_record_sha256"])
    assert screen["input_sha256"] == audit["input_sha256"]
    selected = unique(screen["selected_source_id"])
    completed = unique(screen["completed_source_id"])
    pending = unique(screen["pending_source_id"])
    assert selected == unique(audit["selected_source_id"]) == profile["high_only"]
    assert len(selected) == screen["selected_count"] == audit["selected_count"] == 258
    assert selected == completed | pending and not completed & pending
    assert completed == unique(audit["completed_source_id"])
    assert pending == unique(audit["pending_source_id"])
    assert screen["assessment_complete"] == audit["audited_assessment_complete"] == (not pending)
    assert screen["fragment_complete"] is True
    assert audit["complete_checkpoint_discovery_matches_manifest"] is True
    assert screen["interrupted_source_id"] == audit["interrupted_source_id"]
    metadata = {row["source_id"]: row for row in screen["candidate"]}
    verified = {row["source_id"]: row for row in audit["candidate"]}
    assert len(metadata) == len(screen["candidate"]) == screen["completed_count"] == len(completed)
    assert len(verified) == len(audit["candidate"]) == audit["completed_count"] == len(completed)
    assert set(metadata) == set(verified) == completed
    excluded = unique(screen["excluded_source_id"])
    assert excluded == unique(audit["excluded_source_id"]) and excluded <= completed
    assert unique(screen["retained_source_id"]) == unique(audit["retained_source_id"]) == completed - excluded
    assert audit["excluded_count"] == len(excluded)
    assert audit["retained_count"] == len(completed - excluded)
    assert audit["checkpoint_sha256"] == {row["record_file"]: row["record_sha256"] for row in metadata.values()}
    assert audit["ordinary_record_sha256"] == {row["ordinary_record_file"]: row["ordinary_record_sha256"] for row in metadata.values()}
    total_factor = total_joint = total_primal = total_diagonal = 0
    for i in sorted(completed):
        row, checked = metadata[i], verified[i]
        assert row["complete"] is True and checked["complete"] is True
        assert checked["factor_certificate_coverage_complete"] is True
        assert checked["joint_certificate_coverage_complete"] is True
        assert row["record_file"] == checked["record_file"]
        assert row["record_sha256"] == checked["record_sha256"]
        record = inputs.json(row["record_file"])
        assert record["format"] == 1 and record["complete"] is True and record["source_id"] == i
        assert record["input_sha256"] == screen["input_sha256"]
        inner = record["candidate"]
        assert inner["complete"] is True and inner["source_id"] == i
        for field in ["ordinary_record_file", "ordinary_record_sha256"]:
            assert row[field] == checked[field] == inner[field] == baseline["rows"][i][field]
            assert inner[field] == profile["rows"][i][field]
        assert Path(inner["ordinary_record_file"]).stem == baseline["keys"][i]
        assert inner["minimal_polynomial_descending"] == profile["rows"][i]["minimal_polynomial_descending"]
        assert row["deletion_deck_size"] == checked["deletion_deck_size"] == inner["deletion_deck_size"] == profile["rows"][i]["deletion_deck_size"]
        factors = inner["factor_profile"]
        expected_factors = [factor for factor in profile["rows"][i]["factor"] if factor["simple"]]
        assert [factor["factor"] for factor in factors] == expected_factors
        assert len(factors) == row["simple_factor_count"] == checked["simple_factor_count"]
        assert len(checked["factor_profile"]) == len(factors)
        for factor, factor_checked in zip(factors, checked["factor_profile"]):
            assert factor_checked["polynomial_descending"] == factor["factor"]["polynomial_descending"]
            assert factor_checked["degree"] == factor["factor"]["degree"] >= 3
            assert factor_checked["derivative_resultant"] == factor["factor"]["derivative_resultant"]
            assert factor_checked["fixed_norm_cross_check_verified"] is True
            assert any(factor_checked["nonzero_target_residue_ascending"])
            assert len(factor["diagonal"]) == factor_checked["verified_diagonal_resultant_count"] == inner["deletion_deck_size"]
        joints = inner["joint_class"]
        assert row["joint_class_count"] == checked["joint_class_count"] == len(joints)
        assert len(checked["verified_joint_class"]) == len(joints)
        feasible = unique(inner["rationally_feasible_joint_class_index"])
        assert feasible == {j for j, item in enumerate(joints) if item["configuration"]["status"] == "rationally feasible"}
        for j, (joint, joint_checked) in enumerate(zip(joints, checked["verified_joint_class"])):
            assert joint_checked["joint_class_index"] == j
            assert joint["configuration"]["status"] == joint_checked["status"]
            assert joint_checked["status"] in {"infeasible", "rationally feasible"}
        assert row["rationally_feasible_joint_class_count"] == checked["verified_rational_witness_count"] == len(feasible)
        assert row["excluded"] == checked["excluded"] == inner["excluded"] == (not feasible) == (i in excluded)
        assert row["omitted_zero_target_prefix_count"] == checked["omitted_zero_target_prefix_count"] == len(inner["omitted_zero_target_prefix"])
        assert row["deletion_type_count_after_local_divisibility"] == checked["deletion_type_count_after_local_divisibility"] == len(inner["deletion_index_after_local_divisibility"])
        assert row["deletion_type_count_after_feasible_joint_class_union"] == checked["deletion_type_count_after_feasible_joint_class_union"] == len(inner["deletion_index_after_feasible_joint_class_union"])
        total_factor += len(factors)
        total_joint += len(joints)
        total_primal += len(feasible)
        total_diagonal += len(factors) * inner["deletion_deck_size"]
    assert total_factor == screen["completed_simple_factor_count"] == audit["simple_factor_count"]
    assert total_joint == screen["joint_class_count"] == audit["joint_class_count"]
    assert total_primal == screen["rationally_feasible_joint_class_count"] == audit["verified_rational_witness_count"]
    assert total_joint - total_primal == audit["verified_farkas_count"]
    assert total_diagonal == screen["completed_diagonal_resultant_count"] == audit["verified_diagonal_resultant_count"]
    return {"screen": screen, "audit": audit, "metadata": metadata, "verified": verified,
            "selected": selected, "completed": completed, "pending": pending, "excluded": excluded}


def load_support_profile(inputs, baseline):
    """Separate a finished producer scope from the actual independent coverage."""
    profile, audit = inputs.json(SUPPORT), inputs.json(SUPPORT_AUDIT)
    assert audit["audit"] == "pass" and audit["audit_complete"] is True
    assert audit["failure"] is None
    assert audit["source_sha256"] == sha(inputs.read(SUPPORT))
    inputs.check("spectral_projection_support_audit.py", audit["audit_source_sha256"])
    inputs.check_map(profile["input_sha256"])
    inputs.check_map(audit["verified_input_sha256"])
    assert profile["input_sha256"] == audit["verified_input_sha256"]
    assert profile["baseline_file"] == BASE and profile["baseline_sha256"] == BASE_SHA
    assert profile["input_sha256"][SOURCE] == SOURCE_SHA
    assert audit["branch_source_coverage_and_ordinary_index_binding_checked"] is True
    assert audit["all_claimed_new_exclusions_independently_verified"] is True
    selected = unique(profile["planned_source_id"])
    completed = unique(profile["completed_source_id"])
    pending = unique(profile["pending_source_id"])
    assert selected == baseline["remaining"]
    assert selected == completed | pending and not completed & pending
    assert profile["complete"] == (not pending)
    metadata = {row["source_id"]: row for row in profile["candidate"]}
    verified = {row["source_id"]: row for row in audit["candidate"]}
    assert len(metadata) == len(profile["candidate"]) == profile["completed_count"] == len(completed)
    assert set(metadata) == completed
    assert len(verified) == len(audit["candidate"]) == audit["completed_parent_count"]
    audited = set(verified)
    assert audited <= completed
    excluded = unique(profile["support_excluded_source_id"])
    assert excluded == unique(audit["verified_support_excluded_source_id"])
    assert excluded <= audited
    known = unique(profile["known_prior_source_id_not_counted_as_new"])
    assert known == {9} and known <= excluded
    assert unique(profile["new_support_excluded_source_id"]) == unique(audit["verified_new_support_excluded_source_id"]) == excluded - known
    rank_one = selected & baseline["simple"]
    rank_two = {i for i in selected if baseline["rows"][i]["rank_two_projection_status"] == "retained"}
    assert len(rank_one) == profile["planned_rank_one_parent_count"] == 239
    assert len(rank_two) == profile["planned_rank_two_parent_count"] == 80
    assert not rank_one & rank_two
    total_branch = total_rejected = total_deck = 0
    for i, row in metadata.items():
        assert row["complete"] is True
        for field in ["ordinary_record_file", "ordinary_record_sha256"]:
            assert row[field] == baseline["rows"][i][field]
        ordinary_name = row["ordinary_record_file"]
        assert Path(ordinary_name).stem == baseline["keys"][i]
        assert profile["input_sha256"][ordinary_name] == row["ordinary_record_sha256"]
        cases = row["case"]
        ordinary = [case for case in cases if case["family"] == "ordinary"]
        branches = [case for case in cases if case["family"] != "ordinary"]
        assert len(ordinary) == 1 and cases[0] == ordinary[0]
        assert ordinary[0]["allowed_deletion_index"] == list(range(row["deletion_deck_size"]))
        assert row["projection_branch_count"] == len(branches)
        expected_family = {"rank_one"} if i in rank_one else {"rank_two"} if i in rank_two else set()
        assert {case["family"] for case in branches} == expected_family
        for case in cases:
            assert len(case["factor_support"]) == len(row["factor"])
            assert [factor["factor_index"] for factor in case["factor_support"]] == list(range(len(row["factor"])))
            assert case["excluded"] == any(factor["excluded"] for factor in case["factor_support"])
            if case["family"] != "ordinary":
                assert case["source_file"] in profile["input_sha256"]
        all_branches_excluded = bool(branches) and all(case["excluded"] for case in branches)
        assert row["ordinary_support_excluded"] == ordinary[0]["excluded"]
        assert row["all_projection_branches_support_excluded"] == all_branches_excluded
        assert row["parent_excluded"] == (ordinary[0]["excluded"] or all_branches_excluded) == (i in excluded)
        assert row["already_known_source_9"] == (i == 9)
        rejected = sum(case["excluded"] for case in branches)
        if i in audited:
            checked = verified[i]
            assert checked["audit"] == "pass"
            assert checked["parent_excluded"] == row["parent_excluded"]
            assert checked["projection_branch_count"] == len(branches)
            assert checked["excluded_projection_branch_count"] == rejected
            assert checked["ordinary_deletion_type_count"] == row["deletion_deck_size"]
            assert checked["factor_count"] == len(row["factor"])
        total_branch += len(branches)
        total_rejected += rejected
        total_deck += row["deletion_deck_size"]
    assert total_rejected == profile["excluded_projection_branch_count"]
    if not pending:
        assert total_deck == profile["planned_ordinary_deletion_type_count"]
    return {"profile": profile, "audit": audit, "metadata": metadata, "verified": verified,
            "selected": selected, "completed": completed, "pending": pending, "audited": audited,
            "excluded": excluded, "projection_branch_count": total_branch,
            "excluded_projection_branch_count": total_rejected}


def combine_parent_exclusions(baseline, evidence):
    """Keep every proof's raw set, assigning each new parent exactly once.

    Evidence iteration order determines which complete proof is used as its
    counting method.  Later independent proofs of the same parent remain in
    the raw evidence map and in the explicit overlap report.
    """
    methods = {name: set(ids) for name, ids in baseline["methods"].items()}
    raw = {name: unique(list(ids)) for name, ids in evidence.items()}
    assigned = set(baseline["excluded"])
    new_methods = {}
    for name, ids in raw.items():
        assert name not in methods
        assert ids <= baseline["remaining"]
        contribution = ids - assigned
        methods[name] = contribution
        new_methods[name] = contribution
        assigned |= ids
    added = assigned - baseline["excluded"]
    remaining = baseline["all_id"] - assigned
    assert set.union(*methods.values()) == assigned
    assert sum(map(len, methods.values())) == len(assigned)
    assert not added & baseline["excluded"]
    overlap = {}
    for first_index, first in enumerate(raw):
        for second in list(raw)[first_index + 1:]:
            overlap[first + " & " + second] = sorted(raw[first] & raw[second])
    candidate = []
    for i in sorted(baseline["all_id"]):
        row = dict(baseline["rows"][i])
        row["previous_summary_status"] = baseline["rows"][i]["status"]
        row["previous_summary_file"] = BASE
        row["exclusion_method"] = [name for name, ids in methods.items() if i in ids]
        row["new_parent_exclusion_evidence"] = [name for name, ids in raw.items() if i in ids]
        row["status"] = "excluded" if i in assigned else "ordinary-feasible"
        row["remain"] = i in remaining
        candidate.append(row)
    return {
        "format_version": 1, "frozen_batch": "B18", "summary_complete": True,
        "source_file": SOURCE, "source_sha256": SOURCE_SHA,
        "source_enumeration_complete": True, "source_count": len(baseline["all_id"]),
        "baseline_summary_file": BASE, "baseline_summary_sha256": BASE_SHA,
        "baseline_audit_file": BASE_AUDIT, "baseline_audit_sha256": BASE_AUDIT_SHA,
        "previous_twenty_four_summary_files_unchanged": True,
        "baseline_excluded_count": len(baseline["excluded"]),
        "baseline_remaining_count": len(baseline["remaining"]),
        "new_excluded_source_id": sorted(added), "new_excluded_count": len(added),
        "new_method_priority_order": list(raw),
        "raw_new_evidence_source_id": {name: sorted(ids) for name, ids in raw.items()},
        "new_method_source_id": {name: sorted(ids) for name, ids in new_methods.items()},
        "new_evidence_overlap_source_id": overlap,
        "new_evidence_raw_exclusion_count": sum(map(len, raw.values())),
        "new_evidence_duplicate_count": sum(map(len, raw.values())) - len(added),
        "exclusion_method_count": {name: len(ids) for name, ids in methods.items()},
        "method_source_id": {name: sorted(ids) for name, ids in methods.items()},
        "unconditional_excluded_count": len(assigned), "remaining_count": len(remaining),
        "remaining_ordinary_feasible_count": len(remaining), "ordinary_pending_count": 0,
        "ordinary_completed_count": 1214, "ordinary_excluded_count": 572,
        "ordinary_rationally_feasible_count": 642,
        "deletion_complete": False, "admissible_deletion_complete": True,
        "simple_integer_classification_domain_count": 642,
        "simple_integer_spectrum_count": len(baseline["simple"]),
        "no_simple_integer_spectrum_count": len(baseline["no_simple"]),
        "remaining_simple_integer_count": len(remaining & baseline["simple"]),
        "remaining_no_simple_integer_count": len(remaining & baseline["no_simple"]),
        "inherited_simple_integer_classification_recomputed": False,
        "conditional_geometric_cases_counted_as_new_spectra": False,
        "lp_or_old_mathematical_verification_rerun": False,
        "matrix_existence_status": "unsolved",
        "status_count": dict(sorted(Counter(row["status"] for row in candidate).items())),
        "excluded_source_id": sorted(assigned), "remaining_source_id": sorted(remaining),
        "candidate": candidate,
    }


def assess(inputs, final_evidence):
    baseline = load_baseline(inputs)
    required = set(PAIR_FILE_SHA)
    for prefix, extensions in [
        ("spectral_pair_next", [".py", ".json", ".md", "_audit.md"]),
        ("spectral_resultant_squareclass_screen", [".py", ".json", ".md", "_audit.py", "_audit.json"]),
        ("spectral_projection_support", [".py", ".json", ".md", "_audit.py", "_audit.json"]),
    ]:
        required.update(prefix + extension for extension in extensions)
    assert required <= set(final_evidence), "All final proof and independent audit hashes are required"
    inputs.check_map(final_evidence)
    pair = load_pair_projection(inputs, baseline)
    pair_next = load_pair_next(inputs, baseline, final_evidence)
    profile = load_high_degree_profile(inputs, baseline)
    screen = load_resultant_screen(inputs, baseline, profile)
    support = load_support_profile(inputs, baseline)
    assert not (pair["excluded"] | pair_next["excluded"]) & screen["selected"]
    assert profile["rows"][7]["has_simple_quadratic_factor"] is True
    assert profile["rows"][9]["has_simple_quadratic_factor"] is True
    raw_evidence = {
        "pair_projection": pair["excluded"],
        "pair_next": pair_next["excluded"],
        "resultant_squareclass": screen["excluded"],
        "projection_support": support["excluded"],
    }
    result = combine_parent_exclusions(baseline, raw_evidence)
    remaining = set(result["remaining_source_id"])
    for row in result["candidate"]:
        i = row["source_id"]
        row["pair_projection_excluded"] = i in pair["excluded"]
        row["pair_next_excluded"] = i in pair_next["excluded"]
        row["resultant_screen_status"] = ("excluded" if i in screen["excluded"] else
                                          "retained" if i in screen["completed"] else
                                          "pending" if i in screen["pending"] else "outside-selected-high-degree-only")
        row["resultant_screen_parent_complete"] = i in screen["completed"]
        row["resultant_screen_parent_independently_audited"] = i in screen["verified"]
        if i in screen["completed"]:
            row["resultant_record_file"] = screen["metadata"][i]["record_file"]
            row["resultant_record_sha256"] = screen["metadata"][i]["record_sha256"]
        row["projection_support_status"] = ("excluded" if i in support["excluded"] else
                                             "retained" if i in support["completed"] else
                                             "pending" if i in support["pending"] else "outside-B17-remaining")
        row["projection_support_parent_complete"] = i in support["completed"]
        row["projection_support_parent_independently_audited"] = i in support["audited"]
    result.update({
        "scope": "B18 fixed union: B17 baseline plus the source-9 and source-7 full-parent proofs, the authorized high-degree-only resultant screen, and the complete-parent support exclusions; later extensions belong to a separate batch",
        "fixed_new_evidence_file_sha256": dict(sorted(final_evidence.items())),
        "pair_projection_proof_dependency_sha256": pair["proof_file_sha256"],
        "pair_next_proof_dependency_sha256": pair_next["proof_file_sha256"],
        "pair_projection_completion_mode": pair["audit_completion_mode"],
        "pair_next_completion_mode": pair_next["audit_completion_mode"],
        "pair_source_9_unique_compatible_count": pair["pair"]["unique_compatible_integer_count"],
        "pair_source_7_exclusion_uses_auxiliary_pair_table": False,
        "profile_source_count": len(profile["rows"]),
        "profile_high_degree_only_source_id": sorted(profile["high_only"]),
        "resultant_selected_source_id": sorted(screen["selected"]),
        "resultant_completed_source_id": sorted(screen["completed"]),
        "resultant_pending_source_id": sorted(screen["pending"]),
        "resultant_selected_count": len(screen["selected"]),
        "resultant_completed_count": len(screen["completed"]),
        "resultant_assessment_complete": screen["screen"]["assessment_complete"],
        "resultant_independently_audited_parent_count": len(screen["verified"]),
        "resultant_simple_factor_count": screen["audit"]["simple_factor_count"],
        "resultant_joint_class_count": screen["audit"]["joint_class_count"],
        "resultant_verified_farkas_count": screen["audit"]["verified_farkas_count"],
        "resultant_verified_rational_witness_count": screen["audit"]["verified_rational_witness_count"],
        "resultant_zero_target_omitted_cartesian_branch_count": screen["audit"]["omitted_cartesian_zero_target_class_count"],
        "resultant_retained_source_id": sorted(screen["completed"] - screen["excluded"]),
        "resultant_scope_disjoint_from_pair_7_and_9": True,
        "support_selected_source_id": sorted(support["selected"]),
        "support_completed_source_id": sorted(support["completed"]),
        "support_pending_source_id": sorted(support["pending"]),
        "support_independently_audited_source_id": sorted(support["audited"]),
        "support_producer_assessment_complete": support["profile"]["complete"],
        "support_independent_audit_covers_all_completed_parents": support["audited"] == support["completed"],
        "support_all_excluded_parents_independently_audited": support["excluded"] <= support["audited"],
        "support_reported_new_excludes_known_source_9": support["profile"]["new_support_excluded_source_id"],
        "remaining_high_degree_only_count": len(remaining & profile["high_only"]),
        "remaining_no_simple_integer_with_simple_quadratic_count": len((remaining & baseline["no_simple"]) - profile["high_only"]),
        "whole_parent_completion_gate": "A new exclusion requires complete parent coverage and the independent audit of the exact frozen evidence; a complete summary does not imply completion of a partially assessed screen",
        "excluded_from_union_scope": ["conditional 730-edge and triangle geometry", "conditional integer-spectrum-8 branches", "later resultant lattice, field, and extension screens"],
        "limitation": "All included conclusions exclude complete parent spectra. Surviving rational counts, support sizes, or projection branches do not establish compatible integer Seidel matrices. The inherited ordinary and source completeness flags do not resolve matrix existence.",
    })
    return result, baseline["snapshot"]


def markdown(result):
    method_rows = "\n".join(f"| `{name}` | {count} |" for name, count in result["exclusion_method_count"].items())
    raw_rows = "\n".join(
        f"| `{name}` | {len(ids)} | {len(result['new_method_source_id'][name])} |"
        for name, ids in result["raw_new_evidence_source_id"].items())
    overlap_rows = "\n".join(
        f"| `{name}` | {', '.join(map(str, ids)) if ids else '无'} |"
        for name, ids in result["new_evidence_overlap_source_id"].items())
    hashes = "\n".join(f"| `{name}` | `{result['input_sha256'][name]}` |" for name in TOP_INPUT)
    return fr"""# 结式与投影支撑的冻结谱排除联合

## 结果

本记录固定 **B18** 的完整 1718 谱源。继承 B17 的 **1141** 项排除，对四组已冻结的完整父谱证据去重后，新增 **{result['new_excluded_count']}** 项，共排除 **{result['unconditional_excluded_count']}** 谱，剩余 **{result['remaining_count']} = {result['remaining_simple_integer_count']} 含简单整数根 + {result['remaining_no_simple_integer_count']} 无简单整数根** 谱。全部存留谱仍有普通有理删除见证；普通删除待办为 0。

| 排除方法 | 唯一归属谱数 |
| --- | ---: |
{method_rows}

完整逐谱系数键、状态和全部新增排除证据见 [`spectral_exclusion_summary_resultant.json`](spectral_exclusion_summary_resultant.json)。历史四批共二十四份 summary 文件保持原字节；本批也不纳入后续的格、数域或扩展筛选。

## 去重

各方法的原始排除集合全部保留。下表按 source 9 短证、source 7 短证、结式筛选、通用支撑筛选的顺序给每个新谱分配唯一计数方法。

| 新证据 | 原始排除数 | 去重后归属数 |
| --- | ---: | ---: |
{raw_rows}

| 两组证据 | 重复源编号 |
| --- | --- |
{overlap_rows}

原始证据合计 {result['new_evidence_raw_exclusion_count']} 次，重复计数为 {result['new_evidence_duplicate_count']} 次，故新增并集为 {result['new_excluded_count']} 谱。支撑筛选自身的“新增”列表只预先去掉已知 source 9；本联合使用其完整原始排除集合，并额外对 source 7 和结式证据去重。删除类型、联合分支以及同一谱的多份证明都不分别计为父谱。

## 完整父谱证据

[source 9 的投影证明](spectral_pair_projection.md) 先继承全部十二个删型的双删相容性及其唯一整数计数，再以 30 点主块的平方迹 \(870<905\) 排除整个父谱。其辅助秩三缩放不承担排除。两层记录用普通路径、哈希、完整系数和删型顺序接回原源；旧 pair 四文件和新 projection 四文件共同固定。其独立审查采用 Markdown，JSON 没有 `audit_complete` 字段，汇总不虚构这一字段。

[source 7 的直接支撑证明](spectral_pair_next.md) 使用全部十六个普通删型的常数项，迫使秩五的 11 特征空间恰支撑在二十个坐标上，再由 \(380<655\) 得到矛盾。该完整父谱排除不依赖辅助双删表或某一个整数配置；其独立 Markdown 审查也与数据一起固定。

[结式平方类筛选](spectral_resultant_squareclass_screen.md) 的选定范围严格等于已独审因子分类中的 **{result['resultant_selected_count']}** 个仅有三次及以上简单因子的谱。已完成并独审 **{result['resultant_completed_count']}** 个父谱，待处理 {len(result['resultant_pending_source_id'])} 个，`assessment_complete={str(result['resultant_assessment_complete']).lower()}`；检查 {result['resultant_simple_factor_count']} 个简单因子、{result['resultant_joint_class_count']} 个联合分支，并独立验证 {result['resultant_verified_farkas_count']} 份 Farkas 证书和 {result['resultant_verified_rational_witness_count']} 份有理见证。省略的 {result['resultant_zero_target_omitted_cartesian_branch_count']} 个全零笛卡尔分支由多项式目标余式覆盖；没有把数域范数当成可加量。只有逐父 checkpoint 的全部范围和精确哈希均获独审覆盖，才允许计入排除。

[通用投影支撑筛选](spectral_projection_support.md) 在 B17 的 577 个存留谱上使用普通完整 deck 和既有完整投影分支。生产记录完成 {len(result['support_completed_source_id'])} 个，独立审计实际覆盖 {len(result['support_independently_audited_source_id'])} 个；本次纳入的每个支撑排除父谱均在该独审范围内。仅某个投影分支失败不能排除父谱。联合后的无简单整数根存留进一步分为 {result['remaining_high_degree_only_count']} 个仅有高次简单因子的谱，以及 {result['remaining_no_simple_integer_with_simple_quadratic_count']} 个含简单二次因子的谱。

## 来源与重放

所有源编号均为固定 1718 多项式列表的一基位置；谱键是完整原始降幂系数的紧凑 JSON 字节 SHA-256。新输入快照继承 B17 已嵌入的普通生产字节并固定全部外部证据；默认重放使用该快照，不跟随未来生产文件。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_exclusion_summary_resultant.py
```

| 顶层输入 | SHA-256 |
| --- | --- |
{hashes}

## 语义

普通删除保持 `admissible_deletion_complete=true`、`deletion_complete=false`：1214 个同余适用谱已经完成，504 个同余排除谱没有删除 deck。旧 642 个普通有理谱的 289/353 简单整数根分类原样继承，不重新分类。`summary_complete` 只表示本次固定证据的联合已经完整核对，不扩大任何部分筛选的范围。

**矩阵存在性仍未解决。** 保留的有理计数、支撑大小或特征投影分支都不能替代整数计数、共同符号及 Seidel 矩阵实现。本汇总只作来源、身份、完整范围与集合运算检查，没有运行 LP、旧数学求解或新的根分类。
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-input", action="store_true")
    parser.add_argument("--evidence-sha256-file", type=Path)
    args = parser.parse_args()
    started = time.process_time()
    snapshot_path = WORK / (PREFIX + "_input.json")
    if args.freeze_input:
        assert not snapshot_path.exists(), "Refusing replacement of a frozen B18 input"
        assert args.evidence_sha256_file is not None, "A final independently reviewed evidence hash map is required"
        final_evidence = json.loads(args.evidence_sha256_file.read_bytes())
        assert final_evidence and all(isinstance(name, str) and isinstance(digest, str) and len(digest) == 64
                                      for name, digest in final_evidence.items())
        inputs = Input()
    else:
        inputs = Input(json.loads(snapshot_path.read_bytes()))
        final_evidence = inputs.snapshot["final_evidence_sha256"]
    result, previous_snapshot = assess(inputs, final_evidence)
    if args.freeze_input:
        snapshot = {
            "format_version": 1, "frozen_batch": "B18",
            "scope": "Fixed B17 union plus exactly the four B18 full-parent evidence families",
            "final_evidence_sha256": dict(sorted(final_evidence.items())),
            "new_method_priority_order": result["new_method_priority_order"],
            "embedded_utf8_file": previous_snapshot["embedded_utf8_file"],
            "input_sha256": dict(sorted(inputs.checked_sha256.items())),
            "external_file": sorted(set(inputs.checked_sha256) - set(previous_snapshot["embedded_utf8_file"])),
            "replay_rule": "Inherit frozen ordinary production bytes and exact external hashes; later evidence belongs to another batch",
        }
        snapshot_path.write_text(json.dumps(snapshot, indent=2) + "\n")
    else:
        assert inputs.checked_sha256 == inputs.snapshot["input_sha256"]
        assert result["new_method_priority_order"] == inputs.snapshot["new_method_priority_order"]
    result["input_snapshot_file"] = snapshot_path.name
    result["input_snapshot_sha256"] = sha(snapshot_path.read_bytes())
    result["summary_script_sha256"] = sha(Path(__file__).read_bytes())
    result["input_sha256"] = dict(sorted(inputs.checked_sha256.items()))
    result["checked_input_file_count"] = len(inputs.checked_sha256)
    (WORK / (PREFIX + ".json")).write_text(json.dumps(result, indent=2) + "\n")
    (WORK / (PREFIX + ".md")).write_text(markdown(result))
    print(json.dumps({"summary_complete": True, "new_excluded_count": result["new_excluded_count"],
                      "excluded_count": result["unconditional_excluded_count"],
                      "remaining_count": result["remaining_count"],
                      "remaining_simple_integer_count": result["remaining_simple_integer_count"],
                      "remaining_no_simple_integer_count": result["remaining_no_simple_integer_count"],
                      "cpu_seconds": time.process_time() - started}, indent=2))


if __name__ == "__main__":
    main()
