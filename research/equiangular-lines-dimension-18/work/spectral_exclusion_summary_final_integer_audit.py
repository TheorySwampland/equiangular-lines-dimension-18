"""Independent B29 frozen metadata audit; static preparation until root GO.

No producer, old mathematical verifier, compressed decoder or proof arithmetic
is imported or executed. The source55 cut is gated on final hand acceptance.
"""

import time
import hashlib
import json
from pathlib import Path
import resource
import signal


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_final_integer"
BASE = "spectral_exclusion_summary_integral_projection"
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
BASE_FILES = {
    BASE + ".py": "7df064326449a687438d89187f3e3c6fbbc76f3eeb280d8ee32be3dea74bae11",
    BASE + ".json": "e7e1930c9b286aeb9ffe478f6dbdffe7d0867653a485f5cf04080cfe917e479a",
    BASE + "_input.json": "14a8c4013dc2350f9413ab31d4b538e8e8561aa0de4198f28d3eebe03f857606",
    BASE + ".md": "c2735f6f9674542079b97c872705dec46ee488c4f8c9007550ac4af4365bacbb",
    BASE + "_audit.py": "63e2e8e787528ba1221ee9d7810fb68c3b174a4f7c7188c24d2affeb75fbe6f0",
    BASE + "_audit.json": "fd5dab214e5af3f2e10b1061b7c71bfcdca666018e529c9a9111393ecaf5a4b4",
}
INTEGER55 = "spectral_integer_source55_rank_two_projection"
MANIFEST55 = "spectral_integer_source55_closure_manifest"
METHOD = ["integer_rank_two_projection_source55"]
EXPECTED_SOURCE_ID = [55]
ROOT_ACCEPTED_CUT = {55}
FINAL_READINESS_ACCEPTED = True
ARTIFACT = {
    PREFIX + ".py": "8dadb7cedda23356e1f1f0cdd45e81f661cfceb3c799e2f36bdb8a2a7aa0efb4",
    PREFIX + ".json": "e8624718aa280f931fe20691d4a40d624639d802d3bba529cd4a1a5f4bd4b741",
    PREFIX + "_input.json": "478f5d908963ca7967aab4de77dad7d77293d6e23025b370061b24c87b2b3666",
    PREFIX + ".md": "f55b3865cb7968d02ea1fc37bedced566fd67faad4f3cb63f1ae908253a8e09c",
}
FINAL_EVIDENCE = {
    INTEGER55 + ".md": "aeb76c67aef0386499ddd09684699ebee44c278e1ba17ab673d37a4745636e92",
    INTEGER55 + "_audit.md": "bcb5f47d739d9a1078c0f67e4b6e63cc9d0975032daa1a5a22c1ba504864f036",
    MANIFEST55 + ".py": "bf34d92ecf0eb758c43b23de93cb3c4a6bc25f97229ea7c4a4593dac87367f67",
    MANIFEST55 + ".json": "b1cce22403c564a465be08be0b03ae13ec6d05c264e4534c15f5b28218ea28b9",
}
FINAL_GROUPS = {"source55": [INTEGER55 + ".md", INTEGER55 + "_audit.md", MANIFEST55 + ".py", MANIFEST55 + ".json"]}
EXPECTED_INPUT_COUNT = 2540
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
                     "all_no_simple_integer_classification_spectra_excluded", "previous_eighty_four_summary_files_unchanged"))
    assert base["source_sha256"] == old_audit["source_sha256"] == result["source_sha256"] == SOURCE_SHA
    assert base["input_sha256"] == old_input["input_sha256"] == old_audit["input_sha256"]
    assert len(old_input["input_sha256"]) == base["checked_input_file_count"] == old_audit["checked_input_file_count"] == 2530
    assert snapshot["embedded_utf8_file"] == old_input["embedded_utf8_file"] and len(snapshot["embedded_utf8_file"]) == 2
    inputs.bind_map(old_input["input_sha256"])
    previous = dict(old_audit["previous_eighty_four_file_sha256"])
    assert len(previous) == 84 and not set(previous) & set(BASE_FILES)
    previous.update(BASE_FILES)
    assert len(previous) == 90 and not set(previous) & set(snapshot["embedded_utf8_file"])
    inputs.bind_map(previous)
    assert old_audit["artifact_sha256"] == {name: digest for name, digest in BASE_FILES.items() if name not in (BASE + "_audit.py", BASE + "_audit.json")}
    assert old_audit["audit_script_sha256"] == BASE_FILES[BASE + "_audit.py"]
    assert result["previous_ninety_summary_files_unchanged"] is True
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
    assert len(excluded) == base["unconditional_excluded_count"] == old_audit["unconditional_excluded_count"] == 1716
    assert len(remaining) == base["remaining_count"] == old_audit["remaining_count"] == 2 and remaining == {38, 55}
    assert result["baseline_excluded_count"] == 1716 and result["baseline_remaining_count"] == 2
    methods = {name: unique(ids) for name, ids in base["method_source_id"].items()}
    assert set().union(*methods.values()) == excluded and sum(map(len, methods.values())) == 1716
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


