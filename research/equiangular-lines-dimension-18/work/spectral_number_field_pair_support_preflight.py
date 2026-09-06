"""One exact source-120 pair-support preflight; no sign assignment search.

Only the five present types of the sole retained source-120 frame leaf are
evaluated. The 15 actual type pairs retain every rational-root sign product.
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
import json
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = Path(__file__).with_suffix(".json")
assert not OUTPUT.exists(), "The sole preflight result cannot be overwritten"
EXPECTED = {
    "spectral_number_field_cross_factor.json": "d70ed751810d63b4aceed1de5d1a39436235f45dd82b300ee831c0bbaf08072c",
    "spectral_number_field_cross_factor_audit.json": "1e59e4eecc51ba31e47ddc32dc93126313e3d25fad865eb896018b792612e802",
    "spectral_number_field_cross_factor.py": "4e0ef95b3ad1b2d884ee97fd57dc768e982e83f786125dcda1fd200dcc067733",
    "spectral_number_field_cross_factor_audit.py": "3d50166cff3aa59e4f1dc6b229afe9ec286426ec0cfdba72bf6b795bd11a6d72",
    "spectral_number_field_projection_frame_extension.json": "0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7",
    "spectral_number_field_projection_frame_extension_audit.json": "e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802",
}
result = {"preflight_complete": False, "failure": None, "source_id": 120,
          "norm_joint_class_index": 0, "number_field_class_index": 0,
          "scope": "Only source120, its sole retained frame leaf, five present types and all15 actual type pairs",
          "numerical_launch_count": 1, "single_process_single_core": True,
          "cpu_limit_seconds_including_import_and_output": CPU_LIMIT,
          "working_cpu_limit_seconds_including_import": WORK_LIMIT,
          "linear_programs_run": False, "new_square_decision_or_factorization_run": False,
          "sign_assignment_search_run": False, "integer_count_or_graph_search_run": False,
          "other_parent_arithmetic_run": False, "independent_numeric_audit_complete": False,
          "source120_pair_capacity_contradiction_verified": False, "source120_excluded": False,
          "canonical_exclusion_updated": False, "input_sha256": {}}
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
    result = 0
    for coefficient in reversed(poly):
        result = result * value + coefficient
    return result


def count_reduce(columns, target):
    count = len(columns)
    length = len(target)
    coefficients = transpose(columns)
    rows = [[F(x) for x in coefficients[i]] + [F(target[i])] + eye(length)[i]
            for i in range(length)]
    position = 0
    pivot = []
    for j in range(count):
        choices = [i for i in range(position, length) if rows[i][j]]
        if not choices:
            continue
        selected = choices[0]
        rows[position], rows[selected] = rows[selected], rows[position]
        value = rows[position][j]
        rows[position] = [x / value for x in rows[position]]
        for i in range(length):
            if i != position:
                value = rows[i][j]
                rows[i] = [x - value * y for x, y in zip(rows[i], rows[position])]
        pivot.append(j)
        position += 1
    assert all(any(row[:count]) or row[count] == 0 for row in rows)
    assert pivot == list(range(count))
    values = [rows[i][count] for i in range(count)]
    return values, rows


def run():
    for name, expected in EXPECTED.items():
        read(name, expected)
    cross = json.loads(raw["spectral_number_field_cross_factor.json"])
    cross_audit = json.loads(raw["spectral_number_field_cross_factor_audit.json"])
    frame = json.loads(raw["spectral_number_field_projection_frame_extension.json"])
    frame_audit = json.loads(raw["spectral_number_field_projection_frame_extension_audit.json"])
    assert cross["assessment_complete"] and cross_audit["audit_complete"]
    assert frame["assessment_complete"] and frame_audit["audit_complete"] and frame_audit["all_selected_parents_audited"]
    assert cross["producer_sha256"] == EXPECTED["spectral_number_field_cross_factor.py"]
    assert cross_audit["auditor_sha256"] == EXPECTED["spectral_number_field_cross_factor_audit.py"]
    for source in (cross, cross_audit, frame, frame_audit):
        for name, expected in source.get("input_sha256", source.get("verified_input_sha256", {})).items():
            read(name, expected)
    current = cross["orthogonality"]
    checked = cross_audit["source120"]
    parent = next(p for p in frame["candidate"] if p["source_id"] == 120)
    audited_parent = next(p for p in frame_audit["candidate"] if p["source_id"] == 120)
    assert parent["complete"] and audited_parent["audit_complete"]
    assert not parent["excluded"] and not audited_parent["excluded"]
    assert len(parent["branch"]) == len(audited_parent["branch"]) == 1
    branch = parent["branch"][0]
    audited_branch = audited_parent["branch"][0]
    for source in (current, checked, branch, audited_branch):
        assert source["norm_joint_class_index"] == source["number_field_class_index"] == 0
        assert source["inherited_projection_identity"] == branch["inherited_projection_identity"]
    identity = branch["inherited_projection_identity"]
    assert identity == {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one",
                        "source_file": "spectral_rank_one_odd.json",
                        "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
                        "projection_joint_class_index": 0}
    allowed = branch["allowed_deletion_index"]
    assert allowed == audited_branch["allowed_deletion_index"] == current["allowed_deletion_index"] == checked["allowed_deletion_index"] == [0, 11, 26, 71, 215, 295]
    counts = current["unique_count_in_allowed_order"]
    assert counts == checked["unique_count_in_allowed_order"] == [14, 29, 9, 4, 3, 0]
    assert current["count_affine_dimension"] == checked["full_count_system"]["affine_solution_dimension"] == 0
    ordinary = json.loads(read(parent["ordinary_record_file"], parent["ordinary_record_sha256"]))
    columns = [ordinary["deck"][index] + extra for index, extra in zip(allowed, branch["frame_column_by_allowed_index"])]
    target = list(map(F, ordinary["target"])) + list(map(F, branch["frame_target"]))
    assert matrix(columns) == matrix(current["full_ordinary_plus_frame_column_by_allowed_index"])
    assert matrix(columns) == matrix(checked["full_count_column_in_allowed_order"])
    assert target == list(map(F, current["full_ordinary_plus_frame_target"])) == list(map(F, checked["full_count_target"]))
    values, reduced = count_reduce(columns, target)
    assert values == counts and len(target) == 12
    assert all(sum(F(n) * column[j] for n, column in zip(counts, columns)) == value for j, value in enumerate(target))
    index71 = allowed.index(71)
    multiplier = reduced[index71][len(allowed) + 1:]
    assert [sum(a * b for a, b in zip(multiplier, column)) for column in columns] == [int(i == index71) for i in range(len(allowed))]
    assert sum(a * b for a, b in zip(multiplier, target)) == 4
    meta = next(p for p in json.loads(raw["spectral_resultant_squareclass_profile.json"])["candidate"] if p["source_id"] == 120)
    factor = [1, -38, 455, -1658]
    assert {tuple(p["polynomial_descending"]): p["multiplicity"] for p in meta["factor"]} == {(1, -11): 14, (1, -13): 1, tuple(factor): 1}
    assert parent["factor_polynomial_descending"] == current["factor_polynomial_descending"] == checked["factor_polynomial_descending"] == factor
    minimal = polynomial_product(polynomial_product(polynomial_product([5, 1], [-11, 1]), [-13, 1]), factor[::-1])
    assert minimal[::-1] == parent["minimal_polynomial_descending"] == meta["minimal_polynomial_descending"]
    derivative = [i * minimal[i] for i in range(1, len(minimal))]
    assert evaluate(derivative, 13) == 1152 and evaluate(factor[::-1], 13) == 32
    rank_one = next(p for p in json.loads(raw[identity["source_file"]])["candidate"] if p["source_id"] == 120)
    root = next(p for p in rank_one["root"] if p["eigenvalue"] == 13)
    assert root["positive_rank_one_trace"] == root["minimal_polynomial_derivative"] == 1152
    assert rank_one["minimal_polynomial_descending"] == minimal[::-1]
    raw_diagonal = [root["diagonal"][i] for i in allowed]
    assert raw_diagonal == current["rational_projector_diagonal_in_allowed_order"] == checked["diagonal_in_allowed_order"] == [64, 0, 0, 64, 0, 0]
    assert all(i in rank_one["joint_class"][identity["projection_joint_class_index"]]["allowed_deletion_index"] for i in allowed)
    projector13 = [F(value, root["positive_rank_one_trace"]) for value in raw_diagonal]
    beta_all = matrix([branch["beta_ascending"][str(i)] for i in allowed])
    assert beta_all == matrix(current["beta_ascending_in_allowed_order"]) == matrix(checked["beta_in_allowed_order"])
    trace = matrix(branch["trace_form"])
    gram = [[sum(F(n) * b[i] * b[j] for n, b in zip(counts, beta_all)) for j in range(3)] for i in range(3)]
    assert gram == matrix(branch["trace_form_inverse"]) and mm(trace, gram) == eye(3)
    theta_column_action = matrix([[0, 0, 1658], [1, 0, -455], [0, 1, 38]])
    theta_plus5 = [[theta_column_action[i][j] + 5 * int(i == j) for j in range(3)] for i in range(3)]
    weighted_trace = mm(trace, theta_plus5)
    assert weighted_trace == transpose(weighted_trace)
    assert weighted_trace == [[F(v, 1565) for v in row] for row in [[626, 8451, 118001], [8451, 118001, 1676741], [118001, 1676741, 24037461]]]
    present = [i for i, count in zip(allowed, counts) if count]
    indices = [allowed.index(i) for i in present]
    n = [counts[i] for i in indices]
    beta = [beta_all[i] for i in indices]
    p13 = [projector13[i] for i in indices]
    c = mm(mm(beta, weighted_trace), transpose(beta))
    assert c == [[F(v, 5) for v in row] for row in [[2, 1, -3, -2, 1], [1, 3, 1, -1, 3], [-3, 1, 7, 3, 1], [-2, -1, 3, 12, 9], [1, 3, 1, 9, 13]]]
    p11 = [(5 - c[i][i] - 18 * p13[i]) / 16 for i in range(5)]
    assert p11 == [F(9, 40), F(11, 40), F(9, 40), F(1, 10), F(3, 20)]
    assert all(value > 0 for value in p11)
    assert sum(F(count) * value for count, value in zip(n, p11)) == 14
    assert sum(F(count) * value for count, value in zip(n, p13)) == 1
    assert sum(F(n[i]) * c[i][i] for i in range(5)) == 53
    pairs = []
    for i in range(5):
        for j in range(i, 5):
            pair_count = n[i] * n[j] if i != j else n[i] * (n[i] - 1) // 2
            assert pair_count > 0
            supported = bool(p13[i] and p13[j])
            if supported:
                assert p13[i] == p13[j] == F(1, 18)
            cases = []
            for tau in (-1, 1) if supported else (None,):
                for sign in (-1, 1):
                    rational13_term = F(tau) if supported else F(0)
                    residual = F(sign) - c[i][j] - rational13_term
                    margin = 256 * p11[i] * p11[j] - residual ** 2
                    cases.append({"seidel_sign": sign, "relative_sign_product": tau,
                                  "18_times_E13_entry": str(rational13_term),
                                  "16_times_E11_entry": str(residual),
                                  "scaled_PSD_determinant": str(margin), "permitted": margin >= 0})
            pairs.append({"type_pair": [present[i], present[j]], "distinct_coordinate_pair_count": pair_count,
                          "weighted_cubic_entry": str(c[i][j]), "rational13_supported_at_both": supported,
                          "case": cases,
                          "permitted_seidel_sign": sorted({case["seidel_sign"] for case in cases if case["permitted"]}),
                          "permitted_relative_sign_product": sorted({case["relative_sign_product"] for case in cases if case["permitted"]}) if supported else None})
    assert len(pairs) == 15 and sum(len(pair["case"]) for pair in pairs) == 36
    selected = next(pair for pair in pairs if pair["type_pair"] == [71, 71])
    assert selected["permitted_seidel_sign"] == [1] and selected["permitted_relative_sign_product"] == [-1]
    integer_cases = [{"seidel_sign": case["seidel_sign"], "relative_sign_product": case["relative_sign_product"],
                      "integer_residual": 5 * case["seidel_sign"] - 12 - 5 * case["relative_sign_product"],
                      "squared_residual": (5 * case["seidel_sign"] - 12 - 5 * case["relative_sign_product"]) ** 2,
                      "square_bound": 64, "permitted": case["permitted"]} for case in selected["case"]]
    assert all(row["permitted"] is (row["squared_residual"] <= row["square_bound"]) for row in integer_cases)
    result.update({"inherited_projection_identity": identity, "all_retained_source120_frame_leaves_covered": True,
        "allowed_deletion_index": allowed, "unique_count_in_allowed_order": counts,
        "full_count_coefficient_rank": 6, "full_count_augmented_rank": 6, "full_count_affine_dimension": 0,
        "full_count_column_by_allowed_index": columns, "full_count_target": list(map(str, target)),
        "count71_certificate": {"row_multiplier": list(map(str, multiplier)), "column_evaluation": [int(i == index71) for i in range(6)], "target_evaluation": "4"},
        "present_deletion_index": present, "present_count": n, "absent_deletion_index": [295],
        "factor_polynomial_descending": factor, "minimal_polynomial_descending": minimal[::-1],
        "characteristic_factor_multiplicity": {"x+5": 41, "x-11": 14, "x-13": 1, "q": 1},
        "beta_ascending_in_allowed_order": record(beta_all), "frozen_trace_form": record(trace),
        "count_gram_equals_frozen_trace_form_inverse": True, "theta_column_action": record(theta_column_action),
        "weighted_trace_form": record(weighted_trace), "weighted_cubic_kernel_in_present_order": record(c),
        "rank_one_positive_trace": root["positive_rank_one_trace"], "rank_one_unnormalized_diagonal_in_allowed_order": raw_diagonal,
        "E13_diagonal_in_present_order": list(map(str, p13)), "E11_diagonal_in_present_order": list(map(str, p11)),
        "E11_zero_diagonal_present_type": [], "pair": pairs, "actual_type_pair_count": 15, "local_sign_case_count": 36,
        "type71_integer_PSD_case": integer_cases,
        "capacity_certificate": {"deletion_index": 71, "required_occurrence_count": counts[index71],
                                 "permitted_pair_relative_sign_product": [-1], "relative_sign_alphabet": [-1, 1],
                                 "maximum_compatible_occurrence_count": 2,
                                 "justification": "Three vertices with two signs contain a same-sign pair, whose sign product +1 is forbidden",
                                 "uses_prior_zero_signed_sum": False},
        "source120_pair_capacity_contradiction_verified": True, "source120_excluded": True, "preflight_complete": True})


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
print(json.dumps({"preflight_complete": result["preflight_complete"], "source120_excluded": result["source120_excluded"],
                  "failure": result["failure"], "process_cpu_seconds_including_import_and_output": time.process_time()}))
assert time.process_time() <= CPU_LIMIT
signal.setitimer(signal.ITIMER_PROF, 0)
