"""One new three-CPU-second classification slice on sources 102,64,1024."""

import resource
import time

CPU_LIMIT = 3
WORK_LIMIT = 2.6
resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT, CPU_LIMIT))

import hashlib
import json
from pathlib import Path
import signal

from spectral_quadratic_field_extension import classify_parent


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


WORK = Path(__file__).resolve().parent
OUTPUT = Path(__file__).with_suffix(".json")
SELECTED = [102, 64, 1024]
FIXED = {
    "spectral_quadratic_field_extension_next_audit.py": "dc4d50f92334388abb8c02031570b1cd79a0b9cd266bc9654acb707ff4f43dc6",
    "spectral_quadratic_field_extension_next_audit.json": "3d34e0b29bf5dfbed0ad1fb6546440d475766734adb3acff6a4fc3efab8fdb44",
    "spectral_quadratic_field_extension.py": "f2245c3cfd8801864eebe4537e806db4f0f22851345ad914d30732c28a462388",
    "spectral_quadratic_field_extension_next_profile.py": "0c662156aee43ca2d9c4082cc4419cf3dce53b8d76c7c8680e4430f22f58aa72",
    "spectral_quadratic_field_extension_next_profile.json": "4bc05b652e60f2310f80d0627a8dc167a689cabf86298dff925ba56ef74810f6",
    "spectral_exclusion_summary_frame_extension.py": "0e2d0048d35ce3bc34d575064e4aa01014ca1d5431c803d26824fa4977833df7",
    "spectral_exclusion_summary_frame_extension.json": "76e9e1079373d5d6e14219e0bcc02f9767920d3ceb5fedefa0ce09f64f137c12",
    "spectral_exclusion_summary_frame_extension.md": "84495217f81688e56063e882cbe2aca560e48aec452ae4cefc507eeeb1a7ff41",
    "spectral_exclusion_summary_frame_extension_input.json": "5a25041309ee1647606883758d3b12a01f19c85f36bdbf00bd87292094aa4721",
    "spectral_exclusion_summary_frame_extension_audit.py": "018beaf6a691fbd6f0badd59524dca9f2fc0f9b09857cd14e8582374313519e2",
    "spectral_exclusion_summary_frame_extension_audit.json": "5bee537c724d645036be2c9064010d54752a01be45b6222ba2a17217e653c60b",
    "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    "spectral_resultant_squareclass_profile_audit.json": "6849ac7fd8edaa4ef09ebc785a50592ce1e0fbf09714ca74f8cd53961c8711d9",
    "spectral_projection_support.json": "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
    "spectral_projection_support_audit.json": "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
    "spectral_quadratic_field.py": "1d7bc916c8f0a4e2f9ed8a6a0a017e969abe2c02ef9fd144adce9379974a462b",
}
result = {
    "scope": "B23 third exact quadratic-field classification slice on only sources 102,64,1024; the preceding twelve-parent collection is frozen and is not rerun; no LP or parent exclusion decision",
    "assessment_complete": False, "independent_audit_complete": False,
    "selected_source_id": SELECTED, "candidate": [], "input_sha256": {},
    "active_source_id": None, "failure": None,
    "budget_whole_process_cpu_seconds": CPU_LIMIT,
    "working_cpu_deadline_seconds_including_import": WORK_LIMIT,
    "new_square_decisions_run": True, "integer_or_polynomial_factorization_run": False,
    "linear_programs_run": False, "parent_exclusions_decided": False,
    "uses_parent_union_as_feasibility_domain": False, "combines_alternative_branches": False,
    "inherited_assumption": "Supplied irreducibility, multiplicity, interlacing, R1 parity and support branch exclusions are inherited through frozen B21 and support audits",
}
cache = {}


def read(name, expected=None):
    if name not in cache:
        raw = (WORK / name).read_bytes()
        cache[name] = (json.loads(raw) if name.endswith(".json") else raw, hashlib.sha256(raw).hexdigest())
    value, sha = cache[name]
    assert expected is None or sha == expected, name
    result["input_sha256"][name] = sha
    return value


