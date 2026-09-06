"""Prepare the B30 frozen metadata union; no execution before final root GO.

The complete B29 snapshot and all ninety-six historical summary files remain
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
PREFIX = "spectral_exclusion_summary_complete"
BASE_PREFIX = "spectral_exclusion_summary_final_integer"
BASE, BASE_INPUT, BASE_AUDIT = [BASE_PREFIX + suffix for suffix in (".json", "_input.json", "_audit.json")]
BASE_FILES = {
    'spectral_exclusion_summary_final_integer.py': '8dadb7cedda23356e1f1f0cdd45e81f661cfceb3c799e2f36bdb8a2a7aa0efb4',
    'spectral_exclusion_summary_final_integer.json': 'e8624718aa280f931fe20691d4a40d624639d802d3bba529cd4a1a5f4bd4b741',
    'spectral_exclusion_summary_final_integer_input.json': '478f5d908963ca7967aab4de77dad7d77293d6e23025b370061b24c87b2b3666',
    'spectral_exclusion_summary_final_integer.md': 'f55b3865cb7968d02ea1fc37bedced566fd67faad4f3cb63f1ae908253a8e09c',
    'spectral_exclusion_summary_final_integer_audit.py': 'e8da13b4224ced8af6eb7a192d68c167e3bf6ec2f9f6eb25c3be0bce0a445f89',
    'spectral_exclusion_summary_final_integer_audit.json': 'f85cbdbcc9e7f18b136d917d7af6d1ed4d90bccb63f7fe613442aca3fc698d9f',
}

SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
HAND38 = "spectral_integer_source38"
MANIFEST38 = "spectral_integer_source38_closure_manifest"
PROOF_FILES = [HAND38 + suffix for suffix in (
    "_branch0_hand.md", "_branch0_hand_audit.md", "_hand.md", "_hand_audit.md",
    "_f2_hand.md", "_f2_hand_audit.md", "_f0_root_closure.md",
    "_f0_root_closure_audit.md", "_f0_root_closure_independent_audit.md")]
METHOD = ["integer_root_lattice_source38"]
EXPECTED_SOURCE_ID = [38]
EXPECTED_CUT = [{38}]
ROOT_ACCEPTED_SOURCE_ID = [38]
EXPECTED_REMAINING_SOURCE_ID = []
EXPECTED_SIMPLE_REMAINING_SOURCE_ID = []
EXPECTED_NO_SIMPLE_REMAINING_SOURCE_ID = []
FINAL_READINESS_ACCEPTED = True
WORKING_CPU_LIMIT = 2.5
HARD_CPU_LIMIT = 3
UPPER_BOUND_NAVIGATION = "../output/upper-bound.md"
UPPER_BOUND_NAVIGATION_SHA = "277f611f4195cbc7621257657c830ae647c453489d52123e427b655d079d5881"
HAND38_MANIFEST_SHA = "09a039673fb1f9fa723fee28a711c68e1b269f708eeae48350cd0cc3d70c816d"
FINAL_SINGLETON_GROUPS = {"source38": PROOF_FILES + [MANIFEST38 + ".py", MANIFEST38 + ".json"]}
EXPECTED_NEW_EVIDENCE_FILE_COUNT = 11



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
                  "hand_only_and_scalar_independent_audit_kinds_distinguished", "r1_quadratic_stage_classification_unchanged",
                  "all_source55_original_rank_one_and_support_alternatives_verified", "all_new_exclusions_are_accepted_complete_hand_proofs",
                  "source38_partial_exclusions_not_counted_as_whole_parent"])
    old_files = dict(audit["previous_ninety_file_sha256"])
    assert len(old_files) == 90 and not set(old_files) & set(BASE_FILES)
    old_files.update(BASE_FILES)
    assert len(old_files) == 96
    assert audit["artifact_sha256"] == {name: digest for name, digest in BASE_FILES.items() if name not in (BASE_AUDIT, BASE_PREFIX + "_audit.py")}
    assert audit["audit_script_sha256"] == BASE_FILES[BASE_PREFIX + "_audit.py"]
    inputs.check_map(old_files)
    assert base["input_sha256"] == snapshot["input_sha256"] == audit["input_sha256"]
    assert len(snapshot["input_sha256"]) == base["checked_input_file_count"] == audit["checked_input_file_count"] == 2540
    assert len(snapshot["embedded_utf8_file"]) == 2
    for name, entry in snapshot["embedded_utf8_file"].items():
        assert sha(entry["content"].encode()) == entry["sha256"] == snapshot["input_sha256"][name]
        inputs.check(name, entry["sha256"])
    inputs.check_map(snapshot["input_sha256"])
    assert set(snapshot["external_file"]) == set(snapshot["input_sha256"]) - set(snapshot["embedded_utf8_file"])
    flags(base, ["summary_complete", "source_enumeration_complete", "admissible_deletion_complete"])
    assert base["frozen_batch"] == audit["frozen_batch"] == "B29"
    assert base["new_excluded_source_id"] == audit["new_excluded_source_id"] == [55]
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
    assert len(excluded) == base["unconditional_excluded_count"] == audit["unconditional_excluded_count"] == 1717
    assert len(remaining) == base["remaining_count"] == audit["remaining_count"] == 1
    assert remaining == {38}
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
    assert len(remaining & simple) == base["remaining_simple_integer_count"] == 1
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
    assert len(base["fixed_new_evidence_file_sha256"]) == 4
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


def inherited38_scope(inputs, baseline):
    rank_file = "spectral_rank_one_general.json"
    names = [rank_file, "spectral_rank_one_general_audit.json", "spectral_rank_one.json", "spectral_rank_one_audit.json",
             "spectral_projection_support.json", "spectral_projection_support_audit.json"]
    general, general_audit, integer, integer_audit, support_file, support_audit_file = [inputs.json(name) for name in names]
    for saved in (general, integer):
        flags(saved, ["assessment_complete"])
    for saved in (general_audit, integer_audit, support_audit_file):
        flags(saved, ["audit_complete"])
    flags(support_file, ["complete"])
    flags(support_audit_file, ["branch_source_coverage_and_ordinary_index_binding_checked"])
    assert support_audit_file["audit"] == "pass"
    parent, checked, support, support_audit = [by_id(data["candidate"])[38] for data in
        (general, general_audit, support_file, support_audit_file)]
    integer_rows = {row["integer_spectrum_id"]: row for row in integer["candidate"]}
    integer_audit_rows = {row["integer_spectrum_id"]: row for row in integer_audit["candidate"]}
    assert len(integer_rows) == len(integer["candidate"]) and len(integer_audit_rows) == len(integer_audit["candidate"])
    integer_parent, integer_checked = integer_rows[14], integer_audit_rows[14]
    assert integer_parent["general_source_id"] == integer_checked["general_source_id"] == 38
    ordinary = ordinary_identity(inputs, baseline, 38, parent["record_file"], parent["record_sha256"])
    assert parent["record_sha256"] == "ca1e87e594f51d044fc02cb7150a4e8c991a753ed266b80292a31fee6ae86bb6"
    assert len(ordinary["deck"]) == ordinary["deck_size"] == parent["deletion_deck_size"] == checked["deletion_deck_size"] == integer_parent["deletion_deck_size"] == 186
    assert all(len(column) == 7 for column in ordinary["deck"])
    assert ordinary["target"] == [59, 177, -177, -729, -216, 288, 112]
    assert ordinary["configuration"]["status"] == "rationally feasible"
    assert parent["simple_integer_eigenvalue"] == checked["simple_integer_eigenvalue"] == integer_parent["simple_eigenvalue"] == [10, 7, 15]
    assert parent["entire_spectrum_integral"] is checked["entire_spectrum_integral"] is True
    assert parent["minimal_polynomial_descending"] == [1, -60, 1415, -15850, 69759, 167320, -2624775, 6756750]
    assert integer_parent["spectrum"] == {"-5": 41, "7": 1, "9": 2, "10": 1, "11": 7, "13": 6, "15": 1}
    assert parent["excluded"] is checked["excluded"] is integer_parent["excluded"] is integer_checked["excluded"] is False
    assert parent["rationally_feasible_joint_class_index"] == integer_parent["rationally_feasible_joint_class_index"] == [0, 7]
    assert parent["joint_class"] == integer_parent["joint_class"]
    assert len(parent["joint_class"]) == integer_parent["joint_class_count"] == checked["joint_branch_count"] == integer_checked["joint_branch_count"] == 11
    for field, value in (("zero_trace_omitted_cartesian_branch_count", 21), ("verified_farkas_count", 9),
                         ("verified_farkas_column_count", 37), ("verified_rational_witness_count", 2),
                         ("fractional_rational_witness_count", 0), ("arithmetic_class_rejection_count", 62), ("reconstructed_diagonal_count", 558)):
        assert checked[field] == integer_checked[field] == value
    assert checked["record_file"] == parent["record_file"] and checked["record_sha256"] == parent["record_sha256"]
    assert len(parent["root"]) == len(integer_parent["root"]) == integer_checked["simple_root_count"] == 3
    for position, (root, integer_root) in enumerate(zip(parent["root"], integer_parent["root"])):
        assert selected_fields(root, integer_root) == integer_root
        assert root["eigenvalue"] == [10, 7, 15][position] and root["positive_rank_one_trace"] == [675, 13824, 38400][position]
        assert len(root["diagonal"]) == len(root["squarefree_class"]) == 186
        assert root["projector_matrix_mod_two_is_J"] is (position == 0)
    allowed_by_joint = [
        [0, 3, 14, 25, 28, 41, 42, 74, 87, 98, 105, 154, 169], [0, 42, 55], [0, 8, 33, 42, 61, 91],
        [0, 42, 77, 133], [0, 7, 42, 152], [3, 28, 41, 154], [8, 61, 141],
        [3, 5, 28, 41, 43, 101, 154], [8, 54, 61], [3, 28, 41, 154, 175], [8, 15, 61, 128, 147]]
    squareclasses = [[1, 1, 1], [1, 1, 5], [1, 1, 6], [1, 1, 10], [1, 1, 15], [1, 2, 1],
                     [1, 2, 6], [1, 3, 1], [1, 3, 6], [1, 6, 1], [1, 6, 6]]
    all_joint = []
    for index, joint in enumerate(parent["joint_class"]):
        allowed = joint["allowed_deletion_index"]
        assert allowed == allowed_by_joint[index] and unique(allowed) <= set(range(186))
        assert joint["squarefree_class_by_simple_eigenvalue"] == squareclasses[index]
        assert joint["configuration"]["status"] == ("rationally feasible" if index in (0, 7) else "infeasible")
        all_joint.append({"source_id": 38, "source_file": rank_file, "source_sha256": inputs.checked_sha256[rank_file],
                          "projection_joint_class_index": index,
                          "squarefree_class_by_simple_eigenvalue": joint["squarefree_class_by_simple_eigenvalue"],
                          "allowed_deletion_index": allowed,
                          "full_column_by_allowed_index": [ordinary["deck"][sid] for sid in allowed],
                          "full_target": ordinary["target"], "original_configuration": joint["configuration"]})
    assert support["complete"] is True and support["parent_excluded"] is support_audit["parent_excluded"] is False
    assert support["ordinary_record_file"] == parent["record_file"] and support["ordinary_record_sha256"] == parent["record_sha256"]
    assert support["deletion_deck_size"] == support_audit["ordinary_deletion_type_count"] == 186
    assert support["projection_branch_count"] == support_audit["projection_branch_count"] == 2
    assert len(support["case"]) == 3 and len(support["factor"]) == support_audit["factor_count"] == 6
    assert support_audit["audit"] == "pass" and support_audit["excluded_projection_branch_count"] == 0
    assert support["case"][0]["family"] == "ordinary" and support["case"][0]["allowed_deletion_index"] == list(range(186))
    assert support["case"][0]["excluded"] is False
    for position, joint_index in enumerate((0, 7), 1):
        case = support["case"][position]
        assert case["family"] == "rank_one" and case["source_file"] == rank_file and case["joint_class_index"] == joint_index
        assert case["allowed_deletion_index"] == allowed_by_joint[joint_index] and case["excluded"] is False
    retained = [{"source_id": 38, "inherited_branch_index": position, "support_case_index": position + 1, "family": "rank_one",
                 "source_file": rank_file, "source_sha256": inputs.checked_sha256[rank_file], "projection_joint_class_index": joint_index,
                 "squarefree_class_by_simple_eigenvalue": squareclasses[joint_index], "allowed_deletion_index": allowed_by_joint[joint_index],
                 "configuration_status": "rationally feasible"} for position, joint_index in enumerate((0, 7))]
    return {"ordinary": ordinary, "general_rank_one_parent": parent, "general_rank_one_audit": checked,
            "integer_rank_one_parent": integer_parent, "integer_rank_one_audit": integer_checked,
            "projection_support_parent": support, "projection_support_audit": support_audit,
            "complete_original_joint_class": all_joint, "remaining_inherited_branch_identity": retained,
            "inherited_support_rejected_branch": []}


def check38(inputs, baseline):
    assert ROOT_ACCEPTED_SOURCE_ID == [38] and HAND38_MANIFEST_SHA is not None
    inputs.check(MANIFEST38 + ".json", HAND38_MANIFEST_SHA)
    manifest = inputs.json(MANIFEST38 + ".json")
    assert manifest["format_version"] == 1 and manifest["source_id"] == 38
    assert manifest["scope"] == "Entire source38 parent: complete inherited branch coverage and accepted hand closure"
    assert manifest["packaging_only"] is True and manifest["mathematical_program_or_proof_replay_run"] is False
    assert manifest["integer_spectrum_id_in_accepted_hand_proof"] == 14
    assert manifest["producer_file"] == MANIFEST38 + ".py"
    inputs.check(manifest["producer_file"], manifest["producer_sha256"])
    expected_input = {BASE, BASE_INPUT, BASE_AUDIT, SOURCE, baseline["rows"][38]["ordinary_record_file"],
                      "spectral_rank_one_general.json", "spectral_rank_one_general_audit.json",
                      "spectral_rank_one.json", "spectral_rank_one_audit.json",
                      "spectral_projection_support.json", "spectral_projection_support_audit.json", *PROOF_FILES}
    assert set(manifest["input_file"]) == expected_input and len(expected_input) == 20
    for name, item in manifest["input_file"].items():
        inputs.check(name, item["sha256"])
        assert len(inputs.read(name)) == item["bytes"]
    assert manifest["cpu_limit_seconds_including_import_and_output"] == 1
    assert manifest["working_cpu_limit_seconds_including_import_and_output"] == 0.75
    assert manifest["spectrum_key"] == baseline["keys"][38]
    assert manifest["source_polynomial_record"] == inputs.json(SOURCE)["polynomial"][37]
    assert manifest["upstream_B29"] == selected_fields(baseline["base"], manifest["upstream_B29"])
    assert manifest["upstream_parent"] == selected_fields(baseline["rows"][38], manifest["upstream_parent"])
    scope = inherited38_scope(inputs, baseline)
    ordinary, parent, support = scope["ordinary"], scope["general_rank_one_parent"], scope["projection_support_parent"]
    assert manifest["complete_ordinary_deck"] == selected_fields(ordinary, manifest["complete_ordinary_deck"])
    assert manifest["complete_ordinary_deck"]["deck"] == ordinary["deck"]
    assert manifest["rank_one_parent"] == parent and manifest["rank_one_saved_audit"] == scope["general_rank_one_audit"]
    assert manifest["integer_rank_one_parent"] == scope["integer_rank_one_parent"]
    assert manifest["integer_rank_one_saved_audit"] == scope["integer_rank_one_audit"]
    assert manifest["projection_support_saved_audit"] == scope["projection_support_audit"]
    copied_support = manifest["projection_support_parent"]
    assert {name: value for name, value in copied_support.items() if name != "factor_identity"} == {
        name: support[name] for name in copied_support if name != "factor_identity"}
    assert len(copied_support["factor_identity"]) == len(support["factor"]) == 6
    assert copied_support["factor_identity"] == [selected_fields(original, saved) for original, saved in zip(support["factor"], copied_support["factor_identity"])]
    assert manifest["omitted_cartesian_coverage"] == {
        "count": 21, "authority": ["spectral_rank_one_general_audit.json", "spectral_rank_one_audit.json"],
        "scope": "Inherited audit count with complete saved root and class-status data",
        "omitted_branches_reconstructed_by_this_script": False}
    assert len(manifest["full_retained_branch"]) == 2
    for saved, identity in zip(manifest["full_retained_branch"], scope["remaining_inherited_branch_identity"]):
        joint_index, allowed = identity["projection_joint_class_index"], identity["allowed_deletion_index"]
        assert saved == {
            "joint_class_index": joint_index, "original_support_case_index": identity["support_case_index"],
            "squareclass_in_simple_root_order": identity["squarefree_class_by_simple_eigenvalue"], "allowed_deletion_index": allowed,
            "ordinary_columns_in_allowed_order": [ordinary["deck"][sid] for sid in allowed], "complete_ordinary_target": ordinary["target"],
            "simple_raw_diagonal_rows": [{"eigenvalue": root["eigenvalue"], "positive_rank_one_trace": root["positive_rank_one_trace"],
                                          "diagonal_in_allowed_order": [root["diagonal"][sid] for sid in allowed],
                                          "squareclass_in_allowed_order": [root["squarefree_class"][sid] for sid in allowed]}
                                         for root in parent["root"]]}
    proof = manifest["accepted_hand_proof"]
    assert proof == {
        "conclusion": "source_38_entire_parent_excluded", "proof_core_file": PROOF_FILES,
        "hand_excluded_joint_class_index": [0, 7],
        "previous_farkas_excluded_joint_class_index": [1, 2, 3, 4, 5, 6, 8, 9, 10],
        "previous_support_excluded_joint_class_index": [],
        "joint_class_closure": [
            {"joint_class_index": 0, "proof_files": PROOF_FILES[0:2], "scope": "Complete original thirteen-type joint class 0"},
            {"joint_class_index": 7, "base_files": PROOF_FILES[2:4], "scope": "Complete original seven-type joint class 7",
             "complete_count_parameter": [0, 1, 2], "parameter_closure": [
                 {"f": 1, "proof_files": PROOF_FILES[2:4], "scope": "Mixed types 41 and 101 force inner product three"},
                 {"f": 2, "proof_files": PROOF_FILES[4:6], "scope": "Complete f=2 count branch and every special-point distribution"},
                 {"f": 0, "proof_files": PROOF_FILES[6:9], "scope": "Complete f=0 branch; integer R, B multiplicity, and every ADE rank"}]}],
        "count_witness_support_pruning_used": False, "same_B_fiber_multiplicity_two_used": False,
        "root_lattice_full_rank_assumed": False, "later_E_six_or_444_restriction_used": False,
        "mathematical_verification_performed_by_this_script": False}
    audit_files = [HAND38 + suffix for suffix in ("_hand_audit.md", "_branch0_hand_audit.md", "_f2_hand_audit.md",
                                                 "_f0_root_closure_audit.md", "_f0_root_closure_independent_audit.md")]
    return family(38, MANIFEST38 + ".json", audit_files,
                  {"independent_audit_kind": "accepted complete hand-proof group and all corresponding independent full hand audits; metadata binding only",
                   "completion_kind": "both complete retained integer rank-one branches excluded by the accepted branch0 proof and complete f=0,1,2 hand closures",
                   "integer_spectrum_id": 14, "complete_ordinary_deck_size": 186,
                   "complete_count_row_count": 7, "remaining_full_count_column_count": [13, 7],
                   "complete_original_joint_class": scope["complete_original_joint_class"],
                   "remaining_inherited_branch_identity": scope["remaining_inherited_branch_identity"],
                   "inherited_support_rejected_branch": [],
                   "original_joint_class_count": 11, "inherited_farkas_excluded_joint_class_count": 9,
                   "original_rationally_feasible_joint_class_count": 2, "zero_trace_omitted_cartesian_branch_count": 21,
                   "arithmetic_class_rejection_count": 62,
                   "general_rank_one_saved_audit": scope["general_rank_one_audit"], "integer_rank_one_saved_audit": scope["integer_rank_one_audit"],
                   "projection_support_saved_audit": scope["projection_support_audit"],
                   "full_retained_branch": manifest["full_retained_branch"], "accepted_hand_proof": proof,
                   "omitted_cartesian_coverage": manifest["omitted_cartesian_coverage"],
                   "all_raw_joint_configurations_and_complete_root_arrays_bound": True,
                   "old_partial_hand_proof_status_preserved": True,
                   "proof_artifact_sha256": {name: manifest["input_file"][name]["sha256"] for name in PROOF_FILES}})


def check_complete_groups(inputs, final_evidence):
    assert ROOT_ACCEPTED_SOURCE_ID == EXPECTED_SOURCE_ID
    assert set(final_evidence) == set(FINAL_SINGLETON_GROUPS["source38"])
    assert len(final_evidence) == EXPECTED_NEW_EVIDENCE_FILE_COUNT == 11
    inputs.check_map(final_evidence)
    assert HAND38_MANIFEST_SHA is not None and final_evidence[MANIFEST38 + ".json"] == HAND38_MANIFEST_SHA
    manifest = inputs.json(MANIFEST38 + ".json")
    assert final_evidence[MANIFEST38 + ".py"] == manifest["producer_sha256"]
    assert manifest["producer_file"] == MANIFEST38 + ".py"
    for name in PROOF_FILES:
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
    assert len(assigned) == 1717 + len(EXPECTED_SOURCE_ID)
    assert remaining == set(EXPECTED_REMAINING_SOURCE_ID)
    assert assigned == baseline["all_id"] and remaining == set()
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
    return {"format_version": 1, "frozen_batch": "B30", "summary_complete": True,
            "source_file": SOURCE, "source_sha256": SOURCE_SHA, "source_count": 1718, "source_enumeration_complete": True,
            "baseline_summary_file": BASE, "baseline_summary_sha256": BASE_FILES[BASE],
            "baseline_audit_file": BASE_AUDIT, "baseline_audit_sha256": BASE_FILES[BASE_AUDIT],
            "previous_ninety_six_summary_files_unchanged": True, "baseline_excluded_count": 1717, "baseline_remaining_count": 1,
            "new_method_priority_order": METHOD, "new_excluded_source_id": sorted(raw_union), "new_excluded_count": new_count,
            "raw_new_evidence_source_id": {name: sorted(ids) for name, ids in raw.items()}, "new_method_source_id": {name: sorted(ids) for name, ids in raw.items()},
            "new_evidence_raw_exclusion_count": new_count, "new_evidence_union_count": new_count, "new_evidence_duplicate_count": 0,
            "new_evidence_overlap_source_id": {}, "new_evidence_already_excluded_source_id": [], "new_evidence_already_excluded_count": 0,
            "selected_evidence_already_excluded_source_id": [], "selected_evidence_already_excluded_count": 0,
            "new_evidence_selected_source_id": sorted(selected), "new_evidence_selected_parent_count": new_count,
            "new_evidence_completed_source_id": sorted(completed), "new_evidence_completed_parent_count": new_count,
            "new_evidence_pending_source_id": [], "new_evidence_pending_parent_count": 0, "all_selected_new_evidence_parents_examined": True,
            "new_hand_proof_source_id": EXPECTED_SOURCE_ID, "new_numerical_mathematical_certificate_count": 0,
            "deduplication_rule": "Each accepted complete hand proof excludes one distinct final-B29 survivor; every complete inherited domain and accepted full hand audit is bound",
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
            "lp_or_old_mathematical_verification_rerun": False, "compressed_profile_decompressed_by_summary": False, "all_source_spectra_excluded": True,
            "matrix_existence_status": "nonexistent_for_all_1718_admissible_source_spectra",
            "status_count": dict(sorted(Counter(row["status"] for row in candidate).items())),
            "excluded_source_id": sorted(assigned), "remaining_source_id": sorted(remaining), "candidate": candidate}


def assess(inputs, final_evidence):
    assert ROOT_ACCEPTED_SOURCE_ID == EXPECTED_SOURCE_ID
    baseline = load_baseline(inputs)
    groups = check_complete_groups(inputs, final_evidence)
    families = {METHOD[0]: check38(inputs, baseline)}
    result = combine(baseline, families)
    result.update({"scope": "B30 complete-parent union of all 1718 admissible source spectra; accepted whole-source38 hand closure exhausts the final survivor",
                   "root_accepted_source_id": ROOT_ACCEPTED_SOURCE_ID,
                   "fixed_new_evidence_file_sha256": dict(sorted(final_evidence.items())), "complete_evidence_group_file": groups,
                   "family_coverage": {name: value["coverage"] for name, value in families.items()},
                   "whole_parent_completion_gate": "Every counted parent has complete inherited alternative coverage and a frozen accepted full hand audit; no new numerical mathematical proof is claimed",
                   "classification_completion_rule": "All 28 R1 quadratic parents retain their frozen rational norm-frame classification and remain globally excluded after the B28 downstream hand geometry",
                   "inherited_conditional_geometry_input_sha256": baseline["base"]["inherited_conditional_geometry_input_sha256"],
                   "new_conditional_geometry_case_counted_as_global_spectrum_exclusion": False,
                   "excluded_from_union_scope": ["conditional local graph exclusions without complete global parent coverage"],
                   "limitation": "All 1718 source spectra are excluded. This metadata union binds accepted mathematical proofs; the general reduction from 59 equiangular lines to this source domain is stated and audited separately."})
    return result, baseline["snapshot"]


def markdown(result):
    methods = "\n".join(f"| `{name}` | {count} |" for name, count in result["exclusion_method_count"].items())
    groups = "\n".join(f"| `{name}` | {len(files)} |" for name, files in result["complete_evidence_group_file"].items())
    return f"""# 全部候选谱的冻结证据联合

