"""Independent B20 manifest, identity, coverage and parent-set audit.

Only the standard library is used. Frozen mathematical certificates are
inherited through their checked hashes and completion flags, never rerun.
"""

import time
import hashlib
import json
from pathlib import Path
import signal


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_frame"
BASE = "spectral_exclusion_summary_extension"
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
ARTIFACT = {
    PREFIX + ".py": "1b4634bc7b06ba60c5d5d6fee9acf4ce4e0d73b2ce7a936e98077969cb897881",
    PREFIX + ".json": "ac1d20ec8784e6220cad33cc4db35dd74a6650c7c4020592eba8d86ded88906a",
    PREFIX + ".md": "2148335ad0899b76ec11126ea2e6f0498994effaad9d3ae41014aae90113a98b",
    PREFIX + "_input.json": "f72c6dac2e9ed314c8c349ff71a55e33cadf5771532f310deced9a276d524d31",
}
BASE_SHA = "3fea1de4f6ad18522d7e096e09a0732d6c58b620a718c34edd187725e92da61c"
BASE_AUDIT_SHA = "8e32caaf8d83abe33e8ccc6924c2d9eb4e4e03eeb09f7edad66b4544968c050b"
BASE_INPUT_SHA = "250c249bd4b6896dc7aa1a8b488718a11f450fa5d005a5592cf97691d031a967"
METHODS = ("resultant_extension_support", "number_field_squareclass_extension", "number_field_projection_frame")
NORM = "spectral_resultant_squareclass_extension"
OLD_FIELD = "spectral_number_field_squareclass_screen"
CPU_LIMIT = 1.5


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def distinct(values):
    answer = set(values)
    assert len(answer) == len(values), "Repeated identity"
    return answer


def rows_by_id(rows):
    answer = {row["source_id"]: row for row in rows}
    assert len(answer) == len(rows)
    assert all(type(i) is int and 1 <= i <= 1718 for i in answer)
    return answer


def true_flags(row, names):
    assert all(row[name] is True for name in names), names


class Frozen:
    def __init__(self, snapshot):
        self.expected = snapshot["input_sha256"]
        self.embedded = snapshot["embedded_utf8_file"]
        self.raw = {}
        self.document = {}
        self.checked = {}
        assert distinct(snapshot["external_file"]) == set(self.expected) - set(self.embedded)
        for name, entry in self.embedded.items():
            self.raw[name] = entry["content"].encode("utf-8")
            assert digest(self.raw[name]) == entry["sha256"] == self.expected[name]

    def read(self, name):
        assert name in self.expected and not Path(name).is_absolute() and ".." not in Path(name).parts
        if name not in self.raw:
            self.raw[name] = (WORK / name).read_bytes()
        if name not in self.checked:
            self.checked[name] = digest(self.raw[name])
            assert self.checked[name] == self.expected[name], name
        return self.raw[name]

    def get(self, name):
        if name not in self.document:
            self.document[name] = json.loads(self.read(name))
        return self.document[name]

    def bind(self, name, expected):
        assert self.expected[name] == expected, name
        self.read(name)

    def bind_map(self, mapping):
        for name, expected in mapping.items():
            assert self.expected[name] == expected, name

    def finish(self):
        for name, expected in self.expected.items():
            if name not in self.checked:
                raw = self.raw[name] if name in self.raw else (WORK / name).read_bytes()
                actual = digest(raw)
                assert actual == expected, name
                self.checked[name] = actual
        assert self.checked == self.expected


def ordinary(frozen, parent, coefficient, spectrum_key):
    filename, fingerprint = parent["ordinary_record_file"], parent["ordinary_record_sha256"]
    assert Path(filename).stem == spectrum_key
    frozen.bind(filename, fingerprint)
    saved = frozen.get(filename)
    assert saved["complete"] is True and saved["configuration"]["status"] == "rationally feasible"
    assert saved["F_coefficient"] == coefficient
    assert saved["deck_size"] == len(saved["deck"])
    return saved


def load_family(frozen, name):
    prefix = "spectral_" + name
    source, audit = frozen.get(prefix + ".json"), frozen.get(prefix + "_audit.json")
    assert source["assessment_complete"] is True and audit["audit_complete"] is True
    assert source["active_source_id"] is None and audit.get("active_source_id") is None
    assert source["pending_source_id"] == [] and audit.get("failure") is None
    frozen.bind_map(source["input_sha256"])
    frozen.bind_map(audit["verified_input_sha256"])
    assert all(audit["verified_input_sha256"][n] == h for n, h in source["input_sha256"].items())
    assert audit["verified_input_sha256"][prefix + ".json"] == frozen.checked[prefix + ".json"]
    if name == METHODS[0]:
        assert audit["source_sha256"] == frozen.checked[prefix + ".json"]
        frozen.bind(prefix + "_audit.py", audit["audit_source_sha256"])
    else:
        frozen.bind(prefix + "_audit.py", audit["auditor_sha256"])
        frozen.bind(prefix + ".py", source["producer_sha256"])
    selected = distinct(source["selected_source_id"])
    assert selected == distinct(source["completed_source_id"])
    assert source["completed_source_id"] == [row["source_id"] for row in source["candidate"]]
    producer_rows, audited_rows = rows_by_id(source["candidate"]), rows_by_id(audit["candidate"])
    assert set(producer_rows) == set(audited_rows) == selected
    for field in ("selected_source_id", "completed_source_id"):
        if field in audit:
            assert distinct(audit[field]) == selected
    excluded = {i for i, row in producer_rows.items() if row["excluded"]}
    assert distinct(source["excluded_source_id"]) == distinct(audit["excluded_source_id"]) == excluded
    assert distinct(source["retained_source_id"]) == distinct(audit["retained_source_id"]) == selected - excluded
    for i, row in producer_rows.items():
        assert row["complete"] is True and row["excluded"] is audited_rows[i]["excluded"]
        if name == METHODS[0]:
            assert audited_rows[i]["audit"] == "pass"
        else:
            assert audited_rows[i]["audit_complete"] is True
    return {"source": source, "audit": audit, "rows": producer_rows, "checked": audited_rows,
            "selected": selected, "excluded": excluded}


