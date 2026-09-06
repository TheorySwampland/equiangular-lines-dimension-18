"""Freeze/replay the B23 partial R1 quadratic and complete pair-capacity union.

Only frozen hashes, identities, audited coverage and exact sets are checked.
The thirteen unexamined R1 parents stay explicitly pending.
"""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import resource

from spectral_exclusion_summary_next import Input, indexed, key, sha, unique


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_quadratic_extension"
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
BASE_PREFIX = "spectral_exclusion_summary_quadratic"
BASE, BASE_AUDIT, BASE_INPUT = [BASE_PREFIX + suffix for suffix in [".json", "_audit.json", "_input.json"]]
BASE_SHA = "5f65bb6830f745428aeb7c10f32fc86efbff472b805c7a91a784b5e524c9cb52"
BASE_INPUT_SHA = "78bfbce1a3f84db585de979452d9a304195098f92fbac35fd5d4c5d8a7cb8507"
QUAD = "spectral_quadratic_field_extension"
PAIR = "spectral_number_field_pair_support_preflight"
QUADRATIC_METHOD = "quadratic_field_norm_frame_extension"
PAIR_METHOD = "number_field_pair_capacity"
METHOD = [QUADRATIC_METHOD, PAIR_METHOD]
CHUNK_ORDER = {QUAD: [99, 106, 116, 129, 189, 281, 231, 29, 98],
               QUAD + "_next": [128, 45, 56], QUAD + "_tail": [102, 64, 1024]}
QUADRATIC_EXCLUDED = {29, 45, 56, 64, 98, 99, 106, 116, 128, 189, 231, 281, 1024}
QUADRATIC_PENDING = {23, 75, 79, 80, 217, 263, 282, 296, 586, 673, 712, 778, 1042}
REFERENCED_PROOF_SHA256 = {
    "spectral_number_field_cross_factor.md": "9a43addca52ff9dd3adb2b87055f6404d7d3e936a5eab9680dab633efc3273da",
    "spectral_number_field_cross_factor_preflight.md": "4d1b513e82593b11d2f123b3fa8f723e0cf0bde4c9b11c7864e940a685e2a0e6",
}
TOP_INPUT = [SOURCE, BASE, BASE_AUDIT, BASE_INPUT] + [prefix + "_audit.json" for prefix in CHUNK_ORDER] + [PAIR + ".json", PAIR + "_numeric_audit.json"]


class FrozenInput(Input):
    def __init__(self, snapshot=None):
        super().__init__(snapshot)
        self.parsed = {}

    def json(self, name):
        if name not in self.parsed:
            self.parsed[name] = json.loads(self.read(name))
        return self.parsed[name]


def by_id(rows):
    result = {row["source_id"]: row for row in rows}
    assert len(result) == len(rows), "Repeated source ID"
    return result


def load_baseline(inputs, baseline_audit_sha256):
    assert len(baseline_audit_sha256) == 64 and all(c in "0123456789abcdef" for c in baseline_audit_sha256)
    inputs.check(SOURCE, SOURCE_SHA)
    inputs.check(BASE, BASE_SHA)
    inputs.check(BASE_INPUT, BASE_INPUT_SHA)
    inputs.check(BASE_AUDIT, baseline_audit_sha256)
    snapshot = inputs.json(BASE_INPUT)
    if inputs.snapshot is None:
        for name, entry in snapshot["embedded_utf8_file"].items():
            raw = entry["content"].encode()
            assert sha(raw) == entry["sha256"]
            inputs.cache[name] = raw
            inputs.checked_sha256[name] = entry["sha256"]
    source, base, audit = inputs.json(SOURCE), inputs.json(BASE), inputs.json(BASE_AUDIT)
    assert source["complete"] is True
    assert audit["audit_complete"] is True and audit["freeze_recommended"] is True
    old_files = dict(audit["previous_forty_eight_file_sha256"])
    assert len(old_files) == 48
    old_files.update(audit["artifact_sha256"])
    old_files[BASE_AUDIT] = baseline_audit_sha256
    old_files[BASE_PREFIX + "_audit.py"] = audit["audit_script_sha256"]
    assert len(old_files) == 54
    inputs.check_map(old_files)
    assert base["input_sha256"] == snapshot["input_sha256"]
    assert len(snapshot["input_sha256"]) == base["checked_input_file_count"] == 2113
    for name, entry in snapshot["embedded_utf8_file"].items():
        assert sha(entry["content"].encode()) == entry["sha256"] == snapshot["input_sha256"][name]
        inputs.check(name, entry["sha256"])
    inputs.check_map(snapshot["input_sha256"])
    assert set(snapshot["external_file"]) == set(snapshot["input_sha256"]) - set(snapshot["embedded_utf8_file"])
    assert base["summary_complete"] is True and base["source_enumeration_complete"] is True
    assert base["source_sha256"] == audit["source_sha256"] == SOURCE_SHA
    coefficient = {i: row["coefficient"] for i, row in enumerate(source["polynomial"], 1)}
    all_id = set(coefficient)
    assert len(all_id) == source["polynomial_count"] == 1718
    keys = {i: key(values) for i, values in coefficient.items()}
    unique(list(keys.values()))
    rows = indexed(base["candidate"], keys)
    assert set(rows) == all_id
    for i, row in rows.items():
        assert row["F_coefficient_descending"] == coefficient[i]
    excluded, remaining = unique(base["excluded_source_id"]), unique(base["remaining_source_id"])
    assert len(excluded) == base["unconditional_excluded_count"] == audit["unconditional_excluded_count"] == 1668
    assert len(remaining) == base["remaining_count"] == audit["remaining_count"] == 50
    assert excluded | remaining == all_id and not excluded & remaining
    methods = {name: unique(ids) for name, ids in base["method_source_id"].items()}
    assert set.union(*methods.values()) == excluded and sum(map(len, methods.values())) == len(excluded)
    for i, row in rows.items():
        assert row["remain"] == (i in remaining)
        assert set(row["exclusion_method"]) == {name for name, ids in methods.items() if i in ids}
    simple = {i for i, row in rows.items() if row["simple_integer_classification"] == "has-simple-integer-root"}
    no_simple = {i for i, row in rows.items() if row["simple_integer_classification"] == "no-simple-integer-root"}
    assert len(simple) == 289 and len(no_simple) == 353 and not simple & no_simple
    assert remaining <= simple | no_simple
    assert len(remaining & simple) == base["remaining_simple_integer_count"] == 40
    assert len(remaining & no_simple) == base["remaining_no_simple_integer_count"] == 10
    high_only = unique(base["profile_high_degree_only_source_id"])
    assert len(high_only) == 258
    assert len(high_only & remaining) == base["remaining_high_degree_only_count"] == 1
    assert len((no_simple & remaining) - high_only) == base["remaining_no_simple_integer_with_simple_quadratic_count"] == 9
    assert base["ordinary_pending_count"] == 0
    assert base["admissible_deletion_complete"] is True and base["deletion_complete"] is False
    return {"base": base, "audit": audit, "snapshot": snapshot, "old_file_sha256": old_files,
            "coefficient": coefficient, "keys": keys, "all_id": all_id, "rows": rows,
            "excluded": excluded, "remaining": remaining, "methods": methods,
            "simple": simple, "no_simple": no_simple, "high_only": high_only}


