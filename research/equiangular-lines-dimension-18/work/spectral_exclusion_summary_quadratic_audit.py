"""Independent B22 frozen-hash, branch-coverage and exact parent-union audit.

Only standard-library metadata checks are performed. No producer, helper,
previous auditor, linear program or mathematical certificate is executed.
"""

import time
import hashlib
import json
from collections import Counter
from itertools import product
from pathlib import Path
import signal


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_quadratic"
BASE = "spectral_exclusion_summary_frame_extension"
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
BASE_SHA = "76e9e1079373d5d6e14219e0bcc02f9767920d3ceb5fedefa0ce09f64f137c12"
BASE_INPUT_SHA = "5a25041309ee1647606883758d3b12a01f19c85f36bdbf00bd87292094aa4721"
BASE_AUDIT_SHA = "5bee537c724d645036be2c9064010d54752a01be45b6222ba2a17217e653c60b"
ARTIFACT = {
    PREFIX + ".py": "cec5c12b02af19442e3f154b3697d2f3021db6b84a78fcba48ee64081a286c6e",
    PREFIX + ".json": "5f65bb6830f745428aeb7c10f32fc86efbff472b805c7a91a784b5e524c9cb52",
    PREFIX + "_input.json": "78bfbce1a3f84db585de979452d9a304195098f92fbac35fd5d4c5d8a7cb8507",
    PREFIX + ".md": "3b85366e2d087deddd7b7247f7ce0708e4e661c69143910014d3bca5eb3b9ed1",
}
QUAD = "spectral_quadratic_field"
BLOCK = "spectral_number_field_frame_block_preflight"
ROW = "spectral_number_field_frame_row"
METHOD = ["quadratic_field_norm_frame", "number_field_projector_zero"]
IDENTITY = ["inherited_branch_index", "support_case_index", "family", "source_file",
            "source_sha256", "projection_joint_class_index"]
CPU_LIMIT = 1.5


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(values):
    answer = set(values)
    assert len(answer) == len(values), "Duplicate identity"
    return answer


def indexed(rows):
    answer = {row["source_id"]: row for row in rows}
    assert len(answer) == len(rows)
    assert all(type(i) is int and 1 <= i <= 1718 for i in answer)
    return answer


def flags(row, fields):
    assert all(row[name] is True for name in fields), fields


class Inputs:
    def __init__(self, snapshot):
        self.expected = snapshot["input_sha256"]
        self.raw, self.document, self.checked = {}, {}, {}
        embedded = snapshot["embedded_utf8_file"]
        assert unique(snapshot["external_file"]) == set(self.expected) - set(embedded)
        for name, item in embedded.items():
            self.raw[name] = item["content"].encode("utf-8")
            assert sha(self.raw[name]) == item["sha256"] == self.expected[name]

    def read(self, name):
        assert name in self.expected and not Path(name).is_absolute() and ".." not in Path(name).parts
        if name not in self.raw:
            self.raw[name] = (WORK / name).read_bytes()
        if name not in self.checked:
            self.checked[name] = sha(self.raw[name])
            assert self.checked[name] == self.expected[name], name
        return self.raw[name]

    def get(self, name):
        if name not in self.document:
            self.document[name] = json.loads(self.read(name))
        return self.document[name]

    def bind(self, name, digest):
        assert self.expected[name] == digest, name
        self.read(name)

    def bind_map(self, mapping):
        assert all(self.expected[name] == digest for name, digest in mapping.items())

    def finish(self):
        for name, expected in self.expected.items():
            if name not in self.checked:
                body = self.raw[name] if name in self.raw else (WORK / name).read_bytes()
                self.checked[name] = sha(body)
                assert self.checked[name] == expected, name
        assert self.checked == self.expected


def ordinary(inputs, baseline, i, record, coefficients, keys):
    for name in ("ordinary_record_file", "ordinary_record_sha256"):
        assert record[name] == baseline[i][name]
    filename = record["ordinary_record_file"]
    assert Path(filename).stem == keys[i]
    inputs.bind(filename, record["ordinary_record_sha256"])
    saved = inputs.get(filename)
    assert saved["complete"] is True and saved["F_coefficient"] == coefficients[i]
    assert saved["configuration"]["status"] == "rationally feasible"
    assert saved["deck_size"] == len(saved["deck"])
    return saved


