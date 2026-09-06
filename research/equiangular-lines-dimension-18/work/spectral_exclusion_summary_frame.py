"""Freeze/replay the B20 support, field-extension and projection-frame union.

Only identities, audited coverage, frozen input hashes and sets are checked.
No polynomial factorization, root classification, LP or old verifier is run.
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import resource

from spectral_exclusion_summary_next import Input, indexed, key, sha, unique


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_frame"
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
BASE_PREFIX = "spectral_exclusion_summary_extension"
BASE = BASE_PREFIX + ".json"
BASE_AUDIT = BASE_PREFIX + "_audit.json"
BASE_INPUT = BASE_PREFIX + "_input.json"
BASE_SHA = "3fea1de4f6ad18522d7e096e09a0732d6c58b620a718c34edd187725e92da61c"
BASE_AUDIT_SHA = "8e32caaf8d83abe33e8ccc6924c2d9eb4e4e03eeb09f7edad66b4544968c050b"
BASE_INPUT_SHA = "250c249bd4b6896dc7aa1a8b488718a11f450fa5d005a5592cf97691d031a967"
SUPPORT_PREFIX = "spectral_resultant_extension_support"
FIELD_PREFIX = "spectral_number_field_squareclass_extension"
FRAME_PREFIX = "spectral_number_field_projection_frame"
OLD_NORM = "spectral_resultant_squareclass_extension.json"
OLD_NORM_AUDIT = "spectral_resultant_squareclass_extension_audit.json"
OLD_FIELD = "spectral_number_field_squareclass_screen.json"
OLD_FIELD_AUDIT = "spectral_number_field_squareclass_screen_audit.json"
METHOD_PREFIX = {"resultant_extension_support": SUPPORT_PREFIX,
                 "number_field_squareclass_extension": FIELD_PREFIX,
                 "number_field_projection_frame": FRAME_PREFIX}
TOP_INPUT = [SOURCE, BASE, BASE_AUDIT, BASE_INPUT]
TOP_INPUT += [prefix + suffix for prefix in METHOD_PREFIX.values()
              for suffix in [".json", "_audit.json"]]


def by_id(rows):
    result = {row["source_id"]: row for row in rows}
    assert len(result) == len(rows), "Repeated source ID"
    return result


def load_baseline(inputs):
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
            inputs.checked_sha256[name] = entry["sha256"]
    source, base, audit = inputs.json(SOURCE), inputs.json(BASE), inputs.json(BASE_AUDIT)
    assert source["complete"] is True
    assert audit["audit_complete"] is True and audit["freeze_recommended"] is True
    old_files = dict(audit["previous_thirty_file_sha256"])
    assert len(old_files) == 30
    old_files.update(audit["artifact_sha256"])
    old_files[BASE_AUDIT] = BASE_AUDIT_SHA
    old_files[BASE_PREFIX + "_audit.py"] = audit["audit_script_sha256"]
    assert len(old_files) == 36
    inputs.check_map(old_files)
    assert base["input_sha256"] == snapshot["input_sha256"]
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
    assert len(excluded) == base["unconditional_excluded_count"] == audit["unconditional_excluded_count"] == 1605
    assert len(remaining) == base["remaining_count"] == audit["remaining_count"] == 113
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
    assert len(remaining & simple) == base["remaining_simple_integer_count"] == 74
    assert len(remaining & no_simple) == base["remaining_no_simple_integer_count"] == 39
    high_only = unique(base["profile_high_degree_only_source_id"])
    assert len(high_only) == 258
    assert len(high_only & remaining) == base["remaining_high_degree_only_count"] == 16
    assert len((no_simple & remaining) - high_only) == base["remaining_no_simple_integer_with_simple_quadratic_count"] == 23
    assert base["ordinary_pending_count"] == 0
    assert base["admissible_deletion_complete"] is True and base["deletion_complete"] is False
    return {"base": base, "audit": audit, "snapshot": snapshot, "old_file_sha256": old_files,
            "coefficient": coefficient, "keys": keys, "all_id": all_id, "rows": rows,
            "excluded": excluded, "remaining": remaining, "methods": methods,
            "simple": simple, "no_simple": no_simple, "high_only": high_only}


def ordinary_identity(inputs, baseline, i, filename, digest):
    row = baseline["rows"][i]
    assert filename == row["ordinary_record_file"]
    assert digest == row["ordinary_record_sha256"]
    assert Path(filename).stem == baseline["keys"][i]
    inputs.check(filename, digest)
    ordinary = inputs.json(filename)
    assert ordinary["complete"] is True
    assert ordinary["F_coefficient"] == baseline["coefficient"][i]
    assert len(ordinary["deck"]) == ordinary["deck_size"]
    return ordinary


def load_family(inputs, prefix):
    data, audit = inputs.json(prefix + ".json"), inputs.json(prefix + "_audit.json")
    assert audit["audit_complete"] is True
    inputs.check_map(data["input_sha256"])
    inputs.check_map(audit["verified_input_sha256"])
    assert all(audit["verified_input_sha256"][name] == digest for name, digest in data["input_sha256"].items())
    assert audit["verified_input_sha256"][prefix + ".json"] == sha(inputs.read(prefix + ".json"))
    auditor_key = "audit_source_sha256" if prefix == SUPPORT_PREFIX else "auditor_sha256"
    inputs.check(prefix + "_audit.py", audit[auditor_key])
    if "producer_sha256" in data:
        inputs.check(prefix + ".py", data["producer_sha256"])
    if prefix == SUPPORT_PREFIX:
        assert audit["source_sha256"] == sha(inputs.read(prefix + ".json"))
    selected, completed, pending = [unique(data[name + "_source_id"]) for name in ["selected", "completed", "pending"]]
    assert selected == completed | pending and not completed & pending
    assert data["assessment_complete"] is True and not pending
    assert data["active_source_id"] is None and audit.get("active_source_id") is None
    if "selected_source_id" in audit:
        assert selected == unique(audit["selected_source_id"])
    if "completed_source_id" in audit:
        assert completed == unique(audit["completed_source_id"])
    metadata, verified = by_id(data["candidate"]), by_id(audit["candidate"])
    assert set(metadata) == set(verified) == completed
    excluded = unique(data["excluded_source_id"])
    assert excluded == unique(audit["excluded_source_id"]) and excluded <= completed
    assert unique(data["retained_source_id"]) == unique(audit["retained_source_id"]) == completed - excluded
    for i in completed:
        assert metadata[i]["complete"] is True
        if prefix == SUPPORT_PREFIX:
            assert verified[i]["audit"] == "pass"
        else:
            assert verified[i]["audit_complete"] is True
        assert metadata[i]["excluded"] == verified[i]["excluded"] == (i in excluded)
    return {"data": data, "audit": audit, "selected": selected, "completed": completed,
            "pending": pending, "excluded": excluded, "metadata": metadata, "verified": verified}


def old_norm_records(inputs, baseline, selected):
    data, audit = inputs.json(OLD_NORM), inputs.json(OLD_NORM_AUDIT)
    assert audit["audit_complete"] is True and data["assessment_complete"] is True
    assert selected == unique(data["retained_source_id"]) == unique(baseline["base"]["resultant_extension_retained_source_id"])
    assert len(selected) == 50 and selected <= baseline["remaining"]
    metadata, verified = by_id(data["candidate"]), by_id(audit["candidate"])
    result = {}
    for i in sorted(selected):
        row = baseline["rows"][i]
        filename, digest = row["resultant_extension_record_file"], row["resultant_extension_record_sha256"]
        assert metadata[i]["record_file"] == filename and metadata[i]["record_sha256"] == digest
        assert verified[i]["complete"] is True
        for flag in ["inherited_branch_coverage_complete", "factor_certificate_coverage_complete", "joint_certificate_coverage_complete"]:
            assert verified[i][flag] is True
        inputs.check(filename, digest)
        wrapper = inputs.json(filename)
        assert wrapper["complete"] is True and wrapper["source_id"] == i
        inputs.check_map(wrapper["input_sha256"])
        old = wrapper["candidate"]
        assert old["complete"] is True and old["source_id"] == i and old["excluded"] is False
        ordinary = ordinary_identity(inputs, baseline, i, old["ordinary_record_file"], old["ordinary_record_sha256"])
        feasible = unique(old["rationally_feasible_joint_class_index"])
        assert feasible == {j for j, branch in enumerate(old["joint_class"]) if branch["configuration"]["status"] == "rationally feasible"}
        assert feasible and old["deletion_deck_size"] == ordinary["deck_size"]
        result[i] = {"record": old, "record_file": filename, "record_sha256": digest, "ordinary": ordinary}
    return result


def projection_identity(old, j):
    joint = old["joint_class"][j]
    k = joint["inherited_branch_index"]
    inherited = old["inherited_branch"][k]
    return {"inherited_branch_index": k, "support_case_index": inherited["support_case_index"],
            "family": inherited["family"], "source_file": inherited["source_file"],
            "source_sha256": inherited["source_sha256"], "projection_joint_class_index": inherited["joint_class_index"]}


def check_support(inputs, baseline, family, old_records):
    data, audit = family["data"], family["audit"]
    for flag in ["all_original_joint_class_indices_and_full_allowed_lists_verified", "all_inherited_rational_witnesses_reverified", "all_frozen_inputs_unchanged_after_audit"]:
        assert audit[flag] is True
    assert data["uses_branch_union_as_domain"] is False
    assert unique(data["inherited_extension_excluded_source_id"]) == unique(baseline["base"]["raw_new_evidence_source_id"]["resultant_squareclass_extension"])
    branch_count = retained_count = type_count = factor_test_count = 0
    for i in sorted(family["completed"]):
        row, checked, old_item = family["metadata"][i], family["verified"][i], old_records[i]
        old, ordinary = old_item["record"], old_item["ordinary"]
        assert row["extension_record_file"] == old_item["record_file"]
        assert row["extension_record_sha256"] == old_item["record_sha256"]
        assert row["ordinary_record_file"] == old["ordinary_record_file"]
        assert row["ordinary_record_sha256"] == old["ordinary_record_sha256"]
        assert row["F_coefficient_descending"] == baseline["coefficient"][i]
        assert row["ordinary_deletion_deck_size"] == ordinary["deck_size"]
        assert checked["F_and_all_deletion_columns_bound_to_frozen_ordinary_record"] is True
        assert row["inherited_allowed_union_deletion_index"] == checked["inherited_allowed_union_deletion_index"] == old["deletion_index_after_feasible_joint_class_union"]
        assert [branch["joint_class_index"] for branch in row["branch"]] == old["rationally_feasible_joint_class_index"]
        assert len(row["branch"]) == len(checked["branch"])
        retained, union = [], set()
        for branch, branch_checked in zip(row["branch"], checked["branch"]):
            j = branch["joint_class_index"]
            old_branch = old["joint_class"][j]
            identity = projection_identity(old, j)
            for name in ["inherited_branch_index", "support_case_index"]:
                assert branch[name] == identity[name]
            assert branch["inherited_projection_branch"] == {"family": identity["family"], "source_file": identity["source_file"],
                    "source_sha256": identity["source_sha256"], "joint_class_index": identity["projection_joint_class_index"]}
            assert branch["compatible_class_index_by_factor"] == old_branch["compatible_class_index_by_factor"]
            assert branch["allowed_deletion_index"] == old_branch["allowed_deletion_index"]
            for name in ["joint_class_index", "inherited_branch_index", "support_case_index", "allowed_deletion_index", "excluded"]:
                assert branch[name] == branch_checked[name]
            assert branch_checked["audit"] == "pass"
            assert branch["excluded"] == any(test["excluded"] for test in branch["factor_support"])
            assert branch_checked["factor_test_count"] == len(branch["factor_support"]) == len(row["projection_factor"])
            factor_test_count += len(branch["factor_support"])
            if not branch["excluded"]:
                retained.append(j)
                union.update(branch["allowed_deletion_index"])
            branch_count += 1
        assert row["retained_joint_class_index"] == retained
        assert row["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == sorted(union)
        assert row["excluded"] == (not retained)
        retained_count += len(retained)
        type_count += len(union)
    assert branch_count == data["completed_branch_count"] == audit["completed_branch_count"] == 63
    assert retained_count == data["retained_branch_count"] == audit["retained_branch_count"] == 43
    assert branch_count - retained_count == data["excluded_branch_count"] == 20
    assert type_count == data["retained_union_type_count"] == audit["retained_union_type_count"] == 836
    assert factor_test_count == audit["factor_test_count"] == 243
    assert len(family["completed"]) == audit["completed_parent_count"] == 50
    family["coverage"] = {"old_branch_count": branch_count, "excluded_branch_count": 20,
                          "retained_branch_count": retained_count, "retained_union_type_count": type_count,
                          "factor_test_count": factor_test_count}


def check_field(inputs, baseline, family, old_records):
    data, audit = family["data"], family["audit"]
    assert data["uses_parent_union_as_lp_domain"] is False and data["support_moment_intervals_added_to_lp"] is False
    assert unique(data["inherited_norm_excluded_source_id"]) == unique(baseline["base"]["raw_new_evidence_source_id"]["resultant_squareclass_extension"])
    leaf_count = sub_count = farkas = primal = union_count = weighted_count = 0
    for i in sorted(family["completed"]):
        row, checked, old_item = family["metadata"][i], family["verified"][i], old_records[i]
        old = old_item["record"]
        assert row["old_norm_record_file"] == old_item["record_file"]
        assert row["old_norm_record_sha256"] == old_item["record_sha256"]
        assert row["ordinary_record_file"] == old["ordinary_record_file"]
        assert row["ordinary_record_sha256"] == old["ordinary_record_sha256"]
        assert row["minimal_polynomial_descending"] == old["minimal_polynomial_descending"]
        assert row["old_feasible_norm_joint_class_index"] == checked["old_feasible_norm_joint_class_index"] == old["rationally_feasible_joint_class_index"]
        assert row["old_allowed_union_deletion_index"] == old["deletion_index_after_feasible_joint_class_union"]
        assert checked["support_to_compact_inherited_index_map_verified"] is True
        assert checked["simple_factor_target_residue_nonzero"] is True
        assert [branch["norm_joint_class_index"] for branch in row["branch"]] == old["rationally_feasible_joint_class_index"]
        assert len(row["branch"]) == len(checked["branch"])
        parent_primal, union = 0, set()
        for branch, branch_checked in zip(row["branch"], checked["branch"]):
            j = branch["norm_joint_class_index"]
            old_branch = old["joint_class"][j]
            assert branch["inherited_projection_identity"] == branch_checked["inherited_projection_identity"] == projection_identity(old, j)
            assert branch["norm_compatible_class_index_by_high_factor"] == old_branch["compatible_class_index_by_factor"]
            assert branch["old_allowed_deletion_index"] == old_branch["allowed_deletion_index"]
            assert branch_checked["norm_joint_class_index"] == j
            assert branch_checked["old_allowed_type_count"] == len(branch["old_allowed_deletion_index"])
            for flag in ["full_projection_source_and_support_case_binding_verified", "complete_class_coverage_verified", "greedy_comparison_order_verified"]:
                assert branch_checked[flag] is True
            assert branch["conservative_whole_leaf_fallback"] is False and branch_checked["conservative_whole_leaf_fallback"] is False
            assert branch["number_field_partition_certified"] is True
            factor = old["factor_profile"][branch["simple_high_factor_index"]]["factor"]
            assert row["factor_polynomial_descending"] == factor["polynomial_descending"]
            assert row["factor_degree"] == checked["factor_degree"] == factor["degree"]
            assert [sub["number_field_class_index"] for sub in branch["subbranch"]] == list(range(len(branch["permitted_class_block"])))
            assert len(branch["subbranch"]) == len(branch_checked["subbranch"])
            zero = unique(branch["zero_deletion_index"])
            covered = set(zero)
            for block, sub, sub_checked in zip(branch["permitted_class_block"], branch["subbranch"], branch_checked["subbranch"]):
                positive = unique(block["positive_deletion_index"])
                assert positive and block["representative_deletion_index"] in positive and not positive & covered
                covered.update(positive)
                assert sub["allowed_deletion_index"] == [t for t in branch["old_allowed_deletion_index"] if t in positive | zero]
                assert sub["number_field_class_index"] == sub_checked["number_field_class_index"]
                assert sub["allowed_deletion_index"] == sub_checked["allowed_deletion_index"]
                status = sub["configuration"]["status"]
                assert status == sub_checked["status"] and status in {"infeasible", "rationally feasible"}
                if status == "rationally feasible":
                    parent_primal += 1
                    primal += 1
                    weighted_count += len(sub["allowed_deletion_index"])
                    union.update(sub["allowed_deletion_index"])
                else:
                    farkas += 1
                sub_count += 1
            assert covered == set(branch["old_allowed_deletion_index"])
            leaf_count += 1
        assert row["excluded"] == (parent_primal == 0)
        assert row["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == sorted(union)
        union_count += len(union)
    assert leaf_count == data["completed_old_feasible_norm_leaf_count"] == audit["old_feasible_norm_leaf_count"] == audit["verified_projection_identity_leaf_count"] == 63
    assert sub_count == data["subbranch_count"] == audit["subbranch_count"] == 202
    assert farkas == data["farkas_certificate_count"] == audit["farkas_certificate_count"] == 158
    assert primal == data["rational_witness_count"] == audit["rational_witness_count"] == 44
    assert union_count == data["retained_union_type_count"] == audit["retained_union_type_count"] == 631
    assert weighted_count == data["retained_leaf_weighted_type_count"] == audit["retained_leaf_weighted_type_count"] == 710
    assert len(family["completed"]) == data["completed_parent_count"] == data["selected_parent_count"] == 50
    family["coverage"] = {"old_branch_count": leaf_count, "subbranch_count": sub_count,
                          "farkas_certificate_count": farkas, "rational_witness_count": primal,
                          "retained_union_type_count": union_count, "retained_leaf_weighted_type_count": weighted_count}


def check_frame(inputs, baseline, family):
    data, audit = family["data"], family["audit"]
    old, old_audit = inputs.json(OLD_FIELD), inputs.json(OLD_FIELD_AUDIT)
    assert old_audit["audit_complete"] is True and old["assessment_complete"] is True
    assert family["selected"] == unique(old["retained_source_id"]) == unique(baseline["base"]["number_field_retained_source_id"])
    assert len(family["selected"]) == 19
    inputs.check("upper_spectrum.py", data["phase_one_solver_sha256"])
    old_rows, old_checked = by_id(old["candidate"]), by_id(old_audit["candidate"])
    branch_count = farkas = primal = inherited_union_count = new_union_count = 0
    new_union_by_parent = {}
    for i in sorted(family["completed"]):
        row, checked, prior = family["metadata"][i], family["verified"][i], old_rows[i]
        assert prior["complete"] is True and prior["excluded"] is False and old_checked[i]["audit_complete"] is True
        ordinary_identity(inputs, baseline, i, row["ordinary_record_file"], row["ordinary_record_sha256"])
        for name in ["ordinary_record_file", "ordinary_record_sha256", "factor_polynomial_descending"]:
            assert row[name] == prior[name]
        for name in ["factor_polynomial_descending", "minimal_polynomial_descending"]:
            assert row[name] == checked[name]
        inputs.check(prior["old_norm_record_file"], prior["old_norm_record_sha256"])
        assert row["minimal_polynomial_descending"] == inputs.json(prior["old_norm_record_file"])["candidate"]["minimal_polynomial_descending"]
        assert checked["complete_feasible_class_coverage_verified"] is True
        expected = []
        assert len(prior["branch"]) == len(old_checked[i]["branch"])
        for old_branch, old_branch_checked in zip(prior["branch"], old_checked[i]["branch"]):
            assert old_branch_checked["complete_class_coverage_verified"] is True
            assert len(old_branch["subbranch"]) == len(old_branch_checked["subbranch"])
            for sub, sub_checked in zip(old_branch["subbranch"], old_branch_checked["subbranch"]):
                assert sub["configuration"]["status"] == sub_checked["status"]
                if sub["configuration"]["status"] == "rationally feasible":
                    expected.append((old_branch["old_joint_class_index"], sub["number_field_class_index"], sub["allowed_deletion_index"]))
        actual = [(branch["old_joint_class_index"], branch["number_field_class_index"], branch["allowed_deletion_index"]) for branch in row["branch"]]
        assert actual == expected and actual
        assert len(row["branch"]) == len(checked["branch"])
        old_union, new_union, parent_primal = set(), set(), 0
        for branch, branch_checked in zip(row["branch"], checked["branch"]):
            for name in ["old_joint_class_index", "number_field_class_index", "allowed_deletion_index", "representative_deletion_index"]:
                assert branch[name] == branch_checked[name]
            for flag in ["square_root_source_and_square_identity_verified", "trace_form_and_inverse_verified", "all_frame_outer_products_and_target_verified", "first_three_ordinary_rows_universal_verified"]:
                assert branch_checked[flag] is True
            assert set(map(int, branch["beta_ascending"])) == unique(branch["allowed_deletion_index"])
            assert len(branch["frame_column_by_allowed_index"]) == len(branch["allowed_deletion_index"])
            assert len(branch["frame_target"]) == len(branch["frame_upper_triangle_coordinate"]) == branch_checked["full_frame_row_count"]
            status = branch["configuration"]["status"]
            assert status == branch_checked["configuration"]["status"] and status in {"infeasible", "rationally feasible"}
            old_union.update(branch["allowed_deletion_index"])
            if status == "rationally feasible":
                parent_primal += 1
                primal += 1
                new_union.update(branch["allowed_deletion_index"])
            else:
                farkas += 1
            branch_count += 1
        # The upstream audit's field is the inherited allowed union, including
        # parents subsequently excluded by the frame condition.
        assert checked["retained_union_deletion_index"] == prior["retained_union_deletion_index"] == sorted(old_union)
        assert row["excluded"] == (parent_primal == 0)
        inherited_union_count += len(old_union)
        new_union_count += len(new_union)
        new_union_by_parent[i] = sorted(new_union)
    assert branch_count == audit["field_branch_count"] == 20
    assert farkas == audit["farkas_certificate_count"] == 17
    assert primal == audit["rational_witness_count"] == 3
    assert inherited_union_count == audit["allowed_type_union_count"] == 226
    assert family["completed"] - family["excluded"] == {69, 256}
    family["new_retained_union_by_parent"] = new_union_by_parent
    family["coverage"] = {"old_branch_count": branch_count, "farkas_certificate_count": farkas,
                          "rational_witness_count": primal, "inherited_allowed_type_union_count": inherited_union_count,
                          "new_retained_union_type_count": new_union_count,
                          "producer_independent_audit_complete_at_write": data["independent_audit_complete"],
                          "final_separate_independent_audit_complete": audit["audit_complete"]}


def combine(baseline, families):
    raw = {name: family["excluded"] for name, family in families.items()}
    methods = {name: set(ids) for name, ids in baseline["methods"].items()}
    assigned, contributions = set(baseline["excluded"]), {}
    for name, ids in raw.items():
        assert ids <= baseline["all_id"] and name not in methods
        contributions[name] = ids - assigned
        methods[name] = contributions[name]
        assigned.update(ids)
    raw_union = set.union(*raw.values())
    prior_overlap = raw_union & baseline["excluded"]
    added = assigned - baseline["excluded"]
    remaining = baseline["all_id"] - assigned
    assert set.union(*methods.values()) == assigned and sum(map(len, methods.values())) == len(assigned)
    overlap = {first + " & " + second: sorted(raw[first] & raw[second])
               for index, first in enumerate(raw) for second in list(raw)[index + 1:]}
    assert prior_overlap == {82, 447, 510}
    assert overlap["resultant_extension_support & number_field_squareclass_extension"] == [432, 463, 589, 924]
    assert list(map(len, raw.values())) == [12, 13, 17]
    assert list(map(len, contributions.values())) == [12, 9, 14]
    assert len(added) == 35 and len(assigned) == 1640 and len(remaining) == 78
    assert len(remaining & baseline["simple"]) == 59
    assert len(remaining & baseline["no_simple"]) == 19
    assert len(remaining & baseline["high_only"]) == 2
    assert len((remaining & baseline["no_simple"]) - baseline["high_only"]) == 17
    candidate = []
    for i in sorted(baseline["all_id"]):
        row = dict(baseline["rows"][i])
        row["previous_summary_file"] = BASE
        row["previous_summary_status"] = row["status"]
        row["previous_new_parent_exclusion_evidence"] = row.get("new_parent_exclusion_evidence", [])
        row["exclusion_method"] = [name for name, ids in methods.items() if i in ids]
        row["new_parent_exclusion_evidence"] = [name for name, ids in raw.items() if i in ids]
        row["new_evidence_repeats_baseline_exclusion"] = i in prior_overlap
        row["status"] = "excluded" if i in assigned else "ordinary-feasible"
        row["remain"] = i in remaining
        for name, family in families.items():
            row[name + "_status"] = "excluded" if i in family["excluded"] else "retained" if i in family["completed"] else "outside-selected-scope"
            row[name + "_parent_complete"] = i in family["completed"]
            row[name + "_parent_independently_audited"] = i in family["verified"]
            if i in family["completed"]:
                row[name + "_source_file"] = METHOD_PREFIX[name] + ".json"
                if name == "number_field_projection_frame":
                    row[name + "_new_retained_union_deletion_index"] = family["new_retained_union_by_parent"][i]
        candidate.append(row)
    return {"format_version": 1, "frozen_batch": "B20", "summary_complete": True,
            "source_file": SOURCE, "source_sha256": SOURCE_SHA, "source_enumeration_complete": True,
            "source_count": 1718, "baseline_summary_file": BASE, "baseline_summary_sha256": BASE_SHA,
            "baseline_audit_file": BASE_AUDIT, "baseline_audit_sha256": BASE_AUDIT_SHA,
            "previous_thirty_six_summary_files_unchanged": True,
            "baseline_excluded_count": 1605, "baseline_remaining_count": 113,
            "new_excluded_source_id": sorted(added), "new_excluded_count": len(added),
            "new_method_priority_order": list(raw),
            "raw_new_evidence_source_id": {name: sorted(ids) for name, ids in raw.items()},
            "new_method_source_id": {name: sorted(ids) for name, ids in contributions.items()},
            "new_evidence_overlap_source_id": overlap,
            "new_evidence_raw_exclusion_count": sum(map(len, raw.values())),
            "new_evidence_union_count": len(raw_union),
            "new_evidence_duplicate_count": sum(map(len, raw.values())) - len(raw_union),
            "new_evidence_already_excluded_source_id": sorted(prior_overlap),
            "new_evidence_already_excluded_count": len(prior_overlap),
            "deduplication_rule": "raw occurrences minus within-batch duplicate occurrences minus distinct previously excluded parents equals new parents",
            "exclusion_method_count": {name: len(ids) for name, ids in methods.items()},
            "method_source_id": {name: sorted(ids) for name, ids in methods.items()},
            "unconditional_excluded_count": len(assigned), "remaining_count": len(remaining),
            "remaining_ordinary_feasible_count": len(remaining), "ordinary_pending_count": 0,
            "ordinary_completed_count": 1214, "ordinary_excluded_count": 572,
            "ordinary_rationally_feasible_count": 642,
            "deletion_complete": False, "admissible_deletion_complete": True,
            "simple_integer_classification_domain_count": 642,
            "simple_integer_spectrum_count": 289, "no_simple_integer_spectrum_count": 353,
            "remaining_simple_integer_count": len(remaining & baseline["simple"]),
            "remaining_no_simple_integer_count": len(remaining & baseline["no_simple"]),
            "profile_high_degree_only_source_id": sorted(baseline["high_only"]),
            "remaining_high_degree_only_count": len(remaining & baseline["high_only"]),
            "remaining_no_simple_integer_with_simple_quadratic_count": len((remaining & baseline["no_simple"]) - baseline["high_only"]),
            "inherited_simple_integer_classification_recomputed": False,
            "conditional_geometric_cases_counted_as_new_spectra": False,
            "lp_or_old_mathematical_verification_rerun": False,
            "matrix_existence_status": "unsolved",
            "status_count": dict(sorted(Counter(row["status"] for row in candidate).items())),
            "excluded_source_id": sorted(assigned), "remaining_source_id": sorted(remaining), "candidate": candidate}


def assess(inputs, final_evidence):
    required = {SUPPORT_PREFIX + suffix for suffix in [".py", ".json", ".md", "_audit.py", "_audit.json", "_time.txt", "_audit_time.txt"]}
    required |= {FIELD_PREFIX + suffix for suffix in [".py", ".json", ".md", "_profile.json", "_audit.py", "_audit.json", "_audit.md"]}
    required |= {FRAME_PREFIX + suffix for suffix in [".py", ".json", ".md", "_audit.py", "_audit.json", "_theory_audit.md"]}
    assert set(final_evidence) == required
    baseline = load_baseline(inputs)
    inputs.check_map(final_evidence)
    families = {name: load_family(inputs, prefix) for name, prefix in METHOD_PREFIX.items()}
    support, field, frame = list(families.values())
    assert support["selected"] == field["selected"] and not support["selected"] & frame["selected"]
    old_records = old_norm_records(inputs, baseline, support["selected"])
    check_support(inputs, baseline, support, old_records)
    check_field(inputs, baseline, field, old_records)
    check_frame(inputs, baseline, frame)
    result = combine(baseline, families)
    result.update({"scope": "B20 fixed union of independently audited mixed-resultant support, field-squareclass extension and number-field projection frames",
                   "fixed_new_evidence_file_sha256": dict(sorted(final_evidence.items())),
                   "family_coverage": {name: {"source_file": METHOD_PREFIX[name] + ".json",
                           "audit_file": METHOD_PREFIX[name] + "_audit.json",
                           "selected_source_id": sorted(family["selected"]),
                           "completed_source_id": sorted(family["completed"]),
                           "pending_source_id": sorted(family["pending"]),
                           "excluded_source_id": sorted(family["excluded"]),
                           "retained_source_id": sorted(family["completed"] - family["excluded"]),
                           "assessment_complete": family["data"]["assessment_complete"],
                           "independent_audit_complete": family["audit"]["audit_complete"],
                           **family["coverage"]} for name, family in families.items()},
                   "whole_parent_completion_gate": "Every actual old feasible branch and every required refined class must be covered by the exact frozen independent audit before counting a parent exclusion",
                   "excluded_from_union_scope": ["conditional K3 and integer-spectrum-8 geometry", "profiles with no new whole-parent exclusion", "later frame or support extensions"],
                   "limitation": "Remaining rational count witnesses and projected frames do not establish integer counts, compatible signs or Seidel matrices."})
    return result, baseline["snapshot"]


def markdown(result):
    method_rows = "\n".join(f"| `{name}` | {count} |" for name, count in result["exclusion_method_count"].items())
    raw_rows = "\n".join(f"| `{name}` | {len(ids)} | {len(result['new_method_source_id'][name])} |" for name, ids in result["raw_new_evidence_source_id"].items())
    hashes = "\n".join(f"| `{name}` | `{result['input_sha256'][name]}` |" for name in TOP_INPUT)
    support, field, frame = result["family_coverage"].values()
    return f"""# 支撑、数域扩展与投影帧的冻结谱排除联合

