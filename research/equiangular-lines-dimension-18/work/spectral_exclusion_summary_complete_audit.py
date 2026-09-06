"""Independent B30 metadata audit, statically prepared until root GO.

The complete source38 hand-proof group is accepted. This audit binds its full
inherited alternatives without running a producer, mathematical program or decoder.
"""

import time
import hashlib
import json
from pathlib import Path
import resource
import signal


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_complete"
BASE = "spectral_exclusion_summary_final_integer"
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
BASE_FILES = {
    BASE + ".py": "8dadb7cedda23356e1f1f0cdd45e81f661cfceb3c799e2f36bdb8a2a7aa0efb4",
    BASE + ".json": "e8624718aa280f931fe20691d4a40d624639d802d3bba529cd4a1a5f4bd4b741",
    BASE + "_input.json": "478f5d908963ca7967aab4de77dad7d77293d6e23025b370061b24c87b2b3666",
    BASE + ".md": "f55b3865cb7968d02ea1fc37bedced566fd67faad4f3cb63f1ae908253a8e09c",
    BASE + "_audit.py": "e8da13b4224ced8af6eb7a192d68c167e3bf6ec2f9f6eb25c3be0bce0a445f89",
    BASE + "_audit.json": "f85cbdbcc9e7f18b136d917d7af6d1ed4d90bccb63f7fe613442aca3fc698d9f",
}
INTEGER38 = "spectral_integer_source38"
MANIFEST38 = INTEGER38 + "_closure_manifest"
METHOD = ["integer_root_lattice_source38"]
EXPECTED_SOURCE_ID = [38]
ROOT_ACCEPTED_CUT = {38}
FINAL_READINESS_ACCEPTED = True
ARTIFACT = {
    PREFIX + ".py": "59a71525ee47d8113e781532d56b68ac90c92efa23ad6b81cbe2a28a5b256acd",
    PREFIX + ".json": "b376d9b630862c9e36259a5655a38ebe16e0902bd2d9b75c16a944ede7c395d0",
    PREFIX + "_input.json": "8f86b7eff197dc121680e36b69256da6db2c2df0572707ef4f51b4465e4061d2",
    PREFIX + ".md": "1bfe9b5024be38e5558b41fb9e7decbf9be45981665af59532b6a55980b401f7",
}
FINAL_EVIDENCE = {
    INTEGER38 + "_hand.md": "53de53f81227d684ba6b6ede7ef5587ad0cdaaec5cff9e2c607b009b9cc76ef3",
    INTEGER38 + "_hand_audit.md": "83042493580f4d0ddfefdba93228f103ccb3747540e9941dc3b61c406352f1fb",
    INTEGER38 + "_branch0_hand.md": "c57a53db9805d72ef041589e2f3f2d63981ae53786f97b3e7021ce1429970e9f",
    INTEGER38 + "_branch0_hand_audit.md": "a41590f235742fcc087e47fbe2eea45439abebd223f25ccc39f768f5ead7acfc",
    INTEGER38 + "_f2_hand.md": "0ccf4715f4bbe98fc7e6496819d1bc61b19783f20efbd5fda9487c41fbb76b21",
    INTEGER38 + "_f2_hand_audit.md": "b64d62db82e230c592dd7ab270681f85b99a73bc2b11da4cae0a6f182794b625",
    INTEGER38 + "_f0_root_closure.md": "c6dc7e5fb47bb9ec31c527b32519d0384b272a06a2c41a0537e3e75f7849a31e",
    INTEGER38 + "_f0_root_closure_audit.md": "2c0fd659d8a50c4375d9d11c2f13acabafac01bd648270ab7acdd119a017a4d0",
    INTEGER38 + "_f0_root_closure_independent_audit.md": "5e03dd4a6a327a6c718eb0f7b427defc34cfb952ebde3b4fdfbd643926104d29",
    MANIFEST38 + ".py": "e938f7a617c8140ad7c3195dac58db752bc770eef7b5bdffc3f5db2348ea709a",
    MANIFEST38 + ".json": "09a039673fb1f9fa723fee28a711c68e1b269f708eeae48350cd0cc3d70c816d",
}
FINAL_GROUPS = {"source38": [INTEGER38 + suffix for suffix in (
    "_branch0_hand.md", "_branch0_hand_audit.md", "_hand.md", "_hand_audit.md", "_f2_hand.md", "_f2_hand_audit.md",
    "_f0_root_closure.md", "_f0_root_closure_audit.md", "_f0_root_closure_independent_audit.md", "_closure_manifest.py", "_closure_manifest.json")]}
EXPECTED_INPUT_COUNT = 2557
WORKING_CPU_LIMIT = 1.5
CPU_LIMIT = 2
UPPER_BOUND_NAVIGATION = "../output/upper-bound.md"
UPPER_BOUND_NAVIGATION_SHA = "277f611f4195cbc7621257657c830ae647c453489d52123e427b655d079d5881"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(values):
    result = set(values)
    assert len(result) == len(values)
    return result


def indexed(rows):
    result = {row["source_id"]: row for row in rows}
    assert len(result) == len(rows)
    assert all(type(i) is int and 1 <= i <= 1718 for i in result)
    return result


def flags(data, names):
    for name in names:
        assert data[name] is True, name


def selected(original, copied):
    assert set(copied) <= set(original)
    return {name: original[name] for name in copied}


def one_candidate(data, source_id, id_key="source_id"):
    rows = [row for row in data["candidate"] if row[id_key] == source_id]
    assert len(rows) == 1
    return rows[0]


