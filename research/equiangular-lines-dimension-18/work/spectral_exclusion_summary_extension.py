"""B19 frozen-source union, preserving the completed and pending parent scopes.

Only the fixed number-field screen, its support continuation, and the mixed
resultant extension contribute.  Old mathematical certificates and the root
classification are inherited through their frozen independent audits.
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import time

from spectral_exclusion_summary_next import Input, indexed, key, sha, unique


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_extension"
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
BASE = "spectral_exclusion_summary_resultant.json"
BASE_AUDIT = "spectral_exclusion_summary_resultant_audit.json"
BASE_INPUT = "spectral_exclusion_summary_resultant_input.json"
BASE_SHA = "63ba00c515e9c62c456fd42386526068c4535191779dc56d8f60ef6a0bf3a99b"
BASE_AUDIT_SHA = "f837ae50253d969ed52abe2d8e65f284c8c699e4506b9d341047e689cfc81806"
BASE_INPUT_SHA = "f9e6c044fc57684415dbae47e034d32493408e557f7c38a9bfc418985ed164da"
FIELD = "spectral_number_field_squareclass_screen.json"
FIELD_AUDIT = "spectral_number_field_squareclass_screen_audit.json"
FIELD_PROFILE = "spectral_number_field_squareclass_screen_profile.json"
FIELD_SUPPORT = "spectral_number_field_support.json"
FIELD_SUPPORT_AUDIT = "spectral_number_field_support_audit.json"
EXTENSION = "spectral_resultant_squareclass_extension.json"
EXTENSION_AUDIT = "spectral_resultant_squareclass_extension_audit.json"
TOP_INPUT = [SOURCE, BASE, BASE_AUDIT, BASE_INPUT, FIELD, FIELD_AUDIT,
             FIELD_PROFILE, FIELD_SUPPORT, FIELD_SUPPORT_AUDIT, EXTENSION, EXTENSION_AUDIT]


def load_baseline(inputs):
    """Bind all thirty historical summary files and their original inputs."""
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
    old_files = dict(audit["previous_twenty_four_file_sha256"])
    assert len(old_files) == 24
    old_files.update(audit["artifact_sha256"])
    old_files[BASE_AUDIT] = BASE_AUDIT_SHA
    old_files["spectral_exclusion_summary_resultant_audit.py"] = audit["audit_script_sha256"]
    assert len(old_files) == 30
    inputs.check_map(old_files)
    assert base["input_sha256"] == snapshot["input_sha256"]
    for name, entry in snapshot["embedded_utf8_file"].items():
        assert sha(entry["content"].encode()) == entry["sha256"] == snapshot["input_sha256"][name]
        inputs.check(name, entry["sha256"])
    for name in snapshot["external_file"]:
        inputs.check(name, snapshot["input_sha256"][name])
    assert base["summary_complete"] is True and base["source_enumeration_complete"] is True
    assert base["source_sha256"] == audit["source_sha256"] == SOURCE_SHA
    coefficient = {i: row["coefficient"] for i, row in enumerate(source["polynomial"], 1)}
    all_id = set(coefficient)
    assert len(all_id) == source["polynomial_count"] == 1718
    keys = {i: key(values) for i, values in coefficient.items()}
    unique(list(keys.values()))
    rows = indexed(base["candidate"], keys)
    assert set(rows) == all_id
    for i, row in rows.items():
        assert row["F_coefficient_descending"] == coefficient[i]
    excluded = unique(base["excluded_source_id"])
    remaining = unique(base["remaining_source_id"])
    assert len(excluded) == base["unconditional_excluded_count"] == audit["unconditional_excluded_count"] == 1403
    assert len(remaining) == base["remaining_count"] == audit["remaining_count"] == 315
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
    assert len(remaining & simple) == base["remaining_simple_integer_count"] == 223
    assert len(remaining & no_simple) == base["remaining_no_simple_integer_count"] == 92
    assert base["ordinary_pending_count"] == 0
    assert base["deletion_complete"] is False and base["admissible_deletion_complete"] is True
    high_only = unique(base["profile_high_degree_only_source_id"])
    assert len(high_only) == 258
    assert len(high_only & remaining) == base["remaining_high_degree_only_count"] == 22
    assert len((no_simple & remaining) - high_only) == base["remaining_no_simple_integer_with_simple_quadratic_count"] == 70
    return {"source": source, "base": base, "audit": audit, "snapshot": snapshot,
            "old_file_sha256": old_files, "coefficient": coefficient, "keys": keys,
            "all_id": all_id, "rows": rows, "excluded": excluded, "remaining": remaining,
            "methods": methods, "simple": simple, "no_simple": no_simple, "high_only": high_only}


def ordinary_identity(inputs, baseline, source_id, filename, digest, read_body=False):
    row = baseline["rows"][source_id]
    assert filename == row["ordinary_record_file"]
    assert digest == row["ordinary_record_sha256"]
    assert Path(filename).stem == baseline["keys"][source_id]
    inputs.check(filename, digest)
    if read_body:
        ordinary = inputs.json(filename)
        assert ordinary["complete"] is True
        assert ordinary["F_coefficient"] == baseline["coefficient"][source_id]
        assert len(ordinary["deck"]) == ordinary["deck_size"]
        return ordinary


def records_by_id(records):
    result = {record["source_id"]: record for record in records}
    assert len(result) == len(records), "Repeated parent ID in evidence"
    return result


def load_field_screen(inputs, baseline):
    screen, audit = inputs.json(FIELD), inputs.json(FIELD_AUDIT)
    assert audit["audit_complete"] is True
    inputs.check("spectral_number_field_squareclass_screen_audit.py", audit["auditor_sha256"])
    inputs.check_map(screen["input_sha256"])
    inputs.check_map(audit["verified_input_sha256"])
    assert all(audit["verified_input_sha256"][name] == digest for name, digest in screen["input_sha256"].items())
    assert screen["producer_sha256"] == sha(inputs.read("spectral_number_field_squareclass_screen.py"))
    selected = unique(screen["selected_source_id"])
    completed = unique(screen["completed_source_id"])
    pending = unique(screen["pending_source_id"])
    assert selected == unique(audit["selected_source_id"]) == unique(baseline["base"]["resultant_retained_source_id"])
    assert selected == baseline["remaining"] & baseline["high_only"]
    assert len(selected) == screen["selected_parent_count"] == 22
    assert selected == completed | pending and not completed & pending
    assert screen["assessment_complete"] == (not pending)
    assert screen["active_source_id"] == audit["active_source_id"]
    metadata, verified = records_by_id(screen["candidate"]), records_by_id(audit["candidate"])
    assert set(metadata) == set(verified) == completed
    assert len(completed) == screen["completed_parent_count"]
    excluded = unique(screen["excluded_source_id"])
    assert excluded == unique(audit["excluded_source_id"]) and excluded <= completed
    assert unique(screen["retained_source_id"]) == unique(audit["retained_source_id"]) == completed - excluded
    assert unique(screen["inherited_excluded_norm_source_id"]) == unique(baseline["base"]["raw_new_evidence_source_id"]["resultant_squareclass"])
    total_old = total_sub = total_farkas = total_primal = total_union = 0
    for i in sorted(completed):
        row, checked = metadata[i], verified[i]
        assert row["complete"] is True and checked["audit_complete"] is True
        assert checked["simple_factor_target_residue_nonzero"] is True
        ordinary_identity(inputs, baseline, i, row["ordinary_record_file"], row["ordinary_record_sha256"])
        base_row = baseline["rows"][i]
        assert row["old_norm_record_file"] == base_row["resultant_record_file"]
        assert row["old_norm_record_sha256"] == base_row["resultant_record_sha256"]
        inputs.check(row["old_norm_record_file"], row["old_norm_record_sha256"])
        old = inputs.json(row["old_norm_record_file"])
        assert old["complete"] is True and old["source_id"] == i
        old = old["candidate"]
        assert old["complete"] is True and old["source_id"] == i and old["excluded"] is False
        assert old["ordinary_record_file"] == row["ordinary_record_file"]
        assert old["ordinary_record_sha256"] == row["ordinary_record_sha256"]
        assert row["old_feasible_joint_class_index"] == checked["old_feasible_joint_class_index"] == old["rationally_feasible_joint_class_index"]
        assert row["old_allowed_union_deletion_index"] == old["deletion_index_after_feasible_joint_class_union"]
        assert checked["old_allowed_union_type_count"] == len(row["old_allowed_union_deletion_index"])
        assert [branch["old_joint_class_index"] for branch in row["branch"]] == row["old_feasible_joint_class_index"]
        assert len(row["branch"]) == len(checked["branch"])
        parent_primal = 0
        retained_union = set()
        for branch, branch_checked in zip(row["branch"], checked["branch"]):
            old_j = branch["old_joint_class_index"]
            old_branch = old["joint_class"][old_j]
            assert branch_checked["old_joint_class_index"] == old_j
            assert old_branch["configuration"]["status"] == "rationally feasible"
            assert branch["old_compatible_class_index_by_factor"] == old_branch["compatible_class_index_by_factor"]
            assert branch["old_allowed_deletion_index"] == old_branch["allowed_deletion_index"]
            assert branch_checked["old_allowed_type_count"] == len(branch["old_allowed_deletion_index"])
            assert branch_checked["complete_class_coverage_verified"] is True
            assert branch_checked["greedy_comparison_order_verified"] is True
            assert branch["conservative_whole_branch_fallback"] == branch_checked["conservative_whole_branch_fallback"]
            factor = old["factor_profile"][branch["factor_index"]]["factor"]
            assert row["factor_polynomial_descending"] == factor["polynomial_descending"]
            assert row["factor_degree"] == checked["factor_degree"] == factor["degree"]
            assert len(branch["subbranch"]) == len(branch_checked["subbranch"])
            unique([sub["number_field_class_index"] for sub in branch["subbranch"]])
            for sub, sub_checked in zip(branch["subbranch"], branch_checked["subbranch"]):
                assert sub["number_field_class_index"] == sub_checked["number_field_class_index"]
                assert sub["allowed_deletion_index"] == sub_checked["allowed_deletion_index"]
                status = sub["configuration"]["status"]
                assert status == sub_checked["status"] and status in {"infeasible", "rationally feasible"}
                total_sub += 1
                if status == "rationally feasible":
                    parent_primal += 1
                    total_primal += 1
                    retained_union.update(sub["allowed_deletion_index"])
                else:
                    total_farkas += 1
            total_old += 1
        assert row["excluded"] == checked["excluded"] == (parent_primal == 0) == (i in excluded)
        assert row["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == sorted(retained_union)
        total_union += len(retained_union)
    assert total_old == screen["completed_old_feasible_branch_count"] == audit["old_feasible_branch_count"]
    assert total_sub == screen["subbranch_count"] == audit["subbranch_count"]
    assert total_farkas == screen["farkas_certificate_count"] == audit["farkas_certificate_count"]
    assert total_primal == screen["rational_witness_count"] == audit["rational_witness_count"]
    assert total_union == screen["retained_union_type_count"] == audit["retained_union_type_count"]
    return {"screen": screen, "audit": audit, "metadata": metadata, "verified": verified,
            "selected": selected, "completed": completed, "pending": pending, "excluded": excluded}


def load_field_support(inputs, baseline, field):
    support, audit = inputs.json(FIELD_SUPPORT), inputs.json(FIELD_SUPPORT_AUDIT)
    assert audit["audit_complete"] is True
    assert audit["source_sha256"] == sha(inputs.read(FIELD_SUPPORT))
    inputs.check("spectral_number_field_support_audit.py", audit["audit_source_sha256"])
    inputs.check_map(support["input_sha256"])
    inputs.check_map(audit["verified_input_sha256"])
    assert all(audit["verified_input_sha256"][name] == digest for name, digest in support["input_sha256"].items())
    assert audit["all_twenty_branch_identities_and_full_allowed_lists_verified"] is True
    assert audit["all_inherited_rational_witnesses_reverified"] is True
    assert audit["all_frozen_inputs_unchanged_after_audit"] is True
    selected = unique(support["selected_source_id"])
    completed = unique(support["completed_source_id"])
    pending = unique(support["pending_source_id"])
    assert selected == field["completed"] - field["excluded"]
    assert unique(support["inherited_number_field_excluded_source_id"]) == field["excluded"]
    assert selected == completed | pending and not completed & pending
    assert support["assessment_complete"] == (not pending)
    metadata, verified = records_by_id(support["candidate"]), records_by_id(audit["candidate"])
    assert set(metadata) == set(verified) == completed
    assert len(completed) == audit["completed_parent_count"]
    excluded = unique(support["excluded_source_id"])
    assert excluded == unique(audit["excluded_source_id"]) and excluded <= completed
    assert unique(support["retained_source_id"]) == unique(audit["retained_source_id"]) == completed - excluded
    old_support = records_by_id(inputs.json("spectral_projection_support.json")["candidate"])
    old_checked = records_by_id(inputs.json("spectral_projection_support_audit.json")["candidate"])
    total_branch = total_retained = total_union = 0
    for i in sorted(completed):
        row, checked = metadata[i], verified[i]
        assert row["complete"] is True and checked["audit"] == "pass"
        assert checked["F_and_all_deletion_columns_bound_to_frozen_ordinary_record"] is True
        ordinary = ordinary_identity(inputs, baseline, i, row["ordinary_record_file"], row["ordinary_record_sha256"], read_body=True)
        assert row["F_coefficient_descending"] == baseline["coefficient"][i]
        assert row["ordinary_deletion_deck_size"] == ordinary["deck_size"]
        assert old_support[i]["complete"] is True and old_support[i]["parent_excluded"] is False
        assert old_checked[i]["audit"] == "pass" and old_checked[i]["parent_excluded"] is False
        assert row["projection_factor"] == old_support[i]["factor"]
        inherited = []
        for branch in field["metadata"][i]["branch"]:
            for sub in branch["subbranch"]:
                if sub["configuration"]["status"] == "rationally feasible":
                    inherited.append((branch["old_joint_class_index"], sub["number_field_class_index"], sub["allowed_deletion_index"]))
        actual = [(branch["old_joint_class_index"], branch["number_field_class_index"], branch["allowed_deletion_index"]) for branch in row["branch"]]
        assert actual == inherited and actual
        assert len(row["branch"]) == len(checked["branch"])
        retained_branch = []
        retained_union = set()
        for branch, branch_checked in zip(row["branch"], checked["branch"]):
            assert branch_checked["audit"] == "pass"
            for name in ["old_joint_class_index", "number_field_class_index", "allowed_deletion_index", "excluded"]:
                assert branch[name] == branch_checked[name]
            assert [factor["factor_index"] for factor in branch["factor_support"]] == list(range(len(row["projection_factor"])))
            assert branch["excluded"] == any(factor["excluded"] for factor in branch["factor_support"])
            if not branch["excluded"]:
                retained_branch.append([branch["old_joint_class_index"], branch["number_field_class_index"]])
                retained_union.update(branch["allowed_deletion_index"])
            total_branch += 1
        assert row["retained_branch"] == retained_branch
        assert row["excluded"] == checked["excluded"] == (not retained_branch) == (i in excluded)
        assert row["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == sorted(retained_union)
        total_retained += len(retained_branch)
        total_union += len(retained_union)
    assert total_branch == support["completed_branch_count"] == audit["completed_branch_count"]
    assert total_retained == support["retained_branch_count"] == audit["retained_branch_count"]
    assert total_branch - total_retained == support["excluded_branch_count"]
    assert total_union == support["retained_union_type_count"] == audit["retained_union_type_count"]
    return {"support": support, "audit": audit, "metadata": metadata, "verified": verified,
            "selected": selected, "completed": completed, "pending": pending, "excluded": excluded}


def load_mixed_domain(inputs, baseline):
    """Recover the authorized mixed domain and each still-valid old branch."""
    profile = inputs.json("spectral_resultant_squareclass_profile.json")
    profile_audit = inputs.json("spectral_resultant_squareclass_profile_audit.json")
    support = inputs.json("spectral_projection_support.json")
    support_audit = inputs.json("spectral_projection_support_audit.json")
    assert profile["factor_profile_complete"] is True
    assert profile_audit["audit_complete"] is True and profile_audit["factor_profile_complete"] is True
    assert support_audit["audit_complete"] is True and support_audit["audit"] == "pass"
    assert support_audit["branch_source_coverage_and_ordinary_index_binding_checked"] is True
    factor_rows = records_by_id(profile["candidate"])
    factor_checked = records_by_id(profile_audit["candidate"])
    support_rows = records_by_id(support["candidate"])
    support_checked = records_by_id(support_audit["candidate"])
    selected = set()
    inherited = {}
    rejected = {}
    high_factor_count = 0
    for i in sorted(baseline["remaining"]):
        row, checked = factor_rows[i], factor_checked[i]
        assert checked["complete"] is True
        assert checked["minimal_polynomial_and_factor_product_verified"] is True
        assert row["factor"] == checked["factor"]
        degrees = row["simple_factor_degree"]
        assert degrees == checked["simple_factor_degree"]
        if not (any(degree >= 3 for degree in degrees) and any(degree <= 2 for degree in degrees)):
            continue
        selected.add(i)
        high_factor_count += sum(factor["simple"] and factor["degree"] >= 3 for factor in row["factor"])
        support_row = support_rows[i]
        assert support_row["complete"] is True and support_row["parent_excluded"] is False
        assert support_checked[i]["audit"] == "pass" and support_checked[i]["parent_excluded"] is False
        for field in ["ordinary_record_file", "ordinary_record_sha256"]:
            assert row[field] == support_row[field] == baseline["rows"][i][field]
        inherited[i], rejected[i] = [], []
        for case_index, case in enumerate(support_row["case"]):
            if case["family"] == "ordinary":
                continue
            identity = {"support_case_index": case_index, "family": case["family"],
                        "source_file": case["source_file"], "joint_class_index": case["joint_class_index"]}
            if case["excluded"]:
                rejected[i].append(identity)
            else:
                identity.update({"source_sha256": support["input_sha256"][case["source_file"]],
                                 "allowed_deletion_index": case["allowed_deletion_index"],
                                 "ordinary_record_file": support_row["ordinary_record_file"],
                                 "ordinary_record_sha256": support_row["ordinary_record_sha256"],
                                 "ordinary_allowed_columns_checked_equal": True})
                inherited[i].append(identity)
        assert inherited[i], "A retained mixed parent must retain an old complete branch"
    assert len(selected) == 246
    assert not selected & baseline["high_only"]
    assert sum(map(len, inherited.values())) == 434
    assert sum(map(len, rejected.values())) == 163
    assert high_factor_count == 247
    return {"selected": selected, "factor_rows": factor_rows,
            "inherited": inherited, "rejected": rejected, "high_factor_count": high_factor_count}


def load_extension(inputs, baseline, domain):
    """Bind every completed mixed parent to its separately inherited branches."""
    screen, audit = inputs.json(EXTENSION), inputs.json(EXTENSION_AUDIT)
    assert audit["audit_complete"] is True
    assert audit["complete_checkpoint_discovery_matches_manifest"] is True
    assert screen["input_sha256"] == audit["input_sha256"]
    for mapping in [screen["input_sha256"], audit["artifact_sha256"],
                    audit["independent_arithmetic_and_profile_sha256"],
                    audit["verified_consumed_inherited_input_sha256"],
                    audit["checkpoint_sha256"], audit["ordinary_record_sha256"]]:
        inputs.check_map(mapping)
    for flag in ["uses_inherited_branch_union_as_lp_domain", "support_moment_intervals_added_to_lp"]:
        assert screen[flag] is False and audit[flag] is False
    selected = unique(screen["selected_source_id"])
    completed = unique(screen["completed_source_id"])
    pending = unique(screen["pending_source_id"])
    assert selected == unique(audit["selected_source_id"]) == domain["selected"]
    assert completed == unique(audit["completed_source_id"])
    assert pending == unique(audit["pending_source_id"])
    assert selected == completed | pending and not completed & pending
    assert screen["assessment_complete"] == audit["audited_assessment_complete"] == (not pending)
    assert screen["interrupted_source_id"] == audit["interrupted_source_id"]
    assert len(selected) == screen["selected_count"] == audit["selected_count"]
    assert len(completed) == screen["completed_count"] == audit["completed_count"]
    assert screen["selected_simple_high_degree_factor_count"] == domain["high_factor_count"]
    assert screen["selected_inherited_branch_count"] == sum(map(len, domain["inherited"].values()))
    assert screen["selected_support_rejected_old_projection_branch_count"] == sum(map(len, domain["rejected"].values()))
    assert screen["selected_old_projection_branch_count"] == audit["selected_old_projection_branch_count"] == (
        screen["selected_inherited_branch_count"] + screen["selected_support_rejected_old_projection_branch_count"])
    metadata, verified = records_by_id(screen["candidate"]), records_by_id(audit["candidate"])
    assert set(metadata) == set(verified) == completed
    excluded = unique(screen["excluded_source_id"])
    assert excluded == unique(audit["excluded_source_id"]) and excluded <= completed
    assert unique(screen["retained_source_id"]) == unique(audit["retained_source_id"]) == completed - excluded
    assert set(audit["checkpoint_sha256"]) == {row["record_file"] for row in metadata.values()}
    assert set(audit["ordinary_record_sha256"]) == {row["ordinary_record_file"] for row in metadata.values()}
    total = Counter()
    for i in sorted(completed):
        row, checked = metadata[i], verified[i]
        for flag in ["complete", "inherited_branch_coverage_complete", "factor_certificate_coverage_complete", "joint_certificate_coverage_complete"]:
            assert checked[flag] is True
        assert row["complete"] is True
        for name in ["record_file", "record_sha256", "ordinary_record_file", "ordinary_record_sha256"]:
            assert row[name] == checked[name]
        assert audit["checkpoint_sha256"][row["record_file"]] == row["record_sha256"]
        assert audit["ordinary_record_sha256"][row["ordinary_record_file"]] == row["ordinary_record_sha256"]
        ordinary_identity(inputs, baseline, i, row["ordinary_record_file"], row["ordinary_record_sha256"])
        wrapper = inputs.json(row["record_file"])
        assert wrapper["format"] == 1 and wrapper["complete"] is True and wrapper["source_id"] == i
        assert wrapper["input_sha256"] == screen["input_sha256"]
        record = wrapper["candidate"]
        assert record["complete"] is True and record["source_id"] == i
        for name in ["ordinary_record_file", "ordinary_record_sha256", "deletion_deck_size"]:
            assert record[name] == row[name]
        assert record["minimal_polynomial_descending"] == domain["factor_rows"][i]["minimal_polynomial_descending"]
        assert record["distinct_eigenvalue_count"] == domain["factor_rows"][i]["distinct_eigenvalue_count"]
        assert record["deletion_deck_size"] == domain["factor_rows"][i]["deletion_deck_size"]
        assert record["inherited_branch"] == domain["inherited"][i]
        assert record["support_excluded_inherited_branch"] == domain["rejected"][i]
        assert record["original_integer_normalization_used"] is True
        for flag in ["uses_inherited_branch_union_as_lp_domain", "support_moment_intervals_added_to_lp", "uses_prime_factorization"]:
            assert record[flag] is False
        expected_factor = [factor for factor in domain["factor_rows"][i]["factor"] if factor["simple"] and factor["degree"] >= 3]
        assert [factor["factor"] for factor in record["factor_profile"]] == expected_factor
        assert len(record["factor_profile"]) == len(checked["factor_profile"]) == row["simple_high_degree_factor_count"]
        for factor, factor_checked in zip(record["factor_profile"], checked["factor_profile"]):
            for name in ["polynomial_descending", "degree", "derivative_resultant"]:
                assert factor["factor"][name] == factor_checked[name]
            assert factor_checked["fixed_norm_cross_check_verified"] is True
            assert any(factor_checked["nonzero_target_residue_ascending"])
            assert len(factor["diagonal"]) == factor_checked["verified_diagonal_resultant_count"] == record["deletion_deck_size"]
        assert len(record["joint_class"]) == len(checked["verified_joint_class"]) == row["joint_class_count"]
        feasible = []
        branch_joint = Counter()
        branch_primal = Counter()
        for j, (joint, joint_checked) in enumerate(zip(record["joint_class"], checked["verified_joint_class"])):
            branch_index = joint["inherited_branch_index"]
            assert 0 <= branch_index < len(record["inherited_branch"])
            assert joint_checked["joint_class_index"] == j and joint_checked["inherited_branch_index"] == branch_index
            status = joint["configuration"]["status"]
            assert status == joint_checked["status"] and status in {"infeasible", "rationally feasible"}
            branch_joint[branch_index] += 1
            if status == "rationally feasible":
                feasible.append(j)
                branch_primal[branch_index] += 1
            else:
                total["verified_farkas_count"] += 1
        assert feasible == record["rationally_feasible_joint_class_index"]
        assert len(feasible) == row["rationally_feasible_joint_class_count"] == checked["rationally_feasible_joint_class_count"]
        assert len(record["inherited_branch"]) == len(checked["inherited_branch"]) == row["inherited_branch_count"]
        for branch_index, (branch, branch_checked) in enumerate(zip(record["inherited_branch"], checked["inherited_branch"])):
            assert branch_checked["complete"] is True and branch_checked["inherited_branch_index"] == branch_index
            for name in ["support_case_index", "family", "source_file", "source_sha256", "joint_class_index"]:
                assert branch[name] == branch_checked[name]
            inputs.check(branch["source_file"], branch["source_sha256"])
            assert branch_checked["original_allowed_column_count"] == len(branch["allowed_deletion_index"])
            assert branch_checked["joint_class_count"] == branch_joint[branch_index]
            assert branch_checked["rationally_feasible_joint_class_count"] == branch_primal[branch_index]
            assert branch_checked["excluded_after_new_norm_conditions"] == (branch_primal[branch_index] == 0)
        assert record["excluded"] == row["excluded"] == checked["excluded"] == (not feasible) == (i in excluded)
        assert len(record["omitted_zero_target_prefix"]) == len(checked["omitted_zero_target_prefix"]) == row["omitted_zero_target_prefix_count"]
        for prefix, prefix_checked in zip(record["omitted_zero_target_prefix"], checked["omitted_zero_target_prefix"]):
            for name in ["inherited_branch_index", "factor_index", "prefix_class_index"]:
                assert prefix[name] == prefix_checked[name]
        total["omitted_cartesian_zero_target_class_count"] += checked["omitted_cartesian_zero_target_class_count"]
        assert checked["omitted_cartesian_zero_target_class_count"] == len(checked["omitted_cartesian_zero_target_class"])
        for name in ["simple_high_degree_factor_count", "inherited_branch_count", "support_rejected_old_projection_branch_count",
                     "deletion_deck_size", "diagonal_resultant_count", "joint_class_count", "rationally_feasible_joint_class_count",
                     "omitted_zero_target_prefix_count", "deletion_type_count_in_inherited_branch_union",
                     "deletion_type_count_after_local_divisibility", "deletion_type_count_after_inherited_and_local_intersection",
                     "deletion_type_count_after_feasible_joint_class_union"]:
            assert row[name] == checked[name]
            total[name] += row[name]
    for name, count in total.items():
        assert count == audit[name]
        if "completed_" + name in screen:
            assert count == screen["completed_" + name]
    return {"screen": screen, "audit": audit, "metadata": metadata, "verified": verified,
            "selected": selected, "completed": completed, "pending": pending, "excluded": excluded}


def combine_parent_exclusions(baseline, evidence):
    """Preserve raw evidence and assign each new parent one counting method."""
    methods = {name: set(ids) for name, ids in baseline["methods"].items()}
    raw = {name: unique(list(ids)) for name, ids in evidence.items()}
    assigned = set(baseline["excluded"])
    contributions = {}
    for name, ids in raw.items():
        assert name not in methods and ids <= baseline["remaining"]
        contributions[name] = ids - assigned
        methods[name] = contributions[name]
        assigned |= ids
    added = assigned - baseline["excluded"]
    remaining = baseline["all_id"] - assigned
    assert set.union(*methods.values()) == assigned
    assert sum(map(len, methods.values())) == len(assigned)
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
        "format_version": 1, "frozen_batch": "B19", "summary_complete": True,
        "source_file": SOURCE, "source_sha256": SOURCE_SHA,
        "source_enumeration_complete": True, "source_count": len(baseline["all_id"]),
        "baseline_summary_file": BASE, "baseline_summary_sha256": BASE_SHA,
        "baseline_audit_file": BASE_AUDIT, "baseline_audit_sha256": BASE_AUDIT_SHA,
        "previous_thirty_summary_files_unchanged": True,
        "baseline_excluded_count": len(baseline["excluded"]), "baseline_remaining_count": len(baseline["remaining"]),
        "new_excluded_source_id": sorted(added), "new_excluded_count": len(added),
        "new_method_priority_order": list(raw),
        "raw_new_evidence_source_id": {name: sorted(ids) for name, ids in raw.items()},
        "new_method_source_id": {name: sorted(ids) for name, ids in contributions.items()},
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
        "remaining_high_degree_only_count": len(remaining & baseline["high_only"]),
        "remaining_no_simple_integer_with_simple_quadratic_count": len((remaining & baseline["no_simple"]) - baseline["high_only"]),
        "inherited_simple_integer_classification_recomputed": False,
        "conditional_geometric_cases_counted_as_new_spectra": False,
        "lp_or_old_mathematical_verification_rerun": False,
        "matrix_existence_status": "unsolved",
        "status_count": dict(sorted(Counter(row["status"] for row in candidate).items())),
        "excluded_source_id": sorted(assigned), "remaining_source_id": sorted(remaining), "candidate": candidate,
    }


def assess(inputs, final_evidence):
    baseline = load_baseline(inputs)
    required = {"spectral_number_field_squareclass_screen" + suffix for suffix in
                [".py", ".json", ".md", "_audit.py", "_audit.json", "_profile.json"]}
    required |= {prefix + suffix for prefix in ["spectral_number_field_support", "spectral_resultant_squareclass_extension"]
                 for suffix in [".py", ".json", ".md", "_audit.py", "_audit.json"]}
    assert set(final_evidence) == required
    inputs.check_map(final_evidence)
    field = load_field_screen(inputs, baseline)
    support = load_field_support(inputs, baseline, field)
    domain = load_mixed_domain(inputs, baseline)
    extension = load_extension(inputs, baseline, domain)
    assert not field["selected"] & extension["selected"]
    assert not field["excluded"] & support["selected"]
    evidence = {"number_field_squareclass": field["excluded"],
                "number_field_support": support["excluded"],
                "resultant_squareclass_extension": extension["excluded"]}
    result = combine_parent_exclusions(baseline, evidence)
    for row in result["candidate"]:
        i = row["source_id"]
        for name, family in [("number_field", field), ("number_field_support", support), ("resultant_extension", extension)]:
            row[name + "_status"] = ("excluded" if i in family["excluded"] else "retained" if i in family["completed"] else
                                     "pending" if i in family["pending"] else "outside-selected-scope")
            row[name + "_parent_complete"] = i in family["completed"]
            row[name + "_parent_independently_audited"] = i in family["verified"]
        if i in extension["completed"]:
            row["resultant_extension_record_file"] = extension["metadata"][i]["record_file"]
            row["resultant_extension_record_sha256"] = extension["metadata"][i]["record_sha256"]
    result.update({
        "scope": "B19 fixed union: B18 baseline plus the frozen number-field squareclass screen, its support continuation, and the bounded mixed-factor resultant extension; later extensions belong to another batch",
        "fixed_new_evidence_file_sha256": dict(sorted(final_evidence.items())),
        "profile_high_degree_only_source_id": sorted(baseline["high_only"]),
        "number_field_selected_source_id": sorted(field["selected"]),
        "number_field_completed_source_id": sorted(field["completed"]),
        "number_field_pending_source_id": sorted(field["pending"]),
        "number_field_retained_source_id": sorted(field["completed"] - field["excluded"]),
        "number_field_assessment_complete": field["screen"]["assessment_complete"],
        "number_field_old_branch_count": field["audit"]["old_feasible_branch_count"],
        "number_field_subbranch_count": field["audit"]["subbranch_count"],
        "number_field_verified_farkas_count": field["audit"]["farkas_certificate_count"],
        "number_field_verified_rational_witness_count": field["audit"]["rational_witness_count"],
        "number_field_support_selected_source_id": sorted(support["selected"]),
        "number_field_support_completed_source_id": sorted(support["completed"]),
        "number_field_support_pending_source_id": sorted(support["pending"]),
        "number_field_support_retained_source_id": sorted(support["completed"] - support["excluded"]),
        "number_field_support_assessment_complete": support["support"]["assessment_complete"],
        "number_field_support_branch_count": support["audit"]["completed_branch_count"],
        "number_field_support_retained_branch_count": support["audit"]["retained_branch_count"],
        "resultant_extension_selected_source_id": sorted(extension["selected"]),
        "resultant_extension_completed_source_id": sorted(extension["completed"]),
        "resultant_extension_pending_source_id": sorted(extension["pending"]),
        "resultant_extension_retained_source_id": sorted(extension["completed"] - extension["excluded"]),
        "resultant_extension_assessment_complete": extension["screen"]["assessment_complete"],
        "resultant_extension_simple_high_degree_factor_count": extension["audit"]["simple_high_degree_factor_count"],
        "resultant_extension_selected_old_projection_branch_count": extension["audit"]["selected_old_projection_branch_count"],
        "resultant_extension_inherited_branch_count": extension["audit"]["inherited_branch_count"],
        "resultant_extension_support_rejected_old_projection_branch_count": extension["audit"]["support_rejected_old_projection_branch_count"],
        "resultant_extension_joint_class_count": extension["audit"]["joint_class_count"],
        "resultant_extension_verified_farkas_count": extension["audit"]["verified_farkas_count"],
        "resultant_extension_verified_rational_witness_count": extension["audit"]["rationally_feasible_joint_class_count"],
        "resultant_extension_omitted_cartesian_zero_target_class_count": extension["audit"]["omitted_cartesian_zero_target_class_count"],
        "resultant_extension_omitted_zero_target_prefix_count": extension["audit"]["omitted_zero_target_prefix_count"],
        "new_parent_proof_sets_pairwise_disjoint": all(not ids for ids in result["new_evidence_overlap_source_id"].values()),
        "whole_parent_completion_gate": "A new exclusion requires complete parent coverage and the independent audit of the exact frozen evidence; a complete summary does not imply completion of a partially assessed screen",
        "excluded_from_union_scope": ["conditional K3 and integer-spectrum-8 geometry", "integer resultant lattice and order/parity profiles without new whole-parent exclusions", "later number-field, support, or mod-4 extension batches"],
        "limitation": "All included conclusions exclude complete parent spectra. Surviving rational counts and projection branches do not establish compatible integer Seidel matrices. Inherited ordinary and source completeness flags do not resolve matrix existence.",
    })
    return result, baseline["snapshot"]


def markdown(result):
    method_rows = "\n".join(f"| `{name}` | {count} |" for name, count in result["exclusion_method_count"].items())
    raw_rows = "\n".join(f"| `{name}` | {len(ids)} | {len(result['new_method_source_id'][name])} |" for name, ids in result["raw_new_evidence_source_id"].items())
    overlap_rows = "\n".join(f"| `{name}` | {', '.join(map(str, ids)) if ids else '无'} |" for name, ids in result["new_evidence_overlap_source_id"].items())
    hashes = "\n".join(f"| `{name}` | `{result['input_sha256'][name]}` |" for name in TOP_INPUT)
    return f"""# 数域与混合结式扩展的冻结谱排除联合