## 结果

本记录固定 **B20** 的完整 1718 谱源，继承 B19 的 **1605** 项排除。三组完整且独立审计的父谱证据去重后新增 **{result['new_excluded_count']}** 项，共排除 **{result['unconditional_excluded_count']}** 谱，剩余 **{result['remaining_count']} = {result['remaining_simple_integer_count']} 含简单整数根 + {result['remaining_no_simple_integer_count']} 无简单整数根** 谱。全部存留谱仍有普通有理删除见证；普通删除待办为 0。

| 排除方法 | 唯一归属谱数 |
| --- | ---: |
{method_rows}

完整逐谱原始系数键、状态、全部本批证据及历史状态见 [{PREFIX}.json]({PREFIX}.json)。历史六批共三十六份 summary 文件保持原字节，原 642 个普通有理谱的 289/353 简单整数根分类沿已审来源继承，没有重新分解或分类。

## 去重

| 本批证据 | 原始排除数 | 本批唯一新增归属数 |
| --- | ---: | ---: |
{raw_rows}

支撑与数域扩展的原始排除集合重叠于 **432、463、589、924**，投影帧的原始排除与这两组不交。投影帧同时重新排除 **82、447、510**，三者已经属于 B19 支撑排除，不能再次计入新增谱。因此原始 **42** 次证据，先扣本批重复 **4** 次得到 **38** 个不同父谱，再扣历史已排除 **3** 谱，得到 **35** 个新父谱。原始证据集合及全部逐谱重复证明仍保留。

