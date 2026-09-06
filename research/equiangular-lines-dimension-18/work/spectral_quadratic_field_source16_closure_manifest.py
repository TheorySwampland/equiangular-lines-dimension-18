"""Package the accepted source-16 hand closure; do not recompute mathematics."""

import time
import signal


TOTAL_CPU_LIMIT = 1.0
WORKING_CPU_LIMIT = 0.75


def cpu_limit_reached(signum, frame):
    raise SystemExit("source16 metadata CPU deadline reached")


signal.signal(signal.SIGPROF, cpu_limit_reached)
signal.setitimer(signal.ITIMER_PROF, max(0.001, WORKING_CPU_LIMIT - time.process_time()))

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "spectral_quadratic_field_source16_closure_manifest.json"
SOURCE_ID = 16
ORDINARY = (
    "spectral_deletion_resume_record/"
    "25d87a1bdb010844a8e3787776f209d12d02524807057b5ef1f28acee23401d5.json"
)
LOW_RANK = "spectral_low_rank_projection_screen_record/source-16.json"
FROZEN_SHA256 = {
    "spectral_quadratic_field_frame.py":
        "d6d6d8c717d4277b404b7ea5c76403595bc680f0c5627d16e1e11aa073181d01",
    "spectral_quadratic_field_frame.json":
        "a4ebd099284b8c711ff8c1a39360dfb738f5ee9f4a5a41b366cd9968469f61c0",
    "spectral_quadratic_field_profile.py":
        "776cb4c6daa9b6bf7f3a59c773d1fb360b612b8ce210045bb82ea684079a6554",
    "spectral_quadratic_field_profile.json":
        "8b9d54ec4ce517de4e17906bd9e2e545db8510792d2c68fc6da64ed094743ce4",
    "spectral_quadratic_field_audit.py":
        "a09c9285bfe5e4c80c3b2a9b265361a144e18eaed133ca7308304391f47a78ca",
    "spectral_quadratic_field_audit.json":
        "9f4465bbdd6f21a3b14cc1ca485846180f8d5aebbb49e8ecd79f6cf6d2ef4158",
    LOW_RANK:
        "43a7b060ca0c16ef4a18aa51103ba0e34ba951fb9f9a60043c4c90abb449d507",
    ORDINARY:
        "62c5231fd5661479b88ea4899848879a171beab02cd84db7d379ec3c7ed5cd05",
    "spectral_quadratic_field_source16_hand.md":
        "ebcfa589319826c8515248f5235007e40a9146bc02b22eff74d543d8b1ee04dd",
    "spectral_quadratic_field_source16_hand_audit.md":
        "8e353c959ff5c881dc5335a533852bbfc59ec15a65891a16868c63a21f253789",
    "spectral_quadratic_field_source16_closure.md":
        "6f7c4ac742f403e82fdddeaf1757b3e36d2967eca382340ce36fc02c7f7fcc48",
    "spectral_quadratic_field_source16_closure_audit.md":
        "7fd8b87828157f8ee0c431e71b069fa42961b5d531975f3625b7724daefd60a5",
    "spectral_projection_support.json":
        "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
    "spectral_projection_support_audit.json":
        "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
    "spectral_general_deletion_result.json":
        "296bdcbe9678699d2599064d289c87aee9eb9909a013649af825ff5c3f72fff8",
    "spectral_general_enum.json":
        "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def selected_source(document):
    matches = [item for item in document["candidate"] if item["source_id"] == SOURCE_ID]
    require(len(matches) == 1, "source16 candidate must be unique")
    return matches[0]


def header(document, omitted):
    return {key: value for key, value in document.items() if key != omitted}


def main():
    require(not OUTPUT.exists(), "refusing to overwrite an existing manifest")
    document = {}
    input_manifest = {}
    for filename, expected in FROZEN_SHA256.items():
        raw = (ROOT / filename).read_bytes()
        actual = hashlib.sha256(raw).hexdigest()
        require(actual == expected, "frozen input SHA256 mismatch: " + filename)
        input_manifest[filename] = {"sha256": actual, "byte_count": len(raw)}
        if filename.endswith(".json"):
            document[filename] = json.loads(raw)

    ordinary = document[ORDINARY]
    general = document["spectral_general_deletion_result.json"]
    raw_source = selected_source(general)
    enum = document["spectral_general_enum.json"]
    enum_matches = [
        (index, item) for index, item in enumerate(enum["polynomial"])
        if item["coefficient"] == ordinary["F_coefficient"]
    ]
    require(len(enum_matches) == 1, "raw coefficient identity must have one enum record")
    enum_index, enum_source = enum_matches[0]
    require(enum_index == 15, "unexpected raw enum position for this coefficient")
    require(ordinary["origin"]["original_source_id"] == SOURCE_ID, "ordinary source identity")
    require(ordinary["origin"]["source_file"] == "spectral_general_deletion_result.json",
            "ordinary origin file")
    require(ordinary["origin"]["source_sha256"] ==
            FROZEN_SHA256["spectral_general_deletion_result.json"], "ordinary origin hash")
    for key, value in raw_source.items():
        if key != "source_id":
            require(ordinary[key] == value, "raw source/ordinary mismatch: " + key)
    require(ordinary["complete"] is True, "ordinary record completeness")
    require(len(ordinary["deck"]) == ordinary["deck_size"] == 243, "full ordinary deck")

    low_rank = document[LOW_RANK]
    support_document = document["spectral_projection_support.json"]
    support = selected_source(support_document)
    support_audit_document = document["spectral_projection_support_audit.json"]
    support_audit = selected_source(support_audit_document)
    profile_document = document["spectral_quadratic_field_profile.json"]
    profile = selected_source(profile_document)
    frame_document = document["spectral_quadratic_field_frame.json"]
    frame = selected_source(frame_document)
    audit_document = document["spectral_quadratic_field_audit.json"]
    audit = selected_source(audit_document)
    require(low_rank["source_id"] == low_rank["candidate"]["source_id"] == SOURCE_ID,
            "low-rank source identity")
    require(low_rank["complete"] is True and low_rank["candidate"]["complete"] is True,
            "low-rank record completeness")
    for item in (low_rank["candidate"], support, profile, frame):
        require(item["ordinary_record_file"] == ORDINARY, "ordinary filename binding")
        require(item["ordinary_record_sha256"] == FROZEN_SHA256[ORDINARY],
                "ordinary SHA256 binding")
        require(item["complete"] is True, "inherited candidate completeness")
    require(support_audit_document["audit_complete"] is True and
            support_audit_document["audit"] == support_audit["audit"] == "pass",
            "inherited support audit")
    require(audit_document["audit_complete"] is True and
            audit_document["complete_frozen_incoming_scope_verified"] is True and
            audit_document["all_selected_parents_audited"] is True and
            audit_document["audit"] == "pass", "inherited quadratic audit coverage")
    require(audit["profile_audit"] == audit["frame_audit"] == "pass",
            "source16 inherited quadratic audits")
    require(support["case"][1]["joint_class_index"] == 4 and
            support["case"][1]["excluded"] is True, "support case1 rejection")
    require(support["case"][2]["joint_class_index"] == 5 and
            support["case"][2]["excluded"] is False, "support case2 inherited joint")
    require(len(frame["branch"]) == len(profile["branch"]) == 1, "one inherited branch")
    branch = frame["branch"][0]
    require(branch["inherited_projection_identity"]["support_case_index"] == 2 and
            branch["inherited_projection_identity"]["projection_joint_class_index"] == 5,
            "inherited branch identity")
    require(branch["omitted_all_zero_joint_class"] == [], "no omitted all-zero leaf")
    require([leaf["joint_leaf_index"] for leaf in branch["leaf"]] == [0, 1],
            "both quadratic leaves in original order")
    domain = [1, 5, 7, 10, 25, 31, 35, 73, 82, 91, 100, 130, 147, 193, 212]
    require(branch["leaf"][0]["allowed_deletion_index"] == domain, "full fifteen-type domain")
    require(branch["leaf"][1]["allowed_deletion_index"] == [71, 151], "other full leaf")
    require(branch["leaf"][0]["configuration"]["status"] == "rationally feasible" and
            branch["leaf"][1]["configuration"]["status"] == "infeasible",
            "inherited leaf statuses")
    require(audit["verified_joint_leaf_count"] == 2, "audit covers both leaves")

    # Copy original arrays and strings, preserving leaf order and every column.
    leaf_copy = []
    for leaf in branch["leaf"]:
        factor_copy = []
        for factor in leaf["factor_frame"]:
            factor_copy.append({
                "factor_position": factor["factor_position"],
                "field_class_index": factor["field_class_index"],
                "allowed_deletion_index": leaf["allowed_deletion_index"],
                "beta_ascending_in_allowed_order": [
                    factor["beta_ascending"][str(index)]
                    for index in leaf["allowed_deletion_index"]
                ],
            })
        leaf_copy.append({
            "inherited_projection_identity": branch["inherited_projection_identity"],
            "raw_leaf": leaf,
            "ordered_factor_coordinate": factor_copy,
        })

    result = {
        "format": "source16-accepted-hand-closure-metadata-v1",
        "source_id": SOURCE_ID,
        "metadata_only": True,
        "mathematical_recomputation_performed": False,
        "producer_or_helper_or_old_auditor_imported": False,
        "inherited_status_fields_preserved_without_relabeling": True,
        "metadata_complete": True,
        "input_manifest": input_manifest,
        "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "accepted_hand_proof": {
            "source_id": SOURCE_ID,
            "complete_parent_exclusion": True,
            "decision_origin": "B28 accepted hand proof and independent full-text audit",
            "proof_files": {
                name: digest for name, digest in FROZEN_SHA256.items() if name.endswith(".md")
            },
            "mathematical_program_launch_count_for_hand_proof": 0,
            "mathematical_program_cpu_seconds_for_hand_proof": 0,
            "new_manifest_is_a_mathematical_checker": False,
        },
        "raw_source_identity": {
            "general_deletion_header": header(general, "candidate"),
            "general_deletion_source_candidate": raw_source,
            "ordinary_record": ordinary,
            "enum_header": header(enum, "polynomial"),
            "enum_matching_method": "exact equality of full coefficient array",
            "enum_zero_based_polynomial_index": enum_index,
            "enum_polynomial_record": enum_source,
            "source_id_anchor": "general deletion candidate source_id and ordinary origin",
        },
        "raw_low_rank_record": low_rank,
        "raw_support_header": header(support_document, "candidate"),
        "raw_support_source_candidate": support,
        "raw_support_audit_header": header(support_audit_document, "candidate"),
        "raw_support_audit_source_candidate": support_audit,
        "raw_quadratic_profile_header": header(profile_document, "candidate"),
        "raw_quadratic_profile_source_candidate": profile,
        "raw_quadratic_frame_header": header(frame_document, "candidate"),
        "raw_quadratic_frame_source_candidate": frame,
        "raw_quadratic_audit_header": header(audit_document, "candidate"),
        "raw_quadratic_audit_source_candidate": audit,
        "all_inherited_leaf_in_original_order": leaf_copy,
        "retained_leaf_full_allowed_deletion_index": branch["leaf"][0]["allowed_deletion_index"],
        "resource": {
            "whole_process_cpu_limit_seconds": TOTAL_CPU_LIMIT,
            "working_cpu_limit_seconds": WORKING_CPU_LIMIT,
            "cpu_seconds_including_import_before_output": time.process_time(),
            "post_output_cpu_seconds_reported_on_stdout": True,
            "metadata_production_launch_ordinal": 1,
        },
    }
    require(time.process_time() < WORKING_CPU_LIMIT, "working CPU limit exceeded")
    signal.setitimer(signal.ITIMER_PROF, max(0.001, TOTAL_CPU_LIMIT - time.process_time()))
    with OUTPUT.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    output_bytes = OUTPUT.read_bytes()
    output_digest = hashlib.sha256(output_bytes).hexdigest()
    elapsed = time.process_time()
    require(elapsed < TOTAL_CPU_LIMIT, "whole-process output CPU limit exceeded")
    print(json.dumps({
        "metadata_complete": True,
        "source_id": SOURCE_ID,
        "output_file": OUTPUT.name,
        "output_sha256": output_digest,
        "output_byte_count": len(output_bytes),
        "cpu_seconds_including_import_and_complete_json_output": elapsed,
        "mathematical_recomputation_performed": False,
    }))


if __name__ == "__main__":
    main()
