"""Prepare the B27 frozen metadata union; no execution before final root GO.

All seventy-eight historical summary files and the final B26 input snapshot
are immutable. Existing compressed profile bytes are never decompressed.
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
PREFIX = "spectral_exclusion_summary_projector_geometry"
BASE_PREFIX = "spectral_exclusion_summary_last_quadratic"
BASE, BASE_INPUT, BASE_AUDIT = [BASE_PREFIX + suffix for suffix in (".json", "_input.json", "_audit.json")]
BASE_FILES = {
    BASE_PREFIX + ".py": "b40d657a7c249a7f93a69a56123994ac829fc6b8a792f1de2ff18913fd9b3bd0",
    BASE: "d5bd2dca05d671608ce7e7983419a16c25a232bc516a4be1e782d1fb788b50e3",
    BASE_INPUT: "6619fbdc433e6d13975190f32905f39bbd795810177f84e137bd7f268a6ed8b6",
    BASE_PREFIX + ".md": "51016b2cb5f5fa06dd7b208de19fdf8bb6b6bc49d8d406105bf34084e40a53c6",
    BASE_PREFIX + "_audit.py": "75167485462c136ed27813e94d1d3ab9d01f324a4ed35bb7c330cd2fe4f67565",
    BASE_AUDIT: "07e5dc0ba51435a2f17d6420c76a9d9d65b9339f2fd4d577f58a8c21793539fb",
}
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
COUNT1042 = "spectral_source1042_integrality"
HAND1105 = "spectral_quadratic_field_no_integer_source1105_hand"
PAIR80 = "spectral_quadratic_field_pair_support_80_preflight"
GEOM263 = "spectral_quadratic_field_source263"
GEOM25 = "spectral_quadratic_field_no_integer_preflight_source25"
L1_75 = "spectral_source75_rank_one_capacity"
SUPPORT102 = "spectral_quadratic_field_source102"
INTEGER24 = "spectral_integer_source24_hand"
METHOD = ["integer_eigenvector_parity_source24", "quadratic_field_projector_geometry_source25",
          "quadratic_field_eigenvector_l1_source75", "quadratic_field_pair_capacity_source80", "quadratic_field_simple_projector_support_source102",
          "quadratic_field_projector_parity_source263", "quadratic_field_count_integrality_source1042",
          "quadratic_field_eigenvector_adjacency_source1105"]
EXPECTED_SOURCE_ID = [24, 25, 75, 80, 102, 263, 1042, 1105]
EXPECTED_CUT = [{sid} for sid in EXPECTED_SOURCE_ID]
ROOT_ACCEPTED_SOURCE_ID = [24, 25, 75, 80, 102, 263, 1042, 1105]
FINAL_READINESS_ACCEPTED = True
WORKING_CPU_LIMIT = 2.5
UPPER_BOUND_NAVIGATION = "../output/upper-bound.md"
UPPER_BOUND_NAVIGATION_SHA = "277f611f4195cbc7621257657c830ae647c453489d52123e427b655d079d5881"
COUNT1042_MANIFEST_SHA = "8552e206fe27dcea86c9d51149e18ecc121cdeb8b9c8fedb5bedccc8758948cc"
PAIR80_MANIFEST_SHA = "8e8239d58a8e95eb12da3988a1f6f9ce0a9c20adadcd9b0a38a21ac78af735a0"
L1_75_MANIFEST_SHA = "46aa8dc075e6c6824ea2f2e3cad5d053374c133d6e2b13d86b5419c43dd27ec8"
SUPPORT102_MANIFEST_SHA = "fb264a777242a937553724423918006a3c1a9c89b768bda0f43b63f642a598c9"
INTEGER24_MANIFEST_SHA = "504694bc33ea8615c75396de06a5cf87cda5c0b3aa6cd8540b4abc6227548062"
HAND1105_MANIFEST_SHA = "06df304ba151699ac68e03abf286acbbdb7b0098afcb9de9bc9231d28ac8c15d"
FINAL_SINGLETON_GROUPS = {
    "source25": [GEOM25 + suffix for suffix in (".md", ".py", ".json", "_readiness.md", "_execution.md", "_run.log", "_time.txt",
                 "_numeric_audit.py", "_numeric_audit.json", "_numeric_audit_run.log", "_numeric_audit_time.txt", "_theory_audit.md", "_root_theory_audit.md")],
    "source24": [INTEGER24 + ".md", "source24_hand_audit.md", INTEGER24 + "_manifest.json"],
    "source102": [SUPPORT102 + suffix for suffix in ("_hand.md", "_hand_audit.md", "_count_hand_audit.md", "_hand_manifest.json")],
    "source75": [L1_75 + suffix for suffix in ("_hand.md", "_hand_audit.md", "_input.json")],
    "source263": [GEOM263 + suffix for suffix in (".md", ".py", ".json", "_theory_audit.md", "_numeric_audit.py", "_numeric_audit.json")],
    "source80": [PAIR80 + suffix for suffix in (".md", ".py", ".json", "_run.log", "_audit.py", "_audit.json",
                 "_audit_run.log", "_theory_audit.md", "_closure.md", "_manifest.json")],
    "source1042": [COUNT1042 + suffix for suffix in (".py", ".json", "_run.log", "_time.txt", "_audit.py", "_audit.json",
                   "_audit_run.log", "_audit_time.txt", "_hand.md", "_hand_audit.md", "_input.json")],
    "source1105": [HAND1105 + suffix for suffix in (".md", "_audit.md", "_manifest.json")],
}
SEPARATE_INPUT_SHA256 = {
    "local_graph_three_double_k2_mm_c8_closure.md": "1df9c95cf96c61927d0729eb381663c30a390f5dfed8ee91a98e19874b6d04f8",
    "local_graph_three_double_k2_mm_c8_closure_spin_audit.md": "e5bfbe0cd48803625723513286d7e6a60318441f3cf70c1875c9ea28eb7beb0c",
    "local_graph_three_double_k2_mm_c8_closure_middle_audit.md": "9a846b321b455894ce7ee022d001463ea547f11fd5557ba5e133fd6a7c2769ea",
    "local_graph_three_double_k2_mm_c8_closure_a7_audit.md": "0bda3acf3e32db62e5ceedd3e49b76814213e0b0e6d0a0bea00070437a0f9b42",
    "local_graph_three_double_k2_mm_c8_closure_terminal_audit.md": "7fd9eaa3ecdd13ac180a2b2fda5db904adaa9e53caa335cbd82d86a081e0a52f",
}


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
                  "historical_and_current_r1_classification_statuses_distinguished", "pending_parent_status_and_no_exclusion_verified"])
    old_files = dict(audit["previous_seventy_two_file_sha256"])
    assert len(old_files) == 72 and not set(old_files) & set(BASE_FILES)
    old_files.update(BASE_FILES)
    assert len(old_files) == 78
    assert audit["artifact_sha256"] == {name: digest for name, digest in BASE_FILES.items() if name not in (BASE_AUDIT, BASE_PREFIX + "_audit.py")}
    assert audit["audit_script_sha256"] == BASE_FILES[BASE_PREFIX + "_audit.py"]
    inputs.check_map(old_files)
    assert base["input_sha256"] == snapshot["input_sha256"] == audit["input_sha256"]
    assert len(snapshot["input_sha256"]) == base["checked_input_file_count"] == audit["checked_input_file_count"] == 2429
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
    keys = {i: key(value) for i, value in coefficients.items()}
    unique(list(keys.values()))
    all_id = set(keys)
    rows = indexed(base["candidate"], keys)
    assert set(rows) == all_id
    for sid, row in rows.items():
        assert row["F_coefficient_descending"] == coefficients[sid]
    excluded, remaining = unique(base["excluded_source_id"]), unique(base["remaining_source_id"])
    assert len(excluded) == base["unconditional_excluded_count"] == audit["unconditional_excluded_count"] == 1703
    assert len(remaining) == base["remaining_count"] == audit["remaining_count"] == 15
    assert remaining == {3, 16, 23, 24, 25, 36, 38, 55, 75, 80, 102, 263, 891, 1042, 1105}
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
    assert len(remaining & simple) == base["remaining_simple_integer_count"] == 11
    assert len(remaining & no_simple) == base["remaining_no_simple_integer_count"] == 4
    assert len(high_only) == 258 and not high_only & remaining
    assert base["remaining_high_degree_only_count"] == 0 and base["remaining_no_simple_integer_with_simple_quadratic_count"] == 4
    assert base["ordinary_pending_count"] == 0 and base["deletion_complete"] is False
    assert base["new_evidence_pending_source_id"] == []
    r1 = base["r1_quadratic_cumulative_coverage"]
    assert r1 == audit["r1_quadratic_cumulative_coverage"]
    assert r1["completed_parent_count"] == r1["selected_parent_count"] == 28 and r1["pending_parent_count"] == 0
    flags(r1, ["assessment_complete", "independent_audit_complete"])
    assert r1["pending_source_id"] == []
    assert len(r1["norm_frame_excluded_source_id"]) == 19
    assert r1["norm_frame_retained_source_id"] == [23, 75, 79, 80, 102, 129, 217, 263, 1042]
    assert r1["completed_still_globally_remaining_source_id"] == [23, 75, 80, 102, 263, 1042]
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


def family(source_id, source_file, audit_file, audit_kind, coverage):
    return {"selected": {source_id}, "completed": {source_id}, "pending": set(), "excluded": {source_id}, "retained": set(),
            "metadata": {source_id: {"retained_union_deletion_index": []}}, "parent_source_file": {source_id: source_file},
            "coverage": {"source_file": source_file, "audit_file": audit_file, "independent_audit_kind": audit_kind,
                         "selected_source_id": [source_id], "completed_source_id": [source_id], "pending_source_id": [],
                         "excluded_source_id": [source_id], "retained_source_id": [], "assessment_complete": True,
                         "independent_audit_complete": True, "completed_scope_assessment_complete": True,
                         "completed_scope_independent_audit_complete": True, "whole_parent_excluded": True, **coverage}}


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


def check1042(inputs, baseline):
    producer, audit, manifest = [inputs.json(COUNT1042 + suffix) for suffix in (".json", "_audit.json", "_input.json")]
    inputs.check(COUNT1042 + ".py", producer["producer_sha256"])
    inputs.check(COUNT1042 + "_audit.py", audit["auditor_sha256"])
    inputs.check(COUNT1042 + "_input.json", COUNT1042_MANIFEST_SHA)
    inputs.check_map(producer["input_sha256"])
    inputs.check_map(audit["input_sha256"])
    assert len(producer["input_sha256"]) == 4 and len(audit["input_sha256"]) == 6
    assert audit["input_sha256"] == {**producer["input_sha256"], **{COUNT1042 + suffix: inputs.checked_sha256[COUNT1042 + suffix]
                                                                for suffix in (".py", ".json")}}
    for data in (producer, audit):
        flags(data, ["complete", "excluded"])
        assert data["source_id"] == 1042 and data["batch"] == "B27" and data["failure"] is None
        assert data["selected_source_id"] == data["completed_source_id"] == data["excluded_source_id"] == [1042]
        assert data["pending_source_id"] == []
        for name in ("linear_programs_run", "enumeration_run", "classification_run", "old_mathematical_certificates_replayed", "producer_or_helper_imported"):
            assert data[name] is False
    assert audit["audit"] == "pass"
    flags(audit, ["all_producer_output_fields_checked", "independent_binomial_normalization_used", "independent_discriminant_norm_formula_used"])
    assert [audit[name] for name in ("full_matrix_entry_count_checked", "norm_value_count_checked", "raw_h_polynomial_count_checked",
                                   "projector_diagonal_count_checked")] == [128, 16, 16, 16]
    parent, checked, identities = inherited_quadratic_scope(inputs, baseline, 1042, "spectral_quadratic_field_last")
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one", "source_file": "spectral_rank_one_odd.json",
                  "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e", "projection_joint_class_index": 0}
    allowed = [6, 13, 21, 22, 77, 82, 124, 170, 195, 257, 330, 381, 385, 458, 545, 605]
    identity = {"inherited_projection_identity": projection, "joint_leaf_index": 2, "field_class_index_by_factor": [2], "allowed_deletion_index": allowed}
    retained = {**identity, "configuration_status": "rationally feasible"}
    assert len(identities) == 599 and [item for item in identities if item["configuration_status"] == "rationally feasible"] == [retained]
    coverage = {"frozen_batch": "B26", "verified_leaf_count": 599, "previously_excluded_leaf_count": 598, "retained_leaf_count": 1,
                "inherited_leaf": retained, "scope_and_complete_flags_verified": True, "prior_certificates_mathematically_replayed": False}
    assert producer["inherited_coverage"] == audit["inherited_coverage"] == manifest["inherited_leaf_scope"] == coverage
    assert audit["leaf_identity"] == {name: producer["leaf"][name] for name in identity} == identity
    old_leaf, leaf = parent["branch"][0]["leaf"][2], producer["leaf"]
    assert leaf["full_column_by_allowed_index"] == old_leaf["full_column_by_allowed_index"]
    assert list(map(str, leaf["full_target"])) == old_leaf["full_target"] == ["59", "0", "-531", "109", "1113", "-318", "-396", "0"]
    assert len(leaf["full_column_by_allowed_index"]) == 16 and all(len(column) == 8 for column in leaf["full_column_by_allowed_index"])
    old_factor = old_leaf["factor_frame"][0]
    assert leaf["beta_ascending_by_allowed_index"] == [old_factor["beta_ascending"][str(sid)] for sid in allowed]
    for left, right in (("norm_by_allowed_index", "norm_by_allowed_index"),
                        ("positive_norm_row_scale", "positive_row_scale"), ("representative_deletion_index", "representative_deletion_index")):
        assert leaf[left] == old_factor[right]
    assert leaf["norm_factor_descending"] == [1, -23, 114]
    assert leaf["full_ordinary_rows_and_norm_row_reconstructed"] is True
    assert producer["original_spectrum"]["ordinary_F_descending"] == baseline["coefficient"][1042]
    parity = {"modulus": 2, "row_multiplier": [0, 0, 0, 1, 0, 1, 0, 1],
              "column_product": [0, -10, -40, -8, 34, 24, -24, -16, -54, 30, -22, 112, -76, 102, -156, 224],
              "target_product": -209, "column_residue": [0] * 16, "target_residue": 1, "no_integer_solution": True}
    assert producer["parity_certificate"] == audit["parity_certificate"] == parity
    support = producer["support_certificate"]
    assert support == audit["support_certificate"]
    assert support["eigenvalue"] == 13 and support["minimal_derivative_at_eigenvalue"] == 2304
    assert support["projector_trace"] == 1 and support["positive_deletion_index"] == [21, 22, 82, 330, 381]
    assert support["positive_projector_diagonal"] == "1/9" and support["forced_actual_support_count"] == 9
    assert support["principal_seidel_absolute_row_sum_bound"] == 8
    flags(support, ["eigenvalue_exceeds_row_sum_bound", "applies_only_after_new_leaf_restriction"])
    return family(1042, COUNT1042 + ".json", COUNT1042 + "_audit.json", "independent scalar audit and accepted hand proof",
                  {"completion_kind": "complete retained-leaf integer parity and independent simple-projector support contradiction",
                   "verified_leaf_identity": identities, "sole_retained_leaf_identity": retained,
                   "inherited_support_rejected_branch": checked["inherited_support_rejected_branch"], "inherited_coverage": coverage,
                   "complete_count_row_count": 8, "complete_count_column_count": 16,
                   "parity_certificate": parity, "support_certificate": support})


def check1105(inputs, baseline):
    inputs.check(HAND1105 + "_manifest.json", HAND1105_MANIFEST_SHA)
    manifest = inputs.json(HAND1105 + "_manifest.json")
    assert manifest["source_id"] == 1105 and manifest["batch"] == "B27"
    assert manifest["record_kind"] == "metadata-only binding of an independently audited hand proof"
    assert manifest["theory_status"] == "theoryPASS" and manifest["result"] == "whole-parent exclusion"
    assert manifest["whole_parent_excluded"] is True and manifest["global_59_line_problem_claimed_solved"] is False
    assert set(manifest["artifact"]) == {HAND1105 + ".md", HAND1105 + "_audit.md"}
    for collection, size in (("artifact", 2), ("direct_frozen_input", 6)):
        assert len(manifest[collection]) == size
        for name, entry in manifest[collection].items():
            inputs.check(name, entry["sha256"])
            assert len(inputs.read(name)) == entry["byte_count"]
    review = manifest["author_and_review"]
    assert review["proof_author_status"] == "complete hand proof"
    assert review["independent_audit_status"].startswith("theoryPASS;")
    assert review["research_lead_status"] == "PASS after full reading of both bound Markdown artifacts"
    scope = manifest["complete_inherited_scope"]
    flags(scope, ["all_three_leaves_covered"])
    assert scope["uses_parent_union_as_feasibility_domain"] is scope["combines_alternative_leaves"] is False
    assert scope["inherited_branch_count"] == 1 and scope["joint_leaf_count"] == 3
    parent, checked, identities = inherited_quadratic_scope(inputs, baseline, 1105, "spectral_quadratic_field")
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_two",
                  "source_file": "spectral_low_rank_projection_screen_record/source-1105.json",
                  "source_sha256": "e73c437660f028ba800b53fd0d2dca2da3428b5796498b7079542b87228bacad", "projection_joint_class_index": 5}
    allowed = [4, 6, 26, 41, 69, 98, 140, 159]
    expected = [{"inherited_projection_identity": projection, "joint_leaf_index": index, "field_class_index_by_factor": [index],
                 "allowed_deletion_index": domain, "configuration_status": "infeasible" if index else "rationally feasible"}
                for index, domain in enumerate((allowed, [28], [63]))]
    assert identities == expected and scope["inherited_projection_identity"] == projection
    assert scope["before_field_allowed_deletion_index"] == parent["branch"][0]["before_field_allowed_deletion_index"]
    assert scope["omitted_all_zero_joint_class"] == parent["branch"][0]["omitted_all_zero_joint_class"] == []
    assert scope["support_rejected_branch"] == checked["inherited_support_rejected_branch"] == []
    assert len(scope["joint_leaf"]) == 3
    for saved, original in zip(scope["joint_leaf"], expected):
        for name in ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index"):
            assert saved[name] == original[name]
        assert saved["frozen_B22_configuration_status"] == original["configuration_status"]
        assert saved["hand_proof_status"] == "excluded"
    frozen_identity = manifest["copied_frozen_identity"]
    ordinary_identity(inputs, baseline, 1105, frozen_identity["ordinary_record_file"], frozen_identity["ordinary_record_sha256"])
    leaf = parent["branch"][0]["leaf"][0]
    assert leaf["full_target"] == frozen_identity["surviving_leaf_full_target"] == ["59", "0", "-531", "-143", "816", "384", "0"]
    assert leaf["full_column_by_allowed_index"] == [
        [1, 0, -9, -3, 15, 8, 4], [1, 0, -9, -2, 11, 2, 3], [1, 0, -9, -1, 9, 0, -6], [1, 0, -9, -1, 12, 0, 4],
        [1, 0, -9, 0, 9, 2, -23], [1, 0, -9, 0, 15, 2, -3], [1, 0, -9, 2, 9, 0, 38], [1, 0, -9, 3, 8, 0, -48]]
    assert [leaf["factor_frame"][0]["beta_ascending"][str(sid)] for sid in allowed] == [
        ["1", "0"], ["9/2", "-1/4"], ["8", "-1/2"], ["1", "0"],
        ["23/2", "-3/4"], ["-5/2", "1/4"], ["10", "-1/2"], ["15", "-1"]]
    execution = manifest["execution_scope"]
    for name in ("new_mathematical_program_executed", "linear_program_executed", "enumeration_or_graph_search_executed",
                 "symbolic_computation_executed", "compressed_evidence_replayed", "prior_B22_or_B26_file_modified", "bound_proof_or_audit_modified"):
        assert execution[name] is False
    assert execution["new_mathematical_cpu_seconds"] == 0
    return family(1105, HAND1105 + ".md", HAND1105 + "_audit.md", "independent accepted hand proof; no new numerical certificate run",
                  {"completion_kind": "complete three-leaf hand exclusion by count reduction, common field switching and adjacency sums",
                   "verified_leaf_identity": identities, "sole_retained_leaf_identity": expected[0],
                   "inherited_support_rejected_branch": [], "complete_inherited_scope": scope,
                   "complete_count_row_count": 7, "complete_count_column_count": 8,
                   "hand_proof_artifact": manifest["artifact"], "independent_theory_status": "theoryPASS",
                   "new_mathematical_program_executed": False, "numerical_audit_claimed_for_new_hand_proof": False})


def check24(inputs, baseline):
    inputs.check(INTEGER24 + "_manifest.json", INTEGER24_MANIFEST_SHA)
    manifest = inputs.json(INTEGER24 + "_manifest.json")
    assert manifest["source_id"] == 24 and manifest["batch"] == "B27" and manifest["theory_status"] == "theoryPASS"
    assert manifest["whole_parent_excluded"] is True and manifest["global_59_line_problem_claimed_solved"] is False
    assert set(manifest["artifact"]) == {INTEGER24 + ".md", "source24_hand_audit.md"}
    for collection, size in (("artifact", 2), ("direct_frozen_input", 6)):
        assert len(manifest[collection]) == size
        for name, entry in manifest[collection].items():
            inputs.check(name, entry["sha256"])
            assert len(inputs.read(name)) == entry["byte_count"]
    assert manifest["author_and_review"]["independent_audit_status"].startswith("theoryPASS after full reading")
    assert "whole source 24 formally accepted for B27" in manifest["author_and_review"]["research_lead_status"]
    scope, identity = manifest["complete_inherited_scope"], manifest["copied_frozen_identity"]
    flags(scope, ["general_source_id_is_one_based", "all_five_explicit_and_three_omitted_branches_covered",
                  "ordinary_case_is_not_an_alternative_to_rank_one_constraints"])
    assert scope["general_source_array_index"] == 23 and scope["uses_count_witness_support_as_domain"] is scope["combines_alternative_branches"] is False
    assert identity["spectrum_key"] == baseline["keys"][24] and identity["F_coefficient_descending"] == baseline["coefficient"][24]
    ordinary = ordinary_identity(inputs, baseline, 24, identity["ordinary_record_file"], identity["ordinary_record_sha256"])
    assert len(ordinary["deck"]) == scope["ordinary_deck_size"] == 31
    general, audit, support, support_audit = [by_id(inputs.json(name)["candidate"])[24] for name in
        ("spectral_rank_one_general.json", "spectral_rank_one_general_audit.json", "spectral_projection_support.json", "spectral_projection_support_audit.json")]
    assert general["record_file"] == audit["record_file"] == identity["ordinary_record_file"]
    assert general["record_sha256"] == audit["record_sha256"] == identity["ordinary_record_sha256"]
    assert general["simple_integer_eigenvalue"] == audit["simple_integer_eigenvalue"] == scope["simple_integer_eigenvalue_order"] == [14, 5]
    assert general["excluded"] is audit["excluded"] is False
    assert len(general["joint_class"]) == audit["joint_branch_count"] == scope["explicit_joint_class_count"] == 5
    assert audit["verified_farkas_count"] == 4 and audit["verified_rational_witness_count"] == 1
    assert general["rationally_feasible_joint_class_index"] == [3]
    for index, (old, saved) in enumerate(zip(general["joint_class"], scope["explicit_joint_class"])):
        assert saved["joint_class_index"] == index
        for name in ("squarefree_class_by_simple_eigenvalue", "allowed_deletion_index"):
            assert saved[name] == old[name]
        assert saved["frozen_configuration_status"] == old["configuration"]["status"]
        assert saved["hand_proof_status"] == "excluded"
    assert audit["zero_trace_omitted_cartesian_branch_count"] == scope["zero_trace_omitted_cartesian_branch_count"] == 3
    assert len(scope["zero_trace_omitted_cartesian_branch"]) == 3
    for saved, squarefree in zip(scope["zero_trace_omitted_cartesian_branch"], ([3, 5], [3, 10], [3, 30])):
        assert saved["squarefree_class_by_simple_eigenvalue"] == squarefree and saved["allowed_deletion_index"] == [1]
        assert saved["hand_proof_status"] == "excluded"
    assert support["complete"] is True and support_audit["audit"] == "pass"
    assert len(support["case"]) == 2 and support["projection_branch_count"] == support_audit["projection_branch_count"] == 1
    assert support["case"][0]["excluded"] is support["case"][1]["excluded"] is False
    allowed = [1, 2, 16, 24]
    assert scope["retained_full_allowed_deletion_index"] == general["joint_class"][3]["allowed_deletion_index"] == support["case"][1]["allowed_deletion_index"] == allowed
    assert scope["retained_projection_identity_before_hand_proof"] == {"support_case_index": 1, "family": "rank_one",
        "source_file": "spectral_rank_one_general.json", "source_sha256": "81e61946830d3d701c0328512bdc55fa0eae8e313a73f820b21d801e394b2eef",
        "projection_joint_class_index": 3}
    assert identity["retained_full_column_by_allowed_index"] == [ordinary["deck"][sid] for sid in allowed]
    assert identity["retained_full_target"] == ordinary["target"] == [59, 177, -236, -486, 396]
    projectors = {item["eigenvalue"]: item for item in general["root"]}
    assert projectors[14]["positive_rank_one_trace"] == 513 and projectors[5]["positive_rank_one_trace"] == 4320
    assert [projectors[14]["diagonal"][sid] for sid in allowed] == [27, 3, 3, 75]
    assert [projectors[5]["diagonal"][sid] for sid in allowed] == [0, 96, 384, 384]
    proof = manifest["copied_hand_proof_result"]
    assert proof["complete_count_matrix_shape"] == [5, 4] and proof["complete_count_matrix_rank"] == 3 and proof["full_affine_dimension"] == 1
    assert proof["affine_base_point"] == proof["nonnegative_count_forced"] == [14, 45, 0, 0] and proof["affine_direction"] == [-3, 4, -2, 1]
    assert proof["171_P14_diagonal_by_allowed_index"] == [9, 1, 1, 25] and proof["45_P5_diagonal_by_allowed_index"] == [0, 1, 4, 4]
    assert proof["mathematical_fields_copied_from_bound_hand_documents_not_recomputed"] is True
    execution = manifest["execution_scope"]
    for name in ("new_mathematical_program_executed", "linear_program_executed", "enumeration_or_graph_search_executed", "symbolic_computation_executed",
                 "compressed_evidence_replayed", "frozen_old_file_modified", "bound_proof_or_audit_modified"):
        assert execution[name] is False
    assert execution["new_mathematical_cpu_seconds"] == 0
    return family(24, INTEGER24 + ".md", "source24_hand_audit.md", "independent accepted hand proof; no new numerical certificate run",
                  {"completion_kind": "complete rank-one branch coverage, full affine count and odd inner-product contradiction",
                   "complete_inherited_scope": scope, "complete_count_row_count": 5, "complete_count_column_count": 4,
                   "row_rank": 3, "affine_dimension": 1, "copied_hand_proof_result": proof,
                   "independent_theory_status": "theoryPASS", "new_mathematical_program_executed": False,
                   "numerical_audit_claimed_for_new_hand_proof": False})


def check25(inputs, baseline):
    producer, audit = [inputs.json(GEOM25 + suffix) for suffix in (".json", "_numeric_audit.json")]
    inputs.check(GEOM25 + ".py", producer["producer_sha256"])
    inputs.check(GEOM25 + "_numeric_audit.py", audit["auditor_sha256"])
    inputs.check(GEOM25 + ".py", audit["verified_producer_source_sha256"])
    inputs.check(GEOM25 + ".json", audit["verified_producer_output_sha256"])
    flags(producer, ["assessment_complete", "parent_excluded", "complete_incoming_coverage_verified"])
    flags(audit, ["audit_complete", "parent_excluded", "complete_incoming_coverage_verified", "all_saved_certificate_sections_verified",
                 "ade_exhaustion_and_universal_dual_argument_are_bound_hand_dependencies"])
    assert producer["source_id"] == audit["source_id"] == 25 and audit["audit"] == "pass"
    assert producer["failure"] is audit["failure"] is None and producer["independent_audit_complete"] is False
    assert producer["input_sha256"] == audit["verified_input_sha256"] and len(producer["input_sha256"]) == 16
    inputs.check_map(producer["input_sha256"])
    inputs.check_map(producer["theory_dependency_sha256"])
    assert len(producer["theory_dependency_sha256"]) == 3
    parent, checked, identities = inherited_quadratic_scope(inputs, baseline, 25, "spectral_quadratic_field")
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_two",
                  "source_file": "spectral_low_rank_projection_screen_record/source-25.json",
                  "source_sha256": "ccccd03b0bbbc723f6924d4af475360bd092e60def6a5eb69d522f2d230e2efd", "projection_joint_class_index": 2}
    allowed = [0, 3, 26, 35, 78, 80]
    retained = {"inherited_projection_identity": projection, "joint_leaf_index": 0, "field_class_index_by_factor": [0],
                "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}
    assert identities == producer["inherited_leaf_identity"] == audit["verified_leaf_identity"] == [retained]
    assert producer["inherited_projection_identity"] == audit["verified_inherited_projection_identity"] == projection
    assert producer["allowed_deletion_index"] == allowed and producer["ordinary_record_file"] == parent["ordinary_record_file"]
    low_rank = inputs.json(projection["source_file"])
    assert low_rank["complete"] is True and low_rank["source_id"] == 25
    previous = low_rank["candidate"]
    assert previous["complete"] is True and previous["rationally_feasible_joint_class_index"] == [2]
    assert len(previous["joint_class"]) == 3
    old_joint = [{"projection_joint_class_index": index, "allowed_deletion_index": item["allowed_deletion_index"],
                  "configuration_status": item["configuration"]["status"]} for index, item in enumerate(previous["joint_class"])]
    assert old_joint == audit["verified_old_projection_joint_identity"]
    assert [item["allowed_deletion_index"] for item in old_joint] == [[5, 30, 53], [9, 29, 74], allowed]
    assert [item["configuration_status"] for item in old_joint] == ["infeasible", "infeasible", "rationally feasible"]
    certificate, reconstructed = producer["certificate"], audit["reconstructed_certificate"]
    assert set(certificate) == {"spectrum", "field", "count", "deletion80", "projector", "mixed_B", "root_case",
                                "ADE_classification_proof_dependency", "dual_integrality_proof_dependency"}
    assert set(reconstructed) == {"spectrum", "field", "count", "deletion80", "projector", "mixed_B", "root_case", "saved_affine_completeness_certificate"}
    assert certificate["ADE_classification_proof_dependency"] == certificate["dual_integrality_proof_dependency"] == GEOM25 + "_root_theory_audit.md"
    count, counted = certificate["count"], reconstructed["count"]
    leaf = parent["branch"][0]["leaf"][0]
    assert count["full_column"] == leaf["full_column_by_allowed_index"]
    assert [list(map(str, column)) for column in count["full_column"]] == [list(map(str, column)) for column in reconstructed["field"]["full_columns"]]
    assert [list(map(str, row)) for row in zip(*count["full_column"])] == [list(map(str, row)) for row in counted["full_rows"]]
    assert list(map(str, count["full_target"])) == counted["full_target"] == leaf["full_target"] == ["59", "118", "-413", "-502", "576", "0"]
    assert len(count["full_column"]) == 6 and all(len(column) == 6 for column in count["full_column"])
    for left, right in (("affine_origin", "origin"), ("affine_direction_d", "direction_d"), ("affine_direction_e", "direction_e")):
        assert list(map(str, count[left])) == counted[right]
    assert count["affine_origin"] == [24, 30, 4, 0, 0, 1]
    assert count["affine_direction_d"] == [3, -3, -1, 1, 0, 0] and count["affine_direction_e"] == [8, -6, -3, 0, 1, 0]
    assert count["original_row_multiplier_n80"] == counted["multiplier"] == ["29/97", "0", "0", "5/97", "14/873", "2/291"]
    assert counted["multiplier_columns"] == ["0", "0", "0", "0", "0", "1"] and counted["multiplier_target"] == "1"
    assert count["integer_parameter_domain"] == "e in {0,1}; 0 <= d <= 4-3e"
    affine = reconstructed["saved_affine_completeness_certificate"]
    assert affine["rank"] == count["rank"] == 4 and affine["pivot_column"] == count["pivot_column"] == [0, 1, 2, 5]
    assert affine["free_column"] == [3, 4] and affine["new_elimination_performed"] is False
    assert affine["left_transform"] == count["left_transform"] and affine["rref"] == count["rref"]
    field, verified_field = certificate["field"], reconstructed["field"]
    assert field["beta_ascending"] == [verified_field["beta_ascending"][str(sid)] for sid in allowed]
    assert field["beta_ascending"] == [leaf["factor_frame"][0]["beta_ascending"][str(sid)] for sid in allowed]
    for left, right in (("norm", "signed_norm"), ("weighted_kernel", "kernel"), ("weighted_trace_metric", "weighted_metric"),
                        ("reference_trace_weight_ascending", "reference_weight"), ("m_prime_mod_q_ascending", "minimal_derivative_mod_q")):
        assert field[left] == verified_field[right]
    assert field["fixed_upper_triangle_entry_count"] == verified_field["verified_upper_triangle_entry_count"] == 21
    assert field["h_mod_q_ascending"] == [verified_field["h_mod_q_ascending"][str(sid)] for sid in allowed]
    assert field["h_descending"] == [list(reversed(list(map(str, verified_field["h_ascending"][str(sid)])))) for sid in allowed]
    deletion, verified_deletion = certificate["deletion80"], reconstructed["deletion80"]
    for left, right in (("g_type_value", "g_value"), ("g_squared_norm", "g_norm_squared"), ("w_type_value", "w_value"),
                        ("w_squared_norm", "w_norm_squared"), ("w_sum", "w_sum")):
        assert deletion[left] == verified_deletion[right]
    assert deletion["g_squared_norm"] == verified_deletion["Gg80"] == "83"
    assert deletion["w_squared_norm"] == "40" and deletion["w_sum"] == "-32"
    assert deletion["e1_degree"] == "14" and deletion["e1_lower_neighbor_weight"] == "-15" and deletion["e1_required_neighbor_weight"] == "-20"
    for left, right in (("P11_diagonal", "P11"), ("P13_diagonal", "P13"), ("Z_diagonal", "Z"), ("R_diagonal", "R"), ("Q_diagonal", "Q_diagonal")):
        assert certificate["projector"][left] == reconstructed["projector"][right]
    mixed, verified_mixed = certificate["mixed_B"], reconstructed["mixed_B"]
    for left, right in (("C_B_nonedge_R", "C_B_nonedge"), ("C_B_edge_R", "C_B_edge"), ("mixed_B_R", "B_B_value"),
                        ("forbidden_Z", "forbidden_Z"), ("root_integer_off_diagonal_value", "root_allowed_integer_entry")):
        assert mixed[left] == verified_mixed[right]
    assert mixed["mixed_B_R"] == "-2/9" and mixed["Z_T_polynomial_denominator"] == 16 and mixed["Z_common_denominator_bound"] == 4
    roots = {row["name"]: row for row in certificate["root_case"]}
    audited_roots = {row["name"]: row for row in reconstructed["root_case"]}
    assert set(roots) == set(audited_roots) == {"A4+A1", "A2+A2+A1"} and len(certificate["root_case"]) == len(reconstructed["root_case"]) == 2
    for name, root in roots.items():
        checked_root = audited_roots[name]
        for field_name in ("ambient_metric_diagonal", "gram", "multiplicity", "name", "probe", "rank", "root_height", "V", "M_B_probe"):
            assert root[field_name] == checked_root[field_name]
        for left, right in (("root_ambient_coordinate", "root"), ("V_dot_probe", "V_probe"), ("V_squared_norm", "V_norm_squared"),
                            ("probe_squared_norm", "probe_norm_squared"), ("A_second_moment_on_probe", "probe_second_moment")):
            assert root[left] == checked_root[right]
        assert root["rank"] == 5 and root["multiplicity"] == [4, 4, 4, 4, 2] and checked_root["total_root_count"] == 18
        assert checked_root["exhaustion_proof_dependency"] == {"file": GEOM25 + "_root_theory_audit.md",
            "sha256": "5123d8ac6e764970c5f393a5f108f0b9160af7084dafe3bfee0b80717350e6cc"}
    assert roots["A2+A2+A1"]["allowed_A1_coordinate"] == audited_roots["A2+A2+A1"]["contradiction"]["allowed_z_from_bound_hand_proof"] == [-1, 0, 2]
    assert roots["A2+A2+A1"]["integer_count_equation"] == {"coefficient": 6, "target": 40, "target_mod_coefficient": 4}
    assert audited_roots["A2+A2+A1"]["contradiction"]["six_times_n2"] == "40" and audited_roots["A2+A2+A1"]["contradiction"]["integer_solution"] is False
    assert roots["A4+A1"]["forced_integer_square_sum"] == audited_roots["A4+A1"]["contradiction"]["required_integer_square_sum"] == "208/5"
    return family(25, GEOM25 + ".json", GEOM25 + "_numeric_audit.json", "independent scalar audit and accepted complete ADE and dual-integrality hand proof",
                  {"completion_kind": "complete retained-leaf count, distinguished deletion, dyadic projector and two exhausted root-lattice moment contradictions",
                   "verified_leaf_identity": identities, "sole_retained_leaf_identity": retained, "verified_old_projection_joint_identity": old_joint,
                   "inherited_support_rejected_branch": checked["inherited_support_rejected_branch"], "complete_count_row_count": 6, "complete_count_column_count": 6,
                   "row_rank": 4, "affine_dimension": 2, "original_row_multiplier_n80": count["original_row_multiplier_n80"],
                   "affine_origin": count["affine_origin"], "affine_direction_d": count["affine_direction_d"], "affine_direction_e": count["affine_direction_e"],
                   "distinguished_deletion_certificate": deletion, "dyadic_certificate": mixed, "audited_root_case": reconstructed["root_case"],
                   "hand_theory_dependency_sha256": producer["theory_dependency_sha256"], "ADE_exhaustion_and_dual_integrality_are_hand_dependencies": True,
                   "historical_producer_independent_audit_complete": False})


def check80(inputs, baseline):
    producer, audit, manifest = [inputs.json(PAIR80 + suffix) for suffix in (".json", "_audit.json", "_manifest.json")]
    inputs.check(PAIR80 + ".py", producer["producer_sha256"])
    inputs.check(PAIR80 + "_audit.py", audit["audit_program_sha256"])
    inputs.check(PAIR80 + ".json", audit["producer_json_sha256"])
    flags(producer, ["assessment_complete", "producer_certificate_complete", "complete_inherited_source_scope_verified",
                     "complete_sole_retained_leaf_verified", "complete_leaf_projector_capacity_contradiction_verified"])
    flags(audit, ["audit_complete", "assessment_complete", "parent_excluded", "complete_inherited_source_scope_verified",
                 "complete_sole_retained_leaf_verified", "complete_frozen_producer_output_compared", "full_affine_space_verified"])
    assert producer["source_id"] == audit["source_id"] == 80 and audit["status"] == "pass"
    assert producer["independent_audit_complete"] is False and producer["source_exclusion_pending_independent_audit"] is True
    assert producer["verified_input_sha256"] == audit["verified_input_sha256"] and len(producer["verified_input_sha256"]) == 6
    inputs.check_map(producer["verified_input_sha256"])
    parent, checked, identities = inherited_quadratic_scope(inputs, baseline, 80, "spectral_quadratic_field_tail")
    projection = {"inherited_branch_index": 2, "support_case_index": 3, "family": "rank_one", "source_file": "spectral_rank_one_odd.json",
                  "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e", "projection_joint_class_index": 2}
    allowed = [0, 7, 13, 117, 123, 190, 205, 379]
    retained = {"inherited_projection_identity": projection, "joint_leaf_index": 0, "field_class_index_by_factor": [0],
                "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}
    assert identities == producer["old_joint_leaf_identity_and_status"] == audit["verified_prior_leaf_identity"]
    assert len(identities) == producer["old_joint_leaf_count"] == manifest["incoming_joint_leaf_count"] == 281
    assert producer["old_infeasible_joint_leaf_count"] == manifest["incoming_infeasible_joint_leaf_count"] == 280
    assert [row for row in identities if row["configuration_status"] == "rationally feasible"] == [retained]
    assert producer["retained_leaf_identity"] == audit["retained_leaf_identity"] == retained
    assert producer["old_support_rejected_branch"] == checked["inherited_support_rejected_branch"] == []
    assert [len(branch["leaf"]) for branch in parent["branch"]] == audit["verified_inherited_branch_leaf_count"] == [71, 85, 54, 71]
    assert producer["allowed_deletion_index"] == audit["allowed_deletion_index"] == allowed
    leaf = parent["branch"][2]["leaf"][0]
    for name in ("full_count_target", "scaled_norm_row", "beta_ascending_by_type", "row_rank", "augmented_rank",
                 "rref_augmented_matrix", "affine_free_type_order", "affine_constant_in_allowed_order", "characteristic_polynomial_descending",
                 "minimal_polynomial_descending", "raw_y_parent_descending",
                 "raw_characteristic_derivative_quotient_ascending", "raw_h_ascending_by_type", "raw_h_mod_q_ascending_by_type",
                 "rational_projector_diagonal_by_eigenvalue"):
        assert producer[name] == audit[name]
    assert producer["full_count_matrix"] == [list(map(str, row)) for row in audit["full_count_matrix"]]
    assert producer["chi_over_minimal_polynomial_descending"] == list(map(str, audit["chi_over_minimal_polynomial_descending"]))
    assert producer["full_count_target"] == leaf["full_target"] and len(producer["full_count_target"]) == 7
    assert [list(row) for row in zip(*producer["full_count_matrix"])] == [list(map(str, row)) for row in leaf["full_column_by_allowed_index"]]
    assert len(producer["full_count_matrix"]) == 7 and all(len(row) == 8 for row in producer["full_count_matrix"])
    assert producer["row_rank"] == producer["augmented_rank"] == 5 and producer["affine_dimension"] == 3
    assert producer["affine_coefficient_in_allowed_order"] == [list(map(str, row)) for row in zip(*audit["affine_direction_in_parameter_order"])]
    count, audited_count = producer["integer_row_certificate"], audit["count_certificate"]
    for left, right in (("full_seven_row_multiplier", "row_multiplier"), ("column_evaluation_in_allowed_order", "column_product"),
                        ("target_evaluation", "target_product"), ("normalization_divisor", "normalization_divisor")):
        assert count[left] == audited_count[right]
    assert count["full_seven_row_multiplier"] == [45, 0, 0, 3, 4, -1, 1]
    assert count["normalized_count_identity"] == "n117+n190+n379=5"
    assert producer["required_special_count"] == str(audited_count["required_total_type117_type190_type379"]) == str(manifest["required_special_count"]) == "5"
    pairs = [[117, 117], [190, 190], [379, 379], [117, 190], [190, 379]]
    assert producer["approved_type_pair"] == manifest["approved_type_pair"] == pairs
    assert producer["five_approved_kernel_value"] == audit["selected_kernel_pair"]
    assert [row["type_pair"] for row in audit["selected_kernel_pair"]] == pairs and audit["selected_kernel_pair_count"] == 5
    assert [row["value"] for row in audit["selected_kernel_pair"]] == ["19/7", "27/14", "13/7", "15/7", "12/7"]
    capacity = audit["capacity_certificate"]
    assert producer["global_capacity"] == {"n117": 2, "n190_per_axis_sign": 2, "n190": 4, "n379_per_axis_sign": 1, "n379": 2}
    assert capacity["global_type117"]["integer_capacity"] == 2
    assert capacity["global_type190_per_sign"]["integer_class_capacity"] == 2 and capacity["global_type190_per_sign"]["global_capacity"] == 4
    assert capacity["global_type379_per_sign"]["integer_class_capacity"] == 1 and capacity["global_type379_per_sign"]["global_capacity"] == 2
    assert [row["upper_bound"] for row in producer["exhaustive_occurrence_case_bound"]] == capacity["case_upper_bound"] == [4, 4, 4, 3]
    assert producer["maximum_special_count_from_projectors"] == capacity["maximum_total_type117_type190_type379"] == manifest["maximum_special_count_from_projectors"] == 4
    assert producer["coexistence_117_190"]["P13_saturated_entry"] == capacity["pair117_190"]["P13_inner_product"] == "-4/63"
    assert producer["coexistence_117_190"]["P13_vector_ratio_190_to_117"] == capacity["pair117_190"]["forced_vector_ratio"] == "-1/2"
    assert producer["coexistence_117_190"]["weighted_P11_block_I_J_epsilon_coefficients"] == ["4", "-3/2", "-1/2"]
    assert capacity["saturated_type190_P11_block"]["coexistence_capacity_type190"] == producer["coexistence_117_190"]["n190_cap"] == 2
    assert capacity["pair190_379"]["coexistence_capacity_type190"] == producer["coexistence_190_379"]["n190_cap"] == 2
    assert capacity["pair190_379"]["coexistence_capacity_type379"] == producer["coexistence_190_379"]["n379_cap"] == 1
    return family(80, PAIR80 + ".json", PAIR80 + "_audit.json", "independent scalar audit and accepted hand proof",
                  {"completion_kind": "complete retained-leaf count and five prescribed projector-pair capacity contradiction",
                   "verified_leaf_identity": identities, "sole_retained_leaf_identity": retained,
                   "inherited_support_rejected_branch": [], "inherited_joint_leaf_count": 281, "inherited_infeasible_joint_leaf_count": 280,
                   "complete_count_row_count": 7, "complete_count_column_count": 8, "row_rank": 5, "affine_dimension": 3,
                   "integer_row_certificate": count, "selected_kernel_pair": audit["selected_kernel_pair"], "capacity_certificate": capacity,
                   "required_special_count": 5, "maximum_special_count": 4,
                   "historical_producer_independent_audit_complete": False,
                   "historical_producer_source_exclusion_pending_independent_audit": True})


def check75(inputs, baseline):
    inputs.check(L1_75 + "_input.json", L1_75_MANIFEST_SHA)
    manifest = inputs.json(L1_75 + "_input.json")
    flags(manifest, ["manifest_complete", "independent_hand_audit_complete"])
    assert manifest["frozen_batch"] == "B27" and manifest["frozen_group"] == "source75_rank_one_capacity"
    assert manifest["selected_source_id"] == manifest["completed_source_id"] == manifest["new_excluded_source_id"] == [75]
    assert manifest["pending_source_id"] == [] and manifest["independent_hand_audit"] == "pass"
    for name in ("new_mathematical_program_required", "mathematical_program_prepared_or_executed", "mathematical_program_run_during_manifest_creation",
                 "old_mathematical_certificates_replayed", "count_witness_support_pruning_used"):
        assert manifest[name] is False
    assert manifest["mathematical_call_count"] == 0
    inputs.check_map(manifest["new_artifact_sha256"])
    inputs.check_map(manifest["direct_input_sha256"])
    assert len(manifest["direct_input_sha256"]) == manifest["direct_input_file_count"] == 6
    assert set(manifest["new_artifact_sha256"]) == {L1_75 + suffix for suffix in ("_hand.md", "_hand_audit.md")}
    assert set(manifest["new_artifact_byte_length"]) == set(manifest["new_artifact_sha256"])
    for name, size in manifest["new_artifact_byte_length"].items():
        assert len(inputs.read(name)) == size
    parent, checked, identities = inherited_quadratic_scope(inputs, baseline, 75, "spectral_quadratic_field_remaining")
    incoming = manifest["inherited_coverage"]
    assert incoming["ordinary_record_file"] == parent["ordinary_record_file"] and incoming["ordinary_record_sha256"] == parent["ordinary_record_sha256"]
    ordinary = ordinary_identity(inputs, baseline, 75, incoming["ordinary_record_file"], incoming["ordinary_record_sha256"])
    assert len(ordinary["deck"]) == incoming["ordinary_deletion_type_count"] == 174
    assert incoming["support_rejected_branch"] == checked["inherited_support_rejected_branch"]
    assert len(incoming["support_rejected_branch"]) == 3 and incoming["old_rank_one_joint_class_index"] == list(range(6))
    assert len(parent["branch"]) == len(incoming["verified_inherited_branch"]) == 3
    for saved, verified in zip(incoming["verified_inherited_branch"], checked["verified_inherited_branch"]):
        assert saved == {name: verified[name] for name in saved}
    assert [len(branch["leaf"]) for branch in parent["branch"]] == [48, 50, 44]
    assert len(identities) == incoming["verified_joint_leaf_count"] == 142
    assert incoming["previously_excluded_joint_leaf_count"] == 141 and incoming["retained_joint_leaf_count"] == 1
    assert incoming["previous_certificate_statuses_read_without_mathematical_replay"] is True
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one", "source_file": "spectral_rank_one_odd.json",
                  "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e", "projection_joint_class_index": 0}
    allowed = [0, 4, 8, 21, 31, 44, 54, 63, 65, 86, 131, 136, 165]
    retained = {"inherited_projection_identity": projection, "joint_leaf_index": 0, "field_class_index_by_factor": [0],
                "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}
    assert [row for row in identities if row["configuration_status"] == "rationally feasible"] == [retained]
    binding = manifest["complete_leaf_binding"]
    assert binding["source_id"] == 75
    for name in ("inherited_projection_identity", "joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index"):
        assert binding[name] == retained[name]
    leaf = parent["branch"][0]["leaf"][0]
    for name in ("full_column_by_allowed_index", "full_target", "factor_frame"):
        assert binding[name] == leaf[name]
    assert binding["full_row_count"] == 8 and binding["allowed_column_count"] == 13
    assert len(leaf["full_column_by_allowed_index"]) == 13 and all(len(column) == 8 for column in leaf["full_column_by_allowed_index"])
    assert binding["fields_copied_from_frozen_frame_without_new_mathematical_check"] is True
    old_rank_one = by_id(inputs.json("spectral_rank_one_odd.json")["candidate"])[75]
    assert len(old_rank_one["joint_class"]) == 6 and old_rank_one["simple_integer_eigenvalue"] == [15]
    old_projector = old_rank_one["root"][0]
    projector = manifest["projector_metadata_binding"]
    for name in ("eigenvalue", "positive_rank_one_trace"):
        assert projector[name] == old_projector[name]
    assert projector["minimal_polynomial_derivative"] == old_projector["minimal_polynomial_derivative"] == -7680
    assert projector["positive_rank_one_diagonal_by_allowed_index"] == [old_projector["diagonal"][sid] for sid in allowed]
    assert projector["hand_verified_absolute_coordinate_weight"] == [0, 0, 1, 2, 0, 2, 3, 0, 3, 1, 1, 0, 2]
    certificate = manifest["hand_certificate"]
    assert certificate == {"first_row_multiplier": [198, 0, 0, -14, -6, -8, 2, -1], "first_target_product": 836,
                           "second_row_multiplier": [467, 0, 0, -43, -13, -11, -2, 1], "second_target_product": 190,
                           "common_divisor": 19, "absolute_coordinate_sum_upper_bound": 44, "type_65_count_lower_bound": 10,
                           "type_65_coordinate_magnitude": 3, "eigenvector_equation_left_hand_side": 45,
                           "triangle_inequality_right_hand_side_upper_bound": 41, "arithmetic_verified_by_independent_hand_proof_only": True}
    return family(75, L1_75 + "_hand.md", L1_75 + "_hand_audit.md", "independent accepted hand proof; no new numerical certificate run",
                  {"completion_kind": "complete retained-leaf count certificates and rank-one eigenvector absolute-sum contradiction",
                   "verified_leaf_identity": identities, "sole_retained_leaf_identity": retained,
                   "inherited_support_rejected_branch": incoming["support_rejected_branch"], "inherited_coverage": incoming,
                   "complete_count_row_count": 8, "complete_count_column_count": 13,
                   "projector_metadata_binding": projector, "hand_certificate": certificate,
                   "independent_theory_status": "pass", "new_mathematical_program_executed": False,
                   "numerical_audit_claimed_for_new_hand_proof": False})


def check102(inputs, baseline):
    inputs.check(SUPPORT102 + "_hand_manifest.json", SUPPORT102_MANIFEST_SHA)
    manifest = inputs.json(SUPPORT102 + "_hand_manifest.json")
    assert manifest["source_id"] == 102 and manifest["theory_status"] == "theoryPASS"
    assert manifest["whole_parent_excluded"] is True and manifest["global_59_line_problem_claimed_solved"] is False
    assert set(manifest["artifact"]) == {SUPPORT102 + suffix for suffix in ("_hand.md", "_hand_audit.md", "_count_hand_audit.md")}
    for collection, size in (("artifact", 3), ("direct_frozen_input", 11)):
        assert len(manifest[collection]) == size
        for name, entry in manifest[collection].items():
            inputs.check(name, entry["sha256"])
            assert len(inputs.read(name)) == entry["byte_count"]
    review = manifest["author_and_review"]
    assert review["proof_author_status"] == "final main and both independent audit documents read in full"
    assert review["independent_projector_audit_status"].startswith("theoryPASS:")
    assert review["independent_count_audit_status"].startswith("theoryPASS:")
    parent, checked, identities = inherited_quadratic_scope(inputs, baseline, 102, "spectral_quadratic_field_extension_tail")
    scope = manifest["complete_inherited_scope"]
    assert scope["verified_inherited_branch"] == checked["verified_inherited_branch"]
    assert scope["inherited_support_rejected_branch"] == checked["inherited_support_rejected_branch"]
    assert len(identities) == scope["verified_joint_leaf_count"] == 83
    assert scope["retained_leaf_count"] == 1 and scope["previously_infeasible_leaf_count"] == 82
    assert [len(branch["leaf"]) for branch in parent["branch"]] == [46, 37]
    assert len(scope["inherited_support_rejected_branch"]) == 1
    for name in ("uses_count_witness_support_as_domain", "uses_parent_union_as_feasibility_domain", "combines_alternative_leaves"):
        assert scope[name] is False
    projection = {"inherited_branch_index": 1, "support_case_index": 2, "family": "rank_one", "source_file": "spectral_rank_one_odd.json",
                  "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e", "projection_joint_class_index": 46}
    allowed = [0, 11, 78, 107, 125, 322, 389, 411, 467, 726, 845, 984]
    retained = {"inherited_projection_identity": projection, "joint_leaf_index": 0, "field_class_index_by_factor": [0],
                "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}
    assert [row for row in identities if row["configuration_status"] == "rationally feasible"] == [retained]
    assert scope["retained_projection_identity"] == projection and scope["retained_joint_leaf_index"] == 0
    assert scope["retained_field_class_index_by_factor"] == [0] and scope["retained_allowed_deletion_index"] == allowed
    frozen = manifest["copied_frozen_identity"]
    ordinary = ordinary_identity(inputs, baseline, 102, frozen["ordinary_record_file"], frozen["ordinary_record_sha256"])
    assert len(ordinary["deck"]) == frozen["ordinary_deck_size"] == 1039
    leaf = parent["branch"][1]["leaf"][0]
    assert frozen["retained_full_column_by_allowed_index"] == leaf["full_column_by_allowed_index"]
    assert frozen["retained_full_target"] == leaf["full_target"] == ["59", "-59", "-590", "360", "1375", "-293", "-780", "0"]
    assert len(leaf["full_column_by_allowed_index"]) == 12 and all(len(column) == 8 for column in leaf["full_column_by_allowed_index"])
    old_rank_one = by_id(inputs.json("spectral_rank_one_odd.json")["candidate"])[102]
    assert old_rank_one["minimal_polynomial_descending"] == frozen["minimal_polynomial_descending"]
    projectors = {item["eigenvalue"]: item for item in old_rank_one["root"]}
    p9 = projectors[9]
    assert p9["minimal_polynomial_derivative"] == p9["positive_rank_one_trace"] == 3584
    diagonal = [p9["diagonal"][sid] for sid in allowed]
    assert diagonal == [0, 0, 0, 0, 512, 512, 512, 0, 0, 512, 512, 512]
    result = manifest["hand_proof_result"]
    flags(result, ["projector_argument_alone_suffices_with_inherited_scope", "count_argument_uses_signed_norm_row"])
    assert result["projector_argument_uses_signed_norm_row_within_retained_leaf"] is False
    execution = manifest["execution_scope"]
    for name in ("new_mathematical_program_executed", "linear_program_executed", "enumeration_or_graph_search_executed",
                 "symbolic_computation_executed", "compressed_evidence_replayed", "frozen_old_file_modified", "bound_proof_or_audit_modified_by_manifest_operation"):
        assert execution[name] is False
    assert execution["new_mathematical_cpu_seconds"] == 0
    return family(102, SUPPORT102 + "_hand.md", SUPPORT102 + "_hand_audit.md", "two independent accepted hand proofs; no new numerical certificate run",
                  {"completion_kind": "complete retained-leaf simple-projector support and independent full-count integrality contradictions",
                   "verified_leaf_identity": identities, "sole_retained_leaf_identity": retained, "inherited_support_rejected_branch": scope["inherited_support_rejected_branch"],
                   "complete_inherited_scope": scope, "complete_count_row_count": 8, "complete_count_column_count": 12,
                   "projector9_positive_trace": 3584, "projector9_positive_diagonal_by_allowed_index": diagonal,
                   "projector9_forced_support": 7, "principal_seidel_row_sum_bound": 6, "hand_proof_result": result,
                   "independent_count_audit_file": SUPPORT102 + "_count_hand_audit.md", "independent_theory_status": "theoryPASS",
                   "new_mathematical_program_executed": False, "numerical_audit_claimed_for_new_hand_proof": False})


def check263(inputs, baseline):
    producer, audit = [inputs.json(GEOM263 + suffix) for suffix in (".json", "_numeric_audit.json")]
    inputs.check(GEOM263 + ".py", producer["producer_sha256"])
    inputs.check(GEOM263 + "_numeric_audit.py", audit["auditor_sha256"])
    inputs.check(GEOM263 + "_theory_audit.md", audit["theory_audit_sha256"])
    inputs.check_map(producer["input_sha256"])
    inputs.check_map(audit["input_sha256"])
    inputs.check_map(audit["artifact_sha256"])
    flags(producer, ["complete", "assessment_complete", "source263_excluded", "complete_frozen_incoming_scope_verified"])
    flags(audit, ["audit_complete", "parent_excluded", "source263_excluded", "complete_frozen_incoming_scope_verified",
                 "entire_producer_certificate_compared", "original_F_polynomial_transform_verified", "standard_library_only"])
    assert producer["source_id"] == audit["source_id"] == 263 and audit["audit"] == "pass"
    assert producer["failure"] is audit["failure"] is None and producer["independent_audit_complete"] is False
    assert len(producer["input_sha256"]) == 64 and len(audit["input_sha256"]) == audit["input_count"] == 66
    assert producer["input_sha256"] == audit["verified_incoming_input_sha256"] == producer["certificate"]["binding"]["input_sha256"]
    assert audit["input_sha256"] == {**producer["input_sha256"], **audit["artifact_sha256"]}
    assert set(audit["artifact_sha256"]) == {GEOM263 + ".py", GEOM263 + ".json"}
    parent, checked, identities = inherited_quadratic_scope(inputs, baseline, 263, "spectral_quadratic_field_tail")
    certificate, binding = producer["certificate"], producer["certificate"]["binding"]
    arithmetic = certificate["arithmetic"]
    assert set(arithmetic) == set(audit["verified_producer_certificate_sections"]) == {"polynomial", "count", "quadratic", "projector", "closure"}
    assert binding["incoming_leaf"] == identities and binding["incoming_branch"] == checked["verified_inherited_branch"]
    assert len(identities) == audit["incoming_joint_leaf_count"] == 319 and len(parent["branch"]) == audit["incoming_branch_count"] == 6
    assert audit["inherited_excluded_leaf_count"] == 318 and audit["newly_excluded_leaf_count"] == 1
    projection = {"inherited_branch_index": 4, "support_case_index": 5, "family": "rank_one", "source_file": "spectral_rank_one_odd.json",
                  "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e", "projection_joint_class_index": 11}
    allowed = [0, 1, 32, 57, 75, 83, 148, 229, 363, 605, 696, 755, 926, 1099]
    retained = {"inherited_projection_identity": projection, "joint_leaf_index": 0, "field_class_index_by_factor": [0],
                "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}
    assert binding["retained_leaf_identity"] == audit["verified_retained_leaf_identity"] == retained
    assert [row for row in identities if row["configuration_status"] == "rationally feasible"] == [retained]
    assert certificate["type_order"] == allowed
    flags(binding, ["old_leaf_exclusions_inherited_without_replay", "common_quadratic_switching_theorem_inherited"])
    leaf = parent["branch"][4]["leaf"][0]
    count = arithmetic["count"]
    assert [list(column) for column in zip(*count["rows"])] == [list(map(str, column)) for column in leaf["full_column_by_allowed_index"]]
    assert count["target"] == leaf["full_target"] == ["59", "0", "-590", "78", "1508", "-152", "-768", "0"]
    assert len(count["rows"]) == 8 and all(len(row) == 14 for row in count["rows"]) and audit["full_count_matrix_shape"] == [8, 14]
    assert count["rank"] == "6" and audit["coefficient_rank"] == 6 and count["affine_dimension"] == "8" and audit["affine_dimension"] == 8
    assert count["direct_minor_determinant"] == "24" and audit["count_minor_determinant"] == "24"
    assert count["affine_constant_then_free_coefficient_by_type"] == {
        str(type_id): audit["count_affine_by_variable"][variable] for type_id, variable in zip(allowed, "abcdefghijklmn")}
    assert len(count["direct_row_certificate"]) == 2
    assert [row["target"] for row in count["direct_row_certificate"]] == ["2", "40"]
    projector, closure = arithmetic["projector"], arithmetic["closure"]
    pairs = [[1099, sid] for sid in allowed] + [[32, 32]]
    assert projector["new_weighted_pair_domain"] == [[str(a), str(b)] for a, b in pairs]
    assert [[str(a), str(b), value] for a, b, value in audit["verified_weighted_type_pair"]] == [
        [row["left_type"], row["right_type"], row["weighted_quadratic_entry"]] for row in projector["new_weighted_pair_certificate"]]
    assert audit["verified_weighted_type_pair_count"] == 15 and len(pairs) == 15
    assert audit["verified_beta_square_identity_count"] == 14 and audit["verified_rational_projector_diagonal_count"] == 56
    assert projector["weighted_quadratic_basis"] == audit["weighted_eta_basis_matrix"] == [["2/5", "1/5"], ["1/5", "1/5"]]
    assert closure["type1099_absence"]["conclusion_n"] == "0" and audit["type1099_excluded"] is True
    assert closure["type32_capacity"]["capacity"] == "36" and audit["type32_capacity"] == 36
    final = closure["final_count_reduction"]
    assert final["unique_final_count"] == audit["unique_forced_count_vector"] == ["5", "1", "36", "0", "14", "0", "0", "2", "0", "0", "0", "0", "1", "0"]
    assert final["terminal_parity_row"] == audit["terminal_parity_row"] == ["0", "1", "0", "0", "3", "0", "0", "-2", "0", "0", "0", "0", "0", "0"]
    assert final["terminal_count_dot_product"] == "39" and final["terminal_residue_mod2"] == "1" and audit["terminal_count_residue_mod2"] == "1"
    return family(263, GEOM263 + ".json", GEOM263 + "_numeric_audit.json", "independent scalar audit and accepted hand proof",
                  {"completion_kind": "complete retained-leaf projector capacity, full count reduction and individual-sign parity contradiction",
                   "verified_leaf_identity": identities, "sole_retained_leaf_identity": retained,
                   "inherited_support_rejected_branch": checked["inherited_support_rejected_branch"], "inherited_joint_leaf_count": 319,
                   "inherited_infeasible_joint_leaf_count": 318, "complete_count_row_count": 8, "complete_count_column_count": 14,
                   "row_rank": 6, "affine_dimension": 8, "direct_count_row_certificate": count["direct_row_certificate"],
                   "verified_weighted_type_pair": audit["verified_weighted_type_pair"], "type1099_absence": closure["type1099_absence"],
                   "type32_capacity": closure["type32_capacity"], "final_count_reduction": final,
                   "historical_producer_independent_audit_complete": False})


def check_complete_groups(inputs, final_evidence):
    assert ROOT_ACCEPTED_SOURCE_ID == EXPECTED_SOURCE_ID
    groups = FINAL_SINGLETON_GROUPS
    assert set(groups) == {f"source{sid}" for sid in EXPECTED_SOURCE_ID}
    required = set().union(*(set(names) for names in groups.values()))
    assert len(required) == sum(map(len, groups.values())) == 53
    assert required == set(final_evidence)
    inputs.check_map(final_evidence)
    manifest = inputs.json(COUNT1042 + "_input.json")
    flags(manifest, ["manifest_complete", "independent_scalar_audit_complete", "all_producer_output_fields_independently_checked",
                     "inherited_b26_group_all_physical_bytes_unchanged_verified"])
    assert manifest["new_excluded_source_id"] == manifest["selected_source_id"] == manifest["completed_source_id"] == [1042]
    assert manifest["pending_source_id"] == [] and manifest["independent_hand_audit"] == "pass"
    assert len(manifest["new_artifact_sha256"]) == manifest["new_artifact_count_excluding_manifest"] == 10
    assert set(manifest["new_artifact_sha256"]) | {COUNT1042 + "_input.json"} == set(groups["source1042"])
    assert manifest["new_artifact_count_including_manifest"] == 11
    for name in ("new_artifact_sha256", "scalar_input_sha256", "all_direct_inherited_input_sha256", "inherited_b26_group_sha256"):
        inputs.check_map(manifest[name])
    assert len(manifest["scalar_input_sha256"]) == 4 and len(manifest["all_direct_inherited_input_sha256"]) == 11
    old = inputs.json("spectral_quadratic_field_last_input.json")
    assert manifest["inherited_b26_group_sha256"] == {**old["frozen_new_artifact_sha256"],
        "spectral_quadratic_field_last_input.json": "0ac1128d56211d955a88587310cdd44eebbc94cb0969304b942c5cc2f532f2dd"}
    assert len(manifest["inherited_b26_group_sha256"]) == manifest["inherited_b26_group_file_count"] == 75
    for name, size in manifest["new_artifact_byte_length"].items():
        assert len(inputs.read(name)) == size and final_evidence[name] == manifest["new_artifact_sha256"][name]
    assert set(manifest["new_artifact_byte_length"]) == set(manifest["new_artifact_sha256"])
    assert final_evidence[COUNT1042 + "_input.json"] == COUNT1042_MANIFEST_SHA
    assert final_evidence[HAND1105 + "_manifest.json"] == HAND1105_MANIFEST_SHA
    hand = inputs.json(HAND1105 + "_manifest.json")
    assert all(final_evidence[name] == item["sha256"] for name, item in hand["artifact"].items())
    assert final_evidence[L1_75 + "_input.json"] == L1_75_MANIFEST_SHA
    l1 = inputs.json(L1_75 + "_input.json")
    assert l1["new_artifact_count_excluding_manifest"] == 2 and l1["new_artifact_count_including_manifest"] == 3
    assert set(l1["new_artifact_sha256"]) | {L1_75 + "_input.json"} == set(groups["source75"])
    assert all(final_evidence[name] == digest for name, digest in l1["new_artifact_sha256"].items())
    assert final_evidence[SUPPORT102 + "_hand_manifest.json"] == SUPPORT102_MANIFEST_SHA
    support = inputs.json(SUPPORT102 + "_hand_manifest.json")
    assert set(support["artifact"]) | {SUPPORT102 + "_hand_manifest.json"} == set(groups["source102"])
    assert all(final_evidence[name] == item["sha256"] for name, item in support["artifact"].items())
    assert final_evidence[INTEGER24 + "_manifest.json"] == INTEGER24_MANIFEST_SHA
    integer = inputs.json(INTEGER24 + "_manifest.json")
    assert set(integer["artifact"]) | {INTEGER24 + "_manifest.json"} == set(groups["source24"])
    assert all(final_evidence[name] == item["sha256"] for name, item in integer["artifact"].items())
    pair = inputs.json(PAIR80 + "_manifest.json")
    assert final_evidence[PAIR80 + "_manifest.json"] == PAIR80_MANIFEST_SHA
    flags(pair, ["source_excluded", "producer_and_independent_audit_complete", "independent_theory_review_passed",
                 "root_pre_execution_theory_and_full_producer_static_review_passed", "root_full_final_independent_checker_static_review_passed",
                 "historical_producer_pending_audit_flags_preserved"])
    assert pair["source_id"] == 80 and pair["evidence_batch"] == "B27"
    assert pair["completion_artifact"] == PAIR80 + "_audit.json"
    completion = inputs.json(pair["completion_artifact"])
    assert all(completion[name] == value for name, value in pair["required_completion_field"].items())
    mapping = {row["file"]: row["sha256"] for row in pair["file"]}
    assert len(mapping) == len(pair["file"]) == 9 and set(mapping) | {PAIR80 + "_manifest.json"} == set(groups["source80"])
    inputs.check_map(mapping)
    for row in pair["file"]:
        assert len(inputs.read(row["file"])) == row["byte_count"] and final_evidence[row["file"]] == row["sha256"]
    return groups


def combine(baseline, families):
    raw = {name: value["excluded"] for name, value in families.items()}
    assert list(families) == METHOD and list(raw.values()) == EXPECTED_CUT
    raw_union = set.union(*raw.values())
    assert raw_union == set(ROOT_ACCEPTED_SOURCE_ID) and len(raw_union) == sum(map(len, raw.values())) == 8
    assert raw_union <= baseline["remaining"]
    selected = set.union(*(value["selected"] for value in families.values()))
    completed = set.union(*(value["completed"] for value in families.values()))
    pending = set.union(*(value["pending"] for value in families.values()))
    assert selected == completed == raw_union and len(selected) == 8 and pending == set()
    assigned, remaining = baseline["excluded"] | raw_union, baseline["remaining"] - raw_union
    assert len(assigned) == 1711 and remaining == {3, 16, 23, 36, 38, 55, 891}
    assert {24, 75, 80, 102, 263, 1042} <= baseline["simple"] and {25, 1105} <= baseline["no_simple"]
    assert len(remaining & baseline["simple"]) == 5 and len(remaining & baseline["no_simple"]) == 2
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
    assert cumulative["completed_still_globally_remaining_source_id"] == [23]
    assert cumulative["norm_frame_retained_but_globally_excluded_source_id"] == [75, 79, 80, 102, 129, 217, 263, 1042]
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
            row[name + "_status"] = "excluded" if sid in value["excluded"] else "outside-selected-scope"
            row[name + "_parent_complete"] = sid in value["completed"]
            row[name + "_parent_independently_audited"] = sid in value["completed"]
            row[name + "_pending"] = False
            if sid in value["completed"]:
                row[name + "_source_file"] = value["parent_source_file"][sid]
                row[name + "_retained_union_deletion_index"] = []
        candidate.append(row)
    return {"format_version": 1, "frozen_batch": "B27", "summary_complete": True,
            "source_file": SOURCE, "source_sha256": SOURCE_SHA, "source_count": 1718, "source_enumeration_complete": True,
            "baseline_summary_file": BASE, "baseline_summary_sha256": BASE_FILES[BASE],
            "baseline_audit_file": BASE_AUDIT, "baseline_audit_sha256": BASE_FILES[BASE_AUDIT],
            "previous_seventy_eight_summary_files_unchanged": True, "baseline_excluded_count": 1703, "baseline_remaining_count": 15,
            "new_method_priority_order": METHOD, "new_excluded_source_id": sorted(raw_union), "new_excluded_count": 8,
            "raw_new_evidence_source_id": {name: sorted(ids) for name, ids in raw.items()}, "new_method_source_id": {name: sorted(ids) for name, ids in raw.items()},
            "new_evidence_raw_exclusion_count": 8, "new_evidence_union_count": 8, "new_evidence_duplicate_count": 0,
            "new_evidence_overlap_source_id": {}, "new_evidence_already_excluded_source_id": [], "new_evidence_already_excluded_count": 0,
            "selected_evidence_already_excluded_source_id": [], "selected_evidence_already_excluded_count": 0,
            "new_evidence_selected_source_id": sorted(selected), "new_evidence_selected_parent_count": 8,
            "new_evidence_completed_source_id": sorted(completed), "new_evidence_completed_parent_count": 8,
            "new_evidence_pending_source_id": [], "new_evidence_pending_parent_count": 0, "all_selected_new_evidence_parents_examined": True,
            "deduplication_rule": "All eight complete parent exclusions are mutually disjoint final-B26 survivors; every hand or scalar certificate has an accepted independent complete-scope audit",
            "exclusion_method_count": {name: len(ids) for name, ids in methods.items()}, "method_source_id": {name: sorted(ids) for name, ids in methods.items()},
            "unconditional_excluded_count": len(assigned), "remaining_count": len(remaining), "remaining_ordinary_feasible_count": len(remaining),
            "ordinary_pending_count": 0, "ordinary_completed_count": 1214, "ordinary_excluded_count": 572,
            "ordinary_rationally_feasible_count": 642, "deletion_complete": False, "admissible_deletion_complete": True,
            "simple_integer_classification_domain_count": 642, "simple_integer_spectrum_count": 289, "no_simple_integer_spectrum_count": 353,
            "remaining_simple_integer_count": 5, "remaining_no_simple_integer_count": 2,
            "profile_high_degree_only_source_id": sorted(baseline["high_only"]), "remaining_high_degree_only_count": 0,
            "remaining_high_degree_only_source_id": [], "remaining_no_simple_integer_with_simple_quadratic_count": 2,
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
    inputs.check_map(SEPARATE_INPUT_SHA256)
    assert not set(SEPARATE_INPUT_SHA256) & set(final_evidence)
    families = {METHOD[0]: check24(inputs, baseline), METHOD[1]: check25(inputs, baseline), METHOD[2]: check75(inputs, baseline),
                METHOD[3]: check80(inputs, baseline), METHOD[4]: check102(inputs, baseline), METHOD[5]: check263(inputs, baseline),
                METHOD[6]: check1042(inputs, baseline), METHOD[7]: check1105(inputs, baseline)}
    result = combine(baseline, families)
    result.update({"scope": "B27 complete-parent union of accepted projector geometry, integrality and independently audited hand proofs; matrix existence remains unresolved",
                   "root_accepted_source_id": ROOT_ACCEPTED_SOURCE_ID,
                   "fixed_new_evidence_file_sha256": dict(sorted(final_evidence.items())), "complete_evidence_group_file": groups,
                   "separate_input_sha256": SEPARATE_INPUT_SHA256,
                   "separate_conditional_case": "MM C8 excluded only within the specified geometric branch; no additional global spectrum exclusion",
                   "family_coverage": {name: value["coverage"] for name, value in families.items()},
                   "whole_parent_completion_gate": "Every counted parent has complete inherited alternative coverage and an accepted independent scalar or hand audit; hand-only evidence is identified explicitly",
                   "classification_completion_rule": "All 28 R1 quadratic parents retain their frozen rational norm-frame classification; only downstream global exclusion status changes",
                   "excluded_from_union_scope": ["conditional K2 and K3 geometry", "conditional MM graph exclusions as standalone global spectrum exclusions",
                       "partial source3,16,23,891 investigations and all other evidence outside the fixed B27 proof groups"],
                   "limitation": "Remaining rational counts and projected frames do not construct Seidel matrices; a complete frozen metadata union does not mean the exploration is complete."})
    return result, baseline["snapshot"]


def markdown(result):
    methods = "\n".join(f"| `{name}` | {count} |" for name, count in result["exclusion_method_count"].items())
    groups = "\n".join(f"| `{name}` | {len(files)} |" for name, files in result["complete_evidence_group_file"].items())
    remaining = ", ".join(map(str, result["remaining_source_id"]))
    return f"""# 投影几何与整数计数的冻结谱联合

