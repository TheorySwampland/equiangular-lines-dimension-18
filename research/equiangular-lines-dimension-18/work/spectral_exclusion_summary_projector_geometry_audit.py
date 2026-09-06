"""Independent B27 metadata audit; static preparation until explicit root GO.

No mathematical producer, old verifier or compressed-profile decoder is
imported or executed. Root acceptance and final output hashes remain gates.
"""

import time
import hashlib
import json
from pathlib import Path
import resource
import signal


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_projector_geometry"
BASE = "spectral_exclusion_summary_last_quadratic"
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
BASE_FILES = {
    BASE + ".py": "b40d657a7c249a7f93a69a56123994ac829fc6b8a792f1de2ff18913fd9b3bd0",
    BASE + ".json": "d5bd2dca05d671608ce7e7983419a16c25a232bc516a4be1e782d1fb788b50e3",
    BASE + "_input.json": "6619fbdc433e6d13975190f32905f39bbd795810177f84e137bd7f268a6ed8b6",
    BASE + ".md": "51016b2cb5f5fa06dd7b208de19fdf8bb6b6bc49d8d406105bf34084e40a53c6",
    BASE + "_audit.py": "75167485462c136ed27813e94d1d3ab9d01f324a4ed35bb7c330cd2fe4f67565",
    BASE + "_audit.json": "07e5dc0ba51435a2f17d6420c76a9d9d65b9339f2fd4d577f58a8c21793539fb",
}
COUNT1042 = "spectral_source1042_integrality"
HAND1105 = "spectral_quadratic_field_no_integer_source1105_hand"
PAIR80 = "spectral_quadratic_field_pair_support_80_preflight"
GEOM263 = "spectral_quadratic_field_source263"
GEOM25 = "spectral_quadratic_field_no_integer_preflight_source25"
L1_75 = "spectral_source75_rank_one_capacity"
SUPPORT102 = "spectral_quadratic_field_source102"
INTEGER24 = "spectral_integer_source24_hand"
EXPECTED_SOURCE_ID = [24, 25, 75, 80, 102, 263, 1042, 1105]
METHOD = ["integer_eigenvector_parity_source24", "quadratic_field_projector_geometry_source25",
          "quadratic_field_eigenvector_l1_source75", "quadratic_field_pair_capacity_source80",
          "quadratic_field_simple_projector_support_source102", "quadratic_field_projector_parity_source263",
          "quadratic_field_count_integrality_source1042", "quadratic_field_eigenvector_adjacency_source1105"]
EXPECTED_CUT = [{i} for i in EXPECTED_SOURCE_ID]
ROOT_ACCEPTED_CUT = {24, 25, 75, 80, 102, 263, 1042, 1105}
COUNT1042_MANIFEST_SHA = "8552e206fe27dcea86c9d51149e18ecc121cdeb8b9c8fedb5bedccc8758948cc"
PAIR80_MANIFEST_SHA = "8e8239d58a8e95eb12da3988a1f6f9ce0a9c20adadcd9b0a38a21ac78af735a0"
HAND1105_MANIFEST_SHA = "06df304ba151699ac68e03abf286acbbdb7b0098afcb9de9bc9231d28ac8c15d"
L1_75_MANIFEST_SHA = "46aa8dc075e6c6824ea2f2e3cad5d053374c133d6e2b13d86b5419c43dd27ec8"
SUPPORT102_MANIFEST_SHA = "fb264a777242a937553724423918006a3c1a9c89b768bda0f43b63f642a598c9"
INTEGER24_MANIFEST_SHA = "504694bc33ea8615c75396de06a5cf87cda5c0b3aa6cd8540b4abc6227548062"
SINGLETON_GROUPS = {
    "source25": [GEOM25 + suffix for suffix in (".md", ".py", ".json", "_readiness.md", "_execution.md", "_run.log", "_time.txt", "_numeric_audit.py", "_numeric_audit.json", "_numeric_audit_run.log", "_numeric_audit_time.txt", "_theory_audit.md", "_root_theory_audit.md")],
    "source24": [INTEGER24 + ".md", "source24_hand_audit.md", INTEGER24 + "_manifest.json"],
    "source75": [L1_75 + suffix for suffix in ("_hand.md", "_hand_audit.md", "_input.json")],
    "source80": [PAIR80 + suffix for suffix in (".md", ".py", ".json", "_run.log", "_audit.py", "_audit.json", "_audit_run.log", "_theory_audit.md", "_closure.md", "_manifest.json")],
    "source102": [SUPPORT102 + suffix for suffix in ("_hand.md", "_hand_audit.md", "_count_hand_audit.md", "_hand_manifest.json")],
    "source263": [GEOM263 + suffix for suffix in (".md", ".py", ".json", "_theory_audit.md", "_numeric_audit.py", "_numeric_audit.json")],
    "source1042": [COUNT1042 + suffix for suffix in (".py", ".json", "_run.log", "_time.txt", "_audit.py", "_audit.json", "_audit_run.log", "_audit_time.txt", "_hand.md", "_hand_audit.md", "_input.json")],
    "source1105": [HAND1105 + suffix for suffix in (".md", "_audit.md", "_manifest.json")],
}
UPPER_BOUND_NAVIGATION = "../output/upper-bound.md"
UPPER_BOUND_NAVIGATION_SHA = "277f611f4195cbc7621257657c830ae647c453489d52123e427b655d079d5881"
FINAL_READINESS_ACCEPTED = True
ARTIFACT = {
    PREFIX + ".py": "3037e9e7ceea1a0bd7298ee91415af9b01fd14ac978400637b73e3f58cb4c43d",
    PREFIX + ".json": "eed0d2f9e5549f51039c451addb3a86937f6103049a9366f4d5de5131e9eccca",
    PREFIX + "_input.json": "a0e0f904147c2a24c7df51e87e37dc2c5ef2c739d364082a03f6f3dd64524d23",
    PREFIX + ".md": "4fdf0c36192c3f5151eda43cc0b98612f819d05c3f3c2d796caef1d483bc6f32",
}
FINAL_EVIDENCE = {
    "source24_hand_audit.md": "c525a09a0df1ca8de31f52aa4f0c230b7eff9e5be14f01b4ade192243b760d79",
    "spectral_integer_source24_hand.md": "cec936627d86ecb4683e52c89f9549a8ad426bd70e6765f2a69804e0dd8b5db6",
    "spectral_integer_source24_hand_manifest.json": "504694bc33ea8615c75396de06a5cf87cda5c0b3aa6cd8540b4abc6227548062",
    "spectral_quadratic_field_no_integer_preflight_source25.json": "ff522e7b102a0e3fa77ce730fa1c181d61e524114adc81c1245588eea10336f0",
    "spectral_quadratic_field_no_integer_preflight_source25.md": "4d68bd892820d238218b8b4c7e8e716de440593ab3fb01af61f4bf873361386e",
    "spectral_quadratic_field_no_integer_preflight_source25.py": "261bcdbb81215dbbd3ce8d9fbc5d2f25a5df6ecc3b1b3c3e82869d78aa8f69f4",
    "spectral_quadratic_field_no_integer_preflight_source25_execution.md": "117d81477473f57ae793f2fbe8cbf704c2e9f7d897eac35d58ed4892aaad897e",
    "spectral_quadratic_field_no_integer_preflight_source25_numeric_audit.json": "f262467632482309c5735ae6f734da6360c08ef5352541125b0fb189c6a8e0bd",
    "spectral_quadratic_field_no_integer_preflight_source25_numeric_audit.py": "4586ea8b1e1b089d6c4ec0b800fe1ea6be9229584d22fc327db3151359a66362",
    "spectral_quadratic_field_no_integer_preflight_source25_numeric_audit_run.log": "d8b2c2e1caa75848586da42390c4752ed7dfd1020c3456ef6d71c7e3c7c153a2",
    "spectral_quadratic_field_no_integer_preflight_source25_numeric_audit_time.txt": "6dc95f7c5f76553ab8834808adcc727eaa0133228f80b8c74bb257bdaef586ff",
    "spectral_quadratic_field_no_integer_preflight_source25_readiness.md": "384f37cf5ca07894a7694da5704d68f9dd415caacdbdb256464d4861e90a4f90",
    "spectral_quadratic_field_no_integer_preflight_source25_root_theory_audit.md": "5123d8ac6e764970c5f393a5f108f0b9160af7084dafe3bfee0b80717350e6cc",
    "spectral_quadratic_field_no_integer_preflight_source25_run.log": "627c49acbd680edcde51475f50a17c5ce3a481f4625080d91a79beddf63abc48",
    "spectral_quadratic_field_no_integer_preflight_source25_theory_audit.md": "324eb8a88bc0328a722c19cfebd0021b457ddb147b7b2ecfec990c4463ddc666",
    "spectral_quadratic_field_no_integer_preflight_source25_time.txt": "8ca5c2206c12d6471549737c77f74a8a34a64989c6bdc8fb282c336319d5073f",
    "spectral_quadratic_field_no_integer_source1105_hand.md": "f103f5e6fe007178463fbed147e264f659d290881c6f37e519a8bbd9ed715e3a",
    "spectral_quadratic_field_no_integer_source1105_hand_audit.md": "e9cb5b4d7085afa6f2afdc59e51b7d0e271bbd890be1aeedd42170b44d3b3ba3",
    "spectral_quadratic_field_no_integer_source1105_hand_manifest.json": "06df304ba151699ac68e03abf286acbbdb7b0098afcb9de9bc9231d28ac8c15d",
    "spectral_quadratic_field_pair_support_80_preflight.json": "b80ac2cca7ccc04266e04597cdff0d8a3758c4788c403368ce75872169df3c0d",
    "spectral_quadratic_field_pair_support_80_preflight.md": "38b28279cb5bbd499a705f75968e68dd215d0289a26a9770388becc2af7215eb",
    "spectral_quadratic_field_pair_support_80_preflight.py": "53b458a02095dff18a51867f2f0cc132101284899be179752806df8ff5155e38",
    "spectral_quadratic_field_pair_support_80_preflight_audit.json": "b3d514b57fa217a1d25ec8dcb941cc2d2d26eb018f10fc497115829455521015",
    "spectral_quadratic_field_pair_support_80_preflight_audit.py": "86efc627541199da9dd83eee32f675cf17e46c65c49fb4198c4887cd9749ebf4",
    "spectral_quadratic_field_pair_support_80_preflight_audit_run.log": "f7c843154b89d49de843b4e8f03cff2912e2ede28a357343b8254943ddc22848",
    "spectral_quadratic_field_pair_support_80_preflight_closure.md": "794ce55efc763821e0989413a77aa6caab3ff33db1eb01a2a0038fad84e6782d",
    "spectral_quadratic_field_pair_support_80_preflight_manifest.json": "8e8239d58a8e95eb12da3988a1f6f9ce0a9c20adadcd9b0a38a21ac78af735a0",
    "spectral_quadratic_field_pair_support_80_preflight_run.log": "fc6a67a8dbf69f5dd9f0affb937d3d7d616560c8d47c2f98d6cd979c834ab644",
    "spectral_quadratic_field_pair_support_80_preflight_theory_audit.md": "37ac77673794d67f3902599f52933ed6e030738b3c03fb7f3c3d197fa0f3aa12",
    "spectral_quadratic_field_source102_count_hand_audit.md": "af63f6ba2f585432e943bdea017ec8d3a14f36d70db733bd0a095c0a03c1b864",
    "spectral_quadratic_field_source102_hand.md": "63f4cf1c40156e689bbda859974da97f22b93916fff35d194bc903b1140501c7",
    "spectral_quadratic_field_source102_hand_audit.md": "0455a34c576eba5a94c9e7f58448436b6d1369ba59c35e0c83ad2ae4c4e9fee3",
    "spectral_quadratic_field_source102_hand_manifest.json": "fb264a777242a937553724423918006a3c1a9c89b768bda0f43b63f642a598c9",
    "spectral_quadratic_field_source263.json": "5492fc86ffe4ed18fa9d6d22670e6889a33cf856ea76675d0ff68b003a5e1e9c",
    "spectral_quadratic_field_source263.md": "65cc9b034d6a67313a490a3717e307bf3b09f718de0ac35c543f9237d65d4659",
    "spectral_quadratic_field_source263.py": "35b0c68ef5d8652fd0a77a2600f4585e7ebb58754bb6699dfea37f56f9420d01",
    "spectral_quadratic_field_source263_numeric_audit.json": "fa8dee47fd00afbfee96afd7584d15cdccf659d23b8eda6f1ab3c3a1f1a33029",
    "spectral_quadratic_field_source263_numeric_audit.py": "919cca8757fa2b9ef93de0d1ee295b2e4d92bee23c6c4782a1651bf73bf267bb",
    "spectral_quadratic_field_source263_theory_audit.md": "70ceea927946e732b25327a75fbf9d81e683934402b1f00873f6bc0fd1483e27",
    "spectral_source1042_integrality.json": "1ade35b68bdbc89afe08d8951bdbcc5a02f1cf471416487891f38ba793f052c6",
    "spectral_source1042_integrality.py": "23c36dbe8aea865f638fcc868af5697da4705d3ed3212ef034501514320aed71",
    "spectral_source1042_integrality_audit.json": "105a04ab7277645f96b423d537bcd1e182323419dbf20b44cf8c40170059cf88",
    "spectral_source1042_integrality_audit.py": "a61199fc121a4f72f1c4654c68d23a5bda2004ac678f4971f6e3bbfc14b66bb9",
    "spectral_source1042_integrality_audit_run.log": "6624230445fcc6ba8370afbfaa5339334a838001bde38beaece24da4dc2e1d36",
    "spectral_source1042_integrality_audit_time.txt": "b5796cfe5aafde1244c771da60c50960bd0630e6c0e547e076e2124568d08690",
    "spectral_source1042_integrality_hand.md": "5ee279eaff53af73e0f6dc5a4122423935fd46422f7455496df2b851c53983c3",
    "spectral_source1042_integrality_hand_audit.md": "84d7153469e1abcb96b83e8949269602fe7836915f44c4442d95a02c697c0ae8",
    "spectral_source1042_integrality_input.json": "8552e206fe27dcea86c9d51149e18ecc121cdeb8b9c8fedb5bedccc8758948cc",
    "spectral_source1042_integrality_run.log": "1e12ff418ce44fbbaeb9287616a0c0ec902d3be2c1733268ea9d4a53583f57c4",
    "spectral_source1042_integrality_time.txt": "70c83ed8b3aad0443ac29c7b9a985769a5a208cd94c66dc2a25ff526c7b766dd",
    "spectral_source75_rank_one_capacity_hand.md": "77df43a011b4eefb6fb856b8c59bf16085fb413aa4fb5c649e25e636f49c26a1",
    "spectral_source75_rank_one_capacity_hand_audit.md": "fd08bf28cb1652e3a438fcb911bed27ffdf5ac092124d422aaa7b75a4184b3a0",
    "spectral_source75_rank_one_capacity_input.json": "46aa8dc075e6c6824ea2f2e3cad5d053374c133d6e2b13d86b5419c43dd27ec8"
}
SEPARATE_INPUT_SHA256 = {
    "local_graph_three_double_k2_mm_c8_closure.md": "1df9c95cf96c61927d0729eb381663c30a390f5dfed8ee91a98e19874b6d04f8",
    "local_graph_three_double_k2_mm_c8_closure_spin_audit.md": "e5bfbe0cd48803625723513286d7e6a60318441f3cf70c1875c9ea28eb7beb0c",
    "local_graph_three_double_k2_mm_c8_closure_middle_audit.md": "9a846b321b455894ce7ee022d001463ea547f11fd5557ba5e133fd6a7c2769ea",
    "local_graph_three_double_k2_mm_c8_closure_a7_audit.md": "0bda3acf3e32db62e5ceedd3e49b76814213e0b0e6d0a0bea00070437a0f9b42",
    "local_graph_three_double_k2_mm_c8_closure_terminal_audit.md": "7fd9eaa3ecdd13ac180a2b2fda5db904adaa9e53caa335cbd82d86a081e0a52f",
}
EXPECTED_INPUT_COUNT = 2493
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


