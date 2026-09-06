"""Prepare the B29 frozen metadata union; no execution before final root GO.

The complete B28 snapshot and all ninety historical summary files remain
immutable. No mathematical certificate, solver or compressed decoder runs.
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import resource
import signal
import time

from spectral_exclusion_summary_next import Input, indexed, key, sha, unique


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_final_integer"
BASE_PREFIX = "spectral_exclusion_summary_integral_projection"
BASE, BASE_INPUT, BASE_AUDIT = [BASE_PREFIX + suffix for suffix in (".json", "_input.json", "_audit.json")]
BASE_FILES = {
    BASE_PREFIX + ".py": "7df064326449a687438d89187f3e3c6fbbc76f3eeb280d8ee32be3dea74bae11",
    BASE: "e7e1930c9b286aeb9ffe478f6dbdffe7d0867653a485f5cf04080cfe917e479a",
    BASE_INPUT: "14a8c4013dc2350f9413ab31d4b538e8e8561aa0de4198f28d3eebe03f857606",
    BASE_PREFIX + ".md": "c2735f6f9674542079b97c872705dec46ee488c4f8c9007550ac4af4365bacbb",
    BASE_PREFIX + "_audit.py": "63e2e8e787528ba1221ee9d7810fb68c3b174a4f7c7188c24d2affeb75fbe6f0",
    BASE_AUDIT: "fd5dab214e5af3f2e10b1061b7c71bfcdca666018e529c9a9111393ecaf5a4b4",
}
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
HAND55 = "spectral_integer_source55_rank_two_projection"
MANIFEST55 = "spectral_integer_source55_closure_manifest"
METHOD = ["integer_rank_two_projection_source55"]
EXPECTED_SOURCE_ID = [55]
EXPECTED_CUT = [{55}]
ROOT_ACCEPTED_SOURCE_ID = [55]
EXPECTED_REMAINING_SOURCE_ID = [38]
EXPECTED_SIMPLE_REMAINING_SOURCE_ID = [38]
EXPECTED_NO_SIMPLE_REMAINING_SOURCE_ID = []
FINAL_READINESS_ACCEPTED = True
WORKING_CPU_LIMIT = 2.5
HARD_CPU_LIMIT = 3
UPPER_BOUND_NAVIGATION = "../output/upper-bound.md"
UPPER_BOUND_NAVIGATION_SHA = "277f611f4195cbc7621257657c830ae647c453489d52123e427b655d079d5881"
HAND55_MANIFEST_SHA = "b1cce22403c564a465be08be0b03ae13ec6d05c264e4534c15f5b28218ea28b9"
FINAL_SINGLETON_GROUPS = {"source55": [HAND55 + ".md", HAND55 + "_audit.md", MANIFEST55 + ".py", MANIFEST55 + ".json"]}
EXPECTED_NEW_EVIDENCE_FILE_COUNT = 4


class FrozenInput(Input):
    def __init__(self, snapshot=None):
        super().__init__(snapshot)
        self.parsed = {}

    def read(self, name):
        if name != UPPER_BOUND_NAVIGATION:
            return super().read(name)
        if name not in self.cache:
            raw = (WORK / name).read_bytes()
            assert sha(raw) == UPPER_BOUND_NAVIGATION_SHA
            if self.snapshot is not None:
                assert self.snapshot["input_sha256"][name] == UPPER_BOUND_NAVIGATION_SHA
            self.cache[name] = raw
            self.checked_sha256[name] = UPPER_BOUND_NAVIGATION_SHA
        return self.cache[name]

    def json(self, name):
        assert name.endswith(".json"), "Compressed bytes may only be hash-bound"
        if name not in self.parsed:
            self.parsed[name] = json.loads(self.read(name))
        return self.parsed[name]


def flags(value, names):
    for name in names:
        assert value[name] is True, name


def by_id(rows):
    result = {row["source_id"]: row for row in rows}
    assert len(result) == len(rows)
    return result


def selected_fields(original, saved):
    return {name: original[name] for name in saved}


def load_baseline(inputs):
    inputs.check_map(BASE_FILES)
    inputs.check(SOURCE, SOURCE_SHA)
    snapshot = inputs.json(BASE_INPUT)
    if inputs.snapshot is None:
        for name, entry in snapshot["embedded_utf8_file"].items():
            raw = entry["content"].encode()
            assert sha(raw) == entry["sha256"] and name not in inputs.cache
            inputs.cache[name] = raw
            inputs.checked_sha256[name] = entry["sha256"]
    base, audit, source = [inputs.json(name) for name in (BASE, BASE_AUDIT, SOURCE)]
    flags(audit, ["audit_complete", "freeze_recommended", "all_1718_coefficient_keys_and_complete_candidate_rows_verified",
                  "all_completed_parent_and_branch_identity_coverage_verified", "all_new_parent_exclusions_have_complete_independent_audit_coverage",
                  "historical_and_current_r1_classification_statuses_distinguished", "pending_parent_status_and_no_exclusion_verified",
                  "hand_only_and_scalar_independent_audit_kinds_distinguished", "r1_quadratic_stage_classification_unchanged"])
    old_files = dict(audit["previous_eighty_four_file_sha256"])
    assert len(old_files) == 84 and not set(old_files) & set(BASE_FILES)
    old_files.update(BASE_FILES)
    assert len(old_files) == 90
    assert audit["artifact_sha256"] == {name: digest for name, digest in BASE_FILES.items() if name not in (BASE_AUDIT, BASE_PREFIX + "_audit.py")}
    assert audit["audit_script_sha256"] == BASE_FILES[BASE_PREFIX + "_audit.py"]
    inputs.check_map(old_files)
    assert base["input_sha256"] == snapshot["input_sha256"] == audit["input_sha256"]
    assert len(snapshot["input_sha256"]) == base["checked_input_file_count"] == audit["checked_input_file_count"] == 2530
    assert len(snapshot["embedded_utf8_file"]) == 2
    for name, entry in snapshot["embedded_utf8_file"].items():
        assert sha(entry["content"].encode()) == entry["sha256"] == snapshot["input_sha256"][name]
        inputs.check(name, entry["sha256"])
    inputs.check_map(snapshot["input_sha256"])
    assert set(snapshot["external_file"]) == set(snapshot["input_sha256"]) - set(snapshot["embedded_utf8_file"])
    flags(base, ["summary_complete", "source_enumeration_complete", "admissible_deletion_complete"])
    assert base["frozen_batch"] == audit["frozen_batch"] == "B28"
    assert base["source_sha256"] == audit["source_sha256"] == SOURCE_SHA
    assert source["complete"] is True and source["polynomial_count"] == base["source_count"] == audit["source_count"] == 1718
    coefficients = {i: row["coefficient"] for i, row in enumerate(source["polynomial"], 1)}
    keys = {i: key(value) for i, value in coefficients.items()}
    unique(list(keys.values()))
    all_id = set(keys)
    rows = indexed(base["candidate"], keys)
    assert set(rows) == all_id
    for sid, row in rows.items():
        assert row["F_coefficient_descending"] == coefficients[sid]
    excluded, remaining = unique(base["excluded_source_id"]), unique(base["remaining_source_id"])
    assert len(excluded) == base["unconditional_excluded_count"] == audit["unconditional_excluded_count"] == 1716
    assert len(remaining) == base["remaining_count"] == audit["remaining_count"] == 2
    assert remaining == {38, 55}
    assert excluded.isdisjoint(remaining) and excluded | remaining == all_id
    methods = {name: unique(ids) for name, ids in base["method_source_id"].items()}
    assert set.union(*methods.values()) == excluded and sum(map(len, methods.values())) == len(excluded)
    for sid, row in rows.items():
        assert row["remain"] == (sid in remaining)
        assert set(row["exclusion_method"]) == {name for name, ids in methods.items() if sid in ids}
    simple = {sid for sid, row in rows.items() if row["simple_integer_classification"] == "has-simple-integer-root"}
    no_simple = {sid for sid, row in rows.items() if row["simple_integer_classification"] == "no-simple-integer-root"}
    high_only = unique(base["profile_high_degree_only_source_id"])
    assert len(simple) == 289 and len(no_simple) == 353 and not simple & no_simple
    assert remaining <= simple | no_simple
    assert len(remaining & simple) == base["remaining_simple_integer_count"] == 2
    assert len(remaining & no_simple) == base["remaining_no_simple_integer_count"] == 0
    assert len(high_only) == 258 and not high_only & remaining
    assert base["remaining_high_degree_only_count"] == 0 and base["remaining_no_simple_integer_with_simple_quadratic_count"] == 0
    assert base["ordinary_pending_count"] == 0 and base["deletion_complete"] is False
    assert base["new_evidence_pending_source_id"] == []
    r1 = base["r1_quadratic_cumulative_coverage"]
    assert r1 == audit["r1_quadratic_cumulative_coverage"]
    assert r1["completed_parent_count"] == r1["selected_parent_count"] == 28 and r1["pending_parent_count"] == 0
    flags(r1, ["assessment_complete", "independent_audit_complete"])
    assert r1["pending_source_id"] == []
    assert len(r1["norm_frame_excluded_source_id"]) == 19
    assert r1["norm_frame_retained_source_id"] == [23, 75, 79, 80, 102, 129, 217, 263, 1042]
    assert r1["completed_still_globally_remaining_source_id"] == []
    assert r1["norm_frame_retained_but_globally_excluded_source_id"] == [23, 75, 79, 80, 102, 129, 217, 263, 1042]
    assert base["fixed_new_evidence_file_sha256"] == audit["fixed_new_evidence_file_sha256"] == snapshot["final_evidence_sha256"]
    assert len(base["fixed_new_evidence_file_sha256"]) == 29
    assert base["inherited_conditional_geometry_input_sha256"] == audit["inherited_conditional_geometry_input_sha256"] and len(base["inherited_conditional_geometry_input_sha256"]) == 5
    return {"base": base, "audit": audit, "snapshot": snapshot, "old_file_sha256": old_files,
            "rows": rows, "coefficient": coefficients, "keys": keys, "all_id": all_id,
            "excluded": excluded, "remaining": remaining, "methods": methods,
            "simple": simple, "no_simple": no_simple, "high_only": high_only, "r1": r1}


def ordinary_identity(inputs, baseline, source_id, name, digest):
    row = baseline["rows"][source_id]
    assert name == row["ordinary_record_file"] and digest == row["ordinary_record_sha256"]
    assert Path(name).stem == baseline["keys"][source_id]
    inputs.check(name, digest)
    ordinary = inputs.json(name)
    assert ordinary["complete"] is True and ordinary["F_coefficient"] == baseline["coefficient"][source_id]
    return ordinary


def family(source_id, source_file, audit_file, coverage):
    return {"selected": {source_id}, "completed": {source_id}, "pending": set(), "excluded": {source_id}, "retained": set(),
            "metadata": {source_id: {"retained_union_deletion_index": []}}, "parent_source_file": {source_id: source_file},
            "coverage": {"source_file": source_file, "audit_file": audit_file,
                         "independent_audit_kind": "accepted complete hand proof and independent full hand audit; metadata binding only",
                         "selected_source_id": [source_id], "completed_source_id": [source_id], "pending_source_id": [],
                         "excluded_source_id": [source_id], "retained_source_id": [], "assessment_complete": True,
                         "independent_audit_complete": True, "completed_scope_assessment_complete": True,
                         "completed_scope_independent_audit_complete": True, "whole_parent_excluded": True,
                         "new_mathematical_program_executed": False, "numerical_audit_claimed_for_new_hand_proof": False, **coverage}}


def inherited55_scope(inputs, baseline):
    rank_file = "spectral_rank_one_general.json"
    names = [rank_file, "spectral_rank_one_general_audit.json", "spectral_rank_one.json", "spectral_rank_one_audit.json",
             "spectral_projection_support.json", "spectral_projection_support_audit.json"]
    general, general_audit, integer, integer_audit, support_file, support_audit_file = [inputs.json(name) for name in names]
    flags(general, ["assessment_complete"])
    flags(integer, ["assessment_complete"])
    for audit in (general_audit, integer_audit, support_audit_file):
        flags(audit, ["audit_complete"])
    flags(support_file, ["complete"])
    flags(support_audit_file, ["branch_source_coverage_and_ordinary_index_binding_checked"])
    assert support_audit_file["audit"] == "pass"
    parent, checked, support, support_audit = [by_id(data["candidate"])[55] for data in
        (general, general_audit, support_file, support_audit_file)]
    integer_rows = {row["integer_spectrum_id"]: row for row in integer["candidate"]}
    integer_audit_rows = {row["integer_spectrum_id"]: row for row in integer_audit["candidate"]}
    assert len(integer_rows) == len(integer["candidate"]) and len(integer_audit_rows) == len(integer_audit["candidate"])
    integer_parent, integer_checked = integer_rows[24], integer_audit_rows[24]
    assert integer_parent["general_source_id"] == integer_checked["general_source_id"] == 55
    ordinary = ordinary_identity(inputs, baseline, 55, parent["record_file"], parent["record_sha256"])
    assert parent["record_sha256"] == "04b04cfa810fc93af7b14d213e01babcf6f9411f36e167be079b2d06036c1a28"
    assert len(ordinary["deck"]) == ordinary["deck_size"] == parent["deletion_deck_size"] == checked["deletion_deck_size"] == integer_parent["deletion_deck_size"] == 381
    assert all(len(column) == 7 for column in ordinary["deck"])
    assert ordinary["target"] == [59, 59, -472, -226, 1004, 116, -432]
    assert ordinary["configuration"]["status"] == "rationally feasible"
    assert parent["simple_integer_eigenvalue"] == checked["simple_integer_eigenvalue"] == integer_parent["simple_eigenvalue"] == [14, 7, 15]
    assert parent["entire_spectrum_integral"] is checked["entire_spectrum_integral"] is True
    assert parent["minimal_polynomial_descending"] == [1, -64, 1615, -19510, 96559, 156284, -3404415, 9459450]
    assert integer_parent["spectrum"] == {"-5": 41, "7": 1, "9": 2, "11": 9, "13": 4, "14": 1, "15": 1}
    assert parent["excluded"] is checked["excluded"] is integer_parent["excluded"] is integer_checked["excluded"] is False
    assert parent["rationally_feasible_joint_class_index"] == integer_parent["rationally_feasible_joint_class_index"] == [0, 1, 2]
    assert parent["joint_class"] == integer_parent["joint_class"]
    assert len(parent["joint_class"]) == integer_parent["joint_class_count"] == checked["joint_branch_count"] == integer_checked["joint_branch_count"] == 20
    for field, value in (("zero_trace_omitted_cartesian_branch_count", 36), ("verified_farkas_count", 17),
                         ("verified_farkas_column_count", 78), ("verified_rational_witness_count", 3),
                         ("fractional_rational_witness_count", 3), ("arithmetic_class_rejection_count", 73), ("reconstructed_diagonal_count", 1143)):
        assert checked[field] == integer_checked[field] == value
    assert checked["record_file"] == parent["record_file"] and checked["record_sha256"] == parent["record_sha256"]
    assert len(parent["root"]) == len(integer_parent["root"]) == integer_checked["simple_root_count"] == 3
    for index, (root, integer_root) in enumerate(zip(parent["root"], integer_parent["root"])):
        assert selected_fields(root, integer_root) == integer_root
        assert root["eigenvalue"] == [14, 7, 15][index] and root["positive_rank_one_trace"] == [1995, 32256, 7680][index]
        assert len(root["diagonal"]) == len(root["squarefree_class"]) == 381
        assert root["projector_matrix_mod_two_is_J"] is (index == 0)
    allowed_by_joint = {0: [0, 6, 7, 22, 25, 34, 59, 68, 97, 102, 148, 216, 263, 294],
                        1: [0, 6, 7, 25, 34, 97, 171, 244, 263],
                        2: [0, 6, 7, 17, 25, 34, 42, 53, 69, 97, 113, 263, 322]}
    all_joint = []
    for index, joint in enumerate(parent["joint_class"]):
        allowed = joint["allowed_deletion_index"]
        assert unique(allowed) <= set(range(381))
        assert joint["configuration"]["status"] == ("rationally feasible" if index < 3 else "infeasible")
        if index < 3:
            assert allowed == allowed_by_joint[index] and joint["squarefree_class_by_simple_eigenvalue"] == [1, 1, index + 1]
        all_joint.append({"source_id": 55, "source_file": rank_file, "source_sha256": inputs.checked_sha256[rank_file],
                          "projection_joint_class_index": index,
                          "squarefree_class_by_simple_eigenvalue": joint["squarefree_class_by_simple_eigenvalue"],
                          "allowed_deletion_index": allowed,
                          "full_column_by_allowed_index": [ordinary["deck"][sid] for sid in allowed],
                          "full_target": ordinary["target"], "original_configuration": joint["configuration"]})
    assert support["complete"] is True and support["parent_excluded"] is support_audit["parent_excluded"] is False
    assert support["ordinary_record_file"] == parent["record_file"] and support["ordinary_record_sha256"] == parent["record_sha256"]
    assert support["deletion_deck_size"] == support_audit["ordinary_deletion_type_count"] == 381
    assert support["projection_branch_count"] == support_audit["projection_branch_count"] == 3
    assert len(support["case"]) == 4 and len(support["factor"]) == support_audit["factor_count"] == 6
    assert support_audit["audit"] == "pass" and support_audit["excluded_projection_branch_count"] == 1
    assert support["case"][0]["family"] == "ordinary" and support["case"][0]["allowed_deletion_index"] == list(range(381))
    assert support["case"][0]["excluded"] is False
    for index, case in enumerate(support["case"][1:]):
        assert case["family"] == "rank_one" and case["source_file"] == rank_file and case["joint_class_index"] == index
        assert case["allowed_deletion_index"] == allowed_by_joint[index]
        assert case["excluded"] is (index == 1)
    rejected = support["case"][2]
    assert rejected["factor_support"][0]["factor_index"] == 0 and rejected["factor_support"][0]["excluded"] is True
    assert rejected["factor_support"][0]["trace_support_interval"] == [15, 15]
    assert rejected["factor_support"][0]["remaining_integer_support"] == []
    assert support["factor"][0]["factor_x_descending"] == [1, -15]
    assert support["factor"][0]["original_moment_allowed_support"] == support["factor"][0]["psd_moment_allowed_support"] == list(range(16, 60))
    retained = [{"source_id": 55, "inherited_branch_index": position, "support_case_index": joint_index + 1, "family": "rank_one",
                 "source_file": rank_file, "source_sha256": inputs.checked_sha256[rank_file], "projection_joint_class_index": joint_index,
                 "squarefree_class_by_simple_eigenvalue": [1, 1, joint_index + 1], "allowed_deletion_index": allowed_by_joint[joint_index],
                 "configuration_status": "rationally feasible"} for position, joint_index in enumerate((0, 2))]
    return {"ordinary": ordinary, "general_rank_one_parent": parent, "general_rank_one_audit": checked,
            "integer_rank_one_parent": integer_parent, "integer_rank_one_audit": integer_checked,
            "projection_support_parent": support, "projection_support_audit": support_audit,
            "complete_original_joint_class": all_joint, "remaining_inherited_branch_identity": retained,
            "inherited_support_rejected_branch": {"source_id": 55, "support_case_index": 2, "family": "rank_one",
                "source_file": rank_file, "source_sha256": inputs.checked_sha256[rank_file], "projection_joint_class_index": 1,
                "allowed_deletion_index": allowed_by_joint[1], "excluded": True}}


def check55(inputs, baseline):
    assert ROOT_ACCEPTED_SOURCE_ID == [55] and HAND55_MANIFEST_SHA is not None
    inputs.check(MANIFEST55 + ".json", HAND55_MANIFEST_SHA)
    manifest = inputs.json(MANIFEST55 + ".json")
    assert manifest["format_version"] == 1 and manifest["source_id"] == 55
    assert manifest["scope"] == "Entire source55 parent: complete inherited branch coverage and accepted hand closure"
    assert manifest["packaging_only"] is True and manifest["mathematical_program_or_proof_replay_run"] is False
    assert manifest["integer_spectrum_id_in_accepted_hand_proof"] == 24
    assert manifest["producer_file"] == MANIFEST55 + ".py"
    inputs.check(manifest["producer_file"], manifest["producer_sha256"])
    expected_input = {BASE, BASE_INPUT, BASE_AUDIT, SOURCE, baseline["rows"][55]["ordinary_record_file"],
                      "spectral_rank_one_general.json", "spectral_rank_one_general_audit.json",
                      "spectral_projection_support.json", "spectral_projection_support_audit.json", HAND55 + ".md", HAND55 + "_audit.md"}
    assert set(manifest["input_file"]) == expected_input and len(expected_input) == 11
    for name, item in manifest["input_file"].items():
        inputs.check(name, item["sha256"])
        assert len(inputs.read(name)) == item["bytes"]
    assert manifest["cpu_limit_seconds_including_import_and_output"] == 1
    assert manifest["working_cpu_limit_seconds_including_import_and_output"] == 0.75
    assert manifest["spectrum_key"] == baseline["keys"][55]
    assert manifest["source_polynomial_record"] == inputs.json(SOURCE)["polynomial"][54]
    assert manifest["upstream_B28"] == selected_fields(baseline["base"], manifest["upstream_B28"])
    assert manifest["upstream_parent"] == selected_fields(baseline["rows"][55], manifest["upstream_parent"])
    scope = inherited55_scope(inputs, baseline)
    ordinary, parent, support = scope["ordinary"], scope["general_rank_one_parent"], scope["projection_support_parent"]
    assert manifest["complete_ordinary_deck"] == selected_fields(ordinary, manifest["complete_ordinary_deck"])
    assert manifest["complete_ordinary_deck"]["deck"] == ordinary["deck"]
    assert manifest["rank_one_parent"] == parent and manifest["rank_one_saved_audit"] == scope["general_rank_one_audit"]
    assert manifest["projection_support_saved_audit"] == scope["projection_support_audit"]
    copied_support = manifest["projection_support_parent"]
    assert {name: value for name, value in copied_support.items() if name != "factor_identity"} == {
        name: support[name] for name in copied_support if name != "factor_identity"}
    assert len(copied_support["factor_identity"]) == len(support["factor"]) == 6
    assert copied_support["factor_identity"] == [selected_fields(original, saved) for original, saved in zip(support["factor"], copied_support["factor_identity"])]
    assert manifest["omitted_cartesian_coverage"] == {
        "count": 36, "authority": "spectral_rank_one_general_audit.json",
        "scope": "Inherited audit count with the complete saved root and class-status data",
        "omitted_branches_reconstructed_by_this_script": False}
    # These constants are copied from the accepted full hand proof. No new
    # squares, roots, normalizations, projector entries or lattice tests run.
    normalization = {
        0: {"simple_vector_order": ["z", "b", "c"], "simple_eigenvalue_order": [14, 7, 15],
            "squared_norm": [1995, 504, 30], "raw_positive_diagonal_divisor_for_squared_coordinate": [1, 64, 256],
            "absolute_coordinate_rows_in_full_domain_order": [
                [5, 7, 9, 7, 3, 11, 3, 5, 15, 1, 9, 13, 15, 15],
                [2, 0, 2, 0, 4, 4, 4, 2, 6, 6, 2, 6, 8, 6],
                [0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 0, 1]],
            "all_z_coordinates_odd": True, "all_b_coordinates_even": True},
        2: {"simple_vector_order": ["z", "b", "c"], "simple_eigenvalue_order": [14, 7, 15],
            "squared_norm": [1995, 504, 40], "raw_positive_diagonal_divisor_for_squared_coordinate": [1, 64, 192],
            "absolute_coordinate_rows_in_full_domain_order": [
                [5, 7, 9, 1, 3, 11, 5, 3, 11, 15, 9, 15, 1],
                [2, 0, 2, 1, 4, 4, 5, 3, 3, 6, 5, 8, 6],
                [0, 0, 0, 1, 0, 0, 1, 1, 1, 0, 1, 0, 2]],
            "G_diagonal_in_full_domain_order": [0, 18, 12, 12, 18, 12, 0, 18, 12, 0, 12, 0, 12],
            "all_z_coordinates_odd": True}}
    assert len(manifest["full_retained_branch"]) == 2
    for saved, identity in zip(manifest["full_retained_branch"], scope["remaining_inherited_branch_identity"]):
        joint_index, allowed = identity["projection_joint_class_index"], identity["allowed_deletion_index"]
        expected = {"joint_class_index": joint_index, "original_support_case_index": identity["support_case_index"],
                    "squareclass_in_simple_root_order": identity["squarefree_class_by_simple_eigenvalue"], "allowed_deletion_index": allowed,
                    "ordinary_columns_in_allowed_order": [ordinary["deck"][sid] for sid in allowed], "complete_ordinary_target": ordinary["target"],
                    "simple_raw_diagonal_rows": [{"eigenvalue": root["eigenvalue"], "positive_rank_one_trace": root["positive_rank_one_trace"],
                                                  "diagonal_in_allowed_order": [root["diagonal"][sid] for sid in allowed],
                                                  "squareclass_in_allowed_order": [root["squarefree_class"][sid] for sid in allowed]}
                                                 for root in parent["root"]],
                    "normalization_transcribed_from_accepted_hand_proof": normalization[joint_index]}
        assert saved == expected
    proof = manifest["accepted_hand_proof"]
    assert proof == {"main_file": HAND55 + ".md", "full_independent_audit_file": HAND55 + "_audit.md",
                     "conclusion": "source_55_entire_parent_excluded", "newly_excluded_joint_class_index": [0, 2],
                     "previous_support_excluded_joint_class_index": [1],
                     "branch_0_obstruction": "Odd nonzero u in 7Z^59 has norm at least 49*59, but norm is 49*51",
                     "branch_2_necessary_count_pairs": [[2, 22], [8, 18], [14, 14], [20, 10]],
                     "branch_2_obstruction": "Lattice requires N18>=10; full ordinary and norm equations give N18<=6",
                     "count_witness_support_pruning_used": False, "old_high_coordinate_or_type322_capacity_used": False,
                     "mathematical_verification_performed_by_this_script": False}
    return family(55, HAND55 + ".md", HAND55 + "_audit.md",
                  {"completion_kind": "both complete retained integer rank-one branches excluded by an integral rank-two projector, global congruence and exhaustive lattice hand argument",
                   "integer_spectrum_id": 24, "complete_ordinary_deck_size": 381,
                   "complete_count_row_count": 7, "remaining_full_count_column_count": [14, 13],
                   "complete_original_joint_class": scope["complete_original_joint_class"],
                   "remaining_inherited_branch_identity": scope["remaining_inherited_branch_identity"],
                   "inherited_support_rejected_branch": scope["inherited_support_rejected_branch"],
                   "original_joint_class_count": 20, "inherited_farkas_excluded_joint_class_count": 17,
                   "original_rationally_feasible_joint_class_count": 3, "zero_trace_omitted_cartesian_branch_count": 36,
                   "arithmetic_class_rejection_count": 73,
                   "general_rank_one_saved_audit": scope["general_rank_one_audit"], "integer_rank_one_saved_audit": scope["integer_rank_one_audit"],
                   "projection_support_saved_audit": scope["projection_support_audit"],
                   "full_retained_branch": manifest["full_retained_branch"], "accepted_hand_proof": proof,
                   "omitted_cartesian_coverage": manifest["omitted_cartesian_coverage"],
                   "all_raw_joint_configurations_and_complete_root_arrays_bound": True,
                   "old_partial_hand_proof_status_preserved": True,
                   "proof_artifact_sha256": {name: manifest["input_file"][name]["sha256"] for name in (HAND55 + ".md", HAND55 + "_audit.md")},
                   "hand_certificate_copied_without_mathematical_recomputation": {
                       "integral_projector_scales_G_M_N": [210, 96, 54], "mod_five_projector_identity": "G=2zz^T modulo5",
                       "mod_seven_simple_vector_identity": "bb^T=zz^T modulo7", "one_common_vector_u_norm_squared": 2499,
                       "branch0_odd_coordinate_count": 59, "branch0_norm_lower_bound": 2891,
                       "branch2_norm18_count_lower_bound": 10, "branch2_norm18_count_upper_bound": 6,
                       "branch2_full_count_identity": "N18/2+n25+n113+n97=3"}})


def check_complete_groups(inputs, final_evidence):
    assert ROOT_ACCEPTED_SOURCE_ID == EXPECTED_SOURCE_ID
    assert FINAL_SINGLETON_GROUPS["source55"] and EXPECTED_NEW_EVIDENCE_FILE_COUNT is not None
    assert set(final_evidence) == set(FINAL_SINGLETON_GROUPS["source55"])
    assert len(final_evidence) == EXPECTED_NEW_EVIDENCE_FILE_COUNT
    inputs.check_map(final_evidence)
    assert HAND55_MANIFEST_SHA is not None and final_evidence[MANIFEST55 + ".json"] == HAND55_MANIFEST_SHA
    manifest = inputs.json(MANIFEST55 + ".json")
    assert final_evidence[MANIFEST55 + ".py"] == manifest["producer_sha256"]
    assert manifest["producer_file"] == MANIFEST55 + ".py"
    for name in (HAND55 + ".md", HAND55 + "_audit.md"):
        assert final_evidence[name] == manifest["input_file"][name]["sha256"]
        assert len(inputs.read(name)) == manifest["input_file"][name]["bytes"]
    return FINAL_SINGLETON_GROUPS


def combine(baseline, families):
    raw = {name: value["excluded"] for name, value in families.items()}
    assert list(families) == METHOD and list(raw.values()) == EXPECTED_CUT
    raw_union = set.union(*raw.values())
    assert raw_union == set(ROOT_ACCEPTED_SOURCE_ID) and len(raw_union) == sum(map(len, raw.values())) == len(EXPECTED_SOURCE_ID)
    assert raw_union <= baseline["remaining"]
    selected = set.union(*(value["selected"] for value in families.values()))
    completed = set.union(*(value["completed"] for value in families.values()))
    pending = set.union(*(value["pending"] for value in families.values()))
    assert selected == completed == raw_union and pending == set()
    assigned, remaining = baseline["excluded"] | raw_union, baseline["remaining"] - raw_union
    assert len(assigned) == 1716 + len(EXPECTED_SOURCE_ID)
    assert remaining == set(EXPECTED_REMAINING_SOURCE_ID)
    assert remaining & baseline["simple"] == set(EXPECTED_SIMPLE_REMAINING_SOURCE_ID)
    assert remaining & baseline["no_simple"] == set(EXPECTED_NO_SIMPLE_REMAINING_SOURCE_ID)
    assert baseline["no_simple"] <= assigned
    assert not remaining & baseline["high_only"]
    methods = {name: set(ids) for name, ids in baseline["methods"].items()}
    assert not set(METHOD) & set(methods)
    methods.update(raw)
    assert set.union(*methods.values()) == assigned and sum(map(len, methods.values())) == len(assigned)
    cumulative = dict(baseline["r1"])
    domain = set(cumulative["selected_source_id"])
    stage_retained = set(cumulative["norm_frame_retained_source_id"])
    assert len(domain) == 28 and len(stage_retained) == 9
    cumulative["completed_still_globally_remaining_source_id"] = sorted(domain & remaining)
    cumulative["norm_frame_retained_but_globally_excluded_source_id"] = sorted(stage_retained - remaining)
    assert cumulative["completed_still_globally_remaining_source_id"] == []
    assert cumulative["norm_frame_retained_but_globally_excluded_source_id"] == [23, 75, 79, 80, 102, 129, 217, 263, 1042]
    candidate = []
    for sid in sorted(baseline["all_id"]):
        row = dict(baseline["rows"][sid])
        row["previous_summary_file"] = BASE
        row["previous_summary_status"] = row["status"]
        row["previous_new_parent_exclusion_evidence"] = row.get("new_parent_exclusion_evidence", [])
        row["previous_r1_quadratic_latest_classification_status"] = row["r1_quadratic_latest_classification_status"]
        row["previous_r1_quadratic_latest_classification_complete"] = row["r1_quadratic_latest_classification_complete"]
        row["exclusion_method"] = [name for name, ids in methods.items() if sid in ids]
        row["new_parent_exclusion_evidence"] = [name for name in METHOD if sid in raw[name]]
        row["new_evidence_repeats_baseline_exclusion"] = False
        row["status"] = "excluded" if sid in assigned else "ordinary-feasible"
        row["remain"] = sid in remaining
        for name, value in families.items():
            done = sid in value["completed"]
            row[name + "_status"] = "excluded" if done else "outside-selected-scope"
            row[name + "_parent_complete"] = done
            row[name + "_parent_independently_audited"] = done
            row[name + "_pending"] = False
            if done:
                row[name + "_source_file"] = value["parent_source_file"][sid]
                row[name + "_retained_union_deletion_index"] = []
        candidate.append(row)
    new_count = len(raw_union)
    return {"format_version": 1, "frozen_batch": "B29", "summary_complete": True,
            "source_file": SOURCE, "source_sha256": SOURCE_SHA, "source_count": 1718, "source_enumeration_complete": True,
            "baseline_summary_file": BASE, "baseline_summary_sha256": BASE_FILES[BASE],
            "baseline_audit_file": BASE_AUDIT, "baseline_audit_sha256": BASE_FILES[BASE_AUDIT],
            "previous_ninety_summary_files_unchanged": True, "baseline_excluded_count": 1716, "baseline_remaining_count": 2,
            "new_method_priority_order": METHOD, "new_excluded_source_id": sorted(raw_union), "new_excluded_count": new_count,
            "raw_new_evidence_source_id": {name: sorted(ids) for name, ids in raw.items()}, "new_method_source_id": {name: sorted(ids) for name, ids in raw.items()},
            "new_evidence_raw_exclusion_count": new_count, "new_evidence_union_count": new_count, "new_evidence_duplicate_count": 0,
            "new_evidence_overlap_source_id": {}, "new_evidence_already_excluded_source_id": [], "new_evidence_already_excluded_count": 0,
            "selected_evidence_already_excluded_source_id": [], "selected_evidence_already_excluded_count": 0,
            "new_evidence_selected_source_id": sorted(selected), "new_evidence_selected_parent_count": new_count,
            "new_evidence_completed_source_id": sorted(completed), "new_evidence_completed_parent_count": new_count,
            "new_evidence_pending_source_id": [], "new_evidence_pending_parent_count": 0, "all_selected_new_evidence_parents_examined": True,
            "new_hand_proof_source_id": EXPECTED_SOURCE_ID, "new_numerical_mathematical_certificate_count": 0,
            "deduplication_rule": "Each accepted complete hand proof excludes one distinct final-B28 survivor; every complete inherited domain and accepted full hand audit is bound",
            "exclusion_method_count": {name: len(ids) for name, ids in methods.items()}, "method_source_id": {name: sorted(ids) for name, ids in methods.items()},
            "unconditional_excluded_count": len(assigned), "remaining_count": len(remaining), "remaining_ordinary_feasible_count": len(remaining),
            "ordinary_pending_count": 0, "ordinary_completed_count": 1214, "ordinary_excluded_count": 572,
            "ordinary_rationally_feasible_count": 642, "deletion_complete": False, "admissible_deletion_complete": True,
            "simple_integer_classification_domain_count": 642, "simple_integer_spectrum_count": 289, "no_simple_integer_spectrum_count": 353,
            "remaining_simple_integer_count": len(remaining & baseline["simple"]), "remaining_no_simple_integer_count": len(remaining & baseline["no_simple"]),
            "remaining_simple_integer_source_id": sorted(remaining & baseline["simple"]), "remaining_no_simple_integer_source_id": sorted(remaining & baseline["no_simple"]),
            "all_no_simple_integer_classification_spectra_excluded": True,
            "profile_high_degree_only_source_id": sorted(baseline["high_only"]), "remaining_high_degree_only_count": 0,
            "remaining_high_degree_only_source_id": [], "remaining_no_simple_integer_with_simple_quadratic_count": len(remaining & baseline["no_simple"]),
            "previous_r1_quadratic_cumulative_coverage": baseline["r1"], "r1_quadratic_cumulative_coverage": cumulative,
            "r1_quadratic_stage_classification_unchanged": True,
            "inherited_simple_integer_classification_recomputed": False, "conditional_geometric_cases_counted_as_new_spectra": False,
            "lp_or_old_mathematical_verification_rerun": False, "compressed_profile_decompressed_by_summary": False, "matrix_existence_status": "unsolved",
            "status_count": dict(sorted(Counter(row["status"] for row in candidate).items())),
            "excluded_source_id": sorted(assigned), "remaining_source_id": sorted(remaining), "candidate": candidate}


def assess(inputs, final_evidence):
    assert ROOT_ACCEPTED_SOURCE_ID == EXPECTED_SOURCE_ID
    baseline = load_baseline(inputs)
    groups = check_complete_groups(inputs, final_evidence)
    families = {METHOD[0]: check55(inputs, baseline)}
    result = combine(baseline, families)
    result.update({"scope": "B29 complete-parent union of the accepted final integer rank-two projector hand exclusion; source38 matrix existence remains unresolved",
                   "root_accepted_source_id": ROOT_ACCEPTED_SOURCE_ID,
                   "fixed_new_evidence_file_sha256": dict(sorted(final_evidence.items())), "complete_evidence_group_file": groups,
                   "family_coverage": {name: value["coverage"] for name, value in families.items()},
                   "whole_parent_completion_gate": "Every counted parent has complete inherited alternative coverage and a frozen accepted full hand audit; no new numerical mathematical proof is claimed",
                   "classification_completion_rule": "All 28 R1 quadratic parents retain their frozen rational norm-frame classification and remain globally excluded after the B28 downstream hand geometry",
                   "inherited_conditional_geometry_input_sha256": baseline["base"]["inherited_conditional_geometry_input_sha256"],
                   "new_conditional_geometry_case_counted_as_global_spectrum_exclusion": False,
                   "excluded_from_union_scope": ["new partial investigations of source38", "conditional local graph exclusions without complete global parent coverage"],
                   "limitation": "Remaining rational counts and projected frames do not construct Seidel matrices; a complete frozen metadata union does not mean the exploration is complete."})
    return result, baseline["snapshot"]


def markdown(result):
    methods = "\n".join(f"| `{name}` | {count} |" for name, count in result["exclusion_method_count"].items())
    groups = "\n".join(f"| `{name}` | {len(files)} |" for name, files in result["complete_evidence_group_file"].items())
    return f"""# 最后整数谱的冻结证据联合