def ordinary_identity(inputs, baseline, i, filename, digest):
    row = baseline["rows"][i]
    assert filename == row["ordinary_record_file"] and digest == row["ordinary_record_sha256"]
    assert Path(filename).stem == baseline["keys"][i]
    inputs.check(filename, digest)
    ordinary = inputs.json(filename)
    assert ordinary["complete"] is True and ordinary["F_coefficient"] == baseline["coefficient"][i]
    assert len(ordinary["deck"]) == ordinary["deck_size"]
    return ordinary


def flags(row, names):
    for name in names:
        assert row[name] is True, name


def check_chunk_audit(inputs, profile, frame, audit, expected, leaf_identity, prefix):
    PROFILE, FRAME = prefix + "_profile.json", prefix + "_frame.json"
    flags(audit, ["audit_complete", "profile_audit_complete", "frame_audit_complete",
                  "complete_frozen_incoming_scope_verified", "all_selected_parents_audited",
                  "full_ordinary_rows_and_signed_norm_rows_checked", "full_two_by_two_frame_reconstruction_checked"])
    assert audit["mode"] == "profile_and_frame" and audit["audit"] == "pass" and audit["failure"] is None
    assert audit["active_source_id"] is None and audit["active_support_case_index"] is None
    assert audit["selected_source_id"] == audit["completed_source_id"] == profile["selected_source_id"] and audit["pending_source_id"] == []
    assert audit["profile_file"] == PROFILE and audit["frame_file"] == FRAME
    assert audit["artifact_sha256"] == {PROFILE: audit["profile_sha256"], FRAME: audit["source_sha256"]}
    inputs.check_map(audit["artifact_sha256"])
    inputs.check(prefix + "_audit.py", audit["auditor_sha256"])
    assert audit["verified_profile_input_sha256"] == profile["input_sha256"]
    assert audit["verified_frame_input_sha256"] == frame["input_sha256"]
    inputs.check_map(audit["verified_profile_input_sha256"])
    inputs.check_map(audit["verified_frame_input_sha256"])
    assert audit["profile_statistic"] == {k: profile[k] for k in audit["profile_statistic"]}
    for name in ["completed_parent_count", "completed_joint_leaf_count", "completed_allowed_column_count",
                 "completed_norm_frame_row_count", "rational_witness_count", "farkas_certificate_count",
                 "retained_union_type_count", "retained_leaf_weighted_type_count", "excluded_source_id", "retained_source_id"]:
        assert audit[name] == frame[name]
    assert audit["fractional_rational_witness_count"] == (1 if prefix.endswith("_tail") else 0)
    assert audit["rational_witness_full_two_by_two_frame_identity_count"] == frame["rational_witness_count"]
    assert audit["strict_same_sign_norm_certificate_count"] == frame["strict_same_sign_norm_certificate_count"]
    assert audit["producer_linear_programs_run_count"] == frame["linear_programs_run_count"]
    checked, profile_rows, frame_rows = [by_id(d["candidate"]) for d in [audit, profile, frame]]
    assert set(checked) == expected
    identity_fields = ["inherited_branch_index", "support_case_index", "family", "source_file", "source_sha256", "projection_joint_class_index"]
    for i in sorted(expected):
        proof, row, screened = checked[i], profile_rows[i], frame_rows[i]
        assert proof["profile_audit"] == proof["frame_audit"] == "pass"
        assert proof["excluded"] == screened["excluded"] and proof["retained_union_deletion_index"] == screened["retained_union_deletion_index"]
        expected_leaf = [{"inherited_projection_identity": {k: item[k] for k in identity_fields},
                          "joint_leaf_index": item["joint_leaf_index"], "field_class_index_by_factor": item["field_class_index_by_factor"],
                          "allowed_deletion_index": item["allowed_deletion_index"], "configuration_status": item["status"]}
                         for item in leaf_identity if item["source_id"] == i]
        assert proof["verified_leaf_identity"] == expected_leaf
        assert proof["verified_joint_leaf_count"] == proof["joint_leaf_count_before_lp"] == len(expected_leaf)
        assert proof["quadratic_factor_count"] == len(row["quadratic_factor"])
        assert proof["inherited_branch_count"] == len(row["branch"])
        assert proof["support_rejected_branch_count"] == len(row["support_rejected_branch"])
        assert proof["inherited_support_rejected_branch"] == row["support_rejected_branch"]
        assert proof["verified_inherited_branch"] == [{"inherited_projection_identity": b["inherited_projection_identity"],
            "before_field_allowed_deletion_index": b["before_field_allowed_deletion_index"],
            "omitted_all_zero_joint_class": b["omitted_all_zero_joint_class"], "verified_joint_leaf_count": len(b["leaf"]),
            "excluded": b["excluded"]} for b in screened["branch"]]


