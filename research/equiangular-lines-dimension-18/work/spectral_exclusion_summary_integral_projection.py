"""Prepare the B28 frozen metadata union; no execution before final root GO.

The complete B27 snapshot and all eighty-four historical summary files remain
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
PREFIX = "spectral_exclusion_summary_integral_projection"
BASE_PREFIX = "spectral_exclusion_summary_projector_geometry"
BASE, BASE_INPUT, BASE_AUDIT = [BASE_PREFIX + suffix for suffix in (".json", "_input.json", "_audit.json")]
BASE_FILES = {
    BASE_PREFIX + ".py": "3037e9e7ceea1a0bd7298ee91415af9b01fd14ac978400637b73e3f58cb4c43d",
    BASE: "eed0d2f9e5549f51039c451addb3a86937f6103049a9366f4d5de5131e9eccca",
    BASE_INPUT: "a0e0f904147c2a24c7df51e87e37dc2c5ef2c739d364082a03f6f3dd64524d23",
    BASE_PREFIX + ".md": "4fdf0c36192c3f5151eda43cc0b98612f819d05c3f3c2d796caef1d483bc6f32",
    BASE_PREFIX + "_audit.py": "12383c082515cbec2f1f5c6334384d32e8e403963b06799e31b103a6f83b9c92",
    BASE_AUDIT: "164c45d382e92b0824dd38e35b3ce7adc67780d49fbc0004ff56a5bc1724aef4",
}
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
HAND3 = "spectral_integer_source3_rank_seven_projection"
HAND16 = "spectral_quadratic_field_source16"
HAND23 = "spectral_quadratic_field_source23"
HAND36 = "spectral_integer_source36"
HAND891 = "spectral_quadratic_field_no_integer_source891_geometry"
METHOD = ["integer_rank_seven_projection_source3", "quadratic_field_integral_projector_parity_source16",
          "quadratic_field_projector_closure_source23", "integer_rank_two_lattice_common_projection_source36",
          "quadratic_field_integral_projector_discriminant_source891"]
EXPECTED_SOURCE_ID = [3, 16, 23, 36, 891]
EXPECTED_CUT = [{sid} for sid in EXPECTED_SOURCE_ID]
ROOT_ACCEPTED_SOURCE_ID = [3, 16, 23, 36, 891]
EXPECTED_REMAINING_SOURCE_ID = [38, 55]
EXPECTED_SIMPLE_REMAINING_SOURCE_ID = [38, 55]
EXPECTED_NO_SIMPLE_REMAINING_SOURCE_ID = []
FINAL_READINESS_ACCEPTED = True
WORKING_CPU_LIMIT = 2.5
HARD_CPU_LIMIT = 3
UPPER_BOUND_NAVIGATION = "../output/upper-bound.md"
UPPER_BOUND_NAVIGATION_SHA = "277f611f4195cbc7621257657c830ae647c453489d52123e427b655d079d5881"
HAND3_MANIFEST_SHA = "bbe18baa5f9e4475dab1ee3d83ad93d6617479a5bb9dd5c03a0d7cced63e0cfc"
HAND891_MANIFEST_SHA = "e3ed5525ce548e7b313c12d84f9526eab6f1ceb3f0c8f3c9280dd3ae3499098c"
HAND23_MANIFEST_SHA = "65cc0a9fa9c50e8dffcfbec1193909dfeab4ea39af009eab731ec02c17db25d1"
HAND16_MANIFEST_SHA = "3db166d24fbfedf94df6da78bc405e9b80a773ab72c2551ccf86aefb9e685031"
HAND36_MANIFEST_SHA = "c877384f2dbb13e294668e399ca37b99a116d07d1804962f0f9992ceaa5487ad"
FINAL_SINGLETON_GROUPS = {
    "source3": [HAND3 + suffix for suffix in (".md", "_audit.md", "_manifest.json")],
    "source16": [HAND16 + suffix for suffix in ("_hand.md", "_hand_audit.md", "_closure.md", "_closure_audit.md",
                                                "_closure_manifest.py", "_closure_manifest.json")],
    "source23": [HAND23 + suffix for suffix in ("_hand.md", "_hand_audit.md", "_hand_refinement.md", "_hand_refinement_audit.md",
        "_terminal_hand.md", "_terminal_hand_audit.md", "_terminal_closure.md", "_terminal_closure_audit.md",
        "_terminal_closure_manifest.py", "_terminal_closure_manifest.json")],
    "source36": [HAND36 + suffix for suffix in ("_hand.md", "_hand_audit.md", "_closure.md", "_closure_audit.md",
                                                "_u4_hand.md", "_closure_manifest.py", "_closure_manifest.json")],
    "source891": [HAND891 + suffix for suffix in (".md", "_audit.md", "_manifest.json")],
}
EXPECTED_NEW_EVIDENCE_FILE_COUNT = 29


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
    old_files = dict(audit["previous_seventy_eight_file_sha256"])
    assert len(old_files) == 78 and not set(old_files) & set(BASE_FILES)
    old_files.update(BASE_FILES)
    assert len(old_files) == 84
    assert audit["artifact_sha256"] == {name: digest for name, digest in BASE_FILES.items() if name not in (BASE_AUDIT, BASE_PREFIX + "_audit.py")}
    assert audit["audit_script_sha256"] == BASE_FILES[BASE_PREFIX + "_audit.py"]
    inputs.check_map(old_files)
    assert base["input_sha256"] == snapshot["input_sha256"] == audit["input_sha256"]
    assert len(snapshot["input_sha256"]) == base["checked_input_file_count"] == audit["checked_input_file_count"] == 2493
    assert len(snapshot["embedded_utf8_file"]) == 2
    for name, entry in snapshot["embedded_utf8_file"].items():
        assert sha(entry["content"].encode()) == entry["sha256"] == snapshot["input_sha256"][name]
        inputs.check(name, entry["sha256"])
    inputs.check_map(snapshot["input_sha256"])
    assert set(snapshot["external_file"]) == set(snapshot["input_sha256"]) - set(snapshot["embedded_utf8_file"])
    flags(base, ["summary_complete", "source_enumeration_complete", "admissible_deletion_complete"])
    assert base["frozen_batch"] == audit["frozen_batch"] == "B27"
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
    assert len(excluded) == base["unconditional_excluded_count"] == audit["unconditional_excluded_count"] == 1711
    assert len(remaining) == base["remaining_count"] == audit["remaining_count"] == 7
    assert remaining == {3, 16, 23, 36, 38, 55, 891}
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
    assert len(remaining & simple) == base["remaining_simple_integer_count"] == 5
    assert len(remaining & no_simple) == base["remaining_no_simple_integer_count"] == 2
    assert len(high_only) == 258 and not high_only & remaining
    assert base["remaining_high_degree_only_count"] == 0 and base["remaining_no_simple_integer_with_simple_quadratic_count"] == 2
    assert base["ordinary_pending_count"] == 0 and base["deletion_complete"] is False
    assert base["new_evidence_pending_source_id"] == []
    r1 = base["r1_quadratic_cumulative_coverage"]
    assert r1 == audit["r1_quadratic_cumulative_coverage"]
    assert r1["completed_parent_count"] == r1["selected_parent_count"] == 28 and r1["pending_parent_count"] == 0
    flags(r1, ["assessment_complete", "independent_audit_complete"])
    assert r1["pending_source_id"] == []
    assert len(r1["norm_frame_excluded_source_id"]) == 19
    assert r1["norm_frame_retained_source_id"] == [23, 75, 79, 80, 102, 129, 217, 263, 1042]
    assert r1["completed_still_globally_remaining_source_id"] == [23]
    assert r1["norm_frame_retained_but_globally_excluded_source_id"] == [75, 79, 80, 102, 129, 217, 263, 1042]
    assert base["fixed_new_evidence_file_sha256"] == audit["fixed_new_evidence_file_sha256"] == snapshot["final_evidence_sha256"]
    assert len(base["fixed_new_evidence_file_sha256"]) == 53
    assert base["separate_input_sha256"] == audit["separate_input_sha256"] and len(base["separate_input_sha256"]) == 5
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


def inherited_quadratic_scope(inputs, baseline, source_id, prefix):
    frame, audit = [inputs.json(prefix + suffix) for suffix in ("_frame.json", "_audit.json")]
    flags(audit, ["audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"])
    parent, checked = [by_id(data["candidate"])[source_id] for data in (frame, audit)]
    flags(parent, ["complete"])
    assert parent["excluded"] is checked["excluded"] is False
    assert checked["profile_audit"] == checked["frame_audit"] == "pass"
    ordinary_identity(inputs, baseline, source_id, parent["ordinary_record_file"], parent["ordinary_record_sha256"])
    identities, retained = [], set()
    assert len(parent["branch"]) == len(checked["verified_inherited_branch"]) == checked["inherited_branch_count"]
    for branch_index, (branch, audited_branch) in enumerate(zip(parent["branch"], checked["verified_inherited_branch"])):
        projection = branch["inherited_projection_identity"]
        assert projection == audited_branch["inherited_projection_identity"] and projection["inherited_branch_index"] == branch_index
        inputs.check(projection["source_file"], projection["source_sha256"])
        assert branch["before_field_allowed_deletion_index"] == audited_branch["before_field_allowed_deletion_index"]
        assert branch["omitted_all_zero_joint_class"] == audited_branch["omitted_all_zero_joint_class"]
        assert len(branch["leaf"]) == audited_branch["verified_joint_leaf_count"]
        states = []
        for leaf in branch["leaf"]:
            state = leaf["configuration"]["status"]
            assert state in ("infeasible", "rationally feasible")
            identities.append({"inherited_projection_identity": projection, **{name: leaf[name] for name in
                              ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index")}, "configuration_status": state})
            states.append(state == "infeasible")
            if state == "rationally feasible":
                retained.update(leaf["allowed_deletion_index"])
        assert branch["excluded"] is audited_branch["excluded"] is all(states)
    assert identities == checked["verified_leaf_identity"]
    assert len(identities) == checked["verified_joint_leaf_count"] == checked["joint_leaf_count_before_lp"]
    assert parent["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == sorted(retained)
    assert len(checked["inherited_support_rejected_branch"]) == checked["support_rejected_branch_count"]
    return parent, checked, identities


def inherited_integer_scope(inputs, baseline, source_id, allowed, deck_size, eigenvalue, square_class):
    rank_one, rank_audit, support, support_audit = [inputs.json(name) for name in
        ("spectral_rank_one_general.json", "spectral_rank_one_general_audit.json", "spectral_projection_support.json", "spectral_projection_support_audit.json")]
    flags(rank_audit, ["audit_complete"])
    flags(support_audit, ["audit_complete"])
    parent, checked, projected, projected_audit = [by_id(data["candidate"])[source_id] for data in (rank_one, rank_audit, support, support_audit)]
    ordinary = ordinary_identity(inputs, baseline, source_id, parent["record_file"], parent["record_sha256"])
    assert len(ordinary["deck"]) == ordinary["deck_size"] == parent["deletion_deck_size"] == deck_size
    assert parent["entire_spectrum_integral"] is checked["entire_spectrum_integral"] is True
    assert parent["simple_integer_eigenvalue"] == checked["simple_integer_eigenvalue"] == [eigenvalue]
    assert parent["excluded"] is checked["excluded"] is False
    assert len(parent["joint_class"]) == checked["joint_branch_count"] == 1
    assert checked["zero_trace_omitted_cartesian_branch_count"] == checked["verified_farkas_count"] == 0
    assert checked["verified_rational_witness_count"] == 1
    assert parent["rationally_feasible_joint_class_index"] == [0]
    joint = parent["joint_class"][0]
    assert joint["allowed_deletion_index"] == allowed and joint["configuration"]["status"] == "rationally feasible"
    assert joint["squarefree_class_by_simple_eigenvalue"] == [square_class]
    assert projected["ordinary_record_file"] == parent["record_file"] and projected["ordinary_record_sha256"] == parent["record_sha256"]
    assert projected["complete"] is True and projected["parent_excluded"] is projected_audit["parent_excluded"] is False
    assert projected["deletion_deck_size"] == deck_size
    assert len(projected["case"]) == 2 and projected["projection_branch_count"] == projected_audit["projection_branch_count"] == 1
    assert projected_audit["excluded_projection_branch_count"] == 0 and projected_audit["audit"] == "pass"
    ordinary_case, retained_case = projected["case"]
    assert ordinary_case["family"] == "ordinary" and ordinary_case["allowed_deletion_index"] == list(range(deck_size))
    assert ordinary_case["excluded"] is False and retained_case["excluded"] is False
    assert retained_case["family"] == "rank_one" and retained_case["source_file"] == "spectral_rank_one_general.json"
    assert retained_case["joint_class_index"] == 0 and retained_case["allowed_deletion_index"] == allowed
    identity = {"source_id": source_id, "inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one",
                "source_file": "spectral_rank_one_general.json", "source_sha256": inputs.checked_sha256["spectral_rank_one_general.json"],
                "projection_joint_class_index": 0, "squarefree_class_by_simple_eigenvalue": [square_class],
                "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}
    return ordinary, parent, checked, projected, projected_audit, identity


def simple_hand_manifest(inputs, baseline, prefix, source_id, manifest_sha, direct_count, previous_file):
    inputs.check(prefix + "_manifest.json", manifest_sha)
    manifest = inputs.json(prefix + "_manifest.json")
    assert manifest["format"] == 1 and manifest["source_id"] == source_id
    assert set(manifest["proof_artifact_sha256"]) == {prefix + ".md", prefix + "_audit.md"}
    assert set(manifest["frozen_previous_partial_artifact_sha256"]) == {previous_file}
    assert len(manifest["direct_input_sha256"]) == direct_count
    for name in ("proof_artifact_sha256", "frozen_previous_partial_artifact_sha256", "direct_input_sha256"):
        inputs.check_map(manifest[name])
    assert manifest["hand_proof_coverage"]["complete_source_exclusion"] is True
    execution = manifest["execution_boundary"]
    assert execution["new_mathematical_cpu_seconds"] == 0
    for name in ("mathematical_program_run", "enumeration_run", "linear_program_run", "old_mathematical_program_replayed",
                 "new_square_or_factorization_decisions_run", "frozen_document_or_input_modified"):
        assert execution[name] is False
    assert all(item["exists"] is True for item in manifest["document_link_check"])
    ordinary_saved = manifest["ordinary_record_identity"]
    ordinary = ordinary_identity(inputs, baseline, source_id, ordinary_saved["file"], ordinary_saved["sha256"])
    assert {name: ordinary[name] for name in ordinary_saved if name not in ("file", "sha256")} == {
        name: value for name, value in ordinary_saved.items() if name not in ("file", "sha256")}
    return manifest, ordinary


def check3(inputs, baseline):
    manifest, ordinary = simple_hand_manifest(inputs, baseline, HAND3, 3, HAND3_MANIFEST_SHA, 8, "spectral_integer_source3_preflight.md")
    assert manifest["integer_spectrum_id"] == 3
    allowed = [0, 3, 6, 7]
    original, parent, checked, projected, projected_audit, identity = inherited_integer_scope(inputs, baseline, 3, allowed, 10, 6, 1)
    assert original == ordinary
    scope = manifest["complete_inherited_scope"]
    assert scope["ordinary_deck_size"] == 10 and scope["sole_joint_class_index"] == [0]
    assert scope["allowed_deletion_index"] == allowed and scope["type_label_by_allowed_index"] == ["A", "B", "C", "D"]
    columns = [[1, 5, 6, -2, -4], [1, 5, 6, -1, -1], [1, 5, 6, 0, 0], [1, 5, 6, 1, -1]]
    assert scope["full_column_by_allowed_index"] == [ordinary["deck"][sid] for sid in allowed] == columns
    assert scope["full_target"] == ordinary["target"] == [59, 295, 354, -64, -140]
    assert scope["general_rank_one_candidate"] == parent
    support_copy = scope["projection_support_candidate"]
    assert {name: value for name, value in support_copy.items() if name != "factor"} == {
        name: projected[name] for name in support_copy if name != "factor"}
    assert len(support_copy["factor"]) == len(projected["factor"]) == 4
    assert support_copy["factor"] == [selected_fields(original, saved) for original, saved in zip(projected["factor"], support_copy["factor"])]
    assert manifest["frozen_minimal_polynomial_descending"] == parent["minimal_polynomial_descending"] == [1, -34, 362, -656, -9483, 38610]
    assert manifest["frozen_spectrum"] == {"-5": 41, "6": 1, "9": 2, "11": 7, "13": 8}
    previous = by_id(inputs.json("spectral_exclusion_summary_pair_capacity.json")["candidate"])[3]
    assert scope["frozen_summary_identity"] == selected_fields(previous, scope["frozen_summary_identity"])
    assert scope["frozen_summary_identity"] == selected_fields(baseline["rows"][3], scope["frozen_summary_identity"])
    integer = inputs.json("spectral_rank_one.json")
    integer_audit = inputs.json("spectral_rank_one_audit.json")
    flags(integer_audit, ["audit_complete"])
    integers = {item["integer_spectrum_id"]: item for item in integer["candidate"]}
    integer_checks = {item["integer_spectrum_id"]: item for item in integer_audit["candidate"]}
    assert len(integers) == len(integer["candidate"]) and len(integer_checks) == len(integer_audit["candidate"])
    assert scope["integer_rank_one_candidate"] == integers[3]
    assert integers[3]["general_source_id"] == 3 and integers[3]["spectrum"] == manifest["frozen_spectrum"]
    assert integers[3]["joint_class_count"] == 1 and integers[3]["joint_class"] == parent["joint_class"]
    assert integers[3]["rationally_feasible_joint_class_index"] == [0] and integers[3]["excluded"] is False
    for name, actual in (("integer_rank_one", integer_checks[3]), ("general_rank_one", checked), ("projection_support", projected_audit)):
        saved = manifest["frozen_input_audit"][name]
        assert saved["audit_complete"] is True and saved["candidate"] == actual
    assert checked["arithmetic_class_rejection_count"] == integer_checks[3]["arithmetic_class_rejection_count"] == 6
    assert parent["root"][0]["positive_rank_one_trace"] == 1155
    assert [parent["root"][0]["diagonal"][sid] for sid in allowed] == [9, 1, 25, 81]
    proof = manifest["hand_proof_coverage"]
    assert proof["covered_joint_class_index"] == [0] and proof["full_four_type_domain"] is True
    assert proof["count_parameterization_copied_from_hand_proof"] == ["a", "102-3a", "3a-81", "38-a"]
    assert proof["parameter_range_copied_from_hand_proof"] == "27 <= a <= 34, a integral"
    assert proof["frame_bound_copied_from_hand_proof"] == "a <= 4900/171 < 29"
    assert proof["projector_copied_from_hand_proof"] == "K=40E11 is integral and 0 <= K <= 40I"
    assert proof["congruence_copied_from_hand_proof"] == "K = 2ww^T modulo 5"
    assert proof["projector_bound_copied_from_hand_proof"] == "nB+nD <= 20, hence a >= 30"
    assert proof["mathematical_review"] == "Independent full-text hand audit PASS; root full-text hand review PASS"
    for name in ("unique_count_reduction_required", "rank_two_projection_classification_required", "configuration_enumeration_required"):
        assert proof[name] is False
    return family(3, HAND3 + ".md", HAND3 + "_audit.md",
                  {"completion_kind": "complete four-type integer rank-one branch excluded by original-frame and integral-projector capacity bounds",
                   "verified_inherited_branch_identity": identity, "complete_ordinary_deck_size": 10,
                   "complete_count_row_count": 5, "complete_count_column_count": 4,
                   "full_allowed_deletion_index": allowed, "full_column_by_allowed_index": columns, "full_target": ordinary["target"],
                   "frozen_input_audit": manifest["frozen_input_audit"], "hand_proof_coverage": proof,
                   "proof_artifact_sha256": manifest["proof_artifact_sha256"],
                   "frozen_previous_partial_artifact_sha256": manifest["frozen_previous_partial_artifact_sha256"]})


def check36(inputs, baseline):
    inputs.check(HAND36 + "_closure_manifest.json", HAND36_MANIFEST_SHA)
    manifest = inputs.json(HAND36 + "_closure_manifest.json")
    assert manifest["format_version"] == 1 and manifest["source_id"] == 36
    assert manifest["packaging_only"] is True and manifest["mathematical_program_or_proof_replay_run"] is False
    assert manifest["producer_file"] == HAND36 + "_closure_manifest.py"
    inputs.check(manifest["producer_file"], manifest["producer_sha256"])
    assert len(manifest["input_file"]) == 15
    for name, item in manifest["input_file"].items():
        inputs.check(name, item["sha256"])
        assert len(inputs.read(name)) == item["bytes"]
    assert manifest["spectrum_key"] == baseline["keys"][36]
    enumeration = inputs.json(SOURCE)
    assert manifest["source_polynomial_record"] == enumeration["polynomial"][35]
    old_baseline = inputs.json("spectral_exclusion_summary_last_quadratic.json")
    assert manifest["upstream_B26"] == selected_fields(old_baseline, manifest["upstream_B26"])
    assert manifest["upstream_parent"] == selected_fields(by_id(old_baseline["candidate"])[36], manifest["upstream_parent"])
    assert manifest["upstream_parent"] == selected_fields(baseline["rows"][36], manifest["upstream_parent"])
    allowed = [1, 3, 5, 8, 9, 12, 15, 16]
    ordinary, parent, checked, projected, projected_audit, identity = inherited_integer_scope(inputs, baseline, 36, allowed, 17, 10, 3)
    assert manifest["full_rank_one_allowed_deletion_index"] == allowed
    assert manifest["complete_ordinary_deck"] == selected_fields(ordinary, manifest["complete_ordinary_deck"])
    assert manifest["rank_one_parent"] == selected_fields(parent, manifest["rank_one_parent"])
    assert manifest["rank_one_saved_audit"] == checked and manifest["projection_support_saved_audit"] == projected_audit
    support_copy = manifest["projection_support_parent"]
    assert {name: value for name, value in support_copy.items() if name != "factor_identity"} == {
        name: projected[name] for name in support_copy if name != "factor_identity"}
    assert len(support_copy["factor_identity"]) == len(projected["factor"])
    assert support_copy["factor_identity"] == [selected_fields(original, saved) for original, saved in zip(projected["factor"], support_copy["factor_identity"])]
    assert parent["root"][0]["eigenvalue"] == 10 and parent["root"][0]["positive_rank_one_trace"] == 225
    assert checked["arithmetic_class_rejection_count"] == 5
    columns = [ordinary["deck"][sid] for sid in allowed]
    assert len(columns) == 8 and all(len(column) == 6 for column in columns)
    assert columns == [[1, 1, -5, -3, 2, 1], [1, 1, -5, -3, 4, 2], [1, 1, -5, -2, 2, 0], [1, 1, -5, -2, 4, 1],
                       [1, 1, -5, -1, 1, 0], [1, 1, -5, -1, 3, 1], [1, 1, -5, 0, 3, 0], [1, 1, -5, 1, 2, 0]]
    assert ordinary["target"] == [59, 59, -295, -127, 140, 56]
    proof = manifest["accepted_hand_proof"]
    assert proof["preflight"] == HAND36 + "_hand.md" and proof["preflight_full_audit"] == HAND36 + "_hand_audit.md"
    assert proof["closure"] == HAND36 + "_closure.md" and proof["closure_full_audit"] == HAND36 + "_closure_audit.md"
    assert proof["linked_u4_note"] == HAND36 + "_u4_hand.md" and proof["old_linked_two_core_note"] == "spectral_rank_one_two_core.md"
    assert proof["necessary_parameter_pair_e_u"] == [[0, 4], [1, 3], [1, 4], [2, 3], [2, 4]]
    assert proof["closure_case"] == ["u=4: all signs, PSD balance, common A projection", "u=3: mixed signs, common A projection",
                                     "u=3: equal signs, all e-prime, C-coordinate compatibility"]
    assert proof["conclusion"] == "source_36_entire_parent_excluded"
    assert proof["count_witness_support_pruning_used"] is proof["mathematical_verification_performed_by_this_script"] is False
    return family(36, HAND36 + "_closure.md", HAND36 + "_closure_audit.md",
                  {"completion_kind": "complete eight-type integer rank-one branch, five count cases, and all core-sign configurations excluded by common projections",
                   "verified_inherited_branch_identity": identity, "complete_ordinary_deck_size": 17,
                   "complete_count_row_count": 6, "complete_count_column_count": 8,
                   "full_allowed_deletion_index": allowed, "full_column_by_allowed_index": columns, "full_target": ordinary["target"],
                   "rank_one_saved_audit": checked, "projection_support_saved_audit": projected_audit,
                   "accepted_hand_proof": proof, "frozen_hand_preflight_status_preserved": True,
                   "all_five_count_cases_and_all_actual_signs_covered": True,
                   "count_parameterization_copied_from_hand_proof": ["18+e+2u", "18-u", "e", "2-e", "18-2e-2u", "0", "0", "3+e+u"],
                   "projector_capacity_bound_copied_from_hand_proof": "all A projection vectors coincide, so a<=21; every core case forces a>=25"})


def check891(inputs, baseline):
    manifest, ordinary = simple_hand_manifest(inputs, baseline, HAND891, 891, HAND891_MANIFEST_SHA, 6, "spectral_quadratic_field_no_integer_source891_hand.md")
    parent, checked, identities = inherited_quadratic_scope(inputs, baseline, 891, "spectral_quadratic_field")
    scope = manifest["complete_inherited_scope"]
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_two",
                  "source_file": "spectral_low_rank_projection_screen_record/source-891.json",
                  "source_sha256": "be0144288bb433cc55f6b36f5446cfe06871bf657535e8cdbfe809832a11e897", "projection_joint_class_index": 5}
    allowed = [0, 3, 12, 15, 17, 27, 38, 54, 60, 73, 88, 89, 102, 103, 129, 142, 152, 164]
    expected = [{"inherited_projection_identity": projection, "joint_leaf_index": index, "field_class_index_by_factor": [index],
                 "allowed_deletion_index": domain, "configuration_status": "rationally feasible" if index == 0 else "infeasible"}
                for index, domain in enumerate((allowed, [31], [134]))]
    assert identities == scope["frozen_audit_verified_leaf_identity"] == expected
    assert len(parent["branch"]) == len(scope["frozen_audit_verified_inherited_branch"]) == 1
    assert scope["frozen_audit_verified_inherited_branch"] == checked["verified_inherited_branch"]
    assert scope["frozen_audit_inherited_support_rejected_branch"] == checked["inherited_support_rejected_branch"] == []
    branch = parent["branch"][0]
    assert scope["inherited_projection_identity"] == branch["inherited_projection_identity"] == projection
    assert scope["before_field_allowed_deletion_index"] == branch["before_field_allowed_deletion_index"] == [
        0, 3, 12, 15, 17, 27, 31, 38, 54, 60, 73, 88, 89, 102, 103, 129, 134, 142, 152, 164]
    assert scope["omitted_all_zero_joint_class"] == branch["omitted_all_zero_joint_class"] == []
    assert scope["frozen_retained_union_deletion_index"] == parent["retained_union_deletion_index"] == allowed
    assert len(scope["leaf"]) == len(branch["leaf"]) == 3
    for copied, original, identity in zip(scope["leaf"], branch["leaf"], expected):
        for name in ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index", "full_column_by_allowed_index", "full_target", "factor_frame"):
            assert copied[name] == original[name]
        assert copied["frozen_configuration_status"] == original["configuration"]["status"] == identity["configuration_status"]
    leaf = branch["leaf"][0]
    assert len(leaf["full_column_by_allowed_index"]) == 18 and all(len(column) == 8 for column in leaf["full_column_by_allowed_index"])
    assert leaf["full_target"] == ["59", "0", "-472", "78", "784", "-84", "-320", "0"]
    assert len(ordinary["deck"]) == ordinary["deck_size"] == 174
    assert [column[:-1] for column in leaf["full_column_by_allowed_index"]] == [ordinary["deck"][sid] for sid in allowed]
    assert manifest["frozen_rebuilt_full_ordinary_target_descending"] == list(map(str, ordinary["target"])) == leaf["full_target"][:-1]
    factor = by_id(inputs.json("spectral_resultant_squareclass_profile.json")["candidate"])[891]
    assert manifest["frozen_factor_identity"] == factor
    assert manifest["frozen_minimal_polynomial_descending"] == factor["minimal_polynomial_descending"]
    assert factor["has_simple_integer_root"] is False and factor["has_simple_quadratic_factor"] is True
    assert len(manifest["frozen_quadratic_factor"]) == 1
    quadratic = manifest["frozen_quadratic_factor"][0]
    assert quadratic["factor_index_in_metadata"] == 2 and quadratic["polynomial_descending"] == [1, -25, 146]
    assert quadratic["discriminant"] == 41 and quadratic["degree"] == 2 and quadratic["multiplicity"] == 1 and quadratic["simple"] is True
    proof = manifest["hand_proof_coverage"]
    assert proof["newly_excluded_joint_leaf_index"] == [0] and proof["previously_excluded_joint_leaf_index"] == [1, 2]
    assert proof["mathematical_review"] == "Independent hand audit PASS; root full-text and scalar hand review PASS"
    return family(891, HAND891 + ".md", HAND891 + "_audit.md",
                  {"completion_kind": "complete three-leaf parent excluded by the full-count type15 bound, an integral rank-two projector and a local determinant contradiction",
                   "verified_leaf_identity": identities, "sole_retained_leaf_identity": expected[0],
                   "inherited_support_rejected_branch": [], "complete_ordinary_deck_size": 174,
                   "complete_count_row_count": 8, "complete_count_column_count": 18,
                   "full_allowed_deletion_index": allowed, "full_column_by_allowed_index": leaf["full_column_by_allowed_index"], "full_target": leaf["full_target"],
                   "complete_inherited_scope": scope, "hand_proof_coverage": proof,
                   "proof_artifact_sha256": manifest["proof_artifact_sha256"],
                   "frozen_previous_partial_artifact_sha256": manifest["frozen_previous_partial_artifact_sha256"],
                   "hand_certificate_copied_without_mathematical_recomputation": {"full_count_type15_upper_bound": 3,
                       "integer_projector_scale": 45, "projector_rank": 2, "local_prime": 5,
                       "independent_type15_coordinate_count_forced_by_projector_row": 6}})


def check23(inputs, baseline):
    inputs.check(HAND23 + "_terminal_closure_manifest.json", HAND23_MANIFEST_SHA)
    manifest = inputs.json(HAND23 + "_terminal_closure_manifest.json")
    inputs.check(HAND23 + "_terminal_closure_manifest.py", manifest["manifest_script_sha256"])
    inputs.check_map(manifest["input_sha256"])
    inputs.check_map(manifest["hand_proof_sha256"])
    assert manifest["format_version"] == 1 and manifest["source_id"] == 23
    assert manifest["source_file"] == SOURCE and manifest["source_sha256"] == SOURCE_SHA
    assert manifest["spectrum_key"] == baseline["keys"][23] and manifest["F_coefficient_descending"] == baseline["coefficient"][23]
    flags(manifest, ["complete", "parent_frame_complete", "all_original_leaf_and_support_branch_coverage_complete",
                     "whole_parent_exclusion", "theoretical_exclusion_independently_audited"])
    assert manifest["metadata_independent_execution_audit_complete"] is False
    for name in ("mathematical_certificates_recomputed", "linear_programs_run", "enumeration_run", "polynomial_or_square_root_computation_run"):
        assert manifest[name] is False
    assert manifest["excluded_source_id"] == [23] and manifest["new_global_exclusion_count"] == 1
    assert len(manifest["input_sha256"]) == 21 and len(manifest["hand_proof_sha256"]) == 8
    assert manifest["hand_proof_independent_audit_mode"] == "four frozen Markdown audits accepted by Root"
    ordinary = ordinary_identity(inputs, baseline, 23, manifest["ordinary_record_file"], manifest["ordinary_record_sha256"])
    assert len(ordinary["deck"]) == ordinary["deck_size"] == manifest["ordinary_deck_size"] == 480
    assert manifest["full_ordinary_target"] == list(map(str, ordinary["target"])) == ["59", "118", "-413", "-810", "202", "484"]
    assert manifest["full_augmented_target"] == manifest["full_ordinary_target"] + ["0"]
    assert manifest["simple_quadratic_factor_descending"] == [1, -23, 110]
    parent, checked, identities = inherited_quadratic_scope(inputs, baseline, 23, "spectral_quadratic_field_tail")
    assert manifest["parent_profile_independent_audit"] == checked["profile_audit"] == "pass"
    assert manifest["parent_frame_independent_audit"] == checked["frame_audit"] == "pass"
    assert len(parent["branch"]) == manifest["original_quadratic_branch_count"] == 2
    assert [len(branch["leaf"]) for branch in parent["branch"]] == [152, 197]
    assert len(identities) == manifest["original_joint_leaf_count"] == 349
    assert manifest["inherited_full_row_farkas_leaf_count"] == 346 and manifest["original_retained_leaf_count"] == 3
    rejected = [{"support_case_index": 3, "family": "rank_one", "source_file": "spectral_rank_one_odd.json", "projection_joint_class_index": 2}]
    assert manifest["inherited_support_rejected_branch"] == checked["inherited_support_rejected_branch"] == rejected
    old_rank = by_id(inputs.json("spectral_rank_one_odd.json")["candidate"])[23]
    old_rank_audit = inputs.json("spectral_rank_one_odd_audit.json")
    flags(old_rank_audit, ["audit_complete"])
    old_checked = by_id(old_rank_audit["candidate"])[23]
    assert manifest["older_rank_one_parent_audit"] == old_checked
    assert old_rank["minimal_polynomial_descending"] == manifest["minimal_polynomial_descending"] == [1, -51, 948, -7034, 3221, 203885, -707850]
    assert old_rank["simple_integer_eigenvalue"] == old_checked["simple_integer_eigenvalue"] == [9]
    assert old_rank["rationally_feasible_joint_class_index"] == [0, 1, 2] and old_rank["excluded"] is old_checked["excluded"] is False
    assert len(old_rank["joint_class"]) == old_checked["joint_branch_count"] == manifest["original_projection_branch_count"] == 3
    assert old_checked["verified_rational_witness_count"] == 3 and old_checked["verified_farkas_count"] == old_checked["zero_trace_omitted_cartesian_branch_count"] == 0
    support = by_id(inputs.json("spectral_projection_support.json")["candidate"])[23]
    support_audit = inputs.json("spectral_projection_support_audit.json")
    flags(support_audit, ["audit_complete"])
    support_checked = by_id(support_audit["candidate"])[23]
    assert support["complete"] is True and support["parent_excluded"] is False
    assert support["projection_branch_count"] == support_checked["projection_branch_count"] == 3
    assert support_checked["excluded_projection_branch_count"] == 1 and support_checked["audit"] == "pass"
    assert len(support["case"]) == 4 and support["case"][0]["family"] == "ordinary"
    assert support["case"][0]["allowed_deletion_index"] == list(range(480))
    assert len(manifest["original_projection_branch"]) == 3
    for index, (saved, original) in enumerate(zip(manifest["original_projection_branch"], old_rank["joint_class"])):
        case = support["case"][index + 1]
        assert saved["support_case_index"] == index + 1 and saved["projection_joint_class_index"] == index
        assert saved["family"] == case["family"] == "rank_one" and saved["source_file"] == case["source_file"] == "spectral_rank_one_odd.json"
        assert saved["source_sha256"] == inputs.checked_sha256["spectral_rank_one_odd.json"]
        assert case["joint_class_index"] == index
        assert saved["allowed_deletion_index"] == original["allowed_deletion_index"] == case["allowed_deletion_index"]
        assert saved["full_ordinary_column_by_allowed_index"] == [ordinary["deck"][sid] for sid in saved["allowed_deletion_index"]]
        assert saved["original_rational_status"] == original["configuration"]["status"] == "rationally feasible"
        assert saved["inherited_support_excluded"] is case["excluded"] is (index == 2)
    assert [len(item["allowed_deletion_index"]) for item in manifest["original_projection_branch"]] == [170, 214, 108]
    full_saved, full_original = manifest["all_original_joint_leaf"], []
    for branch in parent["branch"]:
        for original in branch["leaf"]:
            full_original.append((branch["inherited_projection_identity"], original))
    assert len(full_saved) == len(full_original) == len(identities) == 349
    retained = []
    expected_domains = {(0, 0): [1, 22, 31, 86, 117, 274, 340], (1, 0): [0, 5, 19, 68, 80, 82, 270, 313],
                        (1, 1): [1, 8, 22, 31, 57, 86, 172, 295, 340, 464]}
    expected_hand_coverage = {
        (0, 0): "complete ordinary-column parity contradiction in the original hand proof",
        (1, 0): "type-270 lower bound six contradicts geometric capacity four in the original hand proof",
        (1, 1): "original H/J exclusions, complete terminal count reduction, and both four/five-neighbor closure cases"}
    for saved, (projection, original), verified in zip(full_saved, full_original, identities):
        assert saved["inherited_projection_identity"] == projection == verified["inherited_projection_identity"]
        for name in ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index", "full_column_by_allowed_index", "full_target", "factor_frame"):
            assert saved[name] == original[name]
        status = original["configuration"]["status"]
        assert saved["original_configuration_status"] == status == verified["configuration_status"]
        assert saved["frozen_leaf_sha256"] == sha(json.dumps(original, sort_keys=True, separators=(",", ":")).encode())
        assert saved["old_independent_leaf_audit"] == "pass" and saved["complete_leaf_excluded"] is True
        pair = projection["inherited_branch_index"], original["joint_leaf_index"]
        assert len(saved["full_column_by_allowed_index"]) == len(saved["allowed_deletion_index"])
        assert all(len(column) == 7 for column in saved["full_column_by_allowed_index"])
        assert saved["full_target"] == manifest["full_augmented_target"]
        assert [column[:-1] for column in saved["full_column_by_allowed_index"]] == [ordinary["deck"][sid] for sid in saved["allowed_deletion_index"]]
        if status == "rationally feasible":
            assert pair in expected_domains and saved["allowed_deletion_index"] == expected_domains[pair]
            assert saved["exclusion_source"] == "complete hand proof" and saved["hand_proof_coverage"] == expected_hand_coverage[pair]
            retained.append(saved)
        else:
            assert pair not in expected_domains
            assert saved["exclusion_source"] == "frozen full-row Farkas certificate independently verified in spectral_quadratic_field_tail_audit.json"
    assert retained == manifest["original_retained_leaf"] and len(retained) == 3
    assert {(row["inherited_projection_identity"]["inherited_branch_index"], row["joint_leaf_index"]) for row in retained} == set(expected_domains)
    return family(23, HAND23 + "_terminal_closure.md", HAND23 + "_terminal_closure_audit.md",
                  {"completion_kind": "all three retained quadratic leaves excluded by complete integer-count and common-projection hand geometry",
                   "verified_leaf_identity": identities, "original_retained_leaf": retained,
                   "inherited_support_rejected_branch": rejected, "original_projection_branch": manifest["original_projection_branch"],
                   "complete_ordinary_deck_size": 480, "inherited_quadratic_branch_count": 2, "inherited_joint_leaf_count": 349,
                   "inherited_infeasible_leaf_count": 346, "newly_excluded_retained_leaf_count": 3,
                   "complete_count_row_count": 7, "retained_full_count_column_count": [7, 8, 10],
                   "hand_proof_sha256": manifest["hand_proof_sha256"],
                   "historical_manifest_metadata_independent_execution_audit_complete": False,
                   "historical_partial_hand_proof_status_preserved": True,
                   "all_full_leaf_bytes_and_ordered_columns_verified": True,
                   "terminal_hand_certificate_copied_without_mathematical_recomputation": {
                       "full_ten_type_counts": [[22, 0, 17, 0, 10, 5, 4, 0, 1, 0], [22, 0, 17, 0, 12, 4, 2, 0, 2, 0]],
                       "type22_count": 17, "type86_count_lower_bound": 4, "complete_negative_neighbor_count_domain": [4, 5],
                       "five_neighbor_remainder_capacity": 10, "five_neighbor_remainder_count": 12,
                       "four_neighbor_type86_capacity": 2}})


def check16(inputs, baseline):
    inputs.check(HAND16 + "_closure_manifest.json", HAND16_MANIFEST_SHA)
    manifest = inputs.json(HAND16 + "_closure_manifest.json")
    assert manifest["format"] == "source16-accepted-hand-closure-metadata-v1" and manifest["source_id"] == 16
    flags(manifest, ["metadata_only", "inherited_status_fields_preserved_without_relabeling", "metadata_complete"])
    for name in ("mathematical_recomputation_performed", "producer_or_helper_or_old_auditor_imported"):
        assert manifest[name] is False
    inputs.check(HAND16 + "_closure_manifest.py", manifest["producer_sha256"])
    assert len(manifest["input_manifest"]) == 16
    for name, item in manifest["input_manifest"].items():
        inputs.check(name, item["sha256"])
        assert len(inputs.read(name)) == item["byte_count"]
    source_identity = manifest["raw_source_identity"]
    original = inputs.json("spectral_general_deletion_result.json")
    enumeration = inputs.json(SOURCE)
    assert source_identity["general_deletion_header"] == {name: value for name, value in original.items() if name != "candidate"}
    raw_source = by_id(original["candidate"])[16]
    assert source_identity["general_deletion_source_candidate"] == raw_source
    assert source_identity["enum_header"] == {name: value for name, value in enumeration.items() if name != "polynomial"}
    assert source_identity["enum_zero_based_polynomial_index"] == 15
    assert source_identity["enum_polynomial_record"] == enumeration["polynomial"][15]
    assert source_identity["enum_matching_method"] == "exact equality of full coefficient array"
    assert source_identity["source_id_anchor"] == "general deletion candidate source_id and ordinary origin"
    parent, checked, identities = inherited_quadratic_scope(inputs, baseline, 16, "spectral_quadratic_field")
    ordinary = ordinary_identity(inputs, baseline, 16, parent["ordinary_record_file"], parent["ordinary_record_sha256"])
    assert source_identity["ordinary_record"] == ordinary
    assert {name: ordinary[name] for name in raw_source if name != "source_id"} == {
        name: value for name, value in raw_source.items() if name != "source_id"}
    assert ordinary["origin"]["original_source_id"] == 16
    assert ordinary["origin"]["source_file"] == "spectral_general_deletion_result.json"
    assert ordinary["origin"]["source_sha256"] == inputs.checked_sha256["spectral_general_deletion_result.json"]
    assert ordinary["F_coefficient"] == enumeration["polynomial"][15]["coefficient"] == baseline["coefficient"][16]
    assert len(ordinary["deck"]) == ordinary["deck_size"] == 243
    for label, filename in (("support", "spectral_projection_support.json"), ("support_audit", "spectral_projection_support_audit.json"),
                            ("quadratic_profile", "spectral_quadratic_field_profile.json"), ("quadratic_frame", "spectral_quadratic_field_frame.json"),
                            ("quadratic_audit", "spectral_quadratic_field_audit.json")):
        document = inputs.json(filename)
        assert manifest["raw_" + label + "_header"] == {name: value for name, value in document.items() if name != "candidate"}
        assert manifest["raw_" + label + "_source_candidate"] == by_id(document["candidate"])[16]
    low_rank_name = "spectral_low_rank_projection_screen_record/source-16.json"
    low_rank = inputs.json(low_rank_name)
    assert manifest["raw_low_rank_record"] == low_rank
    assert low_rank["source_id"] == low_rank["candidate"]["source_id"] == 16
    assert low_rank["complete"] is low_rank["candidate"]["complete"] is True
    assert low_rank["candidate"]["excluded"] is False
    assert len(low_rank["candidate"]["joint_class"]) == 6
    assert low_rank["candidate"]["rationally_feasible_joint_class_index"] == [4, 5]
    support, support_audit = manifest["raw_support_source_candidate"], manifest["raw_support_audit_source_candidate"]
    profile = manifest["raw_quadratic_profile_source_candidate"]
    for copied in (low_rank["candidate"], support, profile):
        assert copied["ordinary_record_file"] == parent["ordinary_record_file"] and copied["ordinary_record_sha256"] == parent["ordinary_record_sha256"]
        assert copied["complete"] is True
    assert support["parent_excluded"] is support_audit["parent_excluded"] is False
    assert support_audit["audit"] == "pass" and support_audit["excluded_projection_branch_count"] == 1
    assert support["projection_branch_count"] == support_audit["projection_branch_count"] == 2
    assert len(support["case"]) == 3
    assert support["case"][0]["family"] == "ordinary" and support["case"][0]["allowed_deletion_index"] == list(range(243))
    assert support["case"][0]["excluded"] is False
    for index, joint_index, rejected in ((1, 4, True), (2, 5, False)):
        case = support["case"][index]
        assert case["family"] == "rank_two" and case["source_file"] == low_rank_name and case["joint_class_index"] == joint_index
        assert case["allowed_deletion_index"] == low_rank["candidate"]["joint_class"][joint_index]["allowed_deletion_index"]
        assert case["excluded"] is rejected
    rejected = [{"support_case_index": 1, "family": "rank_two", "source_file": low_rank_name, "projection_joint_class_index": 4}]
    assert checked["inherited_support_rejected_branch"] == rejected
    projection = {"inherited_branch_index": 0, "support_case_index": 2, "family": "rank_two", "source_file": low_rank_name,
                  "source_sha256": "43a7b060ca0c16ef4a18aa51103ba0e34ba951fb9f9a60043c4c90abb449d507", "projection_joint_class_index": 5}
    allowed = [1, 5, 7, 10, 25, 31, 35, 73, 82, 91, 100, 130, 147, 193, 212]
    expected = [{"inherited_projection_identity": projection, "joint_leaf_index": index, "field_class_index_by_factor": [index],
                 "allowed_deletion_index": domain, "configuration_status": "rationally feasible" if index == 0 else "infeasible"}
                for index, domain in enumerate((allowed, [71, 151]))]
    assert identities == expected
    assert len(parent["branch"]) == len(profile["branch"]) == 1
    branch = parent["branch"][0]
    assert branch["inherited_projection_identity"] == projection
    assert branch["before_field_allowed_deletion_index"] == support["case"][2]["allowed_deletion_index"]
    assert branch["omitted_all_zero_joint_class"] == []
    assert len(branch["leaf"]) == len(manifest["all_inherited_leaf_in_original_order"]) == 2
    assert manifest["retained_leaf_full_allowed_deletion_index"] == parent["retained_union_deletion_index"] == allowed
    assert parent["minimal_polynomial_descending"] == [1, -51, 952, -7146, 3997, 205917, -733590]
    assert parent["quadratic_factor"] == profile["quadratic_factor"] and len(parent["quadratic_factor"]) == 1
    quadratic = parent["quadratic_factor"][0]
    assert quadratic["polynomial_descending"] == [1, -23, 114] and quadratic["discriminant"] == 73
    assert quadratic["simple"] is True and quadratic["degree"] == 2 and quadratic["multiplicity"] == 1
    for saved, leaf in zip(manifest["all_inherited_leaf_in_original_order"], branch["leaf"]):
        assert saved["inherited_projection_identity"] == projection and saved["raw_leaf"] == leaf
        assert len(leaf["full_column_by_allowed_index"]) == len(leaf["allowed_deletion_index"])
        assert all(len(column) == 7 for column in leaf["full_column_by_allowed_index"])
        assert [column[:-1] for column in leaf["full_column_by_allowed_index"]] == [ordinary["deck"][sid] for sid in leaf["allowed_deletion_index"]]
        assert leaf["full_target"] == ["59", "118", "-354", "-664", "157", "324", "0"]
        assert list(map(str, ordinary["target"])) == leaf["full_target"][:-1]
        assert len(saved["ordered_factor_coordinate"]) == len(leaf["factor_frame"]) == 1
        for copied, factor in zip(saved["ordered_factor_coordinate"], leaf["factor_frame"]):
            assert copied == {"factor_position": factor["factor_position"], "field_class_index": factor["field_class_index"],
                              "allowed_deletion_index": leaf["allowed_deletion_index"],
                              "beta_ascending_in_allowed_order": [factor["beta_ascending"][str(sid)] for sid in leaf["allowed_deletion_index"]]}
    assert branch["leaf"][1]["configuration"] == {"status": "infeasible", "certificate": [23, 0, 0, 2, -1, -2, -2], "margin": -776, "iteration": 3}
    proof = manifest["accepted_hand_proof"]
    assert proof["source_id"] == 16 and proof["complete_parent_exclusion"] is True
    assert proof["decision_origin"] == "B28 accepted hand proof and independent full-text audit"
    assert proof["mathematical_program_launch_count_for_hand_proof"] == proof["mathematical_program_cpu_seconds_for_hand_proof"] == 0
    assert proof["new_manifest_is_a_mathematical_checker"] is False
    assert set(proof["proof_files"]) == {HAND16 + suffix for suffix in ("_hand.md", "_hand_audit.md", "_closure.md", "_closure_audit.md")}
    inputs.check_map(proof["proof_files"])
    return family(16, HAND16 + "_closure.md", HAND16 + "_closure_audit.md",
                  {"completion_kind": "complete fifteen-type leaf excluded after the exhaustive integral-lattice reduction by a common projector row parity contradiction",
                   "verified_leaf_identity": identities, "sole_retained_leaf_identity": expected[0],
                   "inherited_support_rejected_branch": rejected, "complete_ordinary_deck_size": 243,
                   "inherited_quadratic_branch_count": 1, "inherited_joint_leaf_count": 2,
                   "inherited_infeasible_leaf_count": 1, "newly_excluded_retained_leaf_count": 1,
                   "complete_count_row_count": 7, "complete_count_column_count": 15,
                   "full_allowed_deletion_index": allowed, "full_column_by_allowed_index": branch["leaf"][0]["full_column_by_allowed_index"],
                   "full_target": branch["leaf"][0]["full_target"],
                   "all_inherited_leaf_in_original_order": manifest["all_inherited_leaf_in_original_order"],
                   "accepted_hand_proof": proof, "frozen_partial_hand_proof_status_preserved": True,
                   "all_raw_headers_source_candidates_and_ordered_field_coordinates_verified": True,
                   "hand_certificate_copied_without_mathematical_recomputation": {
                       "exhausted_lattice_discriminant_squareclass": [1, 2, 3, 6, 7, 14, 21, 42],
                       "sole_lattice_gram_matrix": [[4, -2], [-2, 4]],
                       "lattice_derived_zero_count_deletion_index": [10, 25, 35, 100, 130],
                       "type5_count_lower_bound": 3, "integral_projector_scale_G_M_H": [84, 72, 18],
                       "type5_row_integrality_forced_zero_count_deletion_index": [91, 147],
                       "type5_projector_square_row": "18=n5+n7+n73+n193=6+8n212", "integer_count_contradiction": "n212=3/2"}})


def check_complete_groups(inputs, final_evidence):
    assert ROOT_ACCEPTED_SOURCE_ID == EXPECTED_SOURCE_ID
    groups = FINAL_SINGLETON_GROUPS
    assert set(groups) == {f"source{sid}" for sid in EXPECTED_SOURCE_ID} and all(groups.values())
    required = set().union(*(set(names) for names in groups.values()))
    assert EXPECTED_NEW_EVIDENCE_FILE_COUNT is not None
    assert len(required) == sum(map(len, groups.values())) == EXPECTED_NEW_EVIDENCE_FILE_COUNT
    assert required == set(final_evidence)
    inputs.check_map(final_evidence)
    for sid, prefix, digest in ((3, HAND3, HAND3_MANIFEST_SHA), (891, HAND891, HAND891_MANIFEST_SHA)):
        manifest = inputs.json(prefix + "_manifest.json")
        assert final_evidence[prefix + "_manifest.json"] == digest
        assert set(manifest["proof_artifact_sha256"]) | {prefix + "_manifest.json"} == set(groups[f"source{sid}"])
        assert all(final_evidence[name] == value for name, value in manifest["proof_artifact_sha256"].items())
    manifest36 = inputs.json(HAND36 + "_closure_manifest.json")
    assert final_evidence[HAND36 + "_closure_manifest.json"] == HAND36_MANIFEST_SHA
    assert final_evidence[HAND36 + "_closure_manifest.py"] == manifest36["producer_sha256"]
    assert set(groups["source36"]) == {HAND36 + suffix for suffix in
        ("_hand.md", "_hand_audit.md", "_closure.md", "_closure_audit.md", "_u4_hand.md", "_closure_manifest.py", "_closure_manifest.json")}
    for name in groups["source36"]:
        if name.endswith(".md"):
            assert final_evidence[name] == manifest36["input_file"][name]["sha256"]
            assert len(inputs.read(name)) == manifest36["input_file"][name]["bytes"]
    manifest23 = inputs.json(HAND23 + "_terminal_closure_manifest.json")
    assert final_evidence[HAND23 + "_terminal_closure_manifest.json"] == HAND23_MANIFEST_SHA
    assert final_evidence[HAND23 + "_terminal_closure_manifest.py"] == manifest23["manifest_script_sha256"]
    assert set(manifest23["hand_proof_sha256"]) | {HAND23 + "_terminal_closure_manifest.py", HAND23 + "_terminal_closure_manifest.json"} == set(groups["source23"])
    assert all(final_evidence[name] == digest for name, digest in manifest23["hand_proof_sha256"].items())
    manifest16 = inputs.json(HAND16 + "_closure_manifest.json")
    assert final_evidence[HAND16 + "_closure_manifest.json"] == HAND16_MANIFEST_SHA
    assert final_evidence[HAND16 + "_closure_manifest.py"] == manifest16["producer_sha256"]
    assert set(manifest16["accepted_hand_proof"]["proof_files"]) | {HAND16 + "_closure_manifest.py", HAND16 + "_closure_manifest.json"} == set(groups["source16"])
    assert all(final_evidence[name] == digest for name, digest in manifest16["accepted_hand_proof"]["proof_files"].items())
    return groups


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
    assert len(assigned) == 1711 + len(EXPECTED_SOURCE_ID)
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
    return {"format_version": 1, "frozen_batch": "B28", "summary_complete": True,
            "source_file": SOURCE, "source_sha256": SOURCE_SHA, "source_count": 1718, "source_enumeration_complete": True,
            "baseline_summary_file": BASE, "baseline_summary_sha256": BASE_FILES[BASE],
            "baseline_audit_file": BASE_AUDIT, "baseline_audit_sha256": BASE_FILES[BASE_AUDIT],
            "previous_eighty_four_summary_files_unchanged": True, "baseline_excluded_count": 1711, "baseline_remaining_count": 7,
            "new_method_priority_order": METHOD, "new_excluded_source_id": sorted(raw_union), "new_excluded_count": new_count,
            "raw_new_evidence_source_id": {name: sorted(ids) for name, ids in raw.items()}, "new_method_source_id": {name: sorted(ids) for name, ids in raw.items()},
            "new_evidence_raw_exclusion_count": new_count, "new_evidence_union_count": new_count, "new_evidence_duplicate_count": 0,
            "new_evidence_overlap_source_id": {}, "new_evidence_already_excluded_source_id": [], "new_evidence_already_excluded_count": 0,
            "selected_evidence_already_excluded_source_id": [], "selected_evidence_already_excluded_count": 0,
            "new_evidence_selected_source_id": sorted(selected), "new_evidence_selected_parent_count": new_count,
            "new_evidence_completed_source_id": sorted(completed), "new_evidence_completed_parent_count": new_count,
            "new_evidence_pending_source_id": [], "new_evidence_pending_parent_count": 0, "all_selected_new_evidence_parents_examined": True,
            "new_hand_proof_source_id": EXPECTED_SOURCE_ID, "new_numerical_mathematical_certificate_count": 0,
            "deduplication_rule": "Each accepted complete hand proof excludes one distinct final-B27 survivor; every complete inherited domain and accepted full hand audit is bound",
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
    families = {METHOD[0]: check3(inputs, baseline), METHOD[1]: check16(inputs, baseline), METHOD[2]: check23(inputs, baseline),
                METHOD[3]: check36(inputs, baseline), METHOD[4]: check891(inputs, baseline)}
    result = combine(baseline, families)
    result.update({"scope": "B28 complete-parent union of accepted integral-projector, common-projection and local-discriminant hand exclusions; matrix existence remains unresolved",
                   "root_accepted_source_id": ROOT_ACCEPTED_SOURCE_ID,
                   "fixed_new_evidence_file_sha256": dict(sorted(final_evidence.items())), "complete_evidence_group_file": groups,
                   "family_coverage": {name: value["coverage"] for name, value in families.items()},
                   "whole_parent_completion_gate": "Every counted parent has complete inherited alternative coverage and a frozen accepted full hand audit; no new numerical mathematical proof is claimed",
                   "classification_completion_rule": "All 28 R1 quadratic parents retain their frozen rational norm-frame classification; the final retained source23 is now globally excluded by downstream hand geometry",
                   "inherited_conditional_geometry_input_sha256": baseline["base"]["separate_input_sha256"],
                   "new_conditional_geometry_case_counted_as_global_spectrum_exclusion": False,
                   "excluded_from_union_scope": ["new partial investigations of remaining sources", "conditional local graph exclusions without complete global parent coverage"],
                   "limitation": "Remaining rational counts and projected frames do not construct Seidel matrices; a complete frozen metadata union does not mean the exploration is complete."})
    return result, baseline["snapshot"]


def markdown(result):
    methods = "\n".join(f"| `{name}` | {count} |" for name, count in result["exclusion_method_count"].items())
    groups = "\n".join(f"| `{name}` | {len(files)} |" for name, files in result["complete_evidence_group_file"].items())
    remaining = ", ".join(map(str, result["remaining_source_id"]))
    excluded = ", ".join(map(str, result["new_excluded_source_id"]))
    return f"""# 整数投影与共同几何的冻结谱联合

