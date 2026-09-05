"""Budgeted deletion screening of the fixed 1639-candidate a33a4a8 snapshot.

Read /private/tmp/spectral_general_deletion_a33a4a8.json, previously extracted
with git show, and check its committed SHA-256 before doing any arithmetic.
This never reads or changes the main enumeration's in-progress snapshots.
"""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import signal
import time

from sage.all import QQ, PolynomialRing

from sixty_deck_second import enumerate_children


SNAPSHOT = Path("/private/tmp/spectral_general_deletion_a33a4a8.json")
EXPECTED_SHA256 = "5cda5235e913261beb5a1c55141486b3f243622873dab2d2ef80deb055c6d222"


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=58)
    args = parser.parse_args()
    assert 0 < args.seconds <= 60
    work = Path(__file__).parent
    raw = SNAPSHOT.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == EXPECTED_SHA256
    source = json.loads(raw)
    assert source["complete"] is False and source["polynomial_count"] == 1639
    stats = json.loads((work / "spectral_general_deletion_stats.json").read_text())
    assert stats["source_sha256"] == EXPECTED_SHA256
    order = sorted(stats["candidate"], key=lambda row: (row["distinct_eigenvalue_count"], row["id"]))
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    records = []
    current_id = None
    interrupted_id = None
    started = time.monotonic()
    previous_handler = signal.signal(signal.SIGALRM, expire)
    signal.setitimer(signal.ITIMER_REAL, args.seconds)
    try:
        for detail in order:
            if time.monotonic() - started >= args.seconds:
                break
            current_id = detail["id"]
            source_record = source["polynomial"][current_id - 1]
            poly = ring(list(reversed(source_record["coefficient"])))
            parent = (t + 8) ** 41 * t * poly / 2
            assert parent.is_monic() and parent.degree() == 59
            assert parent[58] == QQ(649) / 2
            assert parent[58] ** 2 - 2 * parent[57] == QQ(59 * 179) / 4
            record = enumerate_children(parent, started, args.seconds)
            if not record["complete"]:
                interrupted_id = current_id
                break
            # Keep the defining F and every reduced child, target and exact
            # certificate. The large repeated-factor coefficient vectors can
            # be reconstructed from F and are deliberately not duplicated.
            record.pop("parent")
            record.pop("forced")
            record["source_id"] = current_id
            record["F_coefficient"] = source_record["coefficient"]
            record["distinct_eigenvalue_count"] = detail["distinct_eigenvalue_count"]
            record["eleven_multiplicity"] = detail["eleven_multiplicity"]
            assert len(record["initial"]) == 3
            if record["deck"] and all(child[-1] == 0 for child in record["deck"]) and record["target"][-1] != 0:
                last = -1 if QQ(record["target"][-1]) > 0 else 1
                record["constant_term_certificate"] = [0] * (len(record["target"]) - 1) + [last]
                record["constant_term_margin"] = str(last * QQ(record["target"][-1]))
            records.append(record)
            if len(records) % 25 == 0:
                bad = sum(row["configuration"]["status"] != "rationally feasible" for row in records)
                print("completed", len(records), "excluded", bad,
                      "current distinct count", detail["distinct_eigenvalue_count"],
                      "elapsed", round(time.monotonic() - started, 2), flush=True)
    except BudgetExpired:
        interrupted_id = current_id
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)
    elapsed = time.monotonic() - started
    completed_ids = {record["source_id"] for record in records}
    unprocessed = [detail["id"] for detail in order if detail["id"] not in completed_ids]
    output = {
        "source_commit": "a33a4a8", "source_sha256": EXPECTED_SHA256,
        "source_snapshot_complete": False, "input_candidate_count": 1639,
        "global_spectrum_coverage": False,
        "scope": "Only completed 59-to-58 necessary deletion checks on the fixed stored candidates",
        "selection_order": "Increasing distinct eigenvalue count, then original 1-based snapshot index",
        "budget_seconds": args.seconds, "elapsed_seconds": elapsed,
        "all_stored_candidates_processed": len(records) == 1639,
        "completed_count": len(records), "interrupted_id": interrupted_id,
        "completed_distinct_eigenvalue_histogram": dict(sorted(Counter(
            record["distinct_eigenvalue_count"] for record in records).items())),
        "excluded_id": [record["source_id"] for record in records
                        if record["configuration"]["status"] != "rationally feasible"],
        "rationally_feasible_id": [record["source_id"] for record in records
                                   if record["configuration"]["status"] == "rationally feasible"],
        "unprocessed_id": unprocessed, "candidate": records,
    }
    assert len(completed_ids) + len(unprocessed) == 1639
    assert len(completed_ids) == len(records)
    assert set(output["excluded_id"]).isdisjoint(output["rationally_feasible_id"])
    (work / "spectral_general_deletion_result.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items()
                      if key not in ("candidate", "excluded_id", "rationally_feasible_id", "unprocessed_id")}, indent=2))
    print("Excluded", len(output["excluded_id"]), "rationally feasible", len(output["rationally_feasible_id"]),
          "unprocessed", len(unprocessed), flush=True)


if __name__ == "__main__":
    main()