def source55_scope(inputs, base):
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
    rank, rank_audit, support, support_audit = [one_candidate(data, 55) for data in (general, general_audit, support_file, support_audit_file)]
    old_integer, checked_integer = [one_candidate(data, 24, "integer_spectrum_id") for data in (integer, integer_audit)]
    assert old_integer["general_source_id"] == checked_integer["general_source_id"] == 55
    record = ordinary(inputs, base, 55, rank["record_file"], rank["record_sha256"])
    assert rank["record_file"] == "spectral_deletion_resume_record/1a94997cdc88ae8f48fb5c4bb67dd579adedc89d4e02c2a5d93cfe1820ecb678.json"
    assert rank["record_sha256"] == "04b04cfa810fc93af7b14d213e01babcf6f9411f36e167be079b2d06036c1a28"
    assert record["deck_size"] == rank["deletion_deck_size"] == rank_audit["deletion_deck_size"] == old_integer["deletion_deck_size"] == 381
    assert all(len(column) == 7 for column in record["deck"]) and record["target"] == [59, 59, -472, -226, 1004, 116, -432]
    assert rank_audit["record_file"] == rank["record_file"] and rank_audit["record_sha256"] == rank["record_sha256"]
    assert rank["entire_spectrum_integral"] is rank_audit["entire_spectrum_integral"] is True
    assert rank["simple_integer_eigenvalue"] == rank_audit["simple_integer_eigenvalue"] == old_integer["simple_eigenvalue"] == [14, 7, 15]
    assert old_integer["spectrum"] == {"-5": 41, "7": 1, "9": 2, "11": 9, "13": 4, "14": 1, "15": 1}
    assert rank["minimal_polynomial_descending"] == [1, -64, 1615, -19510, 96559, 156284, -3404415, 9459450]
    assert rank["excluded"] is rank_audit["excluded"] is old_integer["excluded"] is checked_integer["excluded"] is False
    assert old_integer["already_excluded_by_deletion_snapshot"] is checked_integer["already_excluded_by_bound_deletion_snapshot"] is False
    assert checked_integer["bound_deletion_status"] == "rationally feasible"
    assert rank["joint_class"] == old_integer["joint_class"]
    assert len(rank["joint_class"]) == old_integer["joint_class_count"] == rank_audit["joint_branch_count"] == checked_integer["joint_branch_count"] == 20
    assert rank["rationally_feasible_joint_class_index"] == old_integer["rationally_feasible_joint_class_index"] == [0, 1, 2]
    counts = {"zero_trace_omitted_cartesian_branch_count": 36, "verified_farkas_count": 17, "verified_farkas_column_count": 78,
              "verified_rational_witness_count": 3, "fractional_rational_witness_count": 3,
              "reconstructed_diagonal_count": 1143, "arithmetic_class_rejection_count": 73}
    for name, value in counts.items():
        assert rank_audit[name] == checked_integer[name] == value
    assert len(rank["root"]) == len(old_integer["root"]) == checked_integer["simple_root_count"] == 3
    surviving_squareclass = [[1], [1, 2, 3, 6, 7, 14, 21, 42], [1, 2, 3, 5, 6, 10, 15]]
    for j, (root, copied_root) in enumerate(zip(rank["root"], old_integer["root"])):
        assert copied_root == selected(root, copied_root)
        assert root["eigenvalue"] == [14, 7, 15][j] and root["positive_rank_one_trace"] == [1995, 32256, 7680][j]
        assert root["projector_matrix_mod_two_is_J"] is (j == 0)
        assert len(root["diagonal"]) == len(root["squarefree_class"]) == 381
        assert [item["squarefree_class"] for item in root["class_status"] if item["discard_reason"] is None] == surviving_squareclass[j]
    assert sum(item["discard_reason"] is not None for root in rank["root"] for item in root["class_status"]) == 73
    allowed = {0: [0, 6, 7, 22, 25, 34, 59, 68, 97, 102, 148, 216, 263, 294],
               1: [0, 6, 7, 25, 34, 97, 171, 244, 263],
               2: [0, 6, 7, 17, 25, 34, 42, 53, 69, 97, 113, 263, 322]}
    all_joint = []
    for j, joint in enumerate(rank["joint_class"]):
        domain, config = joint["allowed_deletion_index"], joint["configuration"]
        assert unique(domain) <= set(range(381)) and config["status"] == ("rationally feasible" if j < 3 else "infeasible")
        assert set(joint) == {"squarefree_class_by_simple_eigenvalue", "allowed_deletion_index", "configuration"}
        if j < 3:
            assert domain == allowed[j] and joint["squarefree_class_by_simple_eigenvalue"] == [1, 1, j + 1]
        all_joint.append({"source_id": 55, "source_file": rank_name, "source_sha256": source_map[rank_name],
                          "projection_joint_class_index": j, "squarefree_class_by_simple_eigenvalue": joint["squarefree_class_by_simple_eigenvalue"],
                          "allowed_deletion_index": domain, "full_column_by_allowed_index": [record["deck"][i] for i in domain],
                          "full_target": record["target"], "original_configuration": config})
    assert support["complete"] is True and support["parent_excluded"] is support_audit["parent_excluded"] is False
    assert support["ordinary_record_file"] == rank["record_file"] and support["ordinary_record_sha256"] == rank["record_sha256"]
    assert support["deletion_deck_size"] == support_audit["ordinary_deletion_type_count"] == 381
    assert support["projection_branch_count"] == support_audit["projection_branch_count"] == 3 and len(support["case"]) == 4
    assert len(support["factor"]) == support_audit["factor_count"] == 6 and support_audit["audit"] == "pass"
    assert support_audit["excluded_projection_branch_count"] == support_audit["verified_support_rowspace_witness_count"] == 1
    assert support["case"][0]["family"] == "ordinary" and support["case"][0]["allowed_deletion_index"] == list(range(381))
    assert support["case"][0]["excluded"] is False
    for j, case in enumerate(support["case"][1:]):
        assert case["family"] == "rank_one" and case["source_file"] == rank_name and case["joint_class_index"] == j
        assert case["allowed_deletion_index"] == allowed[j] and case["excluded"] is (j == 1)
    rejected_factor = support["case"][2]["factor_support"][0]
    assert rejected_factor["factor_index"] == 0 and rejected_factor["excluded"] is True
    assert rejected_factor["trace_support_interval"] == [15, 15] and rejected_factor["remaining_integer_support"] == []
    assert support["factor"][0]["factor_x_descending"] == [1, -15]
    assert support["factor"][0]["original_moment_allowed_support"] == support["factor"][0]["psd_moment_allowed_support"] == list(range(16, 60))
    retained = [{"source_id": 55, "inherited_branch_index": b, "support_case_index": j + 1, "family": "rank_one",
                 "source_file": rank_name, "source_sha256": source_map[rank_name], "projection_joint_class_index": j,
                 "squarefree_class_by_simple_eigenvalue": [1, 1, j + 1], "allowed_deletion_index": allowed[j],
                 "configuration_status": "rationally feasible"} for b, j in enumerate((0, 2))]
    return {"ordinary": record, "general_rank_one_parent": rank, "general_rank_one_audit": rank_audit,
            "integer_rank_one_parent": old_integer, "integer_rank_one_audit": checked_integer,
            "projection_support_parent": support, "projection_support_audit": support_audit,
            "complete_original_joint_class": all_joint, "remaining_inherited_branch_identity": retained,
            "inherited_support_rejected_branch": {"source_id": 55, "support_case_index": 2, "family": "rank_one",
                "source_file": rank_name, "source_sha256": source_map[rank_name], "projection_joint_class_index": 1,
                "allowed_deletion_index": allowed[1], "excluded": True}}


