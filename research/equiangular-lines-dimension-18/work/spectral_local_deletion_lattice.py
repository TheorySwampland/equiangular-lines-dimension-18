"""Exact integer-lattice necessity for the 161 stored feasible deletion decks.

This reads a fixed, complete 59-to-58 deck for each selected parent.  It does
not enumerate more spectra, require nonnegative integer counts, or use MILP.
"""

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import signal
import time


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired


def integers(values):
    return [int(value) for value in values]


def main():
    from sage.all import QQ, ZZ, matrix, vector

    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=58)
    args = parser.parse_args()
    assert 0 < args.seconds <= 60
    work = Path(__file__).parent
    started = time.monotonic()
    raw = (work / "spectral_general_deletion_result.json").read_bytes()
    source = json.loads(raw)
    selected_ids = source["rationally_feasible_id"]
    assert len(selected_ids) == len(set(selected_ids)) == 161
    by_id = {row["source_id"]: row for row in source["candidate"]}
    selected = [by_id[index] for index in selected_ids]
    assert all(row["complete"] for row in selected)
    assert all(row["configuration"]["status"] == "rationally feasible"
               for row in selected)
    # This separate full scan precedes any lattice calculation.
    nonintegral_ids = [row["source_id"] for row in selected
                       if any(Fraction(str(x)).denominator != 1
                              for x in row["target"])]
    records = []
    current_id = None
    interrupted_id = None
    previous_handler = signal.signal(signal.SIGALRM, expire)
    remaining = args.seconds - (time.monotonic() - started)
    signal.setitimer(signal.ITIMER_REAL, max(remaining, 0.000001))
    try:
        for row in selected:
            current_id = row["source_id"]
            target_q = vector(QQ, row["target"])
            record = {"source_id": current_id, "complete": True,
                      "deck_count": len(row["deck"]),
                      "coordinate_count": len(target_q),
                      "target_integral": current_id not in nonintegral_ids}
            assert row["deck"]
            assert all(QQ(x).denominator() == 1
                       for deck in row["deck"] for x in deck)
            if current_id in nonintegral_ids:
                coordinate = next(i for i, x in enumerate(target_q)
                                  if x.denominator() != 1)
                record.update(status="excluded: nonintegral target",
                              nonintegral_coordinate=coordinate,
                              nonintegral_value=str(target_q[coordinate]))
                records.append(record)
                continue
            target = vector(ZZ, target_q)
            deck_matrix = matrix(ZZ, row["deck"])
            # The row Hermite basis keeps Smith transforms at most 7 by 7,
            # avoiding large transformations on all deletion candidates.
            basis = deck_matrix.hermite_form(include_zero_rows=False)
            diagonal, left, right = basis.smith_form()
            assert left * basis * right == diagonal
            assert abs(left.det()) == abs(right.det()) == 1
            rank = basis.nrows()
            transformed = target * right
            record.update(lattice_rank=rank,
                          hermite_basis=[integers(v) for v in basis.rows()],
                          smith_diagonal=[int(diagonal[i, i]) for i in range(rank)],
                          transformed_target=integers(transformed))
            failing = next((i for i in range(rank)
                            if transformed[i] % diagonal[i, i] != 0), None)
            if failing is None:
                failing = next((i for i in range(rank, len(target))
                                if transformed[i] != 0), None)
            if failing is not None:
                modulus = (abs(diagonal[failing, failing]) if failing < rank
                           else abs(transformed[failing]) + 1)
                functional = right.column(failing)
                assert modulus > 1
                # This direct check is the exclusion proof and is independent
                # of trusting the computed Hermite or Smith decomposition.
                residues = [int(functional.dot_product(v) % modulus)
                            for v in deck_matrix.rows()]
                residue = int(functional.dot_product(target) % modulus)
                assert all(value == 0 for value in residues) and residue != 0
                record.update(status="excluded: outside integer lattice",
                              certificate={"modulus": int(modulus),
                                           "functional": integers(functional),
                                           "target_residue": residue,
                                           "all_deck_residues_zero": True})
            else:
                quotient = vector(ZZ, [transformed[i] // diagonal[i, i]
                                       for i in range(rank)])
                coefficients = quotient * left
                assert coefficients * basis == target
                record.update(status="integer lattice member",
                              target_basis_coefficient=integers(coefficients))
            records.append(record)
    except BudgetExpired:
        interrupted_id = current_id
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)
    completed = {row["source_id"] for row in records}
    output = {
        "input_file": "spectral_general_deletion_result.json",
        "input_sha256": hashlib.sha256(raw).hexdigest(),
        "original_spectrum_snapshot_commit": source["source_commit"],
        "original_spectrum_snapshot_sha256": source["source_sha256"],
        "global_spectrum_coverage": False,
        "scope": "Integer lattice necessity on the 161 complete rationally feasible stored 59-to-58 decks",
        "method": "Row Hermite basis followed by exact Smith form; direct modular verification for every exclusion",
        "budget_seconds": args.seconds,
        "elapsed_seconds": time.monotonic() - started,
        "selected_id": selected_ids,
        "target_integrality_checked_count": len(selected_ids),
        "nonintegral_target_id": nonintegral_ids,
        "completed_count": len(records),
        "interrupted_id": interrupted_id,
        "unprocessed_selected_id": [index for index in selected_ids if index not in completed],
        "excluded_id": [row["source_id"] for row in records
                        if row["status"].startswith("excluded:")],
        "integer_lattice_member_id": [row["source_id"] for row in records
                                      if row["status"] == "integer lattice member"],
        "previously_excluded_id": source["excluded_id"],
        "original_unprocessed_id": source["unprocessed_id"],
        "candidate": records,
    }
    assert len(completed) + len(output["unprocessed_selected_id"]) == 161
    (work / "spectral_local_deletion_lattice.json").write_text(
        json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items()
                      if key not in ("candidate", "selected_id", "previously_excluded_id",
                                     "original_unprocessed_id", "integer_lattice_member_id")},
                     indent=2))
    print("Lattice member count:", len(output["integer_lattice_member_id"]))


if __name__ == "__main__":
    main()
