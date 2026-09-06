"""Independent B28 metadata audit, prepared statically until explicit root GO.

Only frozen bytes and saved metadata may be checked. No producer, historical
mathematical verifier, compressed-profile decoder or proof arithmetic is run.
"""

import time
import hashlib
import json
from pathlib import Path
import resource
import signal


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_integral_projection"
BASE = "spectral_exclusion_summary_projector_geometry"
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
BASE_FILES = {
    BASE + ".py": "3037e9e7ceea1a0bd7298ee91415af9b01fd14ac978400637b73e3f58cb4c43d",
    BASE + ".json": "eed0d2f9e5549f51039c451addb3a86937f6103049a9366f4d5de5131e9eccca",
    BASE + "_input.json": "a0e0f904147c2a24c7df51e87e37dc2c5ef2c739d364082a03f6f3dd64524d23",
    BASE + ".md": "4fdf0c36192c3f5151eda43cc0b98612f819d05c3f3c2d796caef1d483bc6f32",
    BASE + "_audit.py": "12383c082515cbec2f1f5c6334384d32e8e403963b06799e31b103a6f83b9c92",
    BASE + "_audit.json": "164c45d382e92b0824dd38e35b3ce7adc67780d49fbc0004ff56a5bc1724aef4",
}
INTEGER3 = "spectral_integer_source3_rank_seven_projection"
FIELD16 = "spectral_quadratic_field_source16"
FIELD23 = "spectral_quadratic_field_source23"
INTEGER36 = "spectral_integer_source36"
GEOMETRY891 = "spectral_quadratic_field_no_integer_source891_geometry"
EXPECTED_SOURCE_ID = [3, 16, 23, 36, 891]
ROOT_ACCEPTED_CUT = {3, 16, 23, 36, 891}
METHOD = ["integer_rank_seven_projection_source3", "quadratic_field_integral_projector_parity_source16",
          "quadratic_field_projector_closure_source23", "integer_rank_two_lattice_common_projection_source36",
          "quadratic_field_integral_projector_discriminant_source891"]
EXPECTED_CUT = [{i} for i in EXPECTED_SOURCE_ID]
UPPER_BOUND_NAVIGATION = "../output/upper-bound.md"
UPPER_BOUND_NAVIGATION_SHA = "277f611f4195cbc7621257657c830ae647c453489d52123e427b655d079d5881"
FINAL_READINESS_ACCEPTED = True
ARTIFACT = {
    PREFIX + ".py": "7df064326449a687438d89187f3e3c6fbbc76f3eeb280d8ee32be3dea74bae11",
    PREFIX + ".json": "e7e1930c9b286aeb9ffe478f6dbdffe7d0867653a485f5cf04080cfe917e479a",
    PREFIX + "_input.json": "14a8c4013dc2350f9413ab31d4b538e8e8561aa0de4198f28d3eebe03f857606",
    PREFIX + ".md": "c2735f6f9674542079b97c872705dec46ee488c4f8c9007550ac4af4365bacbb",
}
FINAL_EVIDENCE = {
    INTEGER3 + ".md": "c5b6b21f5a2bd2c887ed951fc41859a146ed8c34e1fa93ca113f9e8788c9d12a",
    INTEGER3 + "_audit.md": "44360c90539cfcf3c139dd1a1eab48c4deec24ec32629a05d70869a0dd7d4441",
    INTEGER3 + "_manifest.json": "bbe18baa5f9e4475dab1ee3d83ad93d6617479a5bb9dd5c03a0d7cced63e0cfc",
    FIELD16 + "_hand.md": "ebcfa589319826c8515248f5235007e40a9146bc02b22eff74d543d8b1ee04dd",
    FIELD16 + "_hand_audit.md": "8e353c959ff5c881dc5335a533852bbfc59ec15a65891a16868c63a21f253789",
    FIELD16 + "_closure.md": "6f7c4ac742f403e82fdddeaf1757b3e36d2967eca382340ce36fc02c7f7fcc48",
    FIELD16 + "_closure_audit.md": "7fd8b87828157f8ee0c431e71b069fa42961b5d531975f3625b7724daefd60a5",
    FIELD16 + "_closure_manifest.py": "b763e6d06edcbb2ab0a5df1854075548a6b9087d8f5662ac295f13b702a62ad6",
    FIELD16 + "_closure_manifest.json": "3db166d24fbfedf94df6da78bc405e9b80a773ab72c2551ccf86aefb9e685031",
    FIELD23 + "_hand.md": "bac0e8c4d4ac82674c5a553d99d48a555994f42af076df5876f8a51f23f67df9",
    FIELD23 + "_hand_audit.md": "864eaa8d45ea9fc56e422131c1b619b7b5352ac0c1ea068d45d97eb96ab90af0",
    FIELD23 + "_hand_refinement.md": "9bcba9059bdef39c68c485d74ef8a1866878677e645c3c443e689d607dd9b34c",
    FIELD23 + "_hand_refinement_audit.md": "619ca5933f343e451b9e9b58613277c58ea123d0a7521eb1d41b16eebb0250e6",
    FIELD23 + "_terminal_hand.md": "1c1da0a4059e50fee0b9aed0c66aa0d4405ea5afaf6574bcaee4930e6b1f7063",
    FIELD23 + "_terminal_hand_audit.md": "6db8a3f1ceabbed2158f860ebd5f1797276a1735ec3fb1ca6afcc42205338d8c",
    FIELD23 + "_terminal_closure.md": "da8edf1c75f340d514bbfffb9df44b643f5fd49884f51cdec2c7b567638ce4f6",
    FIELD23 + "_terminal_closure_audit.md": "eb846b676fb17ef24b122bce3b0b908c430965b936894908617d98c5a0370511",
    FIELD23 + "_terminal_closure_manifest.py": "5f2be775915ca11a423af96e794ab351a0fc93c459ca3e51daacf4079e0eee12",
    FIELD23 + "_terminal_closure_manifest.json": "65cc0a9fa9c50e8dffcfbec1193909dfeab4ea39af009eab731ec02c17db25d1",
    INTEGER36 + "_hand.md": "30357c58b477654dd05cd03e56694f9e58139ff0de4ede7f604bf8aff38f8be4",
    INTEGER36 + "_hand_audit.md": "c73bccfc1676f4dc4f989a69ecf02db7436937bffc4bfd762513e53fdde8d4ab",
    INTEGER36 + "_closure.md": "b1f21a0aed125cddb17df46e0f36eef2c28280d95b9fadfad349e43973bdeeff",
    INTEGER36 + "_closure_audit.md": "bbfdf298fb1c136772bb3817dc2376528b7f4b20ea0b5fbb70590041390874d9",
    INTEGER36 + "_u4_hand.md": "a7908e39006650c9ebe1263973a7f0f3649c6acf91dfe4af5d1a15d8b710830b",
    INTEGER36 + "_closure_manifest.py": "b4a213a50aa0048b2067cacb304bd1134c5577cf2934b8f9580a6af23229a41a",
    INTEGER36 + "_closure_manifest.json": "c877384f2dbb13e294668e399ca37b99a116d07d1804962f0f9992ceaa5487ad",
    GEOMETRY891 + ".md": "8a87066da973abc7452951f2a72790bebf5f7a5d2ee69e3c6e809baf49cc3035",
    GEOMETRY891 + "_audit.md": "9ab71b51e9719b58cf6e3f06c78dc2348c39a22359cc8c5629bbc971672649b6",
    GEOMETRY891 + "_manifest.json": "e3ed5525ce548e7b313c12d84f9526eab6f1ceb3f0c8f3c9280dd3ae3499098c",
}
FINAL_GROUPS = {
    "source3": [INTEGER3 + suffix for suffix in (".md", "_audit.md", "_manifest.json")],
    "source16": [FIELD16 + suffix for suffix in ("_hand.md", "_hand_audit.md", "_closure.md", "_closure_audit.md", "_closure_manifest.py", "_closure_manifest.json")],
    "source23": [FIELD23 + suffix for suffix in ("_hand.md", "_hand_audit.md", "_hand_refinement.md", "_hand_refinement_audit.md",
                                                 "_terminal_hand.md", "_terminal_hand_audit.md", "_terminal_closure.md", "_terminal_closure_audit.md",
                                                 "_terminal_closure_manifest.py", "_terminal_closure_manifest.json")],
    "source36": [INTEGER36 + suffix for suffix in ("_hand.md", "_hand_audit.md", "_closure.md", "_closure_audit.md", "_u4_hand.md", "_closure_manifest.py", "_closure_manifest.json")],
    "source891": [GEOMETRY891 + suffix for suffix in (".md", "_audit.md", "_manifest.json")],
}
MANIFEST_SHA = {
    INTEGER3 + "_manifest.json": "bbe18baa5f9e4475dab1ee3d83ad93d6617479a5bb9dd5c03a0d7cced63e0cfc",
    FIELD16 + "_closure_manifest.json": "3db166d24fbfedf94df6da78bc405e9b80a773ab72c2551ccf86aefb9e685031",
    FIELD23 + "_terminal_closure_manifest.json": "65cc0a9fa9c50e8dffcfbec1193909dfeab4ea39af009eab731ec02c17db25d1",
    INTEGER36 + "_closure_manifest.json": "c877384f2dbb13e294668e399ca37b99a116d07d1804962f0f9992ceaa5487ad",
    GEOMETRY891 + "_manifest.json": "e3ed5525ce548e7b313c12d84f9526eab6f1ceb3f0c8f3c9280dd3ae3499098c",
}
EXPECTED_INPUT_COUNT = 2530
WORKING_CPU_LIMIT = 1.5
CPU_LIMIT = 2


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
    flags(base, ("summary_complete", "source_enumeration_complete", "admissible_deletion_complete", "r1_quadratic_stage_classification_unchanged"))
    flags(old_audit, ("audit_complete", "freeze_recommended", "all_1718_coefficient_keys_and_complete_candidate_rows_verified",
                     "all_completed_parent_and_branch_identity_coverage_verified", "all_new_parent_exclusions_have_complete_independent_audit_coverage",
                     "historical_and_current_r1_classification_statuses_distinguished", "pending_parent_status_and_no_exclusion_verified",
                     "hand_only_and_scalar_independent_audit_kinds_distinguished", "r1_quadratic_stage_classification_unchanged"))
    assert base["source_sha256"] == old_audit["source_sha256"] == result["source_sha256"] == SOURCE_SHA
    assert base["input_sha256"] == old_input["input_sha256"] == old_audit["input_sha256"]
    assert len(old_input["input_sha256"]) == base["checked_input_file_count"] == old_audit["checked_input_file_count"] == 2493
    assert snapshot["embedded_utf8_file"] == old_input["embedded_utf8_file"] and len(snapshot["embedded_utf8_file"]) == 2
    inputs.bind_map(old_input["input_sha256"])
    previous = dict(old_audit["previous_seventy_eight_file_sha256"])
    assert len(previous) == 78 and not set(previous) & set(BASE_FILES)
    previous.update(BASE_FILES)
    assert len(previous) == 84 and not set(previous) & set(snapshot["embedded_utf8_file"])
    inputs.bind_map(previous)
    assert old_audit["artifact_sha256"] == {name: digest for name, digest in BASE_FILES.items() if name not in (BASE + "_audit.py", BASE + "_audit.json")}
    assert old_audit["audit_script_sha256"] == BASE_FILES[BASE + "_audit.py"]
    assert result["previous_eighty_four_summary_files_unchanged"] is True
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
            assert row["F_coefficient_descending"] == coefficients[i]
            assert row["spectrum_key"] == keys[i]
    excluded, remaining = unique(base["excluded_source_id"]), unique(base["remaining_source_id"])
    assert not excluded & remaining and excluded | remaining == set(coefficients)
    assert len(excluded) == base["unconditional_excluded_count"] == old_audit["unconditional_excluded_count"] == 1711
    assert len(remaining) == base["remaining_count"] == old_audit["remaining_count"] == 7
    assert remaining == {3, 16, 23, 36, 38, 55, 891}
    assert result["baseline_excluded_count"] == 1711 and result["baseline_remaining_count"] == 7
    methods = {name: unique(ids) for name, ids in base["method_source_id"].items()}
    assert set().union(*methods.values()) == excluded and sum(map(len, methods.values())) == 1711
    for i, row in old_rows.items():
        assert row["remain"] == (i in remaining) and row["exclusion_method"] == [name for name, ids in methods.items() if i in ids]
    r1 = base["r1_quadratic_cumulative_coverage"]
    assert r1 == old_audit["r1_quadratic_cumulative_coverage"]
    flags(r1, ("assessment_complete", "independent_audit_complete"))
    assert r1["selected_parent_count"] == r1["completed_parent_count"] == 28 and r1["pending_parent_count"] == 0
    assert r1["pending_source_id"] == [] and len(r1["norm_frame_excluded_source_id"]) == 19
    assert r1["norm_frame_retained_source_id"] == [23, 75, 79, 80, 102, 129, 217, 263, 1042]
    assert r1["completed_still_globally_remaining_source_id"] == [23]
    assert r1["norm_frame_retained_but_globally_excluded_source_id"] == [75, 79, 80, 102, 129, 217, 263, 1042]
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
            "coverage": {"source_file": source, "audit_file": audit, "independent_audit_kind": "accepted complete hand proof and independent full hand audit; metadata binding only",
                         "selected_source_id": [i], "completed_source_id": [i], "pending_source_id": [], "excluded_source_id": [i], "retained_source_id": [],
                         "assessment_complete": True, "independent_audit_complete": True, "completed_scope_assessment_complete": True,
                         "completed_scope_independent_audit_complete": True, "whole_parent_excluded": True,
                         "new_mathematical_program_executed": False, "numerical_audit_claimed_for_new_hand_proof": False, **detail}}


