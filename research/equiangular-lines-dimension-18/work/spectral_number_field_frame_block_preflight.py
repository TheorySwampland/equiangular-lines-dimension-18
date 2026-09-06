"""One tiny exact source-69 projector/block preflight; no optimization.

Reconstruct all six type coefficient vectors and the cubic projector, check
21 type-pair PSD domains, evaluate the old pattern witness, and verify the
zero-projector-row contradiction for present types 49 and 15.
"""

import os
import resource
import signal
import time

CPU_LIMIT = 1.0
WORK_LIMIT = 0.75
resource.setrlimit(resource.RLIMIT_CPU, (1, 1))


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


def hard_expire(signum, frame):
    os._exit(124)


signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(0.001, WORK_LIMIT - time.process_time()))

from fractions import Fraction as F
import hashlib
from itertools import combinations
import json
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = Path(__file__).with_suffix(".json")
assert not OUTPUT.exists(), "Never overwrite the single preflight result"
EXPECTED = {
    "spectral_number_field_frame_row.json": "7f15f264a8eeb1afb97c60cd19a57ac1970ca8c4687b72e053205633ff46e9e9",
    "spectral_number_field_frame_row_audit.json": "b47b5d575131b1943a6e8a3ae35425d4857cd59272d5f331d96f2afdaef687d5",
    "spectral_number_field_frame_symmetry.json": "32b62f95cdfe1edb6cdf7f6d66e3dba82196a1025648f672c22bab52c74abe2d",
    "spectral_number_field_frame_symmetry_audit.json": "c57207a5d45e15c592a7de21b8593bb93948a97cc2ca0581a8f6646881a2acea",
}
result = {"preflight_complete": False, "source_id": 69,
          "old_joint_class_index": 0, "number_field_class_index": 0,
          "single_numeric_launch": True, "single_core": True,
          "cpu_limit_seconds_including_import_and_output": CPU_LIMIT,
          "working_cpu_limit_seconds_including_import": WORK_LIMIT,
          "linear_programs_run": False, "new_pattern_enumeration_run": False,
          "graph_or_integer_search_run": False, "independent_numeric_audit_complete": False,
          "source69_remaining_branch_contradiction_verified": False,
          "source69_whole_parent_contradiction": False, "canonical_exclusion_updated": False,
          "input_sha256": {}, "failure": None}
raw = {}


def read(name, expected):
    if name not in raw:
        raw[name] = (WORK / name).read_bytes()
    assert hashlib.sha256(raw[name]).hexdigest() == expected, name
    assert result["input_sha256"].get(name, expected) == expected
    result["input_sha256"][name] = expected
    return raw[name]


def transpose(a):
    return list(map(list, zip(*a)))


def mm(a, b):
    return [[sum(x * y for x, y in zip(row, column)) for column in zip(*b)] for row in a]


def scale(a, scalar):
    return [[scalar * x for x in row] for row in a]


def add(*matrices):
    return [[sum(matrix[i][j] for matrix in matrices) for j in range(len(matrices[0][0]))]
            for i in range(len(matrices[0]))]


def eye(n):
    return [[F(i == j) for j in range(n)] for i in range(n)]


def inverse(a):
    n = len(a)
    rows = [list(map(F, a[i])) + eye(n)[i] for i in range(n)]
    for j in range(n):
        pivot = next(i for i in range(j, n) if rows[i][j])
        rows[pivot], rows[j] = rows[j], rows[pivot]
        rows[j] = [x / rows[j][j] for x in rows[j]]
        for i in range(n):
            if i != j:
                value = rows[i][j]
                rows[i] = [x - value * y for x, y in zip(rows[i], rows[j])]
    answer = [row[n:] for row in rows]
    assert mm(a, answer) == eye(n)
    return answer


def det(a):
    if not a:
        return F(1)
    if len(a) == 1:
        return a[0][0]
    return sum((-1) ** j * a[0][j] * det([row[:j] + row[j + 1:] for row in a[1:]])
               for j in range(len(a)))


def principal_minor_record(a):
    assert a == transpose(a)
    minors = [{"index": list(index), "value": str(det([[a[i][j] for j in index] for i in index]))}
              for size in range(1, len(a) + 1) for index in combinations(range(len(a)), size)]
    return {"principal_minor": minors, "positive_semidefinite": all(F(row["value"]) >= 0 for row in minors)}


def record(a):
    return [[str(value) for value in row] for row in a]


def quadratic(a, b, c):
    return sum(a[i] * b[i][j] * c[j] for i in range(len(a)) for j in range(len(c)))