def quadratic(inputs, baseline, before, coefficients, keys):
    profile, frame, audit = [inputs.get(QUAD + suffix) for suffix in ("_profile.json", "_frame.json", "_audit.json")]
    factor = inputs.get("spectral_resultant_squareclass_profile.json")
    support = inputs.get("spectral_projection_support.json")
    assert factor["factor_profile_complete"] is True and support["complete"] is True
    for name in ("spectral_resultant_squareclass_profile_audit.json", "spectral_projection_support_audit.json"):
        assert inputs.get(name)["audit_complete"] is True
    factors, supports = indexed(factor["candidate"]), indexed(support["candidate"])
    selected = {i for i in before if factors[i]["has_simple_quadratic_factor"] and not factors[i]["has_simple_integer_root"]}
    assert selected == {12, 13, 16, 19, 25, 27, 259, 334, 891, 968, 1105, 1190}
    flags(audit, ("audit_complete", "profile_audit_complete", "frame_audit_complete",
                  "complete_frozen_incoming_scope_verified", "all_selected_parents_audited",
                  "full_ordinary_rows_and_signed_norm_rows_checked", "full_two_by_two_frame_reconstruction_checked"))
    assert audit["mode"] == "profile_and_frame" and audit["audit"] == "pass" and audit["failure"] is None
    assert audit["active_source_id"] is audit["active_support_case_index"] is None
    assert audit["profile_file"] == QUAD + "_profile.json" and audit["frame_file"] == QUAD + "_frame.json"
    assert audit["artifact_sha256"] == {QUAD + "_profile.json": audit["profile_sha256"], QUAD + "_frame.json": audit["source_sha256"]}
    inputs.bind_map(audit["artifact_sha256"])
    inputs.bind(QUAD + "_audit.py", audit["auditor_sha256"])
    for label, data in (("profile", profile), ("frame", frame)):
        assert data["assessment_complete"] is True and data["independent_audit_complete"] is False
        assert data["active_source_id"] is data["failure"] is None
        assert data["selected_source_id"] == data["completed_source_id"] == sorted(selected)
        assert data["pending_source_id"] == [] and data["completed_parent_count"] == 12
        assert data["uses_parent_union_as_feasibility_domain"] is data["combines_alternative_branches"] is False
        inputs.bind(QUAD + "_" + label + ".py", data["producer_sha256"])
        inputs.bind_map(data["input_sha256"])
        assert audit["verified_" + label + "_input_sha256"] == data["input_sha256"]
    inputs.bind(QUAD + ".py", profile["helper_sha256"])
    assert profile["parent_exclusions_decided"] is profile["linear_programs_run"] is False
    assert frame["active_leaf_identity"] is None and frame["full_certificate_verification_includes_omitted_rows"] is True
    assert audit["selected_source_id"] == audit["completed_source_id"] == sorted(selected) and audit["pending_source_id"] == []
    saved, screened, checked = [indexed(d["candidate"]) for d in (profile, frame, audit)]
    assert set(saved) == set(screened) == set(checked) == selected
    excluded, retained = unique(frame["excluded_source_id"]), unique(frame["retained_source_id"])
    assert excluded == {27, 259, 1190} and not excluded & retained and excluded | retained == selected
    total, identities = Counter(), []
    for i in sorted(selected):
        p, f, a, meta, prior = saved[i], screened[i], checked[i], factors[i], supports[i]
        assert p["complete"] is f["complete"] is prior["complete"] is True
        assert prior["parent_excluded"] is prior["ordinary_support_excluded"] is False
        assert a["profile_audit"] == a["frame_audit"] == "pass"
        deck = ordinary(inputs, baseline, i, p, coefficients, keys)
        for row in (f, meta, prior):
            for name in ("ordinary_record_file", "ordinary_record_sha256"):
                assert row[name] == p[name]
        assert p["ordinary_deck_size"] == meta["deletion_deck_size"] == deck["deck_size"]
        assert p["minimal_polynomial_descending"] == f["minimal_polynomial_descending"] == meta["minimal_polynomial_descending"]
        assert p["rebuilt_full_target_descending"] == f["rebuilt_full_ordinary_target_descending"]
        assert p["first_three_ordinary_rows_universal_verified"] is f["first_three_ordinary_rows_universal_verified"] is True
        simple_factors = [(j, row) for j, row in enumerate(meta["factor"]) if row["degree"] == 2 and row["multiplicity"] == 1]
        assert len(simple_factors) == len(p["quadratic_factor"]) == a["quadratic_factor_count"]
        assert f["quadratic_factor"] == p["quadratic_factor"]
        for (j, expected), actual in zip(simple_factors, p["quadratic_factor"]):
            assert actual["factor_index_in_metadata"] == j and actual["simple"] is True
            assert all(actual[name] == value for name, value in expected.items())
        total["quadratic_factor_count"] += len(simple_factors)
        assert prior["case"][0]["family"] == "ordinary"
        assert prior["case"][0]["allowed_deletion_index"] == list(range(deck["deck_size"]))
        assert len(prior["case"]) == prior["projection_branch_count"] + 1
        live, rejected = [], []
        for case_index, case in enumerate(prior["case"][1:], 1):
            assert case["family"] == "rank_two"
            label = {"support_case_index": case_index, "family": "rank_two", "source_file": case["source_file"],
                     "projection_joint_class_index": case["joint_class_index"]}
            if case["excluded"]:
                rejected.append(label)
            else:
                live.append((label, case))
        assert p["support_rejected_branch"] == a["inherited_support_rejected_branch"] == rejected
        assert a["support_rejected_branch_count"] == len(rejected)
        assert len(live) == len(p["branch"]) == len(f["branch"]) == len(a["verified_inherited_branch"]) == a["inherited_branch_count"]
        total["support_rejected_branch_count"] += len(rejected)
        input_union, output_union, checked_leaves = set(), set(), []
        feasible_parent = 0
        for bidx, ((support_label, case), branch, fb, ab) in enumerate(zip(live, p["branch"], f["branch"], a["verified_inherited_branch"])):
            identity = {name: branch[name] for name in IDENTITY}
            assert identity["inherited_branch_index"] == bidx
            assert all(identity[name] == value for name, value in support_label.items())
            assert fb["inherited_projection_identity"] == ab["inherited_projection_identity"] == identity
            inputs.bind(identity["source_file"], identity["source_sha256"])
            assert support["input_sha256"][identity["source_file"]] == identity["source_sha256"]
            wrapper = inputs.get(identity["source_file"])
            assert wrapper["complete"] is True and wrapper["source_id"] == i
            old = wrapper["candidate"]
            assert old["complete"] is True and old["excluded"] is False and old["source_id"] == i
            for name in ("ordinary_record_file", "ordinary_record_sha256", "minimal_polynomial_descending"):
                assert old[name] == p[name]
            joint = old["joint_class"][identity["projection_joint_class_index"]]
            allowed = unique(branch["allowed_deletion_index"])
            assert allowed and allowed <= set(range(deck["deck_size"]))
            assert sorted(allowed) == branch["allowed_deletion_index"] == case["allowed_deletion_index"] == joint["allowed_deletion_index"]
            assert fb["before_field_allowed_deletion_index"] == ab["before_field_allowed_deletion_index"] == sorted(allowed)
            assert branch["inherited_configuration"] == joint["configuration"] and joint["configuration"]["status"] == "rationally feasible"
            assert branch["old_area_class_by_quadratic_factor"] == joint["squarefree_class_by_quadratic_factor"]
            parts = branch["factor_partition"]
            assert len(parts) == len(simple_factors)
            for pos, (part, q) in enumerate(zip(parts, p["quadratic_factor"])):
                assert part["factor_position"] == pos and part["factor_polynomial_descending"] == q["polynomial_descending"]
                projection_index = part["old_rank_two_projection_index"]
                assert old["rank_two_projection"][projection_index]["quadratic_descending"] == q["polynomial_descending"]
                assert part["old_area_squarefree_class"] == branch["old_area_class_by_quadratic_factor"][projection_index]
                zero, positive = unique(part["zero_deletion_index"]), unique(part["positive_deletion_index"])
                assert not zero & positive and zero | positive == allowed
                seen = set()
                for j, group in enumerate(part["class"]):
                    nonzero = unique(group["positive_deletion_index"])
                    assert nonzero and not seen & nonzero and nonzero <= positive
                    assert group["class_index"] == j and group["representative_deletion_index"] in nonzero
                    assert group["allowed_deletion_index"] == sorted(zero | nonzero)
                    assert set(map(int, group["beta_ascending"])) == zero | nonzero
                    seen |= nonzero
                assert seen == positive
                total["field_class_count"] += len(part["class"])
                total["zero_factor_type_count"] += len(zero)
                total["factor_and_branch_weighted_type_count"] += len(allowed)
                total["square_comparison_count"] += len(part["comparison"])
                total["positive_square_certificate_count"] += sum(c["is_square_in_field"] is True for c in part["comparison"])
                total["negative_square_certificate_count"] += sum(c["is_square_in_field"] is False for c in part["comparison"])
            enumerated, omitted = [], []
            for signature in product(*(range(len(part["class"])) for part in parts)):
                domain = set(allowed)
                for part, choice in zip(parts, signature):
                    domain &= set(part["class"][choice]["allowed_deletion_index"])
                missing = [j for j, part in enumerate(parts) if not domain & set(part["positive_deletion_index"])]
                label = {"field_class_index_by_factor": list(signature), "allowed_deletion_index": sorted(domain)}
                if missing:
                    label.update(all_zero_factor_position=missing,
                                 reason="The full ordinary target reduces to nonzero m-prime modulo each selected simple factor")
                    omitted.append(label)
                else:
                    enumerated.append(label)
            assert enumerated == branch["joint_class"] and omitted == branch["omitted_joint_class"]
            assert fb["omitted_all_zero_joint_class"] == ab["omitted_all_zero_joint_class"] == omitted
            assert len(enumerated) == len(fb["leaf"]) == ab["verified_joint_leaf_count"]
            feasible_branch = 0
            for j, (label, leaf) in enumerate(zip(enumerated, fb["leaf"])):
                assert leaf["joint_leaf_index"] == j and all(leaf[name] == value for name, value in label.items())
                assert len(leaf["factor_frame"]) == len(parts)
                domain = label["allowed_deletion_index"]
                for pos, ff in enumerate(leaf["factor_frame"]):
                    choice = label["field_class_index_by_factor"][pos]
                    group = parts[pos]["class"][choice]
                    assert ff["factor_position"] == pos and ff["field_class_index"] == choice
                    assert ff["factor_index_in_metadata"] == p["quadratic_factor"][pos]["factor_index_in_metadata"]
                    assert ff["factor_polynomial_descending"] == p["quadratic_factor"][pos]["polynomial_descending"]
                    assert ff["representative_deletion_index"] == group["representative_deletion_index"]
                    assert ff["beta_ascending"] == {str(k): group["beta_ascending"][str(k)] for k in domain}
                height = len(p["minimal_polynomial_descending"]) - 1 + len(parts)
                assert len(leaf["full_target"]) == height and len(leaf["full_column_by_allowed_index"]) == len(domain)
                assert all(len(column) == height for column in leaf["full_column_by_allowed_index"])
                status = leaf["configuration"]["status"]
                assert status in ("infeasible", "rationally feasible")
                checked_leaves.append({"inherited_projection_identity": identity, "joint_leaf_index": j,
                                       **label, "configuration_status": status})
                identities.append({"source_id": i, **identity, "joint_leaf_index": j, **label, "status": status})
                total["joint_leaf_count"] += 1
                total["allowed_column_count"] += len(domain)
                total["norm_frame_row_count"] += len(parts)
                if status == "rationally feasible":
                    feasible_branch += 1
                    output_union.update(domain)
                    total["retained_leaf_weighted_type_count"] += len(domain)
                    total["rational_witness_count"] += 1
                else:
                    total["farkas_certificate_count"] += 1
            assert fb["excluded"] == ab["excluded"] == (feasible_branch == 0)
            feasible_parent += feasible_branch
            input_union |= allowed
            total["inherited_branch_count"] += 1
            total["inherited_branch_weighted_type_count"] += len(allowed)
            total["omitted_all_zero_joint_leaf_count"] += len(omitted)
        assert a["verified_leaf_identity"] == checked_leaves
        assert a["verified_joint_leaf_count"] == a["joint_leaf_count_before_lp"] == len(checked_leaves)
        assert p["inherited_union_deletion_index"] == f["inherited_union_deletion_index"] == sorted(input_union)
        assert f["retained_union_deletion_index"] == a["retained_union_deletion_index"] == sorted(output_union)
        assert f["excluded"] == a["excluded"] == (feasible_parent == 0) == (i in excluded)
        total["inherited_union_type_count"] += len(input_union)
        total["retained_union_type_count"] += len(output_union)
    expected = {"quadratic_factor_count": 13, "support_rejected_branch_count": 2, "field_class_count": 26,
                "zero_factor_type_count": 3, "factor_and_branch_weighted_type_count": 127, "square_comparison_count": 123,
                "positive_square_certificate_count": 98, "negative_square_certificate_count": 25, "joint_leaf_count": 25,
                "allowed_column_count": 122, "norm_frame_row_count": 29, "inherited_branch_count": 12,
                "inherited_branch_weighted_type_count": 113, "inherited_union_type_count": 113,
                "omitted_all_zero_joint_leaf_count": 0, "retained_union_type_count": 77,
                "retained_leaf_weighted_type_count": 77, "rational_witness_count": 9, "farkas_certificate_count": 16}
    assert dict(total) == expected
    profile_alias = {"quadratic_factor_count": "completed_quadratic_factor_count", "joint_leaf_count": "joint_leaf_count_before_lp",
                     "allowed_column_count": "joint_leaf_weighted_type_count_before_lp"}
    for local in ("inherited_branch_count", "inherited_union_type_count", "inherited_branch_weighted_type_count",
                  "factor_and_branch_weighted_type_count", "field_class_count", "omitted_all_zero_joint_leaf_count",
                  "square_comparison_count", "positive_square_certificate_count", "negative_square_certificate_count", "zero_factor_type_count"):
        profile_alias[local] = local
    for local, stored in profile_alias.items():
        assert total[local] == profile[stored]
    frame_alias = {"joint_leaf_count": "completed_joint_leaf_count", "allowed_column_count": "completed_allowed_column_count",
                   "norm_frame_row_count": "completed_norm_frame_row_count"}
    for local in ("retained_union_type_count", "retained_leaf_weighted_type_count", "rational_witness_count", "farkas_certificate_count"):
        frame_alias[local] = local
    for local, stored in frame_alias.items():
        assert total[local] == frame[stored] == audit[stored]
    assert audit["profile_statistic"] == {name: profile[name] for name in audit["profile_statistic"]}
    assert audit["completed_parent_count"] == 12 and audit["excluded_source_id"] == sorted(excluded) and audit["retained_source_id"] == sorted(retained)
    assert audit["fractional_rational_witness_count"] == 3 and audit["rational_witness_full_two_by_two_frame_identity_count"] == 9
    return {"source_file": QUAD + "_frame.json", "audit_file": QUAD + "_audit.json",
            "selected_source_id": sorted(selected), "completed_source_id": sorted(selected), "pending_source_id": [],
            "excluded_source_id": sorted(excluded), "retained_source_id": sorted(retained),
            "assessment_complete": True, "independent_audit_complete": True,
            "producer_independent_audit_complete_at_write": False, "verified_leaf_identity": identities,
            "parent_count": 12, **dict(total)}, screened