def selected(original, copied):
    assert set(copied) <= set(original)
    return {name: original[name] for name in copied}


def one_candidate(data, source_id, id_key="source_id"):
    rows = [row for row in data["candidate"] if row[id_key] == source_id]
    assert len(rows) == 1
    return rows[0]


def integer_scope(inputs, base, i, allowed, deck_size, eigenvalue, square_class):
    names = ["spectral_rank_one_general.json", "spectral_rank_one_general_audit.json",
             "spectral_projection_support.json", "spectral_projection_support_audit.json"]
    data = [inputs.get(name) for name in names]
    for saved in (data[1], data[3]):
        assert saved["audit_complete"] is True
    rank, rank_audit, support, support_audit = [one_candidate(saved, i) for saved in data]
    record = ordinary(inputs, base, i, rank["record_file"], rank["record_sha256"])
    assert record["deck_size"] == rank["deletion_deck_size"] == rank_audit["deletion_deck_size"] == deck_size
    assert rank["entire_spectrum_integral"] is rank_audit["entire_spectrum_integral"] is True
    assert rank["simple_integer_eigenvalue"] == rank_audit["simple_integer_eigenvalue"] == [eigenvalue]
    assert rank["excluded"] is rank_audit["excluded"] is False
    assert rank_audit["record_file"] == rank["record_file"] and rank_audit["record_sha256"] == rank["record_sha256"]
    assert len(rank["joint_class"]) == rank_audit["joint_branch_count"] == 1
    assert rank["rationally_feasible_joint_class_index"] == [0]
    joint = rank["joint_class"][0]
    assert joint["allowed_deletion_index"] == allowed and joint["squarefree_class_by_simple_eigenvalue"] == [square_class]
    assert joint["configuration"]["status"] == "rationally feasible"
    assert rank_audit["zero_trace_omitted_cartesian_branch_count"] == rank_audit["verified_farkas_count"] == 0
    assert rank_audit["verified_rational_witness_count"] == 1
    assert len(rank["root"]) == 1
    root = rank["root"][0]
    assert root["eigenvalue"] == eigenvalue and root["projector_matrix_mod_two_is_J"] is True
    assert len(root["diagonal"]) == len(root["squarefree_class"]) == rank_audit["reconstructed_diagonal_count"] == deck_size
    surviving_class = [row["squarefree_class"] for row in root["class_status"] if row["discard_reason"] is None]
    assert surviving_class == [square_class]
    assert sum(row["discard_reason"] is not None for row in root["class_status"]) == rank_audit["arithmetic_class_rejection_count"]
    assert support["complete"] is True and support["parent_excluded"] is support_audit["parent_excluded"] is False
    assert support["ordinary_record_file"] == rank["record_file"] and support["ordinary_record_sha256"] == rank["record_sha256"]
    assert support["deletion_deck_size"] == support_audit["ordinary_deletion_type_count"] == deck_size
    assert support["projection_branch_count"] == support_audit["projection_branch_count"] == 1
    assert support_audit["excluded_projection_branch_count"] == 0 and support_audit["audit"] == "pass"
    assert len(support["case"]) == 2
    ordinary_case, retained_case = support["case"]
    assert ordinary_case["family"] == "ordinary" and ordinary_case["allowed_deletion_index"] == list(range(deck_size))
    assert ordinary_case["excluded"] is retained_case["excluded"] is False
    assert retained_case["family"] == "rank_one" and retained_case["source_file"] == names[0]
    assert retained_case["joint_class_index"] == 0 and retained_case["allowed_deletion_index"] == allowed
    identity = {"source_id": i, "inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one",
                "source_file": names[0], "source_sha256": inputs.expected[names[0]], "projection_joint_class_index": 0,
                "squarefree_class_by_simple_eigenvalue": [square_class], "allowed_deletion_index": allowed,
                "configuration_status": "rationally feasible"}
    return record, rank, rank_audit, support, support_audit, identity


def hand_manifest(inputs, name, source_id):
    inputs.bind(name, MANIFEST_SHA[name])
    data = inputs.get(name)
    assert data["format"] == 1 and data["source_id"] == source_id
    for mapping_name in ("direct_input_sha256", "proof_artifact_sha256", "frozen_previous_partial_artifact_sha256"):
        inputs.bind_map(data[mapping_name])
    assert set(data["proof_artifact_sha256"]) == {name.removesuffix("_manifest.json") + suffix for suffix in (".md", "_audit.md")}
    assert all(data["proof_artifact_sha256"][path] == FINAL_EVIDENCE[path] for path in data["proof_artifact_sha256"])
    boundary = data["execution_boundary"]
    assert boundary["metadata_cpu_budget_seconds"] == 1 and boundary["new_mathematical_cpu_seconds"] == 0
    assert boundary["metadata_cpu_seconds_before_manifest_serialization"] < 1
    for flag in ("mathematical_program_run", "enumeration_run", "linear_program_run", "old_mathematical_program_replayed",
                 "new_square_or_factorization_decisions_run", "frozen_document_or_input_modified"):
        assert boundary[flag] is False
    assert data["hand_proof_coverage"]["complete_source_exclusion"] is True
    for link in data["document_link_check"]:
        assert link["exists"] is True
    return data


