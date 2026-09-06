"""Independently audit the primitive odd-eigenvector branch obstruction.

This standard-library program imports no producer helper and solves no LP.
It reconstructs every diagonal from the frozen deletion polynomial, checks the
integer projector normalization, and scans every previously feasible branch.
"""

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import time


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def evaluate(coefficient, argument):
    total = Fraction(0)
    for value in coefficient:
        total = total * argument + Fraction(value)
    return total


def valuation(value):
    assert type(value) is int and value > 0
    result = 0
    while value % 2 == 0:
        result += 1
        value //= 2
    return result


def audit(source, directory, producer):
    assert source["assessment_complete"]
    assert source["selected_count"] == source["completed_count"] == 137
    assert len(source["candidate"]) == 137
    assert not source["uses_additional_primitive_eigenvector_parity_condition"]
    for name, expected in source["input_sha256"].items():
        assert digest((directory / name).read_bytes()) == expected, name
    assert [row["source_id"] for row in source["candidate"]] == source["selected_source_id"]
    assert producer["assessment_complete"]
    produced_branch = {(row["source_id"], row["joint_class_index"]): row
                       for row in producer["branch"]}
    assert len(produced_branch) == len(producer["branch"])
    compared_branch = set()

    checked_diagonal = 0
    checked_root = 0
    checked_branch = 0
    excluded_branch = 0
    candidate = []
    newly_excluded = []
    for row in source["candidate"]:
        raw = (directory / row["record_file"]).read_bytes()
        assert digest(raw) == row["record_sha256"]
        assert digest(raw) == source["input_record_sha256"][row["record_file"]]
        record = json.loads(raw)
        assert record["complete"]
        deck = record["deck"]
        assert len(deck) == row["deletion_deck_size"]
        minimal = row["minimal_polynomial_descending"]
        degree = len(minimal) - 1
        assert minimal[0] == 1 and all(type(value) is int for value in minimal)
        roots = []
        for root in row["root"]:
            eigenvalue = root["eigenvalue"]
            assert type(eigenvalue) is int and eigenvalue % 2
            projector = root["projector_polynomial_descending"]
            assert len(projector) == degree and projector[0] == 1
            assert all(type(value) is int for value in projector)
            product = [0] * (degree + 1)
            for index, value in enumerate(projector):
                product[index] += value
                product[index + 1] -= eigenvalue * value
            assert product == minimal
            derivative = evaluate(projector, eigenvalue)
            assert derivative.denominator == 1 and derivative != 0
            derivative = int(derivative)
            assert derivative == root["minimal_polynomial_derivative"]
            trace = abs(derivative)
            assert trace == root["positive_rank_one_trace"]
            sign = 1 if derivative > 0 else -1
            argument = (eigenvalue - 11) // 2
            diagonal = []
            for polynomial in deck:
                assert len(polynomial) == degree and polynomial[0] == 1
                value = sign * 2 ** (degree - 1) * evaluate(polynomial, argument)
                assert value.denominator == 1 and value >= 0
                diagonal.append(int(value))
            assert diagonal == root["diagonal"]
            roots.append((eigenvalue, trace, diagonal))
            checked_root += 1
            checked_diagonal += len(diagonal)
        assert [item[0] for item in roots] == row["simple_integer_eigenvalue"]

        feasible = [index for index, group in enumerate(row["joint_class"])
                    if group["configuration"]["status"] == "rationally feasible"]
        assert feasible == row["rationally_feasible_joint_class_index"]
        assert row["excluded"] == (not feasible)
        branches = []
        for index in feasible:
            checked_branch += 1
            group = row["joint_class"][index]
            allowed = group["allowed_deletion_index"]
            assert allowed == sorted(set(allowed))
            assert all(type(i) is int and 0 <= i < len(deck) for i in allowed)
            obstruction = []
            support = []
            for eigenvalue, trace, diagonal in roots:
                trace_valuation = valuation(trace)
                modulus = 2 ** trace_valuation
                positive = sorted({diagonal[i] for i in allowed if diagonal[i] > 0})
                support.append({
                    "eigenvalue": eigenvalue,
                    "trace_valuation_two": trace_valuation,
                    "low_valuation_deletion_index":
                        [i for i in allowed if diagonal[i] > 0
                         and diagonal[i] % modulus != 0],
                })
                # A zero diagonal does not supply a nonzero primitive coordinate.
                # Divisibility provides a separate implementation of the test.
                if all(value % modulus == 0 for value in positive):
                    obstruction.append({
                        "eigenvalue": eigenvalue,
                        "trace": trace,
                        "trace_valuation": trace_valuation,
                        "positive_diagonal_value": positive,
                        "minimum_positive_diagonal_valuation":
                            min(map(valuation, positive)) if positive else None,
                    })
            if obstruction:
                excluded_branch += 1
            key = (row["source_id"], index)
            assert produced_branch[key] == {
                "source_id": row["source_id"],
                "joint_class_index": index,
                "root_support": support,
                "excluded": bool(obstruction),
            }
            compared_branch.add(key)
            branches.append({
                "joint_class_index": index,
                "squarefree_class_by_simple_eigenvalue":
                    group["squarefree_class_by_simple_eigenvalue"],
                "excluded": bool(obstruction),
                "obstruction": obstruction,
            })
        excluded = bool(branches) and all(branch["excluded"] for branch in branches)
        if excluded:
            newly_excluded.append(row["source_id"])
        candidate.append({"source_id": row["source_id"],
                          "newly_excluded": excluded, "branch": branches})

    assert checked_branch == 411 and excluded_branch == 59
    assert newly_excluded == [92, 298, 330]
    assert compared_branch == set(produced_branch)
    assert producer["checked_rational_branch_count"] == checked_branch
    assert producer["excluded_rational_branch_count"] == excluded_branch
    assert producer["new_excluded_source_id"] == newly_excluded
    assert producer["previous_odd_rank_one_excluded_source_id"] == source["excluded_source_id"]
    assert producer["retained_source_id"] == [
        source_id for source_id in source["retained_source_id"]
        if source_id not in newly_excluded]
    assert not set(newly_excluded) & set(source["excluded_source_id"])
    assert not set(newly_excluded) & set(source["previous_rank_one_excluded_source_id"])
    return {
        "checked_spectrum_count": len(candidate),
        "checked_root_count": checked_root,
        "recomputed_diagonal_count": checked_diagonal,
        "checked_rational_branch_count": checked_branch,
        "excluded_rational_branch_count": excluded_branch,
        "producer_branch_compared_count": len(compared_branch),
        "new_excluded_source_id": newly_excluded,
        "candidate": candidate,
    }