唯一计数的优先顺序为混合结式支撑、数域平方类扩展、数域投影帧；归属分别为 **12、9、14**。分支数、删除类型数与同一谱的多份证明均不作为父谱数。

## 完整父谱证据

[混合结式支撑](spectral_resultant_extension_support.md) 对 B19 的 50 个混合结式存留父谱及其全部 **{support['old_branch_count']}** 个原可行联合分支完成独审。核对原始联合索引、紧凑继承索引、原支撑 case、投影来源文件与哈希，以及每个完整有序删除列表；**{support['factor_test_count']}** 项支撑检验排除 20 个分支和 12 个完整父谱，保留 **{support['retained_branch_count']}** 个分支。没有用分支并集代替单个分支的域。

[数域平方类扩展](spectral_number_field_squareclass_extension.md) 独立处理相同 50 父谱的全部 **{field['old_branch_count']}** 个原可行范数叶，细分为 **{field['subbranch_count']}** 个完整类分支。独审验证 **{field['farkas_certificate_count']}** 份 Farkas 证书与 **{field['rational_witness_count']}** 份有理见证，并验证完整的旧投影来源、支撑 case 映射及原删除列身份。所有父谱均完成，排除 13 父；其中 4 父已被本批支撑证据排除。此处继承数学审计，不重新计算平方类或 LP。