class Inputs:
    def __init__(self, snapshot):
        self.expected = snapshot["input_sha256"]
        self.raw, self.document, self.checked = {}, {}, {}
        self.required = set()
        embedded = snapshot["embedded_utf8_file"]
        assert unique(snapshot["external_file"]) == set(self.expected) - set(embedded)
        for name, item in embedded.items():
            self.raw[name] = item["content"].encode("utf-8")
            assert sha(self.raw[name]) == item["sha256"] == self.expected[name]

    def read(self, name):
        assert name in self.expected and not Path(name).is_absolute()
        if ".." in Path(name).parts:
            assert name == UPPER_BOUND_NAVIGATION and self.expected[name] == UPPER_BOUND_NAVIGATION_SHA
        self.required.add(name)
        if name not in self.raw:
            self.raw[name] = (WORK / name).read_bytes()
        if name not in self.checked:
            self.checked[name] = sha(self.raw[name])
            assert self.checked[name] == self.expected[name], name
        return self.raw[name]

    def get(self, name):
        assert name.endswith(".json"), "Compressed evidence is only byte-bound"
        if name not in self.document:
            self.document[name] = json.loads(self.read(name))
        return self.document[name]

    def bind(self, name, digest):
        assert self.expected[name] == digest, name
        self.read(name)

    def bind_map(self, mapping):
        for name, digest in mapping.items():
            assert self.expected[name] == digest, name
            self.required.add(name)

    def finish(self):
        assert set(self.expected) == self.required, sorted(set(self.expected) ^ self.required)
        for name in self.expected:
            self.read(name)
        assert self.checked == self.expected


def baseline(inputs, result, snapshot):
    inputs.bind_map(BASE_FILES)
    inputs.bind(SOURCE, SOURCE_SHA)
    base, old_input, old_audit = [inputs.get(BASE + suffix) for suffix in (".json", "_input.json", "_audit.json")]
    flags(base, ("summary_complete", "source_enumeration_complete", "admissible_deletion_complete", "r1_quadratic_stage_classification_unchanged",
                 "all_no_simple_integer_classification_spectra_excluded"))
    flags(old_audit, ("audit_complete", "freeze_recommended", "all_1718_coefficient_keys_and_complete_candidate_rows_verified",
                     "all_completed_parent_and_branch_identity_coverage_verified", "all_new_parent_exclusions_have_complete_independent_audit_coverage",
                     "historical_and_current_r1_classification_statuses_distinguished", "pending_parent_status_and_no_exclusion_verified",
                     "hand_only_and_scalar_independent_audit_kinds_distinguished", "r1_quadratic_stage_classification_unchanged",
                     "all_new_exclusions_are_accepted_complete_hand_proofs", "new_hand_proof_metadata_and_numerical_mathematical_verification_distinguished",
                     "all_no_simple_integer_classification_spectra_excluded", "previous_ninety_summary_files_unchanged",
                     "all_source55_original_rank_one_and_support_alternatives_verified", "source38_partial_exclusions_not_counted_as_whole_parent"))
    assert base["source_sha256"] == old_audit["source_sha256"] == result["source_sha256"] == SOURCE_SHA
    assert base["input_sha256"] == old_input["input_sha256"] == old_audit["input_sha256"]
    assert len(old_input["input_sha256"]) == base["checked_input_file_count"] == old_audit["checked_input_file_count"] == 2540
    assert snapshot["embedded_utf8_file"] == old_input["embedded_utf8_file"] and len(snapshot["embedded_utf8_file"]) == 2
    inputs.bind_map(old_input["input_sha256"])
    previous = dict(old_audit["previous_ninety_file_sha256"])
    assert len(previous) == 90 and not set(previous) & set(BASE_FILES)
    previous.update(BASE_FILES)
    assert len(previous) == 96 and not set(previous) & set(snapshot["embedded_utf8_file"])
    inputs.bind_map(previous)
    assert old_audit["artifact_sha256"] == {name: digest for name, digest in BASE_FILES.items() if name not in (BASE + "_audit.py", BASE + "_audit.json")}
    assert old_audit["audit_script_sha256"] == BASE_FILES[BASE + "_audit.py"]
    assert result["previous_ninety_six_summary_files_unchanged"] is True
    assert result["baseline_summary_file"] == BASE + ".json" and result["baseline_audit_file"] == BASE + "_audit.json"
    assert result["baseline_summary_sha256"] == snapshot["baseline_summary_sha256"] == BASE_FILES[BASE + ".json"]
    assert result["baseline_audit_sha256"] == snapshot["baseline_audit_sha256"] == BASE_FILES[BASE + "_audit.json"]
    source = inputs.get(SOURCE)
    assert source["complete"] is True and source["polynomial_count"] == len(source["polynomial"]) == 1718
    coefficients = {i: row["coefficient"] for i, row in enumerate(source["polynomial"], 1)}
    keys = {i: sha(json.dumps(value, separators=(",", ":")).encode()) for i, value in coefficients.items()}
    assert len(unique(list(keys.values()))) == 1718
    old_rows, rows = indexed(base["candidate"]), indexed(result["candidate"])
    assert set(old_rows) == set(rows) == set(coefficients)
    for i in coefficients:
        for row in (old_rows[i], rows[i]):
            assert row["F_coefficient_descending"] == coefficients[i] and row["spectrum_key"] == keys[i]
    excluded, remaining = unique(base["excluded_source_id"]), unique(base["remaining_source_id"])
    assert not excluded & remaining and excluded | remaining == set(coefficients)
    assert len(excluded) == base["unconditional_excluded_count"] == old_audit["unconditional_excluded_count"] == 1717
    assert len(remaining) == base["remaining_count"] == old_audit["remaining_count"] == 1 and remaining == {38}
    assert result["baseline_excluded_count"] == 1717 and result["baseline_remaining_count"] == 1
    methods = {name: unique(ids) for name, ids in base["method_source_id"].items()}
    assert set().union(*methods.values()) == excluded and sum(map(len, methods.values())) == 1717
    for i, row in old_rows.items():
        assert row["remain"] == (i in remaining) and row["exclusion_method"] == [name for name, ids in methods.items() if i in ids]
    r1 = base["r1_quadratic_cumulative_coverage"]
    assert r1 == old_audit["r1_quadratic_cumulative_coverage"]
    flags(r1, ("assessment_complete", "independent_audit_complete"))
    assert r1["selected_parent_count"] == r1["completed_parent_count"] == 28 and r1["pending_parent_count"] == 0
    assert r1["pending_source_id"] == r1["completed_still_globally_remaining_source_id"] == []
    assert len(r1["norm_frame_excluded_source_id"]) == 19
    assert r1["norm_frame_retained_source_id"] == r1["norm_frame_retained_but_globally_excluded_source_id"] == [23, 75, 79, 80, 102, 129, 217, 263, 1042]
    return {"base": base, "old_input": old_input, "previous": previous, "old_rows": old_rows, "rows": rows,
            "coefficients": coefficients, "keys": keys, "methods": methods, "excluded": excluded, "remaining": remaining, "r1": r1}