def norm_parent(frozen, i, baseline, coefficients, keys, norm_rows, norm_checked, norm_audit):
    meta, audit, base = norm_rows[i], norm_checked[i], baseline[i]
    true_flags(audit, ("complete", "inherited_branch_coverage_complete", "factor_certificate_coverage_complete", "joint_certificate_coverage_complete"))
    assert meta["complete"] is True and meta["excluded"] is audit["excluded"] is False
    name, fingerprint = meta["record_file"], meta["record_sha256"]
    assert (name, fingerprint) == (base["resultant_extension_record_file"], base["resultant_extension_record_sha256"])
    assert (name, fingerprint) == (audit["record_file"], audit["record_sha256"])
    assert norm_audit["checkpoint_sha256"][name] == fingerprint
    frozen.bind(name, fingerprint)
    wrapper = frozen.get(name)
    assert wrapper["complete"] is True and wrapper["source_id"] == i
    frozen.bind_map(wrapper["input_sha256"])
    saved = wrapper["candidate"]
    assert saved["source_id"] == i and saved["complete"] is True and saved["excluded"] is False
    identity = base["ordinary_record_file"], base["ordinary_record_sha256"]
    for row in (meta, audit, saved):
        assert (row["ordinary_record_file"], row["ordinary_record_sha256"]) == identity
    assert norm_audit["ordinary_record_sha256"][identity[0]] == identity[1]
    deck = ordinary(frozen, base, coefficients[i], keys[i])
    assert saved["deletion_deck_size"] == meta["deletion_deck_size"] == audit["deletion_deck_size"] == deck["deck_size"]
    checked_joints = {r["joint_class_index"]: r for r in audit["verified_joint_class"]}
    assert len(checked_joints) == len(audit["verified_joint_class"]) == len(saved["joint_class"])
    assert set(checked_joints) == set(range(len(saved["joint_class"])))
    feasible = []
    for j, leaf in enumerate(saved["joint_class"]):
        proof = checked_joints[j]
        assert leaf["configuration"]["status"] == proof["status"]
        assert leaf["inherited_branch_index"] == proof["inherited_branch_index"]
        if proof["status"] == "rationally feasible":
            feasible.append(j)
        else:
            assert proof["status"] == "infeasible"
    assert feasible == saved["rationally_feasible_joint_class_index"] and feasible
    assert len(feasible) == meta["rationally_feasible_joint_class_count"] == audit["rationally_feasible_joint_class_count"]
    assert len(saved["inherited_branch"]) == len(audit["inherited_branch"]) == meta["inherited_branch_count"]
    for k, (branch, proof) in enumerate(zip(saved["inherited_branch"], audit["inherited_branch"])):
        assert proof["inherited_branch_index"] == k and proof["complete"] is True
        for field in ("support_case_index", "family", "source_file", "source_sha256", "joint_class_index"):
            assert branch[field] == proof[field]
        assert proof["original_allowed_column_count"] == len(branch["allowed_deletion_index"])
        assert branch["ordinary_allowed_columns_checked_equal"] is True
        assert (branch["ordinary_record_file"], branch["ordinary_record_sha256"]) == identity
        assert norm_audit["verified_consumed_inherited_input_sha256"][branch["source_file"]] == branch["source_sha256"]
        frozen.bind_map({branch["source_file"]: branch["source_sha256"]})
    return saved, deck


def projection(saved, joint_index):
    assert type(joint_index) is int and 0 <= joint_index < len(saved["joint_class"])
    leaf = saved["joint_class"][joint_index]
    k = leaf["inherited_branch_index"]
    assert type(k) is int and 0 <= k < len(saved["inherited_branch"])
    inherited = saved["inherited_branch"][k]
    return {"inherited_branch_index": k, "support_case_index": inherited["support_case_index"],
            "family": inherited["family"], "source_file": inherited["source_file"],
            "source_sha256": inherited["source_sha256"], "projection_joint_class_index": inherited["joint_class_index"]}