## 结果

本记录固定 **B28** 的完整 1718 个 general source，继承最终 B27 的 1711 项排除。新增完整父谱排除 `[{excluded}]`，共 **{result['new_excluded_count']}** 项，累计排除 **{result['unconditional_excluded_count']}** 谱，剩余 **{result['remaining_count']}** 谱：`[{remaining}]`。其中 {result['remaining_simple_integer_count']} 谱含简单整数根，{result['remaining_no_simple_integer_count']} 谱无简单整数根。矩阵存在性仍未解决。

完整逐谱系数键、继承状态和新证据归属见 [{PREFIX}.json]({PREFIX}.json)。所有 source ID 都是完整 general 枚举编号；整数子枚举另有独立编号，不能直接互换。

| 排除方法 | 唯一归属谱数 |
| --- | ---: |
{methods}

## 完整父谱证明

本批新增数学全部为手工证明及独立全文手审。联合程序只绑定固定字节、完整类型域、继承分支和已经接受的证明结论，不执行数学验证程序或旧证明重放。

### Source 3

[主证明](spectral_integer_source3_rank_seven_projection.md)、[独立手审](spectral_integer_source3_rank_seven_projection_audit.md) 与[清单](spectral_integer_source3_rank_seven_projection_manifest.json) 覆盖完整十型 ordinary deck、唯一秩一联合类及其完整四型 `[0,3,6,7]`。五行原始计数给出 `(a,102−3a,3a−81,38−a)`，其中 `27≤a≤34`。

