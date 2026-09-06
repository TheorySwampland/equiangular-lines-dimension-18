"""Bounded exact integer-span profile of the 24 norm-class survivor branches.

Integer row elimination produces directly checkable certificates: an integer
combination of the original columns, or a modular functional vanishing on all
allowed columns and not on the target. No LP or ILP is run.
"""

import time

STARTED_CPU = time.process_time()

import hashlib
import json
from pathlib import Path
import signal

from fractions import Fraction
from math import lcm


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired


def ints(values):
    return [int(value) for value in values]


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def extended_gcd(a, b):
    old_r, r, old_s, s, old_t, t = a, b, 1, 0, 0, 1
    while r:
        quotient = old_r // r
        old_r, r = r, old_r - quotient * r
        old_s, s = s, old_s - quotient * s
        old_t, t = t, old_t - quotient * t
    if old_r < 0:
        old_r, old_s, old_t = -old_r, -old_s, -old_t
    return old_r, old_s, old_t


def integer_row_echelon(rows):
    """Unimodular row operations, retaining each row's original coefficients."""
    m, n = len(rows), len(rows[0])
    echelon = [list(row) for row in rows]
    transform = [[int(i == j) for j in range(m)] for i in range(m)]
    pivots = []
    for column in range(n):
        r = len(pivots)
        first = next((j for j in range(r, m) if echelon[j][column]), None)
        if first is None:
            continue
        echelon[r], echelon[first] = echelon[first], echelon[r]
        transform[r], transform[first] = transform[first], transform[r]
        for j in range(r + 1, m):
            a, b = echelon[r][column], echelon[j][column]
            if not b:
                continue
            g, s, t = extended_gcd(a, b)
            x, y = echelon[r], echelon[j]
            u, v = transform[r], transform[j]
            echelon[r] = [s * xx + t * yy for xx, yy in zip(x, y)]
            echelon[j] = [(-b // g) * xx + (a // g) * yy for xx, yy in zip(x, y)]
            transform[r] = [s * uu + t * vv for uu, vv in zip(u, v)]
            transform[j] = [(-b // g) * uu + (a // g) * vv for uu, vv in zip(u, v)]
        if echelon[r][column] < 0:
            echelon[r] = [-x for x in echelon[r]]
            transform[r] = [-x for x in transform[r]]
        for j in range(r):
            quotient = echelon[j][column] // echelon[r][column]
            echelon[j] = [x - quotient * y for x, y in zip(echelon[j], echelon[r])]
            transform[j] = [x - quotient * y for x, y in zip(transform[j], transform[r])]
        pivots.append(column)
        if len(pivots) == m:
            break
    assert all(not any(row) for row in echelon[len(pivots):])
    return echelon[:len(pivots)], transform[:len(pivots)], pivots


def assess_branch(source_id, branch_index, group, ordinary):
    allowed = group["allowed_deletion_index"]
    rows = [ordinary["deck"][index] for index in allowed]
    target_q = [Fraction(value) for value in ordinary["target"]]
    basis, transform, pivots = integer_row_echelon(rows)
    rank = len(pivots)
    archived = {index: Fraction(value) for index, value in group["configuration"]["witness"]}
    witness = [archived.get(index, Fraction(0)) for index in allowed]
    assert all(index in allowed for index in archived)
    assert all(value >= 0 for value in witness) and sum(witness) == 59
    assert [sum(w * row[j] for w, row in zip(witness, rows))
            for j in range(len(target_q))] == target_q
    result = {
        "source_id": source_id, "joint_class_index": branch_index,
        "compatible_class_index_by_factor": group["compatible_class_index_by_factor"],
        "allowed_deletion_index": allowed, "allowed_column_count": len(allowed),
        "coefficient_count": len(target_q), "rational_rank": rank,
        "rational_solution_dimension": len(rows) - rank,
        "unique_rational_solution": len(rows) == rank,
        "archived_rational_witness_fractional": any(value.denominator != 1 for value in witness),
        "archived_witness_coefficient": [str(value) for value in witness],
        "target": [str(value) for value in target_q],
        "integer_lattice_member": False, "complete": True,
    }
    nonintegral = [i for i, value in enumerate(target_q) if value.denominator != 1]
    if nonintegral:
        coordinate = nonintegral[0]
        result.update(status="outside integer lattice", certificate={
            "kind": "nonintegral target coordinate", "coordinate": coordinate,
            "target_value": str(target_q[coordinate]),
        })
        return result
    target = ints(target_q)
    remainder = [Fraction(value) for value in target]
    coefficient_basis, dual = [], []
    for i, pivot in enumerate(pivots):
        coefficient = remainder[pivot] / basis[i][pivot]
        coefficient_basis.append(coefficient)
        remainder = [x - coefficient * y for x, y in zip(remainder, basis[i])]
        functional = [Fraction(int(j == pivot), basis[i][pivot]) for j in range(len(target))]
        for k in range(i):
            multiplier = Fraction(basis[k][pivot], basis[i][pivot])
            functional = [x - multiplier * y for x, y in zip(functional, dual[k])]
        dual.append(functional)
    assert not any(remainder)
    result.update(integer_row_pivot_column=pivots,
                  integer_row_basis_coefficient=[str(value) for value in coefficient_basis])
    failing = next((i for i, value in enumerate(coefficient_basis) if value.denominator != 1), None)
    if failing is not None:
        modulus = lcm(*(value.denominator for value in dual[failing]))
        functional = [int(value * modulus) for value in dual[failing]]
        residues = [sum(x * y for x, y in zip(row, functional)) % modulus for row in rows]
        residue = sum(x * y for x, y in zip(target, functional)) % modulus
        assert modulus > 1 and all(value == 0 for value in residues) and residue != 0
        result.update(status="outside integer lattice", certificate={
            "kind": "modular functional", "modulus": int(modulus),
            "functional": ints(functional), "all_allowed_column_residues": residues,
            "target_residue": residue,
        })
    else:
        coefficient = [sum(int(x) * row[j] for x, row in zip(coefficient_basis, transform))
                       for j in range(len(rows))]
        assert [sum(x * row[j] for x, row in zip(coefficient, rows))
                for j in range(len(target))] == target
        result.update(status="integer lattice member", integer_lattice_member=True,
                      certificate={"kind": "integer combination of original columns",
                                   "coefficient": ints(coefficient)})
        if result["unique_rational_solution"]:
            assert coefficient == witness
    return result


def main():
    work = Path(__file__).resolve().parent
    expected = {
        "spectral_resultant_squareclass_screen.json": "f4038c6669839be0f928b5cf509ec0cb2cd5eec6ff595d1ffa0f6825488f1219",
        "spectral_resultant_squareclass_screen_audit.json": "6ad0ee29fe8053ea5b9c2065ed186eb18dd3262bd306115944217889cde820be",
        "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    }
    raw = {name: (work / name).read_bytes() for name in expected}
    assert all(digest(raw[name]) == value for name, value in expected.items())
    source = json.loads(raw["spectral_general_enum.json"])
    screen = json.loads(raw["spectral_resultant_squareclass_screen.json"])
    upstream = json.loads(raw["spectral_resultant_squareclass_screen_audit.json"])
    assert screen["assessment_complete"] and screen["completed_count"] == screen["selected_count"] == 258
    assert upstream["audit_complete"] and upstream["audited_assessment_complete"]
    assert upstream["artifact_sha256"]["spectral_resultant_squareclass_screen.json"] == expected["spectral_resultant_squareclass_screen.json"]
    assert source["complete"] and source["polynomial_count"] == 1718
    assert screen["input_sha256"]["spectral_general_enum.json"] == expected["spectral_general_enum.json"]
    assert screen["retained_source_id"] == upstream["retained_source_id"]
    selected = screen["retained_source_id"]
    assert len(selected) == 22 and screen["rationally_feasible_joint_class_count"] == 24
    metadata = {row["source_id"]: row for row in screen["candidate"]}
    audited = {row["source_id"]: row for row in upstream["candidate"]}
    loaded = []
    input_parent = {}
    input_ordinary = {}
    for source_id in selected:
        meta, old_audit = metadata[source_id], audited[source_id]
        assert meta["complete"] and old_audit["complete"] and not meta["excluded"] and not old_audit["excluded"]
        assert old_audit["factor_certificate_coverage_complete"] and old_audit["joint_certificate_coverage_complete"]
        parent_name = meta["record_file"]
        parent_raw = (work / parent_name).read_bytes()
        parent_hash = digest(parent_raw)
        assert parent_hash == meta["record_sha256"] == old_audit["record_sha256"] == upstream["checkpoint_sha256"][parent_name]
        parent = json.loads(parent_raw)
        assert parent["complete"] and parent["source_id"] == source_id and parent["input_sha256"] == screen["input_sha256"]
        candidate = parent["candidate"]
        assert candidate["complete"] and candidate["source_id"] == source_id and not candidate["excluded"]
        ordinary_name = candidate["ordinary_record_file"]
        ordinary_raw = (work / ordinary_name).read_bytes()
        ordinary_hash = digest(ordinary_raw)
        assert ordinary_hash == candidate["ordinary_record_sha256"] == meta["ordinary_record_sha256"] == old_audit["ordinary_record_sha256"] == upstream["ordinary_record_sha256"][ordinary_name]
        ordinary = json.loads(ordinary_raw)
        assert ordinary["complete"] and ordinary["configuration"]["status"] == "rationally feasible"
        assert ordinary["F_coefficient"] == source["polynomial"][source_id - 1]["coefficient"]
        key = digest(json.dumps(ordinary["F_coefficient"], separators=(",", ":")).encode())
        assert ordinary["spectrum_key"] == key
        feasible = [i for i, group in enumerate(candidate["joint_class"])
                    if group["configuration"]["status"] == "rationally feasible"]
        assert feasible == candidate["rationally_feasible_joint_class_index"]
        assert feasible == [group["joint_class_index"] for group in old_audit["verified_joint_class"]
                            if group["status"] == "rationally feasible"]
        assert len(candidate["joint_class"]) == old_audit["joint_class_count"]
        input_parent[parent_name] = parent_hash
        input_ordinary[ordinary_name] = ordinary_hash
        loaded.append((source_id, candidate, ordinary))
    branch_count = sum(len(candidate["rationally_feasible_joint_class_index"]) for _, candidate, _ in loaded)
    union_count = sum(len(set().union(*(set(candidate["joint_class"][i]["allowed_deletion_index"])
                                       for i in candidate["rationally_feasible_joint_class_index"])))
                      for _, candidate, _ in loaded)
    occurrence_count = sum(len(candidate["joint_class"][i]["allowed_deletion_index"])
                           for _, candidate, _ in loaded
                           for i in candidate["rationally_feasible_joint_class_index"])
    assert branch_count == 24 and union_count == 329
    records = []
    interrupted = None
    try:
        for source_id, candidate, ordinary in loaded:
            for branch_index in candidate["rationally_feasible_joint_class_index"]:
                records.append(assess_branch(source_id, branch_index,
                                             candidate["joint_class"][branch_index], ordinary))
    except BudgetExpired:
        interrupted = [source_id, branch_index]
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    seen = {(row["source_id"], row["joint_class_index"]): row for row in records}
    parents = []
    for source_id, candidate, _ in loaded:
        expected_branch = candidate["rationally_feasible_joint_class_index"]
        complete = all((source_id, i) in seen for i in expected_branch)
        member = [i for i in expected_branch if (source_id, i) in seen
                  and seen[(source_id, i)]["integer_lattice_member"]]
        parents.append({
            "source_id": source_id, "upstream_all_branch_coverage_audited": True,
            "upstream_joint_class_count": len(candidate["joint_class"]),
            "selected_rational_branch_index": expected_branch,
            "integer_lattice_profile_complete": complete,
            "integer_lattice_member_branch_index": member,
            "potential_parent_exclusion": complete and not member,
        })
    result = {
        "scope": "Integer column-lattice membership only on the 24 rationally feasible joint norm-square-class branches of the 22 retained parents in the frozen 258-parent screen",
        "profile_only": True, "input_sha256": expected,
        "input_parent_sha256": input_parent, "input_ordinary_sha256": input_ordinary,
        "upstream_independent_audit_passed": True,
        "selected_source_id": selected, "selected_parent_count": 22, "selected_branch_count": branch_count,
        "selected_allowed_column_union_count": union_count,
        "selected_allowed_column_occurrence_count": occurrence_count,
        "completed_branch_count": len(records), "profile_complete": len(records) == branch_count,
        "interrupted_branch": interrupted,
        "integer_lattice_member_branch_count": sum(row["integer_lattice_member"] for row in records),
        "outside_integer_lattice_branch_count": sum(not row["integer_lattice_member"] for row in records),
        "unique_rational_solution_branch_count": sum(row["unique_rational_solution"] for row in records),
        "archived_fractional_witness_branch_count": sum(row["archived_rational_witness_fractional"] for row in records),
        "potential_parent_exclusion_source_id": [row["source_id"] for row in parents if row["potential_parent_exclusion"]],
        "remaining_parent_source_id": [row["source_id"] for row in parents
                                       if row["integer_lattice_profile_complete"] and not row["potential_parent_exclusion"]],
        "parent": parents, "branch": records,
        "elapsed_cpu_seconds_including_stdlib_import": time.process_time() - STARTED_CPU,
        "initial_budget_cpu_seconds": 10, "additional_authorized_cpu_seconds": 5,
        "active_profile_cpu_limit_seconds": 5,
        "failed_first_invocation_cpu_exact": None,
        "failed_first_invocation_cpu_upper_bound": None,
        "failed_first_invocation_protected_computation_limit_seconds": 7,
        "failed_first_invocation_reason": "JSON serialization of Sage Integer after mathematics; no result certificate persisted",
        "failed_second_invocation_cpu_exact": None,
        "failed_second_invocation_reason": "Sage import exceeded an overly short 2-second precomputation allowance; assertion failed before any branch calculation, without a timer bounding that import",
        "failed_invocation_cumulative_cpu_upper_bound": None,
        "algorithm": "Pure Python unimodular integer row elimination with original-column tracking; directly checked integer-combination or modular-functional certificates",
        "linear_programs_run": False, "integer_linear_programs_run": False,
        "count_configurations_enumerated": False,
        "limitation": "Signed integer membership is weaker than nonnegative integer counts. A fractional archived LP witness alone excludes nothing. Parent exclusion is eligible only after all its upstream alternatives and all selected rational branches have verified coverage; this profile does not modify any global exclusion ledger or establish a Seidel matrix.",
    }
    serialized = json.dumps(result, indent=2) + "\n"
    output = Path(__file__).with_suffix(".json")
    assert not output.exists() or output.stat().st_size == 0
    with output.open("w") as stream:
        stream.write(serialized)
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("input_parent_sha256", "input_ordinary_sha256", "parent", "branch")}, indent=2))


if __name__ == "__main__":
    signal.signal(signal.SIGPROF, expire)
    remaining = 5 - (time.process_time() - STARTED_CPU)
    assert remaining > 0
    signal.setitimer(signal.ITIMER_PROF, remaining)
    try:
        main()
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