[数域投影帧](spectral_number_field_projection_frame.md) 对旧数域筛选存留的 19 父、全部 **{frame['old_branch_count']}** 个完整数域可行分支应用必要条件。其独立[理论审计](spectral_number_field_projection_frame_theory_audit.md) 证明，在真实简单不可约谱因子的一种数域平方类内，计数必须满足加权迹形式的完整帧恒等式；参考类型无须实际出现，坐标符号在数域中为有理正负号并在所有共轭下固定。[数值审计](spectral_number_field_projection_frame_audit.json) 验证 **{frame['farkas_certificate_count']}** 份 Farkas 证书与 **{frame['rational_witness_count']}** 份有理见证，原始排除 17 父。扣除 B19 已排除的三父，新增 14 父；这一路仅 source 69、256 保留。

投影帧生产 JSON 的 `independent_audit_complete=false` 是写出时尚待独审的历史标记；本汇总以随后冻结的独立审计 JSON 中 `audit_complete=true` 为完成依据，同时固定理论证明。数值审计的 `retained_union_deletion_index` 与 226 类型统计描述继承的旧允许域；本汇总另外按新可行分支计算新存留域，两者不混用。

三个来源均没有待处理父谱。只有覆盖一个父谱的全部实际旧可行分支及全部所需细分类，才计入完整父谱排除。条件 K3、整数谱 8 几何以及没有新完整父谱排除的其他统计不增加本批总数。