def source3(inputs, base):
    name = INTEGER3 + "_manifest.json"
    manifest = hand_manifest(inputs, name, 3)
    assert manifest["integer_spectrum_id"] == 3
    record, rank, rank_audit, support, support_audit, identity = integer_scope(inputs, base, 3, [0, 3, 6, 7], 10, 6, 1)
    copied = manifest["ordinary_record_identity"]
    assert copied == {"file": rank["record_file"], "sha256": rank["record_sha256"],
                      **{field: record[field] for field in copied if field not in ("file", "sha256")}}
    scope = manifest["complete_inherited_scope"]
    assert scope["ordinary_deck_size"] == 10 and scope["sole_joint_class_index"] == [0]
    assert scope["allowed_deletion_index"] == [0, 3, 6, 7] and scope["type_label_by_allowed_index"] == ["A", "B", "C", "D"]
    assert scope["full_column_by_allowed_index"] == [record["deck"][j] for j in scope["allowed_deletion_index"]]
    assert scope["full_target"] == record["target"] == [59, 295, 354, -64, -140]
    integer, integer_audit = [inputs.get(file) for file in ("spectral_rank_one.json", "spectral_rank_one_audit.json")]
    old_integer, checked_integer = [one_candidate(saved, 3, "integer_spectrum_id") for saved in (integer, integer_audit)]
    assert integer_audit["audit_complete"] is True
    assert old_integer["general_source_id"] == checked_integer["general_source_id"] == 3
    assert old_integer["excluded"] is checked_integer["excluded"] is False
    assert old_integer["deletion_deck_size"] == 10 and old_integer["joint_class_count"] == len(old_integer["joint_class"]) == 1
    assert old_integer["joint_class"] == rank["joint_class"]
    assert old_integer["rationally_feasible_joint_class_index"] == [0]
    assert checked_integer["joint_branch_count"] == checked_integer["verified_rational_witness_count"] == 1
    assert checked_integer["verified_farkas_count"] == checked_integer["zero_trace_omitted_cartesian_branch_count"] == 0
    assert scope["integer_rank_one_candidate"] == old_integer and scope["general_rank_one_candidate"] == rank
    copied_support = scope["projection_support_candidate"]
    expected_support = {field: support[field] for field in copied_support if field != "factor"}
    assert len(copied_support["factor"]) == len(support["factor"]) == 4
    expected_support["factor"] = [selected(original, saved) for original, saved in zip(support["factor"], copied_support["factor"])]
    assert copied_support == expected_support
    frozen_summary = one_candidate(inputs.get("spectral_exclusion_summary_pair_capacity.json"), 3)
    assert scope["frozen_summary_identity"] == selected(frozen_summary, scope["frozen_summary_identity"])
    assert scope["frozen_summary_identity"] == selected(base["old_rows"][3], scope["frozen_summary_identity"])
    assert manifest["frozen_input_audit"] == {
        "integer_rank_one": {"audit_complete": True, "candidate": checked_integer},
        "general_rank_one": {"audit_complete": True, "candidate": rank_audit},
        "projection_support": {"audit_complete": True, "candidate": support_audit}}
    assert manifest["frozen_spectrum"] == {"-5": 41, "6": 1, "9": 2, "11": 7, "13": 8}
    assert old_integer["spectrum"] == manifest["frozen_spectrum"]
    assert manifest["frozen_minimal_polynomial_descending"] == rank["minimal_polynomial_descending"] == [1, -34, 362, -656, -9483, 38610]
    assert len(manifest["direct_input_sha256"]) == 8
    assert set(manifest["frozen_previous_partial_artifact_sha256"]) == {"spectral_integer_source3_preflight.md"}
    assert rank_audit["arithmetic_class_rejection_count"] == checked_integer["arithmetic_class_rejection_count"] == 6
    assert rank["root"][0]["positive_rank_one_trace"] == 1155
    assert [rank["root"][0]["diagonal"][j] for j in scope["allowed_deletion_index"]] == [9, 1, 25, 81]
    coverage = manifest["hand_proof_coverage"]
    assert coverage["covered_joint_class_index"] == [0] and coverage["full_four_type_domain"] is True
    for flag in ("unique_count_reduction_required", "rank_two_projection_classification_required", "configuration_enumeration_required"):
        assert coverage[flag] is False
    assert coverage["mathematical_review"] == "Independent full-text hand audit PASS; root full-text hand review PASS"
    copied_hand = {
        "count_parameterization_copied_from_hand_proof": ["a", "102-3a", "3a-81", "38-a"],
        "parameter_range_copied_from_hand_proof": "27 <= a <= 34, a integral",
        "frame_bound_copied_from_hand_proof": "a <= 4900/171 < 29",
        "projector_copied_from_hand_proof": "K=40E11 is integral and 0 <= K <= 40I",
        "congruence_copied_from_hand_proof": "K = 2ww^T modulo 5",
        "projector_bound_copied_from_hand_proof": "nB+nD <= 20, hence a >= 30"}
    assert selected(coverage, copied_hand) == copied_hand
    return family(3, INTEGER3 + ".md", INTEGER3 + "_audit.md", {
        "completion_kind": "complete four-type integer rank-one branch excluded by original-frame and integral-projector capacity bounds",
        "verified_inherited_branch_identity": identity, "complete_ordinary_deck_size": 10,
        "complete_count_row_count": 5, "complete_count_column_count": 4,
        "full_allowed_deletion_index": scope["allowed_deletion_index"], "full_column_by_allowed_index": scope["full_column_by_allowed_index"],
        "full_target": record["target"], "frozen_input_audit": manifest["frozen_input_audit"], "hand_proof_coverage": coverage,
        "proof_artifact_sha256": manifest["proof_artifact_sha256"],
        "frozen_previous_partial_artifact_sha256": manifest["frozen_previous_partial_artifact_sha256"]})


def source36(inputs, base):
    name = INTEGER36 + "_closure_manifest.json"
    inputs.bind(name, MANIFEST_SHA[name])
    manifest = inputs.get(name)
    assert manifest["format_version"] == 1 and manifest["source_id"] == 36
    assert manifest["packaging_only"] is True and manifest["mathematical_program_or_proof_replay_run"] is False
    assert manifest["cpu_limit_seconds"] == 1
    assert manifest["producer_file"] == INTEGER36 + "_closure_manifest.py"
    assert manifest["producer_sha256"] == FINAL_EVIDENCE[manifest["producer_file"]]
    inputs.bind(manifest["producer_file"], manifest["producer_sha256"])
    for path, metadata in manifest["input_file"].items():
        inputs.bind(path, metadata["sha256"])
        assert len(inputs.read(path)) == metadata["bytes"]
    record, rank, rank_audit, support, support_audit, identity = integer_scope(inputs, base, 36, [1, 3, 5, 8, 9, 12, 15, 16], 17, 10, 3)
    assert manifest["spectrum_key"] == base["keys"][36]
    assert manifest["source_polynomial_record"] == inputs.get(SOURCE)["polynomial"][35]
    assert manifest["complete_ordinary_deck"] == selected(record, manifest["complete_ordinary_deck"])
    assert manifest["complete_ordinary_deck"]["deck"] == record["deck"]
    assert manifest["rank_one_parent"] == selected(rank, manifest["rank_one_parent"]) and manifest["rank_one_saved_audit"] == rank_audit
    copied_support = manifest["projection_support_parent"]
    expected_support = {field: support[field] for field in copied_support if field != "factor_identity"}
    assert len(copied_support["factor_identity"]) == len(support["factor"]) == 5
    expected_support["factor_identity"] = [selected(original, saved) for original, saved in zip(support["factor"], copied_support["factor_identity"])]
    assert copied_support == expected_support and manifest["projection_support_saved_audit"] == support_audit
    assert manifest["full_rank_one_allowed_deletion_index"] == rank["joint_class"][0]["allowed_deletion_index"]
    upstream = inputs.get("spectral_exclusion_summary_last_quadratic.json")
    assert manifest["upstream_B26"] == selected(upstream, manifest["upstream_B26"])
    assert manifest["upstream_parent"] == selected(one_candidate(upstream, 36), manifest["upstream_parent"])
    assert manifest["upstream_parent"] == selected(base["old_rows"][36], manifest["upstream_parent"])
    proof = manifest["accepted_hand_proof"]
    assert proof["conclusion"] == "source_36_entire_parent_excluded"
    assert proof["count_witness_support_pruning_used"] is proof["mathematical_verification_performed_by_this_script"] is False
    assert proof["necessary_parameter_pair_e_u"] == [[0, 4], [1, 3], [1, 4], [2, 3], [2, 4]]
    assert proof["closure_case"] == ["u=4: all signs, PSD balance, common A projection", "u=3: mixed signs, common A projection",
                                     "u=3: equal signs, all e-prime, C-coordinate compatibility"]
    assert [proof[key] for key in ("preflight", "preflight_full_audit", "closure", "closure_full_audit", "linked_u4_note")] == FINAL_GROUPS["source36"][:5]
    assert proof["old_linked_two_core_note"] == "spectral_rank_one_two_core.md"
    assert set(FINAL_GROUPS["source36"][:5]) <= set(manifest["input_file"])
    assert len(manifest["input_file"]) == 15
    assert rank["root"][0]["positive_rank_one_trace"] == 225 and rank_audit["arithmetic_class_rejection_count"] == 5
    allowed = manifest["full_rank_one_allowed_deletion_index"]
    columns = [record["deck"][j] for j in allowed]
    assert columns == [[1, 1, -5, -3, 2, 1], [1, 1, -5, -3, 4, 2], [1, 1, -5, -2, 2, 0], [1, 1, -5, -2, 4, 1],
                       [1, 1, -5, -1, 1, 0], [1, 1, -5, -1, 3, 1], [1, 1, -5, 0, 3, 0], [1, 1, -5, 1, 2, 0]]
    assert record["target"] == [59, 59, -295, -127, 140, 56]
    return family(36, INTEGER36 + "_closure.md", INTEGER36 + "_closure_audit.md", {
        "completion_kind": "complete eight-type integer rank-one branch, five count cases, and all core-sign configurations excluded by common projections",
        "verified_inherited_branch_identity": identity, "complete_ordinary_deck_size": 17,
        "complete_count_row_count": 6, "complete_count_column_count": 8,
        "full_allowed_deletion_index": allowed, "full_column_by_allowed_index": columns, "full_target": record["target"],
        "rank_one_saved_audit": rank_audit, "projection_support_saved_audit": support_audit,
        "accepted_hand_proof": proof, "frozen_hand_preflight_status_preserved": True,
        "all_five_count_cases_and_all_actual_signs_covered": True,
        "count_parameterization_copied_from_hand_proof": ["18+e+2u", "18-u", "e", "2-e", "18-2e-2u", "0", "0", "3+e+u"],
        "projector_capacity_bound_copied_from_hand_proof": "all A projection vectors coincide, so a<=21; every core case forces a>=25"})


