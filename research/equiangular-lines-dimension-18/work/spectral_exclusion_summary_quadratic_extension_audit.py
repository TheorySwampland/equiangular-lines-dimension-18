"""Independent B23 frozen-hash, partial R1 coverage and parent-union audit.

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
PREFIX = "spectral_exclusion_summary_quadratic_extension"
BASE = "spectral_exclusion_summary_quadratic"
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
BASE_SHA = "5f65bb6830f745428aeb7c10f32fc86efbff472b805c7a91a784b5e524c9cb52"
BASE_INPUT_SHA = "78bfbce1a3f84db585de979452d9a304195098f92fbac35fd5d4c5d8a7cb8507"
BASE_AUDIT_SHA = "e1120f35383e57e7f33b92cfe499882ea820ba2f1d39be2ed8b426227316af2b"
ARTIFACT = {
    PREFIX + ".py": "afd2dd57e4778c39624b36ebcc53d6a0bb7303fac4d75e3b52cae299b1d72a2b",
    PREFIX + ".json": "acb4e5f085de734c0117f0ca129e878bef2d3715cb31bc8c481ae65e0c1853f3",
    PREFIX + "_input.json": "3fff3e7d46d12dac85db45bdc403742232c97d3c0f5887e13cedc068c2e2cc07",
    PREFIX + ".md": "115a3d3681dd1f348c971d3ce9fd5730a0ed873629bb59b7c369f280df30732f",
}
QUAD = "spectral_quadratic_field_extension"
PAIR = "spectral_number_field_pair_support_preflight"
METHOD = ["quadratic_field_norm_frame_extension", "number_field_pair_capacity"]
CHUNK_ORDER = {QUAD: [99, 106, 116, 129, 189, 281, 231, 29, 98],
               QUAD + "_next": [128, 45, 56], QUAD + "_tail": [102, 64, 1024]}
NEW_QUADRATIC = {29, 45, 56, 64, 98, 99, 106, 116, 128, 189, 231, 281, 1024}
PENDING_QUADRATIC = {23, 75, 79, 80, 217, 263, 282, 296, 586, 673, 712, 778, 1042}
IDENTITY = ["inherited_branch_index", "support_case_index", "family", "source_file",
            "source_sha256", "projection_joint_class_index"]
COUNT_NAMES = ["quadratic_factor_count", "support_rejected_branch_count", "field_class_count",
               "zero_factor_type_count", "factor_and_branch_weighted_type_count", "square_comparison_count",
               "positive_square_certificate_count", "negative_square_certificate_count", "joint_leaf_count",
               "allowed_column_count", "norm_frame_row_count", "inherited_branch_count",
               "inherited_branch_weighted_type_count", "inherited_union_type_count",
               "omitted_all_zero_joint_leaf_count", "retained_union_type_count", "retained_leaf_weighted_type_count",
               "rational_witness_count", "farkas_certificate_count", "strict_same_sign_norm_certificate_count",
               "linear_programs_run_count"]
CHUNK_EXPECTED = {
    QUAD: dict(zip(COUNT_NAMES, [9, 0, 194, 0, 260, 2054, 66, 1988, 194, 260, 194, 11, 260, 232, 0, 4, 4, 1, 193, 171, 23])),
    QUAD + "_next": dict(zip(COUNT_NAMES, [3, 0, 186, 0, 221, 3695, 35, 3660, 186, 221, 186, 5, 221, 176, 0, 0, 0, 0, 186, 174, 12])),
    QUAD + "_tail": dict(zip(COUNT_NAMES, [3, 2, 188, 1, 305, 5413, 116, 5297, 188, 354, 188, 4, 305, 299, 0, 12, 12, 1, 187, 124, 64])),
}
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


def chunk(inputs, baseline, before, coefficients, keys, prefix, order, domain):
    profile, frame, audit = [inputs.get(prefix + suffix) for suffix in ("_profile.json", "_frame.json", "_audit.json")]
    factor = inputs.get("spectral_resultant_squareclass_profile.json")
    support = inputs.get("spectral_projection_support.json")
    assert factor["factor_profile_complete"] is True and support["complete"] is True
    for name in ("spectral_resultant_squareclass_profile_audit.json", "spectral_projection_support_audit.json"):
        assert inputs.get(name)["audit_complete"] is True
    factors, supports = indexed(factor["candidate"]), indexed(support["candidate"])
    selected = unique(order)
    assert selected <= domain <= before
    assert profile["full_r1_quadratic_domain_source_id"] == audit["full_r1_quadratic_domain_source_id"] == sorted(domain)
    assert profile["out_of_pilot_domain_source_id"] == audit["out_of_pilot_domain_source_id"] == sorted(domain - selected)
    flags(audit, ("audit_complete", "profile_audit_complete", "frame_audit_complete",
                  "complete_frozen_incoming_scope_verified", "all_selected_parents_audited",
                  "full_ordinary_rows_and_signed_norm_rows_checked", "full_two_by_two_frame_reconstruction_checked"))
    assert audit["mode"] == "profile_and_frame" and audit["audit"] == "pass" and audit["failure"] is None
    assert audit["active_source_id"] is audit["active_support_case_index"] is None
    assert audit["profile_file"] == prefix + "_profile.json" and audit["frame_file"] == prefix + "_frame.json"
    assert audit["artifact_sha256"] == {prefix + "_profile.json": audit["profile_sha256"], prefix + "_frame.json": audit["source_sha256"]}
    inputs.bind_map(audit["artifact_sha256"])
    inputs.bind(prefix + "_audit.py", audit["auditor_sha256"])
    for label, data in (("profile", profile), ("frame", frame)):
        assert data["assessment_complete"] is True and data["independent_audit_complete"] is False
        assert data["active_source_id"] is data["failure"] is None
        assert data["selected_source_id"] == data["completed_source_id"] == order
        assert data["pending_source_id"] == [] and data["completed_parent_count"] == len(order)
        assert data["uses_parent_union_as_feasibility_domain"] is data["combines_alternative_branches"] is False
        inputs.bind(prefix + "_" + label + ".py", data["producer_sha256"])
        inputs.bind_map(data["input_sha256"])
        assert audit["verified_" + label + "_input_sha256"] == data["input_sha256"]
    for helper in ("spectral_quadratic_field.py", "spectral_quadratic_field_extension.py"):
        inputs.bind(helper, profile["input_sha256"][helper])
    assert profile["parent_exclusions_decided"] is profile["linear_programs_run"] is False
    assert frame["active_leaf_identity"] is None and frame["full_certificate_verification_includes_omitted_rows"] is True
    assert audit["selected_source_id"] == audit["completed_source_id"] == order and audit["pending_source_id"] == []
    saved, screened, checked = [indexed(d["candidate"]) for d in (profile, frame, audit)]
    assert set(saved) == set(screened) == set(checked) == selected
    excluded, retained = unique(frame["excluded_source_id"]), unique(frame["retained_source_id"])
    assert excluded == selected & NEW_QUADRATIC and retained == selected & {102, 129} and excluded | retained == selected
    total, identities = Counter({name: 0 for name in COUNT_NAMES}), []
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
            assert case["family"] == "rank_one"
            label = {"support_case_index": case_index, "family": "rank_one", "source_file": case["source_file"],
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
            if isinstance(wrapper["candidate"], list):
                assert wrapper["assessment_complete"] is True
                old = indexed(wrapper["candidate"])[i]
            else:
                assert wrapper["complete"] is True and wrapper["source_id"] == i
                old = wrapper["candidate"]
            assert old["excluded"] is False and old["source_id"] == i
            assert old["record_file"] == p["ordinary_record_file"] and old["record_sha256"] == p["ordinary_record_sha256"]
            assert old["minimal_polynomial_descending"] == p["minimal_polynomial_descending"]
            assert branch["ordinary_path_sha_and_ordered_columns_verified"] is True
            joint = old["joint_class"][identity["projection_joint_class_index"]]
            allowed = unique(branch["allowed_deletion_index"])
            assert allowed and allowed <= set(range(deck["deck_size"]))
            assert sorted(allowed) == branch["allowed_deletion_index"] == case["allowed_deletion_index"] == joint["allowed_deletion_index"]
            assert fb["before_field_allowed_deletion_index"] == ab["before_field_allowed_deletion_index"] == sorted(allowed)
            assert branch["inherited_configuration"] == joint["configuration"] and joint["configuration"]["status"] == "rationally feasible"
            parts = branch["factor_partition"]
            assert len(parts) == len(simple_factors)
            for pos, (part, q) in enumerate(zip(parts, p["quadratic_factor"])):
                assert part["factor_position"] == pos and part["factor_polynomial_descending"] == q["polynomial_descending"]
                assert part["projection_weights_positive_at_both_embeddings_verified"] is True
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
                method = leaf["certificate_method"]
                assert method in ("strict_same_sign_norm", "exact_phase_one")
                assert method != "strict_same_sign_norm" or status == "infeasible"
                total["strict_same_sign_norm_certificate_count"] += method == "strict_same_sign_norm"
                total["linear_programs_run_count"] += method == "exact_phase_one"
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
    assert dict(total) == CHUNK_EXPECTED[prefix]
    profile_alias = {"quadratic_factor_count": "completed_quadratic_factor_count", "joint_leaf_count": "joint_leaf_count_before_lp",
                     "allowed_column_count": "joint_leaf_weighted_type_count_before_lp"}
    for local in ("inherited_branch_count", "inherited_union_type_count", "inherited_branch_weighted_type_count",
                  "factor_and_branch_weighted_type_count", "field_class_count", "omitted_all_zero_joint_leaf_count",
                  "square_comparison_count", "positive_square_certificate_count", "negative_square_certificate_count", "zero_factor_type_count", "support_rejected_branch_count"):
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
    assert audit["completed_parent_count"] == len(order)
    assert audit["excluded_source_id"] == frame["excluded_source_id"] and set(audit["excluded_source_id"]) == excluded
    assert audit["retained_source_id"] == frame["retained_source_id"] and set(audit["retained_source_id"]) == retained
    assert audit["fractional_rational_witness_count"] == (1 if prefix.endswith("_tail") else 0)
    assert audit["rational_witness_full_two_by_two_frame_identity_count"] == total["rational_witness_count"]
    assert audit["strict_same_sign_norm_certificate_count"] == frame["strict_same_sign_norm_certificate_count"] == total["strict_same_sign_norm_certificate_count"]
    assert audit["producer_linear_programs_run_count"] == frame["linear_programs_run_count"] == total["linear_programs_run_count"]
    report = {"profile_file": prefix + "_profile.json", "source_file": prefix + "_frame.json", "audit_file": prefix + "_audit.json",
              "selected_source_id": order, "completed_source_id": order, "pending_source_id": [],
              "excluded_source_id": sorted(excluded), "retained_source_id": sorted(retained),
              "assessment_complete": True, "independent_audit_complete": True,
              "producer_independent_audit_complete_at_write": False, "parent_count": len(order),
              "fractional_rational_witness_count": audit["fractional_rational_witness_count"], **dict(total)}
    return report, screened, identities, profile, frame, audit


def quadratic_extension(inputs, baseline, before, coefficients, keys):
    factors = indexed(inputs.get("spectral_resultant_squareclass_profile.json")["candidate"])
    domain = {i for i in before if factors[i]["has_simple_integer_root"] and factors[i]["has_simple_quadratic_factor"]
              and not factors[i]["has_simple_factor_of_degree_at_least_three"]}
    assert domain == NEW_QUADRATIC | {102, 129} | PENDING_QUADRATIC and len(domain) == 28
    assert all(baseline[i]["simple_integer_classification"] == "has-simple-integer-root" for i in domain)
    reports, metadata, leaves = {}, {}, []
    completed, excluded, retained = set(), set(), set()
    counts = Counter({name: 0 for name in ["parent_count", "fractional_rational_witness_count", *COUNT_NAMES]})
    previous = None
    for prefix, order in CHUNK_ORDER.items():
        report, rows, identities, profile, frame, audit = chunk(inputs, baseline, before, coefficients, keys, prefix, order, domain)
        assert not completed & set(order)
        if previous is not None:
            prior_prefix, prior_profile = previous
            assert profile["preceding_profile_file"] == prior_prefix + "_profile.json"
            inputs.bind(profile["preceding_profile_file"], profile["preceding_profile_sha256"])
            incoming = prior_profile.get("collection_completed_source_id", prior_profile["completed_source_id"])
            assert profile["preceding_completed_source_id"] == audit["preceding_completed_source_id"] == incoming
            assert profile["preceding_profile_recomputed"] is frame["preceding_profile_recomputed"] is False
            assert audit["preceding_mathematical_certificates_reverified"] is False
            prior_artifacts = audit["preceding_artifact_sha256"]
            required = {prior_prefix + suffix for suffix in ("_profile.py", "_profile.json", "_frame.py", "_frame.json", "_audit.py", "_audit.json")}
            assert set(prior_artifacts) == required
            inputs.bind_map(prior_artifacts)
            if prefix.endswith("_tail"):
                first_artifacts = audit["first_slice_artifact_sha256"]
                assert set(first_artifacts) == {QUAD + suffix for suffix in ("_profile.py", "_profile.json", "_frame.py", "_frame.json", "_audit.py", "_audit.json")}
                inputs.bind_map(first_artifacts)
        completed.update(order)
        if previous is not None:
            assert profile["collection_completed_source_id"] == audit["collection_completed_source_id"] == frame["classification_collection_completed_source_id"] == sorted(completed)
            assert profile["collection_pending_source_id"] == audit["collection_pending_source_id"] == frame["classification_collection_pending_source_id"] == sorted(domain - completed)
            assert profile["collection_classification_complete"] is audit["collection_classification_complete"] is False
        previous = prefix, profile
        excluded.update(report["excluded_source_id"])
        retained.update(report["retained_source_id"])
        reports[prefix] = report
        assert not set(metadata) & set(rows)
        metadata.update(rows)
        leaves.extend({"chunk_prefix": prefix, **identity} for identity in identities)
        counts.update({name: report[name] for name in counts})
    pending = domain - completed
    assert completed == NEW_QUADRATIC | {102, 129} and excluded == NEW_QUADRATIC and retained == {102, 129}
    assert pending == PENDING_QUADRATIC and len(completed) == 15 and len(pending) == 13
    expected = {"parent_count": 15, "fractional_rational_witness_count": 1,
                **dict(zip(COUNT_NAMES, [15, 2, 568, 1, 786, 11162, 217, 10945, 568, 835, 568, 20,
                                        786, 707, 0, 16, 16, 2, 566, 469, 99]))}
    assert dict(counts) == expected
    wildcards = []
    tail = inputs.get(QUAD + "_tail_profile.json")
    for parent in tail["candidate"]:
        for branch in parent["branch"]:
            for part in branch["factor_partition"]:
                for i in part["zero_deletion_index"]:
                    assert all(i in group["allowed_deletion_index"] and group["beta_ascending"][str(i)] == ["0", "0"] for group in part["class"])
                    wildcards.append({"source_id": parent["source_id"], "inherited_branch_index": branch["inherited_branch_index"],
                                      "factor_position": part["factor_position"], "deletion_index": i,
                                      "field_class_occurrence_count": len(part["class"])})
    assert wildcards == [{"source_id": 64, "inherited_branch_index": 0, "factor_position": 0,
                          "deletion_index": 139, "field_class_occurrence_count": 50}]
    return {"source_file": QUAD + "_profile.md", "audit_file": [prefix + "_audit.json" for prefix in CHUNK_ORDER],
            "selected_source_id": sorted(domain), "completed_source_id": sorted(completed), "pending_source_id": sorted(pending),
            "excluded_source_id": sorted(excluded), "retained_source_id": sorted(retained),
            "assessment_complete": False, "independent_audit_complete": False,
            "completed_scope_assessment_complete": True, "completed_scope_independent_audit_complete": True,
            "all_selected_parents_audited": False, "all_completed_parents_independently_audited": True,
            "selected_parent_count": 28, "pending_parent_count": 13, "chunk": reports,
            "verified_leaf_identity": leaves, "zero_wildcard": wildcards, **dict(counts)}, metadata


def pair_capacity(inputs, baseline, before, coefficients, keys):
    producer, audit = [inputs.get(PAIR + suffix) for suffix in (".json", "_numeric_audit.json")]
    frame_name = "spectral_number_field_projection_frame_extension"
    frame, frame_audit = [inputs.get(frame_name + suffix) for suffix in (".json", "_audit.json")]
    cross_name = "spectral_number_field_cross_factor"
    cross, cross_audit = [inputs.get(cross_name + suffix) for suffix in (".json", "_audit.json")]
    assert 120 in before and baseline[120]["simple_integer_classification"] == "has-simple-integer-root"
    assert frame["assessment_complete"] is frame_audit["audit_complete"] is True
    assert cross["assessment_complete"] is cross_audit["audit_complete"] is True
    assert cross["source120_retained"] is True
    assert cross["new_excluded_parent_source_id"] == cross_audit["new_excluded_parent_source_id"] == []
    for stem, data, proof in ((frame_name, frame, frame_audit), (cross_name, cross, cross_audit)):
        inputs.bind(stem + ".py", data["producer_sha256"])
        inputs.bind(stem + "_audit.py", proof["auditor_sha256"])
        inputs.bind_map(data["input_sha256"])
        inputs.bind_map(proof["verified_input_sha256"])
    parent, parent_audit = indexed(frame["candidate"])[120], indexed(frame_audit["candidate"])[120]
    assert parent["complete"] is parent_audit["audit_complete"] is True
    assert parent["excluded"] is parent_audit["excluded"] is False
    assert parent_audit["complete_feasible_class_coverage_verified"] is True
    assert len(parent["branch"]) == len(parent_audit["branch"]) == 1
    inherited, inherited_audit = parent["branch"][0], parent_audit["branch"][0]
    prior, prior_audit = cross["orthogonality"], cross_audit["source120"]
    assert prior["source_id"] == prior_audit["source_id"] == 120
    assert prior["excluded"] is prior_audit["source_excluded_by_this_test"] is False
    assert prior_audit["producer_all_count_and_cross_factor_claims_verified"] is True
    flags(producer, ("preflight_complete", "source120_pair_capacity_contradiction_verified",
                    "source120_excluded", "all_retained_source120_frame_leaves_covered"))
    assert producer["failure"] is None and producer["independent_numeric_audit_complete"] is producer["canonical_exclusion_updated"] is False
    flags(audit, ("audit_complete", "independent_arithmetic_pass", "source120_whole_parent_contradiction",
                  "complete_source120_leaf_coverage_verified", "full_count_uniqueness_reverified",
                  "full_minimal_derivative_newton_trace_reconstruction_verified", "normalized_rational_projector_diagonal_reverified",
                  "all_15_actual_type_pairs_and_36_sign_cases_verified", "type71_four_case_exhaustion_verified"))
    assert audit["failure"] is None
    inputs.bind(PAIR + ".py", producer["producer_sha256"])
    inputs.bind(PAIR + "_numeric_audit.py", audit["auditor_sha256"])
    inputs.bind(PAIR + ".json", audit["expected_output_sha256"])
    assert audit["expected_producer_sha256"] == producer["producer_sha256"]
    inputs.bind_map(producer["input_sha256"])
    inputs.bind_map(audit["verified_input_sha256"])
    assert all(audit["verified_input_sha256"][name] == digest for name, digest in producer["input_sha256"].items())
    rebuilt = audit["reconstruction"]
    identity = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one",
                "source_file": "spectral_rank_one_odd.json",
                "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
                "projection_joint_class_index": 0}
    allowed = [0, 11, 26, 71, 215, 295]
    forced = [14, 29, 9, 4, 3, 0]
    for row in (inherited, inherited_audit, prior, prior_audit, producer, rebuilt):
        assert row["norm_joint_class_index"] == row["number_field_class_index"] == 0
        assert row["inherited_projection_identity"] == identity
        assert row["allowed_deletion_index"] == allowed
    for row in (producer, audit, rebuilt):
        assert row["source_id"] == 120 and row["norm_joint_class_index"] == row["number_field_class_index"] == 0
    assert rebuilt["complete_parent_frame_leaf_count"] == 1
    for row in (prior, prior_audit, producer, rebuilt):
        assert row["unique_count_in_allowed_order"] == forced
    assert inherited["configuration"]["status"] == inherited_audit["configuration"]["status"] == "rationally feasible"
    flags(inherited_audit, ("full_projection_source_and_support_case_binding_verified", "square_root_source_and_square_identity_verified",
                            "trace_form_and_inverse_verified", "all_frame_outer_products_and_target_verified",
                            "first_three_ordinary_rows_universal_verified"))
    assert producer["full_count_coefficient_rank"] == producer["full_count_augmented_rank"] == 6
    assert producer["full_count_affine_dimension"] == prior["count_affine_dimension"] == 0
    for row in (prior_audit["full_count_system"], rebuilt["full_count_system"]):
        assert row["coefficient_rank"] == row["augmented_rank"] == 6
        assert row["affine_solution_dimension"] == 0 and row["all_original_equation_count"] == 12
    deck = ordinary(inputs, baseline, 120, parent, coefficients, keys)
    columns = [deck["deck"][i] + extra for i, extra in zip(allowed, inherited["frame_column_by_allowed_index"])]
    target = deck["target"] + inherited["frame_target"]
    assert len(columns) == 6 and all(len(column) == 12 for column in columns) and len(target) == 12
    for other in (prior["full_ordinary_plus_frame_column_by_allowed_index"], prior_audit["full_count_column_in_allowed_order"],
                  producer["full_count_column_by_allowed_index"], rebuilt["full_count_column_in_allowed_order"]):
        assert [[str(v) for v in column] for column in other] == [[str(v) for v in column] for column in columns]
    for other in (prior["full_ordinary_plus_frame_target"], prior_audit["full_count_target"], producer["full_count_target"], rebuilt["full_count_target"]):
        assert list(map(str, other)) == list(map(str, target))
    inputs.bind(identity["source_file"], identity["source_sha256"])
    rank_one = indexed(inputs.get(identity["source_file"])["candidate"])[120]
    assert rank_one["record_file"] == parent["ordinary_record_file"] and rank_one["record_sha256"] == parent["ordinary_record_sha256"]
    assert set(allowed) <= set(rank_one["joint_class"][0]["allowed_deletion_index"])
    roots = [row for row in rank_one["root"] if row["eigenvalue"] == 13]
    assert len(roots) == 1
    root = roots[0]
    assert root["positive_rank_one_trace"] == root["minimal_polynomial_derivative"] == producer["rank_one_positive_trace"] == rebuilt["rank_one_trace_denominator"] == 1152
    numerators = [root["diagonal"][i] for i in allowed]
    assert numerators == producer["rank_one_unnormalized_diagonal_in_allowed_order"] == rebuilt["rank_one_diagonal_numerator_in_allowed_order"] == [64, 0, 0, 64, 0, 0]
    assert numerators == prior["rational_projector_diagonal_in_allowed_order"] == prior_audit["diagonal_in_allowed_order"]
    beta = [inherited["beta_ascending"][str(i)] for i in allowed]
    assert beta == prior["beta_ascending_in_allowed_order"] == prior_audit["beta_in_allowed_order"] == producer["beta_ascending_in_allowed_order"] == rebuilt["beta_ascending_in_allowed_order"]
    assert inherited["trace_form"] == producer["frozen_trace_form"] == rebuilt["trace_form"]
    assert inherited["trace_form_inverse"] == rebuilt["trace_form_inverse"]
    assert producer["weighted_trace_form"] == rebuilt["weighted_trace_form"]
    assert producer["weighted_cubic_kernel_in_present_order"] == rebuilt["weighted_cubic_projector_type_core"]
    assert producer["theta_column_action"] == rebuilt["theta_column_action_independently_verified"]
    assert producer["count_gram_equals_frozen_trace_form_inverse"] is True
    for name in ("factor_polynomial_descending", "minimal_polynomial_descending"):
        assert producer[name] == rebuilt[name] == parent[name] == parent_audit[name]
    assert producer["characteristic_factor_multiplicity"] == rebuilt["spectral_factor_multiplicity"] == {"x+5": 41, "x-11": 14, "x-13": 1, "q": 1}
    present = [i for i, n in zip(allowed, forced) if n > 0]
    assert producer["present_deletion_index"] == rebuilt["present_deletion_index"] == present == [0, 11, 26, 71, 215]
    assert producer["present_count"] == rebuilt["count_in_present_order"] == forced[:-1]
    assert producer["absent_deletion_index"] == rebuilt["absent_deletion_index"] == [295]
    assert producer["E13_diagonal_in_present_order"] == rebuilt["E13_diagonal_in_present_order"] == ["1/18", "0", "0", "1/18", "0"]
    assert producer["E11_diagonal_in_present_order"] == rebuilt["E11_diagonal_in_present_order"] == ["9/40", "11/40", "9/40", "1/10", "3/20"]
    assert producer["E11_zero_diagonal_present_type"] == []
    certificate = producer["count71_certificate"]
    assert rebuilt["count71_certificate"] == {**certificate, "all_original_columns_and_target_verified": True}
    assert certificate["column_evaluation"] == [0, 0, 0, 1, 0, 0] and certificate["target_evaluation"] == "4"
    assert len(certificate["row_multiplier"]) == 12
    expected_pairs = [(left, right) for pos, left in enumerate(present) for right in present[pos:]]
    assert [tuple(row["type_pair"]) for row in producer["pair"]] == [tuple(row["type_pair"]) for row in rebuilt["pair"]] == expected_pairs
    assert producer["actual_type_pair_count"] == rebuilt["actual_type_pair_count"] == len(expected_pairs) == 15
    occurrences = dict(zip(allowed, forced))
    case_total = 0
    for p, a in zip(producer["pair"], rebuilt["pair"]):
        assert a["occurrence_count"] == [occurrences[i] for i in p["type_pair"]]
        assert a["distinct_coordinate_pair_present"] is True and p["distinct_coordinate_pair_count"] > 0
        assert p["rational13_supported_at_both"] == a["both_rank_one_supported"]
        assert p["weighted_cubic_entry"] == a["weighted_cubic_cross_entry"]
        pc = {(c["seidel_sign"], c["relative_sign_product"] or 0): c["permitted"] for c in p["case"]}
        ac = {(c["seidel_sign"], c["relative_rank_one_sign"]): c["permitted"] for c in a["case"]}
        assert len(pc) == len(p["case"]) and len(ac) == len(a["case"])
        expected_signatures = set(product([-1, 1], [-1, 1] if p["rational13_supported_at_both"] else [0]))
        assert set(pc) == expected_signatures and pc == ac
        permissible = sorted(k for k, passes in pc.items() if passes)
        assert a["permitted_sign_pair"] == [list(k) for k in permissible]
        assert p["permitted_seidel_sign"] == sorted({k[0] for k in permissible})
        assert p["permitted_relative_sign_product"] == (sorted({k[1] for k in permissible}) if p["rational13_supported_at_both"] else None)
        case_total += len(pc)
    assert producer["local_sign_case_count"] == rebuilt["individual_sign_case_count"] == case_total == 36
    pc = {(c["seidel_sign"], c["relative_sign_product"]): (c["integer_residual"], c["squared_residual"], c["square_bound"], c["permitted"])
          for c in producer["type71_integer_PSD_case"]}
    ac = {(c["seidel_sign"], c["relative_rank_one_sign"]): (c["linear_expression"], c["square"], c["maximum_square"], c["permitted"])
          for c in rebuilt["type71_four_cleared_case"]}
    assert len(producer["type71_integer_PSD_case"]) == len(rebuilt["type71_four_cleared_case"]) == 4
    assert pc == ac == {(-1, -1): (-12, 144, 64, False), (-1, 1): (-22, 484, 64, False),
                        (1, -1): (-2, 4, 64, True), (1, 1): (-12, 144, 64, False)}
    capacity = producer["capacity_certificate"]
    assert capacity == {"deletion_index": 71, "required_occurrence_count": 4,
                        "permitted_pair_relative_sign_product": [-1], "relative_sign_alphabet": [-1, 1],
                        "maximum_compatible_occurrence_count": 2,
                        "justification": "Three vertices with two signs contain a same-sign pair, whose sign product +1 is forbidden",
                        "uses_prior_zero_signed_sum": False}
    contradiction = rebuilt["type71_contradiction"]
    assert contradiction["occurrence_count"] == 4 and contradiction["maximum_vertices_with_pairwise_opposite_sign"] == 2
    assert contradiction["only_permitted_sign_pair"] == [1, -1]
    assert contradiction["weighted_cubic_diagonal"] == "12/5" and contradiction["E13_diagonal"] == "1/18" and contradiction["E11_diagonal"] == "1/10"
    assert contradiction["three_pair_relative_sign_product_required"] == -1 and contradiction["three_pair_relative_sign_product_for_actual_vertex_signs"] == 1
    return {"source_file": PAIR + ".json", "audit_file": PAIR + "_numeric_audit.json",
            "selected_source_id": [120], "completed_source_id": [120], "pending_source_id": [],
            "excluded_source_id": [120], "retained_source_id": [], "assessment_complete": True,
            "independent_audit_complete": True, "producer_independent_audit_complete_at_write": False,
            "parent_count": 1, "incoming_field_leaf_count": 1, "present_type_count": 5,
            "actual_type_pair_count": 15, "local_sign_case_count": 36,
            "verified_leaf_identity": [{"source_id": 120, "norm_joint_class_index": 0, "number_field_class_index": 0,
                                         "inherited_projection_identity": identity, "allowed_deletion_index": allowed,
                                         "unique_count_in_allowed_order": forced, "excluded": True,
                                         "capacity_certificate": capacity}], "whole_parent_excluded": True}, {120: {"retained_union_deletion_index": []}}


def run():
    assert len(ARTIFACT) == 4, "Awaiting the final frozen B23 main artifacts"
    raw_artifacts = {name: (WORK / name).read_bytes() for name in ARTIFACT}
    assert {name: sha(body) for name, body in raw_artifacts.items()} == ARTIFACT
    result, snapshot = [json.loads(raw_artifacts[PREFIX + suffix]) for suffix in (".json", "_input.json")]
    inputs = Inputs(snapshot)
    assert result["summary_script_sha256"] == ARTIFACT[PREFIX + ".py"]
    assert result["input_snapshot_file"] == PREFIX + "_input.json" and result["input_snapshot_sha256"] == ARTIFACT[PREFIX + "_input.json"]
    assert result["input_sha256"] == inputs.expected and len(inputs.expected) == result["checked_input_file_count"] == 2151
    assert snapshot["baseline_audit_sha256"] == result["baseline_audit_sha256"] == BASE_AUDIT_SHA
    assert snapshot["frozen_batch"] == result["frozen_batch"] == "B23"
    for name, digest in ((SOURCE, SOURCE_SHA), (BASE + ".json", BASE_SHA), (BASE + "_input.json", BASE_INPUT_SHA), (BASE + "_audit.json", BASE_AUDIT_SHA)):
        inputs.bind(name, digest)
    base, base_input, base_audit = [inputs.get(BASE + suffix) for suffix in (".json", "_input.json", "_audit.json")]
    flags(base, ("summary_complete", "source_enumeration_complete"))
    flags(base_audit, ("audit_complete", "freeze_recommended"))
    assert base["source_sha256"] == base_audit["source_sha256"] == result["source_sha256"] == SOURCE_SHA
    assert result["source_file"] == SOURCE and result["source_count"] == 1718
    assert result["baseline_summary_file"] == BASE + ".json" and result["baseline_summary_sha256"] == BASE_SHA
    assert result["baseline_audit_file"] == BASE + "_audit.json"
    assert base["input_sha256"] == base_input["input_sha256"] and len(base_input["input_sha256"]) == base["checked_input_file_count"] == 2113
    assert snapshot["embedded_utf8_file"] == base_input["embedded_utf8_file"] and len(snapshot["embedded_utf8_file"]) == 2
    inputs.bind_map(base_input["input_sha256"])
    previous = dict(base_audit["previous_forty_eight_file_sha256"])
    assert len(previous) == 48 and len(base_audit["artifact_sha256"]) == 4
    previous.update(base_audit["artifact_sha256"])
    previous.update({BASE + "_audit.json": BASE_AUDIT_SHA, BASE + "_audit.py": base_audit["audit_script_sha256"]})
    assert len(previous) == 54 and not set(previous) & set(snapshot["embedded_utf8_file"])
    inputs.bind_map(previous)
    assert result["previous_fifty_four_summary_files_unchanged"] is True
    required = {QUAD + ".py", QUAD + "_profile.md"}
    for prefix in CHUNK_ORDER:
        required.update(prefix + suffix for suffix in ("_profile.py", "_profile.json", "_frame.py", "_frame.json", "_audit.py", "_audit.json"))
    required.update(PAIR + suffix for suffix in (".py", ".json", ".md", "_audit.md", "_numeric_audit.py", "_numeric_audit.json"))
    evidence = snapshot["final_evidence_sha256"]
    assert set(evidence) == required and len(evidence) == 26 and result["fixed_new_evidence_file_sha256"] == evidence
    inputs.bind_map(evidence)
    proof = {"spectral_number_field_cross_factor.md": "9a43addca52ff9dd3adb2b87055f6404d7d3e936a5eab9680dab633efc3273da",
             "spectral_number_field_cross_factor_preflight.md": "4d1b513e82593b11d2f123b3fa8f723e0cf0bde4c9b11c7864e940a685e2a0e6"}
    assert snapshot["referenced_proof_file_sha256"] == result["referenced_proof_file_sha256"] == proof
    inputs.bind_map(proof)
    dependencies = {"spectral_number_field_cross_factor" + suffix for suffix in (".py", ".json", "_audit.py", "_audit.json")}
    assert set(inputs.expected) == set(base_input["input_sha256"]) | set(previous) | set(evidence) | set(proof) | dependencies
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
    assert len(old_excluded) == base["unconditional_excluded_count"] == base_audit["unconditional_excluded_count"] == result["baseline_excluded_count"] == 1668
    assert len(before) == base["remaining_count"] == base_audit["remaining_count"] == result["baseline_remaining_count"] == 50
    methods = {name: unique(ids) for name, ids in base["method_source_id"].items()}
    assert set().union(*methods.values()) == old_excluded and sum(map(len, methods.values())) == 1668
    for i, row in baseline.items():
        assert row["remain"] == (i in before)
        assert row["exclusion_method"] == [name for name, ids in methods.items() if i in ids]
    q, qr = quadratic_extension(inputs, baseline, before, coefficients, keys)
    p, pr = pair_capacity(inputs, baseline, before, coefficients, keys)
    family, metadata = dict(zip(METHOD, (q, p))), dict(zip(METHOD, (qr, pr)))
    assert result["family_coverage"] == family
    raw = {name: unique(f["excluded_source_id"]) for name, f in family.items()}
    selected = {name: unique(f["selected_source_id"]) for name, f in family.items()}
    completed = {name: unique(f["completed_source_id"]) for name, f in family.items()}
    pending = {name: unique(f["pending_source_id"]) for name, f in family.items()}
    additions = set().union(*raw.values())
    selected_union, completed_union, pending_union = [set().union(*mapping.values()) for mapping in (selected, completed, pending)]
    assert additions == NEW_QUADRATIC | {120} and additions <= before and len(additions) == sum(map(len, raw.values())) == 14
    assert selected_union <= before and len(selected_union) == sum(map(len, selected.values())) == 29
    assert len(completed_union) == sum(map(len, completed.values())) == 16
    assert pending_union == PENDING_QUADRATIC and not pending_union & completed_union and pending_union | completed_union == selected_union
    assert result["new_evidence_completed_source_id"] == sorted(completed_union) and result["new_evidence_completed_parent_count"] == 16
    assert result["new_evidence_pending_source_id"] == sorted(pending_union) and result["new_evidence_pending_parent_count"] == 13
    assert result["all_selected_new_evidence_parents_examined"] is False
    assert not set(METHOD) & set(methods)
    methods.update(raw)
    excluded, remaining = old_excluded | additions, before - additions
    assert pending_union <= remaining
    assert set().union(*methods.values()) == excluded and sum(map(len, methods.values())) == 1682
    assert result["method_source_id"] == {name: sorted(ids) for name, ids in methods.items()}
    assert result["exclusion_method_count"] == {name: len(ids) for name, ids in methods.items()}
    assert result["new_method_priority_order"] == snapshot["new_method_priority_order"] == METHOD
    assert result["raw_new_evidence_source_id"] == result["new_method_source_id"] == {name: sorted(ids) for name, ids in raw.items()}
    assert result["new_excluded_source_id"] == sorted(additions)
    assert result["new_excluded_count"] == result["new_evidence_raw_exclusion_count"] == result["new_evidence_union_count"] == 14
    assert result["new_evidence_duplicate_count"] == 0 and result["new_evidence_overlap_source_id"] == {}
    for name in ("new_evidence_already_excluded", "selected_evidence_already_excluded"):
        assert result[name + "_source_id"] == [] and result[name + "_count"] == 0
    assert result["excluded_source_id"] == sorted(excluded) and result["unconditional_excluded_count"] == len(excluded) == 1682
    assert result["remaining_source_id"] == sorted(remaining) and result["remaining_count"] == len(remaining) == 36
    parent_source = {METHOD[0]: {i: prefix + "_frame.json" for prefix, order in CHUNK_ORDER.items() for i in order}, METHOD[1]: {120: PAIR + ".json"}}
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
        for name in METHOD:
            expected[name + "_status"] = ("excluded" if i in raw[name] else "retained" if i in completed[name]
                                          else "pending-unexamined" if i in pending[name] else "outside-selected-scope")
            expected[name + "_parent_complete"] = expected[name + "_parent_independently_audited"] = i in completed[name]
            expected[name + "_pending"] = i in pending[name]
            if i in completed[name]:
                expected[name + "_source_file"] = parent_source[name][i]
                expected[name + "_retained_union_deletion_index"] = metadata[name][i]["retained_union_deletion_index"]
        assert current[i] == expected, i
        reports.append({"source_id": i, "spectrum_key": keys[i], "identity_and_status_verified": True,
                        "remain": i in remaining, "pending_new_evidence": i in pending_union,
                        "new_parent_exclusion_evidence": expected["new_parent_exclusion_evidence"]})
    simple = {i for i, row in baseline.items() if row["simple_integer_classification"] == "has-simple-integer-root"}
    none = {i for i, row in baseline.items() if row["simple_integer_classification"] == "no-simple-integer-root"}
    high = unique(base["profile_high_degree_only_source_id"])
    assert len(simple) == 289 and len(none) == 353 and len(high) == 258 and not simple & none
    assert before <= simple | none and selected_union <= simple
    assert remaining & high == {256} and result["profile_high_degree_only_source_id"] == sorted(high)
    assert result["remaining_simple_integer_count"] == len(remaining & simple) == 26
    assert result["remaining_no_simple_integer_count"] == len(remaining & none) == 10
    assert result["remaining_high_degree_only_count"] == len(remaining & high) == 1
    assert result["remaining_no_simple_integer_with_simple_quadratic_count"] == len((remaining & none) - high) == 9
    for name in ("ordinary_pending_count", "ordinary_completed_count", "ordinary_excluded_count", "ordinary_rationally_feasible_count",
                 "deletion_complete", "admissible_deletion_complete", "simple_integer_classification_domain_count",
                 "simple_integer_spectrum_count", "no_simple_integer_spectrum_count"):
        assert result[name] == base[name]
    assert result["remaining_ordinary_feasible_count"] == 36 and result["ordinary_pending_count"] == 0
    assert result["deletion_complete"] is False and result["admissible_deletion_complete"] is True
    assert result["status_count"] == {"excluded": 1682, "ordinary-feasible": 36}
    flags(result, ("summary_complete", "source_enumeration_complete"))
    for name in ("inherited_simple_integer_classification_recomputed", "conditional_geometric_cases_counted_as_new_spectra", "lp_or_old_mathematical_verification_rerun"):
        assert result[name] is False
    assert result["matrix_existence_status"] == "unsolved"
    assert result["excluded_from_union_scope"] == ["conditional K2 and K3 geometry", "source146 single-leaf integrality closure",
        "source120 and source235 orthogonality tests as standalone exclusions", "source676 structural restrictions", "later B24 evidence"]
    inputs.finish()
    assert {name: sha((WORK / name).read_bytes()) for name in ARTIFACT} == ARTIFACT
    return {"audit_complete": True, "freeze_recommended": True,
            "scope": "B23 frozen hashes, all 1718 coefficient identities, three complete R1 chunks with thirteen parents explicitly pending, and the source120 pair-capacity parent union",
            "imports_producer_or_old_verifiers": False, "linear_programs_run": False,
            "old_mathematical_certificates_reverified": False, "polynomial_factorization_or_root_classification_run": False,
            "source_sha256": SOURCE_SHA, "source_count": 1718, "artifact_sha256": ARTIFACT,
            "previous_fifty_four_file_sha256": previous, "input_sha256": inputs.checked,
            "checked_input_file_count": len(inputs.checked), "inherited_b22_input_file_count": 2113,
            "fixed_new_evidence_file_sha256": evidence, "referenced_proof_file_sha256": proof,
            "all_1718_coefficient_keys_and_complete_candidate_rows_verified": True,
            "all_completed_parent_and_branch_identity_coverage_verified": True,
            "all_new_parent_exclusions_have_complete_independent_audit_coverage": True,
            "pending_parent_status_and_no_exclusion_verified": True,
            "family_coverage": family, "baseline_excluded_count": 1668, "baseline_remaining_count": 50,
            "new_evidence_raw_exclusion_count": 14, "new_evidence_union_count": 14, "new_evidence_duplicate_count": 0,
            "new_evidence_already_excluded_source_id": [], "new_evidence_already_excluded_count": 0,
            "selected_evidence_already_excluded_source_id": [], "selected_evidence_already_excluded_count": 0,
            "new_evidence_completed_source_id": sorted(completed_union), "new_evidence_completed_parent_count": 16,
            "new_evidence_pending_source_id": sorted(pending_union), "new_evidence_pending_parent_count": 13,
            "all_selected_new_evidence_parents_examined": False,
            "new_excluded_count": 14, "new_excluded_source_id": sorted(additions),
            "new_method_source_id": {name: sorted(ids) for name, ids in raw.items()},
            "new_methods_disjoint_from_each_other_and_all_inherited_methods": True,
            "unconditional_excluded_count": 1682, "remaining_count": 36, "remaining_source_id": sorted(remaining),
            "remaining_simple_integer_count": 26, "remaining_no_simple_integer_count": 10,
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
                      "checked_input_file_count": result["checked_input_file_count"], "new_excluded_count": 14,
                      "unconditional_excluded_count": 1682, "remaining_count": 36, "new_evidence_pending_parent_count": 13,
                      "elapsed_cpu_seconds_including_import": time.process_time()}), flush=True)
    assert time.process_time() < CPU_LIMIT
    signal.setitimer(signal.ITIMER_PROF, 0)


if __name__ == "__main__":
    main()
