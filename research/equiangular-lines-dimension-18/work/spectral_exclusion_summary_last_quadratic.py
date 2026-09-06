"""Prepare the B26 frozen metadata union; no execution before final root GO.

All seventy-two historical summary files and the final B25 input snapshot are
immutable. Compressed profile shards are hash-bound without decompression.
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
PREFIX = "spectral_exclusion_summary_last_quadratic"
BASE_PREFIX = "spectral_exclusion_summary_pair_extension"
BASE, BASE_INPUT, BASE_AUDIT = [BASE_PREFIX + suffix for suffix in (".json", "_input.json", "_audit.json")]
BASE_FILES = {
    BASE_PREFIX + ".py": "ba57281cce1d3b1136cbddbc1beaa7130ba549fe54c2771a55de2261e8cec8d5",
    BASE: "8b32879e1c83581c497c2ece7700f28bd7973a589611f07ae786a0b7579d623e",
    BASE_INPUT: "7b39c00fffb81eb3c3d55a982d85e0ab5b1ce55cb51c0f021be52a980147652a",
    BASE_PREFIX + ".md": "4cf8abbf276924b79a768d9b69d0f2a2a095672fa9c472f981d79e7c6c958fa1",
    BASE_PREFIX + "_audit.py": "a664e82677e622c672dcece6bb9f0d8cb51e3558d44c5a18d6d23f8f58f692d2",
    BASE_AUDIT: "61900ec6285034772f8c0664af3e37effa7c06acb024017b1bb0568db75be05a",
}
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
LAST = "spectral_quadratic_field_last"
RANK4 = "spectral_integer_source4_preflight"
REGIME13 = "spectral_quadratic_field_no_integer_source13"
SIGN79 = "spectral_quadratic_field_pair_support_79_preflight"
COUNT968 = "spectral_quadratic_field_no_integer_source968_preflight"
LAST_ORDER = [296, 586, 778, 1042]
METHOD = ["quadratic_field_norm_frame_last", "integer_zero_projector_rank_source4", "quadratic_field_four_regime_source13",
          "quadratic_field_eigenvector_congruence_source79", "quadratic_field_count_integrality_source968"]
EXPECTED_CUT = [{296, 586, 778}, {4}, {13}, {79}, {968}]
UPPER_BOUND_NAVIGATION = "../output/upper-bound.md"
UPPER_BOUND_NAVIGATION_SHA = "277f611f4195cbc7621257657c830ae647c453489d52123e427b655d079d5881"
FINAL_READINESS_ACCEPTED = True
ROOT_ACCEPTED_SOURCE_ID = [4, 13, 79, 296, 586, 778, 968]
LAST_MANIFEST_SHA = "0ac1128d56211d955a88587310cdd44eebbc94cb0969304b942c5cc2f532f2dd"
COUNT968_MANIFEST_SHA = "fdd5af0e4cfc95df482f0dca3e09013bfab543901883f83d388795d704d425af"
CONDITIONAL_MM_INPUT_SHA256 = {
    "local_graph_three_double_k2_mm_c4_d4.md": "9c2d2dcbe0a9ee2c82ed15f4b6c9f4cda687b804b3c88bbf1e0bf96454e69b8e",
    "local_graph_three_double_k2_mm_c4_d4_projection_audit.md": "59d841c8910276552a76360420d02dffc0a83fcd5615390a6497a879ad81483b",
    "local_graph_three_double_k2_mm_c4_d4_root_audit.md": "e3e6a3d04d45e9b91d2802a7f8ece5f569a8c71c86351ed037139c291f5e5f07",
    "local_graph_three_double_k2_mm_c4_d4_terminal_audit.md": "8ca51e9d00d9b14856bf1102b7d663a5390ba302223404db84bd3653de15ee1a",
}
FINAL_SINGLETON_GROUPS = {
    "source4": [RANK4 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_audit.py", "_audit.json", "_run.log")],
    "source13": [REGIME13 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_numeric_audit.py", "_numeric_audit.json")],
    "source79": [SIGN79 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_audit.py", "_audit.json")],
    "source968": [COUNT968 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_closure.md", "_audit.py", "_audit.json", "_run.log", "_audit_run.log", "_manifest.json")],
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
    old_files = dict(audit["previous_sixty_six_file_sha256"])
    assert len(old_files) == 66 and not set(old_files) & set(BASE_FILES)
    old_files.update(BASE_FILES)
    assert len(old_files) == 72
    assert audit["artifact_sha256"] == {name: digest for name, digest in BASE_FILES.items() if name not in (BASE_AUDIT, BASE_PREFIX + "_audit.py")}
    assert audit["audit_script_sha256"] == BASE_FILES[BASE_PREFIX + "_audit.py"]
    inputs.check_map(old_files)
    assert base["input_sha256"] == snapshot["input_sha256"] == audit["input_sha256"]
    assert len(snapshot["input_sha256"]) == base["checked_input_file_count"] == audit["checked_input_file_count"] == 2315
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
    assert len(excluded) == base["unconditional_excluded_count"] == audit["unconditional_excluded_count"] == 1696
    assert len(remaining) == base["remaining_count"] == audit["remaining_count"] == 22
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
    assert len(remaining & simple) == base["remaining_simple_integer_count"] == 16
    assert len(remaining & no_simple) == base["remaining_no_simple_integer_count"] == 6
    assert len(high_only) == 258 and not high_only & remaining
    assert base["remaining_high_degree_only_count"] == 0 and base["remaining_no_simple_integer_with_simple_quadratic_count"] == 6
    assert base["ordinary_pending_count"] == 0 and base["deletion_complete"] is False
    assert set(base["new_evidence_pending_source_id"]) == set(LAST_ORDER)
    r1 = base["r1_quadratic_cumulative_coverage"]
    assert r1 == audit["r1_quadratic_cumulative_coverage"]
    assert r1["completed_parent_count"] == 24 and r1["pending_parent_count"] == 4 and r1["selected_parent_count"] == 28
    assert r1["assessment_complete"] is False and r1["independent_audit_complete"] is False
    assert set(r1["pending_source_id"]) == set(LAST_ORDER)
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


def family(source_file, audit_file, selected, completed, excluded, metadata, coverage):
    selected, completed, excluded = map(set, (selected, completed, excluded))
    assert excluded <= completed <= selected
    pending, retained = selected - completed, completed - excluded
    return {"selected": selected, "completed": completed, "pending": pending,
            "excluded": excluded, "retained": retained, "metadata": metadata,
            "parent_source_file": {sid: source_file for sid in completed},
            "coverage": {"source_file": source_file, "audit_file": audit_file,
                         "selected_source_id": sorted(selected), "completed_source_id": sorted(completed),
                         "pending_source_id": sorted(pending), "excluded_source_id": sorted(excluded),
                         "retained_source_id": sorted(retained), "assessment_complete": not pending,
                         "independent_audit_complete": not pending, "completed_scope_assessment_complete": True,
                         "completed_scope_independent_audit_complete": True, **coverage}}


def check_last(inputs, baseline):
    profile, frame, audit = [inputs.json(LAST + suffix) for suffix in ("_profile.json", "_frame.json", "_audit.json")]
    for data, suffix in ((profile, "_profile.py"), (frame, "_frame.py")):
        flags(data, ["complete", "assessment_complete"])
        assert data["failure"] is None and data["selected_source_id"] == data["completed_source_id"] == LAST_ORDER
        assert data["pending_source_id"] == [] and data["completed_parent_count"] == 4
        assert data["uses_parent_union_as_feasibility_domain"] is False and data["combines_alternative_branches"] is False
        assert data["independent_audit_complete"] is False
        inputs.check(LAST + suffix, data["producer_sha256"])
        inputs.check_map(data["input_sha256"])
    flags(profile, ["parent_records_stored_losslessly", "collection_classification_complete"])
    flags(frame, ["stream_shard_byte_integrity_verified", "full_cartesian_signature_and_all_zero_omission_verification",
                  "full_certificate_verification_includes_omitted_rows"])
    flags(audit, ["audit_complete", "profile_audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified",
                  "all_selected_parents_audited", "full_ordinary_rows_and_signed_norm_rows_checked",
                  "full_two_by_two_frame_reconstruction_checked", "all_cartesian_signatures_and_all_zero_omissions_checked",
                  "independent_stream_shard_byte_integrity_verified", "collection_classification_complete"])
    assert audit["audit"] == "pass" and audit["failure"] is None
    assert audit["selected_source_id"] == audit["completed_source_id"] == LAST_ORDER and audit["pending_source_id"] == []
    assert audit["profile_file"] == LAST + "_profile.json" and audit["frame_file"] == LAST + "_frame.json"
    assert audit["artifact_sha256"] == {LAST + "_profile.json": audit["profile_sha256"], LAST + "_frame.json": audit["source_sha256"]}
    inputs.check_map(audit["artifact_sha256"])
    inputs.check(LAST + "_audit.py", audit["auditor_sha256"])
    assert len(profile["input_sha256"]) == 83 and len(frame["input_sha256"]) == 94
    assert audit["verified_profile_input_sha256"] == profile["input_sha256"]
    assert audit["verified_frame_input_sha256"] == frame["input_sha256"]
    inputs.check(audit["scope_file"], audit["scope_sha256"])
    inputs.check(audit["frame_scope_file"], audit["frame_scope_sha256"])
    inputs.check_map(audit["verified_frame_scope_input_sha256"])
    assert len(audit["verified_frame_scope_input_sha256"]) == 9
    for name, count in (("frozen_b22_summary_artifact_sha256", 6), ("frozen_b23_artifact_sha256", 20),
                        ("frozen_b24_artifact_sha256", 18), ("frozen_b25_artifact_sha256", 18)):
        assert len(audit[name]) == count and audit[name] == profile[name]
        inputs.check_map(audit[name])
    full_domain = unique(audit["full_r1_quadratic_domain_source_id"])
    previous = unique(baseline["r1"]["completed_source_id"])
    assert full_domain == set(baseline["r1"]["selected_source_id"]) and len(full_domain) == 28
    assert len(previous) == 24 and previous.isdisjoint(LAST_ORDER) and previous | set(LAST_ORDER) == full_domain
    assert audit["preceding_completed_source_id"] == sorted(previous)
    assert audit["preceding_excluded_source_id"] == baseline["r1"]["norm_frame_excluded_source_id"]
    assert audit["collection_completed_source_id"] == profile["collection_completed_source_id"] == frame["classification_collection_completed_source_id"] == sorted(full_domain)
    assert audit["collection_pending_source_id"] == profile["collection_pending_source_id"] == frame["classification_collection_pending_source_id"] == []
    assert audit["excluded_source_id"] == frame["excluded_source_id"] == [296, 586, 778]
    assert audit["retained_source_id"] == frame["retained_source_id"] == [1042]
    pr, fr, ar = [by_id(data["candidate"]) for data in (profile, frame, audit)]
    assert set(pr) == set(fr) == set(ar) == set(LAST_ORDER)
    leaves, shard_map, storage_map, retained = [], {}, {}, []
    identity_fields = ["inherited_branch_index", "support_case_index", "family", "source_file", "source_sha256", "projection_joint_class_index"]
    for sid in LAST_ORDER:
        p, f, checked = pr[sid], fr[sid], ar[sid]
        flags(p, ["complete"])
        flags(f, ["complete"])
        assert checked["profile_audit"] == checked["frame_audit"] == "pass"
        assert checked["excluded"] == f["excluded"] == (sid != 1042)
        assert checked["retained_union_deletion_index"] == f["retained_union_deletion_index"]
        ordinary_identity(inputs, baseline, sid, p["ordinary_record_file"], p["ordinary_record_sha256"])
        assert p["ordinary_record_file"] == f["ordinary_record_file"] and p["ordinary_record_sha256"] == f["ordinary_record_sha256"]
        assert p["support_rejected_branch"] == checked["inherited_support_rejected_branch"]
        assert p["count"] == checked["profile_statistic"]
        storage = p["storage"]
        assert storage == checked["verified_source_storage"] and storage["source_id"] == sid
        assert storage["format"] == "json-utf8-gzip-stream-shard" and storage["version"] == 1
        assert storage["part_count"] == len(storage["part"]) and storage["chunk_bytes"] == 16777216
        assert sum(part["uncompressed_byte_length"] for part in storage["part"]) == storage["uncompressed_parent_byte_length"]
        for index, part in enumerate(storage["part"]):
            assert part["part_index"] == index
            name = part["file"]
            assert name == f"{LAST}_source_{sid}_part_{index:06d}.json.gz" and name not in shard_map
            inputs.check(name, part["compressed_sha256"])
            assert len(inputs.read(name)) == part["compressed_byte_length"]
            assert 0 < part["uncompressed_byte_length"] <= storage["chunk_bytes"]
            shard_map[name] = part["compressed_sha256"]
        storage_map[str(sid)] = storage
        assert len(p["branch_summary"]) == len(f["branch"]) == len(checked["verified_inherited_branch"]) == checked["inherited_branch_count"]
        local = []
        for pb, fb, ab in zip(p["branch_summary"], f["branch"], checked["verified_inherited_branch"]):
            identity = fb["inherited_projection_identity"]
            assert identity == {name: pb[name] for name in identity_fields} == ab["inherited_projection_identity"]
            inputs.check(identity["source_file"], identity["source_sha256"])
            assert fb["before_field_allowed_deletion_index"] == pb["allowed_deletion_index"] == ab["before_field_allowed_deletion_index"]
            assert fb["omitted_all_zero_joint_class"] == ab["omitted_all_zero_joint_class"]
            assert len(fb["leaf"]) == ab["verified_joint_leaf_count"] and fb["excluded"] == ab["excluded"]
            for index, leaf in enumerate(fb["leaf"]):
                assert leaf["joint_leaf_index"] == index
                status = leaf["configuration"]["status"]
                assert status in ("infeasible", "rationally feasible")
                entry = {"inherited_projection_identity": identity, "joint_leaf_index": index,
                         "field_class_index_by_factor": leaf["field_class_index_by_factor"],
                         "allowed_deletion_index": leaf["allowed_deletion_index"], "configuration_status": status}
                local.append(entry)
                if status == "rationally feasible":
                    assert sid == 1042 and identity["projection_joint_class_index"] == 0 and index == 2
                    assert leaf["field_class_index_by_factor"] == [2] and len(leaf["allowed_deletion_index"]) == 16
                    assert len(leaf["full_column_by_allowed_index"]) == 16 and len(leaf["full_target"]) == 8
                    retained.append({"source_id": sid, **entry, "configuration": leaf["configuration"]})
        assert local == checked["verified_leaf_identity"] and len(local) == checked["verified_joint_leaf_count"]
        leaves.extend({"source_id": sid, **row} for row in local)
    assert shard_map == audit["verified_shard_sha256"] and len(shard_map) == 7
    assert len(retained) == 1
    statistic_fields = ["completed_parent_count", "completed_joint_leaf_count", "completed_allowed_column_count", "completed_norm_frame_row_count",
                        "rational_witness_count", "farkas_certificate_count", "retained_union_type_count", "retained_leaf_weighted_type_count",
                        "completed_all_zero_omission_count", "strict_same_sign_norm_certificate_count"]
    assert all(audit[name] == frame[name] for name in statistic_fields)
    assert [audit[name] for name in statistic_fields] == [4, 2008, 2554, 2918, 1, 2007, 16, 16, 20219, 1837]
    assert audit["fractional_rational_witness_count"] == audit["rational_witness_full_two_by_two_frame_identity_count"] == 1
    assert audit["producer_linear_programs_run_count"] == frame["linear_programs_run_count"] == 171
    assert len(leaves) == 2008 and sum(len(row["allowed_deletion_index"]) for row in leaves) == 2554
    assert audit["profile_statistic"] == {name: profile[name] for name in audit["profile_statistic"]}
    assert profile["square_comparison_count"] == 205446 and profile["completed_cartesian_signature_count"] == 22227
    assert profile["zero_factor_type_count"] == 29 and profile["completed_quadratic_factor_count"] == 6
    metadata = {sid: {"retained_union_deletion_index": fr[sid]["retained_union_deletion_index"]} for sid in LAST_ORDER}
    return family(LAST + "_frame.json", LAST + "_audit.json", LAST_ORDER, LAST_ORDER, {296, 586, 778}, metadata,
                  {"completion_kind": "independently audited saved numerical certificates with compressed profile byte bindings",
                   "scope_file": audit["scope_file"], "frame_scope_file": audit["frame_scope_file"],
                   "full_r1_domain_source_id": sorted(full_domain), "previous_completed_source_id": sorted(previous),
                   "cumulative_completed_source_id": sorted(full_domain), "cumulative_pending_source_id": [],
                   "cumulative_classification_complete": True, "verified_leaf_identity": leaves,
                   "verified_compressed_shard_sha256": shard_map, "verified_source_storage": storage_map,
                   "compressed_profile_decompressed_by_summary": False, "retained_primal_leaf": retained,
                   "statistic": {name: audit[name] for name in statistic_fields}, "profile_statistic": audit["profile_statistic"],
                   "integer_rational_witness_count": 0, "fractional_rational_witness_count": 1,
                   "historical_profile_and_frame_independent_audit_complete": False})


def inherited_quadratic_scope(inputs, baseline, source_id, prefix, expected, rejected):
    frame = inputs.json(prefix + "_frame.json")
    audit = inputs.json(prefix + "_audit.json")
    profile = inputs.json(prefix + "_profile.json")
    flags(frame, ["assessment_complete"])
    flags(audit, ["audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"])
    old, checked, classified = [by_id(data["candidate"])[source_id] for data in (frame, audit, profile)]
    assert old["complete"] is True and old["excluded"] is False
    assert checked["frame_audit"] == checked["profile_audit"] == "pass"
    assert checked["verified_leaf_identity"] == expected
    assert checked["inherited_support_rejected_branch"] == classified["support_rejected_branch"] == rejected
    ordinary_identity(inputs, baseline, source_id, old["ordinary_record_file"], old["ordinary_record_sha256"])
    rebuilt, retained = [], []
    assert len(old["branch"]) == len(classified["branch"]) == checked["inherited_branch_count"]
    for branch, raw_branch in zip(old["branch"], classified["branch"]):
        identity = branch["inherited_projection_identity"]
        assert all(raw_branch[name] == value for name, value in identity.items())
        inputs.check(identity["source_file"], identity["source_sha256"])
        assert branch["before_field_allowed_deletion_index"] == raw_branch["allowed_deletion_index"]
        assert branch["omitted_all_zero_joint_class"] == raw_branch["omitted_joint_class"]
        assert len(branch["leaf"]) == len(raw_branch["joint_class"])
        for leaf in branch["leaf"]:
            rebuilt.append({"inherited_projection_identity": identity, "joint_leaf_index": leaf["joint_leaf_index"],
                "field_class_index_by_factor": leaf["field_class_index_by_factor"], "allowed_deletion_index": leaf["allowed_deletion_index"],
                "configuration_status": leaf["configuration"]["status"]})
            if leaf["configuration"]["status"] == "rationally feasible":
                retained.append(leaf)
    assert rebuilt == expected and len(rebuilt) == checked["verified_joint_leaf_count"] and len(retained) == 1
    return old, checked, retained[0]


def check4(inputs, baseline):
    data, audit = [inputs.json(RANK4 + suffix) for suffix in (".json", "_audit.json")]
    flags(data, ["complete", "parent_excluded", "no_solver_kernel_or_sign_search"])
    flags(audit, ["audit_complete", "parent_excluded", "independent_standard_library_verifier",
                  "all_three_inherited_joint_classes_accounted_for", "support_case1_exactly_general_joint_class0",
                  "raw_F_characteristic_and_minimal_polynomial_identity_verified", "prior_rejected_branch_status_and_identity_verified"])
    assert data["source_id"] == audit["source_id"] == 4 and audit["audit"] == "pass"
    assert data["audit_status"] == "pending-independent"
    assert data["input_sha256"] == audit["input_sha256"] and len(data["input_sha256"]) == 9
    inputs.check_map(data["input_sha256"])
    inputs.check_map(audit["artifact_sha256"])
    assert audit["artifact_sha256"][RANK4 + ".py"] == data["producer_sha256"]
    identity = data["identity"]
    assert identity == audit["identity"] and identity["spectrum_key"] == baseline["keys"][4]
    assert identity["integer_spectrum_id"] == 28 and identity["general_joint_class_count"] == 3
    assert identity["general_retained_joint_class_index"] == [0, 1]
    assert identity["support_retained_case_index"] == [1] and identity["support_retained_joint_class_index"] == [0]
    allowed = [3, 4, 13, 20, 28, 43]
    assert identity["allowed_deletion_index"] == allowed
    ordinary_identity(inputs, baseline, 4, identity["ordinary_record_file"], identity["ordinary_record_sha256"])
    general = by_id(inputs.json("spectral_rank_one_general.json")["candidate"])[4]
    general_audit = by_id(inputs.json("spectral_rank_one_general_audit.json")["candidate"])[4]
    support = by_id(inputs.json("spectral_projection_support.json")["candidate"])[4]
    support_audit = by_id(inputs.json("spectral_projection_support_audit.json")["candidate"])[4]
    assert general["record_file"] == general_audit["record_file"] == identity["ordinary_record_file"]
    assert general["record_sha256"] == general_audit["record_sha256"] == identity["ordinary_record_sha256"]
    assert len(general["joint_class"]) == general_audit["joint_branch_count"] == 3
    assert [row["allowed_deletion_index"] for row in general["joint_class"]] == [allowed, [0, 12, 22, 45], [5, 30]]
    assert [row["configuration"]["status"] for row in general["joint_class"]] == ["rationally feasible", "rationally feasible", "infeasible"]
    assert support["complete"] is True and support_audit["audit"] == "pass"
    assert len(support["case"]) == 3 and support["projection_branch_count"] == support_audit["projection_branch_count"] == 2
    assert support["case"][1]["allowed_deletion_index"] == allowed and support["case"][1]["excluded"] is False
    assert support["case"][2]["allowed_deletion_index"] == [0, 12, 22, 45] and support["case"][2]["excluded"] is True
    assert data["prior_rejected_branch"] == audit["prior_rejected_branch"]
    assert [row["joint_class_index"] for row in data["prior_rejected_branch"]] == [1, 2]
    assert data["deletion"]["Q_target"] == audit["deletion_target_reconstructed_from_x_variable_cofactors"] == [59, -59, -531, 77, 364]
    assert data["deletion"]["type"] == audit["all_six_allowed_deletion_types_verified"]
    assert [row["deletion_index"] for row in data["deletion"]["type"]] == allowed
    obstruction = data["obstruction"]
    assert obstruction == audit["obstruction"]
    assert obstruction["support_count"] == 52 and obstruction["zero_count"] == 7
    assert obstruction["remaining_gram_rank_bound"] == 5 and obstruction["rank_bound"] == "175/31"
    assert obstruction["gram_trace"] == 35 and obstruction["gram_squared_trace"] == 217 and obstruction["integer_gap"] == 140
    return family(RANK4 + ".json", RANK4 + "_audit.json", {4}, {4}, {4}, {4: {"retained_union_deletion_index": []}},
                  {"completion_kind": "independently audited complete-branch zero-projector principal Gram rank contradiction",
                   "inherited_identity": identity, "prior_rejected_branch": data["prior_rejected_branch"],
                   "complete_count_row_count": 5, "complete_count_column_count": 6, "rank_obstruction": obstruction,
                   "historical_producer_audit_status": "pending-independent", "whole_parent_excluded": True})


def check13(inputs, baseline):
    data, audit = [inputs.json(REGIME13 + suffix) for suffix in (".json", "_numeric_audit.json")]
    flags(data, ["assessment_complete", "parent_excluded"])
    flags(audit, ["audit_complete", "parent_excluded", "complete_incoming_coverage_verified", "all_four_prescribed_regimes_excluded", "standard_library_only"])
    assert data["source_id"] == audit["source_id"] == 13 and audit["audit"] == "pass"
    assert data["failure"] is None and audit["failure"] is None and data["independent_audit_complete"] is False
    inputs.check(REGIME13 + ".py", data["producer_sha256"])
    inputs.check_map(audit["artifact_sha256"])
    inputs.check(REGIME13 + "_numeric_audit.py", audit["auditor_sha256"])
    inputs.check(REGIME13 + "_theory_audit.md", audit["theory_audit_sha256"])
    assert data["input_sha256"] == audit["verified_producer_input_sha256"]
    assert len(data["input_sha256"]) == audit["verified_producer_input_count"] == 39
    assert len(audit["input_sha256"]) == audit["input_count"] == 41
    inputs.check_map(data["input_sha256"])
    inputs.check_map(audit["input_sha256"])
    certificate = data["certificate"]
    assert len(certificate) == audit["verified_producer_certificate_field_count"] == 43
    binding = certificate["binding"]
    assert binding["complete_incoming_coverage_verified"] is True
    merged = {}
    for mapping in binding["input_maps"].values():
        for name, digest in mapping.items():
            assert name not in merged or merged[name] == digest
            merged[name] = digest
        inputs.check_map(mapping)
    assert len(merged) == audit["verified_incoming_map_union_count"] == 35
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_two",
                  "source_file": "spectral_low_rank_projection_screen_record/source-13.json",
                  "source_sha256": "d001ef14a2a25a18cb50174494df61e44b37ff8b932455a5ced7febd9fda0cd6",
                  "projection_joint_class_index": 3}
    allowed = [1, 2, 7, 11, 13, 19, 27]
    expected = [{"inherited_projection_identity": projection, "joint_leaf_index": 0, "field_class_index_by_factor": [0],
                 "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}]
    assert binding["inherited_projection_identity"] == projection and binding["allowed_deletion_index"] == allowed
    assert binding["verified_leaf_identity"] == audit["verified_leaf_identity"] == expected
    assert binding["inherited_support_rejected_branch"] == []
    old, checked, leaf = inherited_quadratic_scope(inputs, baseline, 13, "spectral_quadratic_field", expected, [])
    assert binding["verified_inherited_branch"] == checked["verified_inherited_branch"]
    assert binding["ordinary_record_file"] == old["ordinary_record_file"] and binding["ordinary_record_sha256"] == old["ordinary_record_sha256"]
    assert certificate["full_column_by_allowed_index"] == [list(map(str, column)) for column in leaf["full_column_by_allowed_index"]]
    assert certificate["full_target"] == leaf["full_target"] and audit["full_count_matrix_shape"] == [7, 7]
    assert certificate["coefficient_rank"] == certificate["augmented_rank"] == audit["coefficient_rank"] == audit["augmented_rank"] == 5
    assert certificate["affine_dimension"] == audit["affine_dimension"] == 2
    assert audit["independent_count_minor_determinant"] == "68"
    for name in ("affine_origin", "f_direction", "g_direction", "prescribed_count_regime", "unordered_type_kernel"):
        assert certificate[name] == audit[name]
    assert certificate["forced_type13_count"] == "18"
    assert certificate["type13_count_multiplier"] == ["-52/17", "0", "0", "8/17", "7/17", "4/17", "-1/17"]
    assert len(certificate["prescribed_count_regime"]) == 4
    assert [(row["f"], row["g"]) for row in certificate["prescribed_count_regime"]] == [(6, 2), (4, 3), (2, 4), (3, 4)]
    assert certificate["beta_ascending"] == leaf["factor_frame"][0]["beta_ascending"]
    assert audit["verified_beta_square_identity_count"] == 7 and audit["verified_weighted_unordered_kernel_count_including_diagonal"] == 28
    assert certificate["g2_certificate"]["all_ones_quadratic_form_upper"] == audit["g2_scalar_audit"]["all_ones_upper"] == "-6/7"
    assert certificate["g3_certificate"]["v_rank_lower"] == audit["g3_scalar_audit"]["rank_lower_bound"] == 12
    assert certificate["g3_certificate"]["v_rank_upper"] == audit["g3_scalar_audit"]["V_rank_upper_bound"] == 8
    assert certificate["g3_certificate"]["type13_count"] == audit["g3_scalar_audit"]["type13_count"] == 18
    assert certificate["g4_certificate"]["actual_type19_norm"] == audit["g4_scalar_audit"]["type19_actual_norm_squared"] == "30/13"
    assert certificate["g4_certificate"]["forced_type19_norm"] == audit["g4_scalar_audit"]["type19_forced_norm_squared"] == "4/13"
    assert audit["unknown_projector_matrix_constructed"] is False
    return family(REGIME13 + ".json", REGIME13 + "_numeric_audit.json", {13}, {13}, {13}, {13: {"retained_union_deletion_index": []}},
                  {"completion_kind": "independently audited complete-leaf count reduction and four analytic geometry regimes",
                   "verified_leaf_identity": expected, "inherited_support_rejected_branch": [],
                   "complete_count_row_count": 7, "complete_count_column_count": 7, "row_rank": 5, "affine_dimension": 2,
                   "forced_type13_count": 18, "type13_count_multiplier": certificate["type13_count_multiplier"],
                   "prescribed_count_regime": certificate["prescribed_count_regime"], "capacity_certificate": certificate["capacity_certificate"],
                   "g2_scalar_audit": audit["g2_scalar_audit"], "g3_scalar_audit": audit["g3_scalar_audit"], "g4_scalar_audit": audit["g4_scalar_audit"],
                   "all_four_prescribed_regimes_excluded": True, "historical_producer_independent_audit_complete": False, "whole_parent_excluded": True})


def check79(inputs, baseline):
    data, audit = [inputs.json(SIGN79 + suffix) for suffix in (".json", "_audit.json")]
    flags(data, ["assessment_complete", "source79_excluded", "complete_inherited_surviving_leaf_coverage_verified"])
    flags(audit, ["audit_complete", "source79_excluded", "complete_inherited_surviving_leaf_coverage_verified",
                  "all_fourteen_producer_input_sha256_verified", "producer_program_and_output_sha256_verified",
                  "all_producer_count_spectrum_square_normalization_and_congruence_claims_verified", "independent_pure_theory_audit_bound"])
    assert data["source_id"] == audit["source_id"] == 79 and data["new_excluded_parent_source_id"] == audit["new_excluded_parent_source_id"] == [79]
    assert data["producer_sha256"] == audit["released_producer_program_sha256"]
    inputs.check(SIGN79 + ".py", data["producer_sha256"])
    inputs.check(SIGN79 + ".json", audit["released_producer_output_sha256"])
    inputs.check(SIGN79 + "_audit.py", audit["auditor_sha256"])
    assert len(data["input_sha256"]) == 14 and len(audit["verified_input_sha256"]) == 16
    inputs.check_map(data["input_sha256"])
    inputs.check_map(audit["verified_input_sha256"])
    allowed = [2, 4, 8, 31, 70, 98, 169, 246, 552, 805]
    assert data["allowed_deletion_index"] == audit["allowed_deletion_index"] == allowed
    incoming = {"source_id": 79, "inherited_branch_index": 1, "support_case_index": 3, "family": "rank_one",
                "source_file": "spectral_rank_one_general.json", "source_sha256": "81e61946830d3d701c0328512bdc55fa0eae8e313a73f820b21d801e394b2eef",
                "projection_joint_class_index": 2, "joint_leaf_index": 0, "field_class_index_by_factor": [0]}
    assert data["incoming_leaf_identity"] == audit["incoming_leaf_identity"] == [incoming]
    assert data["incoming_frozen_total_joint_leaf_count"] == audit["incoming_frozen_total_joint_leaf_count"] == 112
    assert data["incoming_retained_joint_leaf_count"] == audit["incoming_retained_joint_leaf_count"] == 1
    rejected = [{"support_case_index": 1, "family": "rank_one", "source_file": "spectral_rank_one_general.json", "projection_joint_class_index": 0}]
    assert audit["preceding_rejected_support_branch_bound"] == rejected[0]
    previous_audit = by_id(inputs.json("spectral_quadratic_field_remaining_audit.json")["candidate"])[79]
    expected = previous_audit["verified_leaf_identity"]
    assert len(expected) == 112
    old, checked, leaf = inherited_quadratic_scope(inputs, baseline, 79, "spectral_quadratic_field_remaining", expected, rejected)
    retained = [row for row in expected if row["configuration_status"] == "rationally feasible"]
    projection = {name: incoming[name] for name in ("inherited_branch_index", "support_case_index", "family", "source_file", "source_sha256", "projection_joint_class_index")}
    assert retained == [{"inherited_projection_identity": projection, "joint_leaf_index": 0, "field_class_index_by_factor": [0],
                         "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}]
    count, verified = data["count"], audit["count"]
    assert count["full_row_count"] == verified["full_row_count"] == 8 and count["full_column_count"] == verified["full_column_count"] == 10
    assert count["full_column_by_allowed_index"] == [list(map(str, column)) for column in verified["full_column_by_allowed_index"]]
    assert verified["full_column_by_allowed_index"] == leaf["full_column_by_allowed_index"]
    assert count["full_target"] == list(map(str, verified["full_target"])) == leaf["full_target"]
    assert count["rank"] == verified["rank"] == 6 and count["affine_dimension"] == verified["affine_dimension"] == 4
    assert len(count["six_original_row_identity"]) == len(verified["six_verified_original_row_identity"]) == 6
    for original, checked_row in zip(count["six_original_row_identity"], verified["six_verified_original_row_identity"]):
        for name in ("name", "coefficient_in_allowed_order", "target", "original_row_multiplier"):
            assert original[name] == checked_row[name]
        assert original["every_full_column_and_target_verified"] is True and checked_row["all_ten_full_columns_and_target_verified"] is True
    for name in ("integral_nonnegative_witness", "integral_count_alone_excluded", "forced_n169_values", "n70_modulo3", "n70_lower_bound",
                 "n8_upper_bound_when_n169_is2", "n2_lower_bound", "four_type_even_sum", "active_count_sum"):
        assert count[name] == verified[name]
    assert count["integral_count_alone_excluded"] is False and count["active_count_sum"] == 14
    orthogonal, checked_orthogonal = data["orthogonality"], audit["orthogonality"]
    for name in ("active_type", "lambda9_beta_constant_row_scaled4", "lambda9_beta_negative_slope_row_scaled4",
                 "lambda9_sign_sum_integer_null_direction", "all_active_counts_forced_even", "lambda14_positive_amplitude_by_allowed_index",
                 "lambda9_lambda14_product_sign_coefficient", "uses_actual_coordinate_product_signs_not_independent_aggregate_signs",
                 "lambda14_beta_negative_slope_row_scaled4", "S_coefficient_in_allowed_order", "four_type_indicator_in_allowed_order",
                 "exact_mod4_difference_quotient", "S_modulo4_from_rational_eigenvector_orthogonality",
                 "S_modulo4_from_quadratic_eigenvector_orthogonality", "incompatible_residues_verified"):
        assert orthogonal[name] == checked_orthogonal[name]
    assert orthogonal["lambda9_sign_sums_forced_zero"] is True and checked_orthogonal["lambda9_sign_sums_forced_zero_by_count_bounds"] is True
    assert orthogonal["S_modulo4_from_rational_eigenvector_orthogonality"] == 2 and orthogonal["S_modulo4_from_quadratic_eigenvector_orthogonality"] == 0
    return family(SIGN79 + ".json", SIGN79 + "_audit.json", {79}, {79}, {79}, {79: {"retained_union_deletion_index": []}},
                  {"completion_kind": "independently audited complete-leaf count and actual-eigenvector-sign congruence contradiction",
                   "verified_leaf_identity": expected, "sole_retained_leaf_identity": retained[0], "inherited_support_rejected_branch": rejected,
                   "inherited_joint_leaf_count": 112, "inherited_infeasible_joint_leaf_count": 111,
                   "complete_count_row_count": 8, "complete_count_column_count": 10, "row_rank": 6, "affine_dimension": 4,
                   "six_original_row_identity": count["six_original_row_identity"], "orthogonality_certificate": orthogonal,
                   "integral_count_alone_excluded": False, "whole_parent_excluded": True})


def check968(inputs, baseline):
    data, audit = [inputs.json(COUNT968 + suffix) for suffix in (".json", "_audit.json")]
    flags(data, ["assessment_complete", "producer_certificate_complete", "complete_inherited_source_scope_verified", "complete_sole_retained_leaf_verified"])
    flags(audit, ["assessment_complete", "audit_complete", "parent_excluded", "complete_inherited_source_scope_verified",
                  "complete_sole_retained_leaf_verified", "no_nonnegative_integer_count_vector", "full_affine_space_verified"])
    assert data["source_id"] == audit["source_id"] == 968 and audit["status"] == "pass"
    assert data["independent_audit_complete"] is False and data["source_exclusion_pending_independent_audit"] is True
    inputs.check(COUNT968 + ".py", data["producer_sha256"])
    inputs.check(COUNT968 + ".json", audit["producer_json_sha256"])
    inputs.check(COUNT968 + "_audit.py", audit["audit_program_sha256"])
    assert data["verified_input_sha256"] == audit["verified_input_sha256"] and len(data["verified_input_sha256"]) == 6
    inputs.check_map(data["verified_input_sha256"])
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_two",
                  "source_file": "spectral_low_rank_projection_screen_record/source-968.json",
                  "source_sha256": "538f97fcef49e1ff1e32783498408ba80c7a46a9a2bad1473183e1619c2ffac8",
                  "projection_joint_class_index": 3}
    allowed = [1, 3, 5, 13, 14, 25, 59, 75]
    expected = [{"inherited_projection_identity": projection, "joint_leaf_index": index,
                 "field_class_index_by_factor": [index], "allowed_deletion_index": domain,
                 "configuration_status": "rationally feasible" if index == 0 else "infeasible"} for index, domain in enumerate((allowed, [2]))]
    assert data["old_joint_leaf_identity_and_status"] == audit["verified_prior_leaf_identity"] == expected
    assert data["retained_leaf_identity"] == audit["retained_leaf_identity"] == expected[0]
    assert data["old_joint_leaf_count"] == 2 and data["old_infeasible_joint_leaf_count"] == 1
    assert data["old_support_rejected_branch"] == []
    old, checked, leaf = inherited_quadratic_scope(inputs, baseline, 968, "spectral_quadratic_field", expected, [])
    assert data["allowed_deletion_index"] == audit["allowed_deletion_index"] == allowed
    assert data["full_count_matrix"] == audit["full_count_matrix"]
    assert list(map(list, zip(*data["full_count_matrix"]))) == [list(map(str, column)) for column in leaf["full_column_by_allowed_index"]]
    assert data["full_count_target"] == audit["full_count_target"] == leaf["full_target"]
    assert len(data["full_count_matrix"]) == len(data["full_count_target"]) == 8
    assert data["row_rank"] == data["augmented_rank"] == audit["row_rank"] == audit["augmented_rank"] == 6 and data["affine_dimension"] == 2
    assert data["beta_ascending_by_type"] == audit["beta_ascending_by_type"] == leaf["factor_frame"][0]["beta_ascending"]
    assert len(data["three_integer_row_certificate"]) == len(audit["integer_count_certificate"]) == 3
    for original, verified in zip(data["three_integer_row_certificate"], audit["integer_count_certificate"]):
        for left, right in (("name", "name"), ("full_eight_row_integer_multiplier", "row_multiplier"),
                            ("column_evaluation_in_allowed_order", "column_product"), ("target_evaluation", "target_product"),
                            ("normalization_divisor", "positive_scale"), ("normalized_column_evaluation", "normalized_column_product"),
                            ("normalized_target_evaluation", "normalized_target")):
            assert original[left] == verified[right]
    contradiction = data["integer_count_contradiction"]
    assert contradiction == {"parameter_deletion_type": 75, "divisibility_modulus": 3, "coprime_coefficients": [3, 4],
        "lower_bound": "54/17", "upper_bound": "30/7", "strict_enclosing_consecutive_multiples": [3, 6],
        "nonnegative_count_types_used": [1, 14, 25], "contains_no_multiple_of_three": True}
    assert audit["forced_divisor_of_n75"] == 3 and audit["n75_lower_bound"] == "54/17" and audit["n75_upper_bound"] == "30/7"
    assert audit["n75_over_three_strict_integer_bracket"] == [1, 2]
    return family(COUNT968 + ".json", COUNT968 + "_audit.json", {968}, {968}, {968}, {968: {"retained_union_deletion_index": []}},
                  {"completion_kind": "independently audited complete-leaf three-row integer-count contradiction",
                   "verified_leaf_identity": expected, "inherited_support_rejected_branch": [], "earlier_infeasible_field_leaf_index": [1],
                   "complete_count_row_count": 8, "complete_count_column_count": 8, "row_rank": 6, "affine_dimension": 2,
                   "three_integer_row_certificate": data["three_integer_row_certificate"], "integer_count_contradiction": contradiction,
                   "historical_producer_independent_audit_complete": False,
                   "historical_producer_source_exclusion_pending_independent_audit": True, "whole_parent_excluded": True})


def check_complete_groups(inputs, final_evidence):
    assert ROOT_ACCEPTED_SOURCE_ID == [4, 13, 79, 296, 586, 778, 968]
    assert all(len(digest) == 64 and set(digest) <= set("0123456789abcdef") for digest in final_evidence.values())
    inputs.check(LAST + "_input.json", LAST_MANIFEST_SHA)
    manifest = inputs.json(LAST + "_input.json")
    flags(manifest, ["manifest_complete", "independent_audit_complete", "collection_classification_complete"])
    assert manifest["selected_source_id"] == LAST_ORDER and manifest["new_excluded_source_id"] == [296, 586, 778]
    assert manifest["retained_source_id"] == [1042] and manifest["collection_pending_source_id"] == []
    assert len(manifest["collection_completed_source_id"]) == 28
    for name, count in (("frozen_new_artifact_sha256", 74), ("all_input_sha256", 96), ("frozen_b25_artifact_sha256", 18),
                        ("frozen_b24_artifact_sha256", 18), ("frozen_b23_artifact_sha256", 20), ("frozen_b22_summary_artifact_sha256", 6)):
        assert len(manifest[name]) == count
        inputs.check_map(manifest[name])
    assert manifest["new_artifact_count_excluding_manifest"] == 74 and manifest["new_artifact_count_including_manifest"] == 75
    assert manifest["all_input_file_count"] == 96
    assert set(manifest["new_artifact_byte_length"]) == set(manifest["frozen_new_artifact_sha256"])
    for name, count in manifest["new_artifact_byte_length"].items():
        assert len(inputs.read(name)) == count
    groups = {"last_r1": sorted(set(manifest["frozen_new_artifact_sha256"]) | {LAST + "_input.json"}), **FINAL_SINGLETON_GROUPS}
    required = set().union(*(set(names) for names in groups.values()))
    assert sum(len(names) for names in groups.values()) == len(required) == 104 and set(final_evidence) == required
    assert {name: len(files) for name, files in groups.items()} == {"last_r1": 75, "source4": 7, "source13": 6, "source79": 6, "source968": 10}
    assert final_evidence[LAST + "_input.json"] == LAST_MANIFEST_SHA
    assert all(final_evidence[name] == digest for name, digest in manifest["frozen_new_artifact_sha256"].items())
    audit = inputs.json(LAST + "_audit.json")
    inputs.check(manifest["independent_audit_file"], manifest["independent_audit_sha256"])
    assert manifest["independent_audit_file"] == LAST + "_audit.json"
    assert manifest["profile_statistic"] == audit["profile_statistic"]
    storage = {row["source_id"]: row for row in manifest["classified_parent_storage"]}
    assert set(storage) == set(LAST_ORDER)
    assert all(storage[row["source_id"]] == row["verified_source_storage"] for row in audit["candidate"])
    mathematical_parts = {part["file"]: part["compressed_sha256"] for item in storage.values() for part in item["part"]}
    assert mathematical_parts == audit["verified_shard_sha256"] and len(mathematical_parts) == manifest["classification_shard_count"] == 7
    assert manifest["metadata_test_shard_count"] == 40
    assert len([name for name in groups["last_r1"] if name.endswith(".json.gz")]) == 47
    assert manifest["classification_compressed_byte_length"] == sum(part["compressed_byte_length"] for item in storage.values() for part in item["part"])
    assert manifest["classification_uncompressed_byte_length"] == sum(item["uncompressed_parent_byte_length"] for item in storage.values())
    assert manifest["classification_compressed_byte_length"] == 9991881 and manifest["classification_uncompressed_byte_length"] == 87865628
    assert manifest["mathematical_program_run_during_manifest_creation"] is False
    inputs.check(COUNT968 + "_manifest.json", COUNT968_MANIFEST_SHA)
    count968 = inputs.json(COUNT968 + "_manifest.json")
    flags(count968, ["source_excluded", "producer_and_independent_audit_complete", "independent_theory_review_passed",
                     "root_pre_execution_theory_and_full_producer_static_review_passed", "historical_producer_pending_audit_flags_preserved"])
    assert count968["source_id"] == 968 and count968["count_matrix_dimension"] == [8, 8]
    assert count968["incoming_joint_leaf_count"] == 2 and count968["incoming_infeasible_joint_leaf_count"] == 1
    assert count968["incoming_support_rejected_branch_count"] == 0
    assert count968["completion_artifact"] == COUNT968 + "_audit.json"
    completed = inputs.json(count968["completion_artifact"])
    assert all(completed[name] == value for name, value in count968["required_completion_field"].items())
    count968_files = {row["file"]: row["sha256"] for row in count968["file"]}
    assert len(count968_files) == len(count968["file"]) == 9
    assert set(count968_files) | {COUNT968 + "_manifest.json"} == set(groups["source968"])
    inputs.check_map(count968_files)
    for row in count968["file"]:
        assert len(inputs.read(row["file"])) == row["byte_count"]
        assert final_evidence[row["file"]] == row["sha256"]
    assert final_evidence[COUNT968 + "_manifest.json"] == COUNT968_MANIFEST_SHA
    inputs.check_map(final_evidence)
    return groups


def combine(baseline, families):
    raw = {name: value["excluded"] for name, value in families.items()}
    assert list(families) == METHOD and list(raw.values()) == EXPECTED_CUT
    raw_union = set.union(*raw.values())
    assert raw_union == set(ROOT_ACCEPTED_SOURCE_ID) and len(raw_union) == sum(map(len, raw.values())) == 7
    assert raw_union <= baseline["remaining"]
    selected = set.union(*(value["selected"] for value in families.values()))
    completed = set.union(*(value["completed"] for value in families.values()))
    pending = set.union(*(value["pending"] for value in families.values()))
    assert selected == completed == raw_union | {1042} and len(selected) == 8 and pending == set()
    assigned, remaining = baseline["excluded"] | raw_union, baseline["remaining"] - raw_union
    assert len(assigned) == 1703 and len(remaining) == 15
    assert {4, 79, 296, 586, 778} <= baseline["simple"] and {13, 968} <= baseline["no_simple"]
    assert len(remaining & baseline["simple"]) == 11 and len(remaining & baseline["no_simple"]) == 4
    assert not remaining & baseline["high_only"]
    methods = {name: set(ids) for name, ids in baseline["methods"].items()}
    assert not set(METHOD) & set(methods)
    methods.update(raw)
    assert set.union(*methods.values()) == assigned and sum(map(len, methods.values())) == len(assigned)
    r1 = families[METHOD[0]]["coverage"]
    r1_completed, r1_domain = [set(r1[name]) for name in ("cumulative_completed_source_id", "full_r1_domain_source_id")]
    r1_norm_excluded = set(baseline["r1"]["norm_frame_excluded_source_id"]) | raw[METHOD[0]]
    assert r1_completed == r1_domain and len(r1_domain) == 28 and len(r1_norm_excluded) == 19
    stage_retained = r1_completed - r1_norm_excluded
    assert len(stage_retained) == 9 and stage_retained - remaining == {79, 129, 217}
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
            row[name + "_status"] = "excluded" if sid in value["excluded"] else "retained" if sid in value["completed"] else "outside-selected-scope"
            row[name + "_parent_complete"] = sid in value["completed"]
            row[name + "_parent_independently_audited"] = sid in value["completed"]
            row[name + "_pending"] = False
            if sid in value["completed"]:
                row[name + "_source_file"] = value["parent_source_file"][sid]
                row[name + "_retained_union_deletion_index"] = value["metadata"][sid]["retained_union_deletion_index"]
        row["r1_quadratic_latest_classification_status"] = ("audited-infeasible" if sid in r1_norm_excluded
            else "audited-rationally-feasible" if sid in r1_completed else "outside-full-domain")
        row["r1_quadratic_latest_classification_complete"] = sid in r1_completed
        candidate.append(row)
    cumulative = {"selected_source_id": sorted(r1_domain), "selected_parent_count": 28,
                  "completed_source_id": sorted(r1_completed), "completed_parent_count": 28,
                  "pending_source_id": [], "pending_parent_count": 0,
                  "assessment_complete": True, "independent_audit_complete": True,
                  "norm_frame_excluded_source_id": sorted(r1_norm_excluded), "norm_frame_retained_source_id": sorted(stage_retained),
                  "completed_still_globally_remaining_source_id": sorted(r1_completed & remaining),
                  "norm_frame_retained_but_globally_excluded_source_id": sorted(stage_retained - remaining),
                  "scope_rule": "The complete 28-parent rational quadratic norm-frame classification does not assert Seidel existence or global exclusion completeness; downstream complete proofs may exclude a retained parent"}
    return {"format_version": 1, "frozen_batch": "B26", "summary_complete": True,
            "source_file": SOURCE, "source_sha256": SOURCE_SHA, "source_count": 1718, "source_enumeration_complete": True,
            "baseline_summary_file": BASE, "baseline_summary_sha256": BASE_FILES[BASE],
            "baseline_audit_file": BASE_AUDIT, "baseline_audit_sha256": BASE_FILES[BASE_AUDIT],
            "previous_seventy_two_summary_files_unchanged": True, "baseline_excluded_count": 1696, "baseline_remaining_count": 22,
            "new_method_priority_order": METHOD, "new_excluded_source_id": sorted(raw_union), "new_excluded_count": 7,
            "raw_new_evidence_source_id": {name: sorted(ids) for name, ids in raw.items()}, "new_method_source_id": {name: sorted(ids) for name, ids in raw.items()},
            "new_evidence_raw_exclusion_count": 7, "new_evidence_union_count": 7, "new_evidence_duplicate_count": 0,
            "new_evidence_overlap_source_id": {}, "new_evidence_already_excluded_source_id": [], "new_evidence_already_excluded_count": 0,
            "selected_evidence_already_excluded_source_id": [], "selected_evidence_already_excluded_count": 0,
            "new_evidence_selected_source_id": sorted(selected), "new_evidence_selected_parent_count": 8,
            "new_evidence_completed_source_id": sorted(completed), "new_evidence_completed_parent_count": 8,
            "new_evidence_pending_source_id": [], "new_evidence_pending_parent_count": 0, "all_selected_new_evidence_parents_examined": True,
            "deduplication_rule": "All seven complete parent exclusions are mutually disjoint final-B25 survivors; the fully audited source1042 rational leaf remains unexcluded",
            "exclusion_method_count": {name: len(ids) for name, ids in methods.items()}, "method_source_id": {name: sorted(ids) for name, ids in methods.items()},
            "unconditional_excluded_count": len(assigned), "remaining_count": len(remaining), "remaining_ordinary_feasible_count": len(remaining),
            "ordinary_pending_count": 0, "ordinary_completed_count": 1214, "ordinary_excluded_count": 572,
            "ordinary_rationally_feasible_count": 642, "deletion_complete": False, "admissible_deletion_complete": True,
            "simple_integer_classification_domain_count": 642, "simple_integer_spectrum_count": 289, "no_simple_integer_spectrum_count": 353,
            "remaining_simple_integer_count": 11, "remaining_no_simple_integer_count": 4,
            "profile_high_degree_only_source_id": sorted(baseline["high_only"]), "remaining_high_degree_only_count": 0,
            "remaining_high_degree_only_source_id": [], "remaining_no_simple_integer_with_simple_quadratic_count": 4,
            "previous_r1_quadratic_cumulative_coverage": baseline["r1"], "r1_quadratic_cumulative_coverage": cumulative,
            "inherited_simple_integer_classification_recomputed": False, "conditional_geometric_cases_counted_as_new_spectra": False,
            "lp_or_old_mathematical_verification_rerun": False, "compressed_profile_decompressed_by_summary": False, "matrix_existence_status": "unsolved",
            "status_count": dict(sorted(Counter(row["status"] for row in candidate).items())),
            "excluded_source_id": sorted(assigned), "remaining_source_id": sorted(remaining), "candidate": candidate}


def assess(inputs, final_evidence):
    baseline = load_baseline(inputs)
    groups = check_complete_groups(inputs, final_evidence)
    inputs.check_map(CONDITIONAL_MM_INPUT_SHA256)
    assert not set(CONDITIONAL_MM_INPUT_SHA256) & set(final_evidence)
    families = {METHOD[0]: check_last(inputs, baseline), METHOD[1]: check4(inputs, baseline), METHOD[2]: check13(inputs, baseline),
                METHOD[3]: check79(inputs, baseline), METHOD[4]: check968(inputs, baseline)}
    result = combine(baseline, families)
    result.update({"scope": "B26 complete-parent union of the last four R1 quadratic classifications and final source4,13,79,968 proofs; the full R1 domain is classified but matrix existence remains unresolved",
                   "root_accepted_source_id": ROOT_ACCEPTED_SOURCE_ID,
                   "fixed_new_evidence_file_sha256": dict(sorted(final_evidence.items())), "complete_evidence_group_file": groups,
                   "conditional_mm_input_sha256": CONDITIONAL_MM_INPUT_SHA256,
                   "conditional_mm_new_case": "C4+D4 excluded only within its specified MM geometric branch; no additional global spectrum exclusion",
                   "family_coverage": {name: value["coverage"] for name, value in families.items()},
                   "whole_parent_completion_gate": "Every counted parent has complete inherited alternative coverage and a frozen independent numerical audit plus accepted theory proof",
                   "classification_completion_rule": "All 28 R1 quadratic parents are independently classified; this completion concerns rational norm-frame necessary conditions only",
                   "excluded_from_union_scope": ["conditional K2 and K3 geometry", "conditional MM graph exclusions as standalone global spectrum exclusions",
                       "later source16,25,80,263,3 investigations and all other evidence outside the fixed B26 proof groups"],
                   "limitation": "Remaining rational counts and projected frames do not construct Seidel matrices; complete frozen metadata union and complete R1 classification do not mean the exploration is complete."})
    return result, baseline["snapshot"]


def markdown(result):
    methods = "\n".join(f"| `{name}` | {count} |" for name, count in result["exclusion_method_count"].items())
    groups = "\n".join(f"| `{name}` | {len(files)} |" for name, files in result["complete_evidence_group_file"].items())
    remaining = ", ".join(map(str, result["remaining_source_id"]))
    r1 = result["r1_quadratic_cumulative_coverage"]
    stage_retained = ", ".join(map(str, r1["norm_frame_retained_source_id"]))
    global_r1 = ", ".join(map(str, r1["completed_still_globally_remaining_source_id"]))
    return f"""# 最后四父二次域分类与完整局部证据的冻结谱联合

