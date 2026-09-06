"""Freeze/replay the B22 quadratic and projector-zero full-parent union.

Only hashes, identities, audited coverage and sets are checked here.
No previous mathematical program, solver or classification is run.
"""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import resource

from spectral_exclusion_summary_next import Input, indexed, key, sha, unique


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_quadratic"
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
BASE_PREFIX = "spectral_exclusion_summary_frame_extension"
BASE, BASE_AUDIT, BASE_INPUT = [BASE_PREFIX + suffix for suffix in [".json", "_audit.json", "_input.json"]]
BASE_SHA = "76e9e1079373d5d6e14219e0bcc02f9767920d3ceb5fedefa0ce09f64f137c12"
BASE_INPUT_SHA = "5a25041309ee1647606883758d3b12a01f19c85f36bdbf00bd87292094aa4721"
PROFILE = "spectral_quadratic_field_profile.json"
FRAME = "spectral_quadratic_field_frame.json"
QUADRATIC_AUDIT = "spectral_quadratic_field_audit.json"
BLOCK_PREFIX = "spectral_number_field_frame_block_preflight"
ROW_PREFIX = "spectral_number_field_frame_row"
QUADRATIC_METHOD = "quadratic_field_norm_frame"
BLOCK_METHOD = "number_field_projector_zero"
METHOD = [QUADRATIC_METHOD, BLOCK_METHOD]
TOP_INPUT = [SOURCE, BASE, BASE_AUDIT, BASE_INPUT, PROFILE, FRAME, QUADRATIC_AUDIT,
             ROW_PREFIX + ".json", ROW_PREFIX + "_audit.json", BLOCK_PREFIX + ".json", BLOCK_PREFIX + "_numeric_audit.json"]


def by_id(rows):
    result = {row["source_id"]: row for row in rows}
    assert len(result) == len(rows), "Repeated source ID"
    return result


def load_baseline(inputs, baseline_audit_sha256):
    assert len(baseline_audit_sha256) == 64 and all(c in "0123456789abcdef" for c in baseline_audit_sha256)
    inputs.check(SOURCE, SOURCE_SHA)
    inputs.check(BASE, BASE_SHA)
    inputs.check(BASE_INPUT, BASE_INPUT_SHA)
    inputs.check(BASE_AUDIT, baseline_audit_sha256)
    snapshot = inputs.json(BASE_INPUT)
    if inputs.snapshot is None:
        for name, entry in snapshot["embedded_utf8_file"].items():
            raw = entry["content"].encode()
            assert sha(raw) == entry["sha256"]
            inputs.cache[name] = raw
            inputs.checked_sha256[name] = entry["sha256"]
    source, base, audit = inputs.json(SOURCE), inputs.json(BASE), inputs.json(BASE_AUDIT)
    assert source["complete"] is True
    assert audit["audit_complete"] is True and audit["freeze_recommended"] is True
    old_files = dict(audit["previous_forty_two_file_sha256"])
    assert len(old_files) == 42
    old_files.update(audit["artifact_sha256"])
    old_files[BASE_AUDIT] = baseline_audit_sha256
    old_files[BASE_PREFIX + "_audit.py"] = audit["audit_script_sha256"]
    assert len(old_files) == 48
    inputs.check_map(old_files)
    assert base["input_sha256"] == snapshot["input_sha256"]
    assert len(snapshot["input_sha256"]) == base["checked_input_file_count"] == 2074
    for name, entry in snapshot["embedded_utf8_file"].items():
        assert sha(entry["content"].encode()) == entry["sha256"] == snapshot["input_sha256"][name]
        inputs.check(name, entry["sha256"])
    inputs.check_map(snapshot["input_sha256"])
    assert set(snapshot["external_file"]) == set(snapshot["input_sha256"]) - set(snapshot["embedded_utf8_file"])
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
    excluded, remaining = unique(base["excluded_source_id"]), unique(base["remaining_source_id"])
    assert len(excluded) == base["unconditional_excluded_count"] == audit["unconditional_excluded_count"] == 1664
    assert len(remaining) == base["remaining_count"] == audit["remaining_count"] == 54
    assert excluded | remaining == all_id and not excluded & remaining
    methods = {name: unique(ids) for name, ids in base["method_source_id"].items()}
    assert set.union(*methods.values()) == excluded and sum(map(len, methods.values())) == len(excluded)
    for i, row in rows.items():
        assert row["remain"] == (i in remaining)
        assert set(row["exclusion_method"]) == {name for name, ids in methods.items() if i in ids}
    simple = {i for i, row in rows.items() if row["simple_integer_classification"] == "has-simple-integer-root"}
    no_simple = {i for i, row in rows.items() if row["simple_integer_classification"] == "no-simple-integer-root"}
    assert len(simple) == 289 and len(no_simple) == 353 and not simple & no_simple
    assert remaining <= simple | no_simple
    assert len(remaining & simple) == base["remaining_simple_integer_count"] == 40
    assert len(remaining & no_simple) == base["remaining_no_simple_integer_count"] == 14
    high_only = unique(base["profile_high_degree_only_source_id"])
    assert len(high_only) == 258
    assert len(high_only & remaining) == base["remaining_high_degree_only_count"] == 2
    assert len((no_simple & remaining) - high_only) == base["remaining_no_simple_integer_with_simple_quadratic_count"] == 12
    assert base["ordinary_pending_count"] == 0
    assert base["admissible_deletion_complete"] is True and base["deletion_complete"] is False
    return {"base": base, "audit": audit, "snapshot": snapshot, "old_file_sha256": old_files,
            "coefficient": coefficient, "keys": keys, "all_id": all_id, "rows": rows,
            "excluded": excluded, "remaining": remaining, "methods": methods,
            "simple": simple, "no_simple": no_simple, "high_only": high_only}