def ordinary(inputs, base, i, name, digest):
    assert name == base["old_rows"][i]["ordinary_record_file"] and digest == base["old_rows"][i]["ordinary_record_sha256"]
    assert Path(name).stem == base["keys"][i]
    inputs.bind(name, digest)
    data = inputs.get(name)
    assert data["complete"] is True and data["F_coefficient"] == base["coefficients"][i]
    assert data["configuration"]["status"] == "rationally feasible" and data["deck_size"] == len(data["deck"])
    return data


def family(i, source, audit, detail):
    return {"selected": {i}, "completed": {i}, "pending": set(), "excluded": {i}, "retained": set(),
            "metadata": {i: {"retained_union_deletion_index": []}}, "parent_source_file": {i: source},
            "coverage": {"source_file": source, "audit_file": audit,
                         "independent_audit_kind": "accepted complete hand proof and independent full hand audit; metadata binding only",
                         "selected_source_id": [i], "completed_source_id": [i], "pending_source_id": [], "excluded_source_id": [i], "retained_source_id": [],
                         "assessment_complete": True, "independent_audit_complete": True, "completed_scope_assessment_complete": True,
                         "completed_scope_independent_audit_complete": True, "whole_parent_excluded": True,
                         "new_mathematical_program_executed": False, "numerical_audit_claimed_for_new_hand_proof": False, **detail}}