## 来源与重放

所有源编号均为固定 1718 多项式列表的一基位置；谱键是完整原始降幂系数的紧凑 JSON 字节 SHA-256。新快照继承冻结的普通生产字节，并固定三十六份旧 summary、全部上游输入及本批最终证明与审计文件。默认重放使用固定快照；后续研究属于新批次。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/{PREFIX}.py
```

| 顶层输入 | SHA-256 |
| --- | --- |
{hashes}

## 语义

普通删除保持 `admissible_deletion_complete=true`、`deletion_complete=false`：1214 个同余适用谱完成，504 个同余排除谱没有删除 deck。无简单整数根的 {result['remaining_no_simple_integer_count']} 个存留分为 {result['remaining_high_degree_only_count']} 个仅有高次简单因子的谱，以及 {result['remaining_no_simple_integer_with_simple_quadratic_count']} 个含简单二次因子的谱。`summary_complete` 仅表示本次固定证据联合及范围核对已经完成。

**矩阵存在性仍未解决。** 有理删除计数、支撑条件或完整投影帧的存留都不能替代整数计数、共同符号及 Seidel 矩阵实现。本汇总只核对来源、身份、完整审计覆盖与集合，不运行数学求解或旧证书复验。
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-input", action="store_true")
    parser.add_argument("--evidence-sha256-file", type=Path)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (3, 3))
    snapshot_path = WORK / (PREFIX + "_input.json")
    if args.freeze_input:
        assert not snapshot_path.exists(), "Refusing replacement of a frozen B20 input"
        assert args.evidence_sha256_file is not None, "Final independently reviewed evidence hashes are required"
        final_evidence = json.loads(args.evidence_sha256_file.read_bytes())
        inputs = Input()
    else:
        inputs = Input(json.loads(snapshot_path.read_bytes()))
        final_evidence = inputs.snapshot["final_evidence_sha256"]
    result, previous_snapshot = assess(inputs, final_evidence)
    if args.freeze_input:
        snapshot = {"format_version": 1, "frozen_batch": "B20",
                    "scope": "B19 baseline plus exactly the three B20 audited full-parent evidence families",
                    "final_evidence_sha256": dict(sorted(final_evidence.items())),
                    "new_method_priority_order": result["new_method_priority_order"],
                    "embedded_utf8_file": previous_snapshot["embedded_utf8_file"],
                    "input_sha256": dict(sorted(inputs.checked_sha256.items())),
                    "external_file": sorted(set(inputs.checked_sha256) - set(previous_snapshot["embedded_utf8_file"])),
                    "replay_rule": "Frozen ordinary embedded bytes take precedence; every external byte sequence is bound by its original hash"}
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
    print(json.dumps({"summary_complete": True, "new_excluded_count": result["new_excluded_count"],
                      "excluded_count": result["unconditional_excluded_count"], "remaining_count": result["remaining_count"],
                      "remaining_simple_integer_count": result["remaining_simple_integer_count"],
                      "remaining_no_simple_integer_count": result["remaining_no_simple_integer_count"],
                      "checked_input_file_count": result["checked_input_file_count"],
                      "cpu_seconds_including_import_before_output": cpu}, indent=2))


if __name__ == "__main__":
    main()