def support_gate(family, old, base_rows, coefficients):
    data, audit = family["source"], family["audit"]
    true_flags(audit, ("all_original_joint_class_indices_and_full_allowed_lists_verified", "all_inherited_rational_witnesses_reverified", "all_frozen_inputs_unchanged_after_audit"))
    assert data["uses_branch_union_as_domain"] is False
    leaves = removed = tests = union_count = old_union_count = 0
    for i in sorted(family["selected"]):
        row, proof, saved = family["rows"][i], family["checked"][i], old[i][0]
        base = base_rows[i]
        assert (row["extension_record_file"], row["extension_record_sha256"]) == (base["resultant_extension_record_file"], base["resultant_extension_record_sha256"])
        assert (row["ordinary_record_file"], row["ordinary_record_sha256"]) == (base["ordinary_record_file"], base["ordinary_record_sha256"])
        assert row["F_coefficient_descending"] == coefficients[i]
        assert row["ordinary_deletion_deck_size"] == old[i][1]["deck_size"]
        assert proof["F_and_all_deletion_columns_bound_to_frozen_ordinary_record"] is True
        assert [b["joint_class_index"] for b in row["branch"]] == saved["rationally_feasible_joint_class_index"]
        assert len(row["branch"]) == len(proof["branch"])
        kept, union, original_union = [], set(), set()
        for branch, checked in zip(row["branch"], proof["branch"]):
            j = branch["joint_class_index"]
            identity, leaf = projection(saved, j), saved["joint_class"][j]
            assert branch["inherited_branch_index"] == identity["inherited_branch_index"]
            assert branch["support_case_index"] == identity["support_case_index"]
            assert branch["inherited_projection_branch"] == {"family": identity["family"], "source_file": identity["source_file"], "source_sha256": identity["source_sha256"], "joint_class_index": identity["projection_joint_class_index"]}
            assert branch["compatible_class_index_by_factor"] == leaf["compatible_class_index_by_factor"]
            assert branch["allowed_deletion_index"] == leaf["allowed_deletion_index"]
            for field in ("joint_class_index", "inherited_branch_index", "support_case_index", "allowed_deletion_index", "excluded"):
                assert branch[field] == checked[field]
            assert checked["audit"] == "pass"
            assert checked["factor_test_count"] == len(branch["factor_support"]) == len(row["projection_factor"])
            assert branch["excluded"] == any(part["excluded"] for part in branch["factor_support"])
            tests += len(branch["factor_support"])
            leaves += 1
            removed += branch["excluded"]
            original_union.update(branch["allowed_deletion_index"])
            if not branch["excluded"]:
                kept.append(j)
                union.update(branch["allowed_deletion_index"])
        assert row["inherited_allowed_union_deletion_index"] == proof["inherited_allowed_union_deletion_index"] == saved["deletion_index_after_feasible_joint_class_union"] == sorted(original_union)
        assert row["retained_joint_class_index"] == kept and row["excluded"] == (not kept)
        assert row["retained_union_deletion_index"] == proof["retained_union_deletion_index"] == sorted(union)
        union_count += len(union)
        old_union_count += len(original_union)
    assert leaves == data["completed_branch_count"] == audit["completed_branch_count"] == 63
    assert removed == data["excluded_branch_count"] == 20
    assert leaves - removed == data["retained_branch_count"] == audit["retained_branch_count"] == 43
    assert tests == audit["factor_test_count"] == 243 and old_union_count == 1070
    assert union_count == data["retained_union_type_count"] == audit["retained_union_type_count"] == 836
    assert len(family["selected"]) == audit["completed_parent_count"] == 50
    return {"old_branch_count": leaves, "excluded_branch_count": removed, "retained_branch_count": leaves - removed,
            "retained_union_type_count": union_count, "factor_test_count": tests}


