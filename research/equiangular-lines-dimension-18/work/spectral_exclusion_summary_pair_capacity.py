"""B24 frozen metadata-only union of independently accepted evidence.

The B23 input bytes and all sixty historical summary files are inherited.
No mathematical producer, field decision, LP or old audit is executed here.
"""

import resource
import signal
import time

if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CPU, (3, 3))

import argparse
from collections import Counter
import json
from pathlib import Path

from spectral_exclusion_summary_next import Input, indexed, key, sha, unique


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_pair_capacity"
BASE_PREFIX = "spectral_exclusion_summary_quadratic_extension"
BASE, BASE_INPUT, BASE_AUDIT = [BASE_PREFIX + s for s in (".json", "_input.json", "_audit.json")]
BASE_SHA = "acb4e5f085de734c0117f0ca129e878bef2d3715cb31bc8c481ae65e0c1853f3"
BASE_INPUT_SHA = "3fff3e7d46d12dac85db45bdc403742232c97d3c0f5887e13cedc068c2e2cc07"
BASE_AUDIT_SHA = "555d0a2f5f15f54430a66f2a54bd87876eba29375b0497abaf70764503688406"
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
R1 = "spectral_quadratic_field_remaining"
PAIR129 = "spectral_quadratic_field_pair_preflight"
PAIR235 = "spectral_number_field_pair_support_extension"
HIGH256 = "spectral_number_field_last_high_source256"
METHOD = ["quadratic_field_norm_frame_remaining", "quadratic_field_pair_capacity",
          "number_field_pair_capacity_extension", "number_field_last_high_capacity", "source676_lattice_rank"]
EXPECTED_CUT = [{673, 712}, {129}, {235}, {256}, {676}]
R1_ORDER = [75, 712, 79, 217, 673]
R1_PENDING = {23, 80, 263, 282, 296, 586, 778, 1042}
BASE_R1_PENDING = {23, 75, 79, 80, 217, 263, 282, 296, 586, 673, 712, 778, 1042}
GROUP_MANIFEST = {
    R1 + "_input.json": "1a7f1f36c36d52290f884010d0ffb66d9f0b85c8524f4e0c7fe68fa6609c64d2",
    HIGH256 + "_manifest.json": "6daf865dd4e99551f43cd262a7cc8a4c1cd0b4c2f6b29d5747ec3f7149f05897",
}
THEORY676 = ["spectral_source676_" + suffix + ".md" for suffix in
             ("preflight", "preflight_audit", "fiber", "fiber_indep_audit", "pair_lattice", "pair_lattice_audit", "closure", "closure_audit")]


class FrozenInput(Input):
    def __init__(self, snapshot=None):
        super().__init__(snapshot)
        self.parsed = {}

    def json(self, name):
        if name not in self.parsed:
            self.parsed[name] = json.loads(self.read(name))
        return self.parsed[name]


def flags(value, names):
    for name in names:
        assert value[name] is True, name


def by_id(rows):
    answer = {r["source_id"]: r for r in rows}
    assert len(answer) == len(rows)
    return answer


def load_baseline(inputs):
    for name, digest in ((SOURCE, SOURCE_SHA), (BASE, BASE_SHA), (BASE_INPUT, BASE_INPUT_SHA), (BASE_AUDIT, BASE_AUDIT_SHA)):
        inputs.check(name, digest)
    snapshot = inputs.json(BASE_INPUT)
    if inputs.snapshot is None:
        for name, entry in snapshot["embedded_utf8_file"].items():
            raw = entry["content"].encode()
            assert sha(raw) == entry["sha256"]
            assert name not in inputs.cache
            inputs.cache[name] = raw
            inputs.checked_sha256[name] = entry["sha256"]
    base, audit, source = [inputs.json(name) for name in (BASE, BASE_AUDIT, SOURCE)]
    flags(audit, ["audit_complete", "freeze_recommended", "all_1718_coefficient_keys_and_complete_candidate_rows_verified",
                  "all_completed_parent_and_branch_identity_coverage_verified", "all_new_parent_exclusions_have_complete_independent_audit_coverage"])
    old_files = dict(audit["previous_fifty_four_file_sha256"])
    assert len(old_files) == 54
    old_files.update(audit["artifact_sha256"])
    old_files[BASE_AUDIT] = BASE_AUDIT_SHA
    old_files[BASE_PREFIX + "_audit.py"] = audit["audit_script_sha256"]
    assert len(old_files) == 60
    inputs.check_map(old_files)
    assert base["input_sha256"] == snapshot["input_sha256"] == audit["input_sha256"]
    assert len(snapshot["input_sha256"]) == base["checked_input_file_count"] == audit["checked_input_file_count"] == 2151
    assert len(snapshot["embedded_utf8_file"]) == 2
    for name, entry in snapshot["embedded_utf8_file"].items():
        assert sha(entry["content"].encode()) == entry["sha256"] == snapshot["input_sha256"][name]
        inputs.check(name, entry["sha256"])
    inputs.check_map(snapshot["input_sha256"])
    assert set(snapshot["external_file"]) == set(snapshot["input_sha256"]) - set(snapshot["embedded_utf8_file"])
    flags(base, ["summary_complete", "source_enumeration_complete", "admissible_deletion_complete"])
    assert base["source_sha256"] == audit["source_sha256"] == SOURCE_SHA
    assert source["complete"] is True and source["polynomial_count"] == base["source_count"] == audit["source_count"] == 1718
    coefficients = {i: row["coefficient"] for i, row in enumerate(source["polynomial"], 1)}
    keys = {i: key(c) for i, c in coefficients.items()}
    unique(list(keys.values()))
    all_id = set(keys)
    rows = indexed(base["candidate"], keys)
    assert set(rows) == all_id
    for i, row in rows.items():
        assert row["F_coefficient_descending"] == coefficients[i]
    excluded, remaining = unique(base["excluded_source_id"]), unique(base["remaining_source_id"])
    assert len(excluded) == base["unconditional_excluded_count"] == audit["unconditional_excluded_count"] == 1682
    assert len(remaining) == base["remaining_count"] == audit["remaining_count"] == 36
    assert not excluded & remaining and excluded | remaining == all_id
    methods = {name: unique(ids) for name, ids in base["method_source_id"].items()}
    assert set.union(*methods.values()) == excluded and sum(map(len, methods.values())) == len(excluded)
    for i, row in rows.items():
        assert row["remain"] == (i in remaining)
        assert set(row["exclusion_method"]) == {name for name, ids in methods.items() if i in ids}
    simple = {i for i, row in rows.items() if row["simple_integer_classification"] == "has-simple-integer-root"}
    no_simple = {i for i, row in rows.items() if row["simple_integer_classification"] == "no-simple-integer-root"}
    high_only = unique(base["profile_high_degree_only_source_id"])
    assert len(simple) == 289 and len(no_simple) == 353 and not simple & no_simple
    assert remaining <= simple | no_simple
    assert len(remaining & simple) == base["remaining_simple_integer_count"] == 26
    assert len(remaining & no_simple) == base["remaining_no_simple_integer_count"] == 10
    assert len(high_only) == 258 and high_only & remaining == {256}
    assert base["remaining_high_degree_only_count"] == 1 and base["remaining_no_simple_integer_with_simple_quadratic_count"] == 9
    assert base["ordinary_pending_count"] == 0 and base["deletion_complete"] is False
    assert set(base["new_evidence_pending_source_id"]) == BASE_R1_PENDING
    return {"base": base, "audit": audit, "snapshot": snapshot, "old_file_sha256": old_files,
            "rows": rows, "coefficient": coefficients, "keys": keys, "all_id": all_id,
            "excluded": excluded, "remaining": remaining, "methods": methods,
            "simple": simple, "no_simple": no_simple, "high_only": high_only}