def ordinary_identity(inputs, baseline, i, filename, digest):
    row = baseline["rows"][i]
    assert filename == row["ordinary_record_file"] and digest == row["ordinary_record_sha256"]
    assert Path(filename).stem == baseline["keys"][i]
    inputs.check(filename, digest)
    ordinary = inputs.json(filename)
    assert ordinary["complete"] is True and ordinary["F_coefficient"] == baseline["coefficient"][i]
    assert len(ordinary["deck"]) == ordinary["deck_size"]
    return ordinary


def flags(row, names):
    for name in names:
        assert row[name] is True, name


def check_quadratic_audit(inputs, profile, frame, audit, expected, leaf_identity):
    flags(audit, ["audit_complete", "profile_audit_complete", "frame_audit_complete",
                  "complete_frozen_incoming_scope_verified", "all_selected_parents_audited",
                  "full_ordinary_rows_and_signed_norm_rows_checked", "full_two_by_two_frame_reconstruction_checked"])
    assert audit["mode"] == "profile_and_frame" and audit["audit"] == "pass" and audit["failure"] is None
    assert audit["active_source_id"] is None and audit["active_support_case_index"] is None
    assert audit["selected_source_id"] == audit["completed_source_id"] == sorted(expected) and audit["pending_source_id"] == []
    assert audit["profile_file"] == PROFILE and audit["frame_file"] == FRAME
    assert audit["artifact_sha256"] == {PROFILE: audit["profile_sha256"], FRAME: audit["source_sha256"]}
    inputs.check_map(audit["artifact_sha256"])
    inputs.check("spectral_quadratic_field_audit.py", audit["auditor_sha256"])
    assert audit["verified_profile_input_sha256"] == profile["input_sha256"]
    assert audit["verified_frame_input_sha256"] == frame["input_sha256"]
    inputs.check_map(audit["verified_profile_input_sha256"])
    inputs.check_map(audit["verified_frame_input_sha256"])
    assert audit["profile_statistic"] == {k: profile[k] for k in audit["profile_statistic"]}
    for name in ["completed_parent_count", "completed_joint_leaf_count", "completed_allowed_column_count",
                 "completed_norm_frame_row_count", "rational_witness_count", "farkas_certificate_count",
                 "retained_union_type_count", "retained_leaf_weighted_type_count", "excluded_source_id", "retained_source_id"]:
        assert audit[name] == frame[name]
    assert audit["fractional_rational_witness_count"] == 3 and audit["rational_witness_full_two_by_two_frame_identity_count"] == 9
    checked, profile_rows, frame_rows = [by_id(d["candidate"]) for d in [audit, profile, frame]]
    assert set(checked) == expected
    identity_fields = ["inherited_branch_index", "support_case_index", "family", "source_file", "source_sha256", "projection_joint_class_index"]
    for i in sorted(expected):
        proof, row, screened = checked[i], profile_rows[i], frame_rows[i]
        assert proof["profile_audit"] == proof["frame_audit"] == "pass"
        assert proof["excluded"] == screened["excluded"] and proof["retained_union_deletion_index"] == screened["retained_union_deletion_index"]
        expected_leaf = [{"inherited_projection_identity": {k: item[k] for k in identity_fields},
                          "joint_leaf_index": item["joint_leaf_index"], "field_class_index_by_factor": item["field_class_index_by_factor"],
                          "allowed_deletion_index": item["allowed_deletion_index"], "configuration_status": item["status"]}
                         for item in leaf_identity if item["source_id"] == i]
        assert proof["verified_leaf_identity"] == expected_leaf
        assert proof["verified_joint_leaf_count"] == proof["joint_leaf_count_before_lp"] == len(expected_leaf)
        assert proof["quadratic_factor_count"] == len(row["quadratic_factor"])
        assert proof["inherited_branch_count"] == len(row["branch"])
        assert proof["support_rejected_branch_count"] == len(row["support_rejected_branch"])
        assert proof["inherited_support_rejected_branch"] == row["support_rejected_branch"]
        assert proof["verified_inherited_branch"] == [{"inherited_projection_identity": b["inherited_projection_identity"],
            "before_field_allowed_deletion_index": b["before_field_allowed_deletion_index"],
            "omitted_all_zero_joint_class": b["omitted_all_zero_joint_class"], "verified_joint_leaf_count": len(b["leaf"]),
            "excluded": b["excluded"]} for b in screened["branch"]]