def field_gate(frozen, family, old, base_rows):
    data, audit = family["source"], family["audit"]
    profile = frozen.get("spectral_number_field_squareclass_extension_profile.json")
    assert data["stage"] == "screen" and profile["stage"] == "profile"
    assert profile["assessment_complete"] is True and profile["active_source_id"] is None and profile["pending_source_id"] == []
    assert profile["linear_programs_run"] is False and profile["parent_exclusions_decided"] is False
    assert profile["selected_source_id"] == profile["completed_source_id"] == data["selected_source_id"]
    assert set(rows_by_id(profile["candidate"])) == family["selected"]
    assert profile["producer_sha256"] == data["producer_sha256"]
    frozen.bind_map(profile["input_sha256"])
    assert data["uses_parent_union_as_lp_domain"] is False and data["support_moment_intervals_added_to_lp"] is False
    leaves = branches = infeasible = feasible = union_count = weighted = old_union_count = old_weighted = 0
    for i in sorted(family["selected"]):
        row, proof, saved, base = family["rows"][i], family["checked"][i], old[i][0], base_rows[i]
        assert (row["old_norm_record_file"], row["old_norm_record_sha256"]) == (base["resultant_extension_record_file"], base["resultant_extension_record_sha256"])
        assert (row["ordinary_record_file"], row["ordinary_record_sha256"]) == (base["ordinary_record_file"], base["ordinary_record_sha256"])
        assert row["minimal_polynomial_descending"] == saved["minimal_polynomial_descending"]
        true_flags(proof, ("support_to_compact_inherited_index_map_verified", "simple_factor_target_residue_nonzero"))
        assert row["old_feasible_norm_joint_class_index"] == proof["old_feasible_norm_joint_class_index"] == saved["rationally_feasible_joint_class_index"]
        assert [b["norm_joint_class_index"] for b in row["branch"]] == saved["rationally_feasible_joint_class_index"]
        assert len(row["branch"]) == len(proof["branch"])
        union, original_union = set(), set()
        parent_feasible = 0
        for branch, checked in zip(row["branch"], proof["branch"]):
            j = branch["norm_joint_class_index"]
            leaf = saved["joint_class"][j]
            assert checked["norm_joint_class_index"] == j
            assert branch["inherited_projection_identity"] == checked["inherited_projection_identity"] == projection(saved, j)
            assert branch["old_allowed_deletion_index"] == leaf["allowed_deletion_index"]
            assert branch["norm_compatible_class_index_by_high_factor"] == leaf["compatible_class_index_by_factor"]
            true_flags(checked, ("full_projection_source_and_support_case_binding_verified", "complete_class_coverage_verified", "greedy_comparison_order_verified"))
            assert branch["conservative_whole_leaf_fallback"] is checked["conservative_whole_leaf_fallback"] is False
            assert branch["number_field_partition_certified"] is True and branch["simple_high_factor_index"] == 0
            assert len(saved["factor_profile"]) == 1
            factor = saved["factor_profile"][0]["factor"]
            assert row["factor_polynomial_descending"] == factor["polynomial_descending"]
            assert row["factor_degree"] == proof["factor_degree"] == factor["degree"]
            assert branch["zero_deletion_index"] == []
            assert [s["number_field_class_index"] for s in branch["subbranch"]] == list(range(len(branch["permitted_class_block"])))
            assert len(branch["subbranch"]) == len(checked["subbranch"])
            covered = set()
            for k, (block, sub, subproof) in enumerate(zip(branch["permitted_class_block"], branch["subbranch"], checked["subbranch"])):
                members = distinct(block["positive_deletion_index"])
                assert members and not members & covered and block["representative_deletion_index"] in members
                covered.update(members)
                assert sub["number_field_class_index"] == subproof["number_field_class_index"] == k
                assert sub["allowed_deletion_index"] == subproof["allowed_deletion_index"] == [index for index in leaf["allowed_deletion_index"] if index in members]
                status = sub["configuration"]["status"]
                assert status == subproof["status"] and status in ("infeasible", "rationally feasible")
                if status == "rationally feasible":
                    feasible += 1
                    parent_feasible += 1
                    union.update(sub["allowed_deletion_index"])
                    weighted += len(sub["allowed_deletion_index"])
                else:
                    infeasible += 1
                branches += 1
            assert covered == distinct(leaf["allowed_deletion_index"])
            assert checked["old_allowed_type_count"] == len(covered)
            original_union.update(covered)
            old_weighted += len(covered)
            leaves += 1
        assert row["excluded"] == (parent_feasible == 0)
        assert row["retained_union_deletion_index"] == proof["retained_union_deletion_index"] == sorted(union)
        assert row["old_allowed_union_deletion_index"] == saved["deletion_index_after_feasible_joint_class_union"] == sorted(original_union)
        union_count += len(union)
        old_union_count += len(original_union)
    assert leaves == data["completed_old_feasible_norm_leaf_count"] == audit["old_feasible_norm_leaf_count"] == audit["verified_projection_identity_leaf_count"] == 63
    assert branches == data["subbranch_count"] == audit["subbranch_count"] == 202
    assert infeasible == data["farkas_certificate_count"] == audit["farkas_certificate_count"] == 158
    assert feasible == data["rational_witness_count"] == audit["rational_witness_count"] == 44
    assert union_count == data["retained_union_type_count"] == audit["retained_union_type_count"] == 631
    assert weighted == data["retained_leaf_weighted_type_count"] == audit["retained_leaf_weighted_type_count"] == 710
    assert old_union_count == data["old_feasible_norm_union_type_count"] == audit["old_feasible_norm_union_type_count"] == 1070
    assert old_weighted == data["old_feasible_norm_leaf_weighted_type_count"] == audit["old_feasible_norm_leaf_weighted_type_count"] == 1265
    assert len(family["selected"]) == data["completed_parent_count"] == data["selected_parent_count"] == 50
    return {"old_branch_count": leaves, "subbranch_count": branches, "farkas_certificate_count": infeasible,
            "rational_witness_count": feasible, "retained_union_type_count": union_count, "retained_leaf_weighted_type_count": weighted}