## 结果

本记录固定 **B29** 的完整 1718 个 general source，继承最终 B28 的 1716 项排除。新增完整父谱排除 **source 55**，累计排除 **1717** 谱，仅剩 **source 38**。剩余谱含简单整数根；矩阵存在性仍未解决。

完整逐谱系数键、继承状态和新证据归属见 [{PREFIX}.json]({PREFIX}.json)。此处 source 55 是完整 general 枚举编号，对应整数子枚举 ID 24，二者不能直接互换。

| 排除方法 | 唯一归属谱数 |
| --- | ---: |
{methods}

## 完整父谱证明

[整数秩二投影证明](spectral_integer_source55_rank_two_projection.md) 与[独立全文手审](spectral_integer_source55_rank_two_projection_audit.md) 排除 source 55 的全部继承情形。新数学全部由手工证明及独立全文手审完成；联合程序只绑定固定字节、完整类型域、继承分支和已经接受的结论。

原始 ordinary record 的完整域有 **381** 型，七行目标为 `(59,59,−472,−226,1004,116,−432)`。旧 general 与整数秩一记录分别保留完整二十个联合类，其中十七类有旧 Farkas 排除、三类旧有理可行；两个独立旧审计还核实三十六个零迹省略备选和七十三个算术类排除。

支撑筛选保留完整四种原始情形：ordinary case 0，以及秩一 joint 0、1、2 对应的 support case 1、2、3。旧 joint 1 已因 15 特征向量支撑固定为十五而低于必要最小十六被排除。新的数学覆盖另外两个完整域：