## 结果

本记录固定 **B27** 的完整 1718 个 general source，继承最终 B26 的 1703 项排除。新增完整父谱排除 **`[24,25,75,80,102,263,1042,1105]`** 共八项；这些谱都是 B26 的存留谱，彼此没有重复归属。累计排除 **1711** 谱，剩余 **7 = 5 含简单整数根 + 2 无简单整数根** 谱：

`[{remaining}]`

完整逐谱系数键、继承状态和新证据归属见 [{PREFIX}.json]({PREFIX}.json)。source ID 一律沿完整 general 谱枚举编号，不与另一个整数谱列表的编号混用。矩阵存在性仍未解决。

| 排除方法 | 唯一归属谱数 |
| --- | ---: |
{methods}

## 完整父谱证据

本批各项先核对完整继承范围，再接入新的独立证明。所有计数域均保留其原始允许类型；零计数若用于后续论证，来自完整方程和非负性。

### Source 24

[完整手证](spectral_integer_source24_hand.md)、[独立手审](source24_hand_audit.md) 和[清单](spectral_integer_source24_hand_manifest.json) 覆盖五个显式秩一联合类及三个因零迹而省略的类。唯一存留域为 `[1,2,16,24]`，完整五行四列系统的实仿射解为 `(14,45,0,0)+d(-3,4,-2,1)`。非负性迫使完整计数 `(14,45,0,0)`。

