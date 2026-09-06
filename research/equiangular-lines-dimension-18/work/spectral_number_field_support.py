"""Bounded exact support test on the 20 frozen number-field survivor branches."""

from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import signal
import time


ROOT = Path(__file__).resolve().parent
FIXED = {
    "spectral_number_field_squareclass_screen.json": "d48d591fb9504d5559689b48e733624f40d2d3be566bd6a2c1f45d2f2cdb2ce3",
    "spectral_number_field_squareclass_screen_audit.json": "6a75309beffd73b095daadc218515843e01a31f635f44cfccc838acc9220a311",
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


def linear_functional(rows, value):
    """Solve rows*c=value by independent rational Gaussian elimination."""
    width = len(rows[0])
    matrix = [list(map(F, row)) + [F(v)] for row, v in zip(rows, value)]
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
    assert all(dot(row, result) == v for row, v in zip(rows, value))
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


def branches(parent, audit):
    assert parent["complete"] and audit["audit_complete"]
    assert not parent["excluded"] and not audit["excluded"]
    assert parent["retained_union_deletion_index"] == audit["retained_union_deletion_index"]
    checked = {row["old_joint_class_index"]: row for row in audit["branch"]}
    assert set(checked) == {row["old_joint_class_index"] for row in parent["branch"]}
    result = []
    for row in parent["branch"]:
        proof = checked[row["old_joint_class_index"]]
        assert proof["complete_class_coverage_verified"]
        sub = {item["number_field_class_index"]: item for item in proof["subbranch"]}
        assert set(sub) == {item["number_field_class_index"] for item in row["subbranch"]}
        for item in row["subbranch"]:
            checked_item = sub[item["number_field_class_index"]]
            status = item["configuration"]["status"]
            assert checked_item["status"] == status
            assert item["allowed_deletion_index"] == checked_item["allowed_deletion_index"]
            if status == "rationally feasible":
                result.append({
                    "old_joint_class_index": row["old_joint_class_index"],
                    "number_field_class_index": item["number_field_class_index"],
                    "allowed_deletion_index": item["allowed_deletion_index"],
                })
    assert result
    return result


def process(parent, certified, cached, old_audit):
    sid = parent["source_id"]
    assert cached["source_id"] == old_audit["source_id"] == sid
    assert cached["complete"] and old_audit["audit"] == "pass"
    assert not cached["parent_excluded"] and not old_audit["parent_excluded"]
    path, sha = parent["ordinary_record_file"], parent["ordinary_record_sha256"]
    assert (path, sha) == (cached["ordinary_record_file"], cached["ordinary_record_sha256"])
    ordinary = read(path, sha)
    assert ordinary["complete"] and ordinary["configuration"]["status"] == "rationally feasible"
    deck, target = ordinary["deck"], ordinary["target"]
    assert len(deck) == cached["deletion_deck_size"]
    result = {
        "source_id": sid, "ordinary_record_file": path, "ordinary_record_sha256": sha,
        "F_coefficient_descending": ordinary["F_coefficient"],
        "ordinary_deletion_deck_size": len(deck),
        "projection_factor": cached["factor"], "branch": [],
        "complete": False,
    }
    allowed_moment = [moment_sizes(factor) for factor in cached["factor"]]
    for branch in branches(parent, certified):
        record = dict(branch)
        indices = record["allowed_deletion_index"]
        assert indices and len(indices) == len(set(indices)) and all(0 <= i < len(deck) for i in indices)
        columns = [deck[i] for i in indices]
        record["factor_support"] = []
        for j, factor in enumerate(cached["factor"]):
            scale = factor["projection_diagonal_denominator"]
            functional = factor["projection_diagonal_functional"]
            assert dot(functional, target) == factor["rank"] * scale
            values = [dot(functional, h) for h in columns]
            assert all(0 <= value <= scale for value in values)
            positive = [value for value in values if value]
            trace = factor["rank"] * scale
            if not positive:
                interval = [1, 0]
            elif len(positive) == len(values):
                interval = [59, 59]
            else:
                interval = [(trace + max(positive) - 1) // max(positive), min(59, trace // min(positive))]
            possible = [k for k in allowed_moment[j] if interval[0] <= k <= interval[1]]
            item = {
                "factor_index": j, "diagonal_numerator_in_allowed_index_order": values,
                "trace_support_interval": interval,
                "moment_and_trace_allowed_support": list(possible),
                "support_count_rowspace_test": "not attempted",
            }
            if possible and 0 < len(positive) < len(values):
                indicator = [int(value > 0) for value in values]
                dual = linear_functional(columns, indicator)
                if dual is None:
                    item["support_count_rowspace_test"] = "not in row space"
                else:
                    forced = dot(dual, target)
                    item["support_count_rowspace_test"] = "exactly forced"
                    item["support_count_linear_functional"] = list(map(number, dual))
                    item["forced_support_count"] = number(forced)
                    possible = [k for k in possible if k == forced]
            item["remaining_integer_support"] = possible
            item["excluded"] = not possible
            record["factor_support"].append(item)
        record["excluded"] = any(item["excluded"] for item in record["factor_support"])
        result["branch"].append(record)
    result["retained_branch"] = [
        [row["old_joint_class_index"], row["number_field_class_index"]]
        for row in result["branch"] if not row["excluded"]
    ]
    result["retained_union_deletion_index"] = sorted({
        index for row in result["branch"] if not row["excluded"] for index in row["allowed_deletion_index"]
    })
    result["excluded"] = not result["retained_branch"]
    result["complete"] = True
    return result


def timeout(signum, frame):
    raise TimeoutError("Three process CPU seconds expired")


def main():
    started = time.process_time()
    signal.signal(signal.SIGPROF, timeout)
    signal.setitimer(signal.ITIMER_PROF, 3)
    output = {
        "scope": "Exactly 19 retained number-field parents and all 20 retained number-field subbranches",
        "assessment_complete": False, "candidate": [], "budget_cpu_seconds": 3,
        "prior_support_formula_and_functional_source": "Frozen complete 577-parent independent support audit",
        "lp_solver_or_sage_imported": False, "new_polynomial_factorization_run": False,
    }
    try:
        source = read("spectral_number_field_squareclass_screen.json")
        source_audit = read("spectral_number_field_squareclass_screen_audit.json")
        old = read("spectral_projection_support.json")
        old_audit = read("spectral_projection_support_audit.json")
        assert source["assessment_complete"] and source_audit["audit_complete"]
        assert source_audit["verified_input_sha256"]["spectral_number_field_squareclass_screen.json"] == INPUT[
            "spectral_number_field_squareclass_screen.json"
        ]
        assert old["complete"] and old_audit["audit_complete"]
        assert old_audit["source_sha256"] == INPUT["spectral_projection_support.json"]
        assert source["retained_source_id"] == source_audit["retained_source_id"]
        assert source["excluded_source_id"] == source_audit["excluded_source_id"] == [266, 324, 1191]
        selected = set(source["retained_source_id"])
        assert len(selected) == 19
        output["selected_source_id"] = sorted(selected)
        output["inherited_number_field_excluded_source_id"] = source["excluded_source_id"]
        parent = {row["source_id"]: row for row in source["candidate"]}
        checked = {row["source_id"]: row for row in source_audit["candidate"]}
        cached = {row["source_id"]: row for row in old["candidate"]}
        support_audit = {row["source_id"]: row for row in old_audit["candidate"]}
        for sid in sorted(selected):
            output["active_source_id"] = sid
            output["candidate"].append(process(parent[sid], checked[sid], cached[sid], support_audit[sid]))
        assert sum(len(row["branch"]) for row in output["candidate"]) == 20
        assert sum(len(parent[sid]["retained_union_deletion_index"]) for sid in selected) == 226
        output["assessment_complete"] = True
        output["active_source_id"] = None
    except TimeoutError:
        output["interrupted"] = True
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
    output["elapsed_cpu_seconds_after_standard_library_import"] = time.process_time() - started
    output["standard_library_import_cpu_measured"] = False
    output["standard_library_import_planning_reserve_cpu_seconds"] = 0.5
    destination = ROOT / "spectral_number_field_support.json"
    assert not destination.exists(), "Frozen output already exists"
    destination.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items() if key not in ("candidate", "input_sha256")}))


if __name__ == "__main__":
    main()