## 结果

本记录固定 **B19** 的完整 1718 谱源。继承 B18 的 **1403** 项排除，对三组已冻结并独立审计的完整父谱证据取并集，新增 **{result['new_excluded_count']}** 项，共排除 **{result['unconditional_excluded_count']}** 谱，剩余 **{result['remaining_count']} = {result['remaining_simple_integer_count']} 含简单整数根 + {result['remaining_no_simple_integer_count']} 无简单整数根** 谱。全部存留谱仍有普通有理删除见证；普通删除待办为 0。

| 排除方法 | 唯一归属谱数 |
| --- | ---: |
{method_rows}

完整逐谱系数键、状态和全部新增排除证据见 [`spectral_exclusion_summary_extension.json`](spectral_exclusion_summary_extension.json)。历史五批共三十份 summary 文件保持原字节；本批不纳入后续的数域、支撑或模四扩展。

## 去重

各方法的原始排除集合全部保留。计数优先顺序为数域平方类筛选、其支撑续筛、混合结式扩展。

| 新证据 | 原始排除数 | 去重后归属数 |
| --- | ---: | ---: |
{raw_rows}

| 两组证据 | 重复源编号 |
| --- | --- |
{overlap_rows}

原始证据合计 {result['new_evidence_raw_exclusion_count']} 次，重复计数为 {result['new_evidence_duplicate_count']} 次，故新增并集为 {result['new_excluded_count']} 谱。数域范围为 B18 存留中仅有高次简单因子的 22 谱，支撑续筛只取其中数域筛选后的 19 个存留；混合扩展要求同时有高次与一次或二次简单因子，因此三组新排除集合互不相交。删除类型、联合分支以及同一谱的多份证明都不分别计为父谱。