- joint 0：`[0,6,7,22,25,34,59,68,97,102,148,216,263,294]`，完整十四型；
- joint 2：`[0,6,7,17,25,34,42,53,69,97,113,263,322]`，完整十三型。

这两个域始终保留全部列，任何旧有理见证的零坐标都没有被用来删型。新证明对同一个实际矩阵使用共同简单特征向量 `z,b,c`，根次序为 `(14,7,15)`，并固定 `z>0`。

手证首先证明 `G=210P9`、`M=96P11`、`N=54P13` 全部为整数矩阵。谱分解给出模五恒等式 `G≡2zzᵀ`，另一个整数多项式矩阵给出模七恒等式 `bbᵀ≡zzᵀ`。因此存在一个全局符号使 `u=z±b` 的全部坐标均被七整除，且 `∥u∥²=2499=49·51`。

在完整 joint 0 上，z 的每个坐标都为奇数而 b 的每个坐标都为偶数。因此 u 的五十九个坐标都是非零的七倍数，平方范数至少 `49·59`，与 `49·51` 矛盾。此论证无需假定某个特别类型实际出现。

在完整 joint 2 上，G 的非零对角值只有十二和十八。共同整数秩二格、模五配对和紧框架恒等式，穷尽给出必要计数对

`(N12,N18)∈[(2,22),(8,18),(14,14),(20,10)]`。

