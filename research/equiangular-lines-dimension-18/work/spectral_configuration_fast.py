"""GLPK proposals with exact primal/Farkas verification and exact fallback.

This independent prototype does not replace upper_spectrum.phase_one or alter
the deletion driver. Floating point output only selects a rational candidate;
every accepted answer is checked against all original coefficient equations.
"""

import argparse
from collections import Counter
from fractions import Fraction as F
import hashlib
import json
from math import gcd, lcm
from pathlib import Path
import signal
import time

from sage.all import MixedIntegerLinearProgram, QQ, matrix, vector
from upper_spectrum import phase_one as exact_phase_one


def rational(value):
    if isinstance(value, float):
        raise ValueError("Original LP data must be exact, not floating point")
    return F(str(value))


def rational_text(value):
    value = rational(value)
    return value.numerator if value.denominator == 1 else str(value)


def exact_data(deck, target):
    """Check the coefficient family required by the existing exact fallback."""
    target = [rational(value) for value in target]
    if len(target) < 3 or target[0] != 59:
        raise ValueError("Expected a 59-to-58 deletion configuration")
    converted = []
    for polynomial in deck:
        if len(polynomial) != len(target):
            raise ValueError("Inconsistent coefficient width")
        row = [rational(value) for value in polynomial]
        if any(value.denominator != 1 for value in row):
            raise ValueError("Deletion polynomials must have integer coefficients")
        row = [value.numerator for value in row]
        if row[0] != 1 or any(target[index] != 59 * row[index] for index in (1, 2)):
            raise ValueError("Fixed coefficient equations are not proportional")
        converted.append(row)
    return converted, target


def verify_configuration(deck, target, result):
    """Check original data exactly; solver status is never proof."""
    try:
        target = [rational(value) for value in target]
        checked_deck = []
        for polynomial in deck:
            if len(polynomial) != len(target):
                return False
            row = []
            for value in polynomial:
                if type(value) is int:
                    row.append(value)
                else:
                    exact = rational(value)
                    if exact.denominator != 1:
                        return False
                    row.append(exact.numerator)
            checked_deck.append(row)
        deck = checked_deck
        status = result["status"]
        if status == "empty deck":
            return not deck and any(target)
        if status == "rationally feasible":
            weights = {}
            for index, value in result["witness"]:
                if type(index) is not int or not 0 <= index < len(deck) or index in weights:
                    return False
                weights[index] = rational(value)
            if any(value < 0 for value in weights.values()):
                return False
            return all(
                sum(value * deck[index][coordinate] for index, value in weights.items()) == expected
                for coordinate, expected in enumerate(target)
            )
        if status == "infeasible":
            certificate = result["certificate"]
            if len(certificate) != len(target) or any(type(value) is not int for value in certificate):
                return False
            if any(sum(a * b for a, b in zip(certificate, polynomial)) < 0 for polynomial in deck):
                return False
            margin = sum(a * b for a, b in zip(certificate, target))
            return margin < 0 and margin == rational(result["margin"])
    except (KeyError, TypeError, ValueError, ZeroDivisionError, IndexError):
        return False
    return False


def primal_from_support(deck, target, support):
    support = sorted(set(support))
    if not support:
        return None
    coefficients = matrix(QQ, len(target), len(support),
                          lambda row, column: deck[support[column]][row])
    try:
        weights = coefficients.solve_right(vector(QQ, target))
    except (ValueError, ZeroDivisionError):
        return None
    result = {
        "status": "rationally feasible",
        "witness": [[index, rational_text(value)] for index, value in zip(support, weights) if value],
        "method": "GLPK structural basis followed by exact QQ solve and all-coordinate verification",
    }
    return result if verify_configuration(deck, target, result) else None