def run():
    for name, expected in EXPECTED.items():
        read(name, expected)
    row = json.loads(raw["spectral_number_field_frame_row.json"])
    row_audit = json.loads(raw["spectral_number_field_frame_row_audit.json"])
    symmetry = json.loads(raw["spectral_number_field_frame_symmetry.json"])
    symmetry_audit = json.loads(raw["spectral_number_field_frame_symmetry_audit.json"])
    assert row["assessment_complete"] and row_audit["audit_complete"]
    assert symmetry["assessment_complete"] and symmetry_audit["audit_complete"]
    for value in (row, row_audit, symmetry, symmetry_audit):
        assert value["source_id"] == 69
        for name, expected in value.get("input_sha256", value.get("verified_input_sha256", {})).items():
            read(name, expected)
    for stem, value, key in (("spectral_number_field_frame_row", row, "producer_sha256"),
                              ("spectral_number_field_frame_row_audit", row_audit, "auditor_sha256"),
                              ("spectral_number_field_frame_symmetry", symmetry, "producer_sha256"),
                              ("spectral_number_field_frame_symmetry_audit", symmetry_audit, "auditor_sha256")):
        read(stem + ".py", value[key])
    branch, other = row["branch"]
    audited_branch, audited_other = row_audit["branch"]
    assert branch["old_joint_class_index"] == audited_branch["old_joint_class_index"] == 0
    assert branch["number_field_class_index"] == audited_branch["number_field_class_index"] == 0
    assert other["old_joint_class_index"] == audited_other["old_joint_class_index"] == 1
    assert other["excluded"] and audited_other["row_condition_excludes_branch"]
    assert not branch["excluded"] and not audited_branch["row_condition_excludes_branch"]
    assert branch["count_affine_dimension"] == 0 and audited_branch["count_system"]["affine_solution_dimension"] == 0
    allowed = branch["allowed_deletion_index"]
    counts_all = branch["unique_count_in_allowed_order"]
    assert allowed == symmetry["allowed_deletion_index"] == [0, 15, 49, 63, 95, 101, 245]
    assert counts_all == audited_branch["unique_count_in_allowed_order"] == symmetry["unique_count_in_allowed_order"] == [30, 16, 5, 0, 2, 5, 1]
    present = [i for i, n in zip(allowed, counts_all) if n]
    counts = [n for n in counts_all if n]
    indices = [allowed.index(i) for i in present]
    assert present == symmetry["present_deletion_index"] == [0, 15, 49, 95, 101, 245]
    b = [[F(branch["normalized_beta_matrix"][j][i]) for j in range(3)] for i in indices]
    assert b == [[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 1], [2, 0, 1], [4, 1, 0]]
    rows = {entry["deletion_index"]: entry for entry in branch["row"]}
    t = [list(map(F, rows[i]["normalized_target"])) for i in (0, 15, 49)]
    assert t == [[9, 1, 0], [6, 14, 2], [-2, 1, 7]]
    assert all(mm([b[j]], t)[0] == list(map(F, rows[i]["normalized_target"])) for j, i in enumerate(present))
    n = [[F(counts[i] if i == j else 0) for j in range(6)] for i in range(6)]
    m = mm(mm(transpose(b), n), b)
    m_inv = inverse(m)
    assert m == [[68, 6, 12], [6, 19, 2], [12, 2, 12]] and det(m) == 12352
    assert mm(m, t) == transpose(mm(m, t))
    t2 = mm(t, t)
    assert add(mm(t2, t), scale(t2, -30), scale(t, 279), scale(eye(3), -818)) == [[0] * 3 for _ in range(3)]
    assert row["factor_polynomial_descending"] == [1, -30, 279, -818]
    assert row["characteristic_factor_multiplicity"] == {"x+5": 41, "x-11": 10, "x-13": 5, "q": 1}
    frame = json.loads(raw["spectral_number_field_projection_frame.json"])
    frame_parent = next(p for p in frame["candidate"] if p["source_id"] == 69)
    frame_branch = next(p for p in frame_parent["branch"] if p["old_joint_class_index"] == 0)
    beta = [list(map(F, frame_branch["beta_ascending"][str(i)])) for i in present]
    pivot_beta = [beta[present.index(i)] for i in (0, 15, 49)]
    assert det(pivot_beta) == F(1, 2) and mm(b, pivot_beta) == beta
    assert mm(t, pivot_beta) == [[818 * v[2], v[0] - 279 * v[2], v[1] + 30 * v[2]] for v in pivot_beta]
    assert beta == [[1, 0, 0], [-9, 1, 0], [60, F(-23, 2), F(1, 2)],
                    [52, F(-21, 2), F(1, 2)], [62, F(-23, 2), F(1, 2)], [-5, 1, 0]]
    d = mm(add(t, scale(eye(3), 5)), m_inv)
    c13 = mm(add(t2, scale(t, -6), scale(eye(3), -55)), m_inv)
    c11 = mm(add(t2, scale(t, -8), scale(eye(3), -65)), m_inv)
    assert d == [[F(1, 4), 0, F(-1, 4)], [0, 1, 0], [F(-1, 4), 0, F(5, 4)]]
    assert c13 == [[F(-1, 2), 1, F(1, 2)], [1, 3, 1], [F(1, 2), 1, F(-9, 2)]]
    assert c11 == [[-1, 1, 1], [1, 1, 1], [1, 1, -7]]
    q = mm(mm(b, m_inv), transpose(b))
    aq = mm(mm(b, d), transpose(b))
    upper_q = mm(mm(b, mm(add(scale(eye(3), 13), scale(t, -1)), m_inv)), transpose(b))
    e11 = [(7 + quadratic(v, c11, v)) / 32 for v in b]
    e13 = [(3 - quadratic(v, c13, v)) / 36 for v in b]
    e5 = [1 - q[i][i] - e11[i] - e13[i] for i in range(6)]
    assert e11 == [F(3, 16), F(1, 4), 0, F(3, 16), 0, 0]
    assert e13 == [F(7, 72), 0, F(5, 24), 0, F(5, 24), 0]
    assert all(value >= 0 for values in (e5, e11, e13) for value in values)
    assert sum(counts[i] * q[i][i] for i in range(6)) == 3
    assert sum(counts[i] * e11[i] for i in range(6)) == 10
    assert sum(counts[i] * e13[i] for i in range(6)) == 5
    assert sum(counts[i] * e5[i] for i in range(6)) == 41
    result.update({"present_deletion_index": present, "count_in_present_order": counts,
        "beta_ascending_power_basis": record(beta), "normalized_type_coefficient": record(b),
        "theta_action_matrix": record(t), "coefficient_gram": record(m), "coefficient_gram_inverse": record(m_inv),
        "cubic_projector_type_core": record(q), "weighted_cubic_core_D": record(d),
        "quadratic_core_C13": record(c13), "quadratic_core_C11": record(c11),
        "weighted_cubic_projector_type_core": record(aq), "upper_cubic_projector_type_core": record(upper_q),
        "projector_diagonal_by_type": {"minus5": list(map(str, e5)), "11": list(map(str, e11)), "13": list(map(str, e13))},
        "zero_projector_type": {"11": [present[i] for i in range(6) if not e11[i]], "13": [present[i] for i in range(6) if not e13[i]]},
        "old_other_branch_exclusion_verified_from_frozen_audit": True})
    pairs = []
    for i in range(6):
        for j in range(i, 6):
            actual = i != j or counts[i] >= 2
            sign_rows = []
            for s in (-1, 1):
                lower = (5 - aq[i][i]) * (5 - aq[j][j]) - (s - aq[i][j]) ** 2
                upper = (13 - upper_q[i][i]) * (13 - upper_q[j][j]) - (-s - upper_q[i][j]) ** 2
                sign_rows.append({"sign": s, "residual_A_determinant": str(lower),
                                  "residual_upper_determinant": str(upper), "permitted": lower >= 0 and upper >= 0})
            residual_zero = ((not e11[i] or not e11[j]) and (not e13[i] or not e13[j]))
            pairs.append({"type_pair": [present[i], present[j]], "distinct_coordinate_pair_present": actual,
                          "sign_test": sign_rows, "permitted_sign": [s["sign"] for s in sign_rows if s["permitted"]],
                          "both_residual_projector_entries_forced_zero": residual_zero,
                          "forced_seidel_entry_if_residual_zero": str(aq[i][j]) if residual_zero else None})
    assert len(pairs) == 21
    obstruction = next(p for p in pairs if p["type_pair"] == [15, 49])
    assert obstruction["distinct_coordinate_pair_present"] and obstruction["both_residual_projector_entries_forced_zero"]
    assert obstruction["forced_seidel_entry_if_residual_zero"] == "0" and counts[1] == 16 and counts[2] == 5
    result["pair"] = pairs
    result["zero_cross_certificate"] = {"type_pair": [49, 15], "positive_occurrence_count": [5, 16],
        "E11_diagonal_at_first_type": str(e11[2]), "E13_diagonal_at_second_type": str(e13[1]),
        "weighted_cubic_cross_entry": str(aq[2][1]),
        "forced_seidel_cross_entry": "0", "permitted_seidel_cross_entry": [-1, 1]}
    variables = symmetry["variable"]
    weights = [F(0)] * len(variables)
    assert len(variables) == 47
    for index, value in symmetry["configuration"]["witness"]:
        assert not weights[index]
        weights[index] = F(value)
    assert all(value >= 0 for value in weights)
    assert all(sum(weight * column[a] for weight, column in zip(weights, symmetry["column_by_variable_index"])) == F(target)
               for a, target in enumerate(symmetry["target"]))
    first = [[F(0) for j in range(6)] for i in range(6)]
    second = [[F(0) for j in range(6)] for i in range(6)]
    pair_lookup = {tuple(p["type_pair"]): p for p in pairs}
    retained_by_pair_bound, rejected_by_pair_bound = [], []
    type0_zero95 = F(0)
    for v, weight in zip(variables, weights):
        i = present.index(v["deletion_index"])
        p = [F(v["signed_sum_pattern_in_allowed_order"][index]) for index in indices]
        assert mm([p], b)[0] == mm([b[i]], t)[0]
        for j in range(6):
            first[i][j] += weight * p[j]
            for k in range(6):
                second[j][k] += weight * p[j] * p[k]
        if v["deletion_index"] == 0 and not p[present.index(95)]:
            type0_zero95 += weight
        failures = []
        for j in range(6):
            capacity = counts[j] - (i == j)
            pair = pair_lookup[tuple(sorted((present[i], present[j])))]
            signs = pair["permitted_sign"]
            if capacity and (not signs or len(signs) == 1 and p[j] != capacity * signs[0]):
                failures.append(present[j])
        (rejected_by_pair_bound if failures else retained_by_pair_bound).append(v["variable_index"])
    assert first == transpose(first)
    l = [[-1, -2, -4], [-1, 0, -1], [-1, -1, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]]
    c = [[F(value, counts[i]) for value in row] for i, row in enumerate(l)]
    assert mm(transpose(b), l) == [[0] * 3 for _ in range(3)]
    g = mm(mm(transpose(c), n), c)
    compression = {}
    for label, matrix, divisor in (("11", add(scale(first, 8), scale(second, -1), scale(n, 65)), 32),
                                    ("13", add(second, scale(first, -6), scale(n, -55)), 36),
                                    ("minus5", add(second, scale(first, -24), scale(n, 143)), 288)):
        value = scale(mm(mm(transpose(c), matrix), c), F(1, divisor))
        compression[label] = {"matrix": record(value), **principal_minor_record(value)}
    assert add(*( [[F(x) for x in row] for row in compression[key]["matrix"]] for key in ("11", "13", "minus5"))) == g
    result["incumbent_pattern_witness_preflight"] = {"old_full_equation_witness_verified": True,
        "pattern_variable_count": 47, "type_aggregate_first_moment": record(first),
        "type_aggregate_second_moment": record(second), "orthogonal_type_basis_C": record(c),
        "orthogonal_type_gram": record(g), "compressed_projector": compression,
        "type0_rows_with_zero_type95_sum": str(type0_zero95),
        "pair_bound_retained_variable_index": retained_by_pair_bound,
        "pair_bound_rejected_variable_index": rejected_by_pair_bound}
    result["source69_remaining_branch_contradiction_verified"] = True
    result["source69_whole_parent_contradiction"] = True
    result["preflight_complete"] = True


try:
    run()
except BudgetExpired:
    result["interrupted_by_cpu_limit"] = True
except Exception as error:
    location = error.__traceback__
    while location.tb_next is not None:
        location = location.tb_next
    result["failure"] = {"type": type(error).__name__, "message": str(error), "line": location.tb_lineno}
finally:
    signal.setitimer(signal.ITIMER_PROF, 0)
signal.signal(signal.SIGPROF, hard_expire)
signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_LIMIT - time.process_time()))
result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
result["process_cpu_seconds_including_import_before_output"] = time.process_time()
with OUTPUT.open("x") as destination:
    json.dump(result, destination, indent=2)
    destination.write("\n")
print(json.dumps({"preflight_complete": result["preflight_complete"], "source69_whole_parent_contradiction": result["source69_whole_parent_contradiction"],
                  "failure": result["failure"], "process_cpu_seconds_including_import_and_output": time.process_time()}))
assert time.process_time() <= CPU_LIMIT
signal.setitimer(signal.ITIMER_PROF, 0)