def check_chunk(inputs, baseline, prefix, order, full_domain):
    PROFILE, FRAME, QUADRATIC_AUDIT = [prefix + suffix for suffix in ["_profile.json", "_frame.json", "_audit.json"]]
    profile, frame, audit = [inputs.json(name) for name in [PROFILE, FRAME, QUADRATIC_AUDIT]]
    factors = inputs.json("spectral_resultant_squareclass_profile.json")
    support = inputs.json("spectral_projection_support.json")
    factor_rows, support_rows = by_id(factors["candidate"]), by_id(support["candidate"])
    assert factors["factor_profile_complete"] is True and support["complete"] is True
    for filename in ["spectral_resultant_squareclass_profile_audit.json", "spectral_projection_support_audit.json"]:
        assert inputs.json(filename)["audit_complete"] is True
    expected = unique(order)
    assert expected <= full_domain
    assert profile["full_r1_quadratic_domain_source_id"] == audit["full_r1_quadratic_domain_source_id"] == sorted(full_domain)
    assert profile["out_of_pilot_domain_source_id"] == audit["out_of_pilot_domain_source_id"] == sorted(full_domain - expected)
    for data in [profile, frame]:
        assert data["assessment_complete"] is True and data["independent_audit_complete"] is False
        assert data["active_source_id"] is None and data["failure"] is None
        assert data["selected_source_id"] == data["completed_source_id"] == order
        assert data["pending_source_id"] == [] and data["completed_parent_count"] == len(expected)
        assert data["uses_parent_union_as_feasibility_domain"] is False and data["combines_alternative_branches"] is False
        inputs.check_map(data["input_sha256"])
    assert profile["parent_exclusions_decided"] is False and profile["linear_programs_run"] is False
    assert frame["active_leaf_identity"] is None and frame["full_certificate_verification_includes_omitted_rows"] is True
    for name, digest in [("spectral_quadratic_field.py", profile["input_sha256"]["spectral_quadratic_field.py"]),
                         ("spectral_quadratic_field_extension.py", profile["input_sha256"]["spectral_quadratic_field_extension.py"]),
                         (prefix + "_profile.py", profile["producer_sha256"]), (prefix + "_frame.py", frame["producer_sha256"])]:
        inputs.check(name, digest)
    saved, screened = by_id(profile["candidate"]), by_id(frame["candidate"])
    assert set(saved) == set(screened) == expected
    excluded, retained = unique(frame["excluded_source_id"]), unique(frame["retained_source_id"])
    assert excluded == expected - {102, 129} and retained == expected & {102, 129}
    count = Counter({name: 0 for name in ["quadratic_factor_count", "support_rejected_branch_count", "field_class_count",
        "zero_factor_type_count", "factor_and_branch_weighted_type_count", "square_comparison_count",
        "positive_square_certificate_count", "negative_square_certificate_count", "joint_leaf_count", "allowed_column_count",
        "norm_frame_row_count", "inherited_branch_count", "inherited_branch_weighted_type_count", "inherited_union_type_count",
        "omitted_all_zero_joint_leaf_count", "retained_union_type_count", "retained_leaf_weighted_type_count",
        "rational_witness_count", "farkas_certificate_count", "strict_same_sign_norm_certificate_count", "linear_programs_run_count"]})
    identity_fields = ["inherited_branch_index", "support_case_index", "family", "source_file", "source_sha256", "projection_joint_class_index"]
    leaf_identity = []
    for i in sorted(expected):
        row, screened_row, meta, prior = saved[i], screened[i], factor_rows[i], support_rows[i]
        assert row["complete"] is True and screened_row["complete"] is True and prior["complete"] is True
        assert prior["parent_excluded"] is False and prior["ordinary_support_excluded"] is False
        for obj in [screened_row, meta, prior]:
            for name in ["ordinary_record_file", "ordinary_record_sha256"]:
                assert obj[name] == row[name]
        ordinary = ordinary_identity(inputs, baseline, i, row["ordinary_record_file"], row["ordinary_record_sha256"])
        assert row["ordinary_deck_size"] == meta["deletion_deck_size"] == ordinary["deck_size"]
        assert row["minimal_polynomial_descending"] == screened_row["minimal_polynomial_descending"] == meta["minimal_polynomial_descending"]
        assert row["rebuilt_full_target_descending"] == screened_row["rebuilt_full_ordinary_target_descending"]
        assert row["first_three_ordinary_rows_universal_verified"] is True and screened_row["first_three_ordinary_rows_universal_verified"] is True
        factor = row["quadratic_factor"]
        assert factor == screened_row["quadratic_factor"]
        indices = [j for j, f in enumerate(meta["factor"]) if f["degree"] == 2 and f["multiplicity"] == 1]
        assert [f["factor_index_in_metadata"] for f in factor] == indices
        for f, j in zip(factor, indices):
            assert all(f[k] == v for k, v in meta["factor"][j].items()) and f["simple"] is True
        count["quadratic_factor_count"] += len(factor)
        assert prior["case"][0]["family"] == "ordinary"
        assert prior["case"][0]["allowed_deletion_index"] == list(range(ordinary["deck_size"]))
        assert len(prior["case"]) - 1 == prior["projection_branch_count"]
        incoming, rejected = [], []
        for case_index, case in enumerate(prior["case"][1:], 1):
            assert case["family"] == "rank_one"
            label = {"support_case_index": case_index, "family": case["family"], "source_file": case["source_file"],
                     "projection_joint_class_index": case["joint_class_index"]}
            if case["excluded"]:
                rejected.append(label)
            else:
                incoming.append((label, case))
        assert row["support_rejected_branch"] == rejected
        assert len(incoming) == len(row["branch"]) == len(screened_row["branch"])
        count["support_rejected_branch_count"] += len(rejected)
        before, after = set(), set()
        parent_primal = 0
        for compact, ((label, case), branch, screened_branch) in enumerate(zip(incoming, row["branch"], screened_row["branch"])):
            assert all(branch[k] == v for k, v in label.items()) and branch["inherited_branch_index"] == compact
            name, digest = branch["source_file"], branch["source_sha256"]
            assert support["input_sha256"][name] == baseline["base"]["input_sha256"][name] == digest
            inputs.check(name, digest)
            wrapper = inputs.json(name)
            if isinstance(wrapper["candidate"], list):
                assert wrapper["assessment_complete"] is True
                old = by_id(wrapper["candidate"])[i]
            else:
                assert wrapper["complete"] is True and wrapper["source_id"] == i
                old = wrapper["candidate"]
            assert old["source_id"] == i and old["excluded"] is False
            assert old["record_file"] == row["ordinary_record_file"] and old["record_sha256"] == row["ordinary_record_sha256"]
            assert old["minimal_polynomial_descending"] == row["minimal_polynomial_descending"]
            assert branch["ordinary_path_sha_and_ordered_columns_verified"] is True
            old_joint = old["joint_class"][branch["projection_joint_class_index"]]
            allowed = unique(branch["allowed_deletion_index"])
            assert branch["allowed_deletion_index"] == case["allowed_deletion_index"] == old_joint["allowed_deletion_index"] == sorted(allowed)
            assert allowed and allowed <= set(range(ordinary["deck_size"]))
            assert branch["inherited_configuration"] == old_joint["configuration"] and old_joint["configuration"]["status"] == "rationally feasible"
            identity = {k: branch[k] for k in identity_fields}
            assert screened_branch["inherited_projection_identity"] == identity
            assert screened_branch["before_field_allowed_deletion_index"] == sorted(allowed)
            parts = branch["factor_partition"]
            assert len(parts) == len(factor)
            for position, (part, f) in enumerate(zip(parts, factor)):
                assert part["factor_position"] == position and part["factor_polynomial_descending"] == f["polynomial_descending"]
                assert part["projection_weights_positive_at_both_embeddings_verified"] is True
                zero, positive = unique(part["zero_deletion_index"]), unique(part["positive_deletion_index"])
                assert zero | positive == allowed and not zero & positive
                seen = set()
                for class_index, group in enumerate(part["class"]):
                    assert group["class_index"] == class_index
                    group_positive = unique(group["positive_deletion_index"])
                    assert group_positive and not seen & group_positive and group_positive <= positive
                    assert group["representative_deletion_index"] in group_positive
                    assert group["allowed_deletion_index"] == sorted(zero | group_positive)
                    assert set(map(int, group["beta_ascending"])) == zero | group_positive
                    seen |= group_positive
                assert seen == positive
                count["field_class_count"] += len(part["class"])
                count["zero_factor_type_count"] += len(zero)
                count["factor_and_branch_weighted_type_count"] += len(allowed)
                count["square_comparison_count"] += len(part["comparison"])
                count["positive_square_certificate_count"] += sum(c["is_square_in_field"] for c in part["comparison"])
                count["negative_square_certificate_count"] += sum(not c["is_square_in_field"] for c in part["comparison"])
            expected_joint, omitted = [], []
            for choices in product(*(range(len(part["class"])) for part in parts)):
                domain = set(allowed)
                for part, choice in zip(parts, choices):
                    domain &= unique(part["class"][choice]["allowed_deletion_index"])
                missing = [j for j, part in enumerate(parts) if not domain & set(part["positive_deletion_index"])]
                leaf = {"field_class_index_by_factor": list(choices), "allowed_deletion_index": sorted(domain)}
                if missing:
                    leaf.update({"all_zero_factor_position": missing,
                                 "reason": "The full ordinary target reduces to nonzero m-prime modulo each selected simple factor"})
                    omitted.append(leaf)
                else:
                    expected_joint.append(leaf)
            assert branch["joint_class"] == expected_joint and branch["omitted_joint_class"] == omitted
            assert screened_branch["omitted_all_zero_joint_class"] == omitted
            assert len(screened_branch["leaf"]) == len(expected_joint)
            branch_primal = 0
            for joint_index, (leaf, label) in enumerate(zip(screened_branch["leaf"], expected_joint)):
                assert leaf["joint_leaf_index"] == joint_index and all(leaf[k] == v for k, v in label.items())
                domain = label["allowed_deletion_index"]
                assert len(leaf["factor_frame"]) == len(parts)
                for position, frame_factor in enumerate(leaf["factor_frame"]):
                    choice = label["field_class_index_by_factor"][position]
                    group = parts[position]["class"][choice]
                    assert frame_factor["factor_position"] == position and frame_factor["field_class_index"] == choice
                    assert frame_factor["factor_index_in_metadata"] == factor[position]["factor_index_in_metadata"]
                    assert frame_factor["factor_polynomial_descending"] == factor[position]["polynomial_descending"]
                    assert frame_factor["representative_deletion_index"] == group["representative_deletion_index"]
                    assert frame_factor["beta_ascending"] == {str(j): group["beta_ascending"][str(j)] for j in domain}
                rows = len(row["minimal_polynomial_descending"]) - 1 + len(parts)
                assert len(leaf["full_target"]) == rows and len(leaf["full_column_by_allowed_index"]) == len(domain)
                assert all(len(column) == rows for column in leaf["full_column_by_allowed_index"])
                status = leaf["configuration"]["status"]
                assert status in ["infeasible", "rationally feasible"]
                if status == "rationally feasible":
                    branch_primal += 1
                    after.update(domain)
                    count["retained_leaf_weighted_type_count"] += len(domain)
                    count["rational_witness_count"] += 1
                else:
                    count["farkas_certificate_count"] += 1
                count["joint_leaf_count"] += 1
                count["allowed_column_count"] += len(domain)
                count["norm_frame_row_count"] += len(parts)
                assert leaf["certificate_method"] in ["strict_same_sign_norm", "exact_phase_one"]
                assert leaf["certificate_method"] != "strict_same_sign_norm" or status == "infeasible"
                count["strict_same_sign_norm_certificate_count"] += leaf["certificate_method"] == "strict_same_sign_norm"
                count["linear_programs_run_count"] += leaf["certificate_method"] == "exact_phase_one"
                leaf_identity.append({"source_id": i, **identity, "joint_leaf_index": joint_index, **label, "status": status})
            assert screened_branch["excluded"] == (branch_primal == 0)
            parent_primal += branch_primal
            before.update(allowed)
            count["inherited_branch_count"] += 1
            count["inherited_branch_weighted_type_count"] += len(allowed)
            count["omitted_all_zero_joint_leaf_count"] += len(omitted)
        assert row["inherited_union_deletion_index"] == screened_row["inherited_union_deletion_index"] == sorted(before)
        assert screened_row["retained_union_deletion_index"] == sorted(after)
        assert screened_row["excluded"] == (parent_primal == 0) == (i in excluded)
        count["inherited_union_type_count"] += len(before)
        count["retained_union_type_count"] += len(after)
    for local, stored in {"quadratic_factor_count": "completed_quadratic_factor_count", "joint_leaf_count": "joint_leaf_count_before_lp",
                           "allowed_column_count": "joint_leaf_weighted_type_count_before_lp"}.items():
        assert profile[stored] == count[local]
    for local, stored in {"joint_leaf_count": "completed_joint_leaf_count", "allowed_column_count": "completed_allowed_column_count",
                           "norm_frame_row_count": "completed_norm_frame_row_count"}.items():
        assert frame[stored] == count[local]
    for name in ["inherited_branch_count", "inherited_union_type_count", "inherited_branch_weighted_type_count",
                 "factor_and_branch_weighted_type_count", "field_class_count", "omitted_all_zero_joint_leaf_count",
                 "square_comparison_count", "positive_square_certificate_count", "negative_square_certificate_count", "zero_factor_type_count", "support_rejected_branch_count"]:
        assert profile[name] == count[name]
    for name in ["retained_union_type_count", "retained_leaf_weighted_type_count", "rational_witness_count", "farkas_certificate_count", "strict_same_sign_norm_certificate_count", "linear_programs_run_count"]:
        assert frame[name] == count[name]
    check_chunk_audit(inputs, profile, frame, audit, expected, leaf_identity, prefix)
    return {"source_file": FRAME, "audit_file": QUADRATIC_AUDIT, "selected": expected, "completed": expected,
            "excluded": excluded, "retained": retained, "metadata": screened, "leaf_identity": leaf_identity,
            "profile": profile, "frame": frame, "audit": audit,
            "coverage": {"parent_count": len(expected), "fractional_rational_witness_count": audit["fractional_rational_witness_count"], **dict(count)}}