def main():
    directory = Path(__file__).parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path,
                        default=directory / "spectral_rank_one_odd.json")
    parser.add_argument("--output", type=Path,
                        default=directory / "spectral_rank_one_odd_parity_audit.json")
    parser.add_argument("--result", type=Path,
                        default=directory / "spectral_rank_one_odd_parity.json")
    args = parser.parse_args()
    started = time.monotonic()
    raw = args.source.read_bytes()
    producer_raw = args.result.read_bytes()
    producer = json.loads(producer_raw)
    assert producer["source_file"] == args.source.name
    assert producer["source_sha256"] == digest(raw)
    source_audit_raw = (directory / producer["source_audit_file"]).read_bytes()
    assert digest(source_audit_raw) == producer["source_audit_sha256"]
    source_audit = json.loads(source_audit_raw)
    assert source_audit["audit_complete"]
    assert source_audit["artifact_sha256"][args.source.name] == digest(raw)
    result = audit(json.loads(raw), directory, producer)
    result.update({
        "audit_complete": True,
        "source_file": args.source.name,
        "source_sha256": digest(raw),
        "producer_file": args.result.name,
        "producer_sha256": digest(producer_raw),
        "source_audit_file": producer["source_audit_file"],
        "source_audit_sha256": digest(source_audit_raw),
        "method": "Independent integer projector and exact deletion evaluation; divisibility test on every previously rationally feasible joint branch; no producer import or LP solve",
        "limitation": "Previous square-class branch completeness and previous LP certificates are inherited from the frozen source assessment; this audit establishes the additional primitive-eigenvector obstruction only",
        "elapsed_seconds": time.monotonic() - started,
    })
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "candidate"},
                     indent=2))


if __name__ == "__main__":
    main()