两个简单特征值为 14 和 5。实际特征向量可以归一化为整数坐标，四十五个 type 2 坐标分别在两向量中都有幅值一，其他实际坐标的乘积为零。因此它们的内积是四十五个符号之和，为奇数；对称矩阵不同特征值的正交性却要求内积为零。该论证及所有分支均经独立手核，没有新增数学程序。

### Source 25

[完整证明](spectral_quadratic_field_no_integer_preflight_source25.md)、[完整理论审查](spectral_quadratic_field_no_integer_preflight_source25_root_theory_audit.md) 和[独立数值审计](spectral_quadratic_field_no_integer_preflight_source25_numeric_audit.json) 覆盖三个旧投影联合类及唯一 B22 存留叶。完整六型 `[0,3,26,35,78,80]` 的六行计数方程迫使 `n80=1`，并给出二参数实仿射空间。

共同二次域切换后，唯一 type 80 坐标对应一条全正的 Seidel 行。删除它得到 58 阶矩阵。图的邻接加权和先排除参数 `e=1`；在 `e=0` 中，投影矩阵条目的二进分母约束排除 `d=0,1,2,3`。剩余 `d=4` 产生十八个根、秩至多五的整 Gram 矩阵。

完整手证穷尽高度四的根格，仅保留 `A4+A1` 与 `A2+A2+A1`。独审核对六个原始列、二十一个指定二次核项及两个固定根代表。根格分类和所有对偶向量的整性论证依赖已接受的完整手审，数值程序没有枚举根格或对偶向量。两个最终矩条件分别要求整数平方和为 `208/5`，或整数计数满足 `6n=40`，均矛盾。[执行记录](spectral_quadratic_field_no_integer_preflight_source25_execution.md) 保留唯一生产与独审的实际计时；历史 `_hand.md` 不属于本项十三份整谱证据。