def check_quadratic(inputs, baseline):
    profile, frame, audit = [inputs.json(name) for name in [PROFILE, FRAME, QUADRATIC_AUDIT]]
    factors = inputs.json("spectral_resultant_squareclass_profile.json")
    support = inputs.json("spectral_projection_support.json")
    factor_rows, support_rows = by_id(factors["candidate"]), by_id(support["candidate"])
    assert factors["factor_profile_complete"] is True and support["complete"] is True
    for filename in ["spectral_resultant_squareclass_profile_audit.json", "spectral_projection_support_audit.json"]:
        assert inputs.json(filename)["audit_complete"] is True
    expected = {i for i in baseline["remaining"] if factor_rows[i]["has_simple_quadratic_factor"] and not factor_rows[i]["has_simple_integer_root"]}
    assert expected == {12, 13, 16, 19, 25, 27, 259, 334, 891, 968, 1105, 1190}
    assert expected == (baseline["remaining"] & baseline["no_simple"]) - baseline["high_only"]
    for data in [profile, frame]:
        assert data["assessment_complete"] is True and data["independent_audit_complete"] is False
        assert data["active_source_id"] is None and data["failure"] is None
        assert data["selected_source_id"] == data["completed_source_id"] == sorted(expected)
        assert data["pending_source_id"] == [] and data["completed_parent_count"] == 12
        assert data["uses_parent_union_as_feasibility_domain"] is False and data["combines_alternative_branches"] is False
        inputs.check_map(data["input_sha256"])
    assert profile["parent_exclusions_decided"] is False and profile["linear_programs_run"] is False
    assert frame["active_leaf_identity"] is None and frame["full_certificate_verification_includes_omitted_rows"] is True
    for name, digest in [("spectral_quadratic_field.py", profile["helper_sha256"]),
                         ("spectral_quadratic_field_profile.py", profile["producer_sha256"]),
                         ("spectral_quadratic_field_frame.py", frame["producer_sha256"])]:
        inputs.check(name, digest)
    saved, screened = by_id(profile["candidate"]), by_id(frame["candidate"])
    assert set(saved) == set(screened) == expected
    excluded, retained = unique(frame["excluded_source_id"]), unique(frame["retained_source_id"])
    assert excluded == {27, 259, 1190} and excluded | retained == expected and not excluded & retained
    count = Counter()
    identity_fields = ["inherited_branch_index", "support_case_index", "family", "source_file", "source_sha256", "projection_joint_class_index"]
    leaf_identity = []
    for i in sorted(expected):
        row, screened_row, meta, prior = saved[i], screened[i], factor_rows[i], support_rows[i]
        assert row["complete"] is True and screened_row["complete"] is True and prior["complete"] is True
        assert prior["parent_excluded"] is False and prior["ordinary_support_excluded"] is False
        for obj in [screened_row, meta, prior]:
            for name in ["ordinary_record_file", "ordinary_record_sha256"]:
                assert obj[name] == row[name]
        ordinary = ordinary_identity(inputs, baseline, i, row["ordinary_record_file"], row["ordinary_record_sha256"])
        assert row["ordinary_deck_size"] == meta["deletion_deck_size"] == ordinary["deck_size"]
        assert row["minimal_polynomial_descending"] == screened_row["minimal_polynomial_descending"] == meta["minimal_polynomial_descending"]
        assert row["rebuilt_full_target_descending"] == screened_row["rebuilt_full_ordinary_target_descending"]
        assert row["first_three_ordinary_rows_universal_verified"] is True and screened_row["first_three_ordinary_rows_universal_verified"] is True
        factor = row["quadratic_factor"]
        assert factor == screened_row["quadratic_factor"]
        indices = [j for j, f in enumerate(meta["factor"]) if f["degree"] == 2 and f["multiplicity"] == 1]
        assert [f["factor_index_in_metadata"] for f in factor] == indices
        for f, j in zip(factor, indices):
            assert all(f[k] == v for k, v in meta["factor"][j].items()) and f["simple"] is True
        count["quadratic_factor_count"] += len(factor)
        assert prior["case"][0]["family"] == "ordinary"
        assert prior["case"][0]["allowed_deletion_index"] == list(range(ordinary["deck_size"]))
        assert len(prior["case"]) - 1 == prior["projection_branch_count"]
        incoming, rejected = [], []
        for case_index, case in enumerate(prior["case"][1:], 1):
            assert case["family"] == "rank_two"
            label = {"support_case_index": case_index, "family": case["family"], "source_file": case["source_file"],
                     "projection_joint_class_index": case["joint_class_index"]}
            if case["excluded"]:
                rejected.append(label)
            else:
                incoming.append((label, case))
        assert row["support_rejected_branch"] == rejected
        assert len(incoming) == len(row["branch"]) == len(screened_row["branch"])
        count["support_rejected_branch_count"] += len(rejected)
        before, after = set(), set()
        parent_primal = 0
        for compact, ((label, case), branch, screened_branch) in enumerate(zip(incoming, row["branch"], screened_row["branch"])):
            assert all(branch[k] == v for k, v in label.items()) and branch["inherited_branch_index"] == compact
            name, digest = branch["source_file"], branch["source_sha256"]
            assert support["input_sha256"][name] == baseline["base"]["input_sha256"][name] == digest
            inputs.check(name, digest)
            wrapper = inputs.json(name)
            assert wrapper["complete"] is True and wrapper["source_id"] == i
            old = wrapper["candidate"]
            assert old["complete"] is True and old["source_id"] == i and old["excluded"] is False
            for k in ["ordinary_record_file", "ordinary_record_sha256", "minimal_polynomial_descending"]:
                assert old[k] == row[k]
            old_joint = old["joint_class"][branch["projection_joint_class_index"]]
            allowed = unique(branch["allowed_deletion_index"])
            assert branch["allowed_deletion_index"] == case["allowed_deletion_index"] == old_joint["allowed_deletion_index"] == sorted(allowed)
            assert allowed and allowed <= set(range(ordinary["deck_size"]))
            assert branch["inherited_configuration"] == old_joint["configuration"] and old_joint["configuration"]["status"] == "rationally feasible"
            assert branch["old_area_class_by_quadratic_factor"] == old_joint["squarefree_class_by_quadratic_factor"]
            identity = {k: branch[k] for k in identity_fields}
            assert screened_branch["inherited_projection_identity"] == identity
            assert screened_branch["before_field_allowed_deletion_index"] == sorted(allowed)
            parts = branch["factor_partition"]
            assert len(parts) == len(factor)
            for position, (part, f) in enumerate(zip(parts, factor)):
                assert part["factor_position"] == position and part["factor_polynomial_descending"] == f["polynomial_descending"]
                projection = old["rank_two_projection"][part["old_rank_two_projection_index"]]
                assert projection["quadratic_descending"] == f["polynomial_descending"]
                assert part["old_area_squarefree_class"] == branch["old_area_class_by_quadratic_factor"][part["old_rank_two_projection_index"]]
                zero, positive = unique(part["zero_deletion_index"]), unique(part["positive_deletion_index"])
                assert zero | positive == allowed and not zero & positive
                seen = set()
                for class_index, group in enumerate(part["class"]):
                    assert group["class_index"] == class_index
                    group_positive = unique(group["positive_deletion_index"])
                    assert group_positive and not seen & group_positive and group_positive <= positive
                    assert group["representative_deletion_index"] in group_positive
                    assert group["allowed_deletion_index"] == sorted(zero | group_positive)
                    assert set(map(int, group["beta_ascending"])) == zero | group_positive
                    seen |= group_positive
                assert seen == positive
                count["field_class_count"] += len(part["class"])
                count["zero_factor_type_count"] += len(zero)
                count["factor_and_branch_weighted_type_count"] += len(allowed)
                count["square_comparison_count"] += len(part["comparison"])
                count["positive_square_certificate_count"] += sum(c["is_square_in_field"] for c in part["comparison"])
                count["negative_square_certificate_count"] += sum(not c["is_square_in_field"] for c in part["comparison"])
            expected_joint, omitted = [], []
            for choices in product(*(range(len(part["class"])) for part in parts)):
                domain = set(allowed)
                for part, choice in zip(parts, choices):
                    domain &= unique(part["class"][choice]["allowed_deletion_index"])
                missing = [j for j, part in enumerate(parts) if not domain & set(part["positive_deletion_index"])]
                leaf = {"field_class_index_by_factor": list(choices), "allowed_deletion_index": sorted(domain)}
                if missing:
                    leaf.update({"all_zero_factor_position": missing,
                                 "reason": "The full ordinary target reduces to nonzero m-prime modulo each selected simple factor"})
                    omitted.append(leaf)
                else:
                    expected_joint.append(leaf)
            assert branch["joint_class"] == expected_joint and branch["omitted_joint_class"] == omitted
            assert screened_branch["omitted_all_zero_joint_class"] == omitted
            assert len(screened_branch["leaf"]) == len(expected_joint)
            branch_primal = 0
            for joint_index, (leaf, label) in enumerate(zip(screened_branch["leaf"], expected_joint)):
                assert leaf["joint_leaf_index"] == joint_index and all(leaf[k] == v for k, v in label.items())
                domain = label["allowed_deletion_index"]
                assert len(leaf["factor_frame"]) == len(parts)
                for position, frame_factor in enumerate(leaf["factor_frame"]):
                    choice = label["field_class_index_by_factor"][position]
                    group = parts[position]["class"][choice]
                    assert frame_factor["factor_position"] == position and frame_factor["field_class_index"] == choice
                    assert frame_factor["factor_index_in_metadata"] == factor[position]["factor_index_in_metadata"]
                    assert frame_factor["factor_polynomial_descending"] == factor[position]["polynomial_descending"]
                    assert frame_factor["representative_deletion_index"] == group["representative_deletion_index"]
                    assert frame_factor["beta_ascending"] == {str(j): group["beta_ascending"][str(j)] for j in domain}
                rows = len(row["minimal_polynomial_descending"]) - 1 + len(parts)
                assert len(leaf["full_target"]) == rows and len(leaf["full_column_by_allowed_index"]) == len(domain)
                assert all(len(column) == rows for column in leaf["full_column_by_allowed_index"])
                status = leaf["configuration"]["status"]
                assert status in ["infeasible", "rationally feasible"]
                if status == "rationally feasible":
                    branch_primal += 1
                    after.update(domain)
                    count["retained_leaf_weighted_type_count"] += len(domain)
                    count["rational_witness_count"] += 1
                else:
                    count["farkas_certificate_count"] += 1
                count["joint_leaf_count"] += 1
                count["allowed_column_count"] += len(domain)
                count["norm_frame_row_count"] += len(parts)
                leaf_identity.append({"source_id": i, **identity, "joint_leaf_index": joint_index, **label, "status": status})
            assert screened_branch["excluded"] == (branch_primal == 0)
            parent_primal += branch_primal
            before.update(allowed)
            count["inherited_branch_count"] += 1
            count["inherited_branch_weighted_type_count"] += len(allowed)
            count["omitted_all_zero_joint_leaf_count"] += len(omitted)
        assert row["inherited_union_deletion_index"] == screened_row["inherited_union_deletion_index"] == sorted(before)
        assert screened_row["retained_union_deletion_index"] == sorted(after)
        assert screened_row["excluded"] == (parent_primal == 0) == (i in excluded)
        count["inherited_union_type_count"] += len(before)
        count["retained_union_type_count"] += len(after)
    expected_count = {"quadratic_factor_count": 13, "support_rejected_branch_count": 2, "field_class_count": 26,
        "zero_factor_type_count": 3, "factor_and_branch_weighted_type_count": 127, "square_comparison_count": 123,
        "positive_square_certificate_count": 98, "negative_square_certificate_count": 25, "joint_leaf_count": 25,
        "allowed_column_count": 122, "norm_frame_row_count": 29, "inherited_branch_count": 12,
        "inherited_branch_weighted_type_count": 113, "inherited_union_type_count": 113,
        "omitted_all_zero_joint_leaf_count": 0, "retained_union_type_count": 77,
        "retained_leaf_weighted_type_count": 77, "rational_witness_count": 9, "farkas_certificate_count": 16}
    assert dict(count) == expected_count
    for local, stored in {"quadratic_factor_count": "completed_quadratic_factor_count", "joint_leaf_count": "joint_leaf_count_before_lp",
                           "allowed_column_count": "joint_leaf_weighted_type_count_before_lp"}.items():
        assert profile[stored] == count[local]
    for local, stored in {"joint_leaf_count": "completed_joint_leaf_count", "allowed_column_count": "completed_allowed_column_count",
                           "norm_frame_row_count": "completed_norm_frame_row_count"}.items():
        assert frame[stored] == count[local]
    for name in ["inherited_branch_count", "inherited_union_type_count", "inherited_branch_weighted_type_count",
                 "factor_and_branch_weighted_type_count", "field_class_count", "omitted_all_zero_joint_leaf_count",
                 "square_comparison_count", "positive_square_certificate_count", "negative_square_certificate_count", "zero_factor_type_count"]:
        assert profile[name] == count[name]
    for name in ["retained_union_type_count", "retained_leaf_weighted_type_count", "rational_witness_count", "farkas_certificate_count"]:
        assert frame[name] == count[name]
    check_quadratic_audit(inputs, profile, frame, audit, expected, leaf_identity)
    return {"source_file": FRAME, "audit_file": QUADRATIC_AUDIT, "selected": expected, "completed": expected,
            "excluded": excluded, "retained": retained, "metadata": screened, "leaf_identity": leaf_identity,
            "coverage": {"parent_count": 12, **dict(count)}}