def source38_scope(inputs, base):
    rank_name = "spectral_rank_one_general.json"
    source_map = {
        rank_name: "81e61946830d3d701c0328512bdc55fa0eae8e313a73f820b21d801e394b2eef",
        "spectral_rank_one_general_audit.json": "0784232fbee6a4dad9382ad1fb031a0ec66aa1231573201a2d78fddcf4d7ac22",
        "spectral_rank_one.json": "52fd633d224993a05f651bb711cf25483e8abbcbc9564b9d8cb354ad6376e53a",
        "spectral_rank_one_audit.json": "b5f670a966dd23ca63183c2bda4c0ce5ec1010a19735ce7bde73cb24a605c2ab",
        "spectral_projection_support.json": "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
        "spectral_projection_support_audit.json": "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
    }
    inputs.bind_map(source_map)
    general, general_audit, integer, integer_audit, support_file, support_audit_file = [inputs.get(name) for name in source_map]
    assert general["assessment_complete"] is integer["assessment_complete"] is support_file["complete"] is True
    for data in (general_audit, integer_audit, support_audit_file):
        assert data["audit_complete"] is True
    assert support_audit_file["branch_source_coverage_and_ordinary_index_binding_checked"] is True and support_audit_file["audit"] == "pass"
    rank, rank_audit, support, support_audit = [one_candidate(data, 38) for data in (general, general_audit, support_file, support_audit_file)]
    old_integer, checked_integer = [one_candidate(data, 14, "integer_spectrum_id") for data in (integer, integer_audit)]
    assert old_integer["general_source_id"] == checked_integer["general_source_id"] == 38
    record = ordinary(inputs, base, 38, rank["record_file"], rank["record_sha256"])
    assert rank["record_file"] == "spectral_deletion_resume_record/33436d43cdaea86940378516d1a29f03c4df32cb11db32c39487139e632571c8.json"
    assert rank["record_sha256"] == "ca1e87e594f51d044fc02cb7150a4e8c991a753ed266b80292a31fee6ae86bb6"
    assert record["deck_size"] == rank["deletion_deck_size"] == rank_audit["deletion_deck_size"] == old_integer["deletion_deck_size"] == 186
    assert record["target"] == [59, 177, -177, -729, -216, 288, 112] and record["initial"] == [1, 3, -3]
    assert all(len(column) == 7 and column[:3] == record["initial"] for column in record["deck"])
    assert record["distinct_eigenvalue_count"] == record["eleven_multiplicity"] == 7
    assert record["origin"]["original_source_id"] == 38 and record["spectrum_key"] == base["keys"][38]
    assert rank_audit["record_file"] == rank["record_file"] and rank_audit["record_sha256"] == rank["record_sha256"]
    assert rank["entire_spectrum_integral"] is rank_audit["entire_spectrum_integral"] is True
    assert rank["simple_integer_eigenvalue"] == rank_audit["simple_integer_eigenvalue"] == old_integer["simple_eigenvalue"] == [10, 7, 15]
    assert old_integer["spectrum"] == {"-5": 41, "7": 1, "9": 2, "10": 1, "11": 7, "13": 6, "15": 1}
    assert rank["minimal_polynomial_descending"] == [1, -60, 1415, -15850, 69759, 167320, -2624775, 6756750]
    assert rank["excluded"] is rank_audit["excluded"] is old_integer["excluded"] is checked_integer["excluded"] is False
    assert old_integer["already_excluded_by_deletion_snapshot"] is checked_integer["already_excluded_by_bound_deletion_snapshot"] is False
    assert checked_integer["bound_deletion_status"] == "rationally feasible"
    assert rank["joint_class"] == old_integer["joint_class"]
    assert len(rank["joint_class"]) == old_integer["joint_class_count"] == rank_audit["joint_branch_count"] == checked_integer["joint_branch_count"] == 11
    assert rank["rationally_feasible_joint_class_index"] == old_integer["rationally_feasible_joint_class_index"] == [0, 7]
    counts = {"zero_trace_omitted_cartesian_branch_count": 21, "verified_farkas_count": 9, "verified_farkas_column_count": 37,
              "verified_rational_witness_count": 2, "fractional_rational_witness_count": 0,
              "reconstructed_diagonal_count": 558, "arithmetic_class_rejection_count": 62}
    for name, value in counts.items():
        assert rank_audit[name] == checked_integer[name] == value
    assert len(rank["root"]) == len(old_integer["root"]) == checked_integer["simple_root_count"] == 3
    surviving_squareclass = [[1], [1, 2, 3, 6], [1, 2, 3, 5, 6, 10, 15, 30]]
    for j, (root, copied_root) in enumerate(zip(rank["root"], old_integer["root"])):
        assert copied_root == selected(root, copied_root)
        assert root["eigenvalue"] == [10, 7, 15][j] and root["positive_rank_one_trace"] == [675, 13824, 38400][j]
        assert root["minimal_polynomial_derivative"] == [-675, -13824, 38400][j]
        assert root["projector_matrix_mod_two_is_J"] is (j == 0)
        assert len(root["diagonal"]) == len(root["squarefree_class"]) == 186
        assert [item["squarefree_class"] for item in root["class_status"] if item["discard_reason"] is None] == surviving_squareclass[j]
    assert sum(item["discard_reason"] is not None for root in rank["root"] for item in root["class_status"]) == 62
    full_domain = [
        [0, 3, 14, 25, 28, 41, 42, 74, 87, 98, 105, 154, 169], [0, 42, 55], [0, 8, 33, 42, 61, 91],
        [0, 42, 77, 133], [0, 7, 42, 152], [3, 28, 41, 154], [8, 61, 141],
        [3, 5, 28, 41, 43, 101, 154], [8, 54, 61], [3, 28, 41, 154, 175], [8, 15, 61, 128, 147]]
    tuples = [[1, 1, 1], [1, 1, 5], [1, 1, 6], [1, 1, 10], [1, 1, 15], [1, 2, 1],
              [1, 2, 6], [1, 3, 1], [1, 3, 6], [1, 6, 1], [1, 6, 6]]
    all_joint = []
    for j, joint in enumerate(rank["joint_class"]):
        domain, config = joint["allowed_deletion_index"], joint["configuration"]
        assert unique(domain) <= set(range(186)) and domain == full_domain[j]
        assert joint["squarefree_class_by_simple_eigenvalue"] == tuples[j]
        assert config["status"] == ("rationally feasible" if j in (0, 7) else "infeasible")
        assert set(joint) == {"squarefree_class_by_simple_eigenvalue", "allowed_deletion_index", "configuration"}
        all_joint.append({"source_id": 38, "source_file": rank_name, "source_sha256": source_map[rank_name],
                          "projection_joint_class_index": j, "squarefree_class_by_simple_eigenvalue": joint["squarefree_class_by_simple_eigenvalue"],
                          "allowed_deletion_index": domain, "full_column_by_allowed_index": [record["deck"][i] for i in domain],
                          "full_target": record["target"], "original_configuration": config})
    assert support["complete"] is True and support["parent_excluded"] is support_audit["parent_excluded"] is False
    assert support["ordinary_record_file"] == rank["record_file"] and support["ordinary_record_sha256"] == rank["record_sha256"]
    assert support["deletion_deck_size"] == support_audit["ordinary_deletion_type_count"] == 186
    assert support["projection_branch_count"] == support_audit["projection_branch_count"] == 2 and len(support["case"]) == 3
    assert len(support["factor"]) == support_audit["factor_count"] == 6 and support_audit["audit"] == "pass"
    assert support_audit["excluded_projection_branch_count"] == 0 and support_audit["verified_support_rowspace_witness_count"] == 1
    assert support_audit["unsuccessful_rowspace_searches_not_repeated"] == 8
    assert support["case"][0]["family"] == "ordinary" and support["case"][0]["allowed_deletion_index"] == list(range(186))
    assert all(case["excluded"] is False and all(factor["excluded"] is False for factor in case["factor_support"]) for case in support["case"])
    retained = []
    for b, (j, case) in enumerate(zip((0, 7), support["case"][1:])):
        assert case["family"] == "rank_one" and case["source_file"] == rank_name and case["joint_class_index"] == j
        assert case["allowed_deletion_index"] == full_domain[j]
        retained.append({"source_id": 38, "inherited_branch_index": b, "support_case_index": b + 1, "family": "rank_one",
                         "source_file": rank_name, "source_sha256": source_map[rank_name], "projection_joint_class_index": j,
                         "squarefree_class_by_simple_eigenvalue": tuples[j], "allowed_deletion_index": full_domain[j],
                         "configuration_status": "rationally feasible"})
    return {"ordinary": record, "general_rank_one_parent": rank, "general_rank_one_audit": rank_audit,
            "integer_rank_one_parent": old_integer, "integer_rank_one_audit": checked_integer,
            "projection_support_parent": support, "projection_support_audit": support_audit,
            "complete_original_joint_class": all_joint, "remaining_inherited_branch_identity": retained,
            "inherited_support_rejected_branch": []}