### Source 75

[手证](spectral_source75_rank_one_capacity_hand.md)、[独立手审](spectral_source75_rank_one_capacity_hand_audit.md) 与[清单](spectral_source75_rank_one_capacity_input.json) 继承 142 个完整二次域叶，其中 141 个已排除。唯一存留叶的完整域有十三型，完整计数系统为八行十三列。

两条原始行乘子证书分别给出简单特征值 15 的实际特征向量绝对值总和 `L≤44`，以及 `n65≥10`。type 65 处的幅值为三，故特征方程要求 `45≤L−3≤41`，矛盾。二十六个列值与两个目标值均经独立手核；没有运行新的数值检查。

### Source 80

[闭合证明](spectral_quadratic_field_pair_support_80_preflight_closure.md)、[独立理论审查](spectral_quadratic_field_pair_support_80_preflight_theory_audit.md) 和[独立数值审计](spectral_quadratic_field_pair_support_80_preflight_audit.json) 覆盖全部 281 个继承叶及唯一八型存留域 `[0,7,13,117,123,190,205,379]`。完整七行八列系统秩五、仿射维数三；原始行乘子 `(45,0,0,3,4,−1,1)` 给出 `n117+n190+n379=5`。

五个指定类型对的投影约束覆盖四种出现情形，容量上界依次为 `[4,4,4,3]`。其最大值四与所需总数五矛盾。新数值审计只核对指定类型对，完整计数空间及既存 281 叶的身份，不执行全类型对扫描或符号配置搜索。

