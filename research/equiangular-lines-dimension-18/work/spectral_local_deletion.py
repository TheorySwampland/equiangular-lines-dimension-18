"""Apply local-edge necessary conditions to the existing 235 complete decks.

This is a bounded exact rational calculation, with no child re-enumeration.
All source files remain unchanged.  Every new certificate is checked directly.
"""

import argparse
from collections import Counter
from fractions import Fraction as Q
import hashlib
import json
from math import comb
from pathlib import Path
import signal
import time

from upper_spectrum import phase_one


EXPECTED_SHA256 = "296bdcbe9678699d2599064d289c87aee9eb9909a013649af825ff5c3f72fff8"


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired


def power_three(coefficient):
    a, b, c = map(Q, coefficient[1:4])
    return -a**3 + 3 * a * b - 3 * c


def check_record(record):
    deck = record["deck"]
    target = list(map(Q, record["target"]))
    trace_three = 24030 - 12 * record["F_coefficient"][3]
    total_edge = Q(6 * comb(59, 3) - trace_three, 4)
    assert total_edge.denominator == 1
    assert total_edge > Q(85505, 2)
    parity = int(total_edge) % 2
    squarefree_three = power_three(record["squarefree"])
    edge = [
        Q(4759 - 8 * squarefree_three + 8 * power_three(child), 12)
        for child in deck
    ]
    removed = {
        "nonintegral": [i for i, value in enumerate(edge) if value.denominator != 1],
        "outside_edge_interval": [
            i for i, value in enumerate(edge) if not 692 <= value <= 730
        ],
        "wrong_common_parity": [
            i for i, value in enumerate(edge)
            if value.denominator == 1 and int(value) % 2 != parity
        ],
    }
    forbidden = set().union(*map(set, removed.values()))
    kept = [i for i in range(len(deck)) if i not in forbidden]
    augmented = [deck[i] + [int(edge[i] >= 725)] for i in kept]
    # sum high-counts - slack = 1 expresses the required existence of a
    # high-edge base as a necessary rational condition for integral counts.
    augmented.append([0] * len(target) + [-1])
    augmented_target = target + [Q(1)]
    configuration = phase_one(augmented, augmented_target)
    high_count = None
    if configuration["status"] == "rationally feasible":
        witness = {i: Q(value) for i, value in configuration["witness"]}
        assert all(value >= 0 for value in witness.values())
        assert all(
            sum(witness.get(i, 0) * child[j] for i, child in enumerate(augmented))
            == value
            for j, value in enumerate(augmented_target)
        )
        high_count = sum(
            witness.get(i, 0) * augmented[i][-1] for i in range(len(kept))
        )
        assert high_count >= 1
        assert sum(
            witness.get(i, 0) * edge[original] for i, original in enumerate(kept)
        ) == total_edge
    else:
        certificate = configuration["certificate"]
        assert all(
            sum(a * b for a, b in zip(certificate, child)) >= 0
            for child in augmented
        )
        assert sum(a * b for a, b in zip(certificate, augmented_target)) < 0
    return {
        "source_id": record["source_id"],
        "eleven_multiplicity": record["eleven_multiplicity"],
        "parent_trace_cube": trace_three,
        "sum_edge_count": int(total_edge),
        "required_parity": parity,
        "source_deck_size": len(deck),
        "edge_count": [str(value) if value.denominator != 1 else int(value) for value in edge],
        "removed_index": removed,
        "retained_source_index": kept,
        "retained_deck_size": len(kept),
        "high_edge_child_count": sum(edge[i] >= 725 for i in kept),
        "source_configuration_status": record["configuration"]["status"],
        "configuration": configuration,
        "witness_high_edge_mass": None if high_count is None else str(high_count),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=58)
    args = parser.parse_args()
    assert 0 < args.seconds <= 60
    work = Path(__file__).parent
    source_path = work / "spectral_general_deletion_result.json"
    raw = source_path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == EXPECTED_SHA256
    source = json.loads(raw)
    assert source["completed_count"] == 235
    assert len(source["rationally_feasible_id"]) == 161
    assert len(source["excluded_id"]) == 74
    records = []
    interrupted_id = None
    current_id = None
    started = time.monotonic()
    previous_handler = signal.signal(signal.SIGALRM, expire)
    signal.setitimer(signal.ITIMER_REAL, args.seconds)
    try:
        for record in source["candidate"]:
            current_id = record["source_id"]
            records.append(check_record(record))
            if len(records) % 25 == 0:
                print("completed", len(records), "elapsed",
                      round(time.monotonic() - started, 3), flush=True)
    except BudgetExpired:
        interrupted_id = current_id
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)
    elapsed = time.monotonic() - started
    completed_ids = {row["source_id"] for row in records}
    source_excluded = set(source["excluded_id"])
    excluded = {row["source_id"] for row in records
                if row["configuration"]["status"] != "rationally feasible"}
    low_multiplicity = {row["source_id"] for row in records
                        if row["eleven_multiplicity"] < 5}
    all_edge = [value for row in records for value in row["edge_count"]]
    removal_counts = Counter()
    for row in records:
        for reason, indices in row["removed_index"].items():
            removal_counts[reason] += len(indices)
    output = {
        "source_file": source_path.name,
        "source_sha256": EXPECTED_SHA256,
        "source_snapshot_commit": source["source_commit"],
        "source_snapshot_sha256": source["source_sha256"],
        "global_spectrum_coverage": False,
        "scope": "Local-edge filtering and rational configuration on existing complete decks only",
        "input_complete_deck_count": 235,
        "budget_seconds": args.seconds,
        "elapsed_seconds": elapsed,
        "completed_count": len(records),
        "all_input_decks_processed": len(records) == 235,
        "interrupted_id": interrupted_id,
        "unprocessed_input_id": [
            row["source_id"] for row in source["candidate"]
            if row["source_id"] not in completed_ids
        ],
        "prior_unprocessed_snapshot_id": source["unprocessed_id"],
        "source_excluded_count": 74,
        "local_excluded_id": sorted(excluded),
        "new_local_excluded_id": sorted(excluded - source_excluded),
        "overlap_with_source_excluded_id": sorted(excluded & source_excluded),
        "eleven_multiplicity_below_five_id": sorted(low_multiplicity),
        "combined_excluded_id": sorted(excluded | low_multiplicity),
        "new_combined_excluded_id": sorted((excluded | low_multiplicity) - source_excluded),
        "rationally_feasible_id": [
            row["source_id"] for row in records
            if row["configuration"]["status"] == "rationally feasible"
            and row["source_id"] not in low_multiplicity
        ],
        "child_count": len(all_edge),
        "child_removal_count": dict(removal_counts),
        "edge_count_histogram": dict(sorted(Counter(all_edge).items())),
        "candidate": records,
    }
    (work / "spectral_local_deletion.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items()
                      if key not in ("candidate", "prior_unprocessed_snapshot_id",
                                     "rationally_feasible_id", "combined_excluded_id",
                                     "overlap_with_source_excluded_id",
                                     "local_excluded_id")}, indent=2), flush=True)


if __name__ == "__main__":
    main()
