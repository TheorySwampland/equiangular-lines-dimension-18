"""Independent exact audit of source69 branch0 anchor and pair symmetry.

The frozen row audit supplies complete row-pattern lists. This audit verifies
their hash binding, rebuilds the anchor filter and every LP coefficient, then
checks a supplied rational primal or Farkas certificate. It runs no solver and
does not regenerate the earlier row-pattern search.
"""

import signal
import time

CPU_LIMIT = 2.0


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired("The single two-second audit allocation expired")


signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_LIMIT - time.process_time()))

import ast
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path
import resource


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "spectral_number_field_frame_symmetry_audit.json"
EXPECTED_HASH = {
    "spectral_number_field_frame_row.json":
        "7f15f264a8eeb1afb97c60cd19a57ac1970ca8c4687b72e053205633ff46e9e9",
    "spectral_number_field_frame_row_audit.json":
        "b47b5d575131b1943a6e8a3ae35425d4857cd59272d5f331d96f2afdaef687d5",
    "spectral_number_field_frame_row.py":
        "232337c6c1bb2cd0c487b7ee883b7fac3cf60063013e65d1c8526508a6d32033",
    "spectral_number_field_frame_row.md":
        "9fab038b89b5152db0067c3bf68b3ef80f7e2ee8ed2e30b742ae847612bff623",
    "spectral_number_field_frame_row_audit.py":
        "23dd92ca7256eef0e7e8043cb84139a345eaa967a973b1a5aa85e125292dc1d5",
    "spectral_number_field_frame_row_theory_audit.md":
        "ad6e064565e0d23292841977b904c2753200aca61f925e93e4f530f3d68ddcc0",
    "spectral_number_field_frame_row_time.txt":
        "57a44e8d6b0eb8e8583d02ba598179cee05542407aabf76ea1015cac5e27aac8",
    "upper_spectrum.py":
        "b8575a3cdfb3ca2dd29057fe928b4c78cfd12265f7c648f57d42c8214dae03c4",
    "spectral_number_field_frame_symmetry.json":
        "32b62f95cdfe1edb6cdf7f6d66e3dba82196a1025648f672c22bab52c74abe2d",
    "spectral_number_field_frame_symmetry.py":
        "327db050c2595e1c54a037d93ec9e9d0531eb562fbb67f8e275045fe75cd7117",
}
HASH = {}


def read_bytes(name, expected=None):
    path = ROOT / name
    assert path.resolve().is_relative_to(ROOT)
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if name in EXPECTED_HASH:
        assert digest == EXPECTED_HASH[name], (name, digest)
    if expected is not None:
        assert digest == expected, (name, digest)
    HASH[name] = digest
    return raw


def read_json(name):
    return json.loads(read_bytes(name))


def unique_branch(record, old_index):
    matches = [branch for branch in record["branch"]
               if branch["old_joint_class_index"] == old_index
               and branch["number_field_class_index"] == 0]
    assert len(matches) == 1
    return matches[0]


def frozen_row_input():
    row = read_json("spectral_number_field_frame_row.json")
    audit = read_json("spectral_number_field_frame_row_audit.json")
    assert row["source_id"] == audit["source_id"] == 69
    assert row["assessment_complete"] and audit["audit_complete"]
    assert audit["producer_all_row_pattern_lists_match"]
    assert audit["all_row_patterns_preserved"]
    assert row["retained_old_joint_class_index"] == [0]
    assert row["source_excluded"] is False
    assert audit["row_condition_excludes_source69"] is False
    assert audit["verified_input_sha256"]["spectral_number_field_frame_row.json"] == (
        HASH["spectral_number_field_frame_row.json"])
    read_bytes("spectral_number_field_frame_row.py", row["producer_sha256"])
    read_bytes("spectral_number_field_frame_row_audit.py", audit["auditor_sha256"])
    for name, expected in audit["verified_input_sha256"].items():
        read_bytes(name, expected)
    for name, expected in row["input_sha256"].items():
        assert audit["verified_input_sha256"][name] == expected
        assert HASH[name] == expected
    branch = unique_branch(row, 0)
    audited_branch = unique_branch(audit, 0)
    assert branch["excluded"] is False and audited_branch["row_condition_excludes_branch"] is False
    assert audited_branch["producer_count_rref_and_all_row_pattern_lists_verified"]
    assert audited_branch["count_system"]["coefficient_rank"] == 7
    assert audited_branch["count_system"]["affine_solution_dimension"] == 0
    assert branch["count_affine_dimension"] == 0
    for key in ("allowed_deletion_index", "unique_count_in_allowed_order"):
        assert branch[key] == audited_branch[key]
    assert branch["allowed_deletion_index"] == [0, 15, 49, 63, 95, 101, 245]
    assert branch["unique_count_in_allowed_order"] == [30, 16, 5, 0, 2, 5, 1]
    audited_rows = audited_branch["row_enumeration"]["row"]
    assert len(branch["row"]) == len(audited_rows) == 6
    for old, checked in zip(branch["row"], audited_rows):
        assert old["deletion_index"] == checked["deletion_index"]
        assert old["occurrence_count"] == checked["required_vertex_count"]
        assert old["feasible_pattern_count"] == checked["pattern_count"]
        assert old["all_feasible_signed_sum_pattern_in_allowed_order"] == checked["pattern"]
    branch1 = unique_branch(row, 1)
    audited_branch1 = unique_branch(audit, 1)
    assert branch1["excluded"] and audited_branch1["row_condition_excludes_branch"]
    return branch


