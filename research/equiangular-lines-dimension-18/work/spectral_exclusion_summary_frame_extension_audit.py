"""Independent B21 frozen-input, identity, coverage and parent-set audit.

This standard-library verifier imports no producer or previous verifier and
does not recompute mathematical certificates, factorization or linear programs.
"""

import time
import hashlib
import json
from pathlib import Path
import signal


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_frame_extension"
BASE = "spectral_exclusion_summary_frame"
METHOD = "number_field_projection_frame_extension"
EVIDENCE = "spectral_" + METHOD
FIELD = "spectral_number_field_squareclass_extension"
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
ARTIFACT = {
    PREFIX + ".py": "0e2d0048d35ce3bc34d575064e4aa01014ca1d5431c803d26824fa4977833df7",
    PREFIX + ".json": "76e9e1079373d5d6e14219e0bcc02f9767920d3ceb5fedefa0ce09f64f137c12",
    PREFIX + ".md": "84495217f81688e56063e882cbe2aca560e48aec452ae4cefc507eeeb1a7ff41",
    PREFIX + "_input.json": "5a25041309ee1647606883758d3b12a01f19c85f36bdbf00bd87292094aa4721",
}
BASE_SHA = "ac1d20ec8784e6220cad33cc4db35dd74a6650c7c4020592eba8d86ded88906a"
BASE_AUDIT_SHA = "ec6252bade9421c70bbcd4f48d2938f74b46f93fb795134e103b2fddbdec18e8"
BASE_INPUT_SHA = "f72c6dac2e9ed314c8c349ff71a55e33cadf5771532f310deced9a276d524d31"
CPU_LIMIT = 1.5


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(values):
    result = set(values)
    assert len(result) == len(values), "Duplicate identity"
    return result


def indexed(rows):
    result = {row["source_id"]: row for row in rows}
    assert len(result) == len(rows)
    assert all(type(i) is int and 1 <= i <= 1718 for i in result)
    return result


def flags(row, names):
    assert all(row[name] is True for name in names), names


class Inputs:
    def __init__(self, snapshot):
        self.expected = snapshot["input_sha256"]
        self.raw, self.documents, self.checked = {}, {}, {}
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
        if name not in self.documents:
            self.documents[name] = json.loads(self.read(name))
        return self.documents[name]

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