### Source 102

[完整手证](spectral_quadratic_field_source102_hand.md)、[独立投影手审](spectral_quadratic_field_source102_hand_audit.md)、[独立计数手审](spectral_quadratic_field_source102_count_hand_audit.md) 和[清单](spectral_quadratic_field_source102_hand_manifest.json) 覆盖 83 个二次域叶及更早的支撑拒绝。唯一存留叶完整包含十二型，计数矩阵为八行十二列。

在此完整域上，简单特征值 9 的投影对角只能为零或 `1/7`。迹为一迫使恰有七个支持坐标，Seidel 支持主块的每行绝对值和却只有六，与特征值九矛盾。另一个独立手证从完整八行方程得到奇偶与半整数矛盾。两项均为手证，汇总不将其标记为新数值程序的结果。

### Source 263

[完整证明](spectral_quadratic_field_source263.md)、[独立手审](spectral_quadratic_field_source263_theory_audit.md) 和[独立数值审计](spectral_quadratic_field_source263_numeric_audit.json) 覆盖六分支、319 个继承叶，其中 318 个旧叶已经排除。唯一存留域的十四型为 `[0,1,32,57,75,83,148,229,363,605,696,755,926,1099]`，完整八行十四列系统秩六、仿射维数八。

十五个指定加权类型对及投影正交性排除 type 1099，并把 type 32 的容量限制为 36。完整计数方程随后迫使 `(5,1,36,0,14,0,0,2,0,0,0,0,1,0)`。实际坐标符号的终局正交行产生奇数 39，与必要的偶性矛盾。计数零坐标来自这项完整推导。