def check_quadratic_extension(inputs, baseline):
    metadata = by_id(inputs.json("spectral_resultant_squareclass_profile.json")["candidate"])
    domain = {i for i in baseline["remaining"] if metadata[i]["has_simple_integer_root"]
              and metadata[i]["has_simple_quadratic_factor"] and not metadata[i]["has_simple_factor_of_degree_at_least_three"]}
    assert domain == QUADRATIC_EXCLUDED | {102, 129} | QUADRATIC_PENDING and len(domain) == 28
    assert domain <= baseline["simple"]
    chunks, completed, raw, retained, parent, leaves = {}, set(), set(), set(), {}, []
    parent_source_file = {}
    total = Counter()
    previous = None
    for prefix, order in CHUNK_ORDER.items():
        chunk = check_chunk(inputs, baseline, prefix, order, domain)
        assert not completed & chunk["selected"]
        profile, frame, audit = chunk["profile"], chunk["frame"], chunk["audit"]
        if previous is not None:
            old_prefix, old_profile = previous
            assert profile["preceding_profile_file"] == old_prefix + "_profile.json"
            inputs.check(profile["preceding_profile_file"], profile["preceding_profile_sha256"])
            assert profile["preceding_completed_source_id"] == audit["preceding_completed_source_id"] == old_profile.get("collection_completed_source_id", old_profile["completed_source_id"])
            assert profile["preceding_profile_recomputed"] is False and frame["preceding_profile_recomputed"] is False
            assert audit["preceding_mathematical_certificates_reverified"] is False
            earlier = audit["preceding_artifact_sha256"]
            assert set(earlier) == {old_prefix + suffix for suffix in ["_profile.py", "_profile.json", "_frame.py", "_frame.json", "_audit.py", "_audit.json"]}
            inputs.check_map(earlier)
            if "first_slice_artifact_sha256" in audit:
                first = audit["first_slice_artifact_sha256"]
                assert set(first) == {QUAD + suffix for suffix in ["_profile.py", "_profile.json", "_frame.py", "_frame.json", "_audit.py", "_audit.json"]}
                inputs.check_map(first)
        completed |= chunk["selected"]
        if previous is not None:
            assert profile["collection_completed_source_id"] == audit["collection_completed_source_id"] == frame["classification_collection_completed_source_id"] == sorted(completed)
            assert profile["collection_pending_source_id"] == audit["collection_pending_source_id"] == frame["classification_collection_pending_source_id"] == sorted(domain - completed)
            assert profile["collection_classification_complete"] is False and audit["collection_classification_complete"] is False
        previous = prefix, profile
        raw |= chunk["excluded"]
        retained |= chunk["retained"]
        parent.update(chunk["metadata"])
        parent_source_file.update({i: chunk["source_file"] for i in chunk["completed"]})
        leaves.extend({"chunk_prefix": prefix, **leaf} for leaf in chunk["leaf_identity"])
        total.update(chunk["coverage"])
        chunks[prefix] = {"profile_file": prefix + "_profile.json", "source_file": prefix + "_frame.json", "audit_file": prefix + "_audit.json",
            "selected_source_id": order, "completed_source_id": order, "pending_source_id": [],
            "excluded_source_id": sorted(chunk["excluded"]), "retained_source_id": sorted(chunk["retained"]),
            "assessment_complete": True, "independent_audit_complete": True,
            "producer_independent_audit_complete_at_write": False, **chunk["coverage"]}
    pending = domain - completed
    assert completed == QUADRATIC_EXCLUDED | {102, 129} and raw == QUADRATIC_EXCLUDED and retained == {102, 129}
    assert pending == QUADRATIC_PENDING and len(completed) == 15 and len(pending) == 13
    expected = {"parent_count": 15, "fractional_rational_witness_count": 1, "quadratic_factor_count": 15,
        "support_rejected_branch_count": 2, "field_class_count": 568, "zero_factor_type_count": 1,
        "factor_and_branch_weighted_type_count": 786, "square_comparison_count": 11162,
        "positive_square_certificate_count": 217, "negative_square_certificate_count": 10945,
        "joint_leaf_count": 568, "allowed_column_count": 835, "norm_frame_row_count": 568,
        "inherited_branch_count": 20, "inherited_branch_weighted_type_count": 786, "inherited_union_type_count": 707,
        "omitted_all_zero_joint_leaf_count": 0, "retained_union_type_count": 16, "retained_leaf_weighted_type_count": 16,
        "rational_witness_count": 2, "farkas_certificate_count": 566, "strict_same_sign_norm_certificate_count": 469,
        "linear_programs_run_count": 99}
    assert dict(total) == expected
    tail_profile = inputs.json(QUAD + "_tail_profile.json")
    zero = []
    for row in tail_profile["candidate"]:
        for branch in row["branch"]:
            for part in branch["factor_partition"]:
                for index in part["zero_deletion_index"]:
                    assert all(group["beta_ascending"][str(index)] == ["0", "0"] and index in group["allowed_deletion_index"] for group in part["class"])
                    zero.append({"source_id": row["source_id"], "inherited_branch_index": branch["inherited_branch_index"],
                                 "factor_position": part["factor_position"], "deletion_index": index, "field_class_occurrence_count": len(part["class"])})
    assert zero == [{"source_id": 64, "inherited_branch_index": 0, "factor_position": 0, "deletion_index": 139, "field_class_occurrence_count": 50}]
    return {"selected": domain, "completed": completed, "pending": pending, "excluded": raw, "retained": retained,
        "source_file": QUAD + "_profile.md", "metadata": parent, "parent_source_file": parent_source_file,
        "coverage": {"source_file": QUAD + "_profile.md", "audit_file": [prefix + "_audit.json" for prefix in CHUNK_ORDER],
            "selected_source_id": sorted(domain), "completed_source_id": sorted(completed), "pending_source_id": sorted(pending),
            "excluded_source_id": sorted(raw), "retained_source_id": sorted(retained), "assessment_complete": False,
            "independent_audit_complete": False, "completed_scope_assessment_complete": True,
            "completed_scope_independent_audit_complete": True, "all_selected_parents_audited": False,
            "all_completed_parents_independently_audited": True, "selected_parent_count": 28, "pending_parent_count": 13,
            "chunk": chunks, "verified_leaf_identity": leaves, "zero_wildcard": zero, **dict(total)}}