## 结果

本记录固定 **B26** 的完整 1718 谱源，继承最终 B25 的 1696 项排除。新增完整父谱排除 **`[4,13,79,296,586,778,968]`** 共七项，均属于 B25 的二十二个存留谱，互不重叠。因此累计排除 **1703** 谱，剩余 **15 = 11 含简单整数根 + 4 无简单整数根** 谱。

当前存留 source 为：

`[{remaining}]`

| 排除方法 | 唯一归属谱数 |
| --- | ---: |
{methods}

完整逐谱系数键、历史证据与当前状态见 [{PREFIX}.json]({PREFIX}.json)。七十二份历史 summary 文件保持原字节。普通有理存留域的 289/353 简单整数根分类沿已审来源继承。

## R1 二次域分类完成

[最后四父的完整记录](spectral_quadratic_field_last_profile.md) 与[独立审计](spectral_quadratic_field_last_audit.json) 完成 `[296,586,778,1042]`。全部继承分支、支撑拒绝、联合叶与全零遗漏均已独审核对：source 296、586、778 排除；source 1042 保留唯一分数有理见证。

| 完成范围 | 数量 |
| --- | ---: |
| 父谱 | 4 |
| 简单二次因子 | 6 |
| 继承保留分支 | 9 |
| 既有支撑拒绝分支 | 4 |
| 平方类 | 1760 |
| 保存的平方判定 | 205446 |
| Cartesian 签名 | 22227 |
| 全零遗漏签名 | 20219 |
| 因子加权零类型 | 29 |
| 非空联合叶 | 2008 |
| 允许列使用次数 | 2554 |
| 范数帧行 | 2918 |
| 已审不可行证书 | 2007 |
| 分数有理见证 | 1 |

