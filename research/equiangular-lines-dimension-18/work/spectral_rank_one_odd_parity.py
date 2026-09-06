"""Exact primitive odd-eigenvector support obstruction on frozen branches.

This adds no LP solve. It checks whether a previously rationally feasible
square-class branch has any diagonal of valuation below its projector trace.
"""

import hashlib
import json
from pathlib import Path
import time


def valuation_two(value):
    assert type(value) is int and value > 0
    return (value & -value).bit_length() - 1


def main():
    work = Path(__file__).parent
    started = time.process_time()
    source_name = "spectral_rank_one_odd.json"
    audit_name = "spectral_rank_one_odd_audit.json"
    raw = (work / source_name).read_bytes()
    audit_raw = (work / audit_name).read_bytes()
    source = json.loads(raw)
    audit = json.loads(audit_raw)
    source_hash = hashlib.sha256(raw).hexdigest()
    assert source["assessment_complete"] and source["completed_count"] == 137
    assert audit["audit_complete"] and audit["artifact_sha256"][source_name] == source_hash
    branches = []
    newly_excluded = []
    retained = []
    for candidate in source["candidate"]:
        if candidate["excluded"]:
            continue
        source_id = candidate["source_id"]
        possible = False
        for index in candidate["rationally_feasible_joint_class_index"]:
            group = candidate["joint_class"][index]
            root_support = []
            blocked = False
            for root in candidate["root"]:
                assert root["eigenvalue"] % 2 == 1
                trace_valuation = valuation_two(root["positive_rank_one_trace"])
                low = [i for i in group["allowed_deletion_index"]
                       if root["diagonal"][i] > 0
                       and valuation_two(root["diagonal"][i]) < trace_valuation]
                root_support.append({"eigenvalue": root["eigenvalue"],
                                     "trace_valuation_two": trace_valuation,
                                     "low_valuation_deletion_index": low})
                if not low:
                    blocked = True
            branches.append({"source_id": source_id,
                             "joint_class_index": index,
                             "root_support": root_support,
                             "excluded": blocked})
            if not blocked:
                possible = True
        (retained if possible else newly_excluded).append(source_id)
    result = {
        "scope": "Primitive odd-integer-eigenvector support obstruction on all rationally feasible square-class branches of the frozen complete 137-spectrum odd batch; no new LP solve",
        "source_file": source_name,
        "source_sha256": source_hash,
        "source_audit_file": audit_name,
        "source_audit_sha256": hashlib.sha256(audit_raw).hexdigest(),
        "assessment_complete": True,
        "checked_rational_branch_count": len(branches),
        "excluded_rational_branch_count": sum(entry["excluded"] for entry in branches),
        "previous_odd_rank_one_excluded_source_id": source["excluded_source_id"],
        "new_excluded_source_id": newly_excluded,
        "retained_source_id": retained,
        "branch": branches,
        "elapsed_cpu_seconds": time.process_time() - started,
        "limitation": "A surviving branch only has a possible low-valuation support; its integer count, sign, and matrix realization are not established",
    }
    assert result["checked_rational_branch_count"] == 411
    assert result["excluded_rational_branch_count"] == 59
    assert newly_excluded == [92, 298, 330]
    (work / "spectral_rank_one_odd_parity.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("branch", "retained_source_id")}, indent=2))


if __name__ == "__main__":
    main()