## 结果

本记录固定 **B30** 的完整 1718 个 general source，继承 B29 的 1717 项排除，并加入最后的完整父谱 **source 38**。累计 **1718 项排除，零项剩余**。在所枚举的全部允许谱域内，不存在对应 Seidel 矩阵。

完整逐谱系数键、继承状态与新证据归属见 [{PREFIX}.json]({PREFIX}.json)。source 38 对应整数子枚举 ID 14，二者不能直接互换。从任意五十九条等角线归约到此谱域的数学论证及整体定理审查另行记录；此处的联合程序只绑定已接受的证据。

| 排除方法 | 唯一归属谱数 |
| --- | ---: |
{methods}

## 完整 source 38 证明

原始 ordinary record 包含 **186** 型，完整七行目标为 `(59,177,−177,−729,−216,288,112)`。旧 general 与整数秩一记录一致保留完整 **11** 个联合类：九类已由旧 Farkas 证书排除，两类保留。两个旧独审还覆盖 **21** 个零迹省略备选和 **62** 个算术类排除。支撑筛选没有再排除这两个继承类。

* joint 0 的完整十三型域为 `[0,3,14,25,28,41,42,74,87,98,105,154,169]`，由[branch0 全域证明](spectral_integer_source38_branch0_hand.md)及[独立全文手审](spectral_integer_source38_branch0_hand_audit.md)排除。
* joint 7 的完整七型域为 `[3,5,28,41,43,101,154]`。[基础证明](spectral_integer_source38_hand.md)及[基础独审](spectral_integer_source38_hand_audit.md)从完整计数方程得到 `f∈{{0,1,2}}`，并排除 `f=1`。
* `f=2` 由[完整证明](spectral_integer_source38_f2_hand.md)及[独立全文手审](spectral_integer_source38_f2_hand_audit.md)排除。
* `f=0` 由[实际 B 根格证明](spectral_integer_source38_f0_root_closure.md)、[独立全文手审](spectral_integer_source38_f0_root_closure_audit.md)及[第二份独立全文手审](spectral_integer_source38_f0_root_closure_independent_audit.md)排除。