因此 `N18≥10`。回到同一个实际共同特征向量，模七恒等式固定全部十三型的可用符号；它的范数、完整 c 范数和完整七行 ordinary 方程进一步给出

`N18/2+n25+n113+n97=3`。

所有计数非负，故 `N18≤6`，矛盾。这排除 joint 2，与 joint 0 和旧支撑排除一起覆盖整个父谱。证明不依赖先前高坐标容量、类型 322 容量或某个保存的可行点。

## 历史分类与冻结范围

R1 二次域阶段的 **28 个完整父谱、十九个阶段排除、九个有理阶段保留** 均不改变。九个阶段保留仍为 `[23,75,79,80,102,129,217,263,1042]`，且在 B28 时就已全部全局排除。本批只增加 source 55 的独立完整手证，保留每个旧候选的完整分类字段。

历史 ordinary 可行分类域中的 **353 个无简单整数根谱** 均已全局排除；剩余 source 38 是含简单整数根的谱。source 38 的部分分支证明不计入本次整谱排除。

| 整谱证据组 | 文件数 |
| --- | ---: |
{groups}

输入快照继承 B28 的全部 **2530** 项输入、两份嵌入普通记录和 **90** 份历史 summary，共绑定 **{result['checked_input_file_count']}** 项输入。完整输入清单见 [{PREFIX}_input.json]({PREFIX}_input.json)。压缩分类记录只核对原始字节哈希，不解压；旧数学程序及旧独审均未重放。B27 的五份 C8 条件几何文件按既有输入继续继承，不增加本批整谱排除。

