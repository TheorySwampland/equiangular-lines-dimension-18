"""Independent B20 audit, bounded by the whole Python process CPU time."""

import time
from collections import Counter
from fractions import Fraction as F
import hashlib
import json
from math import gcd, lcm
from pathlib import Path
import signal


ROOT = Path(__file__).resolve().parent
RESULT_NAME = "spectral_resultant_extension_support.json"
EXTENSION_NAME = "spectral_resultant_squareclass_extension.json"
EXTENSION_AUDIT_NAME = "spectral_resultant_squareclass_extension_audit.json"
SUPPORT_NAME = "spectral_projection_support.json"
SUPPORT_AUDIT_NAME = "spectral_projection_support_audit.json"
FIXED = {
    RESULT_NAME: "a3e1cf3d613dd63d328fd4d903ab7d68b36edaf3df898b9a158e27c4ecb078d3",
    EXTENSION_NAME: "0d7ca710ef8cc5150489b155c85795807e829ca8fb3f88c5d75355635122d1b2",
    EXTENSION_AUDIT_NAME: "064bbd387e682681aff9e00beff25394d61fc970b35eb1bc4ec73bed475f1ec7",
    SUPPORT_NAME: "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
    SUPPORT_AUDIT_NAME: "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
}


def dot(left, right):
    assert len(left) == len(right)
    return sum(x * y for x, y in zip(left, right))


def indexed(rows, key):
    result = {row[key]: row for row in rows}
    assert len(result) == len(rows)
    return result


def integer_rank(rows):
    """Rational rank using integer row operations and gcd normalization."""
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


def audit_inherited(candidate, certificate, cached, extension_audit, old, old_audit):
    inherited = candidate["inherited_branch"]
    checked = indexed(certificate["inherited_branch"], "inherited_branch_index")
    assert set(checked) == set(range(len(inherited)))
    assert len(inherited) == certificate["inherited_branch_count"]
    support_indices = []
    for index, branch in enumerate(inherited):
        proof = checked[index]
        assert proof["complete"]
        support_index = branch["support_case_index"]
        assert type(support_index) is int and 0 < support_index < len(cached["case"])
        original = cached["case"][support_index]
        assert not original["excluded"]
        for key in ("family", "source_file", "joint_class_index", "allowed_deletion_index"):
            assert branch[key] == original[key]
        for key in ("support_case_index", "family", "source_file", "source_sha256", "joint_class_index"):
            assert branch[key] == proof[key]
        source_file, source_digest = branch["source_file"], branch["source_sha256"]
        assert source_digest == old["input_sha256"][source_file]
        assert source_digest == old_audit["verified_input_sha256"][source_file]
        assert source_digest == extension_audit["verified_consumed_inherited_input_sha256"][source_file]
        assert branch["ordinary_allowed_columns_checked_equal"]
        assert proof["original_allowed_column_count"] == len(branch["allowed_deletion_index"])
        assert (branch["ordinary_record_file"], branch["ordinary_record_sha256"]) == (
            candidate["ordinary_record_file"], candidate["ordinary_record_sha256"])
        support_indices.append(support_index)
    expected = [j for j, case in enumerate(cached["case"]) if j and not case["excluded"]]
    assert support_indices == expected
    return inherited