### Source 1042

[手证](spectral_source1042_integrality_hand.md)、[独立手审](spectral_source1042_integrality_hand_audit.md)、[独立数值审计](spectral_source1042_integrality_audit.json) 和[清单](spectral_source1042_integrality_input.json) 继承 B26 的 599 个叶及其中 598 个旧排除，完整保留唯一存留叶的十六型。

对完整八行十六列矩阵，原始行乘子 `(0,0,0,1,0,1,0,1)` 在十六列上的值全为偶数，在目标上的值却为 `−209`，故不存在整数计数解。另一独立矛盾是简单特征值 13 的投影对角迫使九个支持坐标，而 Seidel 支持主块的每行绝对值和为八。新审计核对 128 个矩阵元素、十六个范数、十六个原始删除多项式及十六个投影对角，没有解压 B26 的压缩分类记录。

### Source 1105

[完整手证](spectral_quadratic_field_no_integer_source1105_hand.md)、[独立手审](spectral_quadratic_field_no_integer_source1105_hand_audit.md) 和[清单](spectral_quadratic_field_no_integer_source1105_hand_manifest.json) 覆盖全部三个 B22 叶。两个单型叶已排除；唯一存留叶完整有八型 `[4,6,26,41,69,98,140,159]`，计数系统为七行八列。