实际向量的 Frobenius 框架界要求 `a≤4900/171<29`。另一方面，整数谱投影 `K=40E11` 满足 `0≤K≤40I` 及模五恒等式 `K≡2wwᵀ`。这迫使完整 B、D 主块为一个秩一矩阵，容量上界给出 `nB+nD≤20`，即 `a≥30`，矛盾。证明无需挑选一个计数，也不依赖二维投影分类。

### Source 16

[完整格归约](spectral_quadratic_field_source16_hand.md) 与[前置手审](spectral_quadratic_field_source16_hand_audit.md)，连同[整数投影闭合](spectral_quadratic_field_source16_closure.md) 和[独立闭合审查](spectral_quadratic_field_source16_closure_audit.md)，覆盖一条继承支撑拒绝、一个旧不可行的二型叶以及唯一存留的完整十五型叶。

原七行完整计数和整数秩二投影 `G=84E9` 的格归约穷尽八种判别式平方类，只留下 `2A2`；因此实际 G 为偶整数矩阵，若干零计数由完整归约导出。闭合证明进一步给出 `M=72E11` 和 `H=18E13` 为整数矩阵。完整计数迫使类型 5 至少三个，固定任意一个实际坐标后，整性先排除类型 91、147，再由行奇偶与半正定界把 H 的该行平方和固定为 `6+8n212`。