def field_scope(inputs, base, i, prefix):
    frame, audit = [inputs.get(prefix + suffix) for suffix in ("_frame.json", "_audit.json")]
    flags(audit, ("audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"))
    parent, checked = [one_candidate(data, i) for data in (frame, audit)]
    assert parent["complete"] is True and parent["excluded"] is checked["excluded"] is False
    assert checked["profile_audit"] == checked["frame_audit"] == "pass"
    record = ordinary(inputs, base, i, parent["ordinary_record_file"], parent["ordinary_record_sha256"])
    identities, retained = [], set()
    assert len(parent["branch"]) == len(checked["verified_inherited_branch"]) == checked["inherited_branch_count"]
    for position, (branch, audited) in enumerate(zip(parent["branch"], checked["verified_inherited_branch"])):
        projection = branch["inherited_projection_identity"]
        assert projection == audited["inherited_projection_identity"] and projection["inherited_branch_index"] == position
        inputs.bind(projection["source_file"], projection["source_sha256"])
        assert branch["before_field_allowed_deletion_index"] == audited["before_field_allowed_deletion_index"]
        assert branch["omitted_all_zero_joint_class"] == audited["omitted_all_zero_joint_class"]
        assert len(branch["leaf"]) == audited["verified_joint_leaf_count"]
        infeasible = []
        for leaf in branch["leaf"]:
            status = leaf["configuration"]["status"]
            assert status in ("infeasible", "rationally feasible")
            identities.append({"inherited_projection_identity": projection,
                               **{field: leaf[field] for field in ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index")},
                               "configuration_status": status})
            infeasible.append(status == "infeasible")
            if status == "rationally feasible":
                retained.update(leaf["allowed_deletion_index"])
        assert branch["excluded"] is audited["excluded"] is all(infeasible)
    assert identities == checked["verified_leaf_identity"]
    assert len(identities) == checked["verified_joint_leaf_count"] == checked["joint_leaf_count_before_lp"]
    assert parent["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == sorted(retained)
    assert len(checked["inherited_support_rejected_branch"]) == checked["support_rejected_branch_count"]
    return parent, checked, identities, record


def source891(inputs, base):
    name = GEOMETRY891 + "_manifest.json"
    manifest = hand_manifest(inputs, name, 891)
    assert len(manifest["direct_input_sha256"]) == 6
    assert set(manifest["frozen_previous_partial_artifact_sha256"]) == {"spectral_quadratic_field_no_integer_source891_hand.md"}
    parent, checked, identities, record = field_scope(inputs, base, 891, "spectral_quadratic_field")
    profile = one_candidate(inputs.get("spectral_quadratic_field_profile.json"), 891)
    resultant = one_candidate(inputs.get("spectral_resultant_squareclass_profile.json"), 891)
    assert len(parent["branch"]) == len(profile["branch"]) == 1
    branch, partition = parent["branch"][0], profile["branch"][0]
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_two",
                  "source_file": "spectral_low_rank_projection_screen_record/source-891.json",
                  "source_sha256": "be0144288bb433cc55f6b36f5446cfe06871bf657535e8cdbfe809832a11e897", "projection_joint_class_index": 5}
    assert branch["inherited_projection_identity"] == selected(partition, projection) == projection
    allowed = [0, 3, 12, 15, 17, 27, 38, 54, 60, 73, 88, 89, 102, 103, 129, 142, 152, 164]
    before = [0, 3, 12, 15, 17, 27, 31, 38, 54, 60, 73, 88, 89, 102, 103, 129, 134, 142, 152, 164]
    assert branch["before_field_allowed_deletion_index"] == partition["allowed_deletion_index"] == before
    assert parent["inherited_union_deletion_index"] == profile["inherited_union_deletion_index"] == before
    assert branch["omitted_all_zero_joint_class"] == partition["omitted_joint_class"] == []
    assert len(branch["leaf"]) == len(partition["joint_class"]) == 3
    expected_identities = [{"inherited_projection_identity": projection, "joint_leaf_index": j,
                            "field_class_index_by_factor": [j], "allowed_deletion_index": domain,
                            "configuration_status": "rationally feasible" if j == 0 else "infeasible"}
                           for j, domain in enumerate((allowed, [31], [134]))]
    assert identities == expected_identities
    scope = {field: branch[field] for field in ("inherited_projection_identity", "before_field_allowed_deletion_index", "omitted_all_zero_joint_class")}
    scope["leaf"] = [{**{field: leaf[field] for field in ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index",
                                                        "full_column_by_allowed_index", "full_target", "factor_frame")},
                      "frozen_configuration_status": leaf["configuration"]["status"]} for leaf in branch["leaf"]]
    scope.update({"frozen_retained_union_deletion_index": parent["retained_union_deletion_index"],
                  "frozen_audit_verified_leaf_identity": checked["verified_leaf_identity"],
                  "frozen_audit_verified_inherited_branch": checked["verified_inherited_branch"],
                  "frozen_audit_inherited_support_rejected_branch": checked["inherited_support_rejected_branch"]})
    assert manifest["complete_inherited_scope"] == scope
    assert checked["inherited_support_rejected_branch"] == profile["support_rejected_branch"] == []
    for j, leaf in enumerate(branch["leaf"]):
        assert leaf["joint_leaf_index"] == j
        assert partition["joint_class"][j] == selected(leaf, partition["joint_class"][j])
        assert len(leaf["factor_frame"]) == 1 and len(leaf["full_target"]) == 8
        assert len(leaf["allowed_deletion_index"]) == len(leaf["full_column_by_allowed_index"]) == [18, 1, 1][j]
        factor_frame = leaf["factor_frame"][0]
        matched = [item for item in partition["factor_partition"] if item["factor_position"] == factor_frame["factor_position"]]
        assert len(matched) == 1
        field = matched[0]
        classes = [item for item in field["class"] if item["class_index"] == factor_frame["field_class_index"]]
        assert len(classes) == 1
        field_class = classes[0]
        assert field["factor_polynomial_descending"] == factor_frame["factor_polynomial_descending"]
        assert field_class["representative_deletion_index"] == factor_frame["representative_deletion_index"]
        assert field_class["beta_ascending"] == factor_frame["beta_ascending"]
        assert field_class["allowed_deletion_index"] == leaf["allowed_deletion_index"]
        assert [column[:-1] for column in leaf["full_column_by_allowed_index"]] == [record["deck"][k] for k in leaf["allowed_deletion_index"]]
        assert [column[-1] for column in leaf["full_column_by_allowed_index"]] == factor_frame["scaled_norm_by_allowed_index"]
        assert leaf["full_target"] == ["59", "0", "-472", "78", "784", "-84", "-320", "0"]
    copied = manifest["ordinary_record_identity"]
    assert copied == {"file": parent["ordinary_record_file"], "sha256": parent["ordinary_record_sha256"],
                      **{field: record[field] for field in copied if field not in ("file", "sha256")}}
    for old in (profile, resultant):
        assert old["ordinary_record_file"] == copied["file"] and old["ordinary_record_sha256"] == copied["sha256"]
    assert record["deck_size"] == 174
    assert manifest["frozen_factor_identity"] == resultant
    assert manifest["frozen_minimal_polynomial_descending"] == parent["minimal_polynomial_descending"] == profile["minimal_polynomial_descending"] == resultant["minimal_polynomial_descending"]
    assert manifest["frozen_rebuilt_full_ordinary_target_descending"] == parent["rebuilt_full_ordinary_target_descending"] == profile["rebuilt_full_target_descending"] == list(map(str, record["target"]))
    assert manifest["frozen_quadratic_factor"] == parent["quadratic_factor"] == profile["quadratic_factor"]
    assert resultant["has_simple_integer_root"] is False and resultant["has_simple_quadratic_factor"] is True
    assert len(manifest["frozen_quadratic_factor"]) == 1
    factor = manifest["frozen_quadratic_factor"][0]
    assert factor["factor_index_in_metadata"] == 2 and factor["polynomial_descending"] == [1, -25, 146] and factor["discriminant"] == 41
    assert factor["degree"] == 2 and factor["multiplicity"] == 1 and factor["simple"] is True
    projection_parent = inputs.get(projection["source_file"])["candidate"]
    assert projection_parent["rationally_feasible_joint_class_index"] == [5]
    assert projection_parent["joint_class"][5]["allowed_deletion_index"] == projection_parent["deletion_index_after_feasible_joint_class_union"] == before
    proof = manifest["hand_proof_coverage"]
    assert proof["newly_excluded_joint_leaf_index"] == [0] and proof["previously_excluded_joint_leaf_index"] == [1, 2]
    assert proof["mathematical_review"] == "Independent hand audit PASS; root full-text and scalar hand review PASS"
    leaf = branch["leaf"][0]
    return family(891, GEOMETRY891 + ".md", GEOMETRY891 + "_audit.md", {
        "completion_kind": "complete three-leaf parent excluded by the full-count type15 bound, an integral rank-two projector and a local determinant contradiction",
        "verified_leaf_identity": identities, "sole_retained_leaf_identity": expected_identities[0],
        "inherited_support_rejected_branch": [], "complete_ordinary_deck_size": 174,
        "complete_count_row_count": 8, "complete_count_column_count": 18,
        "full_allowed_deletion_index": allowed, "full_column_by_allowed_index": leaf["full_column_by_allowed_index"], "full_target": leaf["full_target"],
        "complete_inherited_scope": scope, "hand_proof_coverage": proof,
        "proof_artifact_sha256": manifest["proof_artifact_sha256"],
        "frozen_previous_partial_artifact_sha256": manifest["frozen_previous_partial_artifact_sha256"],
        "hand_certificate_copied_without_mathematical_recomputation": {"full_count_type15_upper_bound": 3,
            "integer_projector_scale": 45, "projector_rank": 2, "local_prime": 5,
            "independent_type15_coordinate_count_forced_by_projector_row": 6}})


