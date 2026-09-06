"""One bounded metadata-only inventory of already classified leaf dimensions.

Only the inert byte codec is imported. No polynomial evaluation, field norm,
square certificate verification, classification or LP is performed.
"""

import resource
import signal
import time

CPU_LIMIT = 2
WORK_LIMIT = 1.6
if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT, CPU_LIMIT))

import hashlib
import json
from collections import Counter
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = Path(__file__).with_suffix(".json")
PROFILE_NAME = "spectral_quadratic_field_last_profile.json"
PROFILE_SHA256 = "9146a093da675ec4309812c171c1fd58d3a2828ef4be26f50539bc2b3331133b"
CODEC_NAME = "spectral_quadratic_field_last_codec.py"
CODEC_SHA256 = "e571ecc4f2bdf58ee0fceed100e722d78d127c5322320753688cf196831a5374"
SELECTED = [296, 586, 778, 1042]
result = {
    "scope": "Stored leaf identity, allowed column width and prospective row-count metadata only; no field norms or mathematical certificates are recomputed",
    "scope_complete": False, "failure": None, "candidate": [],
    "selected_source_id": SELECTED, "active_source_id": None,
    "input_sha256": {}, "stream_shard_byte_integrity_verified": False,
    "new_square_decisions_run": False, "mathematical_certificate_replay_run": False,
    "field_norms_evaluated": False, "linear_programs_run": False,
    "budget_whole_process_cpu_seconds": CPU_LIMIT,
    "working_cpu_deadline_seconds_including_import": WORK_LIMIT,
}


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


def run():
    for name, expected in ((PROFILE_NAME, PROFILE_SHA256), (CODEC_NAME, CODEC_SHA256)):
        assert hashlib.sha256((WORK / name).read_bytes()).hexdigest() == expected, name
        result["input_sha256"][name] = expected
    profile = json.loads((WORK / PROFILE_NAME).read_bytes())
    assert profile["complete"] and profile["assessment_complete"] and profile["failure"] is None
    assert profile["completed_source_id"] == SELECTED and not profile["pending_source_id"]
    assert profile["codec_sha256"] == CODEC_SHA256
    assert profile["joint_leaf_count_before_lp"] == 2008
    assert profile["joint_leaf_weighted_type_count_before_lp"] == 2554
    from spectral_quadratic_field_last_codec import read_parent

    for summary in profile["candidate"]:
        sid = summary["source_id"]
        result["active_source_id"] = sid
        parent = read_parent(summary["storage"], directory=WORK)
        assert parent["source_id"] == sid and parent["complete"]
        assert len(parent["branch"]) == len(summary["branch_summary"])
        ordinary_rows = len(parent["minimal_polynomial_descending"]) - 1
        assert len(parent["rebuilt_full_target_descending"]) == ordinary_rows
        norm_rows = len(parent["quadratic_factor"])
        assert ordinary_rows >= 3 and norm_rows in (1, 2)
        row = {"source_id": sid, "ordinary_row_count": ordinary_rows,
               "norm_row_count_per_leaf": norm_rows,
               "full_row_count_per_leaf": ordinary_rows + norm_rows,
               "solver_row_count_after_universal_redundancy_per_leaf": ordinary_rows + norm_rows - 2,
               "branch": [], "source_storage": summary["storage"]}
        for branch, before in zip(parent["branch"], summary["branch_summary"]):
            identity = {key: branch[key] for key in ("inherited_branch_index", "support_case_index", "family", "source_file", "source_sha256", "projection_joint_class_index")}
            assert all(identity[key] == before[key] for key in identity)
            assert branch["allowed_deletion_index"] == before["allowed_deletion_index"]
            output_branch = {"inherited_projection_identity": identity,
                             "before_field_allowed_deletion_index": branch["allowed_deletion_index"],
                             "field_class_count_by_factor": [len(p["class"]) for p in branch["factor_partition"]],
                             "zero_type_count_by_factor": [len(p["zero_deletion_index"]) for p in branch["factor_partition"]],
                             "omitted_joint_leaf_count": len(branch["omitted_joint_class"]), "leaf": []}
            assert len(branch["factor_partition"]) == norm_rows
            for index, leaf in enumerate(branch["joint_class"]):
                allowed = leaf["allowed_deletion_index"]
                signature = leaf["field_class_index_by_factor"]
                assert allowed == sorted(set(allowed)) and allowed
                assert len(signature) == norm_rows
                assert all(0 <= j < len(p["class"]) for j, p in zip(signature, branch["factor_partition"]))
                output_branch["leaf"].append({"joint_leaf_index": index,
                                              "field_class_index_by_factor": signature,
                                              "allowed_deletion_index": allowed,
                                              "allowed_column_count": len(allowed)})
            row["branch"].append(output_branch)
        widths = [leaf["allowed_column_count"] for b in row["branch"] for leaf in b["leaf"]]
        row["live_leaf_count"] = len(widths)
        row["allowed_column_use_count"] = sum(widths)
        row["allowed_column_count_distribution"] = dict(sorted(Counter(widths).items()))
        row["maximum_allowed_column_count"] = max(widths)
        row["total_norm_row_count"] = len(widths) * norm_rows
        row["norm_coefficient_entry_count"] = sum(widths) * norm_rows
        row["full_matrix_entry_count"] = sum(widths) * (ordinary_rows + norm_rows)
        assert row["live_leaf_count"] == summary["count"]["joint_leaf_count_before_lp"]
        assert row["allowed_column_use_count"] == summary["count"]["joint_leaf_weighted_type_count_before_lp"]
        for part in summary["storage"]["part"]:
            result["input_sha256"][part["file"]] = part["compressed_sha256"]
        result["candidate"].append(row)
        result["active_source_id"] = None
        del parent, row, widths, branch
    assert [r["source_id"] for r in result["candidate"]] == SELECTED
    result["stream_shard_byte_integrity_verified"] = True


if __name__ == "__main__":
    assert not OUTPUT.exists(), "One metadata inventory only; do not overwrite"
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, WORK_LIMIT - time.process_time()))
    try:
        run()
        signal.setitimer(signal.ITIMER_PROF, 0)
        result["scope_complete"] = True
    except BudgetExpired:
        result["scope_complete"] = False
        result["failure"] = "Metadata-only work deadline expired; complete parent metadata retained"
    except Exception as exc:
        result["scope_complete"] = False
        result["failure"] = type(exc).__name__ + ": " + str(exc)
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        result["completed_source_id"] = [r["source_id"] for r in result["candidate"]]
        result["pending_source_id"] = [sid for sid in SELECTED if sid not in result["completed_source_id"]]
        for key in ("live_leaf_count", "allowed_column_use_count", "total_norm_row_count", "norm_coefficient_entry_count", "full_matrix_entry_count"):
            result[key] = sum(r[key] for r in result["candidate"])
        result["maximum_allowed_column_count"] = max((r["maximum_allowed_column_count"] for r in result["candidate"]), default=0)
        result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        result["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
        with OUTPUT.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2)
            stream.write("\n")
        print(json.dumps({key: value for key, value in result.items() if key not in ("candidate", "input_sha256")}, indent=2))
        print(json.dumps({"elapsed_cpu_seconds_including_import_and_artifact_output": time.process_time()}))