def reconstruct(branch):
    allowed = branch["allowed_deletion_index"]
    counts = dict(zip(allowed, branch["unique_count_in_allowed_order"]))
    present = [index for index in allowed if counts[index] > 0]
    assert present == [0, 15, 49, 95, 101, 245]
    row_by_type = {row["deletion_index"]: row for row in branch["row"]}
    assert set(row_by_type) == set(present)
    anchor = 245
    assert counts[anchor] == 1
    anchor_row = row_by_type[anchor]
    assert anchor_row["feasible_pattern_count"] == 1
    assert len(anchor_row["all_feasible_signed_sum_pattern_in_allowed_order"]) == 1
    anchor_pattern = anchor_row["all_feasible_signed_sum_pattern_in_allowed_order"][0]
    assert anchor_pattern == [30, 16, -5, 0, 2, 5, 0]
    assert anchor_pattern[allowed.index(anchor)] == 0
    absent = [index for index in allowed if counts[index] == 0]
    assert absent == [63]
    forced = {}
    for index in present:
        if index == anchor:
            forced[index] = 0
        else:
            value = anchor_pattern[allowed.index(index)]
            assert abs(value) == counts[index]
            forced[index] = value // counts[index]
            assert forced[index] in (-1, 1)
    assert forced == {0: 1, 15: 1, 49: -1, 95: 1, 101: 1, 245: 0}
    retained = []
    variable = []
    old_total = 0
    for index in present:
        patterns = row_by_type[index]["all_feasible_signed_sum_pattern_in_allowed_order"]
        old_total += len(patterns)
        kept, rejected = [], []
        for old_index, pattern in enumerate(patterns):
            assert len(pattern) == len(allowed)
            assert pattern[allowed.index(63)] == 0
            if pattern[allowed.index(anchor)] == forced[index]:
                kept.append(old_index)
                variable.append({"deletion_index": index, "old_pattern_index": old_index,
                                 "pattern_in_allowed_order": pattern})
            else:
                rejected.append(old_index)
        assert sorted(kept + rejected) == list(range(len(patterns)))
        retained.append({"deletion_index": index, "old_pattern_count": len(patterns),
                         "forced_signed_sum_to_anchor": forced[index],
                         "retained_old_pattern_index": kept,
                         "rejected_old_pattern_index": rejected,
                         "retained_pattern_count": len(kept)})
    assert old_total == 88
    pairs = list(combinations(present, 2))
    assert len(pairs) == 15
    columns = []
    for item in variable:
        index, pattern = item["deletion_index"], item["pattern_in_allowed_order"]
        column = [1, 0, 0]
        column.extend(int(index == row_type) for row_type in present)
        for left, right in pairs:
            if index == left:
                column.append(pattern[allowed.index(right)])
            elif index == right:
                column.append(-pattern[allowed.index(left)])
            else:
                column.append(0)
        assert len(column) == 24
        columns.append(column)
    target = [59, 0, 0] + [counts[index] for index in present] + [0] * 15
    assert target[0] == sum(target[3:9])
    assert all(column[0] == sum(column[3:9]) and column[1:3] == [0, 0]
               for column in columns)
    return {"allowed_deletion_index": allowed,
            "unique_count_in_allowed_order": branch["unique_count_in_allowed_order"],
            "present_deletion_index": present,
            "present_count_in_present_order": [counts[index] for index in present],
            "anchor_deletion_index": anchor,
            "anchor_pattern_in_allowed_order": anchor_pattern,
            "forced_signed_sum_to_anchor_by_present_type": [[index, forced[index]]
                                                            for index in present],
            "absent_type_fixed_zero": absent,
            "old_pattern_count": old_total,
            "anchor_filter": retained,
            "variable": variable, "pair_in_equation_order": list(map(list, pairs)),
            "full_column": columns, "full_target": target,
            "dummy_row_count": 3, "type_count_row_count": 6,
            "pair_balance_row_count": 15, "actual_equation_count": 21,
            "full_equation_count": 24, "variable_count": len(variable)}