这些证明覆盖全部原允许列；旧有理见证中的零坐标没有用于删型。新 f=0 证明直接构造整数半正定 Gram 矩阵 `R=18P13+(2/3)bbᵀ`，其秩为七，非零谱为 `48,18⁶`。完整二十四个 B 的实际重数至多四，实际 B 生成的 ADE 根格与单位对偶投影随后排除全部秩和复合类型，包括所有正交余空间。此证不依赖旧局部 f=0、六 E 环或单独空间 11 相容框架的发展。

另有[六 E 局部排除](spectral_integer_source38_f0_e_six_hand.md)及其[独立手审](spectral_integer_source38_f0_e_six_hand_audit.md)，将 f=0 的每个 M 纤维强迫为六 A、四 E。它们作为旁支成果保存，不属于上述九份整谱核心证明，也不增加本批谱排除数。

## 历史分类与冻结范围

R1 二次域阶段的 **28 个完整父谱、十九个阶段排除、九个有理阶段保留** 均不改变。九个阶段保留仍为 `[23,75,79,80,102,129,217,263,1042]`，它们在 B28 时已全部全局排除。全部 **353** 个历史无简单整数根谱以及 **289** 个历史有简单整数根谱现在都已全局排除；历史 ordinary 阶段的有理可行标记完整保留。