def flags(value, names):
    for name in names:
        assert value[name] is True, name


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
        assert name.endswith(".json"), "Compressed shard bytes may only be hashed"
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


def record(inputs, name, script_key=None, script_file=None):
    data = inputs.get(name)
    for key in ("input_sha256", "verified_input_sha256", "artifact_sha256"):
        if key in data:
            inputs.bind_map(data[key])
    if script_key:
        inputs.bind(script_file, data[script_key])
    return data


def baseline(inputs, result, snapshot):
    inputs.bind_map(BASE_FILES)
    inputs.bind(SOURCE, SOURCE_SHA)
    base, old_input, old_audit = [inputs.get(BASE + suffix) for suffix in (".json", "_input.json", "_audit.json")]
    flags(base, ("summary_complete", "source_enumeration_complete", "admissible_deletion_complete"))
    flags(old_audit, ("audit_complete", "freeze_recommended", "all_1718_coefficient_keys_and_complete_candidate_rows_verified",
                     "all_completed_parent_and_branch_identity_coverage_verified",
                     "all_new_parent_exclusions_have_complete_independent_audit_coverage",
                     "historical_and_current_r1_classification_statuses_distinguished", "pending_parent_status_and_no_exclusion_verified"))
    assert base["source_sha256"] == old_audit["source_sha256"] == result["source_sha256"] == SOURCE_SHA
    assert base["input_sha256"] == old_input["input_sha256"] == old_audit["input_sha256"]
    assert len(old_input["input_sha256"]) == base["checked_input_file_count"] == old_audit["checked_input_file_count"] == 2429
    assert snapshot["embedded_utf8_file"] == old_input["embedded_utf8_file"] and len(snapshot["embedded_utf8_file"]) == 2
    inputs.bind_map(old_input["input_sha256"])
    previous = dict(old_audit["previous_seventy_two_file_sha256"])
    assert len(previous) == 72 and not set(previous) & set(BASE_FILES)
    previous.update(BASE_FILES)
    assert len(previous) == 78 and not set(previous) & set(snapshot["embedded_utf8_file"])
    inputs.bind_map(previous)
    assert old_audit["artifact_sha256"] == {name: digest for name, digest in BASE_FILES.items()
                                         if name not in (BASE + "_audit.py", BASE + "_audit.json")}
    assert old_audit["audit_script_sha256"] == BASE_FILES[BASE + "_audit.py"]
    assert result["previous_seventy_eight_summary_files_unchanged"] is True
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
            if "spectrum_key" in row:
                assert row["spectrum_key"] == keys[i]
    excluded, remaining = unique(base["excluded_source_id"]), unique(base["remaining_source_id"])
    assert not excluded & remaining and excluded | remaining == set(coefficients)
    assert len(excluded) == base["unconditional_excluded_count"] == old_audit["unconditional_excluded_count"] == 1703
    assert len(remaining) == base["remaining_count"] == old_audit["remaining_count"] == 15
    assert remaining == {3, 16, 23, 24, 25, 36, 38, 55, 75, 80, 102, 263, 891, 1042, 1105}
    assert result["baseline_excluded_count"] == 1703 and result["baseline_remaining_count"] == 15
    methods = {name: unique(ids) for name, ids in base["method_source_id"].items()}
    assert set().union(*methods.values()) == excluded and sum(map(len, methods.values())) == 1703
    for i, row in old_rows.items():
        assert row["remain"] == (i in remaining) and row["exclusion_method"] == [name for name, ids in methods.items() if i in ids]
    r1 = base["r1_quadratic_cumulative_coverage"]
    assert r1 == old_audit["r1_quadratic_cumulative_coverage"]
    flags(r1, ("assessment_complete", "independent_audit_complete"))
    assert r1["selected_parent_count"] == r1["completed_parent_count"] == 28 and r1["pending_parent_count"] == 0
    assert r1["pending_source_id"] == [] and len(r1["norm_frame_excluded_source_id"]) == 19
    assert r1["norm_frame_retained_source_id"] == [23, 75, 79, 80, 102, 129, 217, 263, 1042]
    assert r1["completed_still_globally_remaining_source_id"] == [23, 75, 80, 102, 263, 1042]
    return {"base": base, "old_input": old_input, "previous": previous, "old_rows": old_rows, "rows": rows,
            "coefficients": coefficients, "keys": keys, "methods": methods, "excluded": excluded, "remaining": remaining, "r1": r1}


def ordinary(inputs, base, i, item):
    name, digest = item["ordinary_record_file"], item["ordinary_record_sha256"]
    assert name == base["old_rows"][i]["ordinary_record_file"] and digest == base["old_rows"][i]["ordinary_record_sha256"]
    assert Path(name).stem == base["keys"][i]
    inputs.bind(name, digest)
    data = inputs.get(name)
    assert data["complete"] is True and data["F_coefficient"] == base["coefficients"][i]
    assert data["configuration"]["status"] == "rationally feasible" and data["deck_size"] == len(data["deck"])
    return data


def incoming(inputs, base, i, stem):
    frame, audit = [inputs.get(stem + suffix) for suffix in ("_frame.json", "_audit.json")]
    flags(audit, ("audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"))
    parent, checked = [indexed(data["candidate"])[i] for data in (frame, audit)]
    flags(parent, ("complete",))
    assert parent["excluded"] is checked["excluded"] is False and checked["frame_audit"] == checked["profile_audit"] == "pass"
    ordinary(inputs, base, i, parent)
    identities, retained = [], set()
    assert len(parent["branch"]) == len(checked["verified_inherited_branch"]) == checked["inherited_branch_count"]
    for bidx, (branch, audited_branch) in enumerate(zip(parent["branch"], checked["verified_inherited_branch"])):
        projection = branch["inherited_projection_identity"]
        assert projection == audited_branch["inherited_projection_identity"] and projection["inherited_branch_index"] == bidx
        inputs.bind(projection["source_file"], projection["source_sha256"])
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


def family(i, source, audit, kind, detail):
    return {"selected": {i}, "completed": {i}, "pending": set(), "excluded": {i}, "retained": set(),
            "metadata": {i: {"retained_union_deletion_index": []}}, "parent_source_file": {i: source},
            "coverage": {"source_file": source, "audit_file": audit, "independent_audit_kind": kind,
                         "selected_source_id": [i], "completed_source_id": [i], "pending_source_id": [],
                         "excluded_source_id": [i], "retained_source_id": [], "assessment_complete": True,
                         "independent_audit_complete": True, "completed_scope_assessment_complete": True,
                         "completed_scope_independent_audit_complete": True, "whole_parent_excluded": True, **detail}}