def projector(inputs, baseline, before, coefficients, keys):
    row, old_audit = [inputs.get(ROW + suffix) for suffix in (".json", "_audit.json")]
    block, audit = [inputs.get(BLOCK + suffix) for suffix in (".json", "_numeric_audit.json")]
    previous, previous_audit = [inputs.get("spectral_number_field_projection_frame" + suffix) for suffix in (".json", "_audit.json")]
    assert 69 in before and previous["assessment_complete"] is previous_audit["audit_complete"] is True
    prior, prior_audit = indexed(previous["candidate"])[69], indexed(previous_audit["candidate"])[69]
    assert prior["complete"] is prior_audit["audit_complete"] is True and prior["excluded"] is False
    ordinary(inputs, baseline, 69, prior, coefficients, keys)
    assert row["assessment_complete"] is old_audit["audit_complete"] is True
    assert row["independent_audit_complete"] is row["source_excluded"] is old_audit["row_condition_excludes_source69"] is False
    assert row["source_id"] == old_audit["source_id"] == 69 and row["retained_old_joint_class_index"] == [0]
    inputs.bind(ROW + ".py", row["producer_sha256"])
    inputs.bind(ROW + "_audit.py", old_audit["auditor_sha256"])
    inputs.bind_map(row["input_sha256"])
    inputs.bind_map(old_audit["verified_input_sha256"])
    assert len(prior["branch"]) == len(prior_audit["branch"]) == len(row["branch"]) == len(old_audit["branch"]) == 2
    identities = []
    for j, (p, pa, r, a) in enumerate(zip(prior["branch"], prior_audit["branch"], row["branch"], old_audit["branch"])):
        label = {"old_joint_class_index": j, "number_field_class_index": 0,
                 "allowed_deletion_index": [0, 15, 49, 63, 95, 101, 245] if j == 0 else [1, 7, 48, 69, 121, 246]}
        assert all(all(obj[name] == value for name, value in label.items()) for obj in (p, pa, r, a))
        assert p["configuration"]["status"] == pa["configuration"]["status"] == "rationally feasible"
        flags(r, ("all_ordinary_and_frame_equations_verified",))
        flags(a, ("trace_inverse_and_all_frame_entries_rebuilt", "all_ordinary_and_frame_rows_verified",
                  "producer_count_rref_and_all_row_pattern_lists_verified"))
        assert r["count_affine_dimension"] == a["count_system"]["affine_solution_dimension"] == 0
        assert r["unique_count_in_allowed_order"] == a["unique_count_in_allowed_order"]
        assert r["excluded"] == a["row_condition_excludes_branch"] == (j == 1)
        identities.append({**label, "old_row_excluded": j == 1, "new_projector_zero_excluded": j == 0,
                           "unique_count_in_allowed_order": r["unique_count_in_allowed_order"]})
    flags(block, ("preflight_complete", "source69_remaining_branch_contradiction_verified",
                  "source69_whole_parent_contradiction", "old_other_branch_exclusion_verified_from_frozen_audit"))
    assert block["failure"] is None and block["independent_numeric_audit_complete"] is block["canonical_exclusion_updated"] is False
    assert block["source_id"] == audit["source_id"] == 69
    assert block["old_joint_class_index"] == block["number_field_class_index"] == audit["old_joint_class_index"] == audit["number_field_class_index"] == 0
    inputs.bind(BLOCK + ".py", block["producer_sha256"])
    inputs.bind_map(block["input_sha256"])
    inputs.bind(BLOCK + "_numeric_audit.py", audit["auditor_sha256"])
    inputs.bind(BLOCK + ".json", audit["expected_output_sha256"])
    assert audit["expected_producer_sha256"] == block["producer_sha256"]
    inputs.bind_map(audit["verified_input_sha256"])
    assert all(audit["verified_input_sha256"][name] == digest for name, digest in block["input_sha256"].items())
    flags(audit, ("audit_complete", "independent_arithmetic_pass", "normalized_beta_and_target_rebound_to_original_field_vectors",
                  "all_exact_matrices_and_projector_diagonals_verified", "all_21_pair_tests_verified",
                  "all_47_incumbent_patterns_and_three_projector_compressions_verified", "branch0_zero_off_diagonal_contradiction_verified",
                  "inherited_branch1_short_contradiction_reverified", "all_source69_branches_covered", "source69_excluded"))
    assert audit["failure"] is None
    rebuilt = audit["reconstruction"]
    for name in ("allowed_deletion_index", "unique_count_in_allowed_order"):
        assert rebuilt[name] == identities[0][name]
    assert identities[0]["unique_count_in_allowed_order"] == [30, 16, 5, 0, 2, 5, 1]
    counts = dict(zip(identities[0]["allowed_deletion_index"], identities[0]["unique_count_in_allowed_order"]))
    present = [i for i, count in counts.items() if count > 0]
    assert block["present_deletion_index"] == rebuilt["present_deletion_index"] == present == [0, 15, 49, 95, 101, 245]
    assert block["count_in_present_order"] == [counts[i] for i in present] == [30, 16, 5, 2, 5, 1]
    assert rebuilt["absent_deletion_index"] == [63]
    certificate = {"type_pair": [49, 15], "positive_occurrence_count": [5, 16], "E11_diagonal_at_first_type": "0",
                   "E13_diagonal_at_second_type": "0", "weighted_cubic_cross_entry": "0", "forced_seidel_cross_entry": "0",
                   "permitted_seidel_cross_entry": [-1, 1]}
    assert block["zero_cross_certificate"] == certificate
    assert certificate["positive_occurrence_count"] == [counts[i] for i in certificate["type_pair"]]
    assert rebuilt["contradictory_pair"] == {"left_deletion_index": 49, "right_deletion_index": 15,
        "left_occurrence_count": 5, "right_occurrence_count": 16, "distinct_coordinate_pair_count": 80,
        "left_E11_diagonal": "0", "right_E13_diagonal": "0", "D_cross_entry": "0",
        "forced_Seidel_off_diagonal_entry": "0", "allowed_Seidel_off_diagonal_entry": [-1, 1]}
    assert rebuilt["independent_branch1_short_certificate"] in old_audit["branch"][1]["independent_short_impossibility_certificate"]
    return {"source_file": BLOCK + ".json", "audit_file": BLOCK + "_numeric_audit.json",
            "selected_source_id": [69], "completed_source_id": [69], "pending_source_id": [],
            "excluded_source_id": [69], "retained_source_id": [], "assessment_complete": True,
            "independent_audit_complete": True, "producer_independent_audit_complete_at_write": False,
            "verified_leaf_identity": identities, "parent_count": 1, "incoming_field_leaf_count": 2,
            "old_row_excluded_leaf_count": 1, "new_projector_zero_excluded_leaf_count": 1,
            "present_type_count": 6, "zero_cross_certificate": certificate, "whole_parent_excluded": True}, {69: {"retained_union_deletion_index": []}}


