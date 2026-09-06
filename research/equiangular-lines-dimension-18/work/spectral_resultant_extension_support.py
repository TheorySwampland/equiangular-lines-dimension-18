"""B20 support conditions on every surviving mixed-resultant branch."""

import time
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import signal


ROOT = Path(__file__).resolve().parent
FIXED = {
    "spectral_resultant_squareclass_extension.json": "0d7ca710ef8cc5150489b155c85795807e829ca8fb3f88c5d75355635122d1b2",
    "spectral_resultant_squareclass_extension_audit.json": "064bbd387e682681aff9e00beff25394d61fc970b35eb1bc4ec73bed475f1ec7",
    "spectral_projection_support.json": "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
    "spectral_projection_support_audit.json": "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
}
INPUT = {}


def read(name, expected=None):
    raw = (ROOT / name).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == (expected or FIXED[name]), name
    assert name not in INPUT or INPUT[name] == digest
    INPUT[name] = digest
    return json.loads(raw)


def number(x):
    x = F(x)
    return int(x) if x.denominator == 1 else str(x)


def dot(a, b):
    assert len(a) == len(b)
    return sum(x * y for x, y in zip(a, b))


def linear_functional(rows, values):
    width = len(rows[0])
    matrix = [list(map(F, row)) + [F(value)] for row, value in zip(rows, values)]
    pivot = []
    position = 0
    for column in range(width):
        available = next((j for j in range(position, len(matrix)) if matrix[j][column]), None)
        if available is None:
            continue
        matrix[position], matrix[available] = matrix[available], matrix[position]
        scale = matrix[position][column]
        matrix[position] = [entry / scale for entry in matrix[position]]
        for j in range(len(matrix)):
            if j == position or not matrix[j][column]:
                continue
            scale = matrix[j][column]
            matrix[j] = [x - scale * y for x, y in zip(matrix[j], matrix[position])]
        pivot.append(column)
        position += 1
        if position == len(matrix):
            break
    if any(not any(row[:width]) and row[-1] for row in matrix):
        return None
    result = [F(0)] * width
    for j, column in enumerate(pivot):
        result[column] = matrix[j][-1]
    assert all(dot(row, result) == value for row, value in zip(rows, values))
    return result


def moment_sizes(factor):
    d, m = factor["degree"], factor["multiplicity"]
    p1, p2 = factor["root_first_power_sum"], factor["root_second_power_sum"]
    allowed = []
    for k in range(60):
        r = min(k, 18) - d * m
        b = 5 * k - m * (p1 + 5 * d)
        c = k * (k + 24) - m * (p2 + 10 * p1 + 25 * d)
        if k <= d * m:
            continue
        if (r == 0 and b == c == 0) or (
            r > 0 and b >= 0 and b * b <= r * c and c <= b * b
        ):
            allowed.append(k)
    assert allowed == factor["psd_moment_allowed_support"]
    return allowed


def projection_branch(j, candidate, cached, old_input):
    row = candidate["joint_class"][j]
    assert row["configuration"]["status"] == "rationally feasible"
    inherited_index = row["inherited_branch_index"]
    inherited = candidate["inherited_branch"][inherited_index]
    support_index = inherited["support_case_index"]
    assert support_index > 0
    original = cached["case"][support_index]
    assert not original["excluded"]
    for key in ("family", "source_file", "joint_class_index", "allowed_deletion_index"):
        assert inherited[key] == original[key]
    assert inherited["source_sha256"] == old_input[inherited["source_file"]]
    assert inherited["ordinary_allowed_columns_checked_equal"]
    assert (inherited["ordinary_record_file"], inherited["ordinary_record_sha256"]) == (
        candidate["ordinary_record_file"], candidate["ordinary_record_sha256"]
    )
    allowed = row["allowed_deletion_index"]
    assert set(allowed) <= set(inherited["allowed_deletion_index"])
    return {
        "joint_class_index": j,
        "inherited_branch_index": inherited_index,
        "support_case_index": support_index,
        "inherited_projection_branch": {
            key: inherited[key] for key in ("family", "source_file", "source_sha256", "joint_class_index")
        },
        "compatible_class_index_by_factor": row["compatible_class_index_by_factor"],
        "allowed_deletion_index": allowed,
    }