def check_projector_zero_audit(inputs, block, audit, identity):
    flags(audit, ["audit_complete", "independent_arithmetic_pass", "normalized_beta_and_target_rebound_to_original_field_vectors",
        "all_exact_matrices_and_projector_diagonals_verified", "all_21_pair_tests_verified",
        "all_47_incumbent_patterns_and_three_projector_compressions_verified", "branch0_zero_off_diagonal_contradiction_verified",
        "inherited_branch1_short_contradiction_reverified", "all_source69_branches_covered", "source69_excluded"])
    assert audit["failure"] is None and audit["source_id"] == 69
    assert audit["old_joint_class_index"] == audit["number_field_class_index"] == 0
    assert audit["expected_producer_sha256"] == block["producer_sha256"]
    inputs.check(BLOCK_PREFIX + ".json", audit["expected_output_sha256"])
    inputs.check(BLOCK_PREFIX + "_numeric_audit.py", audit["auditor_sha256"])
    inputs.check_map(audit["verified_input_sha256"])
    assert all(audit["verified_input_sha256"][name] == digest for name, digest in block["input_sha256"].items())
    rebuilt = audit["reconstruction"]
    for name in ["allowed_deletion_index", "unique_count_in_allowed_order"]:
        assert rebuilt[name] == identity[0][name]
    assert rebuilt["present_deletion_index"] == block["present_deletion_index"] and rebuilt["absent_deletion_index"] == [63]
    assert rebuilt["contradictory_pair"] == {"left_deletion_index": 49, "right_deletion_index": 15,
        "left_occurrence_count": 5, "right_occurrence_count": 16, "distinct_coordinate_pair_count": 80,
        "left_E11_diagonal": "0", "right_E13_diagonal": "0", "D_cross_entry": "0",
        "forced_Seidel_off_diagonal_entry": "0", "allowed_Seidel_off_diagonal_entry": [-1, 1]}
    old_audit = inputs.json(ROW_PREFIX + "_audit.json")
    assert rebuilt["independent_branch1_short_certificate"] in old_audit["branch"][1]["independent_short_impossibility_certificate"]