完整计数恒等式排除 type 140，并给出 type 98 的数量至多一。共同二次域切换产生整数坐标向量 `V`，使图的邻接矩阵满足 `TV=16·1−6V`。只有 type 98 的权为负，因此每个邻接和至少为负一；type 69 与 159 所要求的值分别为负二、负八，均不能出现。余下计数又迫使 type 69 至少七个，矛盾。新增证明全部由独立手审覆盖，没有新数值程序。

## R1 阶段与全局状态

B26 完成的 **28 个 R1 父谱、十九个范数帧阶段排除、九个阶段保留** 均保持原状。九个阶段保留为 `[23,75,79,80,102,129,217,263,1042]`。本批的后续完整证明改变全局排除状态；目前其中仅 `[23]` 仍全局存留。

JSON 保存完整 B26 的历史 R1 覆盖对象和逐谱分类标志。source 75、80、102、263、1042 的历史分类仍是有理可行，本批新方法将其全局状态改为排除。这些分类完成标志与矩阵存在性结论保持区分。

## 冻结范围

八个整谱证据组共 **53** 份固定文件，manifest 自身的字节也进入清单：

| 整谱证据组 | 文件数 |
| --- | ---: |
{groups}

另以独立的 `separate_input_sha256` 绑定 [MM 的 C8 条件图闭合](local_graph_three_double_k2_mm_c8_closure.md) 及 [spin](local_graph_three_double_k2_mm_c8_closure_spin_audit.md)、[middle](local_graph_three_double_k2_mm_c8_closure_middle_audit.md)、[A7](local_graph_three_double_k2_mm_c8_closure_a7_audit.md)、[terminal](local_graph_three_double_k2_mm_c8_closure_terminal_audit.md) 四份审查。该条件图排除不增加本批八项全局谱排除。MM 十图现已闭合七图，仍余 `C4+A4`、`C6+A2`、`2C4`；35 个 MM 行及 179 个 K2 行保持原状。