def frame_gate(frozen, family, base, base_rows, coefficients, keys):
    data, audit = family["source"], family["audit"]
    source, source_audit = frozen.get(OLD_FIELD + ".json"), frozen.get(OLD_FIELD + "_audit.json")
    assert source["assessment_complete"] is True and source_audit["audit_complete"] is True
    assert family["selected"] == distinct(source["retained_source_id"]) == distinct(base["number_field_retained_source_id"])
    assert len(family["selected"]) == 19
    frozen.bind("upper_spectrum.py", data["phase_one_solver_sha256"])
    prior_rows, prior_checked = rows_by_id(source["candidate"]), rows_by_id(source_audit["candidate"])
    leaves = infeasible = feasible = old_total = new_total = 0
    new_union = {}
    for i in sorted(family["selected"]):
        row, proof, prior, prior_proof = family["rows"][i], family["checked"][i], prior_rows[i], prior_checked[i]
        assert prior["complete"] is True and prior["excluded"] is False and prior_proof["audit_complete"] is True
        ordinary(frozen, base_rows[i], coefficients[i], keys[i])
        for field in ("ordinary_record_file", "ordinary_record_sha256"):
            assert row[field] == prior[field] == base_rows[i][field]
        assert row["factor_polynomial_descending"] == prior["factor_polynomial_descending"] == proof["factor_polynomial_descending"]
        assert row["minimal_polynomial_descending"] == proof["minimal_polynomial_descending"]
        frozen.bind(prior["old_norm_record_file"], prior["old_norm_record_sha256"])
        assert frozen.get(prior["old_norm_record_file"])["candidate"]["minimal_polynomial_descending"] == row["minimal_polynomial_descending"]
        assert proof["complete_feasible_class_coverage_verified"] is True
        expected = []
        assert len(prior["branch"]) == len(prior_proof["branch"])
        for branch, checked in zip(prior["branch"], prior_proof["branch"]):
            assert checked["complete_class_coverage_verified"] is True
            assert len(branch["subbranch"]) == len(checked["subbranch"])
            for sub, subproof in zip(branch["subbranch"], checked["subbranch"]):
                assert sub["number_field_class_index"] == subproof["number_field_class_index"]
                assert sub["allowed_deletion_index"] == subproof["allowed_deletion_index"]
                assert sub["configuration"]["status"] == subproof["status"]
                if subproof["status"] == "rationally feasible":
                    expected.append((branch["old_joint_class_index"], sub["number_field_class_index"], sub["allowed_deletion_index"]))
        actual = [(b["old_joint_class_index"], b["number_field_class_index"], b["allowed_deletion_index"]) for b in row["branch"]]
        assert actual == expected and actual
        assert len(row["branch"]) == len(proof["branch"])
        inherited, retained = set(), set()
        parent_feasible = 0
        for branch, checked in zip(row["branch"], proof["branch"]):
            for field in ("old_joint_class_index", "number_field_class_index", "allowed_deletion_index", "representative_deletion_index"):
                assert branch[field] == checked[field]
            true_flags(checked, ("square_root_source_and_square_identity_verified", "trace_form_and_inverse_verified", "all_frame_outer_products_and_target_verified", "first_three_ordinary_rows_universal_verified"))
            assert set(map(int, branch["beta_ascending"])) == distinct(branch["allowed_deletion_index"])
            assert len(branch["frame_column_by_allowed_index"]) == len(branch["allowed_deletion_index"])
            assert len(branch["frame_target"]) == len(branch["frame_upper_triangle_coordinate"]) == checked["full_frame_row_count"]
            status = branch["configuration"]["status"]
            assert status == checked["configuration"]["status"] and status in ("infeasible", "rationally feasible")
            inherited.update(branch["allowed_deletion_index"])
            if status == "rationally feasible":
                feasible += 1
                parent_feasible += 1
                retained.update(branch["allowed_deletion_index"])
            else:
                infeasible += 1
            leaves += 1
        assert proof["retained_union_deletion_index"] == prior["retained_union_deletion_index"] == sorted(inherited)
        assert row["excluded"] == (parent_feasible == 0)
        new_union[i] = sorted(retained)
        old_total += len(inherited)
        new_total += len(retained)
    assert leaves == audit["field_branch_count"] == 20
    assert infeasible == audit["farkas_certificate_count"] == 17 and feasible == audit["rational_witness_count"] == 3
    assert old_total == audit["allowed_type_union_count"] == 226 and new_total == 35
    assert family["selected"] - family["excluded"] == {69, 256}
    assert len(new_union[69]) == 13 and len(new_union[256]) == 22
    assert data["independent_audit_complete"] is False and audit["audit_complete"] is True
    return {"old_branch_count": leaves, "farkas_certificate_count": infeasible, "rational_witness_count": feasible,
            "inherited_allowed_type_union_count": old_total, "new_retained_union_type_count": new_total,
            "producer_independent_audit_complete_at_write": False, "final_separate_independent_audit_complete": True}, new_union