def dual_from_values(deck, target, coordinates, scales, values, method):
    dual = [F(0)] * len(target)
    for coordinate, scale, value in zip(coordinates, scales, values):
        dual[coordinate] = rational(value) / scale
    multiplier = lcm(*(value.denominator for value in dual))
    certificate = [int(value * multiplier) for value in dual]
    divisor = gcd(*certificate)
    if not divisor:
        return None
    certificate = [value // divisor for value in certificate]
    margin = sum(value * rhs for value, rhs in zip(certificate, target))
    result = {
        "status": "infeasible", "certificate": certificate,
        "margin": rational_text(margin), "method": method,
    }
    return result if verify_configuration(deck, target, result) else None


def configure_solver(model, seconds):
    model.solver_parameter("simplex_or_intopt", "simplex_only")
    model.solver_parameter("timelimit", max(0.001, seconds))


def try_primal(deck, target, coordinates, scales, seconds):
    model = MixedIntegerLinearProgram(maximization=False, solver="GLPK")
    count = model.new_variable(nonnegative=True)
    model.set_objective(0)
    for coordinate, scale in zip(coordinates, scales):
        model.add_constraint(
            model.sum((polynomial[coordinate] / scale) * count[index]
                      for index, polynomial in enumerate(deck)) == float(target[coordinate] / scale)
        )
    configure_solver(model, seconds)
    model.solve()
    backend = model.get_backend()
    # All variables are instantiated in order by the leading equation.
    support = [index for index in range(len(deck)) if backend.get_col_stat(index) == 1]
    return primal_from_support(deck, target, support)


def try_dual(deck, target, coordinates, scales, seconds):
    dimension = len(coordinates)
    model = MixedIntegerLinearProgram(maximization=True, solver="GLPK")
    dual = model.new_variable(nonnegative=False)
    model.set_min(dual, -1)
    model.set_max(dual, 1)
    # Instantiate in coordinate order, including coordinates with zero target.
    variables = [dual[index] for index in range(dimension)]
    model.set_objective(model.sum(-float(target[coordinate] / scale) * variable
                                 for coordinate, scale, variable in zip(coordinates, scales, variables)))
    for polynomial in deck:
        model.add_constraint(model.sum((polynomial[coordinate] / scale) * variable
                                       for coordinate, scale, variable in zip(coordinates, scales, variables)) >= 0)
    configure_solver(model, seconds)
    model.solve()
    backend = model.get_backend()

    # A numerical simplex basis identifies exact active equations. False or
    # ill-conditioned choices can only fail the full certificate check.
    rows, rhs = [], []
    for index, polynomial in enumerate(deck):
        state = backend.get_row_stat(index)
        if state in (2, 3, 5):
            # Sage may normalize >= 0 to its negative <= 0. Either bound
            # is exactly zero, so every nonbasic zero-bound row is active.
            rows.append([QQ(polynomial[coordinate]) / scale
                         for coordinate, scale in zip(coordinates, scales)])
            rhs.append(QQ(0))
        elif state != 1:
            return None
    for index in range(dimension):
        state = backend.get_col_stat(index)
        if state in (2, 3):
            rows.append([QQ(index == other) for other in range(dimension)])
            rhs.append(QQ(-1 if state == 2 else 1))
        elif state != 1:
            return None
    if len(rows) == dimension:
        try:
            values = matrix(QQ, rows).solve_right(vector(QQ, rhs))
            result = dual_from_values(
                deck, target, coordinates, scales, values,
                "GLPK bounded-dual basis followed by exact QQ reconstruction and all-column verification",
            )
            if result is not None:
                return result
        except (ValueError, ZeroDivisionError):
            pass

    # A conservative second proposal; denominator guesses never bypass checks.
    approximate = model.get_values(dual)
    for bound in (100, 10000, 1000000):
        values = [F(float(approximate[index])).limit_denominator(bound)
                  for index in range(dimension)]
        result = dual_from_values(
            deck, target, coordinates, scales, values,
            "GLPK bounded dual rationalized then verified on every original column",
        )
        if result is not None:
            return result
    return None


def fast_phase_one(deck, target, solver_seconds=0.2):
    """Return a fully verified configuration, with unchanged exact fallback."""
    deck, target = exact_data(deck, target)
    if not deck:
        return {"status": "empty deck", "method": "No columns and nonzero target", "fast_path": "empty"}
    coordinates = [0] + list(range(3, len(target)))
    scales = [max(1, abs(target[coordinate].numerator),
                  *(abs(polynomial[coordinate]) for polynomial in deck))
              for coordinate in coordinates]
    failures = []
    if solver_seconds > 0:
        for label, attempt in (("primal", try_primal), ("dual", try_dual)):
            try:
                result = attempt(deck, target, coordinates, scales, solver_seconds)
            except Exception as error:
                failures.append({"stage": label, "exception": type(error).__name__})
                result = None
            if result is not None and verify_configuration(deck, target, result):
                result["fast_path"] = label
                return result
    result = exact_phase_one(deck, target)
    if not verify_configuration(deck, target, result):
        raise ArithmeticError("Exact fallback failed independent all-coordinate verification")
    result["fast_path"] = "exact fallback"
    result["method"] = "Unchanged upper_spectrum.phase_one with all-coordinate verification"
    if failures:
        result["numerical_proposal_failure"] = failures
    return result


class BenchmarkDeadline(BaseException):
    pass


def benchmark(seconds, per_status):
    directory = Path(__file__).parent
    manifest_path = directory / "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594-format2.json"
    audit_path = directory / "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594-format2-audit.json"
    raw = manifest_path.read_bytes()
    manifest = json.loads(raw)
    frozen_audit = json.loads(audit_path.read_bytes())
    assert hashlib.sha256(raw).hexdigest() == frozen_audit["manifest_sha256"]
    evidence = {item["spectrum_key"]: item for item in frozen_audit["candidate"]}
    selected = []
    for status in ("rationally feasible", "infeasible"):
        candidates = sorted(
            (item for item in manifest["candidate"] if item.get("configuration_status") == status),
            key=lambda item: (-item["deck_size"], item["source_id"]),
        )
        selected.extend(candidates[:per_status])
    loaded = []
    for item in selected:
        source_raw = (directory / item["record_file"]).read_bytes()
        digest = hashlib.sha256(source_raw).hexdigest()
        assert digest == evidence[item["spectrum_key"]]["record_sha256"]
        source = json.loads(source_raw)
        assert source["complete"] and source["configuration"]["status"] == item["configuration_status"]
        deck, target = exact_data(source["deck"], source["target"])
        assert verify_configuration(deck, target, source["configuration"])
        loaded.append((item, digest, deck, target))

    started = time.monotonic()
    result = []
    interrupted = False
    old_handler = signal.getsignal(signal.SIGALRM)

    def deadline(_signum, _frame):
        raise BenchmarkDeadline()

    signal.signal(signal.SIGALRM, deadline)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        for item, digest, deck, target in loaded:
            begin = time.monotonic()
            baseline = exact_phase_one(deck, target)
            baseline_seconds = time.monotonic() - begin
            assert verify_configuration(deck, target, baseline)
            begin = time.monotonic()
            accelerated = fast_phase_one(deck, target)
            accelerated_seconds = time.monotonic() - begin
            assert verify_configuration(deck, target, accelerated)
            assert baseline["status"] == accelerated["status"] == item["configuration_status"]
            row = {
                "spectrum_key": item["spectrum_key"], "source_id": item["source_id"],
                "record_file": item["record_file"], "record_sha256": digest,
                "deck_size": len(deck), "coefficient_count": len(target),
                "status": accelerated["status"], "fast_path": accelerated["fast_path"],
                "baseline_seconds": baseline_seconds, "accelerated_seconds": accelerated_seconds,
                "baseline_configuration": baseline, "accelerated_configuration": accelerated,
            }
            result.append(row)
            print(json.dumps({key: value for key, value in row.items()
                              if key not in ("baseline_configuration", "accelerated_configuration")}), flush=True)
    except BenchmarkDeadline:
        interrupted = True
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old_handler)
    baseline_time = sum(item["baseline_seconds"] for item in result)
    fast_time = sum(item["accelerated_seconds"] for item in result)
    return {
        "scope": "Isolated exact-certificate benchmark on selected frozen complete deletion decks; no driver integration or new spectrum processing",
        "manifest": str(manifest_path.relative_to(directory)),
        "manifest_sha256": hashlib.sha256(raw).hexdigest(),
        "audit_sha256": hashlib.sha256(audit_path.read_bytes()).hexdigest(),
        "selection": "Largest decks of each status, source-id tie break",
        "requested_per_status": per_status,
        "selected_count": len(loaded), "completed_comparison_count": len(result),
        "benchmark_complete": len(result) == len(loaded),
        "deadline_interrupted": interrupted, "budget_seconds": seconds,
        "elapsed_seconds": time.monotonic() - started,
        "baseline_total_seconds": baseline_time, "accelerated_total_seconds": fast_time,
        "measured_speed_ratio": baseline_time / fast_time if fast_time else None,
        "fast_path_count": dict(Counter(item["fast_path"] for item in result)),
        "all_completed_statuses_match": True,
        "all_completed_certificates_exactly_verified": True,
        "record": result,
        "limitation": "Timing is local to this selected finite sample; numerical status alone never certifies feasibility or exclusion",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--per-status", type=int, default=4)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).with_suffix(".json"))
    args = parser.parse_args()
    if not 0 < args.seconds <= 60:
        raise ValueError("This prototype benchmark is limited to at most 60 seconds")
    result = benchmark(args.seconds, args.per_status)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "record"}, indent=2))


if __name__ == "__main__":
    main()