def check_pair_capacity(inputs, baseline):
    data, audit = [inputs.json(PAIR + suffix) for suffix in [".json", "_numeric_audit.json"]]
    frame_prefix = "spectral_number_field_projection_frame_extension"
    frame, frame_audit = [inputs.json(frame_prefix + suffix) for suffix in [".json", "_audit.json"]]
    cross_prefix = "spectral_number_field_cross_factor"
    cross, cross_audit = [inputs.json(cross_prefix + suffix) for suffix in [".json", "_audit.json"]]
    assert 120 in baseline["remaining"] & baseline["simple"]
    flags(frame, ["assessment_complete"])
    flags(frame_audit, ["audit_complete", "all_selected_parents_audited", "complete_frozen_incoming_scope_verified"])
    prior, prior_audit = by_id(frame["candidate"])[120], by_id(frame_audit["candidate"])[120]
    assert prior["complete"] is True and prior_audit["audit_complete"] is True
    assert prior["excluded"] is False and prior_audit["excluded"] is False
    ordinary_identity(inputs, baseline, 120, prior["ordinary_record_file"], prior["ordinary_record_sha256"])
    assert len(prior["branch"]) == len(prior_audit["branch"]) == 1
    branch, branch_audit = prior["branch"][0], prior_audit["branch"][0]
    label = {"norm_joint_class_index": 0, "number_field_class_index": 0,
        "inherited_projection_identity": {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one",
            "source_file": "spectral_rank_one_odd.json", "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
            "projection_joint_class_index": 0}, "allowed_deletion_index": [0, 11, 26, 71, 215, 295]}
    for obj in [branch, branch_audit, data]:
        assert all(obj[k] == v for k, v in label.items())
    assert branch["configuration"]["status"] == branch_audit["configuration"]["status"] == "rationally feasible"
    assert prior["retained_union_deletion_index"] == label["allowed_deletion_index"]
    assert cross["assessment_complete"] is True and cross_audit["audit_complete"] is True
    assert cross["source120_retained"] is True and cross["orthogonality"]["excluded"] is False
    assert cross_audit["source120"]["source_excluded_by_this_test"] is False
    assert cross["new_excluded_parent_source_id"] == cross_audit["new_excluded_parent_source_id"] == []
    for name, obj, field in [(cross_prefix + ".py", cross, "producer_sha256"), (cross_prefix + "_audit.py", cross_audit, "auditor_sha256")]:
        inputs.check(name, obj[field])
    inputs.check_map(cross["input_sha256"])
    inputs.check_map(cross_audit["verified_input_sha256"])
    orthogonal, checked_orthogonal = cross["orthogonality"], cross_audit["source120"]
    for obj in [orthogonal, checked_orthogonal]:
        assert obj["source_id"] == 120 and all(obj[k] == v for k, v in label.items())
        assert obj["unique_count_in_allowed_order"] == [14, 29, 9, 4, 3, 0]
    flags(data, ["preflight_complete", "all_retained_source120_frame_leaves_covered",
        "count_gram_equals_frozen_trace_form_inverse", "source120_pair_capacity_contradiction_verified", "source120_excluded"])
    assert data["source_id"] == 120 and data["failure"] is None and data["independent_numeric_audit_complete"] is False
    assert data["canonical_exclusion_updated"] is False
    assert data["unique_count_in_allowed_order"] == orthogonal["unique_count_in_allowed_order"]
    assert data["full_count_coefficient_rank"] == data["full_count_augmented_rank"] == orthogonal["count_coefficient_rank"] == 6
    assert data["full_count_affine_dimension"] == orthogonal["count_affine_dimension"] == checked_orthogonal["full_count_system"]["affine_solution_dimension"] == 0
    assert data["full_count_column_by_allowed_index"] == orthogonal["full_ordinary_plus_frame_column_by_allowed_index"] == checked_orthogonal["full_count_column_in_allowed_order"]
    assert data["full_count_target"] == list(map(str, orthogonal["full_ordinary_plus_frame_target"]))
    assert data["present_deletion_index"] == [0, 11, 26, 71, 215] and data["present_count"] == [14, 29, 9, 4, 3]
    assert data["absent_deletion_index"] == [295]
    assert data["factor_polynomial_descending"] == prior["factor_polynomial_descending"] == [1, -38, 455, -1658]
    assert data["minimal_polynomial_descending"] == prior["minimal_polynomial_descending"]
    assert data["beta_ascending_in_allowed_order"] == orthogonal["beta_ascending_in_allowed_order"]
    assert data["beta_ascending_in_allowed_order"] == [branch["beta_ascending"][str(i)] for i in label["allowed_deletion_index"]]
    assert data["characteristic_factor_multiplicity"] == {"x+5": 41, "x-11": 14, "x-13": 1, "q": 1}
    certificate = data["capacity_certificate"]
    assert certificate == {"deletion_index": 71, "required_occurrence_count": 4, "permitted_pair_relative_sign_product": [-1],
        "relative_sign_alphabet": [-1, 1], "maximum_compatible_occurrence_count": 2,
        "justification": "Three vertices with two signs contain a same-sign pair, whose sign product +1 is forbidden", "uses_prior_zero_signed_sum": False}
    present = data["present_deletion_index"]
    pairs = [[left, right] for j, left in enumerate(present) for right in present[j:]]
    assert [pair["type_pair"] for pair in data["pair"]] == pairs and len(pairs) == data["actual_type_pair_count"] == 15
    assert sum(len(pair["case"]) for pair in data["pair"]) == data["local_sign_case_count"] == 36
    special = next(pair for pair in data["pair"] if pair["type_pair"] == [71, 71])
    assert special["permitted_seidel_sign"] == [1] and special["permitted_relative_sign_product"] == [-1]
    assert [(case["seidel_sign"], case["relative_sign_product"]) for case in special["case"] if case["permitted"]] == [(1, -1)]
    assert special["weighted_cubic_entry"] == "12/5"
    assert data["E13_diagonal_in_present_order"][present.index(71)] == "1/18"
    assert data["E11_diagonal_in_present_order"][present.index(71)] == "1/10"
    inputs.check(PAIR + ".py", data["producer_sha256"])
    inputs.check_map(data["input_sha256"])
    flags(audit, ["audit_complete", "independent_arithmetic_pass", "complete_source120_leaf_coverage_verified",
        "full_count_uniqueness_reverified", "full_minimal_derivative_newton_trace_reconstruction_verified",
        "normalized_rational_projector_diagonal_reverified", "all_15_actual_type_pairs_and_36_sign_cases_verified",
        "type71_four_case_exhaustion_verified", "source120_whole_parent_contradiction"])
    assert audit["failure"] is None and audit["source_id"] == 120
    assert audit["norm_joint_class_index"] == audit["number_field_class_index"] == 0
    assert audit["expected_producer_sha256"] == data["producer_sha256"]
    inputs.check(PAIR + ".json", audit["expected_output_sha256"])
    inputs.check(PAIR + "_numeric_audit.py", audit["auditor_sha256"])
    inputs.check_map(audit["verified_input_sha256"])
    assert all(audit["verified_input_sha256"][name] == digest for name, digest in data["input_sha256"].items())
    rebuilt = audit["reconstruction"]
    assert all(rebuilt[k] == v for k, v in label.items()) and rebuilt["complete_parent_frame_leaf_count"] == 1
    assert rebuilt["unique_count_in_allowed_order"] == data["unique_count_in_allowed_order"]
    assert rebuilt["present_deletion_index"] == present and rebuilt["count_in_present_order"] == data["present_count"]
    assert rebuilt["full_count_system"]["affine_solution_dimension"] == 0
    assert rebuilt["type71_contradiction"] == {"occurrence_count": 4, "weighted_cubic_diagonal": "12/5", "E13_diagonal": "1/18",
        "E11_diagonal": "1/10", "only_permitted_sign_pair": [1, -1], "maximum_vertices_with_pairwise_opposite_sign": 2,
        "three_pair_relative_sign_product_required": -1, "three_pair_relative_sign_product_for_actual_vertex_signs": 1,
        "conclusion": "Four required type71 vertices cannot have pairwise opposite two-valued rank-one signs"}
    assert [pair["type_pair"] for pair in rebuilt["pair"]] == pairs
    assert rebuilt["actual_type_pair_count"] == 15 and rebuilt["individual_sign_case_count"] == 36
    verified_leaf = {"source_id": 120, **label, "unique_count_in_allowed_order": data["unique_count_in_allowed_order"],
                     "excluded": True, "capacity_certificate": certificate}
    return {"selected": {120}, "completed": {120}, "pending": set(), "excluded": {120}, "retained": set(),
        "source_file": PAIR + ".json", "metadata": {120: {"retained_union_deletion_index": []}}, "parent_source_file": {120: PAIR + ".json"},
        "coverage": {"source_file": PAIR + ".json", "audit_file": PAIR + "_numeric_audit.json", "selected_source_id": [120],
            "completed_source_id": [120], "pending_source_id": [], "excluded_source_id": [120], "retained_source_id": [],
            "assessment_complete": True, "independent_audit_complete": True, "producer_independent_audit_complete_at_write": False,
            "parent_count": 1, "incoming_field_leaf_count": 1, "present_type_count": 5, "actual_type_pair_count": 15,
            "local_sign_case_count": 36, "verified_leaf_identity": [verified_leaf], "whole_parent_excluded": True}}


