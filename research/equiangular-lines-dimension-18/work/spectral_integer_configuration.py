"""Search for, then exactly verify, nonnegative integer deletion counts.

The selected input is a frozen list of hash-bound deletion records.  GLPK
infeasibility is only an exploratory result; it is never an exclusion proof.
Run with the installed Sage Python through uv.
"""

import argparse
from collections import Counter
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path
import time

from sage.all import MixedIntegerLinearProgram


def exact_witness(deck, target, witness):
    """Validate every coordinate, including all fixed leading coefficients."""
    counts = [0] * len(deck)
    for index, value in witness:
        value = Q(str(value))
        if not isinstance(index, int) or not 0 <= index < len(deck):
            return None
        if value.denominator != 1 or value < 0:
            return None
        counts[index] += int(value)
    if sum(counts) != 59:
        return None
    if any(sum(count * column[index] for count, column in zip(counts, deck)) != Q(str(value))
           for index, value in enumerate(target)):
        return None
    return [[index, value] for index, value in enumerate(counts) if value]


def integer_search(deck, target, seconds):
    model = MixedIntegerLinearProgram(maximization=False, solver="GLPK")
    count = model.new_variable(integer=True, nonnegative=True)
    model.set_max(count, 59)
    model.set_objective(0)
    model.add_constraint(model.sum(count[index] for index in range(len(deck))) == 59)
    # The next two equations are fixed multiples of the leading equation;
    # exact_witness nevertheless checks them again after solving.
    for coordinate in range(3, len(target)):
        value = Q(str(target[coordinate]))
        assert value.denominator == 1
        model.add_constraint(model.sum(poly[coordinate] * count[index]
                                       for index, poly in enumerate(deck)) == int(value))
    model.solver_parameter("timelimit", seconds)
    failure = None
    try:
        model.solve()
    except Exception as error:
        failure = str(error)
    try:
        values = model.get_values(count)
        witness = exact_witness(deck, target,
                                [[index, int(round(value))] for index, value in values.items()])
    except Exception:
        witness = None
    if witness is not None:
        return {"status": "verified nonnegative integer configuration", "witness": witness,
                "method": "GLPK MIP followed by exact integer coordinate verification",
                **({"solver_message": failure} if failure else {})}
    text = (failure or "No exactly valid integer witness returned").lower()
    infeasible = "no feasible" in text or "no primal feasible" in text or "infeasible" in text
    return {"status": "solver reports infeasible (uncertified)" if infeasible else "unresolved",
            "method": "GLPK MIP exploration only", "solver_message": failure or text}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--per-spectrum", type=float, default=0.45)
    parser.add_argument("--input", type=Path,
                        default=Path(__file__).with_name("spectral_integer_configuration_input.json"))
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).with_name("spectral_integer_configuration_result.json"))
    args = parser.parse_args()
    directory = Path(__file__).parent
    input_raw = args.input.read_bytes()
    frozen = json.loads(input_raw)
    assert frozen["selected_count"] == len(frozen["candidate"]) == 348
    started = time.monotonic()
    records = []
    pending = []
    for selected in frozen["candidate"]:
        raw = (directory / selected["record_file"]).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == selected["record_sha256"]
        source = json.loads(raw)
        assert source["complete"] and source["configuration"]["status"] == "rationally feasible"
        assert source["spectrum_key"] == selected["spectrum_key"]
        deck, target = source["deck"], source["target"]
        assert source["deck_size"] == len(deck) == selected["deck_size"]
        assert all(poly[:3] == deck[0][:3] and poly[0] == 1 for poly in deck)
        assert Q(str(target[0])) == 59
        record = {"spectrum_key": selected["spectrum_key"], "source_id": selected["source_id"],
                  "record_sha256": selected["record_sha256"], "deck_size": len(deck),
                  "status": "not searched", "search_seconds": 0.0}
        records.append(record)
        witness = exact_witness(deck, target, source["configuration"]["witness"])
        assert (witness is not None) == selected["existing_witness_integer"]
        if witness is not None:
            record.update({"status": "verified nonnegative integer configuration", "witness": witness,
                           "method": "existing rational witness is integral; all coordinates exactly verified"})
        else:
            pending.append((len(deck), record, deck, target))
    pending.sort(key=lambda item: (item[0], item[1]["source_id"]))

    def save():
        counts = Counter(record["status"] for record in records)
        verified = counts["verified nonnegative integer configuration"]
        result = {
            "input_file": args.input.name,
            "input_sha256": hashlib.sha256(input_raw).hexdigest(),
            "scope": "Nonnegative integer solutions of the complete first-deletion coefficient equations for a frozen set of 348 rationally feasible spectra; no matrix realization claimed",
            "assessment_complete": verified == len(records),
            "selected_count": len(records),
            "attempted_count": len(records) - counts["not searched"],
            "verified_integer_count": verified,
            "uncertified_infeasible_count": counts["solver reports infeasible (uncertified)"],
            "unresolved_count": counts["unresolved"] + counts["not searched"],
            "count_by_status": dict(counts),
            "search_budget_seconds": args.seconds,
            "per_spectrum_solver_limit_seconds": args.per_spectrum,
            "elapsed_seconds": time.monotonic() - started,
            "candidate": records,
            "limitation": "A solver infeasibility report is unverified and supplies no mathematical exclusion",
        }
        args.output.write_text(json.dumps(result, indent=2) + "\n")
        return result

    save()
    for _, record, deck, target in pending:
        remaining = args.seconds - (time.monotonic() - started)
        if remaining <= 0:
            break
        before = time.monotonic()
        record.update(integer_search(deck, target, min(args.per_spectrum, remaining)))
        record["search_seconds"] = time.monotonic() - before
        print(record["source_id"], "deck", len(deck), record["status"],
              "seconds", round(record["search_seconds"], 3), flush=True)
        save()
    result = save()
    print(json.dumps({key: value for key, value in result.items() if key != "candidate"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