输入快照继承 B26 的 2429 项固定输入、两份嵌入普通生产字节与七十八份历史 summary，共绑定 **{result['checked_input_file_count']}** 项输入。原始压缩记录只核对字节哈希，不解压、不重新分类、不重放旧数学证明。完整输入清单见 [{PREFIX}_input.json]({PREFIX}_input.json)。

成功生成和独立元数据审计各执行一次；此前两次生成尝试在 source 80 的整数与字符串表示比较处退出，没有写入输出或重算数学证书。主生成工作截止为 2.5 CPU 秒、整进程硬上限为三秒，独审工作截止为 1.5 CPU 秒、硬上限为两秒，包括导入与输出。`admissible_deletion_complete=true`、`deletion_complete=false` 的历史含义不变：1214 个同余适用谱完成普通删除，504 个同余排除谱没有删除 deck。

source 3、16、23、891 的部分进展不计入本批排除。source 23 的三个存留叶已闭合两个，尚余一个；条件局部图闭合也不能替代全局谱排除。**本记录只完成固定证据的联合，剩余七谱的矩阵实现问题仍未解决。**
"""


def expire(signum, frame):
    raise TimeoutError("Bounded B27 metadata union exceeded the 2.5 CPU-second working deadline")


def main():
    assert FINAL_READINESS_ACCEPTED, "Static preparation only: no B27 summary execution GO has been received"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-input", action="store_true")
    parser.add_argument("--evidence-sha256-file", type=Path)
    args = parser.parse_args()
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, WORKING_CPU_LIMIT - time.process_time()))
    snapshot_path = WORK / (PREFIX + "_input.json")
    json_path, markdown_path = [WORK / (PREFIX + suffix) for suffix in (".json", ".md")]
    if args.freeze_input:
        assert not any(path.exists() for path in (snapshot_path, json_path, markdown_path)), "Refusing to overwrite frozen B27 artifacts"
        assert args.evidence_sha256_file is not None
        final_evidence = json.loads(args.evidence_sha256_file.read_bytes())
        inputs = FrozenInput()
    else:
        assert args.evidence_sha256_file is None
        inputs = FrozenInput(json.loads(snapshot_path.read_bytes()))
        final_evidence = inputs.snapshot["final_evidence_sha256"]
    result, previous_snapshot = assess(inputs, final_evidence)
    snapshot = {"format_version": 1, "frozen_batch": "B27", "scope": result["scope"],
                "baseline_summary_sha256": BASE_FILES[BASE], "baseline_audit_sha256": BASE_FILES[BASE_AUDIT],
                "final_evidence_sha256": dict(sorted(final_evidence.items())), "new_method_priority_order": METHOD,
                "root_accepted_source_id": ROOT_ACCEPTED_SOURCE_ID, "complete_evidence_group_file": result["complete_evidence_group_file"],
                "embedded_utf8_file": previous_snapshot["embedded_utf8_file"], "input_sha256": dict(sorted(inputs.checked_sha256.items())),
                "external_file": sorted(set(inputs.checked_sha256) - set(previous_snapshot["embedded_utf8_file"])),
                "replay_rule": "Frozen ordinary embedded bytes take precedence; external bytes retain their original hashes; compressed profile parts are only hash-bound; default replay checks frozen outputs without writing"}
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
    print(json.dumps({"summary_complete": True, "new_excluded_source_id": result["new_excluded_source_id"], "new_excluded_count": 8,
                      "unconditional_excluded_count": 1711, "remaining_count": 7, "remaining_simple_integer_count": 5,
                      "remaining_no_simple_integer_count": 2, "r1_quadratic_completed_parent_count": 28,
                      "r1_quadratic_pending_parent_count": 0, "checked_input_file_count": result["checked_input_file_count"],
                      "cpu_seconds_including_import_and_json_markdown_output": time.process_time()}, indent=2))


if __name__ == "__main__":
    main()