def ordinary_identity(inputs, baseline, source_id, name, digest):
    row = baseline["rows"][source_id]
    assert name == row["ordinary_record_file"] and digest == row["ordinary_record_sha256"]
    assert Path(name).stem == baseline["keys"][source_id]
    inputs.check(name, digest)
    ordinary = inputs.json(name)
    assert ordinary["complete"] is True and ordinary["F_coefficient"] == baseline["coefficient"][source_id]
    return ordinary


def family(source_file, audit_file, selected, completed, excluded, metadata, coverage, parent_source_file=None):
    selected, completed, excluded = map(set, (selected, completed, excluded))
    assert excluded <= completed <= selected
    pending, retained = selected - completed, completed - excluded
    return {"selected": selected, "completed": completed, "pending": pending,
            "excluded": excluded, "retained": retained, "metadata": metadata,
            "parent_source_file": parent_source_file or {i: source_file for i in completed},
            "coverage": {"source_file": source_file, "audit_file": audit_file,
                         "selected_source_id": sorted(selected), "completed_source_id": sorted(completed),
                         "pending_source_id": sorted(pending), "excluded_source_id": sorted(excluded),
                         "retained_source_id": sorted(retained), "assessment_complete": not pending,
                         "independent_audit_complete": not pending, "completed_scope_assessment_complete": True,
                         "completed_scope_independent_audit_complete": True, **coverage}}


def check_remaining_r1(inputs, baseline):
    profile, frame, audit = [inputs.json(R1 + suffix) for suffix in ("_profile.json", "_frame.json", "_audit.json")]
    for data, suffix in ((profile, "_profile.py"), (frame, "_frame.py")):
        flags(data, ["assessment_complete"])
        assert data["failure"] is None and data["selected_source_id"] == data["completed_source_id"] == R1_ORDER
        assert data["pending_source_id"] == [] and data["completed_parent_count"] == 5
        assert data["uses_parent_union_as_feasibility_domain"] is False and data["combines_alternative_branches"] is False
        inputs.check(R1 + suffix, data["producer_sha256"])
        inputs.check_map(data["input_sha256"])
    flags(audit, ["audit_complete", "profile_audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified",
                  "all_selected_parents_audited", "full_ordinary_rows_and_signed_norm_rows_checked",
                  "full_two_by_two_frame_reconstruction_checked", "all_cartesian_signatures_and_all_zero_omissions_checked"])
    assert audit["audit"] == "pass" and audit["failure"] is None
    assert audit["selected_source_id"] == audit["completed_source_id"] == R1_ORDER and audit["pending_source_id"] == []
    assert audit["profile_file"] == R1 + "_profile.json" and audit["frame_file"] == R1 + "_frame.json"
    assert audit["artifact_sha256"] == {R1 + "_profile.json": audit["profile_sha256"], R1 + "_frame.json": audit["source_sha256"]}
    inputs.check_map(audit["artifact_sha256"])
    inputs.check(R1 + "_audit.py", audit["auditor_sha256"])
    for key_name, values in (("verified_profile_input_sha256", profile["input_sha256"]), ("verified_frame_input_sha256", frame["input_sha256"])):
        assert audit[key_name] == values
        inputs.check_map(values)
    inputs.check(audit["scope_file"], audit["scope_sha256"])
    inputs.check_map(audit["frozen_b23_artifact_sha256"])
    assert len(audit["frozen_b23_artifact_sha256"]) == 20
    scope = inputs.json(audit["scope_file"])
    old_coverage = baseline["base"]["family_coverage"]["quadratic_field_norm_frame_extension"]
    full_domain = unique(audit["full_r1_quadratic_domain_source_id"])
    assert full_domain == set(old_coverage["selected_source_id"]) and len(full_domain) == 28
    previous = unique(old_coverage["completed_source_id"])
    assert len(previous) == 15 and previous.isdisjoint(R1_ORDER)
    assert audit["preceding_completed_source_id"] == sorted(previous)
    assert audit["collection_completed_source_id"] == sorted(previous | set(R1_ORDER))
    assert audit["collection_pending_source_id"] == sorted(R1_PENDING)
    assert R1_PENDING | set(R1_ORDER) == BASE_R1_PENDING
    assert profile["collection_completed_source_id"] == audit["collection_completed_source_id"]
    assert profile["collection_pending_source_id"] == audit["collection_pending_source_id"]
    assert audit["collection_classification_complete"] is False and profile["collection_classification_complete"] is False
    assert audit["excluded_source_id"] == frame["excluded_source_id"] == [712, 673]
    assert audit["retained_source_id"] == frame["retained_source_id"] == [75, 79, 217]
    pr, fr, ar = [by_id(data["candidate"]) for data in (profile, frame, audit)]
    assert set(pr) == set(fr) == set(ar) == set(R1_ORDER)
    leaves = []
    identities = ["inherited_branch_index", "support_case_index", "family", "source_file", "source_sha256", "projection_joint_class_index"]
    for sid in R1_ORDER:
        p, f, checked = pr[sid], fr[sid], ar[sid]
        flags(p, ["complete"])
        flags(f, ["complete"])
        assert checked["profile_audit"] == checked["frame_audit"] == "pass"
        assert checked["excluded"] == f["excluded"] == (sid in {712, 673})
        assert checked["retained_union_deletion_index"] == f["retained_union_deletion_index"]
        ordinary_identity(inputs, baseline, sid, p["ordinary_record_file"], p["ordinary_record_sha256"])
        assert p["ordinary_record_file"] == f["ordinary_record_file"] and p["ordinary_record_sha256"] == f["ordinary_record_sha256"]
        local = []
        assert len(p["branch"]) == len(f["branch"]) == checked["inherited_branch_count"]
        for pb, fb in zip(p["branch"], f["branch"]):
            identity = fb["inherited_projection_identity"]
            assert identity == {k: pb[k] for k in identities}
            inputs.check(identity["source_file"], identity["source_sha256"])
            assert fb["before_field_allowed_deletion_index"] == pb["allowed_deletion_index"]
            assert fb["omitted_all_zero_joint_class"] == pb["omitted_joint_class"]
            assert len(fb["leaf"]) == len(pb["joint_class"])
            for j, (pl, fl) in enumerate(zip(pb["joint_class"], fb["leaf"])):
                assert fl["joint_leaf_index"] == j
                assert pl["field_class_index_by_factor"] == fl["field_class_index_by_factor"]
                assert pl["allowed_deletion_index"] == fl["allowed_deletion_index"]
                assert fl["configuration"]["status"] in ("infeasible", "rationally feasible")
                local.append({"inherited_projection_identity": identity, "joint_leaf_index": j,
                              "field_class_index_by_factor": fl["field_class_index_by_factor"],
                              "allowed_deletion_index": fl["allowed_deletion_index"],
                              "configuration_status": fl["configuration"]["status"]})
        assert local == checked["verified_leaf_identity"] and len(local) == checked["verified_joint_leaf_count"]
        leaves.extend({"source_id": sid, **row} for row in local)
    statistic_fields = ["completed_parent_count", "completed_joint_leaf_count", "completed_allowed_column_count", "completed_norm_frame_row_count",
                        "rational_witness_count", "farkas_certificate_count", "retained_union_type_count", "retained_leaf_weighted_type_count"]
    assert all(audit[k] == frame[k] for k in statistic_fields)
    assert [audit[k] for k in statistic_fields[:6]] == [5, 629, 887, 710, 3, 626]
    assert len(leaves) == 629 and sum(len(l["allowed_deletion_index"]) for l in leaves) == 887
    assert audit["profile_statistic"] == {k: profile[k] for k in audit["profile_statistic"]}
    metadata = {sid: {"retained_union_deletion_index": fr[sid]["retained_union_deletion_index"]} for sid in R1_ORDER}
    return family(R1 + "_frame.json", R1 + "_audit.json", BASE_R1_PENDING, R1_ORDER, {712, 673}, metadata,
                  {"completion_kind": "independently audited saved numerical certificates", "scope_file": audit["scope_file"],
                   "full_r1_domain_source_id": sorted(full_domain), "previous_completed_source_id": sorted(previous),
                   "cumulative_completed_source_id": audit["collection_completed_source_id"],
                   "cumulative_pending_source_id": audit["collection_pending_source_id"], "verified_leaf_identity": leaves,
                   "statistic": {k: audit[k] for k in statistic_fields}, "profile_statistic": audit["profile_statistic"]})