| 整谱证据组 | 文件数 |
| --- | ---: |
{groups}

输入快照继承 B29 的全部 **2540** 项输入、两份嵌入普通记录及 **96** 份历史 summary，共绑定 **{result['checked_input_file_count']}** 项输入，详见 [{PREFIX}_input.json]({PREFIX}_input.json)。压缩分类记录仅核验固定字节哈希，没有解压；旧数学程序及旧独审没有重放。五份既有 C8 条件几何文件继续继承，不新增全局排除。

主生成和独立元数据审计的执行预算及实测计时在最终执行后另行冻结。新排除依赖已接受的完整手证与独立全文手审，元数据审计不被标记为新数学数值证明。`admissible_deletion_complete=true`、历史 `deletion_complete=false` 的既有含义不变；后者描述 ordinary 阶段，不能解释为仍有未排除的总谱。
"""


def expire(signum, frame):
    raise TimeoutError("Bounded B30 metadata union exceeded its approved working CPU deadline")


def main():
    assert FINAL_READINESS_ACCEPTED, "Static preparation only: no B30 summary execution GO has been received"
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
        assert not any(path.exists() for path in (snapshot_path, json_path, markdown_path)), "Refusing to overwrite frozen B30 artifacts"
        assert args.evidence_sha256_file is not None
        final_evidence = json.loads(args.evidence_sha256_file.read_bytes())
        inputs = FrozenInput()
    else:
        assert args.evidence_sha256_file is None
        inputs = FrozenInput(json.loads(snapshot_path.read_bytes()))
        final_evidence = inputs.snapshot["final_evidence_sha256"]
    result, previous_snapshot = assess(inputs, final_evidence)
    snapshot = {"format_version": 1, "frozen_batch": "B30", "scope": result["scope"],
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