主生成和独立元数据审计的执行预算及实测计时在最终执行后另行冻结。本记录的新排除依赖已接受的完整手证及独立手审，元数据审计不被标记为新数学数值证明。`admissible_deletion_complete=true`、`deletion_complete=false` 的既有含义不变。

**完整证据联合已经完成；source 38 的矩阵实现问题仍未解决。**
"""


def expire(signum, frame):
    raise TimeoutError("Bounded B29 metadata union exceeded its approved working CPU deadline")


def main():
    assert FINAL_READINESS_ACCEPTED, "Static preparation only: no B29 summary execution GO has been received"
    assert WORKING_CPU_LIMIT is not None and HARD_CPU_LIMIT is not None and 0 < WORKING_CPU_LIMIT <= HARD_CPU_LIMIT
    resource.setrlimit(resource.RLIMIT_CPU, (HARD_CPU_LIMIT, HARD_CPU_LIMIT))
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, WORKING_CPU_LIMIT - time.process_time()))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-input", action="store_true")
    parser.add_argument("--evidence-sha256-file", type=Path)
    args = parser.parse_args()
    snapshot_path = WORK / (PREFIX + "_input.json")
    json_path, markdown_path = [WORK / (PREFIX + suffix) for suffix in (".json", ".md")]
    if args.freeze_input:
        assert not any(path.exists() for path in (snapshot_path, json_path, markdown_path)), "Refusing to overwrite frozen B29 artifacts"
        assert args.evidence_sha256_file is not None
        final_evidence = json.loads(args.evidence_sha256_file.read_bytes())
        inputs = FrozenInput()
    else:
        assert args.evidence_sha256_file is None
        inputs = FrozenInput(json.loads(snapshot_path.read_bytes()))
        final_evidence = inputs.snapshot["final_evidence_sha256"]
    result, previous_snapshot = assess(inputs, final_evidence)
    snapshot = {"format_version": 1, "frozen_batch": "B29", "scope": result["scope"],
                "baseline_summary_sha256": BASE_FILES[BASE], "baseline_audit_sha256": BASE_FILES[BASE_AUDIT],
                "final_evidence_sha256": dict(sorted(final_evidence.items())), "new_method_priority_order": METHOD,
                "root_accepted_source_id": ROOT_ACCEPTED_SOURCE_ID, "complete_evidence_group_file": result["complete_evidence_group_file"],
                "embedded_utf8_file": previous_snapshot["embedded_utf8_file"], "input_sha256": dict(sorted(inputs.checked_sha256.items())),
                "external_file": sorted(set(inputs.checked_sha256) - set(previous_snapshot["embedded_utf8_file"])),
                "replay_rule": "Frozen embedded ordinary bytes take precedence; external bytes retain original hashes; compressed profile parts are only hash-bound; default replay compares frozen outputs without writing"}
    snapshot_body = json.dumps(snapshot, indent=2) + "\n"
    if not args.freeze_input:
        assert snapshot == inputs.snapshot
    result.update({"input_snapshot_file": snapshot_path.name, "input_snapshot_sha256": sha(snapshot_body.encode()),
                   "summary_script_sha256": sha(Path(__file__).read_bytes()), "input_sha256": dict(sorted(inputs.checked_sha256.items())),
                   "checked_input_file_count": len(inputs.checked_sha256)})
    json_body, markdown_body = json.dumps(result, indent=2) + "\n", markdown(result)
    if args.freeze_input:
        snapshot_path.write_text(snapshot_body)
        json_path.write_text(json_body)
        markdown_path.write_text(markdown_body)
    else:
        assert snapshot_path.read_text() == snapshot_body
        assert json_path.read_text() == json_body
        assert markdown_path.read_text() == markdown_body
    print(json.dumps({"summary_complete": True, "new_excluded_source_id": result["new_excluded_source_id"],
                      "new_excluded_count": result["new_excluded_count"], "unconditional_excluded_count": result["unconditional_excluded_count"],
                      "remaining_count": result["remaining_count"], "remaining_source_id": result["remaining_source_id"],
                      "remaining_simple_integer_count": result["remaining_simple_integer_count"],
                      "remaining_no_simple_integer_count": result["remaining_no_simple_integer_count"],
                      "r1_quadratic_completed_parent_count": 28, "r1_quadratic_pending_parent_count": 0,
                      "checked_input_file_count": result["checked_input_file_count"],
                      "cpu_seconds_including_import_and_json_markdown_output": time.process_time()}, indent=2), flush=True)
    assert time.process_time() < HARD_CPU_LIMIT


if __name__ == "__main__":
    main()
