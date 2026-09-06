"""One forty-CPU-second classification on the last four fresh R1 parents.

Each unchanged mathematical parent record is stored in lossless gzip byte shards.
Only one new parent is retained in memory. There is no classification on import.
"""

import resource
import signal
import time

CPU_LIMIT = 40
WORK_LIMIT = 30.0


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT, CPU_LIMIT))

import hashlib
import json
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = Path(__file__).with_suffix(".json")
SELECTED = [296, 586, 778, 1042]
SCOPE_NAME = "spectral_quadratic_field_last_scope.json"
SCOPE_SHA256 = "e0edb0f916bfbb0ceb927b9c7680039bc76b2c0f31eaccc32eea0f116e6025ab"
SCOPE_PRODUCER_SHA256 = "922b7af4629c08f21e9e715345faaf23ce39a4f125b19d1389b6ad17eaf61df5"
CODEC_NAME = "spectral_quadratic_field_last_codec.py"
CODEC_SHA256 = "e571ecc4f2bdf58ee0fceed100e722d78d127c5322320753688cf196831a5374"
ROUNDTRIP_NAME = "spectral_quadratic_field_last_codec_roundtrip.json"
ROUNDTRIP_SHA256 = "c587f3c1ac02ead4456d840d169e191d46a92b9126240769ede7caf1827acb8f"
result = {
    "format": "quadratic-field-profile-with-parent-byte-shards",
    "version": 1,
    "scope": "One classification attempt on only sources 296,586,778,1042; all B25 eighteen, B24 eighteen and B23 twenty artifacts remain unchanged; no LP or parent exclusion decision",
    "complete": False, "assessment_complete": False, "independent_audit_complete": False,
    "selected_source_id": SELECTED, "candidate": [], "input_sha256": {},
    "active_source_id": None, "active_parent_storage": None, "failure": None,
    "budget_whole_process_cpu_seconds": CPU_LIMIT,
    "working_cpu_deadline_seconds_including_import": WORK_LIMIT,
    "new_square_decisions_run": False, "integer_or_polynomial_factorization_run": False,
    "linear_programs_run": False, "parent_exclusions_decided": False,
    "uses_parent_union_as_feasibility_domain": False, "combines_alternative_branches": False,
    "class_or_leaf_count_truncation_used": False, "incomplete_parent_discarded": False,
    "scope_file": SCOPE_NAME, "scope_sha256": SCOPE_SHA256,
    "parent_records_stored_losslessly": True,
    "one_new_parent_in_memory_at_a_time": True,
    "parent_record_schema": "The complete unchanged classify_parent return value is reconstructed by ordered decompression and JSON parsing of candidate.storage",
    "inherited_assumption": "Irreducibility, multiplicity, interlacing, R1 parity and support exclusions are inherited through the frozen B22 six-file summary, B23 twenty-artifact collection, B24 eighteen-artifact collection and B25 eighteen-artifact collection plus their bound metadata and support audits",
}
parsed = {}


def read(name, expected, parse=False):
    """Stream hashes; parse only the specifically requested small source inputs."""
    if name not in result["input_sha256"]:
        digest = hashlib.sha256()
        with (WORK / name).open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        assert digest.hexdigest() == expected, name
        result["input_sha256"][name] = expected
    assert result["input_sha256"][name] == expected, name
    if parse and name not in parsed:
        with (WORK / name).open(encoding="utf-8") as stream:
            parsed[name] = json.load(stream)
    return parsed[name] if parse else None


def counts(row):
    branches = row["branch"]
    parts = [p for b in branches for p in b["factor_partition"]]
    live = [leaf for b in branches for leaf in b["joint_class"]]
    return {
        "completed_parent_count": 1,
        "completed_quadratic_factor_count": len(row["quadratic_factor"]),
        "inherited_branch_count": len(branches),
        "support_rejected_branch_count": len(row["support_rejected_branch"]),
        "inherited_union_type_count": len(row["inherited_union_deletion_index"]),
        "inherited_branch_weighted_type_count": sum(len(b["allowed_deletion_index"]) for b in branches),
        "factor_and_branch_weighted_type_count": sum(len(p["zero_deletion_index"]) + len(p["positive_deletion_index"]) for p in parts),
        "field_class_count": sum(len(p["class"]) for p in parts),
        "joint_leaf_count_before_lp": len(live),
        "omitted_all_zero_joint_leaf_count": sum(len(b["omitted_joint_class"]) for b in branches),
        "joint_leaf_weighted_type_count_before_lp": sum(len(leaf["allowed_deletion_index"]) for leaf in live),
        "square_comparison_count": sum(len(p["comparison"]) for p in parts),
        "positive_square_certificate_count": sum(c["is_square_in_field"] for p in parts for c in p["comparison"]),
        "negative_square_certificate_count": sum(not c["is_square_in_field"] for p in parts for c in p["comparison"]),
        "zero_factor_type_count": sum(len(p["zero_deletion_index"]) for p in parts),
        "completed_cartesian_signature_count": sum(len(b["joint_class"]) + len(b["omitted_joint_class"]) for b in branches),
        "completed_cartesian_allowed_index_entry_count": sum(len(leaf["allowed_deletion_index"]) for b in branches for kind in ("joint_class", "omitted_joint_class") for leaf in b[kind]),
    }