2007 个不可行证书中，1837 个来自范数行严格同号条件；生产过程另执行 171 次 LP。唯一有理见证的完整二乘二帧恒等式也已独审。本次汇总只核对保存的元数据与哈希，不重复这些计算。

source 1042 的唯一存留叶为继承分支 0、原支撑 case 1、旧奇秩一 joint class 0、joint leaf 2、field class `[2]`。其完整允许域有十六型：

`[6,13,21,22,77,82,124,170,195,257,330,381,385,458,545,605]`

完整计数系统为八行十六列。保存见证的正坐标为 `n6=3, n13=115/6, n21=49/6, n77=103/6, n124=32/3, n330=5/6`；其余允许坐标在这个见证中为零。此见证不证明计数唯一，也没有删除这些零坐标类型。

累计 R1 二次域全域现在为 **28 父全部完成、零父待查**，全域 `assessment_complete=true`、`independent_audit_complete=true`。范数帧阶段累计排除十九父、保留九父 **`[{stage_retained}]`**；其中 `[79,129,217]` 已由后续完整证据全局排除。当前该域仍全局存留 **`[{global_r1}]`**。

JSON 保存 B25 的历史全域记录：当时仍为 24/28、四父待查，两项全域完成标志均为 false；此前的逐谱最新分类状态同样单独保留。当前的完成标志只说明这二十八父的有理二次域必要条件分类完成，不说明矩阵存在性已经解决。

