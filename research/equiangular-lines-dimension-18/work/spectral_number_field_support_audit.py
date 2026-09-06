"""Independent exact audit of the 20 frozen number-field support branches."""

import time
from collections import Counter
from fractions import Fraction as F
import hashlib
import json
from math import gcd, lcm
from pathlib import Path
import signal


ROOT = Path(__file__).resolve().parent
RESULT_NAME = "spectral_number_field_support.json"
FIXED = {
    RESULT_NAME: "9693b701727b034f61922976763d29bb57a979ef5d57b53e3dd9f247b75c91da",
    "spectral_number_field_squareclass_screen.json": "d48d591fb9504d5559689b48e733624f40d2d3be566bd6a2c1f45d2f2cdb2ce3",
    "spectral_number_field_squareclass_screen_audit.json": "6a75309beffd73b095daadc218515843e01a31f635f44cfccc838acc9220a311",
    "spectral_projection_support.json": "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
    "spectral_projection_support_audit.json": "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
}


def dot(left, right):
    assert len(left) == len(right)
    return sum(x * y for x, y in zip(left, right))


def indexed(rows, key):
    result = {row[key]: row for row in rows}
    assert len(result) == len(rows)
    return result


def integer_rank(rows):
    """Rational rank by integer elimination and primitive-row normalization."""
    basis = {}
    for original in reversed(rows):
        row = list(original)
        assert all(type(value) is int for value in row)
        for pivot in sorted(basis):
            if row[pivot]:
                other = basis[pivot]
                a, b = other[pivot], row[pivot]
                row = [a * x - b * y for x, y in zip(row, other)]
                divisor = gcd(*row)
                if divisor:
                    row = [value // divisor for value in row]
        pivot = next((j for j, value in enumerate(row) if value), None)
        if pivot is not None:
            divisor = gcd(*row)
            basis[pivot] = [value // divisor for value in row]
    return len(basis)


def support_sizes(factor):
    coefficient = factor["factor_x_descending"]
    degree, multiplicity = len(coefficient) - 1, factor["multiplicity"]
    assert coefficient[0] == 1 and degree == factor["degree"]
    p1 = -coefficient[1]
    p2 = coefficient[1] ** 2 - (2 * coefficient[2] if degree > 1 else 0)
    assert p1 == factor["root_first_power_sum"] and p2 == factor["root_second_power_sum"]
    rank = degree * multiplicity
    assert rank == factor["rank"] <= 18 and multiplicity > 0
    allowed = []
    for size in range(60):
        zeros = max(0, size - 18)
        count = size - rank - zeros
        first = 5 * zeros - multiplicity * p1
        second = size * (size - 1) - 25 * zeros - multiplicity * p2
        shifted_first = first + 5 * count
        shifted_second = second + 10 * first + 25 * count
        possible = count == 0 and shifted_first == shifted_second == 0
        if count > 0:
            possible = (shifted_first >= 0 and shifted_first ** 2 <= count * shifted_second
                        and shifted_second <= shifted_first ** 2)
        if size > rank and possible:
            allowed.append(size)
    assert allowed == factor["psd_moment_allowed_support"]
    return set(allowed)


def retained_branches(source, certificate):
    """Read the prior certificate first; bind every child to its source entry."""
    assert source["complete"] and certificate["audit_complete"]
    assert not source["excluded"] and not certificate["excluded"]
    raw = indexed(source["branch"], "old_joint_class_index")
    checked = indexed(certificate["branch"], "old_joint_class_index")
    assert set(raw) == set(checked)
    result = {}
    for old_index, branch in checked.items():
        assert branch["complete_class_coverage_verified"]
        original = indexed(raw[old_index]["subbranch"], "number_field_class_index")
        certified = indexed(branch["subbranch"], "number_field_class_index")
        assert set(original) == set(certified)
        for class_index, child in certified.items():
            item = original[class_index]
            assert item["allowed_deletion_index"] == child["allowed_deletion_index"]
            assert item["configuration"]["status"] == child["status"]
            if child["status"] == "rationally feasible":
                result[old_index, class_index] = item
            else:
                assert child["status"] == "infeasible"
    union = sorted({j for item in result.values() for j in item["allowed_deletion_index"]})
    assert result and union == source["retained_union_deletion_index"] == certificate["retained_union_deletion_index"]
    return result


def audit_parent(record, parent, field_certificate, cached, support_certificate, get, source_audit, old_audit):
    sid = record["source_id"]
    assert sid == parent["source_id"] == field_certificate["source_id"] == cached["source_id"] == support_certificate["source_id"]
    assert record["complete"] and cached["complete"] and support_certificate["audit"] == "pass"
    assert not cached["parent_excluded"] and not support_certificate["parent_excluded"]
    path, digest = parent["ordinary_record_file"], parent["ordinary_record_sha256"]
    assert (path, digest) == (record["ordinary_record_file"], record["ordinary_record_sha256"])
    assert (path, digest) == (cached["ordinary_record_file"], cached["ordinary_record_sha256"])
    assert source_audit["verified_input_sha256"][path] == old_audit["verified_input_sha256"][path] == digest
    ordinary = get(path, digest)
    assert ordinary["complete"] and ordinary["configuration"]["status"] == "rationally feasible"
    assert ordinary["F_coefficient"] == record["F_coefficient_descending"]
    deck, target = ordinary["deck"], ordinary["target"]
    assert target == list(map(F, field_certificate["rebuilt_full_target_descending"]))
    assert len(deck) == ordinary["deck_size"] == record["ordinary_deletion_deck_size"] == cached["deletion_deck_size"]
    assert len(deck) == support_certificate["ordinary_deletion_type_count"]
    assert all(len(row) == len(target) and row[0] == 1 for row in deck) and target[0] == 59
    factors = record["projection_factor"]
    assert factors == cached["factor"] and len(factors) == support_certificate["factor_count"]
    assert sum(factor["rank"] for factor in factors) == 18
    allowed_size = [support_sizes(factor) for factor in factors]
    expected = retained_branches(parent, field_certificate)
    actual = {(row["old_joint_class_index"], row["number_field_class_index"]): row for row in record["branch"]}
    assert len(actual) == len(record["branch"]) and set(actual) == set(expected)
    output, tests = [], Counter()
    for key in sorted(expected):
        branch, old_child = actual[key], expected[key]
        indices = branch["allowed_deletion_index"]
        assert indices == old_child["allowed_deletion_index"]
        assert indices and len(indices) == len(set(indices)) and all(type(j) is int and 0 <= j < len(deck) for j in indices)
        rows = [deck[j] for j in indices]
        witness = old_child["configuration"]["witness"]
        assert len(witness) == len({j for j, value in witness})
        assert all(j in indices and F(value) > 0 for j, value in witness)
        assert [sum(F(value) * deck[j][coordinate] for j, value in witness) for coordinate in range(len(target))] == target
        assert len(branch["factor_support"]) == len(factors)
        failures = []
        for position, (factor, info) in enumerate(zip(factors, branch["factor_support"])):
            assert info["factor_index"] == position
            denominator = factor["projection_diagonal_denominator"]
            functional = factor["projection_diagonal_functional"]
            assert type(denominator) is int and denominator > 0
            assert all(type(value) is int for value in functional)
            values = [dot(functional, row) for row in rows]
            assert values == info["diagonal_numerator_in_allowed_index_order"]
            assert all(0 <= value <= denominator for value in values)
            mass = denominator * factor["rank"]
            assert dot(functional, target) == mass
            positive = [value for value in values if value > 0]
            if not positive:
                interval = [1, 0]
            elif len(positive) == len(values):
                interval = [59, 59]
            else:
                interval = [-(-mass // max(positive)), min(59, mass // min(positive))]
            assert interval == info["trace_support_interval"]
            feasible = [size for size in range(60) if size in allowed_size[position] and interval[0] <= size <= interval[1]]
            assert feasible == info["moment_and_trace_allowed_support"]
            state = info["support_count_rowspace_test"]
            eligible = bool(feasible) and 0 < len(positive) < len(values)
            if not eligible:
                assert state == "not attempted"
            elif state == "not in row space":
                augmented = [row + [int(value > 0)] for row, value in zip(rows, values)]
                assert integer_rank(augmented) == integer_rank(rows) + 1
            else:
                assert state == "exactly forced"
                dual = list(map(F, info["support_count_linear_functional"]))
                scale = lcm(*(value.denominator for value in dual))
                integer = [int(scale * value) for value in dual]
                assert all(dot(integer, row) == scale * (value > 0) for row, value in zip(rows, values))
                forced = F(dot(integer, target), scale)
                assert forced == F(info["forced_support_count"])
                feasible = [size for size in feasible if size == forced]
            tests[state] += 1
            assert feasible == info["remaining_integer_support"]
            assert info["excluded"] == (not feasible)
            failures.append(not feasible)
        assert branch["excluded"] == any(failures)
        output.append({"old_joint_class_index": key[0], "number_field_class_index": key[1],
                       "allowed_deletion_index": indices, "factor_test_count": len(factors),
                       "excluded": branch["excluded"], "audit": "pass"})
    retained = [[row["old_joint_class_index"], row["number_field_class_index"]] for row in record["branch"] if not row["excluded"]]
    union = sorted({j for row in record["branch"] if not row["excluded"] for j in row["allowed_deletion_index"]})
    assert record["retained_branch"] == retained and record["retained_union_deletion_index"] == union
    assert record["excluded"] == (not retained)
    return {"source_id": sid, "audit": "pass", "branch": output, "excluded": record["excluded"],
            "retained_union_deletion_index": union, "rowspace_test_count": dict(tests),
            "F_and_all_deletion_columns_bound_to_frozen_ordinary_record": True}


def timeout(signum, frame):
    raise TimeoutError("Two CPU-second process allowance expired")


def main():
    # process_time includes interpreter startup and every standard-library import.
    output = {"audit_complete": False, "candidate": [], "budget_cpu_seconds_including_import": 2,
              "imports_producer_prior_auditor_sage_or_lp_solver": False,
              "method": "Frozen branch and projector certificates; exact new column evaluations and support constraints; independent integer ranks for failed rowspace searches",
              "dependency": "Full factor identities and projector functionals are inherited from the pinned 577-parent support audit; number-field partitions and old Farkas removals from the pinned field audit"}
    digests = {}
    signal.signal(signal.SIGPROF, timeout)
    try:
        remaining = 1.95 - time.process_time()
        if remaining <= 0:
            raise TimeoutError("Imports exhausted the CPU allowance")
        signal.setitimer(signal.ITIMER_PROF, remaining)

        def get(name, expected=None):
            expected = expected or FIXED[name]
            data = (ROOT / name).read_bytes()
            assert hashlib.sha256(data).hexdigest() == expected, name
            digests[name] = expected
            return json.loads(data)

        result = get(RESULT_NAME)
        field = get("spectral_number_field_squareclass_screen.json")
        field_audit = get("spectral_number_field_squareclass_screen_audit.json")
        old = get("spectral_projection_support.json")
        old_audit = get("spectral_projection_support_audit.json")
        assert result["assessment_complete"] and field["assessment_complete"] and field_audit["audit_complete"]
        assert old["complete"] and old_audit["audit_complete"]
        assert field_audit["verified_input_sha256"]["spectral_number_field_squareclass_screen.json"] == FIXED["spectral_number_field_squareclass_screen.json"]
        assert old_audit["source_sha256"] == FIXED["spectral_projection_support.json"]
        selected = field_audit["retained_source_id"]
        assert selected == field["retained_source_id"] == result["selected_source_id"]
        assert len(set(selected)) == len(selected) == 19
        assert field_audit["excluded_source_id"] == field["excluded_source_id"] == result["inherited_number_field_excluded_source_id"] == [266, 324, 1191]
        assert result["completed_source_id"] == selected and result["pending_source_id"] == [] and result["active_source_id"] is None
        source_parent = indexed(field["candidate"], "source_id")
        checked_parent = indexed(field_audit["candidate"], "source_id")
        cached_parent = indexed(old["candidate"], "source_id")
        old_checked_parent = indexed(old_audit["candidate"], "source_id")
        reported = indexed(result["candidate"], "source_id")
        assert set(reported) == set(selected)
        assert sum(len(source_parent[sid]["retained_union_deletion_index"]) for sid in selected) == 226
        for sid in selected:
            output["candidate"].append(audit_parent(reported[sid], source_parent[sid], checked_parent[sid],
                                                     cached_parent[sid], old_checked_parent[sid], get, field_audit, old_audit))
        branches = [row for parent in output["candidate"] for row in parent["branch"]]
        excluded = [parent["source_id"] for parent in output["candidate"] if parent["excluded"]]
        retained = [parent["source_id"] for parent in output["candidate"] if not parent["excluded"]]
        assert len(branches) == result["completed_branch_count"] == field_audit["rational_witness_count"] == 20
        assert excluded == result["excluded_source_id"] and retained == result["retained_source_id"]
        assert sum(row["excluded"] for row in branches) == result["excluded_branch_count"]
        assert sum(not row["excluded"] for row in branches) == result["retained_branch_count"]
        assert sum(len(parent["retained_union_deletion_index"]) for parent in output["candidate"]) == result["retained_union_type_count"]
        assert {key: value for key, value in digests.items() if key != RESULT_NAME} == result["input_sha256"]
        for name, expected in digests.items():
            assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
        counts = Counter()
        for parent in output["candidate"]:
            counts.update(parent["rowspace_test_count"])
        output.update({"audit_complete": True, "completed_parent_count": len(selected),
                       "completed_branch_count": len(branches), "factor_test_count": sum(counts.values()),
                       "rowspace_test_count": dict(counts), "excluded_source_id": excluded,
                       "retained_source_id": retained, "retained_branch_count": result["retained_branch_count"],
                       "retained_union_type_count": result["retained_union_type_count"],
                       "all_twenty_branch_identities_and_full_allowed_lists_verified": True,
                       "all_inherited_rational_witnesses_reverified": True,
                       "all_frozen_inputs_unchanged_after_audit": True})
    except Exception as error:
        output["failure"] = type(error).__name__ + ": " + str(error)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    output["source_sha256"] = FIXED[RESULT_NAME]
    output["audit_source_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    output["verified_input_sha256"] = digests
    output["elapsed_cpu_seconds_including_import"] = time.process_time()
    destination = ROOT / "spectral_number_field_support_audit.json"
    assert not destination.exists(), "Frozen audit output already exists"
    destination.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items() if key not in ("candidate", "verified_input_sha256")}))


if __name__ == "__main__":
    main()