def source55(inputs, base):
    assert ROOT_ACCEPTED_CUT == {55}
    inherited = source55_scope(inputs, base)
    name, script = MANIFEST55 + ".json", MANIFEST55 + ".py"
    inputs.bind(name, FINAL_EVIDENCE[name])
    manifest = inputs.get(name)
    assert manifest["format_version"] == 1 and manifest["source_id"] == 55
    assert manifest["integer_spectrum_id_in_accepted_hand_proof"] == 24
    assert manifest["packaging_only"] is True and manifest["mathematical_program_or_proof_replay_run"] is False
    assert manifest["scope"] == "Entire source55 parent: complete inherited branch coverage and accepted hand closure"
    assert manifest["spectrum_key"] == base["keys"][55]
    assert manifest["source_polynomial_record"] == inputs.get(SOURCE)["polynomial"][54]
    assert manifest["producer_file"] == script and manifest["producer_sha256"] == FINAL_EVIDENCE[script]
    inputs.bind(script, manifest["producer_sha256"])
    assert manifest["cpu_limit_seconds_including_import_and_output"] == 1
    assert manifest["working_cpu_limit_seconds_including_import_and_output"] == 0.75
    assert manifest["limitation"] == "Identity and byte binding only; mathematical correctness rests on the frozen hand proof and audits."
    record, rank, support = [inherited[key] for key in ("ordinary", "general_rank_one_parent", "projection_support_parent")]
    assert record["initial"] == [1, 1, -8] and record["distinct_eigenvalue_count"] == 7 and record["eleven_multiplicity"] == 9
    assert record["spectrum_key"] == base["keys"][55] and record["origin"]["original_source_id"] == 55
    expected_input = {
        **{BASE + suffix: BASE_FILES[BASE + suffix] for suffix in (".json", "_input.json", "_audit.json")},
        SOURCE: SOURCE_SHA, rank["record_file"]: rank["record_sha256"],
        **{path: inputs.expected[path] for path in ("spectral_rank_one_general.json", "spectral_rank_one_general_audit.json",
                                                  "spectral_projection_support.json", "spectral_projection_support_audit.json")},
        **{INTEGER55 + suffix: FINAL_EVIDENCE[INTEGER55 + suffix] for suffix in (".md", "_audit.md")},
    }
    assert set(manifest["input_file"]) == set(expected_input) and len(expected_input) == 11
    for path, metadata in manifest["input_file"].items():
        assert metadata["sha256"] == expected_input[path]
        inputs.bind(path, metadata["sha256"])
        assert metadata["bytes"] == len(inputs.read(path)) and set(metadata) == {"sha256", "bytes"}
    assert manifest["upstream_B28"] == {key: base["base"][key] for key in (
        "frozen_batch", "source_file", "source_sha256", "source_count", "source_enumeration_complete", "remaining_count", "remaining_source_id")}
    assert manifest["upstream_parent"] == {key: base["old_rows"][55][key] for key in (
        "source_id", "F_coefficient_descending", "spectrum_key", "status", "remain", "ordinary_deletion_status", "ordinary_deletion_complete",
        "ordinary_record_file", "ordinary_record_sha256", "simple_integer_classification", "simple_integer_rank_one_assessed",
        "projection_support_status", "projection_support_parent_complete", "projection_support_parent_independently_audited")}
    assert manifest["complete_ordinary_deck"] == {key: record[key] for key in (
        "complete", "deck_size", "deck", "target", "initial", "squarefree", "F_coefficient", "distinct_eigenvalue_count",
        "eleven_multiplicity", "spectrum_key", "origin")}
    assert manifest["rank_one_parent"] == rank and manifest["rank_one_saved_audit"] == inherited["general_rank_one_audit"]
    assert manifest["projection_support_saved_audit"] == inherited["projection_support_audit"]
    copied_support = {key: support[key] for key in (
        "source_id", "ordinary_record_file", "ordinary_record_sha256", "deletion_deck_size", "case", "ordinary_support_excluded",
        "projection_branch_count", "all_projection_branches_support_excluded", "parent_excluded", "complete")}
    copied_support["factor_identity"] = [{key: factor[key] for key in (
        "factor_t_descending", "factor_x_descending", "degree", "multiplicity", "rank", "projection_diagonal_denominator", "projection_diagonal_functional")}
        for factor in support["factor"]]
    assert manifest["projection_support_parent"] == copied_support
    assert manifest["omitted_cartesian_coverage"] == {
        "count": 36, "authority": "spectral_rank_one_general_audit.json",
        "scope": "Inherited audit count with the complete saved root and class-status data",
        "omitted_branches_reconstructed_by_this_script": False}
    normalization = {
        0: {"simple_vector_order": ["z", "b", "c"], "simple_eigenvalue_order": [14, 7, 15], "squared_norm": [1995, 504, 30],
            "raw_positive_diagonal_divisor_for_squared_coordinate": [1, 64, 256],
            "absolute_coordinate_rows_in_full_domain_order": [
                [5, 7, 9, 7, 3, 11, 3, 5, 15, 1, 9, 13, 15, 15],
                [2, 0, 2, 0, 4, 4, 4, 2, 6, 6, 2, 6, 8, 6],
                [0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 0, 1]],
            "all_z_coordinates_odd": True, "all_b_coordinates_even": True},
        2: {"simple_vector_order": ["z", "b", "c"], "simple_eigenvalue_order": [14, 7, 15], "squared_norm": [1995, 504, 40],
            "raw_positive_diagonal_divisor_for_squared_coordinate": [1, 64, 192],
            "absolute_coordinate_rows_in_full_domain_order": [
                [5, 7, 9, 1, 3, 11, 5, 3, 11, 15, 9, 15, 1],
                [2, 0, 2, 1, 4, 4, 5, 3, 3, 6, 5, 8, 6],
                [0, 0, 0, 1, 0, 0, 1, 1, 1, 0, 1, 0, 2]],
            "G_diagonal_in_full_domain_order": [0, 18, 12, 12, 18, 12, 0, 18, 12, 0, 12, 0, 12],
            "all_z_coordinates_odd": True},
    }
    retained = []
    for j in (0, 2):
        joint = rank["joint_class"][j]
        domain = joint["allowed_deletion_index"]
        retained.append({
            "joint_class_index": j, "original_support_case_index": j + 1,
            "squareclass_in_simple_root_order": joint["squarefree_class_by_simple_eigenvalue"], "allowed_deletion_index": domain,
            "ordinary_columns_in_allowed_order": [record["deck"][i] for i in domain], "complete_ordinary_target": record["target"],
            "simple_raw_diagonal_rows": [{"eigenvalue": root["eigenvalue"], "positive_rank_one_trace": root["positive_rank_one_trace"],
                                          "diagonal_in_allowed_order": [root["diagonal"][i] for i in domain],
                                          "squareclass_in_allowed_order": [root["squarefree_class"][i] for i in domain]} for root in rank["root"]],
            "normalization_transcribed_from_accepted_hand_proof": normalization[j]})
    assert manifest["full_retained_branch"] == retained
    proof = {"main_file": INTEGER55 + ".md", "full_independent_audit_file": INTEGER55 + "_audit.md",
             "conclusion": "source_55_entire_parent_excluded", "newly_excluded_joint_class_index": [0, 2],
             "previous_support_excluded_joint_class_index": [1],
             "branch_0_obstruction": "Odd nonzero u in 7Z^59 has norm at least 49*59, but norm is 49*51",
             "branch_2_necessary_count_pairs": [[2, 22], [8, 18], [14, 14], [20, 10]],
             "branch_2_obstruction": "Lattice requires N18>=10; full ordinary and norm equations give N18<=6",
             "count_witness_support_pruning_used": False, "old_high_coordinate_or_type322_capacity_used": False,
             "mathematical_verification_performed_by_this_script": False}
    assert manifest["accepted_hand_proof"] == proof
    assert set(FINAL_GROUPS["source55"]) == {proof["main_file"], proof["full_independent_audit_file"], script, name}
    return family(55, INTEGER55 + ".md", INTEGER55 + "_audit.md", {
        "completion_kind": "both complete retained integer rank-one branches excluded by an integral rank-two projector, global congruence and exhaustive lattice hand argument",
        "integer_spectrum_id": 24, "complete_ordinary_deck_size": 381,
        "complete_count_row_count": 7, "remaining_full_count_column_count": [14, 13],
        "complete_original_joint_class": inherited["complete_original_joint_class"],
        "remaining_inherited_branch_identity": inherited["remaining_inherited_branch_identity"],
        "inherited_support_rejected_branch": inherited["inherited_support_rejected_branch"],
        "original_joint_class_count": 20, "inherited_farkas_excluded_joint_class_count": 17,
        "original_rationally_feasible_joint_class_count": 3, "zero_trace_omitted_cartesian_branch_count": 36,
        "arithmetic_class_rejection_count": 73,
        "general_rank_one_saved_audit": inherited["general_rank_one_audit"], "integer_rank_one_saved_audit": inherited["integer_rank_one_audit"],
        "projection_support_saved_audit": inherited["projection_support_audit"],
        "full_retained_branch": retained, "accepted_hand_proof": proof,
        "omitted_cartesian_coverage": manifest["omitted_cartesian_coverage"],
        "all_raw_joint_configurations_and_complete_root_arrays_bound": True,
        "old_partial_hand_proof_status_preserved": True,
        "proof_artifact_sha256": {INTEGER55 + suffix: FINAL_EVIDENCE[INTEGER55 + suffix] for suffix in (".md", "_audit.md")},
        "hand_certificate_copied_without_mathematical_recomputation": {
            "integral_projector_scales_G_M_N": [210, 96, 54], "mod_five_projector_identity": "G=2zz^T modulo5",
            "mod_seven_simple_vector_identity": "bb^T=zz^T modulo7", "one_common_vector_u_norm_squared": 2499,
            "branch0_odd_coordinate_count": 59, "branch0_norm_lower_bound": 2891,
            "branch2_norm18_count_lower_bound": 10, "branch2_norm18_count_upper_bound": 6,
            "branch2_full_count_identity": "N18/2+n25+n113+n97=3"}})