def check129(inputs, baseline):
    data = inputs.json(PAIR129 + ".json")
    audit = inputs.json(PAIR129 + "_numeric_audit.json")
    flags(data, ["assessment_complete", "complete_incoming_parent_coverage_bound", "retained_leaf_contradiction_verified",
                 "parent_exclusion_follows_conditional_on_independent_audit"])
    flags(audit, ["audit_complete", "audited_assessment_complete", "complete_incoming_parent_coverage_verified", "parent_excluded",
                  "all_projector_trace_and_diagonal_identities_verified", "independent_coordinate_signs_preserved"])
    assert data["failure"] is None and audit["failure"] is None
    assert data["source_id"] == audit["source_id"] == 129 and audit["excluded_source_id"] == [129]
    inputs.check(PAIR129 + ".py", data["producer_sha256"])
    inputs.check(PAIR129 + "_numeric_audit.py", audit["auditor_sha256"])
    inputs.check_map(data["input_sha256"])
    inputs.check_map(audit["verified_input_sha256"])
    inputs.check_map(audit["artifact_sha256"])
    assert audit["inherited_leaf_identity"] == data["inherited_leaf_identity"]
    identity = data["inherited_leaf_identity"]
    assert identity["joint_leaf_index"] == 1 and identity["field_class_index_by_factor"] == [1]
    assert identity["allowed_deletion_index"] == [2, 7, 41, 60]
    assert data["count_system"]["unique_count"] == audit["unique_count"] == ["50", "5", "3", "1"]
    assert data["count_system"]["type7_forced_count"] == "5" and data["capacity_certificate"]["integer_capacity"] == 3
    assert data["capacity_certificate"]["all_ones_unscaled_quadratic_form_upper_bound"] == "-15/28"
    assert audit["inherited_total_leaf_count"] == 17 and audit["inherited_infeasible_leaf_count"] == 16
    assert audit["local_pair_count"] == data["local_pair_count"] == 9
    assert audit["local_sign_case_count"] == data["local_sign_case_count"] == 28
    original = inputs.json("spectral_quadratic_field_extension_frame.json")
    incoming = by_id(original["candidate"])[129]
    ordinary_identity(inputs, baseline, 129, incoming["ordinary_record_file"], incoming["ordinary_record_sha256"])
    return family(PAIR129 + ".json", PAIR129 + "_numeric_audit.json", {129}, {129}, {129},
                  {129: {"retained_union_deletion_index": []}},
                  {"completion_kind": "independently audited numerical capacity certificate",
                   "verified_leaf_identity": [identity], "capacity_certificate": data["capacity_certificate"],
                   "unique_count": audit["unique_count"], "whole_parent_excluded": True})