def validate(row, expected):
    assert row["complete"] and row["source_id"] == expected["source_id"]
    for key in ("ordinary_record_file", "ordinary_record_sha256", "ordinary_deck_size", "minimal_polynomial_descending", "inherited_union_deletion_index"):
        assert row[key] == expected[key], key
    assert len(row["branch"]) == len(expected["branch"])
    assert len(row["quadratic_factor"]) == len(expected["quadratic_factor"])
    for factor, before in zip(row["quadratic_factor"], expected["quadratic_factor"]):
        assert all(factor[k] == v for k, v in before.items() if k != "factor_index_in_support")
    assert row["support_rejected_branch"] == [{k: v for k, v in b.items() if k != "source_sha256"} for b in expected["support_rejected_branch"]]
    for branch, before in zip(row["branch"], expected["branch"]):
        for key in ("inherited_branch_index", "support_case_index", "family", "source_file", "source_sha256", "projection_joint_class_index", "allowed_deletion_index"):
            assert branch[key] == before[key], key
        assert len(branch["factor_partition"]) == len(before["factor_support_inventory"])
        assert sum(len(p["comparison"]) for p in branch["factor_partition"]) <= before["nonzero_comparison_bound"]
        for part, inventory in zip(branch["factor_partition"], before["factor_support_inventory"]):
            assert part["factor_position"] == inventory["factor_position"]
            assert part["factor_polynomial_descending"] == inventory["factor_polynomial_descending"]
            assert len(part["positive_deletion_index"]) == inventory["positive_type_count"]
            assert len(part["zero_deletion_index"]) == inventory["zero_type_count"]
        assert len(branch["joint_class"]) <= before["live_joint_leaf_bound"]
        assert len(branch["joint_class"]) + len(branch["omitted_joint_class"]) <= before["cartesian_signature_bound"]
        assert sum(len(leaf["allowed_deletion_index"]) for kind in ("joint_class", "omitted_joint_class") for leaf in branch[kind]) <= before["cartesian_allowed_index_entry_bound"]


def run():
    scope = read(SCOPE_NAME, SCOPE_SHA256, True)
    read("spectral_quadratic_field_last_scope.py", SCOPE_PRODUCER_SHA256)
    assert scope["scope_complete"] and scope["failure"] is None
    assert scope["producer_sha256"] == SCOPE_PRODUCER_SHA256
    assert scope["selected_source_id"] == SELECTED and not scope["pending_source_id"]
    assert not scope["new_square_decisions_run"] and not scope["linear_programs_run"]
    assert scope["aggregate"]["all_pair_comparison_bound"] == 483450
    assert scope["aggregate"]["cartesian_signature_bound"] == 262461
    assert scope["aggregate"]["factor_and_branch_weighted_zero_type_count"] == 29
    for name, expected in scope["input_sha256"].items():
        read(name, expected)
    for key, count in (("frozen_b25_artifact_sha256", 18), ("frozen_b24_artifact_sha256", 18), ("frozen_b23_artifact_sha256", 20), ("frozen_b22_summary_artifact_sha256", 6)):
        assert len(scope[key]) == count
        assert all(result["input_sha256"][name] == sha for name, sha in scope[key].items())
        result[key] = scope[key]
    previous_name = "spectral_quadratic_field_tail_input.json"
    previous = read(previous_name, scope["input_sha256"][previous_name], True)
    assert previous["manifest_complete"] and previous["independent_audit_complete"]
    assert previous["collection_pending_source_id"] == SELECTED
    assert previous["collection_completed_source_id"] == scope["preceding_completed_source_id"]
    result["preceding_completed_source_id"] = scope["preceding_completed_source_id"]
    assert len(result["preceding_completed_source_id"]) == 24
    assert set(SELECTED).isdisjoint(result["preceding_completed_source_id"] + [120])
    result["full_r1_quadratic_domain_source_id"] = sorted(result["preceding_completed_source_id"] + SELECTED)
    assert len(set(result["full_r1_quadratic_domain_source_id"])) == 28
    result["preceding_profile_recomputed"] = False
    result["metadata_bound"] = scope["aggregate"]
    read(CODEC_NAME, CODEC_SHA256)
    roundtrip = read(ROUNDTRIP_NAME, ROUNDTRIP_SHA256, True)
    assert roundtrip["complete"] and roundtrip["codec_sha256"] == CODEC_SHA256
    result["codec_file"] = CODEC_NAME
    result["codec_sha256"] = CODEC_SHA256
    result["codec_roundtrip_file"] = ROUNDTRIP_NAME
    result["codec_roundtrip_sha256"] = ROUNDTRIP_SHA256
    metadata_name = "spectral_resultant_squareclass_profile.json"
    support_name = "spectral_projection_support.json"
    metadata = {r["source_id"]: r for r in read(metadata_name, scope["input_sha256"][metadata_name], True)["candidate"]}
    support = read(support_name, scope["input_sha256"][support_name], True)
    support_rows = {r["source_id"]: r for r in support["candidate"]}
    expected_rows = {r["source_id"]: r for r in scope["candidate"]}

    def read_bound(name):
        expected = support["input_sha256"][name]
        assert scope["input_sha256"][name] == expected
        return read(name, expected, True), expected

    # These frozen helpers have no mathematical execution at import.
    from spectral_quadratic_field_extension import classify_parent
    from spectral_quadratic_field_last_codec import write_parent

    for sid in SELECTED:
        result["active_source_id"] = sid
        result["active_parent_storage"] = {"source_id": sid, "phase": "classification"}
        meta, sup, expected = metadata[sid], support_rows[sid], expected_rows[sid]
        ordinary, sha = read_bound(meta["ordinary_record_file"])
        assert sha == meta["ordinary_record_sha256"] == expected["ordinary_record_sha256"]
        result["new_square_decisions_run"] = True
        row = classify_parent(meta, sup, ordinary, read_bound)
        validate(row, expected)
        summary = {key: row[key] for key in ("source_id", "complete", "ordinary_record_file", "ordinary_record_sha256", "ordinary_deck_size", "minimal_polynomial_descending", "quadratic_factor", "support_rejected_branch", "inherited_union_deletion_index", "elapsed_cpu_seconds")}
        summary["count"] = counts(row)
        summary["branch_summary"] = [{key: b[key] for key in ("inherited_branch_index", "support_case_index", "family", "source_file", "source_sha256", "projection_joint_class_index", "allowed_deletion_index")} for b in row["branch"]]
        summary["storage"] = write_parent(row, directory=WORK, prefix=f"spectral_quadratic_field_last_source_{sid}", progress=result["active_parent_storage"])
        result["candidate"].append(summary)
        result["active_source_id"] = None
        result["active_parent_storage"] = None
        del row, summary, ordinary
        # Cache only preflight inputs across parents; sources/decks are small,
        # but dropping them here also prevents cumulative parent-specific data.
        for name in list(parsed):
            if name not in (SCOPE_NAME, previous_name, ROUNDTRIP_NAME, metadata_name, support_name):
                del parsed[name]
    assert [r["source_id"] for r in result["candidate"]] == SELECTED
    assert sum(r["count"]["zero_factor_type_count"] for r in result["candidate"]) == 29