## 完整父谱证据

[数域平方类筛选](spectral_number_field_squareclass_screen.md) 完成并独审 {len(result['number_field_completed_source_id'])}/{len(result['number_field_selected_source_id'])} 个选定父谱，待办 {len(result['number_field_pending_source_id'])} 个。其 {result['number_field_old_branch_count']} 个旧有理可行结式分支细分为 {result['number_field_subbranch_count']} 个数域分支，独立核验 {result['number_field_verified_farkas_count']} 份 Farkas 证书和 {result['number_field_verified_rational_witness_count']} 份有理见证，排除 source 266、324、1191。旧普通删型路径、哈希、旧结式联合编号和完整有序允许列表逐层绑定；不能把旧分支的并集当成单一分支。

[数域支撑续筛](spectral_number_field_support.md) 完成并独审 {len(result['number_field_support_completed_source_id'])}/{len(result['number_field_support_selected_source_id'])} 个父谱、全部 {result['number_field_support_branch_count']} 个旧数域有理分支，待办 {len(result['number_field_support_pending_source_id'])} 个。按旧结式编号、数域类编号及完整有序允许列表三者核对每条分支，再继承普通 deck 上的投影因子施加支撑必要条件，排除 source 82、447、510；余下 {result['number_field_support_retained_branch_count']} 个分支属于必要条件存留，不是矩阵构造。