但投影恒等式要求此值等于 18，迫使整数计数 `n212=3/2`，矛盾。论证覆盖完整剩余格情形，不依赖旧记录的类型 31 根图分类或后续个别计数论证。冻结前置手稿的历史未完成状态保持原文。

### Source 23

[最后叶闭合](spectral_quadratic_field_source23_terminal_closure.md) 及[独立手审](spectral_quadratic_field_source23_terminal_closure_audit.md) 接续六份已冻结的前置手稿。完整继承范围为两分支、349 个叶与一条更早的支撑拒绝；其中 346 叶已有旧排除，三个存留叶的完整域分别有七型、八型、十型。

首叶由完整计数奇偶矛盾排除，次叶由类型 270 的下界六与容量四矛盾排除。最后叶先在完整十型上证明类型 464、295 为零，再对全部余下计数与共同符号约束得到两种必要计数；它们共有十七个类型 22 坐标和至少四个类型 86 坐标。

固定任意类型 86 点，它在类型 22 大块中的负邻点数只能为四或五。五点情形的二元标签容量至多十，与十二个余量坐标矛盾；四点情形的完整四圈投影几何迫使类型 86 至多两个，又与至少四个矛盾。因此最后叶也排除。此前手稿中“尚未排除”的历史状态保持原文，新闭合通过独立证据接续。