def source24(inputs, base):
    inputs.bind(INTEGER24 + "_manifest.json", INTEGER24_MANIFEST_SHA)
    m = inputs.get(INTEGER24 + "_manifest.json")
    assert m["source_id"] == 24 and m["batch"] == "B27" and m["theory_status"] == "theoryPASS"
    assert m["whole_parent_excluded"] is True and m["global_59_line_problem_claimed_solved"] is False
    assert set(m["artifact"]) == {INTEGER24 + ".md", "source24_hand_audit.md"}
    for collection, count in ((m["artifact"], 2), (m["direct_frozen_input"], 6)):
        assert len(collection) == count
        for name, item in collection.items():
            inputs.bind(name, item["sha256"])
            assert len(inputs.read(name)) == item["byte_count"]
    assert m["author_and_review"]["independent_audit_status"].startswith("theoryPASS after full reading")
    assert "whole source 24 formally accepted for B27" in m["author_and_review"]["research_lead_status"]
    scope, copied = m["complete_inherited_scope"], m["copied_frozen_identity"]
    flags(scope, ("general_source_id_is_one_based", "all_five_explicit_and_three_omitted_branches_covered", "ordinary_case_is_not_an_alternative_to_rank_one_constraints"))
    assert scope["general_source_array_index"] == 23 and scope["uses_count_witness_support_as_domain"] is scope["combines_alternative_branches"] is False
    assert copied["spectrum_key"] == base["keys"][24] and copied["F_coefficient_descending"] == base["coefficients"][24]
    data = ordinary(inputs, base, 24, copied)
    assert len(data["deck"]) == scope["ordinary_deck_size"] == 31
    general, audit, support, support_audit = [indexed(inputs.get(name)["candidate"])[24] for name in
        ("spectral_rank_one_general.json", "spectral_rank_one_general_audit.json", "spectral_projection_support.json", "spectral_projection_support_audit.json")]
    assert general["record_file"] == audit["record_file"] == copied["ordinary_record_file"]
    assert general["record_sha256"] == audit["record_sha256"] == copied["ordinary_record_sha256"]
    assert general["simple_integer_eigenvalue"] == audit["simple_integer_eigenvalue"] == scope["simple_integer_eigenvalue_order"] == [14, 5]
    assert general["excluded"] is audit["excluded"] is False
    assert len(general["joint_class"]) == audit["joint_branch_count"] == scope["explicit_joint_class_count"] == len(scope["explicit_joint_class"]) == 5
    assert audit["verified_farkas_count"] == 4 and audit["verified_rational_witness_count"] == 1
    assert general["rationally_feasible_joint_class_index"] == [3]
    for index, (old, saved) in enumerate(zip(general["joint_class"], scope["explicit_joint_class"])):
        assert saved["joint_class_index"] == index
        assert all(saved[name] == old[name] for name in ("squarefree_class_by_simple_eigenvalue", "allowed_deletion_index"))
        assert saved["frozen_configuration_status"] == old["configuration"]["status"] and saved["hand_proof_status"] == "excluded"
    assert audit["zero_trace_omitted_cartesian_branch_count"] == scope["zero_trace_omitted_cartesian_branch_count"] == len(scope["zero_trace_omitted_cartesian_branch"]) == 3
    for saved, squarefree in zip(scope["zero_trace_omitted_cartesian_branch"], ([3, 5], [3, 10], [3, 30])):
        assert saved["squarefree_class_by_simple_eigenvalue"] == squarefree and saved["allowed_deletion_index"] == [1] and saved["hand_proof_status"] == "excluded"
    assert support["complete"] is True and support_audit["audit"] == "pass"
    assert len(support["case"]) == 2 and support["projection_branch_count"] == support_audit["projection_branch_count"] == 1
    assert support["case"][0]["excluded"] is support["case"][1]["excluded"] is False
    allowed = [1, 2, 16, 24]
    assert scope["retained_full_allowed_deletion_index"] == general["joint_class"][3]["allowed_deletion_index"] == support["case"][1]["allowed_deletion_index"] == allowed
    assert scope["retained_projection_identity_before_hand_proof"] == {"support_case_index": 1, "family": "rank_one",
        "source_file": "spectral_rank_one_general.json", "source_sha256": "81e61946830d3d701c0328512bdc55fa0eae8e313a73f820b21d801e394b2eef", "projection_joint_class_index": 3}
    assert copied["retained_full_column_by_allowed_index"] == [data["deck"][i] for i in allowed]
    assert copied["retained_full_target"] == data["target"] == [59, 177, -236, -486, 396]
    projectors = {item["eigenvalue"]: item for item in general["root"]}
    assert projectors[14]["positive_rank_one_trace"] == 513 and projectors[5]["positive_rank_one_trace"] == 4320
    assert [projectors[14]["diagonal"][i] for i in allowed] == [27, 3, 3, 75]
    assert [projectors[5]["diagonal"][i] for i in allowed] == [0, 96, 384, 384]
    proof = m["copied_hand_proof_result"]
    assert proof["complete_count_matrix_shape"] == [5, 4] and proof["complete_count_matrix_rank"] == 3 and proof["full_affine_dimension"] == 1
    assert proof["affine_base_point"] == proof["nonnegative_count_forced"] == [14, 45, 0, 0] and proof["affine_direction"] == [-3, 4, -2, 1]
    assert proof["171_P14_diagonal_by_allowed_index"] == [9, 1, 1, 25] and proof["45_P5_diagonal_by_allowed_index"] == [0, 1, 4, 4]
    assert proof["mathematical_fields_copied_from_bound_hand_documents_not_recomputed"] is True
    execution = m["execution_scope"]
    assert all(execution[name] is False for name in ("new_mathematical_program_executed", "linear_program_executed", "enumeration_or_graph_search_executed",
               "symbolic_computation_executed", "compressed_evidence_replayed", "frozen_old_file_modified", "bound_proof_or_audit_modified"))
    assert execution["new_mathematical_cpu_seconds"] == 0
    return family(24, INTEGER24 + ".md", "source24_hand_audit.md", "independent accepted hand proof; no new numerical certificate run",
                  {"completion_kind": "complete rank-one branch coverage, full affine count and odd inner-product contradiction",
                   "complete_inherited_scope": scope, "complete_count_row_count": 5, "complete_count_column_count": 4,
                   "row_rank": 3, "affine_dimension": 1, "copied_hand_proof_result": proof, "independent_theory_status": "theoryPASS",
                   "new_mathematical_program_executed": False, "numerical_audit_claimed_for_new_hand_proof": False})