def check235(inputs, baseline):
    data = inputs.json(PAIR235 + ".json")
    audit = inputs.json(PAIR235 + "_audit.json")
    flags(data, ["assessment_complete", "excluded", "complete_inherited_surviving_leaf_coverage_verified",
                 "inherited_frame_audit_covers_all_parent_alternatives", "inherited_projection_source_and_support_case_binding_verified"])
    flags(audit, ["audit_complete", "source235_excluded", "complete_inherited_surviving_leaf_coverage_verified",
                  "all_producer_input_sha256_verified", "all_producer_pair_count_and_common_switch_claims_verified",
                  "all_source235_ordinary_frame_and_rank_one_input_bindings_verified"])
    assert data["source_id"] == audit["source_id"] == 235
    assert data["new_excluded_parent_source_id"] == audit["new_excluded_parent_source_id"] == [235]
    inputs.check(PAIR235 + ".py", data["producer_sha256"])
    inputs.check(PAIR235 + "_audit.py", audit["auditor_sha256"])
    inputs.check_map(data["input_sha256"])
    inputs.check_map(audit["verified_input_sha256"])
    for k in ("inherited_projection_identity", "norm_joint_class_index", "number_field_class_index", "allowed_deletion_index", "incoming_feasible_frame_leaf_identity"):
        assert data[k] == audit[k]
    assert data["incoming_feasible_frame_leaf_identity"] == [[235, 9, 0]]
    assert data["norm_joint_class_index"] == 9 and data["number_field_class_index"] == 0
    assert data["allowed_deletion_index"] == [1, 9, 10, 33, 82, 169, 261, 338, 360, 434, 519]
    assert data["count"]["unique_nonnegative_count_in_allowed_order"] == audit["count"]["unique_nonnegative_count_in_allowed_order"] == [10, 33, 12, 0, 0, 0, 0, 1, 0, 2, 1]
    assert data["count"]["full_ordinary_plus_frame_column_by_allowed_index"] == audit["count"]["full_original_column_in_allowed_order"]
    assert data["count"]["full_ordinary_plus_frame_target"] == audit["count"]["full_original_target"]
    assert data["pair"]["deletion_index"] == audit["pair"]["deletion_index"] == [338, 1]
    assert data["pair"]["forced_seidel_off_diagonal_entry"] == audit["pair"]["forced_seidel_off_diagonal_entry"] == "2"
    assert audit["pair"]["contradiction_to_off_diagonal_in_minus_one_plus_one"] is True
    assert data["pair_count_evaluated"] == audit["pair_count_evaluated"] == 1
    incoming = by_id(inputs.json("spectral_number_field_projection_frame_extension.json")["candidate"])[235]
    ordinary_identity(inputs, baseline, 235, incoming["ordinary_record_file"], incoming["ordinary_record_sha256"])
    return family(PAIR235 + ".json", PAIR235 + "_audit.json", {235}, {235}, {235},
                  {235: {"retained_union_deletion_index": []}},
                  {"completion_kind": "independently audited numerical zero-row pair certificate",
                   "verified_leaf_identity": data["incoming_feasible_frame_leaf_identity"],
                   "inherited_projection_identity": data["inherited_projection_identity"],
                   "unique_nonnegative_count": audit["count"]["unique_nonnegative_count_in_allowed_order"],
                   "required_pair": [338, 1], "forced_seidel_entry": "2", "whole_parent_excluded": True})


def check256(inputs, baseline):
    data = inputs.json(HIGH256 + "_preflight.json")
    audit = inputs.json(HIGH256 + "_audit.json")
    manifest = inputs.json(HIGH256 + "_manifest.json")
    flags(data, ["assessment_complete", "complete_old_leaf_coverage_verified"])
    flags(audit, ["audit_complete", "complete_old_leaf_coverage_verified", "source_256_excluded_by_verified_certificate"])
    assert data["source_id"] == audit["source_id"] == manifest["source_id"] == 256
    assert data["parent_excluded"] is False and data["independent_numerical_audit_complete"] is False
    assert manifest["source_excluded"] is True and manifest["sole_retained_leaf_count"] == 1
    inputs.check(HIGH256 + "_preflight.py", data["producer_sha256"])
    inputs.check(HIGH256 + "_audit.py", audit["auditor_sha256"])
    inputs.check_map(data["verified_input_sha256"])
    inputs.check_map(audit["verified_input_sha256"])
    assert data["allowed_deletion_index"] == audit["allowed_deletion_index"] and len(data["allowed_deletion_index"]) == 22
    assert len(data["full_count_matrix"]) == 17 and all(len(row) == 22 for row in data["full_count_matrix"])
    assert len(data["full_count_target"]) == 17
    assert audit["rank_certificate"]["row_rank"] == data["row_rank"] == 11
    assert audit["rank_certificate"]["augmented_row_rank"] == data["augmented_row_rank"] == 11
    assert audit["rank_certificate"]["affine_dimension"] == data["affine_dimension"] == 11
    assert audit["raw_weighted_kernel_verified_pair_count"] == data["all_pair_count"] == 253
    assert audit["exact_Cauchy_sign_certificate_verified_count"] == 506
    assert audit["within_type_capacity_verified_count"] == 22
    cert = audit["closure_certificate"]
    assert cert["identity_coefficient_by_type"] == {"33": "1", "182": "-1", "522": "1", "550": "1", "1331": "1"}
    assert cert["identity_target"] == "10"
    assert cert["required_capacity"] == {"33": 8, "522": 1, "550": 1, "1331": 1}
    for name, capacity in cert["required_capacity"].items():
        assert data["within_type_capacity"][name]["upper_bound"] == capacity
    assert cert["required_zero_residual_kernel"] == {"33,550": "2", "33,1331": "0"}
    assert cert["forced_present_type"] == 33 and cert["forced_present_lower_bound"] == 7
    assert cert["consequently_absent_type"] == [550, 1331]
    assert cert["final_count_identity_left_side_upper_bound"] == 9 and cert["final_count_identity_target"] == 10
    incoming = by_id(inputs.json("spectral_number_field_projection_frame.json")["candidate"])[256]
    assert incoming["complete"] is True and incoming["excluded"] is False and len(incoming["branch"]) == 1
    branch = incoming["branch"][0]
    assert branch["old_joint_class_index"] == branch["number_field_class_index"] == 0
    assert branch["allowed_deletion_index"] == data["allowed_deletion_index"]
    assert branch["configuration"]["status"] == "rationally feasible"
    ordinary_identity(inputs, baseline, 256, incoming["ordinary_record_file"], incoming["ordinary_record_sha256"])
    identity = {"source_id": 256, "old_joint_class_index": 0, "number_field_class_index": 0,
                "allowed_deletion_index": data["allowed_deletion_index"]}
    return family(HIGH256 + "_preflight.json", HIGH256 + "_audit.json", {256}, {256}, {256},
                  {256: {"retained_union_deletion_index": []}},
                  {"completion_kind": "final proof with independently audited numerical count and capacity certificate",
                   "verified_leaf_identity": [identity], "closure_certificate": cert,
                   "historical_producer_parent_excluded": False, "historical_producer_audit_complete": False,
                   "complete_count_row_count": 17, "complete_count_column_count": 22,
                   "row_rank": 11, "affine_dimension": 11, "whole_parent_excluded": True})