def source38(inputs, base):
    assert ROOT_ACCEPTED_CUT == {38}
    inherited = source38_scope(inputs, base)
    manifest = inputs.get(MANIFEST38 + ".json")
    proof = [INTEGER38 + suffix for suffix in (
        "_branch0_hand.md", "_branch0_hand_audit.md", "_hand.md", "_hand_audit.md", "_f2_hand.md", "_f2_hand_audit.md",
        "_f0_root_closure.md", "_f0_root_closure_audit.md", "_f0_root_closure_independent_audit.md")]
    audit_files = [INTEGER38 + suffix for suffix in (
        "_hand_audit.md", "_branch0_hand_audit.md", "_f2_hand_audit.md", "_f0_root_closure_audit.md", "_f0_root_closure_independent_audit.md")]
    ordinary_name = base["old_rows"][38]["ordinary_record_file"]
    raw_names = [SOURCE, ordinary_name, "spectral_rank_one_general.json", "spectral_rank_one_general_audit.json",
                 "spectral_rank_one.json", "spectral_rank_one_audit.json", "spectral_projection_support.json", "spectral_projection_support_audit.json"]
    expected_input = unique(proof + raw_names + [BASE + suffix for suffix in (".json", "_input.json", "_audit.json")])
    assert len(expected_input) == len(manifest["input_file"]) == 20 and set(manifest["input_file"]) == expected_input
    for name, item in manifest["input_file"].items():
        assert set(item) == {"sha256", "bytes"}
        inputs.bind(name, item["sha256"])
        assert item["bytes"] == len(inputs.read(name))
        if name in proof:
            assert item["sha256"] == FINAL_EVIDENCE[name]
    assert manifest["producer_file"] == MANIFEST38 + ".py"
    assert manifest["producer_sha256"] == FINAL_EVIDENCE[MANIFEST38 + ".py"]
    inputs.bind(manifest["producer_file"], manifest["producer_sha256"])
    assert manifest["format_version"] == 1
    assert manifest["scope"] == "Entire source38 parent: complete inherited branch coverage and accepted hand closure"
    assert manifest["packaging_only"] is True and manifest["mathematical_program_or_proof_replay_run"] is False
    assert manifest["source_id"] == 38 and manifest["integer_spectrum_id_in_accepted_hand_proof"] == 14
    assert manifest["spectrum_key"] == base["keys"][38]
    assert manifest["source_polynomial_record"] == inputs.get(SOURCE)["polynomial"][37]
    assert manifest["upstream_B29"] == {name: base["base"][name] for name in (
        "frozen_batch", "source_file", "source_sha256", "source_count", "source_enumeration_complete", "remaining_count", "remaining_source_id")}
    assert manifest["upstream_parent"] == {name: base["old_rows"][38][name] for name in (
        "source_id", "F_coefficient_descending", "spectrum_key", "status", "remain", "ordinary_deletion_status", "ordinary_deletion_complete",
        "ordinary_record_file", "ordinary_record_sha256", "simple_integer_classification", "simple_integer_rank_one_assessed",
        "projection_support_status", "projection_support_parent_complete", "projection_support_parent_independently_audited")}
    ordinary_record = inherited["ordinary"]
    assert manifest["complete_ordinary_deck"] == {name: ordinary_record[name] for name in (
        "complete", "deck_size", "deck", "target", "initial", "squarefree", "F_coefficient", "distinct_eigenvalue_count",
        "eleven_multiplicity", "spectrum_key", "origin")}
    for target, source in (
        ("rank_one_parent", "general_rank_one_parent"), ("rank_one_saved_audit", "general_rank_one_audit"),
        ("integer_rank_one_parent", "integer_rank_one_parent"), ("integer_rank_one_saved_audit", "integer_rank_one_audit"),
        ("projection_support_saved_audit", "projection_support_audit")):
        assert manifest[target] == inherited[source], target
    support = inherited["projection_support_parent"]
    support_copy = {name: support[name] for name in (
        "source_id", "ordinary_record_file", "ordinary_record_sha256", "deletion_deck_size", "case", "ordinary_support_excluded",
        "projection_branch_count", "all_projection_branches_support_excluded", "parent_excluded", "complete")}
    support_copy["factor_identity"] = [{name: factor[name] for name in (
        "factor_t_descending", "factor_x_descending", "degree", "multiplicity", "rank", "projection_diagonal_denominator",
        "projection_diagonal_functional")} for factor in support["factor"]]
    assert manifest["projection_support_parent"] == support_copy
    assert manifest["omitted_cartesian_coverage"] == {
        "count": 21, "authority": ["spectral_rank_one_general_audit.json", "spectral_rank_one_audit.json"],
        "scope": "Inherited audit count with complete saved root and class-status data", "omitted_branches_reconstructed_by_this_script": False}
    retained = []
    rank = inherited["general_rank_one_parent"]
    for case_index, joint_index in ((1, 0), (2, 7)):
        joint = rank["joint_class"][joint_index]
        allowed = joint["allowed_deletion_index"]
        retained.append({
            "joint_class_index": joint_index, "original_support_case_index": case_index,
            "squareclass_in_simple_root_order": joint["squarefree_class_by_simple_eigenvalue"],
            "allowed_deletion_index": allowed,
            "ordinary_columns_in_allowed_order": [ordinary_record["deck"][i] for i in allowed],
            "complete_ordinary_target": ordinary_record["target"],
            "simple_raw_diagonal_rows": [{
                "eigenvalue": root["eigenvalue"], "positive_rank_one_trace": root["positive_rank_one_trace"],
                "diagonal_in_allowed_order": [root["diagonal"][i] for i in allowed],
                "squareclass_in_allowed_order": [root["squarefree_class"][i] for i in allowed]} for root in rank["root"]]})
    assert manifest["full_retained_branch"] == retained
    closure = {
        "conclusion": "source_38_entire_parent_excluded", "proof_core_file": proof,
        "hand_excluded_joint_class_index": [0, 7], "previous_farkas_excluded_joint_class_index": [1, 2, 3, 4, 5, 6, 8, 9, 10],
        "previous_support_excluded_joint_class_index": [],
        "joint_class_closure": [
            {"joint_class_index": 0, "proof_files": proof[:2], "scope": "Complete original thirteen-type joint class 0"},
            {"joint_class_index": 7, "base_files": proof[2:4], "scope": "Complete original seven-type joint class 7",
             "complete_count_parameter": [0, 1, 2], "parameter_closure": [
                 {"f": 1, "proof_files": proof[2:4], "scope": "Mixed types 41 and 101 force inner product three"},
                 {"f": 2, "proof_files": proof[4:6], "scope": "Complete f=2 count branch and every special-point distribution"},
                 {"f": 0, "proof_files": proof[6:], "scope": "Complete f=0 branch; integer R, B multiplicity, and every ADE rank"}]}],
        "count_witness_support_pruning_used": False, "same_B_fiber_multiplicity_two_used": False,
        "root_lattice_full_rank_assumed": False, "later_E_six_or_444_restriction_used": False,
        "mathematical_verification_performed_by_this_script": False}
    assert manifest["accepted_hand_proof"] == closure
    assert manifest["cpu_limit_seconds_including_import_and_output"] == 1
    assert manifest["working_cpu_limit_seconds_including_import_and_output"] == 0.75
    assert manifest["limitation"] == "Identity and byte binding only; mathematics rests on the frozen hand proofs and audits."
    assert set(manifest) == {
        "format_version", "scope", "packaging_only", "mathematical_program_or_proof_replay_run", "source_id",
        "integer_spectrum_id_in_accepted_hand_proof", "spectrum_key", "source_polynomial_record", "upstream_B29", "upstream_parent",
        "complete_ordinary_deck", "rank_one_parent", "rank_one_saved_audit", "integer_rank_one_parent", "integer_rank_one_saved_audit",
        "omitted_cartesian_coverage", "projection_support_parent", "projection_support_saved_audit", "full_retained_branch",
        "accepted_hand_proof", "input_file", "producer_file", "producer_sha256", "cpu_limit_seconds_including_import_and_output",
        "working_cpu_limit_seconds_including_import_and_output", "limitation"}
    return family(38, MANIFEST38 + ".json", audit_files, {
        "independent_audit_kind": "accepted complete hand-proof group and all corresponding independent full hand audits; metadata binding only",
        "completion_kind": "both complete retained integer rank-one branches excluded by the accepted branch0 proof and complete f=0,1,2 hand closures",
        "integer_spectrum_id": 14, "complete_ordinary_deck_size": 186,
        "complete_count_row_count": 7, "remaining_full_count_column_count": [13, 7],
        "complete_original_joint_class": inherited["complete_original_joint_class"],
        "remaining_inherited_branch_identity": inherited["remaining_inherited_branch_identity"],
        "inherited_support_rejected_branch": [],
        "original_joint_class_count": 11, "inherited_farkas_excluded_joint_class_count": 9,
        "original_rationally_feasible_joint_class_count": 2, "zero_trace_omitted_cartesian_branch_count": 21,
        "arithmetic_class_rejection_count": 62,
        "general_rank_one_saved_audit": inherited["general_rank_one_audit"], "integer_rank_one_saved_audit": inherited["integer_rank_one_audit"],
        "projection_support_saved_audit": inherited["projection_support_audit"], "accepted_hand_proof": closure,
        "full_retained_branch": retained, "omitted_cartesian_coverage": manifest["omitted_cartesian_coverage"],
        "all_raw_joint_configurations_and_complete_root_arrays_bound": True, "old_partial_hand_proof_status_preserved": True,
        "proof_artifact_sha256": {name: FINAL_EVIDENCE[name] for name in proof}})