if __name__ == "__main__":
    assert not OUTPUT.exists(), "One authorized classification attempt; output must never be overwritten"
    assert not list(WORK.glob("spectral_quadratic_field_last_source_*_part_*.json.gz")), "An existing or incomplete shard attempt must not be restarted"
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, WORK_LIMIT - time.process_time()))
    try:
        run()
        signal.setitimer(signal.ITIMER_PROF, 0)
        result["complete"] = result["assessment_complete"] = True
    except BudgetExpired:
        result["complete"] = result["assessment_complete"] = False
        result["failure"] = "Whole-process working CPU budget expired; only fully stored complete parent records are classified"
        result["incomplete_parent_discarded"] = result["active_source_id"] is not None
    except Exception as exc:
        result["complete"] = result["assessment_complete"] = False
        result["failure"] = type(exc).__name__ + ": " + str(exc)
        result["incomplete_parent_discarded"] = result["active_source_id"] is not None
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        result["completed_source_id"] = [r["source_id"] for r in result["candidate"]]
        if result["active_source_id"] in result["completed_source_id"]:
            # A work signal may arrive between list append and clearing the
            # active marker. The complete stored descriptor is authoritative.
            result["active_source_id"] = None
            result["active_parent_storage"] = None
            result["incomplete_parent_discarded"] = False
        result["pending_source_id"] = [sid for sid in SELECTED if sid not in result["completed_source_id"]]
        result["collection_completed_source_id"] = sorted(set(result.get("preceding_completed_source_id", [])) | set(result["completed_source_id"]))
        result["collection_pending_source_id"] = sorted(set(result.get("full_r1_quadratic_domain_source_id", [])) - set(result["collection_completed_source_id"]))
        result["collection_classification_complete"] = len(result["collection_completed_source_id"]) == 28
        count_keys = tuple(result["candidate"][0]["count"]) if result["candidate"] else ()
        for key in count_keys:
            result[key] = sum(r["count"][key] for r in result["candidate"])
        result["stored_parent_count"] = len(result["candidate"])
        result["counts_cover_completed_parents_only"] = not result["complete"]
        result["partial_checkpoint_written"] = not result["complete"]
        result["checkpoint_kind"] = "Fully serialized complete parents only; active_parent_storage records any uncommitted partial chunks without certifying that parent"
        result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        result["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
        with OUTPUT.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2)
            stream.write("\n")
        print(json.dumps({k: v for k, v in result.items() if k not in ("candidate", "input_sha256") and not k.endswith("artifact_sha256")}, indent=2))
        print(json.dumps({"elapsed_cpu_seconds_including_import_and_artifact_output": time.process_time()}))