## Source 4 的七坐标秩矛盾

[主证明](spectral_integer_source4_preflight.md)、[独立理论审查](spectral_integer_source4_preflight_theory_audit.md) 与[独立数值审计](spectral_integer_source4_preflight_audit.json) 覆盖全部三个旧秩一分支。支撑 case 2 的 joint class 1 已被支持迹界排除，joint class 2 已被完整计数证书排除；唯一存留的 case 1 / joint class 0 允许 `[3,4,13,20,28,43]`。

完整五行六列计数方程迫使 type 3 与 20 合计五十二个，其他四型合计七个。后七坐标的 `P11` 对角为零，正半定性使相应整行列为零。对 Gram 矩阵 `H=S+5I` 的这七阶主块，余下投影秩之和至多 `1+2+2=5`。另一方面，主块有七个对角元五、四十二个非对角元的绝对值为一，故

\\[
\\operatorname{{rank}}H_Z\\ge
\\frac{{(\\operatorname{{tr}}H_Z)^2}}{{\\operatorname{{tr}}(H_Z^2)}}
=\\frac{{35^2}}{{217}}=\\frac{{175}}{{31}}>5,
\\]

矛盾。该主块无需是原矩阵的不变坐标空间；秩上界只使用各投影主块的秩不超过其全局秩。

