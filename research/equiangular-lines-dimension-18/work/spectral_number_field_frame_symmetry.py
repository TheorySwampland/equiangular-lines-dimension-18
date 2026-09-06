"""One bounded rational symmetry test for source 69, frame branch 0."""

import resource
import signal


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired("The source-69 symmetry calculation reached its CPU limit")


signal.signal(signal.SIGPROF, expire)
usage = resource.getrusage(resource.RUSAGE_SELF)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 2.7 - usage.ru_utime - usage.ru_stime))

import hashlib
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path

from upper_spectrum import phase_one


WORK = Path(__file__).resolve().parent
OUTPUT = WORK / "spectral_number_field_frame_symmetry.json"
assert not OUTPUT.exists(), "A replay requires a fresh output path"
EXPECTED_HASH = {
    "spectral_number_field_frame_row.json":
        "7f15f264a8eeb1afb97c60cd19a57ac1970ca8c4687b72e053205633ff46e9e9",
    "spectral_number_field_frame_row.py":
        "232337c6c1bb2cd0c487b7ee883b7fac3cf60063013e65d1c8526508a6d32033",
    "spectral_number_field_frame_row.md":
        "9fab038b89b5152db0067c3bf68b3ef80f7e2ee8ed2e30b742ae847612bff623",
    "spectral_number_field_frame_row_audit.json":
        "b47b5d575131b1943a6e8a3ae35425d4857cd59272d5f331d96f2afdaef687d5",
    "spectral_number_field_frame_row_audit.py":
        "23dd92ca7256eef0e7e8043cb84139a345eaa967a973b1a5aa85e125292dc1d5",
    "spectral_number_field_frame_row_theory_audit.md":
        "ad6e064565e0d23292841977b904c2753200aca61f925e93e4f530f3d68ddcc0",
    "spectral_number_field_frame_row_time.txt":
        "57a44e8d6b0eb8e8583d02ba598179cee05542407aabf76ea1015cac5e27aac8",
    "upper_spectrum.py":
        "b8575a3cdfb3ca2dd29057fe928b4c78cfd12265f7c648f57d42c8214dae03c4",
}
input_hash = {}


def read(name):
    raw = (WORK / name).read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    assert actual == EXPECTED_HASH[name], name
    input_hash[name] = actual
    return raw


result = {
    "assessment_complete": False,
    "independent_audit_complete": False,
    "source_id": 69,
    "old_joint_class_index": 0,
    "number_field_class_index": 0,
    "scope": "The sole retained source-69 frame row branch, with its complete 88 row patterns",
    "single_core": True,
    "production_numeric_launch_count": 1,
    "cpu_limit_seconds_including_import_and_output": 3,
    "working_cpu_limit_seconds_including_import": 2.7,
    "new_row_enumeration_run": False,
    "integer_pattern_count_search_run": False,
    "graph_search_run": False,
    "linear_program_count": 0,
}