def run():
    artifacts = {name: (WORK / name).read_bytes() for name in ARTIFACT}
    assert {name: sha(body) for name, body in artifacts.items()} == ARTIFACT
    result, snapshot = [json.loads(artifacts[PREFIX + suffix]) for suffix in (".json", "_input.json")]
    inputs = Inputs(snapshot)
    assert result["summary_script_sha256"] == ARTIFACT[PREFIX + ".py"]
    assert result["input_snapshot_file"] == PREFIX + "_input.json" and result["input_snapshot_sha256"] == ARTIFACT[PREFIX + "_input.json"]
    assert result["input_sha256"] == inputs.expected and len(inputs.expected) == result["checked_input_file_count"] == 2113
    assert snapshot["baseline_audit_sha256"] == result["baseline_audit_sha256"] == BASE_AUDIT_SHA
    assert snapshot["frozen_batch"] == result["frozen_batch"] == "B22"
    for name, digest in ((SOURCE, SOURCE_SHA), (BASE + ".json", BASE_SHA), (BASE + "_input.json", BASE_INPUT_SHA), (BASE + "_audit.json", BASE_AUDIT_SHA)):
        inputs.bind(name, digest)
    base, base_input, base_audit = [inputs.get(BASE + suffix) for suffix in (".json", "_input.json", "_audit.json")]
    flags(base, ("summary_complete", "source_enumeration_complete"))
    flags(base_audit, ("audit_complete", "freeze_recommended"))
    assert base["source_sha256"] == base_audit["source_sha256"] == result["source_sha256"] == SOURCE_SHA
    assert result["source_file"] == SOURCE and result["source_count"] == 1718
    assert result["baseline_summary_file"] == BASE + ".json" and result["baseline_summary_sha256"] == BASE_SHA
    assert result["baseline_audit_file"] == BASE + "_audit.json"
    assert base["input_sha256"] == base_input["input_sha256"] and len(base_input["input_sha256"]) == base["checked_input_file_count"] == 2074
    assert snapshot["embedded_utf8_file"] == base_input["embedded_utf8_file"] and len(snapshot["embedded_utf8_file"]) == 2
    inputs.bind_map(base_input["input_sha256"])
    previous = dict(base_audit["previous_forty_two_file_sha256"])
    assert len(previous) == 42 and len(base_audit["artifact_sha256"]) == 4
    previous.update(base_audit["artifact_sha256"])
    previous.update({BASE + "_audit.json": BASE_AUDIT_SHA, BASE + "_audit.py": base_audit["audit_script_sha256"]})
    assert len(previous) == 48 and not set(previous) & set(snapshot["embedded_utf8_file"])
    inputs.bind_map(previous)
    assert result["previous_forty_eight_summary_files_unchanged"] is True
    evidence = snapshot["final_evidence_sha256"]
    required = {QUAD + suffix for suffix in (".py", ".md", "_theory_audit.md", "_profile.py", "_profile.json",
        "_profile_run.log", "_profile_time.txt", "_frame.py", "_frame.json", "_frame_run.log", "_frame_time.txt",
        "_audit.py", "_audit.json", "_audit.md", "_audit_run.log", "_audit_time.txt")}
    required |= {BLOCK + suffix for suffix in (".py", ".json", ".md", "_audit.md", "_numeric_audit.py", "_numeric_audit.json")}
    assert set(evidence) == required and len(evidence) == 22 and result["fixed_new_evidence_file_sha256"] == evidence
    inputs.bind_map(evidence)
    dependency_names = {ROW + suffix for suffix in (".py", ".json", ".md", "_audit.py", "_audit.json", "_theory_audit.md", "_time.txt")}
    dependency_names |= {"spectral_number_field_frame_symmetry" + suffix for suffix in (".py", ".json", "_audit.py", "_audit.json")}
    assert set(inputs.expected) == set(base_input["input_sha256"]) | set(previous) | set(evidence) | dependency_names
    source = inputs.get(SOURCE)
    assert source["complete"] is True and source["polynomial_count"] == len(source["polynomial"]) == 1718
    coefficients = {i: row["coefficient"] for i, row in enumerate(source["polynomial"], 1)}
    keys = {i: sha(json.dumps(c, separators=(",", ":")).encode()) for i, c in coefficients.items()}
    assert len(unique(list(keys.values()))) == 1718
    all_id = set(coefficients)
    baseline, current = indexed(base["candidate"]), indexed(result["candidate"])
    assert set(baseline) == set(current) == all_id
    for i in all_id:
        assert baseline[i]["F_coefficient_descending"] == current[i]["F_coefficient_descending"] == coefficients[i]
        for row in (baseline[i], current[i]):
            if "spectrum_key" in row:
                assert row["spectrum_key"] == keys[i]
    old_excluded, before = unique(base["excluded_source_id"]), unique(base["remaining_source_id"])
    assert not old_excluded & before and old_excluded | before == all_id
    assert len(old_excluded) == base["unconditional_excluded_count"] == base_audit["unconditional_excluded_count"] == result["baseline_excluded_count"] == 1664
    assert len(before) == base["remaining_count"] == base_audit["remaining_count"] == result["baseline_remaining_count"] == 54
    methods = {name: unique(ids) for name, ids in base["method_source_id"].items()}
    assert set().union(*methods.values()) == old_excluded and sum(map(len, methods.values())) == 1664
    for i, row in baseline.items():
        assert row["remain"] == (i in before)
        assert row["exclusion_method"] == [name for name, ids in methods.items() if i in ids]
    q, qr = quadratic(inputs, baseline, before, coefficients, keys)
    p, pr = projector(inputs, baseline, before, coefficients, keys)
    family, metadata = dict(zip(METHOD, (q, p))), dict(zip(METHOD, (qr, pr)))
    assert result["family_coverage"] == family
    raw = {name: unique(f["excluded_source_id"]) for name, f in family.items()}
    selected = {name: unique(f["selected_source_id"]) for name, f in family.items()}
    additions = set().union(*raw.values())
    selected_union = set().union(*selected.values())
    assert additions == {27, 69, 259, 1190} and additions <= before and len(additions) == sum(map(len, raw.values())) == 4
    assert selected_union <= before and len(selected_union) == sum(map(len, selected.values())) == 13
    assert not set(METHOD) & set(methods)
    methods.update(raw)
    excluded, remaining = old_excluded | additions, before - additions
    assert set().union(*methods.values()) == excluded and sum(map(len, methods.values())) == 1668
    assert result["method_source_id"] == {name: sorted(ids) for name, ids in methods.items()}
    assert result["exclusion_method_count"] == {name: len(ids) for name, ids in methods.items()}
    assert result["new_method_priority_order"] == snapshot["new_method_priority_order"] == METHOD
    assert result["raw_new_evidence_source_id"] == result["new_method_source_id"] == {name: sorted(ids) for name, ids in raw.items()}
    assert result["new_excluded_source_id"] == sorted(additions)
    assert result["new_excluded_count"] == result["new_evidence_raw_exclusion_count"] == result["new_evidence_union_count"] == 4
    assert result["new_evidence_duplicate_count"] == 0 and result["new_evidence_overlap_source_id"] == {}
    for name in ("new_evidence_already_excluded", "selected_evidence_already_excluded"):
        assert result[name + "_source_id"] == [] and result[name + "_count"] == 0
    assert result["excluded_source_id"] == sorted(excluded) and result["unconditional_excluded_count"] == len(excluded) == 1668
    assert result["remaining_source_id"] == sorted(remaining) and result["remaining_count"] == len(remaining) == 50
    reports = []
    for i in sorted(all_id):
        prior = baseline[i]
        expected = dict(prior)
        expected.update(previous_summary_file=BASE + ".json", previous_summary_status=prior["status"],
                        previous_new_parent_exclusion_evidence=prior.get("new_parent_exclusion_evidence", []),
                        exclusion_method=[name for name, ids in methods.items() if i in ids],
                        new_parent_exclusion_evidence=[name for name in METHOD if i in raw[name]],
                        new_evidence_repeats_baseline_exclusion=False,
                        status="excluded" if i in excluded else "ordinary-feasible", remain=i in remaining)
        for name, f in family.items():
            expected[name + "_status"] = "excluded" if i in raw[name] else "retained" if i in selected[name] else "outside-selected-scope"
            expected[name + "_parent_complete"] = expected[name + "_parent_independently_audited"] = i in selected[name]
            if i in selected[name]:
                expected[name + "_source_file"] = f["source_file"]
                expected[name + "_retained_union_deletion_index"] = metadata[name][i]["retained_union_deletion_index"]
        assert current[i] == expected, i
        reports.append({"source_id": i, "spectrum_key": keys[i], "identity_and_status_verified": True,
                        "remain": i in remaining, "new_parent_exclusion_evidence": expected["new_parent_exclusion_evidence"]})
    simple = {i for i, row in baseline.items() if row["simple_integer_classification"] == "has-simple-integer-root"}
    none = {i for i, row in baseline.items() if row["simple_integer_classification"] == "no-simple-integer-root"}
    high = unique(base["profile_high_degree_only_source_id"])
    assert len(simple) == 289 and len(none) == 353 and len(high) == 258 and not simple & none
    assert before <= simple | none and selected[METHOD[0]] == (before & none) - high
    assert 69 in before & none & high and remaining & high == {256}
    assert result["profile_high_degree_only_source_id"] == sorted(high)
    assert result["remaining_simple_integer_count"] == len(remaining & simple) == 40
    assert result["remaining_no_simple_integer_count"] == len(remaining & none) == 10
    assert result["remaining_high_degree_only_count"] == len(remaining & high) == 1
    assert result["remaining_no_simple_integer_with_simple_quadratic_count"] == len((remaining & none) - high) == 9
    for name in ("ordinary_pending_count", "ordinary_completed_count", "ordinary_excluded_count", "ordinary_rationally_feasible_count",
                 "deletion_complete", "admissible_deletion_complete", "simple_integer_classification_domain_count",
                 "simple_integer_spectrum_count", "no_simple_integer_spectrum_count"):
        assert result[name] == base[name]
    assert result["remaining_ordinary_feasible_count"] == 50 and result["ordinary_pending_count"] == 0
    assert result["deletion_complete"] is False and result["admissible_deletion_complete"] is True
    assert result["status_count"] == {"excluded": 1668, "ordinary-feasible": 50}
    flags(result, ("summary_complete", "source_enumeration_complete"))
    for name in ("inherited_simple_integer_classification_recomputed", "conditional_geometric_cases_counted_as_new_spectra", "lp_or_old_mathematical_verification_rerun"):
        assert result[name] is False
    assert result["matrix_existence_status"] == "unsolved"
    assert result["excluded_from_union_scope"] == ["conditional K2 and K3 geometry", "source69 symmetry as a standalone exclusion", "later quadratic extension and crossfactor batches"]
    inputs.finish()
    assert {name: sha((WORK / name).read_bytes()) for name in ARTIFACT} == ARTIFACT
    return {"audit_complete": True, "freeze_recommended": True,
            "scope": "B22 frozen hashes, all 1718 coefficient identities, full inherited branch coverage and exact two-route parent union",
            "imports_producer_or_old_verifiers": False, "linear_programs_run": False,
            "old_mathematical_certificates_reverified": False, "polynomial_factorization_or_root_classification_run": False,
            "source_sha256": SOURCE_SHA, "source_count": 1718, "artifact_sha256": ARTIFACT,
            "previous_forty_eight_file_sha256": previous, "input_sha256": inputs.checked,
            "checked_input_file_count": len(inputs.checked), "inherited_b21_input_file_count": 2074,
            "fixed_new_evidence_file_sha256": evidence, "all_1718_coefficient_keys_and_complete_candidate_rows_verified": True,
            "all_selected_parent_and_branch_identity_coverage_verified": True,
            "all_new_parent_exclusions_have_complete_independent_audit_coverage": True,
            "family_coverage": family, "baseline_excluded_count": 1664, "baseline_remaining_count": 54,
            "new_evidence_raw_exclusion_count": 4, "new_evidence_union_count": 4, "new_evidence_duplicate_count": 0,
            "new_evidence_already_excluded_source_id": [], "new_evidence_already_excluded_count": 0,
            "selected_evidence_already_excluded_source_id": [], "selected_evidence_already_excluded_count": 0,
            "new_excluded_count": 4, "new_excluded_source_id": sorted(additions),
            "new_method_source_id": {name: sorted(ids) for name, ids in raw.items()},
            "new_methods_disjoint_from_each_other_and_all_inherited_methods": True,
            "unconditional_excluded_count": 1668, "remaining_count": 50, "remaining_source_id": sorted(remaining),
            "remaining_simple_integer_count": 40, "remaining_no_simple_integer_count": 10,
            "remaining_high_degree_only_count": 1, "remaining_no_simple_integer_with_simple_quadratic_count": 9,
            "remaining_high_degree_only_source_id": [256], "candidate": reports,
            "matrix_existence_status": "unsolved", "cpu_limit_seconds_including_import": CPU_LIMIT}


def expire(signum, frame):
    raise TimeoutError("Bounded metadata audit exceeded 1.5 CPU seconds")


def main():
    destination = WORK / (PREFIX + "_audit.json")
    assert not destination.exists(), "Refusing to overwrite a frozen audit"
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_LIMIT - time.process_time()))
    result = run()
    result["audit_script_sha256"] = sha(Path(__file__).read_bytes())
    result["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
    assert result["elapsed_cpu_seconds_including_import_before_output"] < CPU_LIMIT
    body = json.dumps(result, indent=2) + "\n"
    destination.write_text(body)
    print(json.dumps({"audit_complete": True, "freeze_recommended": True,
                      "audit_script_sha256": result["audit_script_sha256"], "audit_json_sha256": sha(body.encode()),
                      "checked_input_file_count": result["checked_input_file_count"], "new_excluded_count": 4,
                      "unconditional_excluded_count": 1668, "remaining_count": 50,
                      "elapsed_cpu_seconds_including_import": time.process_time()}), flush=True)
    assert time.process_time() < CPU_LIMIT
    signal.setitimer(signal.ITIMER_PROF, 0)


if __name__ == "__main__":
    main()