## Source 13 的四个解析情形

[主证明](spectral_quadratic_field_no_integer_source13.md)、[独立理论审查](spectral_quadratic_field_no_integer_source13_theory_audit.md) 与[独立数值审计](spectral_quadratic_field_no_integer_source13_numeric_audit.json) 覆盖唯一 B22 存留叶：继承分支 0、原支撑 case 1、旧 rank-two joint class 3、field class `[0]`。完整允许域为 `[1,2,7,11,13,19,27]`，七行七列系统秩五、仿射维数二。

原始行乘子 `(-52,0,0,8,7,4,-1)/17` 强制 type 13 出现十八次。完整计数与投影容量条件将两个自由计数参数限制为四个解析情形 `(f,g)=(6,2),(4,3),(2,4),(3,4)`。独立计数核对使用固定五阶子式的 Cramer 行列式 68，并核对全部七行。

`g=2` 时，三个 type 11 的进一步残量对角为 `18/7`，非对角至多 `−10/7`，全一向量的二次型至多 `−6/7`，矛盾。`g=3` 时，十八个 type 13 的 `V` 分量 Gram 秩至少十二，却必须至多八，矛盾；此处奇异分量的零度界由独立理论审查覆盖。`g=4` 的两个情形都迫使某个 type 19 向量范数平方为 `4/13`，而实际值为 `30/13`，再次矛盾。