def check_projector_zero(inputs, baseline):
    row, row_audit = [inputs.json(ROW_PREFIX + suffix) for suffix in [".json", "_audit.json"]]
    block, audit = [inputs.json(BLOCK_PREFIX + suffix) for suffix in [".json", "_numeric_audit.json"]]
    old_frame_name = "spectral_number_field_projection_frame"
    old_frame, old_audit = [inputs.json(old_frame_name + suffix) for suffix in [".json", "_audit.json"]]
    assert 69 in baseline["remaining"] & baseline["high_only"] & baseline["no_simple"]
    assert old_frame["assessment_complete"] is True and old_audit["audit_complete"] is True
    prior, checked = by_id(old_frame["candidate"])[69], by_id(old_audit["candidate"])[69]
    assert prior["complete"] is True and checked["audit_complete"] is True and prior["excluded"] is False
    ordinary_identity(inputs, baseline, 69, prior["ordinary_record_file"], prior["ordinary_record_sha256"])
    assert row["assessment_complete"] is True and row["independent_audit_complete"] is False
    assert row["source_id"] == row_audit["source_id"] == 69 and row_audit["audit_complete"] is True
    assert row["source_excluded"] is False and row_audit["row_condition_excludes_source69"] is False
    assert row["retained_old_joint_class_index"] == [0]
    inputs.check(ROW_PREFIX + ".py", row["producer_sha256"])
    inputs.check(ROW_PREFIX + "_audit.py", row_audit["auditor_sha256"])
    inputs.check_map(row["input_sha256"])
    inputs.check_map(row_audit["verified_input_sha256"])
    assert len(prior["branch"]) == len(checked["branch"]) == len(row["branch"]) == len(row_audit["branch"]) == 2
    identity = []
    for j, (old, proof, saved, verified) in enumerate(zip(prior["branch"], checked["branch"], row["branch"], row_audit["branch"])):
        label = {"old_joint_class_index": j, "number_field_class_index": 0,
                 "allowed_deletion_index": [0, 15, 49, 63, 95, 101, 245] if j == 0 else [1, 7, 48, 69, 121, 246]}
        for obj in [old, proof, saved, verified]:
            assert all(obj[k] == v for k, v in label.items())
        assert old["configuration"]["status"] == proof["configuration"]["status"] == "rationally feasible"
        flags(saved, ["all_ordinary_and_frame_equations_verified"])
        flags(verified, ["trace_inverse_and_all_frame_entries_rebuilt", "all_ordinary_and_frame_rows_verified",
                         "producer_count_rref_and_all_row_pattern_lists_verified"])
        assert saved["count_affine_dimension"] == verified["count_system"]["affine_solution_dimension"] == 0
        assert saved["unique_count_in_allowed_order"] == verified["unique_count_in_allowed_order"]
        assert saved["excluded"] == verified["row_condition_excludes_branch"] == (j == 1)
        identity.append({**label, "old_row_excluded": j == 1, "new_projector_zero_excluded": j == 0,
                         "unique_count_in_allowed_order": saved["unique_count_in_allowed_order"]})
    assert block["source_id"] == 69 and block["old_joint_class_index"] == block["number_field_class_index"] == 0
    flags(block, ["preflight_complete", "source69_remaining_branch_contradiction_verified",
                  "source69_whole_parent_contradiction", "old_other_branch_exclusion_verified_from_frozen_audit"])
    assert block["failure"] is None and block["independent_numeric_audit_complete"] is False
    assert block["canonical_exclusion_updated"] is False
    inputs.check(BLOCK_PREFIX + ".py", block["producer_sha256"])
    inputs.check_map(block["input_sha256"])
    counts = dict(zip(identity[0]["allowed_deletion_index"], identity[0]["unique_count_in_allowed_order"]))
    present = [i for i, value in counts.items() if value > 0]
    assert block["present_deletion_index"] == present == [0, 15, 49, 95, 101, 245]
    assert block["count_in_present_order"] == [counts[i] for i in present] == [30, 16, 5, 2, 5, 1]
    certificate = block["zero_cross_certificate"]
    assert certificate == {"type_pair": [49, 15], "positive_occurrence_count": [5, 16],
        "E11_diagonal_at_first_type": "0", "E13_diagonal_at_second_type": "0",
        "weighted_cubic_cross_entry": "0", "forced_seidel_cross_entry": "0", "permitted_seidel_cross_entry": [-1, 1]}
    assert certificate["positive_occurrence_count"] == [counts[i] for i in certificate["type_pair"]]
    check_projector_zero_audit(inputs, block, audit, identity)
    return {"source_file": BLOCK_PREFIX + ".json", "audit_file": BLOCK_PREFIX + "_numeric_audit.json",
            "selected": {69}, "completed": {69}, "excluded": {69}, "retained": set(),
            "metadata": {69: {"retained_union_deletion_index": []}}, "leaf_identity": identity,
            "coverage": {"parent_count": 1, "incoming_field_leaf_count": 2, "old_row_excluded_leaf_count": 1,
                         "new_projector_zero_excluded_leaf_count": 1, "present_type_count": 6,
                         "zero_cross_certificate": certificate, "whole_parent_excluded": True}}