def complete_groups(inputs, result):
    assert set(FINAL_GROUPS) == {"source" + str(i) for i in EXPECTED_SOURCE_ID}
    names = set().union(*(set(group) for group in FINAL_GROUPS.values()))
    assert len(names) == sum(map(len, FINAL_GROUPS.values())) and names == set(FINAL_EVIDENCE)
    assert len(names) == 29 and len(FINAL_GROUPS["source16"]) == 6 and len(FINAL_GROUPS["source23"]) == 10
    assert result["complete_evidence_group_file"] == FINAL_GROUPS
    inputs.bind_map(FINAL_EVIDENCE)
    assert len(FINAL_GROUPS["source3"]) == len(FINAL_GROUPS["source891"]) == 3 and len(FINAL_GROUPS["source36"]) == 7
    assert all(FINAL_EVIDENCE[name] == digest for name, digest in MANIFEST_SHA.items())


def source16(inputs, base):
    name = FIELD16 + "_closure_manifest.json"
    inputs.bind(name, MANIFEST_SHA[name])
    manifest = inputs.get(name)
    assert manifest["format"] == "source16-accepted-hand-closure-metadata-v1" and manifest["source_id"] == 16
    flags(manifest, ("metadata_only", "metadata_complete", "inherited_status_fields_preserved_without_relabeling"))
    assert manifest["mathematical_recomputation_performed"] is manifest["producer_or_helper_or_old_auditor_imported"] is False
    assert len(manifest["input_manifest"]) == 16
    for path, metadata in manifest["input_manifest"].items():
        inputs.bind(path, metadata["sha256"])
        assert len(inputs.read(path)) == metadata["byte_count"]
    script = FIELD16 + "_closure_manifest.py"
    inputs.bind(script, manifest["producer_sha256"])
    assert manifest["producer_sha256"] == FINAL_EVIDENCE[script]
    resource_data = manifest["resource"]
    assert resource_data["whole_process_cpu_limit_seconds"] == 1 and resource_data["working_cpu_limit_seconds"] == 0.75
    assert resource_data["cpu_seconds_including_import_before_output"] < 0.75
    assert resource_data["post_output_cpu_seconds_reported_on_stdout"] is True and resource_data["metadata_production_launch_ordinal"] == 1
    parent, checked, identities, record = field_scope(inputs, base, 16, "spectral_quadratic_field")
    profile = one_candidate(inputs.get("spectral_quadratic_field_profile.json"), 16)
    support, support_audit = [one_candidate(inputs.get(path), 16) for path in ("spectral_projection_support.json", "spectral_projection_support_audit.json")]
    assert record["deck_size"] == 243 and record["origin"]["original_source_id"] == 16
    assert record["origin"]["source_file"] == "spectral_general_deletion_result.json"
    assert record["origin"]["source_sha256"] == inputs.expected["spectral_general_deletion_result.json"]
    general, enumeration = inputs.get("spectral_general_deletion_result.json"), inputs.get(SOURCE)
    old_candidate = one_candidate(general, 16)
    assert all(record[key] == value for key, value in old_candidate.items() if key != "source_id")
    assert manifest["raw_source_identity"] == {
        "general_deletion_header": {key: value for key, value in general.items() if key != "candidate"},
        "general_deletion_source_candidate": old_candidate, "ordinary_record": record,
        "enum_header": {key: value for key, value in enumeration.items() if key != "polynomial"},
        "enum_matching_method": "exact equality of full coefficient array", "enum_zero_based_polynomial_index": 15,
        "enum_polynomial_record": enumeration["polynomial"][15], "source_id_anchor": "general deletion candidate source_id and ordinary origin"}
    copied_sources = [("raw_support", "spectral_projection_support.json"), ("raw_support_audit", "spectral_projection_support_audit.json"),
                      ("raw_quadratic_profile", "spectral_quadratic_field_profile.json"), ("raw_quadratic_frame", "spectral_quadratic_field_frame.json"),
                      ("raw_quadratic_audit", "spectral_quadratic_field_audit.json")]
    for prefix, path in copied_sources:
        original = inputs.get(path)
        assert manifest[prefix + "_header"] == {key: value for key, value in original.items() if key != "candidate"}
        assert manifest[prefix + "_source_candidate"] == one_candidate(original, 16)
    low_rank_name = "spectral_low_rank_projection_screen_record/source-16.json"
    low_rank = inputs.get(low_rank_name)
    assert manifest["raw_low_rank_record"] == low_rank
    assert low_rank["source_id"] == low_rank["candidate"]["source_id"] == 16
    assert low_rank["complete"] is low_rank["candidate"]["complete"] is True
    for candidate in (low_rank["candidate"], support, profile):
        assert candidate["complete"] is True
        assert candidate["ordinary_record_file"] == parent["ordinary_record_file"] and candidate["ordinary_record_sha256"] == parent["ordinary_record_sha256"]
    assert support["parent_excluded"] is support_audit["parent_excluded"] is False
    assert support["projection_branch_count"] == support_audit["projection_branch_count"] == 2 and len(support["case"]) == 3
    assert support_audit["audit"] == "pass" and support_audit["excluded_projection_branch_count"] == 1
    assert support["case"][0]["family"] == "ordinary" and support["case"][0]["allowed_deletion_index"] == list(range(243))
    assert len(low_rank["candidate"]["joint_class"]) == 6 and low_rank["candidate"]["rationally_feasible_joint_class_index"] == [4, 5]
    assert low_rank["candidate"]["excluded"] is support["case"][0]["excluded"] is False
    for j, joint in enumerate(low_rank["candidate"]["joint_class"]):
        assert joint["configuration"]["status"] == ("infeasible" if j < 4 else "rationally feasible")
    for case_number, class_number in ((1, 4), (2, 5)):
        case = support["case"][case_number]
        assert case["family"] == "rank_two" and case["source_file"] == low_rank_name and case["joint_class_index"] == class_number
        assert case["allowed_deletion_index"] == low_rank["candidate"]["joint_class"][class_number]["allowed_deletion_index"]
        assert case["excluded"] == (case_number == 1)
    assert support["case"][1]["allowed_deletion_index"] == [0, 6, 50, 97, 140, 184]
    assert len(parent["branch"]) == len(profile["branch"]) == 1 and len(identities) == 2
    branch, partition = parent["branch"][0], profile["branch"][0]
    projection = {"inherited_branch_index": 0, "support_case_index": 2, "family": "rank_two", "source_file": low_rank_name,
                  "source_sha256": inputs.expected[low_rank_name], "projection_joint_class_index": 5}
    assert branch["inherited_projection_identity"] == selected(partition, projection) == projection
    before = [1, 5, 7, 10, 25, 31, 35, 71, 73, 82, 91, 100, 130, 147, 151, 193, 212]
    allowed = [1, 5, 7, 10, 25, 31, 35, 73, 82, 91, 100, 130, 147, 193, 212]
    expected = [{"inherited_projection_identity": projection, "joint_leaf_index": j, "field_class_index_by_factor": [j],
                 "allowed_deletion_index": domain, "configuration_status": "rationally feasible" if j == 0 else "infeasible"}
                for j, domain in enumerate((allowed, [71, 151]))]
    assert identities == expected
    assert branch["before_field_allowed_deletion_index"] == partition["allowed_deletion_index"] == support["case"][2]["allowed_deletion_index"] == before
    assert parent["inherited_union_deletion_index"] == profile["inherited_union_deletion_index"] == before
    assert branch["omitted_all_zero_joint_class"] == partition["omitted_joint_class"] == []
    rejected = {"support_case_index": 1, "family": "rank_two", "source_file": low_rank_name, "projection_joint_class_index": 4}
    assert checked["inherited_support_rejected_branch"] == profile["support_rejected_branch"] == [rejected]
    assert parent["retained_union_deletion_index"] == manifest["retained_leaf_full_allowed_deletion_index"] == allowed
    assert parent["quadratic_factor"] == profile["quadratic_factor"] and len(parent["quadratic_factor"]) == 1
    quadratic = parent["quadratic_factor"][0]
    assert quadratic["polynomial_descending"] == [1, -23, 114] and quadratic["factor_index_in_metadata"] == 3
    assert quadratic["discriminant"] == 73 and quadratic["degree"] == 2
    assert quadratic["multiplicity"] == 1 and quadratic["simple"] is True
    assert parent["minimal_polynomial_descending"] == profile["minimal_polynomial_descending"] == [1, -51, 952, -7146, 3997, 205917, -733590]
    target = ["59", "118", "-354", "-664", "157", "324", "0"]
    assert parent["rebuilt_full_ordinary_target_descending"] == profile["rebuilt_full_target_descending"] == list(map(str, record["target"])) == target[:-1]
    assert len(branch["leaf"]) == len(partition["joint_class"]) == 2
    leaves = []
    for j, (leaf, joint) in enumerate(zip(branch["leaf"], partition["joint_class"])):
        assert leaf["joint_leaf_index"] == j and leaf["allowed_deletion_index"] == [allowed, [71, 151]][j]
        assert leaf["field_class_index_by_factor"] == [j] and joint == selected(leaf, joint)
        assert leaf["full_target"] == target and len(leaf["factor_frame"]) == 1
        factor = leaf["factor_frame"][0]
        assert factor["factor_position"] == 0 and factor["field_class_index"] == j and factor["factor_polynomial_descending"] == [1, -23, 114]
        assert len(leaf["full_column_by_allowed_index"]) == len(factor["scaled_norm_by_allowed_index"]) == [15, 2][j]
        for k, column, norm in zip(leaf["allowed_deletion_index"], leaf["full_column_by_allowed_index"], factor["scaled_norm_by_allowed_index"]):
            assert column == record["deck"][k] + [norm]
        leaves.append({"inherited_projection_identity": projection, "raw_leaf": leaf,
                       "ordered_factor_coordinate": [{"factor_position": factor["factor_position"], "field_class_index": factor["field_class_index"],
                                                       "allowed_deletion_index": leaf["allowed_deletion_index"],
                                                       "beta_ascending_in_allowed_order": [factor["beta_ascending"][str(k)] for k in leaf["allowed_deletion_index"]]}]})
    assert manifest["all_inherited_leaf_in_original_order"] == leaves
    assert branch["leaf"][1]["configuration"] == {"status": "infeasible", "certificate": [23, 0, 0, 2, -1, -2, -2], "margin": -776, "iteration": 3}
    proof = manifest["accepted_hand_proof"]
    assert proof["source_id"] == 16 and proof["complete_parent_exclusion"] is True
    assert proof["decision_origin"] == "B28 accepted hand proof and independent full-text audit"
    assert proof["mathematical_program_launch_count_for_hand_proof"] == proof["mathematical_program_cpu_seconds_for_hand_proof"] == 0
    assert proof["new_manifest_is_a_mathematical_checker"] is False
    assert set(proof["proof_files"]) | {name, script} == set(FINAL_GROUPS["source16"])
    assert len(proof["proof_files"]) == 4 and all(FINAL_EVIDENCE[path] == digest for path, digest in proof["proof_files"].items())
    inputs.bind_map(proof["proof_files"])
    return family(16, FIELD16 + "_closure.md", FIELD16 + "_closure_audit.md", {
        "completion_kind": "complete fifteen-type leaf excluded after the exhaustive integral-lattice reduction by a common projector row parity contradiction",
        "verified_leaf_identity": identities, "sole_retained_leaf_identity": expected[0],
        "inherited_support_rejected_branch": [rejected], "complete_ordinary_deck_size": 243,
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


def source23(inputs, base):
    name = FIELD23 + "_terminal_closure_manifest.json"
    inputs.bind(name, MANIFEST_SHA[name])
    manifest = inputs.get(name)
    assert manifest["format_version"] == 1 and manifest["source_id"] == 23
    flags(manifest, ("complete", "parent_frame_complete", "all_original_leaf_and_support_branch_coverage_complete",
                     "theoretical_exclusion_independently_audited", "whole_parent_exclusion"))
    assert manifest["source_file"] == SOURCE and manifest["source_sha256"] == SOURCE_SHA
    assert manifest["spectrum_key"] == base["keys"][23] and manifest["F_coefficient_descending"] == base["coefficients"][23]
    assert manifest["excluded_source_id"] == [23] and manifest["new_global_exclusion_count"] == 1
    for flag in ("metadata_independent_execution_audit_complete", "mathematical_certificates_recomputed", "linear_programs_run",
                 "enumeration_run", "polynomial_or_square_root_computation_run"):
        assert manifest[flag] is False
    assert manifest["whole_process_cpu_budget_seconds"] == 1 and manifest["process_cpu_seconds_including_import_before_output"] < 1
    inputs.bind_map(manifest["input_sha256"])
    inputs.bind_map(manifest["hand_proof_sha256"])
    assert len(manifest["input_sha256"]) == 21 and len(manifest["hand_proof_sha256"]) == 8
    script = FIELD23 + "_terminal_closure_manifest.py"
    inputs.bind(script, manifest["manifest_script_sha256"])
    assert manifest["manifest_script_sha256"] == FINAL_EVIDENCE[script]
    assert set(manifest["hand_proof_sha256"]) | {script, name} == set(FINAL_GROUPS["source23"])
    assert all(FINAL_EVIDENCE[path] == digest for path, digest in manifest["hand_proof_sha256"].items())
    parent, checked, identities, record = field_scope(inputs, base, 23, "spectral_quadratic_field_tail")
    profile = one_candidate(inputs.get("spectral_quadratic_field_tail_profile.json"), 23)
    incoming = one_candidate(inputs.get("spectral_quadratic_field_tail_scope.json"), 23)
    resultant = one_candidate(inputs.get("spectral_resultant_squareclass_profile.json"), 23)
    assert manifest["ordinary_record_file"] == parent["ordinary_record_file"] and manifest["ordinary_record_sha256"] == parent["ordinary_record_sha256"]
    assert record["deck_size"] == manifest["ordinary_deck_size"] == 480
    assert manifest["minimal_polynomial_descending"] == parent["minimal_polynomial_descending"] == profile["minimal_polynomial_descending"] == resultant["minimal_polynomial_descending"] == [1, -51, 948, -7034, 3221, 203885, -707850]
    assert parent["quadratic_factor"] == profile["quadratic_factor"] and len(parent["quadratic_factor"]) == 1
    quadratic = parent["quadratic_factor"][0]
    assert quadratic["polynomial_descending"] == manifest["simple_quadratic_factor_descending"] == [1, -23, 110]
    assert quadratic["simple"] is True and quadratic["multiplicity"] == 1 and quadratic["factor_index_in_metadata"] == 3
    assert manifest["characteristic_polynomial"] == "(x+5)^41*(x-9)*(x-11)^11*(x-13)^4*(x^2-23*x+110)"
    target = ["59", "118", "-413", "-810", "202", "484", "0"]
    assert manifest["full_augmented_target"] == target
    assert manifest["full_ordinary_target"] == parent["rebuilt_full_ordinary_target_descending"] == profile["rebuilt_full_target_descending"] == list(map(str, record["target"])) == target[:-1]
    assert manifest["parent_profile_independent_audit"] == manifest["parent_frame_independent_audit"] == "pass"
    assert len(parent["branch"]) == len(profile["branch"]) == len(incoming["branch"]) == manifest["original_quadratic_branch_count"] == 2
    assert [len(branch["leaf"]) for branch in parent["branch"]] == [152, 197]
    assert len(identities) == manifest["original_joint_leaf_count"] == len(manifest["all_original_joint_leaf"]) == 349
    old_name = "spectral_rank_one_odd.json"
    old_file, old_audit_file = inputs.get(old_name), inputs.get("spectral_rank_one_odd_audit.json")
    assert old_audit_file["audit_complete"] is True
    old, old_audit = one_candidate(old_file, 23), one_candidate(old_audit_file, 23)
    assert manifest["older_rank_one_parent_audit"] == old_audit
    assert old["record_file"] == old_audit["record_file"] == parent["ordinary_record_file"]
    assert old["record_sha256"] == old_audit["record_sha256"] == parent["ordinary_record_sha256"]
    assert old["excluded"] is old_audit["excluded"] is False
    assert old["rationally_feasible_joint_class_index"] == [0, 1, 2]
    assert old_audit["joint_branch_count"] == len(old["joint_class"]) == old_audit["verified_rational_witness_count"] == 3
    assert old_audit["zero_trace_omitted_cartesian_branch_count"] == old_audit["verified_farkas_count"] == 0
    support_file, support_audit_file = inputs.get("spectral_projection_support.json"), inputs.get("spectral_projection_support_audit.json")
    assert support_audit_file["audit_complete"] is True
    support, support_audit = one_candidate(support_file, 23), one_candidate(support_audit_file, 23)
    assert support["complete"] is True and support["parent_excluded"] is support_audit["parent_excluded"] is False
    assert support["ordinary_record_file"] == parent["ordinary_record_file"] and support["ordinary_record_sha256"] == parent["ordinary_record_sha256"]
    assert len(support["case"]) == 4 and support["projection_branch_count"] == support_audit["projection_branch_count"] == 3
    assert support_audit["excluded_projection_branch_count"] == 1 and support_audit["audit"] == "pass"
    assert support["case"][0]["family"] == "ordinary" and support["case"][0]["allowed_deletion_index"] == list(range(480))
    projection_branches = []
    for j, (joint, case) in enumerate(zip(old["joint_class"], support["case"][1:])):
        assert case["family"] == "rank_one" and case["source_file"] == old_name and case["joint_class_index"] == j
        assert case["allowed_deletion_index"] == joint["allowed_deletion_index"]
        assert joint["configuration"]["status"] == "rationally feasible" and case["excluded"] == (j == 2)
        projection_branches.append({"support_case_index": j + 1, "projection_joint_class_index": j,
                                    "family": "rank_one", "source_file": old_name, "source_sha256": inputs.expected[old_name],
                                    "allowed_deletion_index": joint["allowed_deletion_index"],
                                    "full_ordinary_column_by_allowed_index": [record["deck"][k] for k in joint["allowed_deletion_index"]],
                                    "original_rational_status": "rationally feasible", "inherited_support_excluded": case["excluded"]})
    assert manifest["original_projection_branch"] == projection_branches and manifest["original_projection_branch_count"] == 3
    rejected = {"support_case_index": 3, "family": "rank_one", "source_file": old_name, "projection_joint_class_index": 2}
    assert manifest["inherited_support_rejected_branch"] == checked["inherited_support_rejected_branch"] == profile["support_rejected_branch"] == [rejected]
    assert incoming["support_rejected_branch"] == [{**rejected, "source_sha256": inputs.expected[old_name]}]
    assert len(projection_branches[2]["allowed_deletion_index"]) == 108
    retained_domain = {(0, 0): [1, 22, 31, 86, 117, 274, 340], (1, 0): [0, 5, 19, 68, 80, 82, 270, 313],
                       (1, 1): [1, 8, 22, 31, 57, 86, 172, 295, 340, 464]}
    hand_coverage = {(0, 0): "complete ordinary-column parity contradiction in the original hand proof",
                     (1, 0): "type-270 lower bound six contradicts geometric capacity four in the original hand proof",
                     (1, 1): "original H/J exclusions, complete terminal count reduction, and both four/five-neighbor closure cases"}
    all_leaves, retained_leaves = [], []
    for b, (branch, partition, incoming_branch) in enumerate(zip(parent["branch"], profile["branch"], incoming["branch"])):
        projection = {"inherited_branch_index": b, "support_case_index": b + 1, "family": "rank_one",
                      "source_file": old_name, "source_sha256": inputs.expected[old_name], "projection_joint_class_index": b}
        assert branch["inherited_projection_identity"] == selected(partition, projection) == selected(incoming_branch, projection) == projection
        before = branch["before_field_allowed_deletion_index"]
        assert before == partition["allowed_deletion_index"] == incoming_branch["allowed_deletion_index"] == old["joint_class"][b]["allowed_deletion_index"]
        assert len(before) == [170, 214][b] and branch["omitted_all_zero_joint_class"] == partition["omitted_joint_class"] == []
        assert len(branch["leaf"]) == len(partition["joint_class"])
        for j, (leaf, joint) in enumerate(zip(branch["leaf"], partition["joint_class"])):
            assert leaf["joint_leaf_index"] == j and joint == selected(leaf, joint)
            assert leaf["full_target"] == target and len(leaf["factor_frame"]) == 1
            indices, factor = leaf["allowed_deletion_index"], leaf["factor_frame"][0]
            assert unique(indices) <= set(before)
            assert len(indices) == len(leaf["full_column_by_allowed_index"]) == len(factor["scaled_norm_by_allowed_index"])
            assert factor["factor_polynomial_descending"] == [1, -23, 110] and factor["field_class_index"] == leaf["field_class_index_by_factor"][0]
            for k, column, norm in zip(indices, leaf["full_column_by_allowed_index"], factor["scaled_norm_by_allowed_index"]):
                assert column == record["deck"][k] + [norm]
            fields = [field for field in partition["factor_partition"] if field["factor_position"] == factor["factor_position"]]
            assert len(fields) == 1
            classes = [item for item in fields[0]["class"] if item["class_index"] == factor["field_class_index"]]
            assert len(classes) == 1
            field_class = classes[0]
            assert field_class["allowed_deletion_index"] == indices
            assert field_class["representative_deletion_index"] == factor["representative_deletion_index"]
            assert field_class["beta_ascending"] == factor["beta_ascending"]
            item = {"inherited_projection_identity": projection,
                    **{field: leaf[field] for field in ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index",
                                                       "full_column_by_allowed_index", "full_target", "factor_frame")},
                    "original_configuration_status": leaf["configuration"]["status"],
                    "frozen_leaf_sha256": sha(json.dumps(leaf, sort_keys=True, separators=(",", ":")).encode()),
                    "old_independent_leaf_audit": "pass", "complete_leaf_excluded": True}
            if (b, j) in retained_domain:
                assert leaf["configuration"]["status"] == "rationally feasible" and indices == retained_domain[(b, j)]
                item.update({"exclusion_source": "complete hand proof", "hand_proof_coverage": hand_coverage[(b, j)]})
                retained_leaves.append(item)
            else:
                assert leaf["configuration"]["status"] == "infeasible"
                item["exclusion_source"] = "frozen full-row Farkas certificate independently verified in spectral_quadratic_field_tail_audit.json"
            all_leaves.append(item)
    assert all_leaves == manifest["all_original_joint_leaf"] and retained_leaves == manifest["original_retained_leaf"]
    assert len(all_leaves) - len(retained_leaves) == manifest["inherited_full_row_farkas_leaf_count"] == 346
    assert len(retained_leaves) == manifest["original_retained_leaf_count"] == 3
    assert len(parent["inherited_union_deletion_index"]) == 303 and len(parent["retained_union_deletion_index"]) == 20
    assert manifest["hand_proof_independent_audit_mode"] == "four frozen Markdown audits accepted by Root"
    return family(23, FIELD23 + "_terminal_closure.md", FIELD23 + "_terminal_closure_audit.md", {
        "completion_kind": "all three retained quadratic leaves excluded by complete integer-count and common-projection hand geometry",
        "verified_leaf_identity": identities, "original_retained_leaf": retained_leaves,
        "inherited_support_rejected_branch": [rejected], "original_projection_branch": projection_branches,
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
            "five_neighbor_remainder_capacity": 10, "five_neighbor_remainder_count": 12, "four_neighbor_type86_capacity": 2}})