独审核对全部四十三个生产证书字段、七个域平方恒等式、二十八个无序二次核项和三个重复整数特征方向的投影对角。四情形穷尽来自解析限制，没有枚举未知图或共同坐标符号。

## Source 79 的实际特征向量符号同余

[主证明](spectral_quadratic_field_pair_support_79_preflight.md)、[独立理论审查](spectral_quadratic_field_pair_support_79_preflight_theory_audit.md) 与[独立数值审计](spectral_quadratic_field_pair_support_79_preflight_audit.json) 覆盖全部 112 个旧联合叶及更早的支撑拒绝。唯一存留叶为继承分支 1、原支撑 case 3、旧一般秩一 joint class 2、joint leaf 0、field class `[0]`，完整允许域为 `[2,4,8,31,70,98,169,246,552,805]`。

八行十列计数系统秩六、仿射维数四。六份原始行乘子证书与非负整数计数给出活跃类型 `[8,98,169]` 的必要限制；该系统本身存在非负整数见证，所以这里不把计数可行性当成排除。

9 特征向量与两个简单二次域特征向量的正交条件，强制三个活跃类型内的 9 方向符号和为零，因此各活跃计数均为偶数。随后同时使用实际坐标的 9、14 方向符号及其乘积符号。它们满足的关系不能由三个独立的聚合符号和替代。