def combine(baseline, families, baseline_audit_sha256):
    raw = {name: family["excluded"] for name, family in families.items()}
    raw_union = set.union(*raw.values())
    assert raw == {QUADRATIC_METHOD: {27, 259, 1190}, BLOCK_METHOD: {69}}
    assert raw_union <= baseline["remaining"] and len(raw_union) == sum(map(len, raw.values())) == 4
    selected_union = set.union(*(family["selected"] for family in families.values()))
    assert selected_union <= baseline["remaining"] and len(selected_union) == 13
    assigned, remaining = baseline["excluded"] | raw_union, baseline["remaining"] - raw_union
    assert len(assigned) == 1668 and len(remaining) == 50
    assert len(remaining & baseline["simple"]) == 40 and len(remaining & baseline["no_simple"]) == 10
    assert len(remaining & baseline["high_only"]) == 1
    assert len((remaining & baseline["no_simple"]) - baseline["high_only"]) == 9
    methods = {name: set(ids) for name, ids in baseline["methods"].items()}
    assert not set(METHOD) & set(methods)
    methods.update(raw)
    assert set.union(*methods.values()) == assigned and sum(map(len, methods.values())) == len(assigned)
    candidate = []
    for i in sorted(baseline["all_id"]):
        row = dict(baseline["rows"][i])
        row["previous_summary_file"] = BASE
        row["previous_summary_status"] = row["status"]
        row["previous_new_parent_exclusion_evidence"] = row.get("new_parent_exclusion_evidence", [])
        row["exclusion_method"] = [name for name, ids in methods.items() if i in ids]
        row["new_parent_exclusion_evidence"] = [name for name in METHOD if i in raw[name]]
        row["new_evidence_repeats_baseline_exclusion"] = False
        row["status"] = "excluded" if i in assigned else "ordinary-feasible"
        row["remain"] = i in remaining
        for name, family in families.items():
            row[name + "_status"] = "excluded" if i in family["excluded"] else "retained" if i in family["completed"] else "outside-selected-scope"
            row[name + "_parent_complete"] = i in family["completed"]
            row[name + "_parent_independently_audited"] = i in family["completed"]
            if i in family["completed"]:
                row[name + "_source_file"] = family["source_file"]
                row[name + "_retained_union_deletion_index"] = family["metadata"][i]["retained_union_deletion_index"]
        candidate.append(row)
    return {"format_version": 1, "frozen_batch": "B22", "summary_complete": True,
        "source_file": SOURCE, "source_sha256": SOURCE_SHA, "source_enumeration_complete": True, "source_count": 1718,
        "baseline_summary_file": BASE, "baseline_summary_sha256": BASE_SHA,
        "baseline_audit_file": BASE_AUDIT, "baseline_audit_sha256": baseline_audit_sha256,
        "previous_forty_eight_summary_files_unchanged": True, "baseline_excluded_count": 1664, "baseline_remaining_count": 54,
        "new_method_priority_order": METHOD, "new_excluded_source_id": sorted(raw_union), "new_excluded_count": 4,
        "raw_new_evidence_source_id": {name: sorted(ids) for name, ids in raw.items()},
        "new_method_source_id": {name: sorted(ids) for name, ids in raw.items()},
        "new_evidence_raw_exclusion_count": 4, "new_evidence_union_count": 4, "new_evidence_duplicate_count": 0,
        "new_evidence_overlap_source_id": {}, "new_evidence_already_excluded_source_id": [], "new_evidence_already_excluded_count": 0,
        "selected_evidence_already_excluded_source_id": [], "selected_evidence_already_excluded_count": 0,
        "deduplication_rule": "Three quadratic parents and one projector-zero parent are distinct and all belong to the final B21 survivors",
        "exclusion_method_count": {name: len(ids) for name, ids in methods.items()},
        "method_source_id": {name: sorted(ids) for name, ids in methods.items()},
        "unconditional_excluded_count": 1668, "remaining_count": 50, "remaining_ordinary_feasible_count": 50, "ordinary_pending_count": 0,
        "ordinary_completed_count": 1214, "ordinary_excluded_count": 572, "ordinary_rationally_feasible_count": 642,
        "deletion_complete": False, "admissible_deletion_complete": True,
        "simple_integer_classification_domain_count": 642, "simple_integer_spectrum_count": 289, "no_simple_integer_spectrum_count": 353,
        "remaining_simple_integer_count": 40, "remaining_no_simple_integer_count": 10,
        "profile_high_degree_only_source_id": sorted(baseline["high_only"]),
        "remaining_high_degree_only_count": 1, "remaining_no_simple_integer_with_simple_quadratic_count": 9,
        "inherited_simple_integer_classification_recomputed": False, "conditional_geometric_cases_counted_as_new_spectra": False,
        "lp_or_old_mathematical_verification_rerun": False, "matrix_existence_status": "unsolved",
        "status_count": dict(sorted(Counter(row["status"] for row in candidate).items())),
        "excluded_source_id": sorted(assigned), "remaining_source_id": sorted(remaining), "candidate": candidate}