def combine(baseline, families, baseline_audit_sha256):
    raw = {name: family["excluded"] for name, family in families.items()}
    raw_union = set.union(*raw.values())
    assert raw == {QUADRATIC_METHOD: QUADRATIC_EXCLUDED, PAIR_METHOD: {120}}
    assert raw_union <= baseline["remaining"] and len(raw_union) == sum(map(len, raw.values())) == 14
    selected = set.union(*(family["selected"] for family in families.values()))
    completed = set.union(*(family["completed"] for family in families.values()))
    pending = set.union(*(family["pending"] for family in families.values()))
    assert selected <= baseline["remaining"] and len(selected) == 29 and len(completed) == 16
    assert pending == QUADRATIC_PENDING and not pending & completed and pending | completed == selected
    assigned, remaining = baseline["excluded"] | raw_union, baseline["remaining"] - raw_union
    assert len(assigned) == 1682 and len(remaining) == 36
    assert len(remaining & baseline["simple"]) == 26 and len(remaining & baseline["no_simple"]) == 10
    assert len(remaining & baseline["high_only"]) == 1 and len((remaining & baseline["no_simple"]) - baseline["high_only"]) == 9
    assert pending <= remaining
    methods = {name: set(ids) for name, ids in baseline["methods"].items()}
    assert not set(METHOD) & set(methods)
    methods.update(raw)
    assert set.union(*methods.values()) == assigned and sum(map(len, methods.values())) == len(assigned)
    candidate = []
    for i in sorted(baseline["all_id"]):
        row = dict(baseline["rows"][i])
        row["previous_summary_file"] = BASE
        row["previous_summary_status"] = row["status"]
        row["previous_new_parent_exclusion_evidence"] = row.get("new_parent_exclusion_evidence", [])
        row["exclusion_method"] = [name for name, ids in methods.items() if i in ids]
        row["new_parent_exclusion_evidence"] = [name for name in METHOD if i in raw[name]]
        row["new_evidence_repeats_baseline_exclusion"] = False
        row["status"] = "excluded" if i in assigned else "ordinary-feasible"
        row["remain"] = i in remaining
        for name, family in families.items():
            row[name + "_status"] = ("excluded" if i in family["excluded"] else "retained" if i in family["completed"]
                else "pending-unexamined" if i in family["pending"] else "outside-selected-scope")
            row[name + "_parent_complete"] = i in family["completed"]
            row[name + "_parent_independently_audited"] = i in family["completed"]
            row[name + "_pending"] = i in family["pending"]
            if i in family["completed"]:
                row[name + "_source_file"] = family["parent_source_file"][i]
                row[name + "_retained_union_deletion_index"] = family["metadata"][i]["retained_union_deletion_index"]
        candidate.append(row)
    return {"format_version": 1, "frozen_batch": "B23", "summary_complete": True,
        "source_file": SOURCE, "source_sha256": SOURCE_SHA, "source_enumeration_complete": True, "source_count": 1718,
        "baseline_summary_file": BASE, "baseline_summary_sha256": BASE_SHA,
        "baseline_audit_file": BASE_AUDIT, "baseline_audit_sha256": baseline_audit_sha256,
        "previous_fifty_four_summary_files_unchanged": True, "baseline_excluded_count": 1668, "baseline_remaining_count": 50,
        "new_method_priority_order": METHOD, "new_excluded_source_id": sorted(raw_union), "new_excluded_count": 14,
        "raw_new_evidence_source_id": {name: sorted(ids) for name, ids in raw.items()},
        "new_method_source_id": {name: sorted(ids) for name, ids in raw.items()},
        "new_evidence_raw_exclusion_count": 14, "new_evidence_union_count": 14, "new_evidence_duplicate_count": 0,
        "new_evidence_overlap_source_id": {}, "new_evidence_already_excluded_source_id": [], "new_evidence_already_excluded_count": 0,
        "selected_evidence_already_excluded_source_id": [], "selected_evidence_already_excluded_count": 0,
        "new_evidence_completed_source_id": sorted(completed), "new_evidence_completed_parent_count": 16,
        "new_evidence_pending_source_id": sorted(pending), "new_evidence_pending_parent_count": 13,
        "all_selected_new_evidence_parents_examined": False,
        "deduplication_rule": "Thirteen fully audited quadratic-extension parents and source120 are distinct final-B22 survivors; thirteen unexamined R1 parents stay pending",
        "exclusion_method_count": {name: len(ids) for name, ids in methods.items()},
        "method_source_id": {name: sorted(ids) for name, ids in methods.items()},
        "unconditional_excluded_count": 1682, "remaining_count": 36, "remaining_ordinary_feasible_count": 36, "ordinary_pending_count": 0,
        "ordinary_completed_count": 1214, "ordinary_excluded_count": 572, "ordinary_rationally_feasible_count": 642,
        "deletion_complete": False, "admissible_deletion_complete": True,
        "simple_integer_classification_domain_count": 642, "simple_integer_spectrum_count": 289, "no_simple_integer_spectrum_count": 353,
        "remaining_simple_integer_count": 26, "remaining_no_simple_integer_count": 10,
        "profile_high_degree_only_source_id": sorted(baseline["high_only"]),
        "remaining_high_degree_only_count": 1, "remaining_no_simple_integer_with_simple_quadratic_count": 9,
        "inherited_simple_integer_classification_recomputed": False, "conditional_geometric_cases_counted_as_new_spectra": False,
        "lp_or_old_mathematical_verification_rerun": False, "matrix_existence_status": "unsolved",
        "status_count": dict(sorted(Counter(row["status"] for row in candidate).items())),
        "excluded_source_id": sorted(assigned), "remaining_source_id": sorted(remaining), "candidate": candidate}