def process(summary, wrapper, certified, cached, support_audit, old_input):
    sid = summary["source_id"]
    candidate = wrapper["candidate"]
    assert wrapper["complete"] and candidate["complete"] and summary["complete"]
    assert sid == wrapper["source_id"] == candidate["source_id"] == cached["source_id"] == support_audit["source_id"]
    assert sid == certified["source_id"] and not certified["excluded"]
    for key in ("record_file", "record_sha256", "ordinary_record_file", "ordinary_record_sha256"):
        assert summary[key] == certified[key]
    assert not summary["excluded"] and not candidate["excluded"] and not cached["parent_excluded"]
    assert cached["complete"] and support_audit["audit"] == "pass" and not support_audit["parent_excluded"]
    path, digest = summary["ordinary_record_file"], summary["ordinary_record_sha256"]
    assert (path, digest) == (candidate["ordinary_record_file"], candidate["ordinary_record_sha256"])
    assert (path, digest) == (cached["ordinary_record_file"], cached["ordinary_record_sha256"])
    ordinary = read(path, digest)
    assert ordinary["complete"] and ordinary["configuration"]["status"] == "rationally feasible"
    deck, target = ordinary["deck"], ordinary["target"]
    assert len(deck) == summary["deletion_deck_size"] == candidate["deletion_deck_size"] == cached["deletion_deck_size"]
    result = {
        "source_id": sid, "extension_record_file": summary["record_file"],
        "extension_record_sha256": summary["record_sha256"],
        "ordinary_record_file": path, "ordinary_record_sha256": digest,
        "F_coefficient_descending": ordinary["F_coefficient"],
        "ordinary_deletion_deck_size": len(deck),
        "projection_factor": cached["factor"], "branch": [], "complete": False,
    }
    moments = [moment_sizes(factor) for factor in cached["factor"]]
    selected = candidate["rationally_feasible_joint_class_index"]
    assert selected and len(selected) == len(set(selected))
    assert len(selected) == summary["rationally_feasible_joint_class_count"]
    checked = certified["verified_joint_class"]
    assert [row["joint_class_index"] for row in checked] == list(range(len(candidate["joint_class"])))
    assert selected == [row["joint_class_index"] for row in checked if row["status"] == "rationally feasible"]
    for row in checked:
        original = candidate["joint_class"][row["joint_class_index"]]
        assert row["inherited_branch_index"] == original["inherited_branch_index"]
        assert row["status"] == original["configuration"]["status"]
    for j in selected:
        branch = projection_branch(j, candidate, cached, old_input)
        indices = branch["allowed_deletion_index"]
        assert indices and len(indices) == len(set(indices)) and all(0 <= index < len(deck) for index in indices)
        rows = [deck[index] for index in indices]
        branch["factor_support"] = []
        for factor_index, factor in enumerate(cached["factor"]):
            denominator = factor["projection_diagonal_denominator"]
            functional = factor["projection_diagonal_functional"]
            mass = factor["rank"] * denominator
            assert dot(functional, target) == mass
            values = [dot(functional, h) for h in rows]
            assert all(0 <= value <= denominator for value in values)
            positive = [value for value in values if value]
            if not positive:
                interval = [1, 0]
            elif len(positive) == len(values):
                interval = [59, 59]
            else:
                interval = [(mass + max(positive) - 1) // max(positive), min(59, mass // min(positive))]
            allowed = [size for size in moments[factor_index] if interval[0] <= size <= interval[1]]
            row = {
                "factor_index": factor_index,
                "diagonal_numerator_in_allowed_index_order": values,
                "trace_support_interval": interval,
                "moment_and_trace_allowed_support": list(allowed),
                "support_count_rowspace_test": "not attempted",
            }
            if allowed and 0 < len(positive) < len(values):
                dual = linear_functional(rows, [int(value > 0) for value in values])
                if dual is None:
                    row["support_count_rowspace_test"] = "not in row space"
                else:
                    forced = dot(dual, target)
                    row["support_count_rowspace_test"] = "exactly forced"
                    row["support_count_linear_functional"] = list(map(number, dual))
                    row["forced_support_count"] = number(forced)
                    allowed = [size for size in allowed if size == forced]
            row["remaining_integer_support"] = allowed
            row["excluded"] = not allowed
            branch["factor_support"].append(row)
        branch["excluded"] = any(row["excluded"] for row in branch["factor_support"])
        result["branch"].append(branch)
    original_union = sorted({index for row in result["branch"] for index in row["allowed_deletion_index"]})
    assert original_union == candidate["deletion_index_after_feasible_joint_class_union"]
    assert len(original_union) == summary["deletion_type_count_after_feasible_joint_class_union"]
    result["inherited_allowed_union_deletion_index"] = original_union
    result["retained_joint_class_index"] = [row["joint_class_index"] for row in result["branch"] if not row["excluded"]]
    result["retained_union_deletion_index"] = sorted({
        index for row in result["branch"] if not row["excluded"] for index in row["allowed_deletion_index"]
    })
    result["excluded"] = not result["retained_joint_class_index"]
    result["complete"] = True
    return result


def check_extension_audit(extension, certificate):
    assert extension["assessment_complete"] and certificate["audit_complete"]
    assert certificate["audited_assessment_complete"]
    assert certificate["artifact_sha256"]["spectral_resultant_squareclass_extension.json"] == INPUT[
        "spectral_resultant_squareclass_extension.json"
    ]
    assert extension["completed_count"] == certificate["completed_count"] == 246
    assert extension["pending_source_id"] == certificate["pending_source_id"] == []
    assert extension["retained_source_id"] == certificate["retained_source_id"]
    assert extension["excluded_source_id"] == certificate["excluded_source_id"]
    checked = {row["source_id"]: row for row in certificate["candidate"]}
    assert len(checked) == len(certificate["candidate"]) == 246
    assert set(checked) == set(extension["completed_source_id"])
    for row in checked.values():
        assert row["complete"] and row["inherited_branch_coverage_complete"]
        assert row["factor_certificate_coverage_complete"] and row["joint_certificate_coverage_complete"]
    return checked


def timeout(signum, frame):
    raise TimeoutError("Three process CPU seconds expired")


def main():
    assert FIXED["spectral_resultant_squareclass_extension_audit.json"] != "PENDING_FINAL_AUDIT_SHA"
    output = {
        "scope": "B20 only: all 50 mixed-resultant survivor parents and all 63 feasible original joint-class branches",
        "assessment_complete": False, "candidate": [], "budget_process_cpu_seconds_including_import": 3,
        "uses_branch_union_as_domain": False, "lp_solver_or_sage_imported": False,
        "new_polynomial_factorization_run": False,
    }
    signal.signal(signal.SIGPROF, timeout)
    try:
        remaining = 2.95 - time.process_time()
        if remaining <= 0:
            raise TimeoutError("Interpreter startup or imports exhausted the CPU allowance")
        signal.setitimer(signal.ITIMER_PROF, remaining)
        extension = read("spectral_resultant_squareclass_extension.json")
        certificate = read("spectral_resultant_squareclass_extension_audit.json")
        checked = check_extension_audit(extension, certificate)
        old = read("spectral_projection_support.json")
        old_audit = read("spectral_projection_support_audit.json")
        assert old["complete"] and old_audit["audit_complete"]
        assert old_audit["source_sha256"] == INPUT["spectral_projection_support.json"]
        selected = sorted(extension["retained_source_id"])
        assert len(selected) == len(set(selected)) == 50
        output["selected_source_id"] = selected
        output["inherited_extension_excluded_source_id"] = extension["excluded_source_id"]
        summaries = {row["source_id"]: row for row in extension["candidate"]}
        cached = {row["source_id"]: row for row in old["candidate"]}
        support_audit = {row["source_id"]: row for row in old_audit["candidate"]}
        for sid in selected:
            output["active_source_id"] = sid
            summary = summaries[sid]
            wrapper = read(summary["record_file"], summary["record_sha256"])
            output["candidate"].append(process(summary, wrapper, checked[sid], cached[sid], support_audit[sid], old["input_sha256"]))
        assert sum(len(row["branch"]) for row in output["candidate"]) == 63
        assert sum(len(row["inherited_allowed_union_deletion_index"]) for row in output["candidate"]) == 1070
        output["assessment_complete"] = True
        output["active_source_id"] = None
    except Exception as error:
        output["failure"] = type(error).__name__ + ": " + str(error)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    output["input_sha256"] = INPUT
    output["completed_source_id"] = [row["source_id"] for row in output["candidate"]]
    output["pending_source_id"] = sorted(set(output.get("selected_source_id", [])) - set(output["completed_source_id"]))
    output["excluded_source_id"] = [row["source_id"] for row in output["candidate"] if row["excluded"]]
    output["retained_source_id"] = [row["source_id"] for row in output["candidate"] if not row["excluded"]]
    output["completed_branch_count"] = sum(len(row["branch"]) for row in output["candidate"])
    output["excluded_branch_count"] = sum(branch["excluded"] for row in output["candidate"] for branch in row["branch"])
    output["retained_branch_count"] = output["completed_branch_count"] - output["excluded_branch_count"]
    output["retained_union_type_count"] = sum(len(row["retained_union_deletion_index"]) for row in output["candidate"])
    output["elapsed_process_cpu_seconds_including_startup_and_import"] = time.process_time()
    destination = ROOT / "spectral_resultant_extension_support.json"
    assert not destination.exists(), "Frozen output already exists"
    destination.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items() if key not in ("candidate", "input_sha256")}))


if __name__ == "__main__":
    main()