def coverage(inputs, base, base_rows, coefficients, keys):
    data, audit = inputs.get(EVIDENCE + ".json"), inputs.get(EVIDENCE + "_audit.json")
    field, field_audit = inputs.get(FIELD + ".json"), inputs.get(FIELD + "_audit.json")
    assert field["assessment_complete"] is True and field_audit["audit_complete"] is True
    flags(audit, ("audit_complete", "audited_assessment_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"))
    assert data["assessment_complete"] is True and audit["failure"] is None
    assert data["active_source_id"] is data["active_leaf_identity"] is audit["active_source_id"] is None
    assert data["pending_source_id"] == audit["pending_source_id"] == audit["producer_pending_source_id"] == []
    for field_name in ("uses_parent_union_as_lp_domain", "combines_alternative_leaves", "support_moment_intervals_added_to_lp"):
        assert data[field_name] is False
    assert data["independent_audit_complete"] is False
    inputs.bind(EVIDENCE + ".py", data["producer_sha256"])
    inputs.bind(EVIDENCE + "_audit.py", audit["auditor_sha256"])
    inputs.bind("upper_spectrum.py", data["phase_one_solver_sha256"])
    assert audit["expected_producer_sha256"] == data["producer_sha256"]
    assert audit["expected_output_sha256"] == inputs.checked[EVIDENCE + ".json"]
    inputs.bind_map(data["input_sha256"])
    inputs.bind_map(audit["verified_input_sha256"])
    assert audit["verified_input_sha256"] == {**data["input_sha256"], EVIDENCE + ".py": data["producer_sha256"], EVIDENCE + ".json": audit["expected_output_sha256"]}
    assert field_audit["verified_input_sha256"][FIELD + ".json"] == inputs.checked[FIELD + ".json"]
    inputs.bind_map(field["input_sha256"])
    inputs.bind_map(field_audit["verified_input_sha256"])
    inputs.bind(FIELD + "_audit.py", field_audit["auditor_sha256"])
    selected = unique(data["selected_source_id"])
    assert selected == unique(audit["selected_source_id"]) == unique(field["retained_source_id"])
    assert selected == unique(base["family_coverage"]["number_field_squareclass_extension"]["retained_source_id"])
    order = [row["source_id"] for row in field["candidate"] if not row["excluded"]]
    assert data["completed_source_id"] == audit["completed_source_id"] == audit["producer_completed_source_id"] == audit["selected_input_order_source_id"] == order
    assert [r["source_id"] for r in data["candidate"]] == [r["source_id"] for r in audit["candidate"]] == order
    producer, checked = indexed(data["candidate"]), indexed(audit["candidate"])
    prior, prior_audit = indexed(field["candidate"]), indexed(field_audit["candidate"])
    assert selected == set(producer) == set(checked) == unique(order)
    assert len(selected) == audit["completed_parent_count"] == 37
    excluded, retained = unique(data["excluded_source_id"]), unique(data["retained_source_id"])
    assert excluded == unique(audit["excluded_source_id"]) and retained == unique(audit["retained_source_id"])
    assert excluded | retained == selected and not excluded & retained
    assert len(excluded) == 30 and retained == {93, 120, 146, 164, 235, 280, 408}
    leaves = frame_rows = positive = fractional = infeasible = feasible = 0
    old_union_total = old_weighted = new_union_total = new_weighted = 0
    for i in order:
        row, proof, previous, previous_proof, baseline = producer[i], checked[i], prior[i], prior_audit[i], base_rows[i]
        assert row["complete"] is previous["complete"] is True and previous["excluded"] is False
        flags(proof, ("audit_complete", "complete_feasible_class_coverage_verified"))
        assert previous_proof["audit_complete"] is True
        identity = baseline["ordinary_record_file"], baseline["ordinary_record_sha256"]
        assert Path(identity[0]).stem == keys[i]
        inputs.bind(identity[0], identity[1])
        ordinary = inputs.get(identity[0])
        assert ordinary["complete"] is True and ordinary["configuration"]["status"] == "rationally feasible"
        assert ordinary["F_coefficient"] == coefficients[i] and ordinary["deck_size"] == len(ordinary["deck"])
        for name in ("ordinary_record_file", "ordinary_record_sha256"):
            assert row[name] == previous[name] == baseline[name]
        for name in ("old_norm_record_file", "old_norm_record_sha256", "minimal_polynomial_descending", "factor_polynomial_descending", "factor_degree"):
            assert row[name] == previous[name]
        for name in ("minimal_polynomial_descending", "factor_polynomial_descending", "factor_degree"):
            assert row[name] == proof[name]
        norm_name, norm_sha = row["old_norm_record_file"], row["old_norm_record_sha256"]
        assert (norm_name, norm_sha) == (baseline["resultant_extension_record_file"], baseline["resultant_extension_record_sha256"])
        inputs.bind(norm_name, norm_sha)
        wrapper = inputs.get(norm_name)
        assert wrapper["complete"] is True and wrapper["source_id"] == i
        inputs.bind_map(wrapper["input_sha256"])
        norm = wrapper["candidate"]
        assert norm["source_id"] == i and norm["complete"] is True and norm["excluded"] is False
        assert (norm["ordinary_record_file"], norm["ordinary_record_sha256"]) == identity
        assert norm["minimal_polynomial_descending"] == row["minimal_polynomial_descending"]
        assert [b["norm_joint_class_index"] for b in previous["branch"]] == norm["rationally_feasible_joint_class_index"]
        assert len(previous["branch"]) == len(previous_proof["branch"])
        incoming = []
        for branch, branch_proof in zip(previous["branch"], previous_proof["branch"]):
            j = branch["norm_joint_class_index"]
            assert type(j) is int and 0 <= j < len(norm["joint_class"])
            old_leaf = norm["joint_class"][j]
            assert old_leaf["configuration"]["status"] == "rationally feasible"
            assert branch["old_allowed_deletion_index"] == old_leaf["allowed_deletion_index"]
            k = old_leaf["inherited_branch_index"]
            assert type(k) is int and 0 <= k < len(norm["inherited_branch"])
            inherited = norm["inherited_branch"][k]
            original_identity = {"inherited_branch_index": k, "support_case_index": inherited["support_case_index"],
                                 "family": inherited["family"], "source_file": inherited["source_file"],
                                 "source_sha256": inherited["source_sha256"], "projection_joint_class_index": inherited["joint_class_index"]}
            assert branch["inherited_projection_identity"] == branch_proof["inherited_projection_identity"] == original_identity
            assert branch_proof["norm_joint_class_index"] == j
            flags(branch_proof, ("full_projection_source_and_support_case_binding_verified", "complete_class_coverage_verified"))
            inputs.bind_map({inherited["source_file"]: inherited["source_sha256"]})
            assert len(branch["subbranch"]) == len(branch_proof["subbranch"])
            for sub, subproof in zip(branch["subbranch"], branch_proof["subbranch"]):
                class_index = sub["number_field_class_index"]
                assert type(class_index) is int and 0 <= class_index < len(branch["permitted_class_block"])
                assert class_index == subproof["number_field_class_index"]
                assert sub["allowed_deletion_index"] == subproof["allowed_deletion_index"]
                status = sub["configuration"]["status"]
                assert status == subproof["status"] and status in ("infeasible", "rationally feasible")
                if status == "rationally feasible":
                    block = branch["permitted_class_block"][class_index]
                    incoming.append({"norm_joint_class_index": j, "number_field_class_index": class_index,
                                     "inherited_projection_identity": original_identity,
                                     "allowed_deletion_index": sub["allowed_deletion_index"],
                                     "representative_deletion_index": block["representative_deletion_index"]})
        assert incoming and len(incoming) == len(row["branch"]) == len(proof["branch"])
        old_union, new_union = set(), set()
        parent_feasible = 0
        for branch, leaf_proof, expected in zip(row["branch"], proof["branch"], incoming):
            for name, value in expected.items():
                assert branch[name] == leaf_proof[name] == value
            flags(leaf_proof, ("full_projection_source_and_support_case_binding_verified", "square_root_source_and_square_identity_verified", "trace_form_and_inverse_verified", "all_frame_outer_products_and_target_verified", "first_three_ordinary_rows_universal_verified"))
            allowed = unique(branch["allowed_deletion_index"])
            assert allowed and all(type(j) is int and 0 <= j < ordinary["deck_size"] for j in allowed)
            assert set(map(int, branch["beta_ascending"])) == allowed
            assert len(branch["frame_column_by_allowed_index"]) == len(allowed)
            assert len(branch["frame_target"]) == len(branch["frame_upper_triangle_coordinate"]) == leaf_proof["full_frame_row_count"]
            status = branch["configuration"]["status"]
            assert status == leaf_proof["configuration"]["status"] and status in ("infeasible", "rationally feasible")
            old_union.update(allowed)
            old_weighted += len(allowed)
            leaves += 1
            frame_rows += leaf_proof["full_frame_row_count"]
            positive += leaf_proof["positive_square_certificate_count"]
            if status == "rationally feasible":
                feasible += 1
                parent_feasible += 1
                new_union.update(allowed)
                new_weighted += len(allowed)
                fractional += leaf_proof["configuration"]["fractional_witness"]
            else:
                infeasible += 1
        assert row["before_frame_union_deletion_index"] == proof["before_frame_union_deletion_index"] == previous["retained_union_deletion_index"] == sorted(old_union)
        assert row["retained_union_deletion_index"] == proof["retained_union_deletion_index"] == sorted(new_union)
        assert row["excluded"] == proof["excluded"] == (parent_feasible == 0) == (i in excluded)
        old_union_total += len(old_union)
        new_union_total += len(new_union)
    assert leaves == data["completed_frame_leaf_count"] == audit["field_branch_count"] == audit["frozen_feasible_field_leaf_count"] == 44
    assert old_union_total == data["completed_input_union_type_count"] == audit["allowed_type_union_count"] == audit["frozen_input_union_type_count"] == 631
    assert old_weighted == data["completed_input_leaf_weighted_type_count"] == audit["allowed_type_count_with_branch_multiplicity"] == audit["frozen_input_leaf_weighted_type_count"] == 710
    assert new_union_total == data["retained_union_type_count"] == audit["retained_union_type_count"] == 81
    assert new_weighted == data["retained_leaf_weighted_type_count"] == audit["retained_leaf_weighted_type_count"] == 86
    assert infeasible == data["farkas_certificate_count"] == audit["farkas_certificate_count"] == 36
    assert feasible == data["rational_witness_count"] == audit["rational_witness_count"] == 8
    assert frame_rows == audit["frame_row_count"] == 361
    assert positive == audit["positive_square_certificate_count"] == 666
    assert fractional == audit["fractional_rational_witness_count"] == 2
    return {"source_file": EVIDENCE + ".json", "audit_file": EVIDENCE + "_audit.json",
            "selected_source_id": sorted(selected), "completed_source_id": sorted(selected), "pending_source_id": [],
            "excluded_source_id": sorted(excluded), "retained_source_id": sorted(retained),
            "assessment_complete": True, "independent_audit_complete": True,
            "producer_independent_audit_complete_at_write": False, "parent_count": 37,
            "field_leaf_count": leaves, "frame_row_count": frame_rows,
            "before_frame_union_type_count": old_union_total, "before_frame_leaf_weighted_type_count": old_weighted,
            "retained_union_type_count": new_union_total, "retained_leaf_weighted_type_count": new_weighted,
            "farkas_certificate_count": infeasible, "rational_witness_count": feasible,
            "positive_square_certificate_count": positive, "fractional_rational_witness_count": fractional}, producer