def assess(inputs, final_evidence, baseline_audit_sha256):
    required = {QUAD + ".py", QUAD + "_profile.md"}
    for prefix in CHUNK_ORDER:
        required.update(prefix + suffix for suffix in ["_profile.py", "_profile.json", "_frame.py", "_frame.json", "_audit.py", "_audit.json"])
    required.update(PAIR + suffix for suffix in [".py", ".json", ".md", "_audit.md", "_numeric_audit.py", "_numeric_audit.json"])
    assert set(final_evidence) == required and len(required) == 26
    assert set(REFERENCED_PROOF_SHA256) == {"spectral_number_field_cross_factor.md", "spectral_number_field_cross_factor_preflight.md"}
    baseline = load_baseline(inputs, baseline_audit_sha256)
    inputs.check_map(final_evidence)
    inputs.check_map(REFERENCED_PROOF_SHA256)
    families = {QUADRATIC_METHOD: check_quadratic_extension(inputs, baseline), PAIR_METHOD: check_pair_capacity(inputs, baseline)}
    result = combine(baseline, families, baseline_audit_sha256)
    result.update({"scope": "B23 fixed union: final B22 plus three complete R1 quadratic slices with thirteen further parents pending, and the complete source120 pair-capacity obstruction",
        "fixed_new_evidence_file_sha256": dict(sorted(final_evidence.items())),
        "referenced_proof_file_sha256": dict(sorted(REFERENCED_PROOF_SHA256.items())),
        "family_coverage": {name: family["coverage"] for name, family in families.items()},
        "whole_parent_completion_gate": "Each counted quadratic parent has all inherited branches and all field leaves independently audited; source120 has its sole retained frame leaf independently closed by required count four versus pair capacity two",
        "partial_family_completion_rule": "The R1 domain has28 parents:15 fully audited and13 unexamined; local chunk completion never implies full-domain completion or retention of pending parents",
        "excluded_from_union_scope": ["conditional K2 and K3 geometry", "source146 single-leaf integrality closure",
            "source120 and source235 orthogonality tests as standalone exclusions", "source676 structural restrictions", "later B24 evidence"],
        "limitation": "Surviving rational counts and projected frames do not establish integer multiplicities, compatible signs or Seidel matrices."})
    return result, baseline["snapshot"]


