"""One bounded exact diagnostic for source 146, norm class 3 only.

All 78 potential type pairs and 212 local cases are necessary conditions.
Individual rational-eigenvector signs remain free. No assignments are searched.
"""

import os
import resource
import signal
import time

CPU_LIMIT = 2.0
WORK_LIMIT = 1.5
resource.setrlimit(resource.RLIMIT_CPU, (2, 2))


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
import json
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = Path(__file__).with_suffix(".json")
assert not OUTPUT.exists(), "The sole diagnostic result cannot be overwritten"
EXPECTED = {
    "spectral_number_field_cross_factor.json": "d70ed751810d63b4aceed1de5d1a39436235f45dd82b300ee831c0bbaf08072c",
    "spectral_number_field_cross_factor_audit.json": "1e59e4eecc51ba31e47ddc32dc93126313e3d25fad865eb896018b792612e802",
    "spectral_number_field_projection_frame_extension.json": "0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7",
    "spectral_number_field_projection_frame_extension_audit.json": "e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802",
    "spectral_number_field_cross_factor_preflight.md": "4d1b513e82593b11d2f123b3fa8f723e0cf0bde4c9b11c7864e940a685e2a0e6",
}
result = {
    "preflight_complete": False, "failure": None, "source_id": 146,
    "norm_joint_class_index": 3, "number_field_class_index": 0,
    "scope": "Only source146 norm3; all12 allowed types,78 potential pairs,212 local cases",
    "numerical_launch_count": 1, "single_process_single_core": True,
    "cpu_limit_seconds_including_import_and_output": CPU_LIMIT,
    "working_cpu_limit_seconds_including_import": WORK_LIMIT,
    "linear_programs_run": False, "new_square_decision_or_factorization_run": False,
    "sign_assignment_search_run": False, "integer_count_or_graph_search_run": False,
    "other_parent_arithmetic_run": False, "independent_numeric_audit_complete": False,
    "source146_excluded": False, "canonical_exclusion_updated": False, "input_sha256": {},
}
raw = {}


def read(name, expected):
    if name not in raw:
        raw[name] = (WORK / name).read_bytes()
    assert hashlib.sha256(raw[name]).hexdigest() == expected, name
    assert result["input_sha256"].get(name, expected) == expected
    result["input_sha256"][name] = expected
    return raw[name]


def matrix(a):
    return [list(map(F, row)) for row in a]


def transpose(a):
    return list(map(list, zip(*a)))


def mm(a, b):
    return [[sum(x * y for x, y in zip(row, column)) for column in zip(*b)] for row in a]


def eye(n):
    return [[F(i == j) for j in range(n)] for i in range(n)]


def record(a):
    return [[str(value) for value in row] for row in a]


def polynomial_product(a, b):
    answer = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            answer[i + j] += x * y
    return answer


def evaluate(poly, value):
    answer = F(0)
    for coefficient in reversed(poly):
        answer = answer * value + coefficient
    return answer


def count_reduce(columns, target):
    count = len(columns)
    coefficients = transpose(columns)
    rows = [[F(x) for x in row] + [F(value)] for row, value in zip(coefficients, target)]
    position = 0
    pivot = []
    for j in range(count):
        choices = [i for i in range(position, len(rows)) if rows[i][j]]
        if not choices:
            continue
        selected = choices[0]
        rows[position], rows[selected] = rows[selected], rows[position]
        value = rows[position][j]
        rows[position] = [x / value for x in rows[position]]
        for i in range(len(rows)):
            if i != position:
                value = rows[i][j]
                rows[i] = [x - value * y for x, y in zip(rows[i], rows[position])]
        pivot.append(j)
        position += 1
    assert all(any(row[:count]) or row[count] == 0 for row in rows)
    return pivot, rows


def radical_sum_bound(square, a, b):
    """Exactly test square <= (sqrt(a)+sqrt(b))**2 for nonnegative rationals."""
    assert square >= 0 and a >= 0 and b >= 0
    excess = square - a - b
    return excess <= 0 or excess * excess <= 4 * a * b