def check_certificate(configuration, columns, target):
    status = configuration["status"]
    if status == "infeasible":
        certificate = list(map(Fraction, configuration["certificate"]))
        assert len(certificate) == len(target)
        evaluation = [sum(x * y for x, y in zip(column, certificate)) for column in columns]
        margin = sum(x * y for x, y in zip(target, certificate))
        assert all(value >= 0 for value in evaluation)
        assert margin < 0
        assert margin == Fraction(configuration["margin"])
        return {"status": status, "full_certificate": list(map(str, certificate)),
                "all_full_column_evaluation": list(map(str, evaluation)),
                "minimum_column_evaluation": str(min(evaluation)),
                "full_target_evaluation": str(margin),
                "all_variable_columns_checked": len(columns),
                "all_equation_coordinates_checked": len(target)}
    assert status == "rationally feasible"
    witness = [Fraction(0)] * len(columns)
    seen = set()
    for index, value in configuration["witness"]:
        assert type(index) is int and 0 <= index < len(columns) and index not in seen
        seen.add(index)
        witness[index] = Fraction(value)
        assert witness[index] >= 0
    rebuilt_target = [sum(witness[j] * columns[j][k] for j in range(len(columns)))
                      for k in range(len(target))]
    assert rebuilt_target == target
    if "full_recomputed_target" in configuration:
        assert list(map(Fraction, configuration["full_recomputed_target"])) == rebuilt_target
    if "fractional_witness" in configuration:
        assert configuration["fractional_witness"] == any(value.denominator != 1 for value in witness)
    return {"status": status, "full_witness_in_variable_order": list(map(str, witness)),
            "full_recomputed_target": list(map(str, rebuilt_target)),
            "all_variable_nonnegativity_checked": len(columns),
            "all_equation_coordinates_checked": len(target),
            "fractional_witness": any(value.denominator != 1 for value in witness)}


def compare_producer(producer, rebuilt):
    assert producer["assessment_complete"]
    assert producer["source_id"] == 69
    assert producer["old_joint_class_index"] == producer["number_field_class_index"] == 0
    expected_producer_input = {name: value for name, value in EXPECTED_HASH.items()
                               if "frame_symmetry" not in name}
    assert producer["input_sha256"] == expected_producer_input
    for name, expected in producer["input_sha256"].items():
        read_bytes(name, expected)
    read_bytes("spectral_number_field_frame_symmetry.py", producer["producer_sha256"])
    for key in ("allowed_deletion_index", "unique_count_in_allowed_order",
                "present_deletion_index", "anchor_deletion_index"):
        assert producer[key] == rebuilt[key], key
    assert producer["absent_deletion_index"] == rebuilt["absent_type_fixed_zero"]
    assert producer["unique_anchor_signed_sum_pattern_in_allowed_order"] == (
        rebuilt["anchor_pattern_in_allowed_order"])
    forced = {str(index): value for index, value in
              rebuilt["forced_signed_sum_to_anchor_by_present_type"]}
    assert producer["forced_anchor_column_sum_by_present_type"] == forced
    assert len(producer["filter"]) == len(rebuilt["anchor_filter"])
    for supplied, checked in zip(producer["filter"], rebuilt["anchor_filter"]):
        assert supplied["deletion_index"] == checked["deletion_index"]
        assert supplied["inherited_pattern_count"] == checked["old_pattern_count"]
        assert supplied["forced_anchor_column_sum"] == checked["forced_signed_sum_to_anchor"]
        assert supplied["retained_source_pattern_index"] == checked["retained_old_pattern_index"]
        assert supplied["rejected_source_pattern_index"] == checked["rejected_old_pattern_index"]
    assert len(producer["variable"]) == len(rebuilt["variable"])
    for variable_index, (supplied, checked) in enumerate(zip(producer["variable"], rebuilt["variable"])):
        assert supplied["variable_index"] == variable_index
        assert supplied["deletion_index"] == checked["deletion_index"]
        assert supplied["source_pattern_index"] == checked["old_pattern_index"]
        assert supplied["signed_sum_pattern_in_allowed_order"] == checked["pattern_in_allowed_order"]
    labels = [{"kind": "total_row_count"}, {"kind": "universal_zero_1"},
              {"kind": "universal_zero_2"}]
    labels += [{"kind": "type_count", "deletion_index": index}
               for index in rebuilt["present_deletion_index"]]
    labels += [{"kind": "type_pair_balance", "deletion_index_pair": pair}
               for pair in rebuilt["pair_in_equation_order"]]
    assert producer["equation_row"] == labels
    assert producer["column_by_variable_index"] == rebuilt["full_column"]
    assert producer["target"] == rebuilt["full_target"]
    assert producer["type_count_row_count"] == rebuilt["type_count_row_count"] == 6
    assert producer["type_pair_balance_row_count"] == rebuilt["pair_balance_row_count"] == 15
    assert producer["substantive_row_count"] == rebuilt["actual_equation_count"] == 21
    assert producer["full_row_count_including_safe_solver_prefix"] == rebuilt["full_equation_count"] == 24
    assert producer["solver_omitted_row_index"] == [1, 2]
    assert all(column[1:3] == [0, 0] for column in rebuilt["full_column"])
    assert rebuilt["full_target"][1:3] == [0, 0]
    assert producer["inherited_row_pattern_count"] == rebuilt["old_pattern_count"] == 88
    assert producer["retained_pattern_count"] == rebuilt["variable_count"]
    assert producer["rejected_pattern_count"] == rebuilt["old_pattern_count"] - rebuilt["variable_count"]
    excluded = producer["configuration"]["status"] == "infeasible"
    assert producer["retained_branch_excluded"] == excluded
    assert producer["other_source69_branch_exclusion_inherited"] is True
    assert producer["source_excluded"] == excluded
    return producer["configuration"]


