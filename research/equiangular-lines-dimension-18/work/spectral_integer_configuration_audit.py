"""Verify frozen deletion-count witnesses using Python's standard library.

Run from any directory:
    UV_CACHE_DIR=/tmp/equiangular-uv-cache uv run --no-project python \
        spectral_integer_configuration_audit.py

The audit checks hash-bound input records and every coordinate of A*n=b.
It does not re-enumerate the deletion decks or establish their completeness.
An integer count witness is only a necessary-condition survivor, not a Seidel
matrix or an equiangular-line construction. Solver infeasibility reports are
retained as uncertified and never treated as mathematical exclusions.
"""

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys


FROZEN_INPUT_SHA256 = "a73a8cd904f4b5d79bc55e938a775c1023ae0607e7aae9630b0e2ec1868042df"
FROZEN_COUNT = 348
FROZEN_BASELINE_INTEGER_COUNT = 258
VERIFIED = "verified nonnegative integer configuration"
UNCERTIFIED = "solver reports infeasible (uncertified)"
UNRESOLVED = "unresolved"
NOT_SEARCHED = "not searched"
ALLOWED_STATUS = {VERIFIED, UNCERTIFIED, UNRESOLVED, NOT_SEARCHED}


class AuditError(ValueError):
    """An input or certificate failed an exact, non-optional check."""


def require(condition, message):
    if not condition:
        raise AuditError(message)


def exact_integer(value, label):
    require(type(value) is int, f"{label}: expected a JSON integer")
    return value


def exact_rational(value, label):
    require(type(value) is int or isinstance(value, str),
            f"{label}: expected an integer or a rational string")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as error:
        raise AuditError(f"{label}: malformed rational") from error


def read_json(path):
    raw = path.read_bytes()
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def contained_file(directory, relative, label):
    require(isinstance(relative, str), f"{label}: expected a relative filename")
    require(not Path(relative).is_absolute(), f"{label}: absolute path rejected")
    candidate = (directory / relative).resolve()
    require(candidate.is_relative_to(directory.resolve()),
            f"{label}: file escapes the input directory")
    return candidate


def check_witness(witness, deck, target, label, integer):
    """Check sparse counts, including indices, signs, sum, and all coefficients."""
    require(isinstance(witness, list), f"{label}: witness must be a list")
    require(bool(witness), f"{label}: witness is empty")
    seen = set()
    coefficient_sum = [Fraction(0) for _ in target]
    count_sum = Fraction(0)
    all_integer = True
    for position, pair in enumerate(witness):
        require(isinstance(pair, list) and len(pair) == 2,
                f"{label}[{position}]: expected [deck_index, count]")
        index = exact_integer(pair[0], f"{label}[{position}].index")
        require(0 <= index < len(deck), f"{label}: deck index {index} out of range")
        require(index not in seen, f"{label}: duplicate deck index {index}")
        seen.add(index)
        count = (Fraction(exact_integer(pair[1], f"{label}[{position}].count"))
                 if integer else exact_rational(pair[1], f"{label}[{position}].count"))
        require(count >= 0, f"{label}: negative count at index {index}")
        all_integer = all_integer and count.denominator == 1
        count_sum += count
        for coordinate in range(len(target)):
            coefficient_sum[coordinate] += count * deck[index][coordinate]
    require(count_sum == 59, f"{label}: count sum is {count_sum}, expected 59")
    for coordinate, (actual, expected) in enumerate(zip(coefficient_sum, target)):
        require(actual == expected,
                f"{label}: coordinate {coordinate}: {actual} != {expected}")
    return all_integer