def check676(inputs, baseline, final_evidence):
    assert set(THEORY676) <= set(final_evidence)
    for name in THEORY676:
        inputs.check(name, final_evidence[name])
    meta = by_id(inputs.json("spectral_resultant_squareclass_profile.json")["candidate"])[676]
    assert [(f["polynomial_descending"], f["multiplicity"]) for f in meta["factor"]] == [([1, -14], 1), ([1, -11], 13), ([1, -24, 131], 2)]
    ordinary_name = "spectral_deletion_resume_record/022c9571a789324fe0568d8d91e1f640590da08f28820afecf75308c7d936f6d.json"
    ordinary_hash = "8454189976517bf521b232aacbe88232e39f26f02a4e78a954e5ad91c1a03799"
    ordinary_identity(inputs, baseline, 676, ordinary_name, ordinary_hash)
    assert meta["ordinary_record_file"] == ordinary_name and meta["ordinary_record_sha256"] == ordinary_hash
    # The fixed proof/review bytes, accepted after an independent complete
    # theory review, are the evidence.  No numerical-audit flag is invented.
    return family("spectral_source676_closure.md", "spectral_source676_closure_audit.md", {676}, {676}, {676},
                  {676: {"retained_union_deletion_index": []}},
                  {"completion_kind": "independently audited pure-theory whole-parent proof",
                   "numerical_audit_applicable": False, "new_numerical_program_executed": False,
                   "root_final_proof_and_independent_review_accepted": True,
                   "proof_file_sha256": {name: final_evidence[name] for name in THEORY676},
                   "ordinary_record_file": ordinary_name, "ordinary_record_sha256": ordinary_hash,
                   "characteristic_factor": [{"polynomial_descending": [1, 5], "multiplicity": 41}]
                       + [{"polynomial_descending": f["polynomial_descending"], "multiplicity": f["multiplicity"]} for f in meta["factor"]],
                   "all_weight_branches_excluded": True, "weight5_branch_excluded": True,
                   "remaining_weight_count": [45, 14, 0], "forced_deletion_type_index": [0, 3, 10, 14],
                   "forced_deletion_type_count": [8, 36, 9, 6], "subconfiguration_size": 44,
                   "subconfiguration_rank_upper_bound": 16, "subconfiguration_rank_lower_bound": "275/17",
                   "whole_parent_excluded": True})