[混合结式扩展](spectral_resultant_squareclass_extension.md) 的范围从已独审因子分类及 B18 的 315 个存留推导，完成并独审 {len(result['resultant_extension_completed_source_id'])}/{len(result['resultant_extension_selected_source_id'])} 个父谱，待办 {len(result['resultant_extension_pending_source_id'])} 个。涉及 {result['resultant_extension_simple_high_degree_factor_count']} 个高次简单因子；旧投影共 {result['resultant_extension_selected_old_projection_branch_count']} 条分支，其中 {result['resultant_extension_support_rejected_old_projection_branch_count']} 条沿用已独审支撑排除，其余 {result['resultant_extension_inherited_branch_count']} 条各自继承原始删型顺序与普通记录身份。新 {result['resultant_extension_joint_class_count']} 个联合分支含 {result['resultant_extension_verified_farkas_count']} 份 Farkas 证书和 {result['resultant_extension_verified_rational_witness_count']} 份有理见证。

另有 {result['resultant_extension_omitted_cartesian_zero_target_class_count']} 个省略的全零目标笛卡尔分支，以及 {result['resultant_extension_omitted_zero_target_prefix_count']} 个省略前缀，由独立审计中的非零目标余式矛盾分别覆盖；这两个计数含义不同，不混为 Farkas 证书。只有完整覆盖一个父谱的全部旧有效分支及新类选择，才计入新父谱排除。新 LP 没有使用旧分支并集代替各分支，也没有加入旧支撑矩区间。