def audit(input_path, result_path):
    frozen, input_hash = read_json(input_path)
    require(input_hash == FROZEN_INPUT_SHA256, "Input differs from the frozen 348-record snapshot")
    require(frozen["selected_count"] == len(frozen["candidate"]) == FROZEN_COUNT,
            "Frozen candidate count mismatch")
    require(frozen["completed_unique_count"] == 491, "Frozen source scope mismatch")
    records = {}
    baseline_integer_count = 0
    deck_count = 0
    for row in frozen["candidate"]:
        key = row["spectrum_key"]
        require(isinstance(key, str) and key not in records, "Duplicate or invalid input key")
        path = contained_file(input_path.parent, row["record_file"], f"{key}.record_file")
        record, record_hash = read_json(path)
        require(record_hash == row["record_sha256"], f"{key}: record hash mismatch")
        require(record["spectrum_key"] == key, f"{key}: record spectrum key mismatch")
        require(record["complete"] is True, f"{key}: record deck is marked incomplete")
        deck = record["deck"]
        require(isinstance(deck, list), f"{key}: deck must be a list")
        require(len(deck) == record["deck_size"] == row["deck_size"] > 0,
                f"{key}: deck size mismatch")
        target = [exact_rational(value, f"{key}.target") for value in record["target"]]
        require(len(target) > 0 and target[0] == 59, f"{key}: invalid leading target")
        require(len(target) == record["distinct_eigenvalue_count"],
                f"{key}: coefficient dimension mismatch")
        seen_deck = set()
        for polynomial in deck:
            require(isinstance(polynomial, list) and len(polynomial) == len(target),
                    f"{key}: ragged deck")
            for coefficient in polynomial:
                exact_integer(coefficient, f"{key}.deck coefficient")
            require(polynomial[0] == 1, f"{key}: a deck column is not monic")
            require(tuple(polynomial) not in seen_deck, f"{key}: duplicate deck column")
            seen_deck.add(tuple(polynomial))
        old = record["configuration"]
        require(old["status"] == "rationally feasible", f"{key}: wrong baseline status")
        baseline_integer = check_witness(old["witness"], deck, target,
                                         f"{key}.baseline", integer=False)
        require(type(row["existing_witness_integer"]) is bool,
                f"{key}: baseline flag must be boolean")
        require(baseline_integer == row["existing_witness_integer"],
                f"{key}: baseline integrality flag mismatch")
        baseline_integer_count += baseline_integer
        records[key] = (row, deck, target)
        deck_count += len(deck)
    require(baseline_integer_count == FROZEN_BASELINE_INTEGER_COUNT,
            "Baseline integer witness count mismatch")

    result, result_hash = read_json(result_path)
    require(result["input_sha256"] == input_hash, "Result input hash mismatch")
    result_input = contained_file(result_path.parent, result["input_file"], "result.input_file")
    require(result_input == input_path.resolve(), "Result input filename mismatch")
    require(result["selected_count"] == FROZEN_COUNT, "Result selected count mismatch")
    require(isinstance(result["candidate"], list), "Result candidate must be a list")
    require(len(result["candidate"]) == FROZEN_COUNT, "Result candidate count mismatch")
    seen_result = set()
    statuses = Counter()
    support_sizes = []
    new_support_sizes = []
    reports = []
    for row in result["candidate"]:
        key = row["spectrum_key"]
        require(key in records and key not in seen_result, f"{key}: unknown or repeated result key")
        seen_result.add(key)
        original, deck, target = records[key]
        require(row["source_id"] == original["source_id"], f"{key}: source ID mismatch")
        require(row["record_sha256"] == original["record_sha256"], f"{key}: result record hash mismatch")
        status = row["status"]
        require(status in ALLOWED_STATUS, f"{key}: unsupported status {status!r}")
        if status == VERIFIED:
            check_witness(row["witness"], deck, target, f"{key}.integer", integer=True)
            support_size = sum(count > 0 for _, count in row["witness"])
            support_sizes.append(support_size)
            if not original["existing_witness_integer"]:
                new_support_sizes.append(support_size)
        else:
            require("witness" not in row, f"{key}: unverified status includes a witness")
            require(not original["existing_witness_integer"],
                    f"{key}: known integer baseline was left unverified")
        statuses[status] += 1
        reports.append({
            "spectrum_key": key,
            "source_id": original["source_id"],
            "record_sha256": original["record_sha256"],
            "deck_size": len(deck),
            "coefficient_count": len(target),
            "status": status,
            "exact_integer_witness_verified": status == VERIFIED,
        })
    require(seen_result == set(records), "Result omitted frozen candidates")
    for field, expected in [
        ("verified_integer_count", statuses[VERIFIED]),
        ("uncertified_infeasible_count", statuses[UNCERTIFIED]),
        ("unresolved_count", statuses[UNRESOLVED] + statuses[NOT_SEARCHED]),
        ("attempted_count", FROZEN_COUNT - statuses[NOT_SEARCHED]),
    ]:
        require(type(result[field]) is int and result[field] == expected,
                f"Result {field} mismatch")
    require(type(result["assessment_complete"]) is bool, "assessment_complete must be boolean")
    if result["assessment_complete"]:
        require(statuses[VERIFIED] == FROZEN_COUNT,
                "assessment_complete asserted with unverified integer feasibility")

    return {
        "audit_passed": True,
        "scope": "Exact integer count witnesses on the frozen 348 rationally feasible deletion records; no deck re-enumeration, no matrix construction, no global spectrum claim",
        "input_sha256": input_hash,
        "result_sha256": result_hash,
        "audit_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "frozen_candidate_count": FROZEN_COUNT,
        "hash_verified_record_count": len(records),
        "deck_column_count": deck_count,
        "baseline_rational_witness_count": len(records),
        "baseline_integer_witness_count": baseline_integer_count,
        "verified_integer_count": statuses[VERIFIED],
        "new_integer_witness_count": statuses[VERIFIED] - baseline_integer_count,
        "uncertified_infeasible_count": statuses[UNCERTIFIED],
        "unresolved_count": statuses[UNRESOLVED] + statuses[NOT_SEARCHED],
        "all_integer_feasibility_verified": statuses[VERIFIED] == FROZEN_COUNT,
        "mathematical_exclusion_count": 0,
        "integer_witness_support_total": sum(support_sizes),
        "integer_witness_support_maximum": max(support_sizes, default=0),
        "integer_witness_support_histogram": dict(sorted(Counter(support_sizes).items())),
        "new_integer_witness_support_total": sum(new_support_sizes),
        "new_integer_witness_support_maximum": max(new_support_sizes, default=0),
        "new_integer_witness_support_histogram": dict(sorted(Counter(new_support_sizes).items())),
        "candidate": reports,
    }


def main():
    directory = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=directory / "spectral_integer_configuration_input.json")
    parser.add_argument("--result", type=Path, default=directory / "spectral_integer_configuration_result.json")
    parser.add_argument("--output", type=Path, default=directory / "spectral_integer_configuration_audit.json")
    args = parser.parse_args()
    try:
        report = audit(args.input.resolve(), args.result.resolve())
    except (AuditError, KeyError, TypeError, OSError, json.JSONDecodeError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {report['verified_integer_count']}/{FROZEN_COUNT} exact integer witnesses; "
          f"{report['uncertified_infeasible_count']} uncertified infeasibility reports; "
          f"{report['unresolved_count']} unresolved; "
          f"{report['new_integer_witness_count']} new integer witnesses; no mathematical exclusions")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