def complete_groups(inputs, result):
    assert ROOT_ACCEPTED_CUT == set(EXPECTED_SOURCE_ID)
    assert set(FINAL_GROUPS) == {"source38"} and FINAL_GROUPS["source38"]
    assert unique(FINAL_GROUPS["source38"]) == set(FINAL_EVIDENCE)
    assert result["complete_evidence_group_file"] == FINAL_GROUPS
    inputs.bind_map(FINAL_EVIDENCE)


def check_union(result, base, families):
    assert ROOT_ACCEPTED_CUT == {38}
    assert list(families) == METHOD and result["family_coverage"] == {name: data["coverage"] for name, data in families.items()}
    cuts = {name: data["excluded"] for name, data in families.items()}
    assert list(cuts.values()) == [{38}]
    assert ROOT_ACCEPTED_CUT == base["remaining"] and not ROOT_ACCEPTED_CUT & base["excluded"]
    assert all(data["completed"] == data["selected"] == data["excluded"] and not data["pending"] and not data["retained"] for data in families.values())
    excluded, remaining = base["excluded"] | ROOT_ACCEPTED_CUT, base["remaining"] - ROOT_ACCEPTED_CUT
    assert excluded == set(range(1, 1719)) and not remaining
    assert not set(METHOD) & set(base["methods"])
    methods = {**base["methods"], **cuts}
    assert set().union(*methods.values()) == excluded and sum(map(len, methods.values())) == 1718
    old_rows, rows = base["old_rows"], base["rows"]
    simple = {i for i, row in old_rows.items() if row["simple_integer_classification"] == "has-simple-integer-root"}
    no_simple = {i for i, row in old_rows.items() if row["simple_integer_classification"] == "no-simple-integer-root"}
    high = unique(base["base"]["profile_high_degree_only_source_id"])
    assert len(simple) == 289 and len(no_simple) == 353 and not simple & no_simple
    assert base["remaining"] & simple == {38} and not base["remaining"] & no_simple
    assert len(high) == 258 and simple | no_simple <= excluded and high <= excluded
    r1 = base["r1"]
    domain = unique(r1["selected_source_id"])
    norm_cut, norm_retained = unique(r1["norm_frame_excluded_source_id"]), unique(r1["norm_frame_retained_source_id"])
    assert len(domain) == 28 and len(norm_cut) == 19 and len(norm_retained) == 9
    assert not norm_cut & norm_retained and norm_cut | norm_retained == domain and not ROOT_ACCEPTED_CUT & domain
    assert r1["completed_source_id"] == sorted(domain)
    assert result["previous_r1_quadratic_cumulative_coverage"] == result["r1_quadratic_cumulative_coverage"] == r1
    for i in sorted(rows):
        historical = old_rows[i]
        expected = dict(historical)
        expected.update({"previous_summary_file": BASE + ".json", "previous_summary_status": historical["status"],
                         "previous_new_parent_exclusion_evidence": historical.get("new_parent_exclusion_evidence", []),
                         "previous_r1_quadratic_latest_classification_status": historical["r1_quadratic_latest_classification_status"],
                         "previous_r1_quadratic_latest_classification_complete": historical["r1_quadratic_latest_classification_complete"],
                         "exclusion_method": [name for name, ids in methods.items() if i in ids],
                         "new_parent_exclusion_evidence": [name for name, ids in cuts.items() if i in ids],
                         "new_evidence_repeats_baseline_exclusion": False, "status": "excluded", "remain": False})
        for name, data in families.items():
            done = i in data["completed"]
            expected[name + "_status"] = "excluded" if done else "outside-selected-scope"
            expected[name + "_parent_complete"] = done
            expected[name + "_parent_independently_audited"] = done
            expected[name + "_pending"] = False
            if done:
                expected[name + "_source_file"] = data["parent_source_file"][i]
                expected[name + "_retained_union_deletion_index"] = []
        assert rows[i] == expected, i
        assert rows[i]["r1_quadratic_latest_classification_status"] == ("audited-infeasible" if i in norm_cut else "audited-rationally-feasible" if i in domain else "outside-full-domain")
        assert rows[i]["r1_quadratic_latest_classification_complete"] == (i in domain)
    assert [row["source_id"] for row in result["candidate"]] == list(range(1, 1719))
    expected_top = {
        "source_file": SOURCE, "source_sha256": SOURCE_SHA, "source_count": 1718,
        "new_excluded_source_id": [38], "new_excluded_count": 1,
        "raw_new_evidence_source_id": {METHOD[0]: [38]}, "new_method_source_id": {METHOD[0]: [38]},
        "new_evidence_raw_exclusion_count": 1, "new_evidence_union_count": 1, "new_evidence_duplicate_count": 0,
        "new_evidence_overlap_source_id": {}, "new_evidence_already_excluded_source_id": [], "new_evidence_already_excluded_count": 0,
        "selected_evidence_already_excluded_source_id": [], "selected_evidence_already_excluded_count": 0,
        "new_evidence_selected_source_id": [38], "new_evidence_selected_parent_count": 1,
        "new_evidence_completed_source_id": [38], "new_evidence_completed_parent_count": 1,
        "new_evidence_pending_source_id": [], "new_evidence_pending_parent_count": 0,
        "new_hand_proof_source_id": [38], "new_numerical_mathematical_certificate_count": 0,
        "exclusion_method_count": {name: len(ids) for name, ids in methods.items()}, "method_source_id": {name: sorted(ids) for name, ids in methods.items()},
        "unconditional_excluded_count": 1718, "remaining_count": 0, "remaining_ordinary_feasible_count": 0,
        "ordinary_pending_count": 0, "ordinary_completed_count": 1214, "ordinary_excluded_count": 572, "ordinary_rationally_feasible_count": 642,
        "simple_integer_classification_domain_count": 642, "simple_integer_spectrum_count": 289, "no_simple_integer_spectrum_count": 353,
        "remaining_simple_integer_count": 0, "remaining_no_simple_integer_count": 0,
        "remaining_simple_integer_source_id": [], "remaining_no_simple_integer_source_id": [],
        "profile_high_degree_only_source_id": sorted(high), "remaining_high_degree_only_count": 0, "remaining_high_degree_only_source_id": [],
        "remaining_no_simple_integer_with_simple_quadratic_count": 0, "all_no_simple_integer_classification_spectra_excluded": True,
        "all_source_spectra_excluded": True,
        "matrix_existence_status": "nonexistent_for_all_1718_admissible_source_spectra",
        "status_count": {"excluded": 1718}, "excluded_source_id": list(range(1, 1719)), "remaining_source_id": [],
        "scope": "B30 complete-parent union of all 1718 admissible source spectra; accepted whole-source38 hand closure exhausts the final survivor",
        "whole_parent_completion_gate": "Every counted parent has complete inherited alternative coverage and a frozen accepted full hand audit; no new numerical mathematical proof is claimed",
        "classification_completion_rule": "All 28 R1 quadratic parents retain their frozen rational norm-frame classification and remain globally excluded after the B28 downstream hand geometry",
        "excluded_from_union_scope": ["conditional local graph exclusions without complete global parent coverage"],
        "limitation": "All 1718 source spectra are excluded. This metadata union binds accepted mathematical proofs; the general reduction from 59 equiangular lines to this source domain is stated and audited separately.",
    }
    for name, value in expected_top.items():
        assert result[name] == value, name
    flags(result, ("summary_complete", "source_enumeration_complete", "admissible_deletion_complete", "all_selected_new_evidence_parents_examined",
                   "r1_quadratic_stage_classification_unchanged"))
    for name in ("deletion_complete", "inherited_simple_integer_classification_recomputed", "conditional_geometric_cases_counted_as_new_spectra",
                 "lp_or_old_mathematical_verification_rerun", "compressed_profile_decompressed_by_summary",
                 "new_conditional_geometry_case_counted_as_global_spectrum_exclusion"):
        assert result[name] is False
    assert result["inherited_conditional_geometry_input_sha256"] == base["base"]["inherited_conditional_geometry_input_sha256"]
    assert len(result["inherited_conditional_geometry_input_sha256"]) == 5
    return {"methods": methods, "excluded": excluded, "remaining": remaining, "r1": r1}