def run():
    raw = {name: (WORK / name).read_bytes() for name in ARTIFACT}
    assert {name: sha(body) for name, body in raw.items()} == ARTIFACT
    result, snapshot = json.loads(raw[PREFIX + ".json"]), json.loads(raw[PREFIX + "_input.json"])
    inputs = Inputs(snapshot)
    assert result["summary_script_sha256"] == ARTIFACT[PREFIX + ".py"]
    assert result["input_snapshot_file"] == PREFIX + "_input.json" and result["input_snapshot_sha256"] == ARTIFACT[PREFIX + "_input.json"]
    assert result["input_sha256"] == snapshot["input_sha256"] and len(inputs.expected) == result["checked_input_file_count"] == 2074
    assert snapshot["baseline_audit_sha256"] == result["baseline_audit_sha256"] == BASE_AUDIT_SHA
    inputs.bind(SOURCE, SOURCE_SHA)
    inputs.bind(BASE + ".json", BASE_SHA)
    inputs.bind(BASE + "_audit.json", BASE_AUDIT_SHA)
    inputs.bind(BASE + "_input.json", BASE_INPUT_SHA)
    base, base_audit, base_input = (inputs.get(BASE + suffix) for suffix in (".json", "_audit.json", "_input.json"))
    flags(base, ("summary_complete", "source_enumeration_complete"))
    flags(base_audit, ("audit_complete", "freeze_recommended"))
    assert result["baseline_summary_file"] == BASE + ".json" and result["baseline_summary_sha256"] == BASE_SHA
    assert result["baseline_audit_file"] == BASE + "_audit.json"
    assert base["source_sha256"] == base_audit["source_sha256"] == result["source_sha256"] == SOURCE_SHA
    assert base["input_sha256"] == base_input["input_sha256"] and len(base_input["input_sha256"]) == base["checked_input_file_count"] == 2057
    assert snapshot["embedded_utf8_file"] == base_input["embedded_utf8_file"]
    inputs.bind_map(base_input["input_sha256"])
    previous = dict(base_audit["previous_thirty_six_file_sha256"])
    assert len(previous) == 36 and len(base_audit["artifact_sha256"]) == 4
    previous.update(base_audit["artifact_sha256"])
    previous.update({BASE + "_audit.json": BASE_AUDIT_SHA, BASE + "_audit.py": base_audit["audit_script_sha256"]})
    assert len(previous) == 42 and not set(previous) & set(snapshot["embedded_utf8_file"])
    inputs.bind_map(previous)
    assert result["previous_forty_two_summary_files_unchanged"] is True
    evidence = snapshot["final_evidence_sha256"]
    required = {EVIDENCE + suffix for suffix in (".py", ".json", ".md", "_audit.py", "_audit.json", "_audit.md", "_theory_audit.md", "_run.log", "_time.txt", "_audit_run.log", "_audit_time.txt")}
    assert set(evidence) == required and len(evidence) == 11 and evidence == result["fixed_new_evidence_file_sha256"]
    inputs.bind_map(evidence)
    assert set(inputs.expected) == set(base_input["input_sha256"]) | set(previous) | set(evidence)
    source = inputs.get(SOURCE)
    assert source["complete"] is True and len(source["polynomial"]) == source["polynomial_count"] == 1718
    coefficients = {i: row["coefficient"] for i, row in enumerate(source["polynomial"], 1)}
    keys = {i: sha(json.dumps(c, separators=(",", ":")).encode()) for i, c in coefficients.items()}
    assert len(unique(list(keys.values()))) == 1718
    all_id = set(coefficients)
    base_rows, current = indexed(base["candidate"]), indexed(result["candidate"])
    assert set(base_rows) == set(current) == all_id
    for i in all_id:
        assert base_rows[i]["F_coefficient_descending"] == current[i]["F_coefficient_descending"] == coefficients[i]
        for row in (base_rows[i], current[i]):
            if "spectrum_key" in row:
                assert row["spectrum_key"] == keys[i]
    excluded_before, remaining_before = unique(base["excluded_source_id"]), unique(base["remaining_source_id"])
    assert excluded_before | remaining_before == all_id and not excluded_before & remaining_before
    assert len(excluded_before) == base["unconditional_excluded_count"] == base_audit["unconditional_excluded_count"] == result["baseline_excluded_count"] == 1640
    assert len(remaining_before) == base["remaining_count"] == base_audit["remaining_count"] == result["baseline_remaining_count"] == 78
    old_methods = {name: unique(ids) for name, ids in base["method_source_id"].items()}
    assert set().union(*old_methods.values()) == excluded_before and sum(map(len, old_methods.values())) == 1640
    for i, row in base_rows.items():
        assert row["remain"] == (i in remaining_before)
        assert row["exclusion_method"] == [name for name, ids in old_methods.items() if i in ids]
    family, producer_rows = coverage(inputs, base, base_rows, coefficients, keys)
    assert result["family_coverage"] == {METHOD: family}
    selected, raw_excluded = set(family["selected_source_id"]), set(family["excluded_source_id"])
    historical_raw, historical_selected = raw_excluded & excluded_before, selected & excluded_before
    assert historical_raw == {89, 200, 211, 295, 471, 625}
    assert historical_selected == historical_raw | {93, 408}
    added, excluded = raw_excluded - excluded_before, excluded_before | raw_excluded
    remaining = all_id - excluded
    assert len(added) == 24 and len(excluded) == 1664 and len(remaining) == 54
    assert METHOD not in old_methods
    methods = {**old_methods, METHOD: added}
    assert set().union(*methods.values()) == excluded and sum(map(len, methods.values())) == 1664
    assert result["method_source_id"] == {name: sorted(ids) for name, ids in methods.items()}
    assert result["exclusion_method_count"] == {name: len(ids) for name, ids in methods.items()}
    assert result["new_method_priority_order"] == snapshot["new_method_priority_order"] == [METHOD]
    assert result["raw_new_evidence_source_id"] == {METHOD: sorted(raw_excluded)}
    assert result["new_method_source_id"] == {METHOD: sorted(added)}
    assert result["new_evidence_raw_exclusion_count"] == result["new_evidence_union_count"] == len(raw_excluded) == 30
    assert result["new_evidence_duplicate_count"] == 0 and result["new_evidence_overlap_source_id"] == {}
    assert result["new_evidence_already_excluded_source_id"] == sorted(historical_raw) and result["new_evidence_already_excluded_count"] == 6
    assert result["selected_evidence_already_excluded_source_id"] == sorted(historical_selected) and result["selected_evidence_already_excluded_count"] == 8
    assert result["new_excluded_source_id"] == sorted(added) and result["new_excluded_count"] == 24
    assert result["excluded_source_id"] == sorted(excluded) and result["unconditional_excluded_count"] == 1664
    assert result["remaining_source_id"] == sorted(remaining) and result["remaining_count"] == 54
    reports = []
    for i in sorted(all_id):
        prior = base_rows[i]
        expected = dict(prior)
        expected.update(previous_summary_file=BASE + ".json", previous_summary_status=prior["status"],
                        previous_new_parent_exclusion_evidence=prior.get("new_parent_exclusion_evidence", []),
                        exclusion_method=[name for name, ids in methods.items() if i in ids],
                        new_parent_exclusion_evidence=[METHOD] if i in raw_excluded else [],
                        new_evidence_repeats_baseline_exclusion=i in historical_raw,
                        status="excluded" if i in excluded else "ordinary-feasible", remain=i in remaining)
        expected[METHOD + "_status"] = "excluded" if i in raw_excluded else "retained" if i in selected else "outside-selected-scope"
        expected[METHOD + "_parent_complete"] = expected[METHOD + "_parent_independently_audited"] = i in selected
        if i in selected:
            expected[METHOD + "_source_file"] = EVIDENCE + ".json"
            expected[METHOD + "_retained_union_deletion_index"] = producer_rows[i]["retained_union_deletion_index"]
        assert current[i] == expected, i
        reports.append({"source_id": i, "spectrum_key": keys[i], "identity_and_status_verified": True,
                        "remain": i in remaining, "new_parent_exclusion_evidence": expected["new_parent_exclusion_evidence"]})
    assert not current[93]["remain"] and not current[408]["remain"]
    simple = {i for i, row in base_rows.items() if row["simple_integer_classification"] == "has-simple-integer-root"}
    none = {i for i, row in base_rows.items() if row["simple_integer_classification"] == "no-simple-integer-root"}
    high = unique(base["profile_high_degree_only_source_id"])
    assert len(simple) == 289 and len(none) == 353 and not simple & none and remaining <= simple | none
    assert len(high) == 258 and result["profile_high_degree_only_source_id"] == sorted(high)
    assert result["remaining_simple_integer_count"] == len(remaining & simple) == 40
    assert result["remaining_no_simple_integer_count"] == len(remaining & none) == 14
    assert result["remaining_high_degree_only_count"] == len(remaining & high) == 2
    assert result["remaining_no_simple_integer_with_simple_quadratic_count"] == len((remaining & none) - high) == 12
    for field_name in ("ordinary_pending_count", "ordinary_completed_count", "ordinary_excluded_count", "ordinary_rationally_feasible_count", "deletion_complete", "admissible_deletion_complete", "simple_integer_classification_domain_count", "simple_integer_spectrum_count", "no_simple_integer_spectrum_count"):
        assert result[field_name] == base[field_name]
    assert result["remaining_ordinary_feasible_count"] == 54 and result["ordinary_pending_count"] == 0
    assert result["deletion_complete"] is False and result["admissible_deletion_complete"] is True
    assert result["status_count"] == {"excluded": 1664, "ordinary-feasible": 54}
    flags(result, ("summary_complete", "source_enumeration_complete"))
    for field_name in ("inherited_simple_integer_classification_recomputed", "conditional_geometric_cases_counted_as_new_spectra", "lp_or_old_mathematical_verification_rerun"):
        assert result[field_name] is False
    assert result["matrix_existence_status"] == "unsolved"
    inputs.finish()
    assert {name: sha((WORK / name).read_bytes()) for name in ARTIFACT} == ARTIFACT
    return {"audit_complete": True, "freeze_recommended": True,
            "scope": "B21 frozen hashes, all 1718 coefficient identities, complete inherited leaf coverage and exact parent-set union",
            "imports_producer_or_old_verifiers": False, "linear_programs_run": False,
            "old_mathematical_certificates_reverified": False, "polynomial_factorization_or_root_classification_run": False,
            "source_sha256": SOURCE_SHA, "source_count": 1718, "artifact_sha256": ARTIFACT,
            "previous_forty_two_file_sha256": previous, "input_sha256": inputs.checked,
            "checked_input_file_count": len(inputs.checked), "inherited_b20_input_file_count": 2057,
            "fixed_new_evidence_file_sha256": evidence, "all_1718_coefficient_keys_and_complete_candidate_rows_verified": True,
            "all_selected_parent_and_branch_identity_coverage_verified": True,
            "all_new_parent_exclusions_have_complete_independent_audit_coverage": True,
            "family_coverage": {METHOD: family}, "baseline_excluded_count": 1640, "baseline_remaining_count": 78,
            "new_evidence_raw_exclusion_count": 30, "new_evidence_union_count": 30, "new_evidence_duplicate_count": 0,
            "new_evidence_already_excluded_source_id": sorted(historical_raw), "new_evidence_already_excluded_count": 6,
            "selected_evidence_already_excluded_source_id": sorted(historical_selected), "selected_evidence_already_excluded_count": 8,
            "new_excluded_count": 24, "new_excluded_source_id": sorted(added), "new_method_source_id": {METHOD: sorted(added)},
            "new_method_disjoint_from_all_inherited_methods": True, "unconditional_excluded_count": 1664,
            "remaining_count": 54, "remaining_source_id": sorted(remaining), "remaining_simple_integer_count": 40,
            "remaining_no_simple_integer_count": 14, "remaining_high_degree_only_count": 2,
            "remaining_no_simple_integer_with_simple_quadratic_count": 12,
            "previously_excluded_sources_93_and_408_not_restored": True, "candidate": reports,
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
    signal.setitimer(signal.ITIMER_PROF, 0)
    print(json.dumps({"audit_complete": True, "freeze_recommended": True,
                      "audit_script_sha256": result["audit_script_sha256"], "audit_json_sha256": sha(body.encode()),
                      "checked_input_file_count": result["checked_input_file_count"], "new_excluded_count": 24,
                      "unconditional_excluded_count": 1664, "remaining_count": 54,
                      "elapsed_cpu_seconds_including_import": time.process_time()}))


if __name__ == "__main__":
    main()