def audit_parent(record, summary, certificate, cached, support_certificate, get, extension_audit, old, old_audit):
    sid = record["source_id"]
    assert sid == summary["source_id"] == certificate["source_id"] == cached["source_id"] == support_certificate["source_id"]
    assert record["complete"] and summary["complete"] and cached["complete"]
    assert not summary["excluded"] and not certificate["excluded"] and not cached["parent_excluded"]
    assert support_certificate["audit"] == "pass" and not support_certificate["parent_excluded"]
    path, digest = summary["record_file"], summary["record_sha256"]
    assert (path, digest) == (record["extension_record_file"], record["extension_record_sha256"])
    assert (path, digest) == (certificate["record_file"], certificate["record_sha256"])
    assert extension_audit["checkpoint_sha256"][path] == digest
    wrapper = get(path, digest)
    candidate = wrapper["candidate"]
    assert wrapper["complete"] and candidate["complete"] and not candidate["excluded"]
    assert sid == wrapper["source_id"] == candidate["source_id"]
    for key in (SUPPORT_NAME, SUPPORT_AUDIT_NAME):
        assert wrapper["input_sha256"][key] == FIXED[key]
    path, digest = summary["ordinary_record_file"], summary["ordinary_record_sha256"]
    for row in (record, candidate, certificate, cached):
        assert (path, digest) == (row["ordinary_record_file"], row["ordinary_record_sha256"])
    assert extension_audit["ordinary_record_sha256"][path] == digest
    assert old_audit["verified_input_sha256"][path] == digest
    ordinary = get(path, digest)
    assert ordinary["complete"] and ordinary["configuration"]["status"] == "rationally feasible"
    assert ordinary["F_coefficient"] == record["F_coefficient_descending"]
    deck, target = ordinary["deck"], ordinary["target"]
    assert len(deck) == ordinary["deck_size"] == record["ordinary_deletion_deck_size"]
    assert len(deck) == summary["deletion_deck_size"] == candidate["deletion_deck_size"] == cached["deletion_deck_size"]
    assert len(deck) == support_certificate["ordinary_deletion_type_count"] == certificate["deletion_deck_size"]
    assert len(target) == certificate["distinct_eigenvalue_count"]
    assert all(len(row) == len(target) and row[0] == 1 for row in deck) and target[0] == 59
    factors = record["projection_factor"]
    assert factors == cached["factor"] and len(factors) == support_certificate["factor_count"]
    assert sum(factor["rank"] for factor in factors) == 18
    allowed_size = [support_sizes(factor) for factor in factors]
    inherited = audit_inherited(candidate, certificate, cached, extension_audit, old, old_audit)
    joint = candidate["joint_class"]
    checked = indexed(certificate["verified_joint_class"], "joint_class_index")
    assert set(checked) == set(range(len(joint)))
    assert len(joint) == candidate.get("joint_class_count", len(joint)) == summary["joint_class_count"] == certificate["joint_class_count"]
    for index, row in enumerate(joint):
        assert row["configuration"]["status"] == checked[index]["status"]
        assert row["inherited_branch_index"] == checked[index]["inherited_branch_index"]
        assert checked[index]["status"] in ("rationally feasible", "infeasible")
    expected = sorted(index for index, row in checked.items() if row["status"] == "rationally feasible")
    assert expected and expected == candidate["rationally_feasible_joint_class_index"]
    assert len(expected) == summary["rationally_feasible_joint_class_count"] == certificate["rationally_feasible_joint_class_count"]
    actual = indexed(record["branch"], "joint_class_index")
    assert set(actual) == set(expected)
    output, tests = [], Counter()
    fractional_witness_count = 0
    for index in expected:
        branch, original = actual[index], joint[index]
        inherited_index = original["inherited_branch_index"]
        parent_branch = inherited[inherited_index]
        assert branch["inherited_branch_index"] == inherited_index
        assert branch["support_case_index"] == parent_branch["support_case_index"]
        assert branch["inherited_projection_branch"] == {
            key: parent_branch[key] for key in ("family", "source_file", "source_sha256", "joint_class_index")}
        assert branch["compatible_class_index_by_factor"] == original["compatible_class_index_by_factor"]
        indices = branch["allowed_deletion_index"]
        assert indices == original["allowed_deletion_index"]
        assert indices and len(indices) == len(set(indices)) and all(type(j) is int and 0 <= j < len(deck) for j in indices)
        assert set(indices) <= set(parent_branch["allowed_deletion_index"])
        rows = [deck[j] for j in indices]
        witness = original["configuration"]["witness"]
        assert len(witness) == len({j for j, value in witness})
        assert all(j in indices and F(value) > 0 for j, value in witness)
        assert [sum(F(value) * deck[j][coordinate] for j, value in witness) for coordinate in range(len(target))] == target
        fractional = any(F(value).denominator > 1 for j, value in witness)
        assert fractional == checked[index]["fractional_witness"]
        fractional_witness_count += fractional
        assert checked[index]["verified_coefficient_count"] == len(target)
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
        output.append({"joint_class_index": index, "inherited_branch_index": inherited_index,
                       "support_case_index": branch["support_case_index"], "allowed_deletion_index": indices,
                       "factor_test_count": len(factors), "excluded": branch["excluded"], "audit": "pass"})
    original_union = sorted({j for index in expected for j in actual[index]["allowed_deletion_index"]})
    assert original_union == record["inherited_allowed_union_deletion_index"] == candidate["deletion_index_after_feasible_joint_class_union"]
    assert len(original_union) == summary["deletion_type_count_after_feasible_joint_class_union"] == certificate["deletion_type_count_after_feasible_joint_class_union"]
    retained = [index for index in expected if not actual[index]["excluded"]]
    union = sorted({j for index in retained for j in actual[index]["allowed_deletion_index"]})
    assert record["retained_joint_class_index"] == retained and record["retained_union_deletion_index"] == union
    assert record["excluded"] == (not retained)
    assert fractional_witness_count == certificate["fractional_rational_witness_count"]
    return {"source_id": sid, "audit": "pass", "branch": output, "excluded": record["excluded"],
            "inherited_allowed_union_deletion_index": original_union,
            "retained_union_deletion_index": union, "rowspace_test_count": dict(tests),
            "factor_count": len(factors), "fractional_rational_witness_count": fractional_witness_count,
            "F_and_all_deletion_columns_bound_to_frozen_ordinary_record": True}