def check_complete_groups(inputs, final_evidence):
    assert all(len(digest) == 64 and set(digest) <= set("0123456789abcdef") for digest in final_evidence.values())
    inputs.check_map(GROUP_MANIFEST)
    r1 = inputs.json(R1 + "_input.json")
    high = inputs.json(HIGH256 + "_manifest.json")
    flags(r1, ["manifest_complete", "independent_audit_complete", "frozen_b23_twenty_unchanged_verified",
               "frozen_b22_six_unchanged_verified", "all_new_scope_profile_frame_audit_input_hashes_verified"])
    assert r1["selected_source_id"] == R1_ORDER and len(r1["frozen_new_artifact_sha256"]) == 17
    inputs.check_map(r1["frozen_new_artifact_sha256"])
    inputs.check_map(r1["all_input_sha256"])
    inputs.check_map(r1["frozen_b22_summary_artifact_sha256"])
    inputs.check_map(r1["frozen_b23_artifact_sha256"])
    high_files = {row["file"]: row["sha256"] for row in high["file"]}
    assert len(high_files) == len(high["file"]) == 10
    inputs.check_map(high_files)
    for row in high["file"]:
        assert len(inputs.read(row["file"])) == row["byte_count"]
    singleton = {PAIR129 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_numeric_audit.py", "_numeric_audit.json")}
    singleton |= {PAIR235 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_audit.py", "_audit.json")}
    required = set(GROUP_MANIFEST) | set(r1["frozen_new_artifact_sha256"]) | set(high_files) | singleton | set(THEORY676)
    assert len(required) == 49 and set(final_evidence) == required
    assert all(final_evidence[name] == digest for name, digest in GROUP_MANIFEST.items())
    assert all(final_evidence[name] == digest for name, digest in r1["frozen_new_artifact_sha256"].items())
    assert all(final_evidence[name] == digest for name, digest in high_files.items())
    inputs.check_map(final_evidence)
    return {"remaining_r1": sorted(set(r1["frozen_new_artifact_sha256"]) | {R1 + "_input.json"}),
            "source129": sorted(name for name in singleton if name.startswith(PAIR129)),
            "source235": sorted(name for name in singleton if name.startswith(PAIR235)),
            "source256": sorted(set(high_files) | {HIGH256 + "_manifest.json"}),
            "source676": THEORY676}


def combine(baseline, families):
    raw = {name: family["excluded"] for name, family in families.items()}
    assert list(families) == METHOD and list(raw.values()) == EXPECTED_CUT
    raw_union = set.union(*raw.values())
    assert raw_union == {129, 235, 256, 673, 676, 712}
    assert raw_union <= baseline["remaining"] and sum(map(len, raw.values())) == len(raw_union) == 6
    selected = set.union(*(f["selected"] for f in families.values()))
    completed = set.union(*(f["completed"] for f in families.values()))
    pending = set.union(*(f["pending"] for f in families.values()))
    assert selected <= baseline["remaining"] and len(selected) == 17 and len(completed) == 9
    assert not pending & completed and pending | completed == selected and pending == R1_PENDING
    assigned = baseline["excluded"] | raw_union
    remaining = baseline["remaining"] - raw_union
    assert len(assigned) == 1688 and len(remaining) == 30
    assert len(remaining & baseline["simple"]) == 21 and len(remaining & baseline["no_simple"]) == 9
    assert not remaining & baseline["high_only"]
    methods = {name: set(ids) for name, ids in baseline["methods"].items()}
    assert not set(METHOD) & set(methods)
    methods.update(raw)
    assert set.union(*methods.values()) == assigned and sum(map(len, methods.values())) == len(assigned)
    r1 = families[METHOD[0]]["coverage"]
    r1_completed = set(r1["cumulative_completed_source_id"])
    r1_domain = set(r1["full_r1_domain_source_id"])
    r1_norm_excluded = set(baseline["base"]["method_source_id"]["quadratic_field_norm_frame_extension"]) | raw[METHOD[0]]
    assert len(r1_completed) == 20 and len(r1_domain) == 28 and len(r1_norm_excluded) == 15
    assert r1_domain - r1_completed == R1_PENDING
    candidate = []
    for sid in sorted(baseline["all_id"]):
        row = dict(baseline["rows"][sid])
        row["previous_summary_file"] = BASE
        row["previous_summary_status"] = row["status"]
        row["previous_new_parent_exclusion_evidence"] = row.get("new_parent_exclusion_evidence", [])
        row["exclusion_method"] = [name for name, ids in methods.items() if sid in ids]
        row["new_parent_exclusion_evidence"] = [name for name in METHOD if sid in raw[name]]
        row["new_evidence_repeats_baseline_exclusion"] = False
        row["status"] = "excluded" if sid in assigned else "ordinary-feasible"
        row["remain"] = sid in remaining
        for name, f in families.items():
            row[name + "_status"] = ("excluded" if sid in f["excluded"] else "retained" if sid in f["completed"]
                                     else "pending-unexamined" if sid in f["pending"] else "outside-selected-scope")
            row[name + "_parent_complete"] = sid in f["completed"]
            row[name + "_parent_independently_audited"] = sid in f["completed"]
            row[name + "_pending"] = sid in f["pending"]
            if sid in f["completed"]:
                row[name + "_source_file"] = f["parent_source_file"][sid]
                row[name + "_retained_union_deletion_index"] = f["metadata"][sid]["retained_union_deletion_index"]
        row["r1_quadratic_latest_classification_status"] = ("audited-infeasible" if sid in r1_norm_excluded
            else "audited-rationally-feasible" if sid in r1_completed else "pending-unexamined" if sid in R1_PENDING else "outside-full-domain")
        row["r1_quadratic_latest_classification_complete"] = sid in r1_completed
        candidate.append(row)
    cumulative = {"selected_source_id": sorted(r1_domain), "selected_parent_count": 28,
                  "completed_source_id": sorted(r1_completed), "completed_parent_count": 20,
                  "pending_source_id": sorted(R1_PENDING), "pending_parent_count": 8,
                  "assessment_complete": False, "independent_audit_complete": False,
                  "norm_frame_excluded_source_id": sorted(r1_norm_excluded),
                  "norm_frame_retained_source_id": sorted(r1_completed - r1_norm_excluded),
                  "completed_still_globally_remaining_source_id": sorted(r1_completed & remaining),
                  "scope_rule": "Classified norm-frame retention is a stage result; source129 is subsequently excluded by its independent pair-capacity proof"}
    return {"format_version": 1, "frozen_batch": "B24", "summary_complete": True,
            "source_file": SOURCE, "source_sha256": SOURCE_SHA, "source_count": 1718, "source_enumeration_complete": True,
            "baseline_summary_file": BASE, "baseline_summary_sha256": BASE_SHA,
            "baseline_audit_file": BASE_AUDIT, "baseline_audit_sha256": BASE_AUDIT_SHA,
            "previous_sixty_summary_files_unchanged": True, "baseline_excluded_count": 1682, "baseline_remaining_count": 36,
            "new_method_priority_order": METHOD, "new_excluded_source_id": sorted(raw_union), "new_excluded_count": 6,
            "raw_new_evidence_source_id": {name: sorted(ids) for name, ids in raw.items()},
            "new_method_source_id": {name: sorted(ids) for name, ids in raw.items()},
            "new_evidence_raw_exclusion_count": 6, "new_evidence_union_count": 6, "new_evidence_duplicate_count": 0,
            "new_evidence_overlap_source_id": {}, "new_evidence_already_excluded_source_id": [], "new_evidence_already_excluded_count": 0,
            "selected_evidence_already_excluded_source_id": [], "selected_evidence_already_excluded_count": 0,
            "new_evidence_selected_source_id": sorted(selected), "new_evidence_selected_parent_count": 17,
            "new_evidence_completed_source_id": sorted(completed), "new_evidence_completed_parent_count": 9,
            "new_evidence_pending_source_id": sorted(pending), "new_evidence_pending_parent_count": 8,
            "all_selected_new_evidence_parents_examined": False,
            "deduplication_rule": "Six complete parent exclusions are mutually disjoint final-B23 survivors; eight unexamined R1 parents contribute no exclusion",
            "exclusion_method_count": {name: len(ids) for name, ids in methods.items()},
            "method_source_id": {name: sorted(ids) for name, ids in methods.items()},
            "unconditional_excluded_count": 1688, "remaining_count": 30, "remaining_ordinary_feasible_count": 30,
            "ordinary_pending_count": 0, "ordinary_completed_count": 1214, "ordinary_excluded_count": 572,
            "ordinary_rationally_feasible_count": 642, "deletion_complete": False, "admissible_deletion_complete": True,
            "simple_integer_classification_domain_count": 642, "simple_integer_spectrum_count": 289, "no_simple_integer_spectrum_count": 353,
            "remaining_simple_integer_count": 21, "remaining_no_simple_integer_count": 9,
            "profile_high_degree_only_source_id": sorted(baseline["high_only"]), "remaining_high_degree_only_count": 0,
            "remaining_high_degree_only_source_id": [], "remaining_no_simple_integer_with_simple_quadratic_count": 9,
            "r1_quadratic_cumulative_coverage": cumulative,
            "inherited_simple_integer_classification_recomputed": False, "conditional_geometric_cases_counted_as_new_spectra": False,
            "lp_or_old_mathematical_verification_rerun": False, "matrix_existence_status": "unsolved",
            "status_count": dict(sorted(Counter(row["status"] for row in candidate).items())),
            "excluded_source_id": sorted(assigned), "remaining_source_id": sorted(remaining), "candidate": candidate}


def assess(inputs, final_evidence):
    baseline = load_baseline(inputs)
    groups = check_complete_groups(inputs, final_evidence)
    families = {METHOD[0]: check_remaining_r1(inputs, baseline), METHOD[1]: check129(inputs, baseline),
                METHOD[2]: check235(inputs, baseline), METHOD[3]: check256(inputs, baseline),
                METHOD[4]: check676(inputs, baseline, final_evidence)}
    result = combine(baseline, families)
    result.update({"scope": "B24 complete-parent union of five newly classified R1 parents and the audited source129,235,256,676 closures; eight R1 parents remain unexamined",
                   "fixed_new_evidence_file_sha256": dict(sorted(final_evidence.items())), "complete_evidence_group_file": groups,
                   "family_coverage": {name: f["coverage"] for name, f in families.items()},
                   "whole_parent_completion_gate": "Numerical closures bind complete incoming leaf coverage and independent audits; source676 binds its complete proof and independent pure-theory review across both weight branches",
                   "partial_family_completion_rule": "The remaining R1 selection has 13 parents but only 5 are examined; cumulative classification is 20 of 28 and 8 stay explicitly pending",
                   "excluded_from_union_scope": ["source146 partial leaf restrictions and partial sign or integrality closures", "conditional K2 and K3 geometry", "later B25 evidence"],
                   "limitation": "Remaining rational counts and projected frames do not construct Seidel matrices; complete frozen metadata union does not mean the exploration is complete."})
    return result, baseline["snapshot"]


def markdown(result):
    methods = "\n".join(f"| `{name}` | {count} |" for name, count in result["exclusion_method_count"].items())
    pending = ", ".join(map(str, sorted(R1_PENDING)))
    remaining = ", ".join(map(str, result["remaining_source_id"]))
    group = "\n".join(f"| `{name}` | {len(files)} |" for name, files in result["complete_evidence_group_file"].items())
    return f"""# 配对容量与余下二次域证据的冻结谱排除联合

## 结果

本记录固定 **B24** 的完整 1718 谱源，继承最终 B23 的 1682 项排除。新增完整父谱排除 **`[129, 235, 256, 673, 676, 712]`**，六项均属于原来 36 个存留谱，互不重叠。因此累计排除 **1688** 谱，剩余 **30 = 21 含简单整数根 + 9 无简单整数根** 谱。

| 排除方法 | 唯一归属谱数 |
| --- | ---: |
{methods}

完整逐谱系数键、历史字段、新证据来源及当前待办状态见 [{PREFIX}.json]({PREFIX}.json)。所有六十份历史 summary 文件保持原字节；普通有理谱域的 289/353 简单整数根分类沿已审来源继承。

当前三十个存留 source 为：

`[{remaining}]`

## 余下二次域分类的范围

[本批二次域记录](spectral_quadratic_field_remaining_profile.md) 从 B23 尚未检查的十三父中完成 `[75, 712, 79, 217, 673]`。生产与独审均完成这五父的全部继承分支及联合叶，排除 source 673、712，本阶段保留 source 75、79、217。

| 冻结证据 | 数量 |
| --- | ---: |
| 完成父谱 | 5 |
| 简单二次因子 | 6 |
| 继承保留分支 | 11 |
| 既有支撑拒绝分支 | 7 |
| 平方类 | 642 |
| Cartesian 签名 | 1313 |
| 非空联合叶 | 629 |
| 全零遗漏签名 | 684 |
| 按叶列使用数 | 887 |
| 范数帧新增行 | 710 |
| Farkas 证书 | 626 |
| 有理见证 | 3 |

冻结独审核对 21482 次平方类决定，其中正证书 341、负证书 21141，并核对 17 个零值、全部继承支撑分支、Cartesian 签名与全零遗漏、完整普通删除行及二乘二帧。三份有理见证均含非整数计数，仅证明该阶段有理可行。汇总只核对已保存身份、哈希和覆盖字段，没有重新分类或求解。

累积二次域全域为 **28 父，已审 20 父，未查 8 父**。未查项为 **`[{pending}]`**，仍明确标为 `pending-unexamined`。全域的 `assessment_complete=false` 和 `independent_audit_complete=false`，只对完成范围给出完整结论。本批五父的局部完成不能代替二十八父的全域完成。

二次域阶段累计排除 15 父，阶段保留 `[75, 79, 102, 129, 217]`。其中 source 129 随后由本批独立配对容量证明排除，所以这些已完成项中当前仍在全局存留集的只有 `[75, 79, 102, 217]`。JSON 保留此前阶段字段，另以 `r1_quadratic_latest_classification_status` 和累积覆盖对象给出本批截至时点的分类状态。

## Source 129 的配对容量

[完整证明与数值结果](spectral_quadratic_field_pair_preflight.md) 及其独立理论、数值审计覆盖 source 129 的全部十七个继承联合叶。十六叶已排除，唯一存留叶为 joint leaf 1、field class `[1]`，允许删除类型 `[2, 7, 41, 60]`。

完整计数系统唯一确定 `[50, 5, 3, 1]`，故 type 7 必须出现五次。逐坐标的一维投影符号独立保留。对 type 7 的两个坐标，正半定投影条件导出的容量为至多三；五坐标的全一向量给出未缩放二次型上界 `-15/28`，矛盾。独审核对完整计数、所有投影迹与对角身份、九个局部类型对和二十八个符号情形，并确认完整父谱覆盖。

## Source 235 的零残量配对

[完整证明与数值结果](spectral_number_field_pair_support_extension.md) 及其独审覆盖 source 235 的唯一继承可行叶 `(source, norm class, field class)=(235,9,0)`，包括原支撑 case 2、继承分支 1 和旧奇秩一 joint class 1 的身份。

完整普通删除加帧方程及非负性在允许类型 `[1,9,10,33,82,169,261,338,360,434,519]` 上唯一确定计数 `[10,33,12,0,0,0,0,1,0,2,1]`。type 338 与 type 1 均必须出现，但零残量投影把两者之间的 Seidel 非对角元强制为 2，与其必须属于 `{{-1,1}}` 矛盾。本批依据完整父谱配对证明计数，先前跨因子限制仅作来源依赖。

## Source 256 的最后高次分支

[最终证明](spectral_number_field_last_high_source256.md) 与[独立数值审计](spectral_number_field_last_high_source256_audit.json) 关闭其唯一旧联合叶。完整计数矩阵为 17 行、22 列，秩 11、仿射维数 11；独审核对全部 253 个类型对、506 份精确 Cauchy 符号证书和 22 个同类型容量。

固定计数行的有理组合给出

\\[
n_{{33}}-n_{{182}}+n_{{522}}+n_{{550}}+n_{{1331}}=10.
\\]

容量为 `n33≤8` 且 `n522,n550,n1331≤1`，先得 `n33≥7`。`P13` 在 type 33 上的对角为零，而 `P11` 在 type 550、1331 上的对角为零；正半定性使各自相应行列为零。因此 33–550、33–1331 两对的两个剩余投影项均为零，分别强制 Seidel 非对角元为 `G33,550=2`、`G33,1331=0`，均不属于 `{{-1,1}}`，故排除 type 550、1331。计数恒等式左侧于是至多 `8+1=9`，与 10 矛盾。历史 preflight 的 `parent_excluded=false` 和当时尚未独审的标志保持原样；最终计数依据随后冻结的完整证明及独审。

source 256 是 B23 无简单整数根存留中唯一只有高次简单因子的谱。排除后，九个无简单整数根存留全部含简单二次因子。

## Source 676 的完整理论排除

[最终闭合证明](spectral_source676_closure.md) 与[独立终审](spectral_source676_closure_audit.md) 完成特征多项式

\\[
(x+5)^{{41}}(x-14)(x-11)^{{13}}(x^2-24x+131)^2
\\]

的全部权重分支。权重 5 分支由大纤维的加权矩矛盾排除；剩余权重计数为 `(45,14,0)`。完整整数格分析与取向分类强制删除类型 `[0,3,10,14]` 的计数为 `[8,36,9,6]`，进而使 44 个原向量落在至多 16 维空间，但其 Gram 秩至少为 `275/17>16`，矛盾。

此组绑定 preflight、纤维、格分类、闭合证明及各自独审共八份文档。type 14 的十二个向量取向均保留，只归并六种配对排列。全链是独审通过的纯理论证明，没有待执行的数值步骤；JSON 明确设 `numerical_audit_applicable=false`，没有虚构数值审计完成标志。

## 输入与冻结

本批绑定下列完整新证据组共四十九份文件；两份组内 manifest 自身也在哈希清单中。

| 证据组 | 文件数 |
| --- | ---: |
{group}

输入快照继承 B23 的 2151 项固定输入及两份嵌入普通生产字节，并绑定六十份历史 summary 与新增证据的必要依赖。共检查 **{result['checked_input_file_count']}** 项输入。完整清单与字节哈希见 [{PREFIX}_input.json]({PREFIX}_input.json)；数值生产结果、其独审与理论证明各自保持历史字节。

谱编号是固定 1718 多项式列表的一基位置，谱键为原始降幂系数的紧凑 JSON 字节 SHA-256。本程序的默认模式读取冻结快照，仅比较本批重新组合的元数据与已有输出；`--freeze-input` 拒绝覆盖已有本批三份输出。冻结生成与独立汇总审计各仅运行一次，不执行旧数学程序、旧审计、平方类分类、LP 或新搜索。

## 语义与边界

普通删除保留 `admissible_deletion_complete=true`、`deletion_complete=false`：1214 个同余适用谱完成普通删除，504 个同余排除谱没有删除 deck。普通删除待办为 0；本批二次域分类另有 8 父待查，两个范围互不混淆。

本批新证据共选择 17 父，完成 9 父，待查 8 父；完成九父中排除六父，阶段保留三父。六项新排除均为 B23 存留，原始计数与去重计数同为六，所有历史方法的归属保持不变。

source 146 的部分叶限制、条件 K2/K3 几何和后续 B25 证据不进入本批联合。**矩阵存在性仍未解决。** 有理计数或投影帧存留不能替代整数重数、共同符号和 Seidel 矩阵实现；`summary_complete` 只表示这些冻结证据的汇总与范围核对完成。
"""


def expire(signum, frame):
    raise TimeoutError("Bounded B24 metadata union exceeded 3 CPU seconds")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-input", action="store_true")
    parser.add_argument("--evidence-sha256-file", type=Path)
    args = parser.parse_args()
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 3 - time.process_time()))
    snapshot_path = WORK / (PREFIX + "_input.json")
    json_path, markdown_path = [WORK / (PREFIX + suffix) for suffix in (".json", ".md")]
    if args.freeze_input:
        assert not any(path.exists() for path in (snapshot_path, json_path, markdown_path)), "Refusing to overwrite frozen B24 artifacts"
        assert args.evidence_sha256_file is not None
        final_evidence = json.loads(args.evidence_sha256_file.read_bytes())
        inputs = FrozenInput()
    else:
        assert args.evidence_sha256_file is None
        inputs = FrozenInput(json.loads(snapshot_path.read_bytes()))
        final_evidence = inputs.snapshot["final_evidence_sha256"]
    result, previous_snapshot = assess(inputs, final_evidence)
    snapshot = {"format_version": 1, "frozen_batch": "B24", "scope": result["scope"],
                "baseline_summary_sha256": BASE_SHA, "baseline_audit_sha256": BASE_AUDIT_SHA,
                "final_evidence_sha256": dict(sorted(final_evidence.items())),
                "new_method_priority_order": result["new_method_priority_order"],
                "complete_evidence_group_file": result["complete_evidence_group_file"],
                "embedded_utf8_file": previous_snapshot["embedded_utf8_file"],
                "input_sha256": dict(sorted(inputs.checked_sha256.items())),
                "external_file": sorted(set(inputs.checked_sha256) - set(previous_snapshot["embedded_utf8_file"])),
                "replay_rule": "Frozen ordinary embedded bytes take precedence; external bytes retain their original hashes; default replay checks frozen outputs without writing"}
    snapshot_body = json.dumps(snapshot, indent=2) + "\n"
    if not args.freeze_input:
        assert snapshot == inputs.snapshot
    result.update({"input_snapshot_file": snapshot_path.name, "input_snapshot_sha256": sha(snapshot_body.encode()),
                   "summary_script_sha256": sha(Path(__file__).read_bytes()),
                   "input_sha256": dict(sorted(inputs.checked_sha256.items())), "checked_input_file_count": len(inputs.checked_sha256)})
    json_body = json.dumps(result, indent=2) + "\n"
    markdown_body = markdown(result)
    if args.freeze_input:
        snapshot_path.write_text(snapshot_body)
        json_path.write_text(json_body)
        markdown_path.write_text(markdown_body)
    else:
        assert json_path.read_text() == json_body and markdown_path.read_text() == markdown_body
    cpu = time.process_time()
    assert cpu < 3
    print(json.dumps({"summary_complete": True, "new_excluded_source_id": result["new_excluded_source_id"],
                      "new_excluded_count": 6, "unconditional_excluded_count": 1688, "remaining_count": 30,
                      "remaining_simple_integer_count": 21, "remaining_no_simple_integer_count": 9,
                      "r1_quadratic_completed_parent_count": 20, "r1_quadratic_pending_parent_count": 8,
                      "checked_input_file_count": result["checked_input_file_count"],
                      "cpu_seconds_including_import_before_output": cpu}, indent=2), flush=True)
    assert time.process_time() < 3
    signal.setitimer(signal.ITIMER_PROF, 0)


if __name__ == "__main__":
    main()