def run():
    for name, expected in EXPECTED.items():
        read(name, expected)
    cross = json.loads(raw["spectral_number_field_cross_factor.json"])
    cross_audit = json.loads(raw["spectral_number_field_cross_factor_audit.json"])
    frame = json.loads(raw["spectral_number_field_projection_frame_extension.json"])
    frame_audit = json.loads(raw["spectral_number_field_projection_frame_extension_audit.json"])
    assert cross["assessment_complete"] and cross_audit["audit_complete"]
    assert frame["assessment_complete"] and frame_audit["audit_complete"] and frame_audit["all_selected_parents_audited"]
    for source in (cross, cross_audit, frame, frame_audit):
        for name, expected in source.get("input_sha256", source.get("verified_input_sha256", {})).items():
            read(name, expected)
    parent = next(p for p in frame["candidate"] if p["source_id"] == 146)
    audited_parent = next(p for p in frame_audit["candidate"] if p["source_id"] == 146)
    assert parent["complete"] and audited_parent["audit_complete"]
    assert not parent["excluded"] and not audited_parent["excluded"]
    retained = [b for b in parent["branch"] if b["configuration"]["status"] == "rationally feasible"]
    assert [b["norm_joint_class_index"] for b in retained] == [0, 3]
    branch = next(b for b in retained if b["norm_joint_class_index"] == 3)
    audited_branch = next(b for b in audited_parent["branch"] if b["norm_joint_class_index"] == 3)
    identity = branch["inherited_projection_identity"]
    assert identity == audited_branch["inherited_projection_identity"] == {
        "inherited_branch_index": 1, "support_case_index": 2, "family": "rank_one",
        "source_file": "spectral_rank_one_odd.json",
        "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
        "projection_joint_class_index": 1,
    }
    assert branch["number_field_class_index"] == audited_branch["number_field_class_index"] == 0
    allowed = branch["allowed_deletion_index"]
    assert allowed == audited_branch["allowed_deletion_index"] == [0, 2, 3, 10, 12, 16, 25, 29, 44, 101, 110, 132]
    ordinary = json.loads(read(parent["ordinary_record_file"], parent["ordinary_record_sha256"]))
    assert ordinary["complete"] and ordinary["origin"]["original_source_id"] == 146
    columns = [ordinary["deck"][index] + extra for index, extra in zip(allowed, branch["frame_column_by_allowed_index"])]
    target = list(map(F, ordinary["target"])) + list(map(F, branch["frame_target"]))
    assert len(columns) == 12 and len(target) == 13
    pivot, reduced = count_reduce(columns, target)
    assert pivot == [0, 1, 2, 3, 4, 5, 6, 8]
    affine = matrix([
        [20, 0, 1, 2, 2], [10, 1, 0, -1, 1], [2, -1, 0, 0, -1],
        [4, 0, -1, 0, 0], [-4, 1, 1, 1, 2], [16, -1, -1, -2, -2],
        [10, -1, 0, -1, -3], [0, 1, 0, 0, 0], [1, 0, -1, 0, 0],
        [0, 0, 1, 0, 0], [0, 0, 0, 1, 0], [0, 0, 0, 0, 1],
    ])
    assert mm(matrix(transpose(columns)), affine) == [[value, F(0), F(0), F(0), F(0)] for value in target]
    assert [affine[allowed.index(index)][1:] for index in [29, 101, 110, 132]] == eye(4)
    witness = dict(branch["configuration"]["witness"])
    n = [F(witness.get(index, 0)) for index in allowed]
    assert all(value >= 0 for value in n)
    assert [sum(n[i] * F(columns[i][j]) for i in range(12)) for j in range(13)] == target

    meta = next(p for p in json.loads(raw["spectral_resultant_squareclass_profile.json"])["candidate"] if p["source_id"] == 146)
    factor = [1, -32, 329, -1094]
    assert {tuple(p["polynomial_descending"]): p["multiplicity"] for p in meta["factor"]} == {(1, -7): 1, (1, -11): 8, (1, -13): 6, tuple(factor): 1}
    assert parent["factor_polynomial_descending"] == factor
    minimal = factor[::-1]
    for root_value in [-5, 7, 11, 13]:
        minimal = polynomial_product(minimal, [-root_value, 1])
    assert minimal[::-1] == parent["minimal_polynomial_descending"] == meta["minimal_polynomial_descending"]
    derivative = [i * minimal[i] for i in range(1, len(minimal))]
    derivatives = {r: evaluate(derivative, r) for r in [7, 11, 13]}
    assert derivatives == {7: -4608, 11: 2048, 13: -6048}
    projectors = {r: [64 * evaluate(list(reversed(ordinary["deck"][index])), F(r - 11, 2)) / derivatives[r]
                      for index in allowed] for r in [7, 11, 13]}
    assert all(value >= 0 for values in projectors.values() for value in values)
    rank_one = next(p for p in json.loads(raw[identity["source_file"]])["candidate"] if p["source_id"] == 146)
    rational = next(p for p in rank_one["root"] if p["eigenvalue"] == 7)
    assert rational["positive_rank_one_trace"] == 4608 and rational["minimal_polynomial_derivative"] == -4608
    assert rank_one["minimal_polynomial_descending"] == minimal[::-1]
    assert all(i in rank_one["joint_class"][1]["allowed_deletion_index"] for i in allowed)
    amplitude = [0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 2, 2]
    assert [rational["diagonal"][i] for i in allowed] == [128 * a * a for a in amplitude]
    assert projectors[7] == [F(a * a, 36) for a in amplitude]
    beta = matrix([branch["beta_ascending"][str(i)] for i in allowed])
    trace = matrix(branch["trace_form"])
    inverse = matrix(branch["trace_form_inverse"])
    gram = [[sum(n[k] * beta[k][i] * beta[k][j] for k in range(12)) for j in range(3)] for i in range(3)]
    assert gram == inverse and mm(trace, gram) == eye(3)
    theta = matrix([[0, 0, 1094], [1, 0, -329], [0, 1, 32]])
    weighted = mm(trace, [[theta[i][j] + 5 * int(i == j) for j in range(3)] for i in range(3)])
    assert weighted == transpose(weighted)
    assert weighted == [[F(value, 1603) for value in row] for row in
                        [[458, 4351, 43739], [4351, 43739, 469221], [43739, 469221, 5384935]]]
    c = mm(mm(beta, weighted), transpose(beta))
    qdiag = [mm(mm([b], trace), transpose([b]))[0][0] for b in beta]
    diagonal = [16 * projectors[11][i] + 18 * projectors[13][i] for i in range(12)]
    assert [5 - c[i][i] - 12 * projectors[7][i] for i in range(12)] == diagonal
    assert all(qdiag[i] + sum(projectors[r][i] for r in [7, 11, 13]) <= 1 for i in range(12))
    assert [sum(n[i] * projectors[r][i] for i in range(12)) for r in [7, 11, 13]] == [1, 8, 6]
    assert sum(n[i] * qdiag[i] for i in range(12)) == 3

    pairs = []
    for i in range(12):
        for j in range(i, 12):
            supported = bool(amplitude[i] and amplitude[j])
            zero11 = not projectors[11][i] or not projectors[11][j]
            zero13 = not projectors[13][i] or not projectors[13][j]
            cases = []
            for tau in (-1, 1) if supported else (None,):
                for sign in (-1, 1):
                    term = F(tau * amplitude[i] * amplitude[j], 3) if supported else F(0)
                    residual = F(sign) - c[i][j] - term
                    square = residual * residual
                    a = 256 * projectors[11][i] * projectors[11][j]
                    b = 324 * projectors[13][i] * projectors[13][j]
                    combined_margin = diagonal[i] * diagonal[j] - square
                    separate_pass = radical_sum_bound(square, a, b)
                    fixed11 = residual if zero13 else (F(0) if zero11 else None)
                    fixed13 = residual if zero11 else (F(0) if zero13 else None)
                    fixed11_pass = fixed11 is None or fixed11 * fixed11 <= a
                    fixed13_pass = fixed13 is None or fixed13 * fixed13 <= b
                    if zero11 and zero13:
                        fixed11_pass = fixed13_pass = residual == 0
                    permitted = combined_margin >= 0 and separate_pass and fixed11_pass and fixed13_pass
                    cases.append({
                        "seidel_sign": sign, "relative_sign_product": tau,
                        "12_times_E7_entry": str(term), "16E11_plus_18E13_entry": str(residual),
                        "combined_PSD_determinant": str(combined_margin),
                        "separate_Cauchy_squared_term": [str(a), str(b)],
                        "separate_Cauchy_sum_bound_pass": separate_pass,
                        "fixed_16E11_entry": str(fixed11) if fixed11 is not None else None,
                        "fixed_18E13_entry": str(fixed13) if fixed13 is not None else None,
                        "fixed_E11_PSD_pass": fixed11_pass, "fixed_E13_PSD_pass": fixed13_pass,
                        "permitted": permitted,
                    })
            pairs.append({
                "type_pair": [allowed[i], allowed[j]],
                "applies_when": "count at least2" if i == j else "both counts positive",
                "weighted_cubic_entry": str(c[i][j]), "E7_supported_at_both": supported,
                "E11_entry_forced_zero": zero11, "E13_entry_forced_zero": zero13,
                "case": cases,
                "permitted_seidel_sign": sorted({case["seidel_sign"] for case in cases if case["permitted"]}),
                "permitted_relative_sign_product": sorted({case["relative_sign_product"] for case in cases if case["permitted"]}) if supported else None,
            })
    assert len(pairs) == 78 and sum(len(pair["case"]) for pair in pairs) == 212
    capacities = []
    for i, index in enumerate(allowed):
        pair = next(pair for pair in pairs if pair["type_pair"] == [index, index])
        permitted = [case for case in pair["case"] if case["permitted"]]
        entry = {"deletion_index": index, "combined_projector_diagonal": str(diagonal[i]),
                 "E7_supported": bool(amplitude[i]), "whole_type_capacity": None,
                 "capacity_per_individual_sign": None, "maximum_same_sign_offdiagonal": None}
        if not permitted:
            entry.update({"whole_type_capacity": 1, "reason": "No distinct-coordinate local case is permitted"})
        else:
            within = [case for case in permitted if case["relative_sign_product"] == 1] if amplitude[i] else permitted
            if not within:
                cap = 1
                entry["reason"] = "Any pair with the same individual rational-root sign is forbidden"
            else:
                off = max(F(case["16E11_plus_18E13_entry"]) for case in within)
                entry["maximum_same_sign_offdiagonal"] = str(off)
                cap = (1 + diagonal[i] / (-off)).__floor__() if off < 0 else None
                entry["reason"] = "All-ones PSD bound using the maximum permitted offdiagonal" if cap is not None else "No finite capacity from this all-ones bound"
            if amplitude[i]:
                entry["capacity_per_individual_sign"] = cap
                opposite = any(case["relative_sign_product"] == -1 for case in permitted)
                entry["whole_type_capacity"] = (2 * cap if opposite else cap) if cap is not None else None
            else:
                entry["whole_type_capacity"] = cap
        capacities.append(entry)

    i10, i101 = allowed.index(10), allowed.index(101)
    assert projectors[7][i10] == projectors[13][i10] == 0
    assert 16 * projectors[11][i10] == 3 and 16 * projectors[11][i101] == 1
    assert c[i10][i10] == c[i10][i101] == 2
    assert mm(weighted, transpose([beta[i10]])) == [[F(0)], [F(1)], [F(25)]]
    block = matrix([[3, -1, -1, -1], [-1, 3, -1, -1], [-1, -1, 3, -1], [-1, -1, -1, 1]])
    vector = matrix([[1, 1, 1, 3]])
    value = mm(mm(vector, block), transpose(vector))[0][0]
    assert value == -6
    simplex = [[F(4 * int(i == j) - 1) for j in range(4)] for i in range(4)]
    assert all(sum(row) == 0 for row in simplex)
    assert c[i10] == list(map(F, [0, 1, 1, 2, 1, 0, 1, 0, 1, 2, 1, 1]))
    assert next(cap for cap in capacities if cap["deletion_index"] == 132)["whole_type_capacity"] == 1
    assert next(cap for cap in capacities if cap["deletion_index"] == 110)["whole_type_capacity"] <= 4
    pair110 = next(pair for pair in pairs if pair["type_pair"] == [110, 110])
    same110 = [case for case in pair110["case"] if case["permitted"] and case["relative_sign_product"] == 1]
    opposite110 = [case for case in pair110["case"] if case["permitted"] and case["relative_sign_product"] == -1]
    assert [(case["seidel_sign"], 21 * F(case["16E11_plus_18E13_entry"])) for case in same110] == [(1, -40)]
    assert sorted(21 * F(case["16E11_plus_18E13_entry"]) for case in opposite110) == [-26, 16]
    assert 21 * diagonal[allowed.index(110)] == 44
    pair_sum_norm = 2 * (44 - 40)
    pair_sum_cross_base, pair_sum_cross_step = 4 * 16, 16 - (-26)
    residue = pair_sum_cross_base % pair_sum_cross_step
    distance = min(residue, pair_sum_cross_step - residue)
    assert pair_sum_norm == 8 and distance == 20 and distance > pair_sum_norm
    result.update({
        "inherited_projection_identity": identity,
        "norm3_complete_leaf_covered": True,
        "norm0_handling": "Inherited cross-factor exclusion; no norm0 mathematics replayed",
        "allowed_deletion_index": allowed, "full_count_column_by_allowed_index": columns,
        "full_count_target": list(map(str, target)), "full_count_coefficient_rank": 8,
        "full_count_augmented_rank": 8, "full_count_affine_dimension": 4,
        "count_RREF": record(reduced), "count_pivot_column": pivot,
        "count_parameter_deletion_index": [29, 101, 110, 132],
        "count_affine_constant_t_u_v_w": record(affine), "full_affine_parametrization_verified": True,
        "factor_polynomial_descending": factor, "minimal_polynomial_descending": minimal[::-1],
        "characteristic_factor_multiplicity": {"x+5": 41, "x-7": 1, "x-11": 8, "x-13": 6, "q": 1},
        "minimal_derivative_at_rational_root": {str(r): str(value) for r, value in derivatives.items()},
        "E7_diagonal_in_allowed_order": list(map(str, projectors[7])),
        "E11_diagonal_in_allowed_order": list(map(str, projectors[11])),
        "E13_diagonal_in_allowed_order": list(map(str, projectors[13])),
        "E7_relative_amplitude_in_allowed_order": amplitude,
        "E11_zero_diagonal_type": [index for index, value in zip(allowed, projectors[11]) if not value],
        "E13_zero_diagonal_type": [index for index, value in zip(allowed, projectors[13]) if not value],
        "beta_ascending_in_allowed_order": record(beta), "frozen_trace_form": record(trace),
        "theta_column_action": record(theta), "weighted_trace_form": record(weighted),
        "weighted_cubic_kernel_in_allowed_order": record(c), "cubic_projector_diagonal_in_allowed_order": list(map(str, qdiag)),
        "pair": pairs, "potential_type_pair_count": 78, "local_sign_case_count": 212,
        "forbidden_distinct_type_pair": [pair["type_pair"] for pair in pairs if pair["type_pair"][0] != pair["type_pair"][1] and not pair["permitted_seidel_sign"]],
        "same_type_capacity": capacities,
        "type110_stronger_capacity_certificate": {
            "initial_capacity_per_individual_sign": 2,
            "four_vertices_would_have_two_of_each_sign": True,
            "21_times_combined_projector_diagonal": 44,
            "21_times_same_sign_offdiagonal": -40,
            "21_times_opposite_sign_offdiagonal": [-26, 16],
            "same_sign_pair_sum_squared_norm": pair_sum_norm,
            "two_pair_sum_inner_product_affine_integer": [pair_sum_cross_base, -pair_sum_cross_step],
            "Cauchy_absolute_bound": pair_sum_norm, "nearest_congruence_class_absolute_value": distance,
            "maximum_compatible_occurrence_count": 3,
            "justification": "Four vertices force two same-sign pairs; their sum-vector inner product is64-42k, whose absolute value is at least20 but Cauchy permits at most8",
            "enumerates_integer_k_or_sign_assignments": False,
            "theory_review_required": True,
        },
        "type101_absence_certificate": {
            "count_premise": "u=n101 is0or1 and n10=4-u>=3 by the complete count parametrization and nonnegativity",
            "type10_pair_scaled_E11_domain": [-3, -1],
            "antipodal_pair_argument": "A -3 pair has opposite vectors of squared norm3; any third type10 has negative inner product with both, impossible",
            "u1_forced_scaled_E11_principal_block": record(block),
            "negative_quadratic_vector": [1, 1, 1, 3], "negative_quadratic_value": str(value),
            "conclusion": "u=0, n10=4, n44=1",
            "theory_review_required": True,
        },
        "type10_simplex_consequence": {
            "scaled_E11_principal_block": record(simplex), "kernel_vector": [1, 1, 1, 1],
            "weighted_cubic_row_in_allowed_order": list(map(str, c[i10])),
            "all_positive_cross_type": [2, 3, 12, 25, 44, 110, 132],
            "two_positive_two_negative_cross_type": [0, 16, 29],
            "absent_type": [101], "simplex_span_dimension": 3,
            "balanced_pattern_projection_squared_norm": "1",
            "balanced_type_scaled_E11_diagonal": {str(i): str(16 * projectors[11][allowed.index(i)]) for i in [0, 16, 29]},
            "remaining_E11_dimension_at_most": 5,
        },
        "count_cap_necessary_condition": {
            "parameter_domain": "t,u,v,w are nonnegative integer vertex occurrence counts",
            "u": 0, "v_lower": 1, "v_upper": 3, "w_upper": 1,
            "t_plus_w_lower": 1, "t_plus_w_upper": 2,
            "t_plus_v_plus_2w_lower": 4,
            "n0_possible_value": [24, 26, 28], "n2_interval": [8, 11],
            "n16_interval": [7, 11], "n25_interval": [3, 6],
            "n12_interval": [0, 2], "n3_interval": [0, 1],
            "interpretation": "Necessary bounds only; no integer parameter tuple or sign assignment enumerated",
        },
        "preflight_complete": True,
    })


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
print(json.dumps({"preflight_complete": result["preflight_complete"], "source146_excluded": result["source146_excluded"],
                  "failure": result["failure"], "process_cpu_seconds_including_import_and_output": time.process_time()}))
assert time.process_time() <= CPU_LIMIT
signal.setitimer(signal.ITIMER_PROF, 0)