def run():
    main_raw = {name: (WORK / name).read_bytes() for name in ARTIFACT}
    assert {name: digest(raw) for name, raw in main_raw.items()} == ARTIFACT
    result = json.loads(main_raw[PREFIX + ".json"])
    snapshot = json.loads(main_raw[PREFIX + "_input.json"])
    frozen = Frozen(snapshot)
    assert result["summary_script_sha256"] == ARTIFACT[PREFIX + ".py"]
    assert result["input_snapshot_file"] == PREFIX + "_input.json"
    assert result["input_snapshot_sha256"] == ARTIFACT[PREFIX + "_input.json"]
    assert result["input_sha256"] == snapshot["input_sha256"] and len(frozen.expected) == result["checked_input_file_count"] == 2057
    frozen.bind(SOURCE, SOURCE_SHA)
    frozen.bind(BASE + ".json", BASE_SHA)
    frozen.bind(BASE + "_audit.json", BASE_AUDIT_SHA)
    frozen.bind(BASE + "_input.json", BASE_INPUT_SHA)
    base, base_audit, base_input = (frozen.get(BASE + suffix) for suffix in (".json", "_audit.json", "_input.json"))
    true_flags(base, ("summary_complete", "source_enumeration_complete"))
    true_flags(base_audit, ("audit_complete", "freeze_recommended"))
    assert base["source_sha256"] == base_audit["source_sha256"] == result["source_sha256"] == SOURCE_SHA
    assert result["baseline_summary_file"] == BASE + ".json" and result["baseline_summary_sha256"] == BASE_SHA
    assert result["baseline_audit_file"] == BASE + "_audit.json" and result["baseline_audit_sha256"] == BASE_AUDIT_SHA
    assert base["input_sha256"] == base_input["input_sha256"]
    assert snapshot["embedded_utf8_file"] == base_input["embedded_utf8_file"]
    frozen.bind_map(base_input["input_sha256"])
    previous = dict(base_audit["previous_thirty_file_sha256"])
    assert len(previous) == 30 and len(base_audit["artifact_sha256"]) == 4
    previous.update(base_audit["artifact_sha256"])
    previous.update({BASE + "_audit.json": BASE_AUDIT_SHA, BASE + "_audit.py": base_audit["audit_script_sha256"]})
    assert len(previous) == 36 and result["previous_thirty_six_summary_files_unchanged"] is True
    frozen.bind_map(previous)
    assert not set(previous) & set(snapshot["embedded_utf8_file"])
    source = frozen.get(SOURCE)
    assert source["complete"] is True and len(source["polynomial"]) == source["polynomial_count"] == 1718
    coefficients = {i: r["coefficient"] for i, r in enumerate(source["polynomial"], 1)}
    keys = {i: digest(json.dumps(c, separators=(",", ":")).encode()) for i, c in coefficients.items()}
    assert len(distinct(list(keys.values()))) == 1718
    all_id = set(coefficients)
    base_rows, current = rows_by_id(base["candidate"]), rows_by_id(result["candidate"])
    assert set(base_rows) == set(current) == all_id
    for i in all_id:
        assert base_rows[i]["F_coefficient_descending"] == current[i]["F_coefficient_descending"] == coefficients[i]
        for row in (base_rows[i], current[i]):
            if "spectrum_key" in row:
                assert row["spectrum_key"] == keys[i]
    old_excluded, old_remaining = distinct(base["excluded_source_id"]), distinct(base["remaining_source_id"])
    assert not old_excluded & old_remaining and old_excluded | old_remaining == all_id
    assert len(old_excluded) == base["unconditional_excluded_count"] == base_audit["unconditional_excluded_count"] == result["baseline_excluded_count"] == 1605
    assert len(old_remaining) == base["remaining_count"] == base_audit["remaining_count"] == result["baseline_remaining_count"] == 113
    old_methods = {name: distinct(ids) for name, ids in base["method_source_id"].items()}
    assert set().union(*old_methods.values()) == old_excluded and sum(map(len, old_methods.values())) == 1605
    for i, row in base_rows.items():
        assert row["remain"] == (i in old_remaining)
        assert row["exclusion_method"] == [name for name, ids in old_methods.items() if i in ids]
    evidence = snapshot["final_evidence_sha256"]
    required = {"spectral_" + METHODS[0] + s for s in (".py", ".json", ".md", "_audit.py", "_audit.json", "_time.txt", "_audit_time.txt")}
    required |= {"spectral_" + METHODS[1] + s for s in (".py", ".json", ".md", "_profile.json", "_audit.py", "_audit.json", "_audit.md")}
    required |= {"spectral_" + METHODS[2] + s for s in (".py", ".json", ".md", "_audit.py", "_audit.json", "_theory_audit.md")}
    assert set(evidence) == required and len(evidence) == 20 and evidence == result["fixed_new_evidence_file_sha256"]
    frozen.bind_map(evidence)
    families = {name: load_family(frozen, name) for name in METHODS}
    support, field, frame = (families[name] for name in METHODS)
    assert support["selected"] == field["selected"] and support["selected"] <= old_remaining
    assert not support["selected"] & frame["selected"]
    norm, norm_audit = frozen.get(NORM + ".json"), frozen.get(NORM + "_audit.json")
    true_flags(norm, ("assessment_complete", "fragment_complete"))
    true_flags(norm_audit, ("audit_complete", "audited_assessment_complete"))
    assert norm_audit["artifact_sha256"][NORM + ".json"] == frozen.checked[NORM + ".json"]
    assert support["selected"] == distinct(norm["retained_source_id"]) == distinct(base["resultant_extension_retained_source_id"])
    norm_rows, norm_checked = rows_by_id(norm["candidate"]), rows_by_id(norm_audit["candidate"])
    assert set(norm_rows) == set(norm_checked) == distinct(norm["completed_source_id"]) and len(norm_rows) == 246
    old = {i: norm_parent(frozen, i, base_rows, coefficients, keys, norm_rows, norm_checked, norm_audit) for i in sorted(support["selected"])}
    inherited_excluded = distinct(base["raw_new_evidence_source_id"]["resultant_squareclass_extension"])
    assert inherited_excluded == distinct(norm["excluded_source_id"])
    assert distinct(support["source"]["inherited_extension_excluded_source_id"]) == inherited_excluded
    assert distinct(field["source"]["inherited_norm_excluded_source_id"]) == inherited_excluded
    coverage = {METHODS[0]: support_gate(support, old, base_rows, coefficients), METHODS[1]: field_gate(frozen, field, old, base_rows)}
    coverage[METHODS[2]], frame_unions = frame_gate(frozen, frame, base, base_rows, coefficients, keys)
    for name, family in families.items():
        expected = {"source_file": "spectral_" + name + ".json", "audit_file": "spectral_" + name + "_audit.json",
                    "selected_source_id": sorted(family["selected"]), "completed_source_id": sorted(family["selected"]),
                    "pending_source_id": [], "excluded_source_id": sorted(family["excluded"]),
                    "retained_source_id": sorted(family["selected"] - family["excluded"]),
                    "assessment_complete": True, "independent_audit_complete": True, **coverage[name]}
        assert result["family_coverage"][name] == expected
    raw = {name: families[name]["excluded"] for name in METHODS}
    assert [len(raw[name]) for name in METHODS] == [12, 13, 17]
    raw_union = set().union(*raw.values())
    overlaps = {a + " & " + b: sorted(raw[a] & raw[b]) for k, a in enumerate(METHODS) for b in METHODS[k + 1:]}
    assert overlaps[METHODS[0] + " & " + METHODS[1]] == [432, 463, 589, 924]
    assert overlaps[METHODS[0] + " & " + METHODS[2]] == overlaps[METHODS[1] + " & " + METHODS[2]] == []
    previous_overlap = raw_union & old_excluded
    assert previous_overlap == {82, 447, 510}
    added = raw_union - old_excluded
    excluded = old_excluded | raw_union
    remaining = all_id - excluded
    contributions = {name: raw[name] - old_excluded - set().union(*(raw[earlier] for earlier in METHODS[:k])) for k, name in enumerate(METHODS)}
    assert [len(contributions[name]) for name in METHODS] == [12, 9, 14]
    assert sum(map(len, contributions.values())) == len(set().union(*contributions.values())) == len(added) == 35
    expected_methods = {**old_methods, **contributions}
    assert len(expected_methods) == len(old_methods) + 3
    assert set().union(*expected_methods.values()) == excluded and sum(map(len, expected_methods.values())) == 1640
    assert result["new_method_priority_order"] == snapshot["new_method_priority_order"] == list(METHODS)
    assert result["method_source_id"] == {name: sorted(ids) for name, ids in expected_methods.items()}
    assert result["new_method_source_id"] == {name: sorted(ids) for name, ids in contributions.items()}
    assert result["raw_new_evidence_source_id"] == {name: sorted(ids) for name, ids in raw.items()}
    assert result["exclusion_method_count"] == {name: len(ids) for name, ids in expected_methods.items()}
    assert result["new_evidence_overlap_source_id"] == overlaps
    assert result["new_evidence_raw_exclusion_count"] == sum(map(len, raw.values())) == 42
    assert result["new_evidence_union_count"] == len(raw_union) == 38
    assert result["new_evidence_duplicate_count"] == 42 - len(raw_union) == 4
    assert result["new_evidence_already_excluded_source_id"] == sorted(previous_overlap) and result["new_evidence_already_excluded_count"] == 3
    assert result["new_excluded_source_id"] == sorted(added) and result["new_excluded_count"] == 35
    assert result["excluded_source_id"] == sorted(excluded) and result["unconditional_excluded_count"] == 1640
    assert result["remaining_source_id"] == sorted(remaining) and result["remaining_count"] == len(remaining) == 78
    reports = []
    for i in sorted(all_id):
        prior = base_rows[i]
        expected = dict(prior)
        expected.update(previous_summary_file=BASE + ".json", previous_summary_status=prior["status"],
                        previous_new_parent_exclusion_evidence=prior.get("new_parent_exclusion_evidence", []),
                        exclusion_method=[name for name, ids in expected_methods.items() if i in ids],
                        new_parent_exclusion_evidence=[name for name, ids in raw.items() if i in ids],
                        new_evidence_repeats_baseline_exclusion=i in previous_overlap,
                        status="excluded" if i in excluded else "ordinary-feasible", remain=i in remaining)
        for name, family in families.items():
            complete = i in family["selected"]
            expected[name + "_status"] = "excluded" if i in family["excluded"] else "retained" if complete else "outside-selected-scope"
            expected[name + "_parent_complete"] = complete
            expected[name + "_parent_independently_audited"] = complete
            if complete:
                expected[name + "_source_file"] = "spectral_" + name + ".json"
                if name == METHODS[2]:
                    expected[name + "_new_retained_union_deletion_index"] = frame_unions[i]
        assert current[i] == expected, i
        reports.append({"source_id": i, "spectrum_key": keys[i], "identity_and_status_verified": True,
                        "remain": i in remaining, "new_parent_exclusion_evidence": expected["new_parent_exclusion_evidence"]})
    simple = {i for i, row in base_rows.items() if row["simple_integer_classification"] == "has-simple-integer-root"}
    none = {i for i, row in base_rows.items() if row["simple_integer_classification"] == "no-simple-integer-root"}
    high = distinct(base["profile_high_degree_only_source_id"])
    assert len(simple) == 289 and len(none) == 353 and not simple & none and remaining <= simple | none
    assert result["profile_high_degree_only_source_id"] == sorted(high) and len(high) == 258
    assert result["remaining_simple_integer_count"] == len(remaining & simple) == 59
    assert result["remaining_no_simple_integer_count"] == len(remaining & none) == 19
    assert result["remaining_high_degree_only_count"] == len(remaining & high) == 2
    assert result["remaining_no_simple_integer_with_simple_quadratic_count"] == len((remaining & none) - high) == 17
    for field in ("ordinary_pending_count", "ordinary_completed_count", "ordinary_excluded_count", "ordinary_rationally_feasible_count", "deletion_complete", "admissible_deletion_complete", "simple_integer_classification_domain_count", "simple_integer_spectrum_count", "no_simple_integer_spectrum_count"):
        assert result[field] == base[field]
    assert result["remaining_ordinary_feasible_count"] == 78 and result["ordinary_pending_count"] == 0
    assert result["deletion_complete"] is False and result["admissible_deletion_complete"] is True
    assert result["status_count"] == {"excluded": 1640, "ordinary-feasible": 78}
    true_flags(result, ("summary_complete", "source_enumeration_complete"))
    for field in ("inherited_simple_integer_classification_recomputed", "conditional_geometric_cases_counted_as_new_spectra", "lp_or_old_mathematical_verification_rerun"):
        assert result[field] is False
    assert result["matrix_existence_status"] == "unsolved"
    frozen.finish()
    assert {name: digest((WORK / name).read_bytes()) for name in ARTIFACT} == ARTIFACT
    return {"audit_complete": True, "freeze_recommended": True,
            "scope": "B20 frozen file hashes, 1718 coefficient identities, inherited audit coverage and exact parent-set union",
            "imports_producer_or_old_verifiers": False, "linear_programs_run": False,
            "old_mathematical_certificates_reverified": False, "polynomial_factorization_or_root_classification_run": False,
            "source_sha256": SOURCE_SHA, "source_count": 1718, "artifact_sha256": ARTIFACT,
            "previous_thirty_six_file_sha256": previous, "input_sha256": frozen.checked,
            "checked_input_file_count": len(frozen.checked), "frozen_embedded_file_count": len(frozen.embedded),
            "fixed_new_evidence_file_sha256": evidence, "all_1718_coefficient_keys_and_complete_candidate_rows_verified": True,
            "all_selected_parent_and_branch_identity_coverage_verified": True,
            "all_new_parent_exclusions_have_complete_independent_audit_coverage": True,
            "family_coverage": result["family_coverage"], "baseline_excluded_count": 1605, "baseline_remaining_count": 113,
            "new_evidence_raw_exclusion_count": 42, "new_evidence_union_count": 38,
            "new_evidence_duplicate_count": 4, "new_evidence_already_excluded_count": 3,
            "new_evidence_already_excluded_source_id": sorted(previous_overlap), "new_excluded_count": 35,
            "new_excluded_source_id": sorted(added), "new_method_source_id": {name: sorted(ids) for name, ids in contributions.items()},
            "new_methods_pairwise_disjoint": True, "unconditional_excluded_count": 1640, "remaining_count": 78,
            "remaining_source_id": sorted(remaining), "remaining_simple_integer_count": 59,
            "remaining_no_simple_integer_count": 19, "remaining_high_degree_only_count": 2,
            "remaining_no_simple_integer_with_simple_quadratic_count": 17,
            "frame_audit_union_is_inherited_domain_verified": True, "frame_inherited_allowed_type_union_count": 226,
            "frame_new_retained_union_type_count": 35, "candidate": reports,
            "matrix_existence_status": "unsolved", "cpu_limit_seconds_including_import": CPU_LIMIT}


def timeout(signum, frame):
    raise TimeoutError("Bounded metadata audit exceeded 1.5 CPU seconds")


def main():
    destination = WORK / (PREFIX + "_audit.json")
    assert not destination.exists(), "Refusing to overwrite a frozen audit"
    signal.signal(signal.SIGPROF, timeout)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_LIMIT - time.process_time()))
    result = run()
    result["audit_script_sha256"] = digest(Path(__file__).read_bytes())
    result["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
    assert result["elapsed_cpu_seconds_including_import_before_output"] < CPU_LIMIT
    body = json.dumps(result, indent=2) + "\n"
    destination.write_text(body)
    signal.setitimer(signal.ITIMER_PROF, 0)
    print(json.dumps({"audit_complete": True, "freeze_recommended": True,
                      "audit_script_sha256": result["audit_script_sha256"], "audit_json_sha256": digest(body.encode()),
                      "checked_input_file_count": result["checked_input_file_count"], "new_excluded_count": 35,
                      "unconditional_excluded_count": 1640, "remaining_count": 78,
                      "elapsed_cpu_seconds_including_import": time.process_time()}))


if __name__ == "__main__":
    main()
