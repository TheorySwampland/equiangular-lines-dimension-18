"""Replay complete archived capacity certificates using the standard library.

The local checks concern the support-capacity stage only. The merged ledger
also inherits the separately published dyadic-frame results; they are not
silently counted as new mathematical checks by this script.
"""
from pathlib import Path
import json
import sys
import time
import verify_short
import verify_occupancy
import controls

HERE = Path(__file__).resolve().parent

def run():
    if not __debug__:
        raise RuntimeError("Verification requires assertions enabled; do not use -O")
    started = time.monotonic()
    short = verify_short.run()
    capacity = verify_occupancy.run()
    control = controls.run()
    inherited = {4, 5, 6, 12, 18, 20, 27}
    proved_here = set(capacity["new_parent_exclusions"])
    excluded = sorted(inherited | proved_here)
    assert excluded == [3, 4, 5, 6, 12, 18, 20, 27]
    result = {
        "verified": short["verified"] and capacity["verified"] and control["verified"],
        "scope": "Exact finite checks for the archived support-capacity stage, plus an explicitly inherited merged ledger; not general 58-line nonexistence",
        "publication_base": "c4e31cd7baea674302f2038c7406d395a27e03e0",
        "short_proofs": short,
        "historical_capacity_stage": capacity,
        "actual_configuration_controls": control,
        "merged_ledger": {
            "inherited_excluded_ids": sorted(inherited),
            "support_capacity_excluded_ids": sorted(proved_here),
            "added_relative_to_publication_base": sorted(proved_here - inherited),
            "excluded_integer_parent_ids": excluded,
            "remaining_integer_parent_ids": [i for i in range(28) if i not in excluded],
            "remaining_count": 28 - len(excluded),
            "remote_proof_chain_reexecuted_by_this_script": False,
            "ID4_status": "Excluded by the separately published dyadic-frame proof; the local short checker proves only its k=0 face",
        },
        "task_status": {"58": "active", "59_optimization": "pending"},
        "python": sys.version.split()[0],
        "elapsed_seconds": time.monotonic() - started,
    }
    (HERE / "verification.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"verified": result["verified"], "checked_branches": capacity["branch_coverage"], "historical_excluded_branches": capacity["excluded_branches"], "merged_integer_parent_survivors": result["merged_ledger"]["remaining_count"], "elapsed_seconds": result["elapsed_seconds"]}, indent=2))
    return result

if __name__ == "__main__":
    run()