def run():
    assert FINAL_READINESS_ACCEPTED and ROOT_ACCEPTED_CUT == set(EXPECTED_SOURCE_ID) and EXPECTED_INPUT_COUNT is not None
    assert set(ARTIFACT) == {PREFIX + suffix for suffix in (".py", ".json", "_input.json", ".md")}
    raw = {name: (WORK / name).read_bytes() for name in ARTIFACT}
    assert {name: sha(value) for name, value in raw.items()} == ARTIFACT
    result, snapshot = [json.loads(raw[PREFIX + suffix]) for suffix in (".json", "_input.json")]
    assert result["summary_script_sha256"] == ARTIFACT[PREFIX + ".py"]
    assert result["input_snapshot_file"] == PREFIX + "_input.json" and result["input_snapshot_sha256"] == ARTIFACT[PREFIX + "_input.json"]
    assert result["input_sha256"] == snapshot["input_sha256"] and len(snapshot["input_sha256"]) == result["checked_input_file_count"] == EXPECTED_INPUT_COUNT
    assert result["fixed_new_evidence_file_sha256"] == snapshot["final_evidence_sha256"] == FINAL_EVIDENCE
    assert result["new_method_priority_order"] == snapshot["new_method_priority_order"] == METHOD
    assert result["root_accepted_source_id"] == snapshot["root_accepted_source_id"] == EXPECTED_SOURCE_ID
    assert result["complete_evidence_group_file"] == snapshot["complete_evidence_group_file"]
    assert result["format_version"] == snapshot["format_version"] == 1 and result["frozen_batch"] == snapshot["frozen_batch"] == "B30"
    assert result["scope"] == snapshot["scope"] and not set(ARTIFACT) & set(snapshot["input_sha256"])
    inputs = Inputs(snapshot)
    base = baseline(inputs, result, snapshot)
    complete_groups(inputs, result)
    families = {METHOD[0]: source38(inputs, base)}
    checked = check_union(result, base, families)
    inputs.finish()
    return {"format_version": 1, "frozen_batch": "B30", "audit_complete": True, "freeze_recommended": True,
            "source_file": SOURCE, "source_sha256": SOURCE_SHA, "source_count": 1718,
            "artifact_sha256": ARTIFACT, "input_sha256": inputs.checked, "checked_input_file_count": len(inputs.checked),
            "previous_ninety_six_file_sha256": base["previous"], "previous_ninety_six_summary_files_unchanged": True,
            "fixed_new_evidence_file_sha256": FINAL_EVIDENCE, "complete_evidence_group_file": FINAL_GROUPS,
            "inherited_conditional_geometry_input_sha256": result["inherited_conditional_geometry_input_sha256"],
            "new_conditional_geometry_case_counted_as_global_spectrum_exclusion": False,
            "root_accepted_source_id": [38], "new_excluded_source_id": [38], "new_excluded_count": 1,
            "unconditional_excluded_count": 1718, "remaining_count": 0, "remaining_source_id": [],
            "remaining_simple_integer_count": 0, "remaining_no_simple_integer_count": 0,
            "all_no_simple_integer_classification_spectra_excluded": True, "all_source_spectra_excluded": True,
            "matrix_existence_status": "nonexistent_for_all_1718_admissible_source_spectra",
            "new_evidence_selected_parent_count": 1, "new_evidence_completed_parent_count": 1,
            "new_evidence_pending_parent_count": 0, "new_evidence_pending_source_id": [],
            "all_1718_coefficient_keys_and_complete_candidate_rows_verified": True,
            "all_completed_parent_and_branch_identity_coverage_verified": True,
            "all_new_parent_exclusions_have_complete_independent_audit_coverage": True,
            "all_new_exclusions_are_accepted_complete_hand_proofs": True,
            "all_source38_original_rank_one_and_support_alternatives_verified": True,
            "all_source38_retained_joint_classes_have_complete_accepted_hand_coverage": True,
            "source38_optional_partial_routes_not_counted_as_separate_exclusions": True,
            "historical_and_current_r1_classification_statuses_distinguished": True, "r1_quadratic_stage_classification_unchanged": True,
            "hand_only_and_scalar_independent_audit_kinds_distinguished": True,
            "new_hand_proof_metadata_and_numerical_mathematical_verification_distinguished": True,
            "pending_parent_status_and_no_exclusion_verified": True,
            "previous_r1_quadratic_cumulative_coverage": base["r1"], "r1_quadratic_cumulative_coverage": checked["r1"],
            "family_coverage": {name: data["coverage"] for name, data in families.items()},
            "compressed_profile_decompressed_by_auditor": False, "mathematical_proof_or_old_audit_replayed": False,
            "new_mathematical_program_executed": False, "new_numerical_mathematical_certificate_count": 0,
            "producer_imported_or_executed": False,
            "working_cpu_limit_seconds_including_import": WORKING_CPU_LIMIT, "cpu_limit_seconds_including_import_and_output": CPU_LIMIT,
            "limitation": "This audit verifies the complete 1718-source metadata union and binds accepted complete hand proofs. The general reduction from 59 equiangular lines to this source domain is stated and audited separately; no mathematical proof is replayed here."}