def source25(inputs, base):
    p = record(inputs, GEOM25 + ".json", "producer_sha256", GEOM25 + ".py")
    a = record(inputs, GEOM25 + "_numeric_audit.json", "auditor_sha256", GEOM25 + "_numeric_audit.py")
    inputs.bind(GEOM25 + ".py", a["verified_producer_source_sha256"])
    inputs.bind(GEOM25 + ".json", a["verified_producer_output_sha256"])
    flags(p, ("assessment_complete", "parent_excluded", "complete_incoming_coverage_verified"))
    flags(a, ("audit_complete", "parent_excluded", "complete_incoming_coverage_verified", "all_saved_certificate_sections_verified",
              "ade_exhaustion_and_universal_dual_argument_are_bound_hand_dependencies"))
    assert p["source_id"] == a["source_id"] == 25 and a["audit"] == "pass" and p["failure"] is a["failure"] is None
    assert p["independent_audit_complete"] is False
    assert p["input_sha256"] == a["verified_input_sha256"] and len(p["input_sha256"]) == 16
    inputs.bind_map(p["theory_dependency_sha256"])
    assert len(p["theory_dependency_sha256"]) == 3
    for name, digest in p["theory_dependency_sha256"].items():
        assert p["input_sha256"][name] == digest
    assert all(p[name] is False for name in ("count_vector_enumeration_run", "dual_vector_catalog_run", "integer_or_polynomial_factorization_run",
               "kernel_support_search_run", "linear_programs_run", "new_square_decisions_run", "old_classification_or_auditor_replayed",
               "other_parent_arithmetic_run", "root_lattice_search_run", "sign_assignment_search_run"))
    assert all(a[name] is False for name in ("producer_or_old_auditor_imported_or_executed", "linear_programs_run", "factorization_or_field_classification_run",
               "root_or_dual_vector_catalog_or_search_run", "count_or_sign_or_Seidel_entry_enumeration_run", "other_source_arithmetic_run", "new_affine_elimination_run"))
    parent, checked, identities = incoming(inputs, base, 25, "spectral_quadratic_field")
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_two",
                  "source_file": "spectral_low_rank_projection_screen_record/source-25.json",
                  "source_sha256": "ccccd03b0bbbc723f6924d4af475360bd092e60def6a5eb69d522f2d230e2efd", "projection_joint_class_index": 2}
    allowed = [0, 3, 26, 35, 78, 80]
    retained = {"inherited_projection_identity": projection, "joint_leaf_index": 0, "field_class_index_by_factor": [0],
                "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}
    assert identities == p["inherited_leaf_identity"] == a["verified_leaf_identity"] == [retained]
    assert p["inherited_projection_identity"] == a["verified_inherited_projection_identity"] == projection
    assert p["allowed_deletion_index"] == allowed and len(parent["branch"]) == 1 and checked["inherited_support_rejected_branch"] == []
    assert p["ordinary_record_file"] == parent["ordinary_record_file"]
    old = inputs.get(projection["source_file"])
    assert old["complete"] is True and old["source_id"] == 25 and old["candidate"]["complete"] is True
    old_projection = [{"projection_joint_class_index": index, "allowed_deletion_index": item["allowed_deletion_index"],
                       "configuration_status": item["configuration"]["status"]} for index, item in enumerate(old["candidate"]["joint_class"])]
    assert old_projection == a["verified_old_projection_joint_identity"] == [
        {"projection_joint_class_index": 0, "allowed_deletion_index": [5, 30, 53], "configuration_status": "infeasible"},
        {"projection_joint_class_index": 1, "allowed_deletion_index": [9, 29, 74], "configuration_status": "infeasible"},
        {"projection_joint_class_index": 2, "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}]
    certificate, verified = p["certificate"], a["reconstructed_certificate"]
    assert set(certificate) == {"ADE_classification_proof_dependency", "dual_integrality_proof_dependency", "count", "deletion80", "field", "mixed_B", "projector", "root_case", "spectrum"}
    assert set(verified) == {"count", "deletion80", "field", "mixed_B", "projector", "root_case", "spectrum", "saved_affine_completeness_certificate"}
    dependency = GEOM25 + "_root_theory_audit.md"
    assert certificate["ADE_classification_proof_dependency"] == certificate["dual_integrality_proof_dependency"] == dependency
    assert p["theory_dependency_sha256"][dependency] == "5123d8ac6e764970c5f393a5f108f0b9160af7084dafe3bfee0b80717350e6cc"
    leaf = parent["branch"][0]["leaf"][0]
    count, acount, field, afield = certificate["count"], verified["count"], certificate["field"], verified["field"]
    columns = leaf["full_column_by_allowed_index"]
    assert count["full_column"] == columns and len(columns) == 6 and all(len(column) == 6 for column in columns)
    assert [list(map(str, column)) for column in columns] == [list(map(str, column)) for column in afield["full_columns"]]
    assert [list(map(str, row)) for row in zip(*columns)] == [list(map(str, row)) for row in acount["full_rows"]]
    assert count["full_target"] == acount["full_target"] == leaf["full_target"] == ["59", "118", "-413", "-502", "576", "0"]
    for pname, aname in (("affine_origin", "origin"), ("affine_direction_d", "direction_d"), ("affine_direction_e", "direction_e")):
        assert list(map(str, count[pname])) == acount[aname]
    assert count["affine_origin"] == [24, 30, 4, 0, 0, 1] and count["affine_direction_d"] == [3, -3, -1, 1, 0, 0]
    assert count["affine_direction_e"] == [8, -6, -3, 0, 1, 0] and count["integer_parameter_domain"] == "e in {0,1}; 0 <= d <= 4-3e"
    saved = verified["saved_affine_completeness_certificate"]
    for name in ("left_transform", "rref"):
        assert count[name] == saved[name]
    assert saved["transformed_target"] == ["24", "30", "4", "1", "0", "0"]
    assert count["original_row_multiplier_n80"] == acount["multiplier"] == ["29/97", "0", "0", "5/97", "14/873", "2/291"]
    assert acount["multiplier_columns"] == ["0", "0", "0", "0", "0", "1"] and acount["multiplier_target"] == "1"
    assert saved["rank"] == count["rank"] == 4 and saved["pivot_column"] == count["pivot_column"] == [0, 1, 2, 5] and saved["free_column"] == [3, 4]
    assert saved["new_elimination_performed"] is False
    assert field["beta_ascending"] == [afield["beta_ascending"][str(i)] for i in allowed] == [leaf["factor_frame"][0]["beta_ascending"][str(i)] for i in allowed]
    assert field["norm"] == afield["signed_norm"] == leaf["factor_frame"][0]["norm_by_allowed_index"]
    assert field["h_descending"] == [list(reversed(list(map(str, afield["h_ascending"][str(i)])))) for i in allowed]
    assert field["h_mod_q_ascending"] == [afield["h_mod_q_ascending"][str(i)] for i in allowed]
    assert field["m_prime_mod_q_ascending"] == afield["minimal_derivative_mod_q"]
    assert field["weighted_kernel"] == afield["kernel"] and len(field["weighted_kernel"]) == 6 and all(len(row) == 6 for row in field["weighted_kernel"])
    assert field["fixed_upper_triangle_entry_count"] == afield["verified_upper_triangle_entry_count"] == 21
    assert field["weighted_trace_metric"] == afield["weighted_metric"] == [["2/9", "17/9"], ["17/9", "185/9"]]
    assert field["reference_trace_weight_ascending"] == afield["reference_weight"]
    for name in ("P11", "P13", "Q", "R", "Z"):
        assert certificate["projector"][name + "_diagonal"] == verified["projector"][name if name != "Q" else "Q_diagonal"]
    deletion, adeletion = certificate["deletion80"], verified["deletion80"]
    for pname, aname in (("g_type_value", "g_value"), ("g_squared_norm", "g_norm_squared"), ("w_type_value", "w_value"), ("w_squared_norm", "w_norm_squared"), ("w_sum", "w_sum")):
        assert deletion[pname] == adeletion[aname]
    assert deletion["g_squared_norm"] == adeletion["Gg80"] == "83" and deletion["w_squared_norm"] == "40" and deletion["w_sum"] == "-32"
    assert deletion["e1_degree"] == "14" and deletion["e1_lower_neighbor_weight"] == "-15" and deletion["e1_required_neighbor_weight"] == "-20"
    mixed, amixed = certificate["mixed_B"], verified["mixed_B"]
    for pname, aname in (("C_B_edge_R", "C_B_edge"), ("C_B_nonedge_R", "C_B_nonedge"), ("mixed_B_R", "B_B_value"),
                        ("forbidden_Z", "forbidden_Z"), ("root_integer_off_diagonal_value", "root_allowed_integer_entry")):
        assert mixed[pname] == amixed[aname]
    assert mixed["root_off_diagonal_interval"] == [amixed["root_off_diagonal_lower"], amixed["root_off_diagonal_upper"]] == ["-14/9", "2"]
    assert amixed["degree_lower"] == 12 and amixed["nonneighbor_lower"] == 9
    assert mixed["mixed_B_R"] == "-2/9" and mixed["Z_T_polynomial_denominator"] == 16 and mixed["Z_common_denominator_bound"] == 4
    root = {item["name"]: item for item in certificate["root_case"]}
    aroot = {item["name"]: item for item in verified["root_case"]}
    assert len(certificate["root_case"]) == len(verified["root_case"]) == 2 and set(root) == set(aroot) == {"A4+A1", "A2+A2+A1"}
    for name in root:
        pcase, acase = root[name], aroot[name]
        for key in ("ambient_metric_diagonal", "multiplicity", "gram", "rank", "V", "root_height", "probe", "M_B_probe"):
            assert pcase[key] == acase[key]
        for pname, aname in (("root_ambient_coordinate", "root"), ("V_squared_norm", "V_norm_squared"), ("V_dot_probe", "V_probe"),
                            ("probe_squared_norm", "probe_norm_squared"), ("A_second_moment_on_probe", "probe_second_moment")):
            assert pcase[pname] == acase[aname]
        assert acase["rank"] == len(acase["root"]) == 5 and acase["total_root_count"] == 18 and acase["multiplicity"] == [4, 4, 4, 4, 2]
        assert acase["exhaustion_proof_dependency"] == {"file": dependency, "sha256": inputs.expected[dependency]}
    assert root["A4+A1"]["forced_integer_square_sum"] == aroot["A4+A1"]["contradiction"]["required_integer_square_sum"] == "208/5"
    assert root["A2+A2+A1"]["allowed_A1_coordinate"] == aroot["A2+A2+A1"]["contradiction"]["allowed_z_from_bound_hand_proof"] == [-1, 0, 2]
    assert root["A2+A2+A1"]["integer_count_equation"] == {"coefficient": 6, "target": 40, "target_mod_coefficient": 4}
    assert aroot["A2+A2+A1"]["contradiction"]["six_times_n2"] == "40" and aroot["A2+A2+A1"]["contradiction"]["integer_solution"] is False
    return family(25, GEOM25 + ".json", GEOM25 + "_numeric_audit.json", "independent scalar audit and accepted complete ADE and dual-integrality hand proof",
                  {"completion_kind": "complete retained-leaf count, distinguished deletion, dyadic projector and two exhausted root-lattice moment contradictions",
                   "verified_leaf_identity": identities, "sole_retained_leaf_identity": retained, "verified_old_projection_joint_identity": old_projection,
                   "inherited_support_rejected_branch": checked["inherited_support_rejected_branch"], "complete_count_row_count": 6, "complete_count_column_count": 6,
                   "row_rank": 4, "affine_dimension": 2, "original_row_multiplier_n80": count["original_row_multiplier_n80"],
                   "affine_origin": count["affine_origin"], "affine_direction_d": count["affine_direction_d"], "affine_direction_e": count["affine_direction_e"],
                   "distinguished_deletion_certificate": deletion, "dyadic_certificate": mixed, "audited_root_case": verified["root_case"],
                   "hand_theory_dependency_sha256": p["theory_dependency_sha256"], "ADE_exhaustion_and_dual_integrality_are_hand_dependencies": True,
                   "historical_producer_independent_audit_complete": False})


def source75(inputs, base):
    inputs.bind(L1_75 + "_input.json", L1_75_MANIFEST_SHA)
    m = inputs.get(L1_75 + "_input.json")
    flags(m, ("manifest_complete", "independent_hand_audit_complete"))
    assert m["frozen_batch"] == "B27" and m["frozen_group"] == "source75_rank_one_capacity"
    assert m["selected_source_id"] == m["completed_source_id"] == m["new_excluded_source_id"] == [75]
    assert m["pending_source_id"] == [] and m["independent_hand_audit"] == "pass" and m["mathematical_call_count"] == 0
    assert all(m[name] is False for name in ("new_mathematical_program_required", "mathematical_program_prepared_or_executed",
               "mathematical_program_run_during_manifest_creation", "old_mathematical_certificates_replayed", "count_witness_support_pruning_used"))
    inputs.bind_map(m["new_artifact_sha256"])
    inputs.bind_map(m["direct_input_sha256"])
    assert len(m["direct_input_sha256"]) == m["direct_input_file_count"] == 6
    assert set(m["new_artifact_sha256"]) == set(m["new_artifact_byte_length"]) == {L1_75 + "_hand.md", L1_75 + "_hand_audit.md"}
    for name, size in m["new_artifact_byte_length"].items():
        assert len(inputs.read(name)) == size
    parent, checked, identities = incoming(inputs, base, 75, "spectral_quadratic_field_remaining")
    scope = m["inherited_coverage"]
    data = ordinary(inputs, base, 75, scope)
    assert scope["ordinary_record_file"] == parent["ordinary_record_file"] and scope["ordinary_record_sha256"] == parent["ordinary_record_sha256"]
    assert len(data["deck"]) == scope["ordinary_deletion_type_count"] == 174
    assert scope["support_rejected_branch"] == checked["inherited_support_rejected_branch"] and len(scope["support_rejected_branch"]) == 3
    assert scope["old_rank_one_joint_class_index"] == list(range(6))
    assert len(parent["branch"]) == len(scope["verified_inherited_branch"]) == 3
    for saved, old in zip(scope["verified_inherited_branch"], checked["verified_inherited_branch"]):
        assert saved == {name: old[name] for name in saved}
    assert [len(branch["leaf"]) for branch in parent["branch"]] == [48, 50, 44]
    assert len(identities) == scope["verified_joint_leaf_count"] == 142
    assert scope["previously_excluded_joint_leaf_count"] == 141 and scope["retained_joint_leaf_count"] == 1
    assert scope["previous_certificate_statuses_read_without_mathematical_replay"] is True
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one", "source_file": "spectral_rank_one_odd.json",
                  "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e", "projection_joint_class_index": 0}
    allowed = [0, 4, 8, 21, 31, 44, 54, 63, 65, 86, 131, 136, 165]
    retained = {"inherited_projection_identity": projection, "joint_leaf_index": 0, "field_class_index_by_factor": [0],
                "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}
    assert [item for item in identities if item["configuration_status"] == "rationally feasible"] == [retained]
    binding, leaf = m["complete_leaf_binding"], parent["branch"][0]["leaf"][0]
    assert binding["source_id"] == 75
    assert all(binding[name] == retained[name] for name in ("inherited_projection_identity", "joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index"))
    assert all(binding[name] == leaf[name] for name in ("full_column_by_allowed_index", "full_target", "factor_frame"))
    assert binding["full_row_count"] == 8 and binding["allowed_column_count"] == 13
    assert len(leaf["full_column_by_allowed_index"]) == 13 and all(len(column) == 8 for column in leaf["full_column_by_allowed_index"])
    assert binding["fields_copied_from_frozen_frame_without_new_mathematical_check"] is True
    old = indexed(inputs.get("spectral_rank_one_odd.json")["candidate"])[75]
    assert len(old["joint_class"]) == 6 and old["simple_integer_eigenvalue"] == [15]
    projector, prior = m["projector_metadata_binding"], old["root"][0]
    assert projector["eigenvalue"] == prior["eigenvalue"] == 15
    assert projector["minimal_polynomial_derivative"] == prior["minimal_polynomial_derivative"] == -7680
    assert projector["positive_rank_one_trace"] == prior["positive_rank_one_trace"] == 7680
    assert projector["positive_rank_one_diagonal_by_allowed_index"] == [prior["diagonal"][i] for i in allowed]
    assert projector["hand_verified_absolute_coordinate_weight"] == [0, 0, 1, 2, 0, 2, 3, 0, 3, 1, 1, 0, 2]
    certificate = m["hand_certificate"]
    assert certificate == {"first_row_multiplier": [198, 0, 0, -14, -6, -8, 2, -1], "first_target_product": 836,
                           "second_row_multiplier": [467, 0, 0, -43, -13, -11, -2, 1], "second_target_product": 190,
                           "common_divisor": 19, "absolute_coordinate_sum_upper_bound": 44, "type_65_count_lower_bound": 10,
                           "type_65_coordinate_magnitude": 3, "eigenvector_equation_left_hand_side": 45,
                           "triangle_inequality_right_hand_side_upper_bound": 41, "arithmetic_verified_by_independent_hand_proof_only": True}
    return family(75, L1_75 + "_hand.md", L1_75 + "_hand_audit.md", "independent accepted hand proof; no new numerical certificate run",
                  {"completion_kind": "complete retained-leaf count certificates and rank-one eigenvector absolute-sum contradiction",
                   "verified_leaf_identity": identities, "sole_retained_leaf_identity": retained,
                   "inherited_support_rejected_branch": scope["support_rejected_branch"], "inherited_coverage": scope,
                   "complete_count_row_count": 8, "complete_count_column_count": 13,
                   "projector_metadata_binding": projector, "hand_certificate": certificate, "independent_theory_status": "pass",
                   "new_mathematical_program_executed": False, "numerical_audit_claimed_for_new_hand_proof": False})


def source80(inputs, base):
    p = record(inputs, PAIR80 + ".json", "producer_sha256", PAIR80 + ".py")
    a = record(inputs, PAIR80 + "_audit.json", "audit_program_sha256", PAIR80 + "_audit.py")
    inputs.bind(PAIR80 + ".json", a["producer_json_sha256"])
    inputs.bind(PAIR80 + "_manifest.json", PAIR80_MANIFEST_SHA)
    m = inputs.get(PAIR80 + "_manifest.json")
    flags(p, ("assessment_complete", "producer_certificate_complete", "complete_inherited_source_scope_verified",
              "complete_sole_retained_leaf_verified", "complete_leaf_projector_capacity_contradiction_verified"))
    flags(a, ("audit_complete", "assessment_complete", "parent_excluded", "complete_inherited_source_scope_verified",
              "complete_sole_retained_leaf_verified", "complete_frozen_producer_output_compared", "full_affine_space_verified"))
    assert p["source_id"] == a["source_id"] == 80 and a["status"] == "pass"
    assert p["independent_audit_complete"] is False and p["source_exclusion_pending_independent_audit"] is True
    assert p["verified_input_sha256"] == a["verified_input_sha256"] and len(p["verified_input_sha256"]) == 6
    parent, checked, identities = incoming(inputs, base, 80, "spectral_quadratic_field_tail")
    projection = {"inherited_branch_index": 2, "support_case_index": 3, "family": "rank_one", "source_file": "spectral_rank_one_odd.json",
                  "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e", "projection_joint_class_index": 2}
    allowed = [0, 7, 13, 117, 123, 190, 205, 379]
    retained = {"inherited_projection_identity": projection, "joint_leaf_index": 0, "field_class_index_by_factor": [0],
                "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}
    assert identities == p["old_joint_leaf_identity_and_status"] == a["verified_prior_leaf_identity"]
    assert len(identities) == p["old_joint_leaf_count"] == m["incoming_joint_leaf_count"] == 281
    assert p["old_infeasible_joint_leaf_count"] == m["incoming_infeasible_joint_leaf_count"] == 280
    assert [item for item in identities if item["configuration_status"] == "rationally feasible"] == [retained]
    assert p["retained_leaf_identity"] == a["retained_leaf_identity"] == retained
    assert checked["inherited_support_rejected_branch"] == p["old_support_rejected_branch"] == []
    assert [len(branch["leaf"]) for branch in parent["branch"]] == a["verified_inherited_branch_leaf_count"] == [71, 85, 54, 71]
    assert p["allowed_deletion_index"] == a["allowed_deletion_index"] == allowed
    leaf = parent["branch"][2]["leaf"][0]
    for name in ("full_count_target", "scaled_norm_row", "beta_ascending_by_type", "row_rank", "augmented_rank",
                 "rref_augmented_matrix", "affine_free_type_order", "affine_constant_in_allowed_order", "characteristic_polynomial_descending",
                 "minimal_polynomial_descending", "raw_y_parent_descending",
                 "raw_characteristic_derivative_quotient_ascending", "raw_h_ascending_by_type", "raw_h_mod_q_ascending_by_type",
                 "rational_projector_diagonal_by_eigenvalue"):
        assert p[name] == a[name]
    assert [list(map(str, row)) for row in p["full_count_matrix"]] == [list(map(str, row)) for row in a["full_count_matrix"]]
    assert list(map(str, p["chi_over_minimal_polynomial_descending"])) == list(map(str, a["chi_over_minimal_polynomial_descending"]))
    assert p["full_count_target"] == leaf["full_target"] and len(leaf["full_target"]) == 7
    assert len(p["full_count_matrix"]) == 7 and all(len(row) == 8 for row in p["full_count_matrix"])
    assert [list(column) for column in zip(*p["full_count_matrix"])] == [list(map(str, column)) for column in leaf["full_column_by_allowed_index"]]
    assert p["row_rank"] == p["augmented_rank"] == 5 and p["affine_dimension"] == 3
    assert [list(map(str, row)) for row in p["affine_coefficient_in_allowed_order"]] == [list(map(str, row)) for row in zip(*a["affine_direction_in_parameter_order"])]
    count, acount = p["integer_row_certificate"], a["count_certificate"]
    for x, y in (("full_seven_row_multiplier", "row_multiplier"), ("column_evaluation_in_allowed_order", "column_product"),
                 ("target_evaluation", "target_product"), ("normalization_divisor", "normalization_divisor")):
        assert count[x] == acount[y]
    assert count["full_seven_row_multiplier"] == [45, 0, 0, 3, 4, -1, 1]
    assert count["normalized_count_identity"] == "n117+n190+n379=5"
    assert p["required_special_count"] == "5" and acount["required_total_type117_type190_type379"] == m["required_special_count"] == 5
    pairs = [[117, 117], [190, 190], [379, 379], [117, 190], [190, 379]]
    assert p["approved_type_pair"] == m["approved_type_pair"] == pairs
    kernel = a["selected_kernel_pair"]
    assert p["five_approved_kernel_value"] == kernel and a["selected_kernel_pair_count"] == len(kernel) == 5
    assert [item["type_pair"] for item in kernel] == pairs
    assert [item["value"] for item in kernel] == ["19/7", "27/14", "13/7", "15/7", "12/7"]
    capacity = a["capacity_certificate"]
    assert p["global_capacity"] == {"n117": 2, "n190_per_axis_sign": 2, "n190": 4, "n379_per_axis_sign": 1, "n379": 2}
    assert capacity["global_type117"]["integer_capacity"] == 2
    assert capacity["global_type190_per_sign"]["integer_class_capacity"] == 2 and capacity["global_type190_per_sign"]["global_capacity"] == 4
    assert capacity["global_type379_per_sign"]["integer_class_capacity"] == 1 and capacity["global_type379_per_sign"]["global_capacity"] == 2
    assert [item["upper_bound"] for item in p["exhaustive_occurrence_case_bound"]] == capacity["case_upper_bound"] == [4, 4, 4, 3]
    assert p["maximum_special_count_from_projectors"] == capacity["maximum_total_type117_type190_type379"] == m["maximum_special_count_from_projectors"] == 4
    assert p["coexistence_117_190"]["P13_saturated_entry"] == capacity["pair117_190"]["P13_inner_product"] == "-4/63"
    assert p["coexistence_117_190"]["P13_vector_ratio_190_to_117"] == capacity["pair117_190"]["forced_vector_ratio"] == "-1/2"
    assert p["coexistence_117_190"]["weighted_P11_block_I_J_epsilon_coefficients"] == ["4", "-3/2", "-1/2"]
    assert p["coexistence_117_190"]["n190_cap"] == capacity["saturated_type190_P11_block"]["coexistence_capacity_type190"] == 2
    assert p["coexistence_190_379"]["n190_cap"] == capacity["pair190_379"]["coexistence_capacity_type190"] == 2
    assert p["coexistence_190_379"]["n379_cap"] == capacity["pair190_379"]["coexistence_capacity_type379"] == 1
    return family(80, PAIR80 + ".json", PAIR80 + "_audit.json", "independent scalar audit and accepted hand proof",
                  {"completion_kind": "complete retained-leaf count and five prescribed projector-pair capacity contradiction",
                   "verified_leaf_identity": identities, "sole_retained_leaf_identity": retained, "inherited_support_rejected_branch": [],
                   "inherited_joint_leaf_count": 281, "inherited_infeasible_joint_leaf_count": 280,
                   "complete_count_row_count": 7, "complete_count_column_count": 8, "row_rank": 5, "affine_dimension": 3,
                   "integer_row_certificate": count, "selected_kernel_pair": kernel, "capacity_certificate": capacity,
                   "required_special_count": 5, "maximum_special_count": 4,
                   "historical_producer_independent_audit_complete": False, "historical_producer_source_exclusion_pending_independent_audit": True})


def source102(inputs, base):
    inputs.bind(SUPPORT102 + "_hand_manifest.json", SUPPORT102_MANIFEST_SHA)
    m = inputs.get(SUPPORT102 + "_hand_manifest.json")
    assert m["source_id"] == 102 and m["theory_status"] == "theoryPASS"
    assert m["whole_parent_excluded"] is True and m["global_59_line_problem_claimed_solved"] is False
    assert set(m["artifact"]) == {SUPPORT102 + suffix for suffix in ("_hand.md", "_hand_audit.md", "_count_hand_audit.md")}
    for collection, count in ((m["artifact"], 3), (m["direct_frozen_input"], 11)):
        assert len(collection) == count
        for name, item in collection.items():
            inputs.bind(name, item["sha256"])
            assert len(inputs.read(name)) == item["byte_count"]
    review = m["author_and_review"]
    assert review["proof_author_status"] == "final main and both independent audit documents read in full"
    assert review["independent_projector_audit_status"].startswith("theoryPASS:") and review["independent_count_audit_status"].startswith("theoryPASS:")
    parent, checked, identities = incoming(inputs, base, 102, "spectral_quadratic_field_extension_tail")
    scope = m["complete_inherited_scope"]
    assert scope["verified_inherited_branch"] == checked["verified_inherited_branch"]
    assert scope["inherited_support_rejected_branch"] == checked["inherited_support_rejected_branch"] and len(scope["inherited_support_rejected_branch"]) == 1
    assert len(identities) == scope["verified_joint_leaf_count"] == 83 and scope["retained_leaf_count"] == 1 and scope["previously_infeasible_leaf_count"] == 82
    assert [len(branch["leaf"]) for branch in parent["branch"]] == [46, 37]
    assert all(scope[name] is False for name in ("uses_count_witness_support_as_domain", "uses_parent_union_as_feasibility_domain", "combines_alternative_leaves"))
    projection = {"inherited_branch_index": 1, "support_case_index": 2, "family": "rank_one", "source_file": "spectral_rank_one_odd.json",
                  "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e", "projection_joint_class_index": 46}
    allowed = [0, 11, 78, 107, 125, 322, 389, 411, 467, 726, 845, 984]
    retained = {"inherited_projection_identity": projection, "joint_leaf_index": 0, "field_class_index_by_factor": [0],
                "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}
    assert [item for item in identities if item["configuration_status"] == "rationally feasible"] == [retained]
    assert scope["retained_projection_identity"] == projection and scope["retained_joint_leaf_index"] == 0
    assert scope["retained_field_class_index_by_factor"] == [0] and scope["retained_allowed_deletion_index"] == allowed
    copied = m["copied_frozen_identity"]
    data = ordinary(inputs, base, 102, copied)
    assert len(data["deck"]) == copied["ordinary_deck_size"] == 1039
    leaf = parent["branch"][1]["leaf"][0]
    assert copied["retained_full_column_by_allowed_index"] == leaf["full_column_by_allowed_index"]
    assert copied["retained_full_target"] == leaf["full_target"] == ["59", "-59", "-590", "360", "1375", "-293", "-780", "0"]
    assert len(leaf["full_column_by_allowed_index"]) == 12 and all(len(column) == 8 for column in leaf["full_column_by_allowed_index"])
    old = indexed(inputs.get("spectral_rank_one_odd.json")["candidate"])[102]
    assert copied["minimal_polynomial_descending"] == old["minimal_polynomial_descending"]
    p9 = {item["eigenvalue"]: item for item in old["root"]}[9]
    assert p9["minimal_polynomial_derivative"] == p9["positive_rank_one_trace"] == 3584
    diagonal = [p9["diagonal"][i] for i in allowed]
    assert diagonal == [0, 0, 0, 0, 512, 512, 512, 0, 0, 512, 512, 512]
    result = m["hand_proof_result"]
    flags(result, ("projector_argument_alone_suffices_with_inherited_scope", "count_argument_uses_signed_norm_row"))
    assert result["projector_argument_uses_signed_norm_row_within_retained_leaf"] is False
    execution = m["execution_scope"]
    assert all(execution[name] is False for name in ("new_mathematical_program_executed", "linear_program_executed", "enumeration_or_graph_search_executed",
               "symbolic_computation_executed", "compressed_evidence_replayed", "frozen_old_file_modified", "bound_proof_or_audit_modified_by_manifest_operation"))
    assert execution["new_mathematical_cpu_seconds"] == 0
    return family(102, SUPPORT102 + "_hand.md", SUPPORT102 + "_hand_audit.md", "two independent accepted hand proofs; no new numerical certificate run",
                  {"completion_kind": "complete retained-leaf simple-projector support and independent full-count integrality contradictions",
                   "verified_leaf_identity": identities, "sole_retained_leaf_identity": retained,
                   "inherited_support_rejected_branch": scope["inherited_support_rejected_branch"], "complete_inherited_scope": scope,
                   "complete_count_row_count": 8, "complete_count_column_count": 12, "projector9_positive_trace": 3584,
                   "projector9_positive_diagonal_by_allowed_index": diagonal, "projector9_forced_support": 7, "principal_seidel_row_sum_bound": 6,
                   "hand_proof_result": result, "independent_count_audit_file": SUPPORT102 + "_count_hand_audit.md", "independent_theory_status": "theoryPASS",
                   "new_mathematical_program_executed": False, "numerical_audit_claimed_for_new_hand_proof": False})


def source263(inputs, base):
    p = record(inputs, GEOM263 + ".json", "producer_sha256", GEOM263 + ".py")
    a = record(inputs, GEOM263 + "_numeric_audit.json", "auditor_sha256", GEOM263 + "_numeric_audit.py")
    inputs.bind(GEOM263 + "_theory_audit.md", a["theory_audit_sha256"])
    flags(p, ("complete", "assessment_complete", "source263_excluded", "complete_frozen_incoming_scope_verified"))
    flags(a, ("audit_complete", "parent_excluded", "source263_excluded", "complete_frozen_incoming_scope_verified",
              "entire_producer_certificate_compared", "original_F_polynomial_transform_verified", "standard_library_only"))
    assert p["source_id"] == a["source_id"] == 263 and a["audit"] == "pass"
    assert p["failure"] is a["failure"] is None and p["independent_audit_complete"] is False
    assert len(p["input_sha256"]) == 64 and len(a["input_sha256"]) == a["input_count"] == 66
    certificate = p["certificate"]
    binding, arithmetic = certificate["binding"], certificate["arithmetic"]
    assert p["input_sha256"] == a["verified_incoming_input_sha256"] == binding["input_sha256"]
    assert a["input_sha256"] == {**p["input_sha256"], **a["artifact_sha256"]}
    assert set(a["artifact_sha256"]) == {GEOM263 + ".py", GEOM263 + ".json"}
    assert set(arithmetic) == set(a["verified_producer_certificate_sections"]) == {"polynomial", "count", "quadratic", "projector", "closure"}
    parent, checked, identities = incoming(inputs, base, 263, "spectral_quadratic_field_tail")
    assert binding["incoming_leaf"] == identities and binding["incoming_branch"] == checked["verified_inherited_branch"]
    assert len(identities) == a["incoming_joint_leaf_count"] == 319 and len(parent["branch"]) == a["incoming_branch_count"] == 6
    assert a["inherited_excluded_leaf_count"] == 318 and a["newly_excluded_leaf_count"] == 1
    projection = {"inherited_branch_index": 4, "support_case_index": 5, "family": "rank_one", "source_file": "spectral_rank_one_odd.json",
                  "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e", "projection_joint_class_index": 11}
    allowed = [0, 1, 32, 57, 75, 83, 148, 229, 363, 605, 696, 755, 926, 1099]
    retained = {"inherited_projection_identity": projection, "joint_leaf_index": 0, "field_class_index_by_factor": [0],
                "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}
    assert binding["retained_leaf_identity"] == a["verified_retained_leaf_identity"] == retained
    assert [item for item in identities if item["configuration_status"] == "rationally feasible"] == [retained]
    assert certificate["type_order"] == allowed
    flags(binding, ("old_leaf_exclusions_inherited_without_replay", "common_quadratic_switching_theorem_inherited"))
    count = arithmetic["count"]
    leaf = parent["branch"][4]["leaf"][0]
    assert count["target"] == leaf["full_target"] == ["59", "0", "-590", "78", "1508", "-152", "-768", "0"]
    assert len(count["rows"]) == 8 and all(len(row) == 14 for row in count["rows"]) and a["full_count_matrix_shape"] == [8, 14]
    assert [list(column) for column in zip(*count["rows"])] == [list(map(str, column)) for column in leaf["full_column_by_allowed_index"]]
    assert count["rank"] == "6" and a["coefficient_rank"] == 6 and count["affine_dimension"] == "8" and a["affine_dimension"] == 8
    assert count["direct_minor_determinant"] == a["count_minor_determinant"] == "24"
    assert count["affine_constant_then_free_coefficient_by_type"] == {
        str(i): a["count_affine_by_variable"][letter] for i, letter in zip(allowed, "abcdefghijklmn")}
    assert len(count["direct_row_certificate"]) == 2 and [item["target"] for item in count["direct_row_certificate"]] == ["2", "40"]
    projector, closure = arithmetic["projector"], arithmetic["closure"]
    pairs = [[1099, i] for i in allowed] + [[32, 32]]
    assert projector["new_weighted_pair_domain"] == [[str(x), str(y)] for x, y in pairs]
    assert [[str(x), str(y), value] for x, y, value in a["verified_weighted_type_pair"]] == [
        [item["left_type"], item["right_type"], item["weighted_quadratic_entry"]] for item in projector["new_weighted_pair_certificate"]]
    assert len(a["verified_weighted_type_pair"]) == a["verified_weighted_type_pair_count"] == 15
    assert a["verified_beta_square_identity_count"] == 14 and a["verified_rational_projector_diagonal_count"] == 56
    assert projector["weighted_quadratic_basis"] == a["weighted_eta_basis_matrix"] == [["2/5", "1/5"], ["1/5", "1/5"]]
    assert closure["type1099_absence"]["conclusion_n"] == "0" and a["type1099_excluded"] is True
    assert closure["type32_capacity"]["capacity"] == "36" and a["type32_capacity"] == 36
    final = closure["final_count_reduction"]
    assert final["unique_final_count"] == a["unique_forced_count_vector"] == ["5", "1", "36", "0", "14", "0", "0", "2", "0", "0", "0", "0", "1", "0"]
    assert final["terminal_parity_row"] == a["terminal_parity_row"] == ["0", "1", "0", "0", "3", "0", "0", "-2", "0", "0", "0", "0", "0", "0"]
    assert final["terminal_count_dot_product"] == "39" and final["terminal_residue_mod2"] == a["terminal_count_residue_mod2"] == "1"
    return family(263, GEOM263 + ".json", GEOM263 + "_numeric_audit.json", "independent scalar audit and accepted hand proof",
                  {"completion_kind": "complete retained-leaf projector capacity, full count reduction and individual-sign parity contradiction",
                   "verified_leaf_identity": identities, "sole_retained_leaf_identity": retained,
                   "inherited_support_rejected_branch": checked["inherited_support_rejected_branch"],
                   "inherited_joint_leaf_count": 319, "inherited_infeasible_joint_leaf_count": 318,
                   "complete_count_row_count": 8, "complete_count_column_count": 14, "row_rank": 6, "affine_dimension": 8,
                   "direct_count_row_certificate": count["direct_row_certificate"], "verified_weighted_type_pair": a["verified_weighted_type_pair"],
                   "type1099_absence": closure["type1099_absence"], "type32_capacity": closure["type32_capacity"], "final_count_reduction": final,
                   "historical_producer_independent_audit_complete": False})


def source1042(inputs, base):
    p = record(inputs, COUNT1042 + ".json", "producer_sha256", COUNT1042 + ".py")
    a = record(inputs, COUNT1042 + "_audit.json", "auditor_sha256", COUNT1042 + "_audit.py")
    inputs.bind(COUNT1042 + "_input.json", COUNT1042_MANIFEST_SHA)
    manifest = inputs.get(COUNT1042 + "_input.json")
    assert len(p["input_sha256"]) == 4 and len(a["input_sha256"]) == 6
    assert a["input_sha256"] == {**p["input_sha256"], **{COUNT1042 + suffix: inputs.expected[COUNT1042 + suffix]
                                                      for suffix in (".py", ".json")}}
    for data in (p, a):
        flags(data, ("complete", "excluded"))
        assert data["source_id"] == 1042 and data["batch"] == "B27" and data["failure"] is None
        assert data["selected_source_id"] == data["completed_source_id"] == data["excluded_source_id"] == [1042]
        assert data["pending_source_id"] == []
        for name in ("linear_programs_run", "enumeration_run", "classification_run", "old_mathematical_certificates_replayed", "producer_or_helper_imported"):
            assert data[name] is False
    assert a["audit"] == "pass"
    flags(a, ("all_producer_output_fields_checked", "independent_binomial_normalization_used", "independent_discriminant_norm_formula_used"))
    assert [a[name] for name in ("full_matrix_entry_count_checked", "norm_value_count_checked", "raw_h_polynomial_count_checked",
                                "projector_diagonal_count_checked")] == [128, 16, 16, 16]
    parent, checked, identities = incoming(inputs, base, 1042, "spectral_quadratic_field_last")
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one", "source_file": "spectral_rank_one_odd.json",
                  "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e", "projection_joint_class_index": 0}
    allowed = [6, 13, 21, 22, 77, 82, 124, 170, 195, 257, 330, 381, 385, 458, 545, 605]
    identity = {"inherited_projection_identity": projection, "joint_leaf_index": 2, "field_class_index_by_factor": [2], "allowed_deletion_index": allowed}
    retained = {**identity, "configuration_status": "rationally feasible"}
    assert len(identities) == 599 and [row for row in identities if row["configuration_status"] == "rationally feasible"] == [retained]
    coverage = {"frozen_batch": "B26", "verified_leaf_count": 599, "previously_excluded_leaf_count": 598, "retained_leaf_count": 1,
                "inherited_leaf": retained, "scope_and_complete_flags_verified": True, "prior_certificates_mathematically_replayed": False}
    assert p["inherited_coverage"] == a["inherited_coverage"] == manifest["inherited_leaf_scope"] == coverage
    leaf, old_leaf = p["leaf"], parent["branch"][0]["leaf"][2]
    assert a["leaf_identity"] == {name: leaf[name] for name in identity} == identity
    assert leaf["full_column_by_allowed_index"] == old_leaf["full_column_by_allowed_index"]
    assert list(map(str, leaf["full_target"])) == old_leaf["full_target"] == ["59", "0", "-531", "109", "1113", "-318", "-396", "0"]
    assert len(leaf["full_column_by_allowed_index"]) == 16 and all(len(column) == 8 for column in leaf["full_column_by_allowed_index"])
    old_factor = old_leaf["factor_frame"][0]
    assert leaf["beta_ascending_by_allowed_index"] == [old_factor["beta_ascending"][str(i)] for i in allowed]
    assert leaf["norm_by_allowed_index"] == old_factor["norm_by_allowed_index"]
    assert leaf["positive_norm_row_scale"] == old_factor["positive_row_scale"] == 4
    assert leaf["representative_deletion_index"] == old_factor["representative_deletion_index"] == 6
    assert leaf["norm_factor_descending"] == old_factor["factor_polynomial_descending"] == [1, -23, 114]
    assert leaf["full_ordinary_rows_and_norm_row_reconstructed"] is True
    assert p["original_spectrum"]["ordinary_F_descending"] == base["coefficients"][1042]
    assert p["original_spectrum"]["raw_normalization_verified"] is True
    assert len(leaf["h_descending_by_allowed_index"]) == 16 and all(len(h) == 7 for h in leaf["h_descending_by_allowed_index"])
    parity = {"modulus": 2, "row_multiplier": [0, 0, 0, 1, 0, 1, 0, 1],
              "column_product": [0, -10, -40, -8, 34, 24, -24, -16, -54, 30, -22, 112, -76, 102, -156, 224],
              "target_product": -209, "column_residue": [0] * 16, "target_residue": 1, "no_integer_solution": True}
    assert p["parity_certificate"] == a["parity_certificate"] == parity
    support = p["support_certificate"]
    assert support == a["support_certificate"]
    assert support["eigenvalue"] == 13 and support["minimal_derivative_at_eigenvalue"] == 2304
    assert support["projector_trace"] == 1 and support["positive_deletion_index"] == [21, 22, 82, 330, 381]
    assert support["positive_projector_diagonal"] == "1/9" and support["forced_actual_support_count"] == 9
    assert support["principal_seidel_absolute_row_sum_bound"] == 8
    assert support["unnormalized_diagonal_by_allowed_index"] == [0, 0, 256, 256, 0, 256, 0, 0, 0, 0, 256, 256, 0, 0, 0, 0]
    assert support["projector_diagonal_by_allowed_index"] == ["0", "0", "1/9", "1/9", "0", "1/9", "0", "0", "0", "0", "1/9", "1/9", "0", "0", "0", "0"]
    flags(support, ("eigenvalue_exceeds_row_sum_bound", "applies_only_after_new_leaf_restriction"))
    return family(1042, COUNT1042 + ".json", COUNT1042 + "_audit.json", "independent scalar audit and accepted hand proof",
                  {"completion_kind": "complete retained-leaf integer parity and independent simple-projector support contradiction",
                   "verified_leaf_identity": identities, "sole_retained_leaf_identity": retained,
                   "inherited_support_rejected_branch": checked["inherited_support_rejected_branch"], "inherited_coverage": coverage,
                   "complete_count_row_count": 8, "complete_count_column_count": 16,
                   "parity_certificate": parity, "support_certificate": support})


def source1105(inputs, base):
    inputs.bind(HAND1105 + "_manifest.json", HAND1105_MANIFEST_SHA)
    m = inputs.get(HAND1105 + "_manifest.json")
    assert (m["source_id"], m["batch"], m["record_kind"], m["theory_status"], m["result"]) == (
        1105, "B27", "metadata-only binding of an independently audited hand proof", "theoryPASS", "whole-parent exclusion")
    assert m["whole_parent_excluded"] is True and m["global_59_line_problem_claimed_solved"] is False
    assert set(m["artifact"]) == {HAND1105 + ".md", HAND1105 + "_audit.md"}
    for collection, count in ((m["artifact"], 2), (m["direct_frozen_input"], 6)):
        assert len(collection) == count
        for name, item in collection.items():
            inputs.bind(name, item["sha256"])
            assert len(inputs.read(name)) == item["byte_count"]
    review = m["author_and_review"]
    assert review["proof_author_status"] == "complete hand proof"
    assert review["independent_audit_status"].startswith("theoryPASS;")
    assert review["research_lead_status"] == "PASS after full reading of both bound Markdown artifacts"
    parent, checked, identities = incoming(inputs, base, 1105, "spectral_quadratic_field")
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_two",
                  "source_file": "spectral_low_rank_projection_screen_record/source-1105.json",
                  "source_sha256": "e73c437660f028ba800b53fd0d2dca2da3428b5796498b7079542b87228bacad", "projection_joint_class_index": 5}
    allowed = [4, 6, 26, 41, 69, 98, 140, 159]
    expected = [{"inherited_projection_identity": projection, "joint_leaf_index": index, "field_class_index_by_factor": [index],
                 "allowed_deletion_index": indices, "configuration_status": "infeasible" if index else "rationally feasible"}
                for index, indices in enumerate((allowed, [28], [63]))]
    assert identities == expected
    scope = m["complete_inherited_scope"]
    assert scope["all_three_leaves_covered"] is True
    assert scope["uses_parent_union_as_feasibility_domain"] is scope["combines_alternative_leaves"] is False
    assert scope["inherited_branch_count"] == len(parent["branch"]) == 1 and scope["joint_leaf_count"] == 3
    assert scope["inherited_projection_identity"] == projection
    branch = parent["branch"][0]
    assert scope["before_field_allowed_deletion_index"] == branch["before_field_allowed_deletion_index"] == [4, 6, 26, 28, 41, 63, 69, 98, 140, 159]
    assert scope["omitted_all_zero_joint_class"] == branch["omitted_all_zero_joint_class"] == []
    assert scope["support_rejected_branch"] == checked["inherited_support_rejected_branch"] == []
    assert len(scope["joint_leaf"]) == 3
    for saved, old in zip(scope["joint_leaf"], expected):
        assert all(saved[name] == old[name] for name in ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index"))
        assert saved["frozen_B22_configuration_status"] == old["configuration_status"] and saved["hand_proof_status"] == "excluded"
    copied = m["copied_frozen_identity"]
    ordinary(inputs, base, 1105, copied)
    assert copied["minimal_polynomial_descending"] == [1, -55, 1116, -9354, 11669, 258193, -1055010]
    assert [(item["polynomial_descending"], item["degree"], item["multiplicity"], item["simple"])
            for item in copied["non_minus_five_factor_metadata"]] == [([1, -11], 1, 12, False), ([1, -25, 138], 2, 1, True), ([1, -24, 139], 2, 2, False)]
    leaf = branch["leaf"][0]
    assert copied["surviving_leaf_full_target"] == leaf["full_target"] == ["59", "0", "-531", "-143", "816", "384", "0"]
    assert leaf["full_column_by_allowed_index"] == [
        [1, 0, -9, -3, 15, 8, 4], [1, 0, -9, -2, 11, 2, 3], [1, 0, -9, -1, 9, 0, -6], [1, 0, -9, -1, 12, 0, 4],
        [1, 0, -9, 0, 9, 2, -23], [1, 0, -9, 0, 15, 2, -3], [1, 0, -9, 2, 9, 0, 38], [1, 0, -9, 3, 8, 0, -48]]
    assert [leaf["factor_frame"][0]["beta_ascending"][str(i)] for i in allowed] == [
        ["1", "0"], ["9/2", "-1/4"], ["8", "-1/2"], ["1", "0"], ["23/2", "-3/4"], ["-5/2", "1/4"], ["10", "-1/2"], ["15", "-1"]]
    execution = m["execution_scope"]
    assert all(execution[name] is False for name in ("new_mathematical_program_executed", "linear_program_executed", "enumeration_or_graph_search_executed",
               "symbolic_computation_executed", "compressed_evidence_replayed", "prior_B22_or_B26_file_modified", "bound_proof_or_audit_modified"))
    assert execution["new_mathematical_cpu_seconds"] == 0
    return family(1105, HAND1105 + ".md", HAND1105 + "_audit.md", "independent accepted hand proof; no new numerical certificate run",
                  {"completion_kind": "complete three-leaf hand exclusion by count reduction, common field switching and adjacency sums",
                   "verified_leaf_identity": identities, "sole_retained_leaf_identity": expected[0], "inherited_support_rejected_branch": [],
                   "complete_inherited_scope": scope, "complete_count_row_count": 7, "complete_count_column_count": 8,
                   "hand_proof_artifact": m["artifact"], "independent_theory_status": "theoryPASS",
                   "new_mathematical_program_executed": False, "numerical_audit_claimed_for_new_hand_proof": False})


def complete_groups(inputs, result):
    assert ROOT_ACCEPTED_CUT == set(EXPECTED_SOURCE_ID)
    groups = SINGLETON_GROUPS
    assert set(groups) == {"source" + str(i) for i in EXPECTED_SOURCE_ID}
    files = set().union(*(set(group) for group in groups.values()))
    assert len(files) == sum(map(len, groups.values())) == 53 and files == set(FINAL_EVIDENCE)
    assert GEOM25 + "_hand.md" not in files
    assert result["complete_evidence_group_file"] == groups
    inputs.bind_map(FINAL_EVIDENCE)
    m = inputs.get(COUNT1042 + "_input.json")
    flags(m, ("manifest_complete", "independent_scalar_audit_complete", "all_producer_output_fields_independently_checked",
              "inherited_b26_group_all_physical_bytes_unchanged_verified"))
    assert m["new_excluded_source_id"] == m["selected_source_id"] == m["completed_source_id"] == [1042]
    assert m["pending_source_id"] == [] and m["independent_hand_audit"] == "pass"
    assert len(m["new_artifact_sha256"]) == m["new_artifact_count_excluding_manifest"] == 10
    assert set(m["new_artifact_sha256"]) | {COUNT1042 + "_input.json"} == set(groups["source1042"])
    assert m["new_artifact_count_including_manifest"] == 11
    for name in ("new_artifact_sha256", "scalar_input_sha256", "all_direct_inherited_input_sha256", "inherited_b26_group_sha256"):
        inputs.bind_map(m[name])
    assert len(m["scalar_input_sha256"]) == 4 and len(m["all_direct_inherited_input_sha256"]) == 11
    old = inputs.get("spectral_quadratic_field_last_input.json")
    assert m["inherited_b26_group_sha256"] == {**old["frozen_new_artifact_sha256"],
        "spectral_quadratic_field_last_input.json": "0ac1128d56211d955a88587310cdd44eebbc94cb0969304b942c5cc2f532f2dd"}
    assert len(m["inherited_b26_group_sha256"]) == m["inherited_b26_group_file_count"] == 75
    assert set(m["new_artifact_byte_length"]) == set(m["new_artifact_sha256"])
    for name, size in m["new_artifact_byte_length"].items():
        assert len(inputs.read(name)) == size and FINAL_EVIDENCE[name] == m["new_artifact_sha256"][name]
    assert FINAL_EVIDENCE[COUNT1042 + "_input.json"] == COUNT1042_MANIFEST_SHA
    for stem, suffix, digest, count in ((INTEGER24, "_manifest.json", INTEGER24_MANIFEST_SHA, 2),
                                        (HAND1105, "_manifest.json", HAND1105_MANIFEST_SHA, 2),
                                        (SUPPORT102, "_hand_manifest.json", SUPPORT102_MANIFEST_SHA, 3)):
        manifest = inputs.get(stem + suffix)
        assert FINAL_EVIDENCE[stem + suffix] == digest and len(manifest["artifact"]) == count
        for name, item in manifest["artifact"].items():
            assert FINAL_EVIDENCE[name] == item["sha256"] and len(inputs.read(name)) == item["byte_count"]
    m75 = inputs.get(L1_75 + "_input.json")
    assert FINAL_EVIDENCE[L1_75 + "_input.json"] == L1_75_MANIFEST_SHA
    assert m75["new_artifact_count_including_manifest"] == 3 and m75["new_artifact_count_excluding_manifest"] == 2
    assert set(m75["new_artifact_sha256"]) | {L1_75 + "_input.json"} == set(groups["source75"])
    assert all(FINAL_EVIDENCE[name] == digest for name, digest in m75["new_artifact_sha256"].items())
    pair = inputs.get(PAIR80 + "_manifest.json")
    assert FINAL_EVIDENCE[PAIR80 + "_manifest.json"] == PAIR80_MANIFEST_SHA
    flags(pair, ("source_excluded", "producer_and_independent_audit_complete", "independent_theory_review_passed",
                 "root_pre_execution_theory_and_full_producer_static_review_passed", "root_full_final_independent_checker_static_review_passed",
                 "historical_producer_pending_audit_flags_preserved"))
    assert pair["source_id"] == 80 and pair["evidence_batch"] == "B27"
    assert pair["completion_artifact"] == PAIR80 + "_audit.json"
    completion = inputs.get(pair["completion_artifact"])
    assert all(completion[name] == value for name, value in pair["required_completion_field"].items())
    mapping = {item["file"]: item["sha256"] for item in pair["file"]}
    assert len(mapping) == len(pair["file"]) == 9 and set(mapping) | {PAIR80 + "_manifest.json"} == set(groups["source80"])
    inputs.bind_map(mapping)
    for item in pair["file"]:
        assert len(inputs.read(item["file"])) == item["byte_count"] and FINAL_EVIDENCE[item["file"]] == item["sha256"]
    return groups


def run():
    assert FINAL_READINESS_ACCEPTED and ROOT_ACCEPTED_CUT == set(EXPECTED_SOURCE_ID) and EXPECTED_INPUT_COUNT is not None
    assert set(ARTIFACT) == {PREFIX + suffix for suffix in (".py", ".json", "_input.json", ".md")}
    raw_artifacts = {name: (WORK / name).read_bytes() for name in ARTIFACT}
    assert {name: sha(raw) for name, raw in raw_artifacts.items()} == ARTIFACT
    result, snapshot = [json.loads(raw_artifacts[PREFIX + suffix]) for suffix in (".json", "_input.json")]
    assert result["summary_script_sha256"] == ARTIFACT[PREFIX + ".py"]
    assert result["input_snapshot_file"] == PREFIX + "_input.json" and result["input_snapshot_sha256"] == ARTIFACT[PREFIX + "_input.json"]
    assert result["input_sha256"] == snapshot["input_sha256"] and len(snapshot["input_sha256"]) == result["checked_input_file_count"] == EXPECTED_INPUT_COUNT
    assert result["fixed_new_evidence_file_sha256"] == snapshot["final_evidence_sha256"] == FINAL_EVIDENCE
    assert result["new_method_priority_order"] == snapshot["new_method_priority_order"] == METHOD
    assert result["root_accepted_source_id"] == snapshot["root_accepted_source_id"] == EXPECTED_SOURCE_ID
    assert result["complete_evidence_group_file"] == snapshot["complete_evidence_group_file"]
    assert result["format_version"] == snapshot["format_version"] == 1 and result["frozen_batch"] == snapshot["frozen_batch"] == "B27"
    assert result["scope"] == snapshot["scope"] and not set(ARTIFACT) & set(snapshot["input_sha256"])
    inputs = Inputs(snapshot)
    base = baseline(inputs, result, snapshot)
    groups = complete_groups(inputs, result)
    inputs.bind_map(SEPARATE_INPUT_SHA256)
    assert result["separate_input_sha256"] == SEPARATE_INPUT_SHA256 and len(SEPARATE_INPUT_SHA256) == 5
    assert not set(SEPARATE_INPUT_SHA256) & set(FINAL_EVIDENCE)
    families = {METHOD[0]: source24(inputs, base), METHOD[1]: source25(inputs, base), METHOD[2]: source75(inputs, base),
                METHOD[3]: source80(inputs, base), METHOD[4]: source102(inputs, base), METHOD[5]: source263(inputs, base),
                METHOD[6]: source1042(inputs, base), METHOD[7]: source1105(inputs, base)}
    assert result["family_coverage"] == {name: data["coverage"] for name, data in families.items()}
    cuts = {name: data["excluded"] for name, data in families.items()}
    assert list(cuts) == METHOD and list(cuts.values()) == EXPECTED_CUT
    assert set().union(*cuts.values()) == ROOT_ACCEPTED_CUT and sum(map(len, cuts.values())) == 8
    assert ROOT_ACCEPTED_CUT <= base["remaining"] and not ROOT_ACCEPTED_CUT & base["excluded"]
    assert all(data["completed"] == data["selected"] == data["excluded"] and not data["pending"] and not data["retained"] for data in families.values())
    excluded, remaining = base["excluded"] | ROOT_ACCEPTED_CUT, base["remaining"] - ROOT_ACCEPTED_CUT
    assert len(excluded) == 1711 and remaining == {3, 16, 23, 36, 38, 55, 891}
    assert not set(METHOD) & set(base["methods"])
    methods = {**base["methods"], **cuts}
    assert set().union(*methods.values()) == excluded and sum(map(len, methods.values())) == 1711
    old_rows, rows = base["old_rows"], base["rows"]
    simple = {i for i, row in old_rows.items() if row["simple_integer_classification"] == "has-simple-integer-root"}
    no_simple = {i for i, row in old_rows.items() if row["simple_integer_classification"] == "no-simple-integer-root"}
    high = unique(base["base"]["profile_high_degree_only_source_id"])
    assert len(simple) == 289 and len(no_simple) == 353 and not simple & no_simple
    assert len(base["remaining"] & simple) == 11 and len(base["remaining"] & no_simple) == 4
    assert len(remaining & simple) == 5 and len(remaining & no_simple) == 2
    assert {24, 75, 80, 102, 263, 1042} <= simple and {25, 1105} <= no_simple
    assert len(high) == 258 and not high & remaining and remaining <= simple | no_simple
    old_class = base["r1"]
    domain = unique(old_class["selected_source_id"])
    norm_cut, norm_retained = unique(old_class["norm_frame_excluded_source_id"]), unique(old_class["norm_frame_retained_source_id"])
    assert len(domain) == 28 and len(norm_cut) == 19 and len(norm_retained) == 9
    assert not norm_cut & norm_retained and norm_cut | norm_retained == domain
    assert old_class["completed_source_id"] == sorted(domain)
    cumulative = {**old_class, "completed_still_globally_remaining_source_id": sorted(domain & remaining),
                  "norm_frame_retained_but_globally_excluded_source_id": sorted(norm_retained - remaining)}
    assert cumulative["completed_still_globally_remaining_source_id"] == [23]
    assert cumulative["norm_frame_retained_but_globally_excluded_source_id"] == [75, 79, 80, 102, 129, 217, 263, 1042]
    assert result["previous_r1_quadratic_cumulative_coverage"] == old_class and result["r1_quadratic_cumulative_coverage"] == cumulative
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
        "new_excluded_source_id": EXPECTED_SOURCE_ID, "new_excluded_count": 8,
        "raw_new_evidence_source_id": {name: sorted(ids) for name, ids in cuts.items()}, "new_method_source_id": {name: sorted(ids) for name, ids in cuts.items()},
        "new_evidence_raw_exclusion_count": 8, "new_evidence_union_count": 8, "new_evidence_duplicate_count": 0,
        "new_evidence_overlap_source_id": {}, "new_evidence_already_excluded_source_id": [], "new_evidence_already_excluded_count": 0,
        "selected_evidence_already_excluded_source_id": [], "selected_evidence_already_excluded_count": 0,
        "new_evidence_selected_source_id": EXPECTED_SOURCE_ID, "new_evidence_selected_parent_count": 8,
        "new_evidence_completed_source_id": EXPECTED_SOURCE_ID, "new_evidence_completed_parent_count": 8,
        "new_evidence_pending_source_id": [], "new_evidence_pending_parent_count": 0,
        "exclusion_method_count": {name: len(ids) for name, ids in methods.items()}, "method_source_id": {name: sorted(ids) for name, ids in methods.items()},
        "unconditional_excluded_count": 1711, "remaining_count": 7, "remaining_ordinary_feasible_count": 7,
        "ordinary_pending_count": 0, "ordinary_completed_count": 1214, "ordinary_excluded_count": 572, "ordinary_rationally_feasible_count": 642,
        "simple_integer_classification_domain_count": 642, "simple_integer_spectrum_count": 289, "no_simple_integer_spectrum_count": 353,
        "remaining_simple_integer_count": 5, "remaining_no_simple_integer_count": 2, "profile_high_degree_only_source_id": sorted(high),
        "remaining_high_degree_only_count": 0, "remaining_high_degree_only_source_id": [], "remaining_no_simple_integer_with_simple_quadratic_count": 2,
        "matrix_existence_status": "unsolved", "status_count": {"excluded": 1711, "ordinary-feasible": 7},
        "excluded_source_id": sorted(excluded), "remaining_source_id": sorted(remaining),
        "deduplication_rule": "All eight complete parent exclusions are mutually disjoint final-B26 survivors; every hand or scalar certificate has an accepted independent complete-scope audit",
        "scope": "B27 complete-parent union of accepted projector geometry, integrality and independently audited hand proofs; matrix existence remains unresolved",
        "whole_parent_completion_gate": "Every counted parent has complete inherited alternative coverage and an accepted independent scalar or hand audit; hand-only evidence is identified explicitly",
        "classification_completion_rule": "All 28 R1 quadratic parents retain their frozen rational norm-frame classification; only downstream global exclusion status changes",
        "separate_conditional_case": "MM C8 excluded only within the specified geometric branch; no additional global spectrum exclusion",
        "excluded_from_union_scope": ["conditional K2 and K3 geometry", "conditional MM graph exclusions as standalone global spectrum exclusions",
                                      "partial source3,16,23,891 investigations and all other evidence outside the fixed B27 proof groups"],
        "limitation": "Remaining rational counts and projected frames do not construct Seidel matrices; a complete frozen metadata union does not mean the exploration is complete.",
    }
    for name, value in expected_top.items():
        assert result[name] == value, name
    flags(result, ("summary_complete", "source_enumeration_complete", "admissible_deletion_complete", "all_selected_new_evidence_parents_examined", "r1_quadratic_stage_classification_unchanged"))
    for name in ("deletion_complete", "inherited_simple_integer_classification_recomputed", "conditional_geometric_cases_counted_as_new_spectra",
                 "lp_or_old_mathematical_verification_rerun", "compressed_profile_decompressed_by_summary"):
        assert result[name] is False
    inputs.finish()
    return {"format_version": 1, "frozen_batch": "B27", "audit_complete": True, "freeze_recommended": True,
            "source_file": SOURCE, "source_sha256": SOURCE_SHA, "source_count": 1718,
            "artifact_sha256": ARTIFACT, "input_sha256": inputs.checked, "checked_input_file_count": len(inputs.checked),
            "previous_seventy_eight_file_sha256": base["previous"], "previous_seventy_eight_summary_files_unchanged": True,
            "fixed_new_evidence_file_sha256": FINAL_EVIDENCE, "complete_evidence_group_file": groups,
            "separate_input_sha256": SEPARATE_INPUT_SHA256, "conditional_mm_graph_case_counted_as_global_spectrum_exclusion": False,
            "root_accepted_source_id": EXPECTED_SOURCE_ID, "new_excluded_source_id": EXPECTED_SOURCE_ID, "new_excluded_count": 8,
            "unconditional_excluded_count": 1711, "remaining_count": 7, "remaining_simple_integer_count": 5, "remaining_no_simple_integer_count": 2,
            "new_evidence_selected_parent_count": 8, "new_evidence_completed_parent_count": 8, "new_evidence_pending_parent_count": 0, "new_evidence_pending_source_id": [],
            "all_1718_coefficient_keys_and_complete_candidate_rows_verified": True,
            "all_completed_parent_and_branch_identity_coverage_verified": True,
            "all_new_parent_exclusions_have_complete_independent_audit_coverage": True,
            "historical_and_current_r1_classification_statuses_distinguished": True, "r1_quadratic_stage_classification_unchanged": True,
            "hand_only_and_scalar_independent_audit_kinds_distinguished": True, "pending_parent_status_and_no_exclusion_verified": True,
            "previous_r1_quadratic_cumulative_coverage": old_class, "r1_quadratic_cumulative_coverage": cumulative,
            "family_coverage": {name: data["coverage"] for name, data in families.items()},
            "compressed_profile_decompressed_by_auditor": False, "mathematical_proof_or_old_audit_replayed": False, "producer_imported_or_executed": False,
            "working_cpu_limit_seconds_including_import": WORKING_CPU_LIMIT, "cpu_limit_seconds_including_import_and_output": CPU_LIMIT,
            "limitation": "This audit verifies frozen metadata and complete inherited proof coverage; it does not construct any Seidel matrix or resolve the remaining seven spectra."}


def expire(signum, frame):
    raise TimeoutError("B27 independent metadata audit exceeded its approved CPU budget")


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
                      "new_excluded_count": len(ROOT_ACCEPTED_CUT), "unconditional_excluded_count": 1703 + len(ROOT_ACCEPTED_CUT),
                      "remaining_count": 15 - len(ROOT_ACCEPTED_CUT), "elapsed_cpu_seconds_including_import": time.process_time()}), flush=True)
    assert time.process_time() < CPU_LIMIT
    signal.setitimer(signal.ITIMER_PROF, 0)


if __name__ == "__main__":
    main()