无简单整数根的 {result['remaining_no_simple_integer_count']} 个存留进一步分为 {result['remaining_high_degree_only_count']} 个仅有高次简单因子的谱，以及 {result['remaining_no_simple_integer_with_simple_quadratic_count']} 个含简单二次因子的谱。条件 K3、整数谱 8 几何、未产生新父谱排除的整数结式格或阶与奇偶分类均不增加本次全局排除数。

## 来源与重放

所有源编号均为固定 1718 多项式列表的一基位置；谱键是完整原始降幂系数的紧凑 JSON 字节 SHA-256。新输入快照继承 B18 已嵌入的普通生产字节并固定全部外部证据；默认重放使用该快照，不跟随未来生产文件。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_exclusion_summary_extension.py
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
        assert not snapshot_path.exists(), "Refusing replacement of a frozen B19 input"
        assert args.evidence_sha256_file is not None, "A final independently reviewed evidence hash map is required"
        final_evidence = json.loads(args.evidence_sha256_file.read_bytes())
        inputs = Input()
    else:
        inputs = Input(json.loads(snapshot_path.read_bytes()))
        final_evidence = inputs.snapshot["final_evidence_sha256"]
    result, previous_snapshot = assess(inputs, final_evidence)
    if args.freeze_input:
        snapshot = {
            "format_version": 1, "frozen_batch": "B19",
            "scope": "Fixed B18 union plus exactly the three B19 full-parent evidence families",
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
                      "excluded_count": result["unconditional_excluded_count"], "remaining_count": result["remaining_count"],
                      "remaining_simple_integer_count": result["remaining_simple_integer_count"],
                      "remaining_no_simple_integer_count": result["remaining_no_simple_integer_count"],
                      "cpu_seconds": time.process_time() - started}, indent=2))


if __name__ == "__main__":
    main()