def assess(inputs, final_evidence, baseline_audit_sha256):
    quadratic_required = {"spectral_quadratic_field" + suffix for suffix in [".py", ".md", "_theory_audit.md",
        "_profile.py", "_profile.json", "_profile_run.log", "_profile_time.txt", "_frame.py", "_frame.json",
        "_frame_run.log", "_frame_time.txt", "_audit.py", "_audit.json", "_audit.md", "_audit_run.log", "_audit_time.txt"]}
    block_required = {BLOCK_PREFIX + suffix for suffix in [".py", ".json", ".md", "_audit.md", "_numeric_audit.py", "_numeric_audit.json"]}
    assert set(final_evidence) == quadratic_required | block_required
    baseline = load_baseline(inputs, baseline_audit_sha256)
    inputs.check_map(final_evidence)
    families = {QUADRATIC_METHOD: check_quadratic(inputs, baseline), BLOCK_METHOD: check_projector_zero(inputs, baseline)}
    result = combine(baseline, families, baseline_audit_sha256)
    result.update({"scope": "B22 fixed union: final B21 plus complete quadratic-field norm-frame exclusions and the complete source-69 projector-zero obstruction",
        "fixed_new_evidence_file_sha256": dict(sorted(final_evidence.items())),
        "family_coverage": {name: {"source_file": family["source_file"], "audit_file": family["audit_file"],
            "selected_source_id": sorted(family["selected"]), "completed_source_id": sorted(family["completed"]), "pending_source_id": [],
            "excluded_source_id": sorted(family["excluded"]), "retained_source_id": sorted(family["retained"]),
            "assessment_complete": True, "independent_audit_complete": True, "producer_independent_audit_complete_at_write": False,
            "verified_leaf_identity": family["leaf_identity"], **family["coverage"]} for name, family in families.items()},
        "whole_parent_completion_gate": "All incoming quadratic joint leaves are audited; source69 requires its old row-excluded j1/k0 and independently verified new projector-zero j0/k0 together",
        "excluded_from_union_scope": ["conditional K2 and K3 geometry", "source69 symmetry as a standalone exclusion", "later quadratic extension and crossfactor batches"],
        "limitation": "Surviving rational counts and projected frames do not establish integer multiplicities, compatible signs or Seidel matrices."})
    return result, baseline["snapshot"]