def markdown(result):
    methods = "\n".join(f"| `{name}` | {count} |" for name, count in result["exclusion_method_count"].items())
    hashes = "\n".join(f"| `{name}` | `{result['input_sha256'][name]}` |" for name in TOP_INPUT)
    pending = ",".join(map(str, sorted(QUADRATIC_PENDING)))
    return f"""# 一维投影二次域扩展与配对容量的冻结谱排除联合

## 结果

本记录固定 **B23** 的完整1718谱源，继承B22的 **1668** 项排除。三批一维投影二次域扩展新增13个完整父谱排除，source 120的配对容量矛盾再新增1个；两路无重叠。共排除 **1682** 谱，剩余 **36 = 26 含简单整数根 + 10 无简单整数根** 谱。

| 排除方法 | 唯一归属谱数 |
| --- | ---: |
{methods}

完整逐谱系数键、当前状态、待办状态与历史证据见 [{PREFIX}.json]({PREFIX}.json)。历史九批共五十四份summary文件保持原字节，普通有理谱的289/353简单整数根分类沿已审来源继承，没有重算。

## 二次域扩展的已审范围与待办

[一维投影二次域扩展](spectral_quadratic_field_extension_profile.md) 的完整选择域为28父谱。本批三个独立冻结分片分别完成9、3、3父，共 **15父、15个简单二次因子、20个保留继承分支和2个既有支撑拒绝分支**。各分片生产与独审均完整；剩余 **13父尚未检查**。

| 分片 | 完成父谱 | 联合叶 | 按叶列使用数 | Farkas证书 | 有理见证 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 首片 | 9 | 194 | 260 | 193 | 1 |
| next | 3 | 186 | 221 | 186 | 0 |
| tail | 3 | 188 | 354 | 187 | 1 |
| 合计 | 15 | 568 | 835 | 566 | 2 |

本路排除 **`[29,45,56,64,98,99,106,116,128,189,231,281,1024]`**，保留 **source 102、129**。全部已完成父谱的备选分支和568个联合叶均单独核对，不能把逐父允许域并集用作叶的可行性域。

未检查父谱为 **`[{pending}]`**。它们继续属于当前存留谱，但没有本次扩展的通过结论。JSON明确区分全域 `selected=28 / completed=15 / pending=13` 与三片的局部完成状态；全域 `assessment_complete=false`、`independent_audit_complete=false`，仅已完成范围的相应标志为true。逐谱待办项标为 `pending-unexamined`，不标为本路保留或已完成。

已完成范围的输入类型逐父并集为707，按原分支带重为786，按联合叶带重为835。唯一零因子类型是source 64的删除索引139；其零坐标进入该因子的全部50个域类，使tail的原分支带重305增为联合叶带重354。这是完整域覆盖的必要重复，未形成新类型或额外父谱。

三份独审验证保存的11162次平方类决定，含217份正证书、10945份负证书；568个新增范数行形成566份Farkas证书和2份有理见证。Farkas中469份来自严格同号范数，其余条件由99次精确Phase I调用处理；有理见证中1份含非整数计数，2份均通过完整二乘二帧重建。本路保留域逐父并集与按保留叶带重均为16。本汇总仅核对这些冻结证据的哈希、身份、覆盖与集合，不重算平方类、LP或数学证书。

## Source 120的完整父谱排除

[配对容量障碍](spectral_number_field_pair_support_preflight.md) 及其独立理论、数值审计关闭source 120的唯一旧可行帧叶：norm class 0、field class 0、紧凑继承分支0、原支撑case 1、一维投影来源 `spectral_rank_one_odd.json` 的joint class 0。

完整普通删除加帧方程在允许类型 `[0,11,26,71,215,295]` 上唯一确定计数 `[14,29,9,4,3,0]`，因此类型71必须出现4次。固定三次数域坐标后，同类型两个不同坐标的加权三次投影项为12/5；13谱投影对角为1/18，11谱投影对角为1/10。13特征向量仍保留每个坐标各自的正负号。对Seidel元符号和两个13坐标的相对符号，11谱投影的正半定二阶条件只允许 `(s,tau)=(1,-1)`。

因此任意两个类型71坐标必须具有相反的13坐标符号；两个符号最多容纳两个这样的坐标，与必须出现4次矛盾。独审重新核对完整计数唯一性、全部15个实际类型对及36个局部符号情形，并确认这一叶覆盖整个尚未排除的source 120。这里没有假定同类型坐标的符号相同。

先前source 120跨因子正交条件的通过结果及source 146的单叶整数性矛盾保留为所需来源依赖，没有作为额外父谱排除计数。本容量证明不使用先前得到的零符号和。

## 去重、输入与重放

新排除 **`[29,45,56,64,98,99,106,116,120,128,189,231,281,1024]`** 全部属于最终B22的50个存留父谱，原始14项即为去重后的14项。二次域扩展唯一归属13父，配对容量唯一归属1父；未检查的13父不进入排除集。

输入快照继承B22的2113项固定输入与普通生产嵌入字节，绑定五十四份历史summary、本批26份最终新证据及跨因子来源的必要依赖。源编号为固定1718多项式列表的一基位置；谱键为完整原始降幂系数紧凑JSON字节的SHA-256。生产JSON保留写出时独审尚未完成的历史标志；本汇总依据随后冻结的独审结果。默认重放读取冻结快照，不跟随后续生产状态。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/{PREFIX}.py
```

| 顶层输入 | SHA-256 |
| --- | --- |
{hashes}

## 语义

普通删除仍有 `admissible_deletion_complete=true`、`deletion_complete=false`：1214个同余适用谱完成，504个同余排除谱没有删除deck。普通删除待办为0；本批另有13个二次域扩展父谱待办，这两个范围不可混同。

无简单整数根的10个存留中，source 256是唯一仅有高次简单因子的谱，其余9个含简单二次因子。条件K2/K3几何、source 676结构条件及后续B24证据不进入本批联合。

**矩阵存在性仍未解决。** 有理计数或投影帧的存留不能替代整数重数、共同符号和Seidel矩阵实现。`summary_complete`只表示本批已冻结证据的联合和范围核对完成，不表示28父的扩展全部完成。
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-input", action="store_true")
    parser.add_argument("--evidence-sha256-file", type=Path)
    parser.add_argument("--baseline-audit-sha256")
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (3, 3))
    snapshot_path = WORK / (PREFIX + "_input.json")
    if args.freeze_input:
        assert not snapshot_path.exists(), "Refusing replacement of a frozen B23 input"
        assert args.evidence_sha256_file is not None and args.baseline_audit_sha256 is not None
        final_evidence = json.loads(args.evidence_sha256_file.read_bytes())
        baseline_audit_sha256 = args.baseline_audit_sha256
        inputs = FrozenInput()
    else:
        inputs = FrozenInput(json.loads(snapshot_path.read_bytes()))
        final_evidence = inputs.snapshot["final_evidence_sha256"]
        baseline_audit_sha256 = inputs.snapshot["baseline_audit_sha256"]
    result, previous_snapshot = assess(inputs, final_evidence, baseline_audit_sha256)
    if args.freeze_input:
        snapshot = {"format_version": 1, "frozen_batch": "B23", "scope": "Final B22 plus three complete R1 quadratic slices and source120 pair capacity; thirteen R1 parents remain pending",
            "baseline_audit_sha256": baseline_audit_sha256, "final_evidence_sha256": dict(sorted(final_evidence.items())),
            "referenced_proof_file_sha256": dict(sorted(REFERENCED_PROOF_SHA256.items())),
            "new_method_priority_order": result["new_method_priority_order"], "embedded_utf8_file": previous_snapshot["embedded_utf8_file"],
            "input_sha256": dict(sorted(inputs.checked_sha256.items())),
            "external_file": sorted(set(inputs.checked_sha256) - set(previous_snapshot["embedded_utf8_file"])),
            "replay_rule": "Frozen ordinary embedded bytes take precedence; every external byte sequence retains its original hash"}
        snapshot_path.write_text(json.dumps(snapshot, indent=2) + "\n")
    else:
        assert inputs.checked_sha256 == inputs.snapshot["input_sha256"]
        assert result["new_method_priority_order"] == inputs.snapshot["new_method_priority_order"]
        assert result["referenced_proof_file_sha256"] == inputs.snapshot["referenced_proof_file_sha256"]
    result["input_snapshot_file"] = snapshot_path.name
    result["input_snapshot_sha256"] = sha(snapshot_path.read_bytes())
    result["summary_script_sha256"] = sha(Path(__file__).read_bytes())
    result["input_sha256"] = dict(sorted(inputs.checked_sha256.items()))
    result["checked_input_file_count"] = len(inputs.checked_sha256)
    (WORK / (PREFIX + ".json")).write_text(json.dumps(result, indent=2) + "\n")
    (WORK / (PREFIX + ".md")).write_text(markdown(result))
    usage = resource.getrusage(resource.RUSAGE_SELF)
    cpu = usage.ru_utime + usage.ru_stime
    assert cpu < 3
    print(json.dumps({"summary_complete": True, "new_excluded_count": 14, "excluded_count": 1682, "remaining_count": 36,
        "remaining_simple_integer_count": 26, "remaining_no_simple_integer_count": 10, "quadratic_extension_pending_parent_count": 13,
        "checked_input_file_count": result["checked_input_file_count"], "cpu_seconds_including_import_before_output": cpu}, indent=2))


if __name__ == "__main__":
    main()