### Source 36

[完整八型归约](spectral_integer_source36_hand.md) 及[前置手审](spectral_integer_source36_hand_audit.md)，连同[核心闭合](spectral_integer_source36_closure.md)、[闭合手审](spectral_integer_source36_closure_audit.md)、[四点依赖](spectral_integer_source36_u4_hand.md) 与[清单](spectral_integer_source36_closure_manifest.json)，覆盖完整十七型 ordinary deck 和唯一八型 `[1,3,5,8,9,12,15,16]` 的秩一分支。

完整六行方程、秩二偶整数格与实际坐标同余，先强制两型为零并保留五个必要参数对 `(e,u)=[(0,4),(1,3),(1,4),(2,3),(2,4)]`。闭合逐一覆盖四点核心全部符号、三点核心混合符号、三点核心共同符号，也保留全部尚未固定的 `e′`。

三种情形都迫使完整 A 组的 9 特征投影相同，正交投影容量要求 `a≤21`，而完整计数要求 `a≥25`，矛盾。零计数来自完整手推归约，不来自一个旧有理见证的支撑。

### Source 891

[整数投影与局部判别式证明](spectral_quadratic_field_no_integer_source891_geometry.md)、[独立手审](spectral_quadratic_field_no_integer_source891_geometry_audit.md) 和[清单](spectral_quadratic_field_no_integer_source891_geometry_manifest.json) 覆盖全部三个 B22 叶。两个单型叶沿用旧排除；唯一存留叶完整有十八型，联合程序逐项绑定其八行十八列及二次域数据。