def main():
    result = {"source_id": 69, "old_joint_class_index": 0, "number_field_class_index": 0,
              "audit_complete": False, "cpu_limit_seconds_including_import": CPU_LIMIT,
              "single_process_single_core": True, "numerical_launch_count": 1,
              "old_row_pattern_enumeration_rerun": False, "linear_programs_run": False,
              "integer_or_graph_search_run": False,
              "scope": "Source69 branch0 only: unique anchor, exhaustive frozen-pattern filtering, rational pair symmetry",
              "method": "Independent exact column reconstruction and full primal or Farkas verification"}
    try:
        syntax_tree = ast.parse(Path(__file__).read_text())
        imports = sorted({alias.name for node in ast.walk(syntax_tree)
                          if isinstance(node, ast.Import) for alias in node.names}
                         | {node.module for node in ast.walk(syntax_tree)
                            if isinstance(node, ast.ImportFrom)})
        assert imports == ["ast", "fractions", "hashlib", "itertools", "json",
                           "pathlib", "resource", "signal", "time"]
        result["auditor_import_module_verified_from_ast"] = imports
        frozen = frozen_row_input()
        result["frozen_row_audit_and_source_binding_verified"] = True
        rebuilt = reconstruct(frozen)
        result["reconstruction"] = rebuilt
        producer = read_json("spectral_number_field_frame_symmetry.json")
        configuration = compare_producer(producer, rebuilt)
        result["certificate"] = check_certificate(configuration, rebuilt["full_column"],
                                                    rebuilt["full_target"])
        result["anchor_filter_coverage_and_every_lp_coefficient_verified"] = True
        result["branch0_excluded"] = configuration["status"] == "infeasible"
        result["source69_excluded_with_inherited_branch1_exclusion"] = result["branch0_excluded"]
        result["audit_complete"] = True
    except BudgetExpired as error:
        result["error"] = str(error)
        result["budget_expired"] = True
    except Exception as error:
        result["error"] = repr(error)
        raise
    finally:
        result["verified_input_sha256"] = HASH
        result["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        result["process_cpu_seconds_including_import_before_output"] = time.process_time()
        usage = resource.getrusage(resource.RUSAGE_SELF)
        result["resource_user_cpu_seconds"] = usage.ru_utime
        result["resource_system_cpu_seconds"] = usage.ru_stime
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
        assert time.process_time() < CPU_LIMIT
        signal.setitimer(signal.ITIMER_PROF, 0)
    print(json.dumps({"audit_complete": result["audit_complete"], "source_id": 69,
                      "old_joint_class_index": 0,
                      "branch0_excluded": result.get("branch0_excluded"),
                      "process_cpu_seconds_including_import_and_full_output": time.process_time()}))


if __name__ == "__main__":
    main()