def expire(signum, frame):
    raise TimeoutError("B30 independent metadata audit exceeded its approved CPU budget")


def main():
    assert FINAL_READINESS_ACCEPTED and WORKING_CPU_LIMIT is not None and CPU_LIMIT is not None, "No execution GO"
    destination = WORK / (PREFIX + "_audit.json")
    assert not destination.exists(), "Refusing to overwrite a frozen audit"
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT, CPU_LIMIT))
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, WORKING_CPU_LIMIT - time.process_time()))
    result = run()
    result["audit_script_sha256"] = sha(Path(__file__).read_bytes())
    result["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
    assert result["elapsed_cpu_seconds_including_import_before_output"] < WORKING_CPU_LIMIT <= CPU_LIMIT
    signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_LIMIT - time.process_time()))
    body = json.dumps(result, indent=2) + "\n"
    destination.write_text(body)
    print(json.dumps({"audit_complete": True, "freeze_recommended": True, "audit_script_sha256": result["audit_script_sha256"],
                      "audit_json_sha256": sha(body.encode()), "checked_input_file_count": result["checked_input_file_count"],
                      "new_excluded_count": 1, "unconditional_excluded_count": 1718, "remaining_count": 0,
                      "elapsed_cpu_seconds_including_import": time.process_time()}), flush=True)
    assert time.process_time() < CPU_LIMIT
    signal.setitimer(signal.ITIMER_PROF, 0)


if __name__ == "__main__":
    main()