完整计数与非负性要求类型 15 至多三个。实际整数谱投影 `M=45P13` 满足 `M²=45M`；素数五处的正交谱分解迫使二维特征空间的判别式赋值为奇数。一条投影平方行随后要求至少六个类型 15 坐标，矛盾。这里使用完整类型计数与同一个实际投影矩阵。

## 历史分类与冻结范围

R1 阶段的 **28 个完整父谱、十九个阶段排除、九个有理阶段保留** 均不改变。九个阶段保留仍为 `[23,75,79,80,102,129,217,263,1042]`；在下游完整证明后，这九个父谱现在都已全局排除。JSON 保存完整 B27 的覆盖对象和全部逐谱分类标志，历史“有理可行”仍表示该阶段的分类结果。

历史普通可行分类域中的 **353 个无简单整数根谱** 也都已全局排除。剩余 `[38,55]` 均含简单整数根；这些原分类标志没有重新计算。

本批固定证据组如下，组内 manifest 及元数据包装源码本身也绑定其字节：

| 整谱证据组 | 文件数 |
| --- | ---: |
{groups}

输入快照继承 B27 的全部 **2493** 项输入、两份嵌入普通记录和 **84** 份历史 summary，共绑定 **{result['checked_input_file_count']}** 项输入。压缩分类记录只核对原始字节哈希，不解压；所有原始系数键和 1718 个完整候选行分别保存并独立核对。完整清单见 [{PREFIX}_input.json]({PREFIX}_input.json)。B27 的五份 C8 条件几何文件继续按既有输入继承，不增加本批整谱排除。