def timeout(signum, frame):
    raise TimeoutError("Two CPU-second process allowance expired")


def main():
    output = {"audit_complete": False, "candidate": [], "budget_cpu_seconds_including_import": 2,
              "imports_producer_prior_auditor_sage_or_lp_solver": False,
              "method": "Exact new column evaluations and support constraints; independent integer ranks for failed rowspace searches; full original joint-class indices and inherited source identities",
              "dependency": "All old factor identities and projector functionals use the pinned universal support audit; extension branch coverage, old Farkas exclusions and omitted zero-target classes use the pinned complete extension audit"}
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

        result, extension, certificate, old, old_audit = [get(name) for name in (
            RESULT_NAME, EXTENSION_NAME, EXTENSION_AUDIT_NAME, SUPPORT_NAME, SUPPORT_AUDIT_NAME)]
        assert result["assessment_complete"] and extension["assessment_complete"] and extension["fragment_complete"]
        assert certificate["audit_complete"] and certificate["audited_assessment_complete"]
        assert certificate["artifact_sha256"][EXTENSION_NAME] == FIXED[EXTENSION_NAME]
        assert old["complete"] and old_audit["audit_complete"] and old_audit["source_sha256"] == FIXED[SUPPORT_NAME]
        for name in (SUPPORT_NAME, SUPPORT_AUDIT_NAME):
            assert certificate["input_sha256"][name] == FIXED[name]
        summaries = indexed(extension["candidate"], "source_id")
        certificates = indexed(certificate["candidate"], "source_id")
        assert set(summaries) == set(certificates) == set(extension["selected_source_id"]) == set(certificate["selected_source_id"])
        assert len(summaries) == extension["completed_count"] == certificate["completed_count"] == 246
        assert extension["pending_source_id"] == certificate["pending_source_id"] == []
        for sid, row in certificates.items():
            assert all(row[key] for key in ("complete", "inherited_branch_coverage_complete",
                                           "factor_certificate_coverage_complete", "joint_certificate_coverage_complete"))
            assert summaries[sid]["complete"] and summaries[sid]["excluded"] == row["excluded"]
            for key in ("record_file", "record_sha256", "ordinary_record_file", "ordinary_record_sha256"):
                assert summaries[sid][key] == row[key]
        selected = certificate["retained_source_id"]
        assert selected == extension["retained_source_id"] == result["selected_source_id"]
        assert len(set(selected)) == len(selected) == 50
        assert selected == sorted(sid for sid, row in certificates.items() if not row["excluded"])
        assert certificate["excluded_source_id"] == extension["excluded_source_id"] == result["inherited_extension_excluded_source_id"]
        assert len(certificate["excluded_source_id"]) == 196
        assert result["completed_source_id"] == selected and result["pending_source_id"] == [] and result["active_source_id"] is None
        cached = indexed(old["candidate"], "source_id")
        checked_support = indexed(old_audit["candidate"], "source_id")
        reported = indexed(result["candidate"], "source_id")
        assert set(reported) == set(selected)
        for sid in selected:
            output["candidate"].append(audit_parent(reported[sid], summaries[sid], certificates[sid], cached[sid],
                                                     checked_support[sid], get, certificate, old, old_audit))
        branches = [row for parent in output["candidate"] for row in parent["branch"]]
        excluded = [parent["source_id"] for parent in output["candidate"] if parent["excluded"]]
        retained = [parent["source_id"] for parent in output["candidate"] if not parent["excluded"]]
        assert len(branches) == result["completed_branch_count"] == certificate["rationally_feasible_joint_class_count"] == 63
        assert sum(len(row["inherited_allowed_union_deletion_index"]) for row in output["candidate"]) == 1070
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
                       "factor_count": sum(parent["factor_count"] for parent in output["candidate"]),
                       "rowspace_test_count": dict(counts), "excluded_source_id": excluded,
                       "retained_source_id": retained, "retained_branch_count": result["retained_branch_count"],
                       "retained_union_type_count": result["retained_union_type_count"],
                       "all_original_joint_class_indices_and_full_allowed_lists_verified": True,
                       "all_inherited_rational_witnesses_reverified": True,
                       "fractional_rational_witness_count": sum(parent["fractional_rational_witness_count"] for parent in output["candidate"]),
                       "all_frozen_inputs_unchanged_after_audit": True})
    except Exception as error:
        output["failure"] = type(error).__name__ + ": " + str(error)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    output["source_sha256"] = FIXED[RESULT_NAME]
    output["audit_source_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    output["verified_input_sha256"] = digests
    output["elapsed_process_cpu_seconds_including_startup_and_import"] = time.process_time()
    destination = ROOT / "spectral_resultant_extension_support_audit.json"
    assert not destination.exists(), "Frozen audit output already exists"
    destination.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items() if key not in ("candidate", "verified_input_sha256")}))


if __name__ == "__main__":
    main()