def markdown(result):
    methods = "\n".join(f"| `{name}` | {count} |" for name, count in result["exclusion_method_count"].items())
    hashes = "\n".join(f"| `{name}` | `{result['input_sha256'][name]}` |" for name in TOP_INPUT)
    return f"""# 二次域与投影零元障碍的冻结谱排除联合

## 结果

本记录固定 **B22** 的完整 1718 谱源，继承 B21 的 **1664** 项排除。两组完整且独立审计的父谱证据新增 **4** 项，共排除 **1668** 谱，剩余 **50 = 40 含简单整数根 + 10 无简单整数根** 谱。全部存留谱仍有普通有理删除见证；普通删除待办为 0。

| 排除方法 | 唯一归属谱数 |
| --- | ---: |
{methods}

完整逐谱系数键、当前状态、本批证据及历史状态见 [{PREFIX}.json]({PREFIX}.json)。历史八批共四十八份 summary 文件保持原字节；普通有理谱的 289/353 简单整数根分类沿已审来源继承，没有重算。

## 二次域证据

[二次域平方类与范数帧](spectral_quadratic_field.md) 完整覆盖 B21 无简单整数根而含简单二次因子的 **12** 个父谱、**13** 个二次因子。原支撑的 14 个投影分支中，12 个保留分支全部继承，2 个既有拒绝分支保留身份记录。26 个域类的完整笛卡尔交产生 **25** 个联合叶，没有省略叶。

输入删除类型逐父并集与按原分支带重均为 **113**；按因子及分支带重为 **127**，按联合叶带重为 **122**。仅 source 259 含两个二次因子；同一父谱的备选叶分别核对，不能把父谱并集作为可行性域。

[独立审计](spectral_quadratic_field_audit.md) 验证全部 123 次保存的平方类决定，含 **98** 份正证书、**25** 份负证书，以及 **29** 个范数帧行、**16** 份 Farkas 证书和 **9** 份有理见证。9 份见证均通过完整二乘二帧重建，其中3份含非整数计数。所有父谱与叶均完成，无失败或待办。

该路排除 **source 27、259、1190**，保留 9 父。保留域逐父并集和按保留叶带重均为 **77**。其理论使用整个最小多项式及特征多项式中重数为1的真实二次因子；保存的平方类证书与普通完整系数条件共同保证范数帧条件必要。本汇总只继承已审结果，不重新判断平方类或求解 LP。

## Source 69 完整覆盖

[旧行审计](spectral_number_field_frame_row.md) 完整处理 source 69 的两个旧可行数域帧叶 `(j0,k0)` 和 `(j1,k0)`，并已排除后一叶。其全源排除标志仍为 false，不能单独计入全局联合。

[新投影零元障碍](spectral_number_field_frame_block_preflight.md) 及其独立数值审计关闭前一叶。该叶唯一计数在允许类型 `[0,15,49,63,95,101,245]` 上为 `[30,16,5,0,2,5,1]`；因此类型49与15分别必定出现5次和16次。独立审计确认类型49的11谱投影对角为零、类型15的13谱投影对角为零，且两类型之间的加权三次数域投影项为零。正半定投影的零对角迫使整行列为零，从而这两个不同坐标的 Seidel 元必须为0，与其只能取正负1矛盾。

本批将新 `(j0,k0)` 证据与旧 `(j1,k0)` 证据合并，恰好关闭全部两叶，因此新增排除完整父谱 **source 69**。旧 row 七份文件及新证据实际消费的 symmetry 文件均固定哈希；symmetry 条件本身没有作为独立排除方法计数。

## 去重与来源

四个新排除 **`[27,69,259,1190]`** 均属于最终 B21 的54个存留父谱，两路之间没有重叠，亦无既有排除重叠。二次域方法唯一归属3父，投影零元方法唯一归属1父。源编号为固定1718多项式列表的一基位置；谱键为完整原始降幂系数紧凑JSON字节的SHA-256。

输入快照继承 B21 的2074项固定输入与普通生产嵌入字节，绑定四十八份历史 summary、本批二十二份最终证据及所需历史依赖。生产JSON保留写出时独审未完成的标志；本汇总依据随后冻结的独立审计、实际输出散列、完整输入范围和逐父逐叶完成记录。默认重放读取冻结快照，不跟随后续生产状态。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/{PREFIX}.py
```

| 顶层输入 | SHA-256 |
| --- | --- |
{hashes}

## 语义

普通删除保持 `admissible_deletion_complete=true`、`deletion_complete=false`：1214个同余适用谱完成，504个同余排除谱没有删除deck。无简单整数根的10个存留中，1个仅有高次简单因子，9个含简单二次因子。条件K2/K3几何及后续二次域扩展、跨因子工作不在本批范围。

**矩阵存在性仍未解决。** 有理计数、支撑大小或投影帧的存留不能替代整数重数、共同符号和Seidel矩阵实现。`summary_complete`只表示本次固定证据的完整联合及范围核对。
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-input", action="store_true")
    parser.add_argument("--evidence-sha256-file", type=Path)
    parser.add_argument("--baseline-audit-sha256")
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (3, 3))
    snapshot_path = WORK / (PREFIX + "_input.json")
    if args.freeze_input:
        assert not snapshot_path.exists(), "Refusing replacement of a frozen B22 input"
        assert args.evidence_sha256_file is not None and args.baseline_audit_sha256 is not None
        final_evidence = json.loads(args.evidence_sha256_file.read_bytes())
        baseline_audit_sha256 = args.baseline_audit_sha256
        inputs = Input()
    else:
        inputs = Input(json.loads(snapshot_path.read_bytes()))
        final_evidence = inputs.snapshot["final_evidence_sha256"]
        baseline_audit_sha256 = inputs.snapshot["baseline_audit_sha256"]
    result, previous_snapshot = assess(inputs, final_evidence, baseline_audit_sha256)
    if args.freeze_input:
        snapshot = {"format_version": 1, "frozen_batch": "B22", "scope": "Final B21 plus complete quadratic and source69 projector-zero exclusions",
            "baseline_audit_sha256": baseline_audit_sha256, "final_evidence_sha256": dict(sorted(final_evidence.items())),
            "new_method_priority_order": result["new_method_priority_order"],
            "embedded_utf8_file": previous_snapshot["embedded_utf8_file"], "input_sha256": dict(sorted(inputs.checked_sha256.items())),
            "external_file": sorted(set(inputs.checked_sha256) - set(previous_snapshot["embedded_utf8_file"])),
            "replay_rule": "Frozen ordinary embedded bytes take precedence; every external byte sequence retains its original hash"}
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
    usage = resource.getrusage(resource.RUSAGE_SELF)
    cpu = usage.ru_utime + usage.ru_stime
    assert cpu < 3
    print(json.dumps({"summary_complete": True, "new_excluded_count": 4, "excluded_count": 1668, "remaining_count": 50,
        "remaining_simple_integer_count": 40, "remaining_no_simple_integer_count": 10,
        "checked_input_file_count": result["checked_input_file_count"], "cpu_seconds_including_import_before_output": cpu}, indent=2))


if __name__ == "__main__":
    main()