主生成和独立元数据审计的执行预算及实测计时在最终执行后另行冻结。本记录的所有新排除依赖已接受的完整手证及独立手审，元数据审计不被标记为新数学数值证明。`admissible_deletion_complete=true`、`deletion_complete=false` 的既有含义不变。

剩余谱的部分约束不计入整谱排除。**完整证据联合已经完成；剩余矩阵实现问题仍未解决。**
"""


def expire(signum, frame):
    raise TimeoutError("Bounded B28 metadata union exceeded its approved working CPU deadline")


def main():
    assert FINAL_READINESS_ACCEPTED, "Static preparation only: no B28 summary execution GO has been received"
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
        assert not any(path.exists() for path in (snapshot_path, json_path, markdown_path)), "Refusing to overwrite frozen B28 artifacts"
        assert args.evidence_sha256_file is not None
        final_evidence = json.loads(args.evidence_sha256_file.read_bytes())
        inputs = FrozenInput()
    else:
        assert args.evidence_sha256_file is None
        inputs = FrozenInput(json.loads(snapshot_path.read_bytes()))
        final_evidence = inputs.snapshot["final_evidence_sha256"]
    result, previous_snapshot = assess(inputs, final_evidence)
    snapshot = {"format_version": 1, "frozen_batch": "B28", "scope": result["scope"],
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