对同一个带符号整数和 `T=3W8+W98+3W169`，整数特征向量的正交条件给出 `T≡2 (mod 4)`，二次域特征向量的正交条件给出 `T≡0 (mod 4)`，矛盾。独审核对六份完整计数行证书、所有十类域平方及投影归一化、实际乘积符号关系和两个冲突余数；没有运行配对核扫描或符号配置搜索。

## Source 968 的整数区间矛盾

[最终闭合证明](spectral_quadratic_field_no_integer_source968_preflight_closure.md)、[独立理论审查](spectral_quadratic_field_no_integer_source968_preflight_theory_audit.md) 与[独立数值审计](spectral_quadratic_field_no_integer_source968_preflight_audit.json) 覆盖 B22 中的两个继承叶。field class `[1]` 的 type `[2]` 已排除；唯一存留叶属于继承分支 0、原支撑 case 1、旧 rank-two joint class 3、field class `[0]`，完整允许域为 `[1,3,5,13,14,25,59,75]`。

完整八行八列系统秩六、仿射维数二。三个原始整数行乘子证书给出

\\[
3n_{{13}}=4n_{{75}},\\qquad
17n_{{75}}=54+2n_1+n_{{25}},\\qquad
7n_{{75}}=30-2n_{{14}}-n_{{25}}.
\\]