def run():
    for name, expected in FIXED.items():
        read(name, expected)
    read("spectral_quadratic_field_extension.py")
    baseline = read("spectral_exclusion_summary_frame_extension.json")
    baseline_audit = read("spectral_exclusion_summary_frame_extension_audit.json")
    profile = read("spectral_resultant_squareclass_profile.json")
    profile_audit = read("spectral_resultant_squareclass_profile_audit.json")
    support = read("spectral_projection_support.json")
    support_audit = read("spectral_projection_support_audit.json")
    assert baseline["summary_complete"] and baseline["remaining_count"] == 54 and baseline["frozen_batch"] == "B21"
    assert baseline_audit["audit_complete"] and baseline_audit["freeze_recommended"]
    assert baseline_audit["artifact_sha256"]["spectral_exclusion_summary_frame_extension.json"] == FIXED["spectral_exclusion_summary_frame_extension.json"]
    assert baseline_audit["remaining_source_id"] == baseline["remaining_source_id"]
    assert baseline_audit["input_sha256"] == baseline["input_sha256"]
    assert profile["factor_profile_complete"] and profile_audit["audit_complete"]
    assert profile_audit["artifact_sha256"]["spectral_resultant_squareclass_profile.json"] == FIXED["spectral_resultant_squareclass_profile.json"]
    assert support["complete"] and support_audit["audit_complete"] and support_audit["failure"] is None
    assert support_audit["source_sha256"] == FIXED["spectral_projection_support.json"]
    assert support_audit["verified_input_sha256"] == support["input_sha256"]
    assert support_audit["branch_source_coverage_and_ordinary_index_binding_checked"]
    metadata = {r["source_id"]: r for r in profile["candidate"]}
    support_rows = {r["source_id"]: r for r in support["candidate"]}
    support_checked = {r["source_id"]: r for r in support_audit["candidate"]}
    baseline_rows = {r["source_id"]: r for r in baseline["candidate"]}
    domain = [sid for sid in baseline["remaining_source_id"] if metadata[sid]["has_simple_integer_root"]
              and metadata[sid]["has_simple_quadratic_factor"]
              and not metadata[sid]["has_simple_factor_of_degree_at_least_three"]]
    assert domain == [23, 29, 45, 56, 64, 75, 79, 80, 98, 99, 102, 106, 116, 128, 129, 189, 217, 231, 263, 281, 282, 296, 586, 673, 712, 778, 1024, 1042]
    assert len(SELECTED) == len(set(SELECTED)) == 3 and set(SELECTED) <= set(domain)
    previous = read("spectral_quadratic_field_extension_next_profile.json")
    assert previous["assessment_complete"] and previous["failure"] is None and not previous["pending_source_id"]
    assert previous["completed_source_id"] == [128, 45, 56]
    assert previous["collection_completed_source_id"] == [29, 45, 56, 98, 99, 106, 116, 128, 129, 189, 231, 281]
    assert set(SELECTED).isdisjoint(previous["collection_completed_source_id"])
    result["preceding_profile_file"] = "spectral_quadratic_field_extension_next_profile.json"
    result["preceding_profile_sha256"] = FIXED["spectral_quadratic_field_extension_next_profile.json"]
    result["preceding_completed_source_id"] = previous["collection_completed_source_id"]
    result["preceding_profile_recomputed"] = False
    result["full_r1_quadratic_domain_source_id"] = domain
    result["out_of_pilot_domain_source_id"] = sorted(set(domain) - set(SELECTED))

    def read_bound(name):
        expected = support["input_sha256"][name]
        assert baseline["input_sha256"][name] == expected
        value = read(name, expected)
        return value, expected

    for sid in SELECTED:
        result["active_source_id"] = sid
        meta, sup = metadata[sid], support_rows[sid]
        assert support_checked[sid]["audit"] == "pass" and not support_checked[sid]["parent_excluded"]
        identity = meta["ordinary_record_file"], meta["ordinary_record_sha256"]
        assert identity == (baseline_rows[sid]["ordinary_record_file"], baseline_rows[sid]["ordinary_record_sha256"])
        ordinary, sha = read_bound(identity[0])
        assert sha == identity[1]
        row = classify_parent(meta, sup, ordinary, read_bound)
        result["candidate"].append(row)
    assert len(result["candidate"]) == 3
    assert sum(len(r["quadratic_factor"]) for r in result["candidate"]) == 3
    assert sum(len(r["branch"]) for r in result["candidate"]) == 4
    assert sum(len(r["inherited_union_deletion_index"]) for r in result["candidate"]) == 299
    assert sum(len(b["allowed_deletion_index"]) for r in result["candidate"] for b in r["branch"]) == 305
    result["assessment_complete"] = True
    result["active_source_id"] = None


if __name__ == "__main__":
    assert not OUTPUT.exists(), "One new pilot only; never overwrite frozen output"
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, WORK_LIMIT - time.process_time()))
    try:
        run()
    except BudgetExpired:
        result["failure"] = "Whole-process working CPU budget expired; incomplete parent discarded"
    except Exception as exc:
        result["failure"] = type(exc).__name__ + ": " + str(exc)
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        result["completed_source_id"] = [r["source_id"] for r in result["candidate"]]
        result["pending_source_id"] = [i for i in SELECTED if i not in result["completed_source_id"]]
        result["collection_completed_source_id"] = sorted(set(result.get("preceding_completed_source_id", [])) | set(result["completed_source_id"]))
        result["collection_pending_source_id"] = sorted(set(result.get("full_r1_quadratic_domain_source_id", [])) - set(result["collection_completed_source_id"]))
        result["collection_classification_complete"] = len(result["collection_completed_source_id"]) == 28
        branches = [b for r in result["candidate"] for b in r["branch"]]
        parts = [p for b in branches for p in b["factor_partition"]]
        comparisons = [c for p in parts for c in p["comparison"]]
        result["completed_parent_count"] = len(result["candidate"])
        result["completed_quadratic_factor_count"] = sum(len(r["quadratic_factor"]) for r in result["candidate"])
        result["inherited_branch_count"] = len(branches)
        result["support_rejected_branch_count"] = sum(len(r["support_rejected_branch"]) for r in result["candidate"])
        result["inherited_union_type_count"] = sum(len(r["inherited_union_deletion_index"]) for r in result["candidate"])
        result["inherited_branch_weighted_type_count"] = sum(len(b["allowed_deletion_index"]) for b in branches)
        result["factor_and_branch_weighted_type_count"] = sum(len(p["zero_deletion_index"]) + len(p["positive_deletion_index"]) for p in parts)
        result["field_class_count"] = sum(len(p["class"]) for p in parts)
        result["joint_leaf_count_before_lp"] = sum(len(b["joint_class"]) for b in branches)
        result["omitted_all_zero_joint_leaf_count"] = sum(len(b["omitted_joint_class"]) for b in branches)
        result["joint_leaf_weighted_type_count_before_lp"] = sum(len(c["allowed_deletion_index"]) for b in branches for c in b["joint_class"])
        result["square_comparison_count"] = len(comparisons)
        result["positive_square_certificate_count"] = sum(c["is_square_in_field"] for c in comparisons)
        result["negative_square_certificate_count"] = sum(not c["is_square_in_field"] for c in comparisons)
        result["zero_factor_type_count"] = sum(len(p["zero_deletion_index"]) for p in parts)
        result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        result["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({k: v for k, v in result.items() if k not in ("candidate", "input_sha256")}, indent=2))