def check_union(result, base, families):
    assert list(families) == METHOD and result["family_coverage"] == {name: data["coverage"] for name, data in families.items()}
    cuts = {name: data["excluded"] for name, data in families.items()}
    assert list(cuts.values()) == EXPECTED_CUT
    assert set().union(*cuts.values()) == ROOT_ACCEPTED_CUT and sum(map(len, cuts.values())) == 5
    assert ROOT_ACCEPTED_CUT <= base["remaining"] and not ROOT_ACCEPTED_CUT & base["excluded"]
    assert all(data["completed"] == data["selected"] == data["excluded"] and not data["pending"] and not data["retained"] for data in families.values())
    excluded, remaining = base["excluded"] | ROOT_ACCEPTED_CUT, base["remaining"] - ROOT_ACCEPTED_CUT
    assert len(excluded) == 1716 and remaining == {38, 55}
    assert not set(METHOD) & set(base["methods"])
    methods = {**base["methods"], **cuts}
    assert set().union(*methods.values()) == excluded and sum(map(len, methods.values())) == 1716
    old_rows, rows = base["old_rows"], base["rows"]
    simple = {i for i, row in old_rows.items() if row["simple_integer_classification"] == "has-simple-integer-root"}
    no_simple = {i for i, row in old_rows.items() if row["simple_integer_classification"] == "no-simple-integer-root"}
    high = unique(base["base"]["profile_high_degree_only_source_id"])
    assert len(simple) == 289 and len(no_simple) == 353 and not simple & no_simple
    assert base["remaining"] & simple == {3, 23, 36, 38, 55} and base["remaining"] & no_simple == {16, 891}
    assert remaining & simple == {38, 55} and not remaining & no_simple
    assert {3, 23, 36} <= simple and {16, 891} <= no_simple and len(high) == 258 and not high & remaining
    assert no_simple <= excluded
    old_class = base["r1"]
    domain = unique(old_class["selected_source_id"])
    norm_cut, norm_retained = unique(old_class["norm_frame_excluded_source_id"]), unique(old_class["norm_frame_retained_source_id"])
    assert len(domain) == 28 and len(norm_cut) == 19 and len(norm_retained) == 9
    assert not norm_cut & norm_retained and norm_cut | norm_retained == domain and ROOT_ACCEPTED_CUT & domain == {23}
    assert old_class["completed_source_id"] == sorted(domain)
    cumulative = dict(old_class)
    cumulative["completed_still_globally_remaining_source_id"] = []
    cumulative["norm_frame_retained_but_globally_excluded_source_id"] = [23, 75, 79, 80, 102, 129, 217, 263, 1042]
    assert result["previous_r1_quadratic_cumulative_coverage"] == old_class
    assert result["r1_quadratic_cumulative_coverage"] == cumulative
    assert not domain & remaining
    for i in sorted(rows):
        historical = old_rows[i]
        expected = dict(historical)
        expected.update({"previous_summary_file": BASE + ".json", "previous_summary_status": historical["status"],
                         "previous_new_parent_exclusion_evidence": historical.get("new_parent_exclusion_evidence", []),
                         "previous_r1_quadratic_latest_classification_status": historical["r1_quadratic_latest_classification_status"],
                         "previous_r1_quadratic_latest_classification_complete": historical["r1_quadratic_latest_classification_complete"],
                         "exclusion_method": [name for name, ids in methods.items() if i in ids], "new_parent_exclusion_evidence": [name for name, ids in cuts.items() if i in ids],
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
        "new_excluded_source_id": EXPECTED_SOURCE_ID, "new_excluded_count": 5,
        "raw_new_evidence_source_id": {name: sorted(ids) for name, ids in cuts.items()}, "new_method_source_id": {name: sorted(ids) for name, ids in cuts.items()},
        "new_evidence_raw_exclusion_count": 5, "new_evidence_union_count": 5, "new_evidence_duplicate_count": 0,
        "new_evidence_overlap_source_id": {}, "new_evidence_already_excluded_source_id": [], "new_evidence_already_excluded_count": 0,
        "selected_evidence_already_excluded_source_id": [], "selected_evidence_already_excluded_count": 0,
        "new_evidence_selected_source_id": EXPECTED_SOURCE_ID, "new_evidence_selected_parent_count": 5,
        "new_evidence_completed_source_id": EXPECTED_SOURCE_ID, "new_evidence_completed_parent_count": 5,
        "new_evidence_pending_source_id": [], "new_evidence_pending_parent_count": 0,
        "new_hand_proof_source_id": EXPECTED_SOURCE_ID, "new_numerical_mathematical_certificate_count": 0,
        "exclusion_method_count": {name: len(ids) for name, ids in methods.items()}, "method_source_id": {name: sorted(ids) for name, ids in methods.items()},
        "unconditional_excluded_count": 1716, "remaining_count": 2, "remaining_ordinary_feasible_count": 2,
        "ordinary_pending_count": 0, "ordinary_completed_count": 1214, "ordinary_excluded_count": 572, "ordinary_rationally_feasible_count": 642,
        "simple_integer_classification_domain_count": 642, "simple_integer_spectrum_count": 289, "no_simple_integer_spectrum_count": 353,
        "remaining_simple_integer_count": 2, "remaining_no_simple_integer_count": 0,
        "remaining_simple_integer_source_id": [38, 55], "remaining_no_simple_integer_source_id": [],
        "profile_high_degree_only_source_id": sorted(high),
        "remaining_high_degree_only_count": 0, "remaining_high_degree_only_source_id": [], "remaining_no_simple_integer_with_simple_quadratic_count": 0,
        "all_no_simple_integer_classification_spectra_excluded": True,
        "matrix_existence_status": "unsolved", "status_count": {"excluded": 1716, "ordinary-feasible": 2},
        "excluded_source_id": sorted(excluded), "remaining_source_id": sorted(remaining),
        "deduplication_rule": "Each accepted complete hand proof excludes one distinct final-B27 survivor; every complete inherited domain and accepted full hand audit is bound",
        "scope": "B28 complete-parent union of accepted integral-projector, common-projection and local-discriminant hand exclusions; matrix existence remains unresolved",
        "whole_parent_completion_gate": "Every counted parent has complete inherited alternative coverage and a frozen accepted full hand audit; no new numerical mathematical proof is claimed",
        "classification_completion_rule": "All 28 R1 quadratic parents retain their frozen rational norm-frame classification; the final retained source23 is now globally excluded by downstream hand geometry",
        "excluded_from_union_scope": ["new partial investigations of remaining sources", "conditional local graph exclusions without complete global parent coverage"],
        "limitation": "Remaining rational counts and projected frames do not construct Seidel matrices; a complete frozen metadata union does not mean the exploration is complete.",
    }
    for name, value in expected_top.items():
        assert result[name] == value, name
    flags(result, ("summary_complete", "source_enumeration_complete", "admissible_deletion_complete", "all_selected_new_evidence_parents_examined", "r1_quadratic_stage_classification_unchanged"))
    for name in ("deletion_complete", "inherited_simple_integer_classification_recomputed", "conditional_geometric_cases_counted_as_new_spectra",
                 "lp_or_old_mathematical_verification_rerun", "compressed_profile_decompressed_by_summary",
                 "new_conditional_geometry_case_counted_as_global_spectrum_exclusion"):
        assert result[name] is False
    assert result["inherited_conditional_geometry_input_sha256"] == base["base"]["separate_input_sha256"]
    assert len(result["inherited_conditional_geometry_input_sha256"]) == 5
    return {"methods": methods, "excluded": excluded, "remaining": remaining, "r1": cumulative}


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
    assert result["format_version"] == snapshot["format_version"] == 1 and result["frozen_batch"] == snapshot["frozen_batch"] == "B28"
    assert result["scope"] == snapshot["scope"] and not set(ARTIFACT) & set(snapshot["input_sha256"])
    inputs = Inputs(snapshot)
    base = baseline(inputs, result, snapshot)
    complete_groups(inputs, result)
    families = {METHOD[0]: source3(inputs, base), METHOD[1]: source16(inputs, base), METHOD[2]: source23(inputs, base),
                METHOD[3]: source36(inputs, base), METHOD[4]: source891(inputs, base)}
    checked = check_union(result, base, families)
    inputs.finish()
    return {"format_version": 1, "frozen_batch": "B28", "audit_complete": True, "freeze_recommended": True,
            "source_file": SOURCE, "source_sha256": SOURCE_SHA, "source_count": 1718,
            "artifact_sha256": ARTIFACT, "input_sha256": inputs.checked, "checked_input_file_count": len(inputs.checked),
            "previous_eighty_four_file_sha256": base["previous"], "previous_eighty_four_summary_files_unchanged": True,
            "fixed_new_evidence_file_sha256": FINAL_EVIDENCE, "complete_evidence_group_file": FINAL_GROUPS,
            "inherited_conditional_geometry_input_sha256": result["inherited_conditional_geometry_input_sha256"],
            "new_conditional_geometry_case_counted_as_global_spectrum_exclusion": False,
            "root_accepted_source_id": EXPECTED_SOURCE_ID, "new_excluded_source_id": EXPECTED_SOURCE_ID, "new_excluded_count": 5,
            "unconditional_excluded_count": 1716, "remaining_count": 2, "remaining_source_id": [38, 55],
            "remaining_simple_integer_count": 2, "remaining_no_simple_integer_count": 0,
            "all_no_simple_integer_classification_spectra_excluded": True,
            "new_evidence_selected_parent_count": 5, "new_evidence_completed_parent_count": 5,
            "new_evidence_pending_parent_count": 0, "new_evidence_pending_source_id": [],
            "all_1718_coefficient_keys_and_complete_candidate_rows_verified": True,
            "all_completed_parent_and_branch_identity_coverage_verified": True,
            "all_new_parent_exclusions_have_complete_independent_audit_coverage": True,
            "all_new_exclusions_are_accepted_complete_hand_proofs": True,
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
            "limitation": "This audit binds complete inherited metadata and accepted full hand proofs; it does not replay new mathematics or resolve the remaining source38 and source55 matrix-existence questions."}


def expire(signum, frame):
    raise TimeoutError("B28 independent metadata audit exceeded its approved CPU budget")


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
                      "new_excluded_count": 5, "unconditional_excluded_count": 1716, "remaining_count": 2,
                      "elapsed_cpu_seconds_including_import": time.process_time()}), flush=True)
    assert time.process_time() < CPU_LIMIT
    signal.setitimer(signal.ITIMER_PROF, 0)


if __name__ == "__main__":
    main()