于是 `n75` 是三的倍数，同时 `54/17≤n75≤30/7`，严格落在相邻倍数三与六之间，不可能。此结论覆盖全部八列的非负整数计数，未把旧有理见证中的零坐标类型移除。独审从原始多项式保留重复二次因子的真实重数，核对完整矩阵、三份行证书与整个仿射空间。

## 输入与冻结

本批绑定五个完整证据组，共 **104** 份固定文件；组内 manifest 自身字节也进入清单。

| 证据组 | 文件数 |
| --- | ---: |
{groups}

last 组的七个生产压缩分片合计 9,991,881 字节，完整未压缩父记录的既有长度为 87,865,628 字节。独立数学审计已经核对其解码、完整父身份及所有证书。本次汇总比对保存的 `storage`、压缩哈希与物理长度，并绑定四十份 codec 测试分片；**不解压、不重新分类，也不重放旧数学程序**。

本批另以 `conditional_mm_input_sha256` 绑定 [MM 的 C4+D4 条件图证明](local_graph_three_double_k2_mm_c4_d4.md) 及独立 [投影审查](local_graph_three_double_k2_mm_c4_d4_projection_audit.md)、[根审查](local_graph_three_double_k2_mm_c4_d4_root_audit.md)、[终局审查](local_graph_three_double_k2_mm_c4_d4_terminal_audit.md) 四份文档。这项条件图排除不属于上述 104 份完整父谱证据，不增加本批七项全局谱排除。

输入快照继承 B25 的 2315 项固定输入、两份嵌入普通生产字节及七十二份历史 summary，共核对 **{result['checked_input_file_count']}** 项输入。完整列表见 [{PREFIX}_input.json]({PREFIX}_input.json)。外部字节保持固定哈希，嵌入的历史字节不被后续同名生产状态替换。

本批生成与独立元数据审计各运行一次，使用包括导入与输出的完整进程 CPU 上限。普通删除继续保持 `admissible_deletion_complete=true`、`deletion_complete=false`：1214 个同余适用谱完成普通删除，504 个同余排除谱没有删除 deck。普通删除及本批 R1 分类待办均为零。

本批选择八父、完成八父，七父排除，source 1042 保留。`summary_complete` 仅表示固定证据的联合完成，R1 的完成标志仅表示其有理必要条件分类完成。**矩阵存在性仍未解决。** 后续 source 16、25、80、263、3 的研究、未闭合的局部几何和条件 MM 图排除均未计入本批谱排除。
"""


def expire(signum, frame):
    raise TimeoutError("Bounded B26 metadata union exceeded 3 CPU seconds")


def main():
    assert FINAL_READINESS_ACCEPTED, "Static preparation only: no B26 summary execution GO has been received"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-input", action="store_true")
    parser.add_argument("--evidence-sha256-file", type=Path)
    args = parser.parse_args()
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 3 - time.process_time()))
    snapshot_path = WORK / (PREFIX + "_input.json")
    json_path, markdown_path = [WORK / (PREFIX + suffix) for suffix in (".json", ".md")]
    if args.freeze_input:
        assert not any(path.exists() for path in (snapshot_path, json_path, markdown_path)), "Refusing to overwrite frozen B26 artifacts"
        assert args.evidence_sha256_file is not None
        final_evidence = json.loads(args.evidence_sha256_file.read_bytes())
        inputs = FrozenInput()
    else:
        assert args.evidence_sha256_file is None
        inputs = FrozenInput(json.loads(snapshot_path.read_bytes()))
        final_evidence = inputs.snapshot["final_evidence_sha256"]
    result, previous_snapshot = assess(inputs, final_evidence)
    snapshot = {"format_version": 1, "frozen_batch": "B26", "scope": result["scope"],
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
    print(json.dumps({"summary_complete": True, "new_excluded_source_id": result["new_excluded_source_id"], "new_excluded_count": 7,
                      "unconditional_excluded_count": 1703, "remaining_count": 15, "remaining_simple_integer_count": 11,
                      "remaining_no_simple_integer_count": 4, "r1_quadratic_completed_parent_count": 28,
                      "r1_quadratic_pending_parent_count": 0, "checked_input_file_count": result["checked_input_file_count"],
                      "cpu_seconds_including_import_and_json_markdown_output": time.process_time()}, indent=2))


if __name__ == "__main__":
    main()