try:
    frozen = {name: read(name) for name in EXPECTED_HASH}
    old = json.loads(frozen["spectral_number_field_frame_row.json"])
    old_audit = json.loads(frozen["spectral_number_field_frame_row_audit.json"])
    assert old["assessment_complete"] and old_audit["audit_complete"]
    assert old["source_id"] == old_audit["source_id"] == 69
    assert old["retained_old_joint_class_index"] == [0]
    assert not old["source_excluded"] and not old_audit["row_condition_excludes_source69"]
    assert old_audit["producer_all_row_pattern_lists_match"]
    assert old_audit["verified_input_sha256"]["spectral_number_field_frame_row.json"] == input_hash[
        "spectral_number_field_frame_row.json"]
    assert old_audit["auditor_sha256"] == input_hash["spectral_number_field_frame_row_audit.py"]
    assert old["producer_sha256"] == input_hash["spectral_number_field_frame_row.py"]
    branch = next(b for b in old["branch"] if b["old_joint_class_index"] == 0)
    audit_branch = next(b for b in old_audit["branch"] if b["old_joint_class_index"] == 0)
    assert branch["number_field_class_index"] == audit_branch["number_field_class_index"] == 0
    allowed = branch["allowed_deletion_index"]
    counts = branch["unique_count_in_allowed_order"]
    assert allowed == audit_branch["allowed_deletion_index"] == [0, 15, 49, 63, 95, 101, 245]
    assert counts == audit_branch["unique_count_in_allowed_order"] == [30, 16, 5, 0, 2, 5, 1]
    assert branch["count_affine_dimension"] == audit_branch["count_system"]["affine_solution_dimension"] == 0
    assert not branch["excluded"] and not audit_branch["row_condition_excludes_branch"]
    present = [i for i, n in zip(allowed, counts) if n]
    column_index = {i: j for j, i in enumerate(allowed)}
    count_by_type = dict(zip(allowed, counts))
    old_rows = {row["deletion_index"]: row for row in branch["row"]}
    audited_rows = {row["deletion_index"]: row for row in audit_branch["row_enumeration"]["row"]}
    assert sorted(old_rows) == sorted(audited_rows) == present
    assert sum(row["feasible_pattern_count"] for row in old_rows.values()) == 88
    for row_type in present:
        patterns = old_rows[row_type]["all_feasible_signed_sum_pattern_in_allowed_order"]
        assert patterns == audited_rows[row_type]["pattern"]
        assert len(patterns) == old_rows[row_type]["feasible_pattern_count"]
        assert len({tuple(p) for p in patterns}) == len(patterns)
        assert all(len(p) == len(allowed) and all(type(x) is int for x in p) for p in patterns)
    anchor = 245
    anchor_position = column_index[anchor]
    assert count_by_type[anchor] == 1
    anchor_list = old_rows[anchor]["all_feasible_signed_sum_pattern_in_allowed_order"]
    assert len(anchor_list) == 1
    anchor_pattern = anchor_list[0]
    assert anchor_pattern == [30, 16, -5, 0, 2, 5, 0]
    forced = {}
    for row_type in present:
        if row_type == anchor:
            assert anchor_pattern[anchor_position] == 0
            forced[row_type] = 0
        else:
            entry = anchor_pattern[column_index[row_type]]
            assert abs(entry) == count_by_type[row_type]
            forced[row_type] = entry // count_by_type[row_type]
    result.update({
        "allowed_deletion_index": allowed,
        "unique_count_in_allowed_order": counts,
        "present_deletion_index": present,
        "absent_deletion_index": [i for i in allowed if not count_by_type[i]],
        "anchor_deletion_index": anchor,
        "unique_anchor_signed_sum_pattern_in_allowed_order": anchor_pattern,
        "forced_anchor_column_sum_by_present_type": {str(i): forced[i] for i in present},
        "inherited_row_pattern_count": 88,
        "filter": [],
        "variable": [],
    })
    for row_type in present:
        patterns = old_rows[row_type]["all_feasible_signed_sum_pattern_in_allowed_order"]
        retained, rejected = [], []
        for source_index, pattern in enumerate(patterns):
            if pattern[anchor_position] != forced[row_type]:
                rejected.append(source_index)
                continue
            retained.append(source_index)
            result["variable"].append({
                "variable_index": len(result["variable"]),
                "deletion_index": row_type,
                "source_pattern_index": source_index,
                "signed_sum_pattern_in_allowed_order": pattern,
            })
        assert retained
        assert sorted(retained + rejected) == list(range(len(patterns)))
        result["filter"].append({
            "deletion_index": row_type,
            "inherited_pattern_count": len(patterns),
            "forced_anchor_column_sum": forced[row_type],
            "retained_source_pattern_index": retained,
            "rejected_source_pattern_index": rejected,
        })
    pairs = list(combinations(present, 2))
    assert len(present) == 6 and len(pairs) == 15
    target = [59, 0, 0] + [count_by_type[i] for i in present] + [0] * len(pairs)
    row_label = ([{"kind": "total_row_count"}, {"kind": "universal_zero_1"},
                  {"kind": "universal_zero_2"}]
                 + [{"kind": "type_count", "deletion_index": i} for i in present]
                 + [{"kind": "type_pair_balance", "deletion_index_pair": list(pair)} for pair in pairs])
    columns = []
    for variable in result["variable"]:
        row_type = variable["deletion_index"]
        pattern = variable["signed_sum_pattern_in_allowed_order"]
        column = [1, 0, 0] + [int(row_type == i) for i in present]
        for i, j in pairs:
            value = pattern[column_index[j]] if row_type == i else 0
            if row_type == j:
                value -= pattern[column_index[i]]
            column.append(value)
        assert len(column) == len(target) == len(row_label) == 24
        columns.append(column)
    assert all(column[:3] == [1, 0, 0] for column in columns)
    assert target[:3] == [59, 0, 0]
    assert all(column[0] == sum(column[3:9]) for column in columns)
    assert target[0] == sum(target[3:9])
    result.update({
        "retained_pattern_count": len(columns),
        "rejected_pattern_count": 88 - len(columns),
        "type_count_row_count": 6,
        "type_pair_balance_row_count": 15,
        "substantive_row_count": 21,
        "full_row_count_including_safe_solver_prefix": 24,
        "solver_omitted_row_index": [1, 2],
        "solver_omitted_rows_verified_universal_zero": True,
        "equation_row": row_label,
        "column_by_variable_index": columns,
        "target": target,
    })
    result["linear_program_count"] = 1
    configuration = phase_one(columns, list(map(F, target)))
    if configuration["status"] == "rationally feasible":
        witness = [(i, F(value)) for i, value in configuration["witness"]]
        assert len({i for i, value in witness}) == len(witness)
        assert all(0 <= i < len(columns) and value > 0 for i, value in witness)
        assert all(sum(value * columns[i][a] for i, value in witness) == target[a]
                   for a in range(len(target)))
        configuration["witness"] = [[i, str(value)] for i, value in witness]
        configuration["fractional_witness"] = any(value.denominator != 1 for i, value in witness)
        configuration["full_recomputed_target"] = [
            str(sum(value * columns[i][a] for i, value in witness)) for a in range(len(target))]
        configuration["all_original_equations_verified"] = True
    else:
        assert configuration["status"] == "infeasible"
        dual = configuration["certificate"]
        assert len(dual) == len(target)
        evaluations = [sum(a * b for a, b in zip(dual, column)) for column in columns]
        margin = sum(a * b for a, b in zip(dual, target))
        assert all(value >= 0 for value in evaluations) and margin < 0
        configuration["all_allowed_column_evaluation"] = evaluations
        configuration["target_evaluation"] = margin
        configuration["all_original_equations_verified"] = True
    result["configuration"] = configuration
    result["retained_branch_excluded"] = configuration["status"] == "infeasible"
    result["other_source69_branch_exclusion_inherited"] = all(
        b["excluded"] for b in old["branch"] if b["old_joint_class_index"] != 0)
    result["source_excluded"] = result["retained_branch_excluded"] and result[
        "other_source69_branch_exclusion_inherited"]
    result["assessment_complete"] = True
except BudgetExpired:
    result["interrupted_reason"] = "Working allocation reached 2.7 process CPU seconds including imports"

usage = resource.getrusage(resource.RUSAGE_SELF)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 3 - usage.ru_utime - usage.ru_stime))
result["input_sha256"] = input_hash
result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
result["process_cpu_seconds_including_import_before_output"] = usage.ru_utime + usage.ru_stime
OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
usage = resource.getrusage(resource.RUSAGE_SELF)
elapsed = usage.ru_utime + usage.ru_stime
assert elapsed < 3
print(json.dumps({
    "assessment_complete": result["assessment_complete"],
    "retained_pattern_count": result.get("retained_pattern_count"),
    "configuration_status": result.get("configuration", {}).get("status"),
    "source_excluded": result.get("source_excluded"),
    "process_cpu_seconds_including_import_after_output": elapsed,
}))