def complete_groups(inputs, result):
    assert ROOT_ACCEPTED_CUT == set(EXPECTED_SOURCE_ID)
    assert set(FINAL_GROUPS) == {"source55"} and FINAL_GROUPS["source55"]
    assert unique(FINAL_GROUPS["source55"]) == set(FINAL_EVIDENCE)
    assert result["complete_evidence_group_file"] == FINAL_GROUPS
    inputs.bind_map(FINAL_EVIDENCE)


def check_union(result, base, families):
    assert ROOT_ACCEPTED_CUT == {55}
    assert list(families) == METHOD and result["family_coverage"] == {name: data["coverage"] for name, data in families.items()}
    cuts = {name: data["excluded"] for name, data in families.items()}
    assert list(cuts.values()) == [{55}]
    assert ROOT_ACCEPTED_CUT <= base["remaining"] and not ROOT_ACCEPTED_CUT & base["excluded"]
    assert all(data["completed"] == data["selected"] == data["excluded"] and not data["pending"] and not data["retained"] for data in families.values())
    excluded, remaining = base["excluded"] | ROOT_ACCEPTED_CUT, base["remaining"] - ROOT_ACCEPTED_CUT
    assert len(excluded) == 1717 and remaining == {38}
    assert not set(METHOD) & set(base["methods"])
    methods = {**base["methods"], **cuts}
    assert set().union(*methods.values()) == excluded and sum(map(len, methods.values())) == 1717
    old_rows, rows = base["old_rows"], base["rows"]
    simple = {i for i, row in old_rows.items() if row["simple_integer_classification"] == "has-simple-integer-root"}
    no_simple = {i for i, row in old_rows.items() if row["simple_integer_classification"] == "no-simple-integer-root"}
    high = unique(base["base"]["profile_high_degree_only_source_id"])
    assert len(simple) == 289 and len(no_simple) == 353 and not simple & no_simple
    assert base["remaining"] & simple == {38, 55} and not base["remaining"] & no_simple
    assert remaining & simple == {38} and not remaining & no_simple
    assert len(high) == 258 and not high & remaining and no_simple <= excluded
    r1 = base["r1"]
    domain = unique(r1["selected_source_id"])
    norm_cut, norm_retained = unique(r1["norm_frame_excluded_source_id"]), unique(r1["norm_frame_retained_source_id"])
    assert len(domain) == 28 and len(norm_cut) == 19 and len(norm_retained) == 9
    assert not norm_cut & norm_retained and norm_cut | norm_retained == domain and not ROOT_ACCEPTED_CUT & domain
    assert r1["completed_source_id"] == sorted(domain)
    assert result["previous_r1_quadratic_cumulative_coverage"] == result["r1_quadratic_cumulative_coverage"] == r1
    assert not domain & remaining
    for i in sorted(rows):
        historical = old_rows[i]
        expected = dict(historical)
        expected.update({"previous_summary_file": BASE + ".json", "previous_summary_status": historical["status"],
                         "previous_new_parent_exclusion_evidence": historical.get("new_parent_exclusion_evidence", []),
                         "previous_r1_quadratic_latest_classification_status": historical["r1_quadratic_latest_classification_status"],
                         "previous_r1_quadratic_latest_classification_complete": historical["r1_quadratic_latest_classification_complete"],
                         "exclusion_method": [name for name, ids in methods.items() if i in ids],
                         "new_parent_exclusion_evidence": [name for name, ids in cuts.items() if i in ids],
                         "new_evidence_repeats_baseline_exclusion": False, "status": "excluded" if i in excluded else "ordinary-feasible", "remain": i in remaining})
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
        "new_excluded_source_id": [55], "new_excluded_count": 1,
        "raw_new_evidence_source_id": {METHOD[0]: [55]}, "new_method_source_id": {METHOD[0]: [55]},
        "new_evidence_raw_exclusion_count": 1, "new_evidence_union_count": 1, "new_evidence_duplicate_count": 0,
        "new_evidence_overlap_source_id": {}, "new_evidence_already_excluded_source_id": [], "new_evidence_already_excluded_count": 0,
        "selected_evidence_already_excluded_source_id": [], "selected_evidence_already_excluded_count": 0,
        "new_evidence_selected_source_id": [55], "new_evidence_selected_parent_count": 1,
        "new_evidence_completed_source_id": [55], "new_evidence_completed_parent_count": 1,
        "new_evidence_pending_source_id": [], "new_evidence_pending_parent_count": 0,
        "new_hand_proof_source_id": [55], "new_numerical_mathematical_certificate_count": 0,
        "exclusion_method_count": {name: len(ids) for name, ids in methods.items()}, "method_source_id": {name: sorted(ids) for name, ids in methods.items()},
        "unconditional_excluded_count": 1717, "remaining_count": 1, "remaining_ordinary_feasible_count": 1,
        "ordinary_pending_count": 0, "ordinary_completed_count": 1214, "ordinary_excluded_count": 572, "ordinary_rationally_feasible_count": 642,
        "simple_integer_classification_domain_count": 642, "simple_integer_spectrum_count": 289, "no_simple_integer_spectrum_count": 353,
        "remaining_simple_integer_count": 1, "remaining_no_simple_integer_count": 0,
        "remaining_simple_integer_source_id": [38], "remaining_no_simple_integer_source_id": [],
        "profile_high_degree_only_source_id": sorted(high), "remaining_high_degree_only_count": 0, "remaining_high_degree_only_source_id": [],
        "remaining_no_simple_integer_with_simple_quadratic_count": 0, "all_no_simple_integer_classification_spectra_excluded": True,
        "matrix_existence_status": "unsolved", "status_count": {"excluded": 1717, "ordinary-feasible": 1},
        "excluded_source_id": sorted(excluded), "remaining_source_id": [38],
        "deduplication_rule": "Each accepted complete hand proof excludes one distinct final-B28 survivor; every complete inherited domain and accepted full hand audit is bound",
        "scope": "B29 complete-parent union of the accepted final integer rank-two projector hand exclusion; source38 matrix existence remains unresolved",
        "whole_parent_completion_gate": "Every counted parent has complete inherited alternative coverage and a frozen accepted full hand audit; no new numerical mathematical proof is claimed",
        "classification_completion_rule": "All 28 R1 quadratic parents retain their frozen rational norm-frame classification and remain globally excluded after the B28 downstream hand geometry",
        "excluded_from_union_scope": ["new partial investigations of source38", "conditional local graph exclusions without complete global parent coverage"],
        "limitation": "Remaining rational counts and projected frames do not construct Seidel matrices; a complete frozen metadata union does not mean the exploration is complete.",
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
    assert result["format_version"] == snapshot["format_version"] == 1 and result["frozen_batch"] == snapshot["frozen_batch"] == "B29"
    assert result["scope"] == snapshot["scope"] and not set(ARTIFACT) & set(snapshot["input_sha256"])
    inputs = Inputs(snapshot)
    base = baseline(inputs, result, snapshot)
    complete_groups(inputs, result)
    families = {METHOD[0]: source55(inputs, base)}
    checked = check_union(result, base, families)
    inputs.finish()
    return {"format_version": 1, "frozen_batch": "B29", "audit_complete": True, "freeze_recommended": True,
            "source_file": SOURCE, "source_sha256": SOURCE_SHA, "source_count": 1718,
            "artifact_sha256": ARTIFACT, "input_sha256": inputs.checked, "checked_input_file_count": len(inputs.checked),
            "previous_ninety_file_sha256": base["previous"], "previous_ninety_summary_files_unchanged": True,
            "fixed_new_evidence_file_sha256": FINAL_EVIDENCE, "complete_evidence_group_file": FINAL_GROUPS,
            "inherited_conditional_geometry_input_sha256": result["inherited_conditional_geometry_input_sha256"],
            "new_conditional_geometry_case_counted_as_global_spectrum_exclusion": False,
            "root_accepted_source_id": [55], "new_excluded_source_id": [55], "new_excluded_count": 1,
            "unconditional_excluded_count": 1717, "remaining_count": 1, "remaining_source_id": [38],
            "remaining_simple_integer_count": 1, "remaining_no_simple_integer_count": 0,
            "all_no_simple_integer_classification_spectra_excluded": True,
            "new_evidence_selected_parent_count": 1, "new_evidence_completed_parent_count": 1,
            "new_evidence_pending_parent_count": 0, "new_evidence_pending_source_id": [],
            "all_1718_coefficient_keys_and_complete_candidate_rows_verified": True,
            "all_completed_parent_and_branch_identity_coverage_verified": True,
            "all_new_parent_exclusions_have_complete_independent_audit_coverage": True,
            "all_new_exclusions_are_accepted_complete_hand_proofs": True,
            "all_source55_original_rank_one_and_support_alternatives_verified": True,
            "source38_partial_exclusions_not_counted_as_whole_parent": True,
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
            "limitation": "This audit binds complete inherited metadata and an accepted full hand proof; it does not replay new mathematics or resolve the remaining source38 matrix-existence question."}


def expire(signum, frame):
    raise TimeoutError("B29 independent metadata audit exceeded its approved CPU budget")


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
                      "new_excluded_count": 1, "unconditional_excluded_count": 1717, "remaining_count": 1,
                      "elapsed_cpu_seconds_including_import": time.process_time()}), flush=True)
    assert time.process_time() < CPU_LIMIT
    signal.setitimer(signal.ITIMER_PROF, 0)


if __name__ == "__main__":
    main()
