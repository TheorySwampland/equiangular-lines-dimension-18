#!/usr/bin/env python3
"""Independent source-280 certificate audit; no producer implementation import.

The process is to be run once after the producer JSON hash is frozen. Its own
rational polynomial Euclid and multiplication-map trace reconstruct all data.
"""

import time
import signal
import resource
import os
import json
import hashlib
from pathlib import Path
from fractions import Fraction as F
from math import gcd, lcm, isqrt


BASE = Path(__file__).resolve().parent
EXPECTED_PRODUCER_JSON = "4d2b0cc5e8aa38bfa0b49cd8d26b748f286330c8a556fc581a5a89818f0f17d9"
PREFIX = "spectral_number_field_pair_support_280_preflight"
OUTPUT = BASE / (PREFIX + "_audit.json")
REPORT = {
    "source_id": 280,
    "audit_complete": False,
    "source_280_excluded_by_verified_certificate": False,
    "working_cpu_limit_seconds_including_import": 1.5,
    "total_cpu_limit_seconds_including_output": 2.0,
    "producer_or_prior_audit_implementation_imported": False,
    "linear_programs_run": False,
    "count_vector_or_global_sign_assignment_search_run": False,
    "mathematical_audit_process_count": 1,
    "verified_input_sha256": {},
    "completed_stage": [],
}


class WorkingDeadline(Exception):
    pass


def expire_work(_signum, _frame):
    raise WorkingDeadline("working process CPU deadline reached")


def expire_total(_signum, _frame):
    os._exit(124)


resource.setrlimit(resource.RLIMIT_CPU, (2, 2))
signal.signal(signal.SIGPROF, expire_work)
signal.setitimer(signal.ITIMER_PROF, max(0.000001, 1.5 - time.process_time()))


def check(condition, reason):
    if not condition:
        raise AssertionError(reason)


def stage(name):
    check(time.process_time() < 1.5, "working deadline")
    REPORT["completed_stage"].append(name)


def read(name, expected=None):
    raw = (BASE / name).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    check(expected is None or digest == expected, "input hash " + name)
    REPORT["verified_input_sha256"][name] = digest
    return json.loads(raw)


def source(data):
    candidates = [row for row in data["candidate"] if row["source_id"] == 280]
    check(len(candidates) == 1, "unique source-280 record")
    return candidates[0]


def trim(poly):
    poly = list(poly)
    while poly and poly[-1] == 0:
        poly.pop()
    return poly


def plus(a, b):
    out = [F(0)] * max(len(a), len(b))
    for i, value in enumerate(a):
        out[i] += value
    for i, value in enumerate(b):
        out[i] += value
    return trim(out)


def times_constant(a, value):
    return trim([entry * value for entry in a])


def times(a, b):
    if not a or not b:
        return []
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, left in enumerate(a):
        for j, right in enumerate(b):
            out[i + j] += left * right
    return trim(out)


def quotient_remainder(a, b):
    check(bool(b), "nonzero divisor")
    residual = trim(a)
    quotient = [F(0)] * max(0, len(a) - len(b) + 1)
    while len(residual) >= len(b):
        degree = len(residual) - len(b)
        coefficient = residual[-1] / b[-1]
        quotient[degree] += coefficient
        for i, value in enumerate(b):
            residual[i + degree] -= coefficient * value
        residual = trim(residual)
    return trim(quotient), residual


def mod(a, modulus):
    return quotient_remainder(a, modulus)[1]


def inverse_mod(a, modulus):
    first, second = modulus, mod(a, modulus)
    u, v = [], [F(1)]
    while second:
        quotient, residual = quotient_remainder(first, second)
        first, second = second, residual
        u, v = v, plus(u, times_constant(times(quotient, v), F(-1)))
    check(len(first) == 1, "coprime minimal derivative and cubic")
    return mod(times_constant(u, 1 / first[0]), modulus)


def compose(poly, linear):
    result = []
    for coefficient in reversed(poly):
        result = plus(times(result, linear), [coefficient])
    return result


def at(poly, point):
    result = F(0)
    for coefficient in reversed(poly):
        result = result * point + coefficient
    return result


def diff(poly):
    return trim([i * coefficient for i, coefficient in enumerate(poly)][1:])


def trace(poly, modulus):
    answer = F(0)
    for i in range(len(modulus) - 1):
        column = mod([F(0)] * i + poly, modulus)
        answer += column[i] if i < len(column) else F(0)
    return answer


def dot(left, right):
    return sum((a * b for a, b in zip(left, right)), F(0))


def mat(values):
    return [[F(value) for value in row] for row in values]


def positive_ldl(matrix):
    size = len(matrix)
    lower = [[F(i == j) for j in range(size)] for i in range(size)]
    diagonal = []
    for i in range(size):
        pivot = matrix[i][i] - sum(lower[i][j] ** 2 * diagonal[j] for j in range(i))
        check(pivot > 0, "positive trace LDL pivot")
        diagonal.append(pivot)
        for k in range(i + 1, size):
            lower[k][i] = (matrix[k][i] - sum(lower[k][j] * lower[i][j] * diagonal[j] for j in range(i))) / pivot
    return diagonal


def verify_producer(producer, rebuilt):
    check(producer["source_id"] == 280, "producer source")
    check(producer["assessment_complete"] and producer["producer_certificate_complete"], "producer completed")
    check("incomplete_reason" not in producer or not producer["incomplete_reason"], "no producer incomplete reason")
    check(producer["complete_sole_leaf_coverage_verified"], "producer sole leaf coverage")
    check(producer["leaf_identity"] == {"norm_joint_class_index": 7, "number_field_class_index": 0, "inherited_projection_identity": rebuilt["identity"]}, "producer full leaf identity")
    for name, digest in producer["verified_input_sha256"].items():
        check(REPORT["verified_input_sha256"].get(name) == digest, "producer input binding " + name)
    check(list(map(F, reversed(producer["minimal_polynomial_descending"]))) == rebuilt["minimal"], "producer minimal polynomial")
    check(list(map(F, reversed(producer["selected_cubic_descending"]))) == rebuilt["cubic"], "producer cubic")
    check(producer["rational_eigenvalue_multiplicity"] == {"-5": 41, "9": 1, "11": 13, "15": 1}, "producer spectrum multiplicities")
    check({root: F(value) for root, value in producer["mprime_at_simple_and_repeated_rational_root"].items()} == {str(root): at(diff(rebuilt["minimal"]), F(root)) for root in (-5, 9, 11, 15)}, "producer rational derivative values")
    check({int(t): list(map(F, value)) for t, value in producer["beta_ascending_by_type"].items()} == rebuilt["beta"], "producer all field square roots")
    check(list(map(F, producer["trace_weight_ascending"])) == rebuilt["weight"], "producer raw field weight")
    check(mat(producer["trace_form"]) == rebuilt["T"] and mat(producer["weighted_trace_form_theta_plus_five"]) == rebuilt["T5"], "producer both trace forms")
    check(producer["simple_rational_eigenvalue_order"] == [9, 15] and producer["squarefree_class_by_eigenvalue"] == {"9": 2, "15": 1}, "producer rational eigenvalue join")
    check({int(root): list(map(F, values)) for root, values in producer["rational_magnitude_by_eigenvalue_in_allowed_order"].items()} == rebuilt["magnitude"], "producer all normalized rational magnitudes")
    check({int(root): F(value) for root, value in producer["rational_projector_normalization_by_eigenvalue"].items()} == rebuilt["norm_squared"], "producer rational normalization")
    for root in (9, 15):
        expected_coefficients = [[8 * rebuilt["magnitude"][root][j] * value for value in rebuilt["beta"][t]] for j, t in enumerate(rebuilt["allowed"])]
        check(mat(producer["cubic_orthogonality_coefficient_by_eigenvalue"][str(root)]) == expected_coefficients, "producer cubic orthogonality coefficients")
    check(list(map(F, producer["mutual_rational_orthogonality_coefficient"])) == [a * b for a, b in zip(rebuilt["magnitude"][9], rebuilt["magnitude"][15])], "producer mutual rational coefficients")
    check(producer["allowed_deletion_index"] == rebuilt["allowed"], "producer all allowed types")
    check(mat(producer["full_count_matrix"]) == rebuilt["count_matrix"], "producer entire count matrix")
    check(list(map(F, producer["full_count_target"])) == rebuilt["count_target"], "producer entire count target")
    certificate = producer["frame_multiplier_certificate"]
    check(list(map(F, certificate["multiplier"])) == rebuilt["multiplier"], "producer compact multiplier")
    check(list(map(F, certificate["column_evaluation_in_allowed_order"])) == rebuilt["column_products"], "producer every compact column product")
    check(F(certificate["target_evaluation"]) == rebuilt["target_product"], "producer compact target product")
    check(certificate["forced_type"] == 742 and F(certificate["forced_count"]) == 2, "producer forced count")
    check(certificate["scaled_frame_row_order"] == [[0, 0], [0, 1], [0, 2], [1, 1], [1, 2], [2, 2]], "producer compact row order")
    augmented = [row + [rhs] for row, rhs in zip(rebuilt["count_matrix"], rebuilt["count_target"])]
    transformation = mat(producer["rref_left_transform"])
    reduced = mat(producer["rref_augmented_matrix"])
    check(len(transformation) == 13 and all(len(row) == 13 for row in transformation), "left transform dimension")
    check(len(reduced) == 13 and all(len(row) == 12 for row in reduced), "reduced matrix dimension")
    for i in range(13):
        for j in range(12):
            check(dot(transformation[i], [augmented[k][j] for k in range(13)]) == reduced[i][j], "complete row transformation")
    pivots = []
    for i, row in enumerate(reduced):
        support = [j for j, value in enumerate(row) if value]
        if support:
            pivot = support[0]
            check(i == len(pivots) and pivot < 11 and row[pivot] == 1, "RREF first pivot")
            check(not pivots or pivot > pivots[-1], "increasing pivots")
            check(all(reduced[k][pivot] == F(k == i) for k in range(13)), "RREF pivot column")
            pivots.append(pivot)
    check(len(pivots) == producer["row_rank"] == 7 and producer["affine_dimension"] == 4, "producer rank and affine dimension")
    check(producer["augmented_rank"] == 7, "producer augmented rank")
    check(producer["pivot_deletion_index"] == [rebuilt["allowed"][j] for j in pivots], "producer pivot types")
    free_types = [249, 711, 874, 933]
    constants = list(map(F, [8, 14, 26, -5, 4, 0, 10, 0, 2, 0, 0]))
    coefficients = mat([[1, -1, 2, 0], [0, 2, 3, 2], [-1, -1, -3, -1], [0, 1, 0, 1], [-1, 0, -3, -1], [1, 0, 0, 0], [0, -2, 0, -2], [0, 1, 0, 0], [0, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    check(producer["affine_free_type_order"] == free_types, "affine free type order")
    check(list(map(F, producer["affine_constant_in_allowed_order"])) == constants, "affine constant")
    check(mat(producer["affine_coefficient_in_allowed_order"]) == coefficients, "affine coefficient")
    for i, row in enumerate(rebuilt["count_matrix"]):
        check(dot(row, constants) == rebuilt["count_target"][i], "affine particular solution")
        for k in range(4):
            check(dot(row, [coefficients[j][k] for j in range(11)]) == 0, "affine nullspace columns")
    for k, t in enumerate(free_types):
        j = rebuilt["allowed"].index(t)
        check(constants[j] == 0 and coefficients[j] == [F(k == ell) for ell in range(4)], "affine free identity block")
    check(set(producer["projector_diagonal_by_type"]) == set(map(str, rebuilt["allowed"])), "producer complete diagonal types")
    for t in rebuilt["allowed"]:
        record = producer["projector_diagonal_by_type"][str(t)]
        check({key: F(value) for key, value in record.items()} == rebuilt["diagonal"][t], "every raw projector diagonal")
    pair_rows = producer["all_unordered_type_pair"]
    expected_pairs = list(rebuilt["kernels"])
    check(len(pair_rows) == 66 and [tuple(row["type_pair"]) for row in pair_rows] == expected_pairs, "producer complete pair order")
    for pair, record in zip(expected_pairs, pair_rows):
        t, u = pair
        i, j = rebuilt["allowed"].index(t), rebuilt["allowed"].index(u)
        g = rebuilt["kernels"][pair]
        product9 = rebuilt["magnitude"][9][i] * rebuilt["magnitude"][9][j]
        product15 = rebuilt["magnitude"][15][i] * rebuilt["magnitude"][15][j]
        check(F(record["cubic_G_entry"]) == g, "producer raw cubic kernel")
        check(F(record["lambda9_magnitude_product"]) == product9 and F(record["lambda15_magnitude_product"]) == product15, "producer magnitude product by eigenvalue")
        check(record["P11_zero_row_pair"] == (rebuilt["diagonal"][t]["P11"] * rebuilt["diagonal"][u]["P11"] == 0), "zero row pair predicate")
        cases = record["local_case"]
        check(len(cases) == 8, "producer eight local cases")
        keyed = {(item["Seidel_sign"], item["lambda9_pair_sign"], item["lambda15_pair_sign"]): item for item in cases}
        check(len(keyed) == 8, "producer distinct local cases")
        for independent in rebuilt["local"][pair]:
            key = independent["s"], independent["r9"], independent["r15"]
            check(key in keyed, "complete local sign coverage")
            case = keyed[key]
            residual = independent["residual"]
            check(F(case["C_entry"]) == F(independent["s"]) - residual, "local C entry")
            check(F(case["sixteen_P11_entry"]) == residual and F(case["squared_residual"]) == residual ** 2, "local residual")
            check(F(case["squared_Cauchy_bound"]) == independent["squared_rhs"], "local Cauchy bound")
            check(case["passes_necessary_pair_test"] == independent["passes"], "local necessary pair decision")
        check(record["any_local_case_passes"] == any(item["passes"] for item in rebuilt["local"][pair]), "pair aggregate")
    check(producer["unordered_pair_count"] == 66 and producer["fixed_local_case_count"] == 528, "producer total local certificate counts")
    check(producer["lambda11_zero_row_type"] == [t for t in rebuilt["allowed"] if rebuilt["diagonal"][t]["P11"] == 0], "producer 11-zero set")
    expected_C_values = sorted({F(item["s"]) - item["residual"] for item in rebuilt["local"][(742, 742)]})
    check(list(map(F, producer["type742_possible_C_entry"])) == expected_C_values, "producer exact C values at repeated 742")
    check(producer["type742_within_type_capacity"] == 1, "producer type742 capacity")
    expected_determinants = [{"Seidel_sign": s, "residual_diagonal": "1", "residual_off_diagonal": str(s - 4), "two_by_two_determinant": str(1 - (s - 4) ** 2)} for s in (-1, 1)]
    check(producer["type742_residual_PSD_certificate"] == expected_determinants, "producer rank-free residual certificate")


try:
    check(len(EXPECTED_PRODUCER_JSON) == 64, "producer must be frozen before execution")
    frame_audit = read("spectral_number_field_projection_frame_extension_audit.json", "e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802")
    frame = read("spectral_number_field_projection_frame_extension.json", frame_audit["verified_input_sha256"]["spectral_number_field_projection_frame_extension.json"])
    rational_audit = read("spectral_rank_one_odd_audit.json", "3c956ae78b189783dba84ca8109ce67d5e0f3718d0e7308eeaf5f606faa8080a")
    rational = read("spectral_rank_one_odd.json", "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e")
    factor_profile = source(read("spectral_resultant_squareclass_profile.json", "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff"))
    parent, audited_parent = source(frame), source(frame_audit)
    rational_parent, rational_audited_parent = source(rational), source(rational_audit)
    ordinary = read(parent["ordinary_record_file"], parent["ordinary_record_sha256"])
    norm_container = read(parent["old_norm_record_file"], parent["old_norm_record_sha256"])
    norm = norm_container["candidate"]
    producer = read(PREFIX + ".json", EXPECTED_PRODUCER_JSON)
    check(frame_audit["audit_complete"] and audited_parent["audit_complete"] and rational_audit["audit_complete"], "frozen audits complete")
    check(parent["complete"] and ordinary["complete"] and norm_container["complete"] and norm["complete"], "frozen source records complete")
    check(audited_parent["complete_feasible_class_coverage_verified"], "complete surviving leaf coverage")
    check(len(parent["branch"]) == len(audited_parent["branch"]) == 1, "sole surviving frame leaf")
    leaf, audited_leaf = parent["branch"][0], audited_parent["branch"][0]
    allowed = leaf["allowed_deletion_index"]
    expected_types = [0, 13, 21, 24, 36, 249, 393, 711, 742, 874, 933]
    check(allowed == expected_types == audited_leaf["allowed_deletion_index"] == parent["retained_union_deletion_index"] == audited_parent["retained_union_deletion_index"], "all eleven types retained")
    check((leaf["norm_joint_class_index"], leaf["number_field_class_index"]) == (7, 0), "source-280 leaf key")
    check((audited_leaf["norm_joint_class_index"], audited_leaf["number_field_class_index"]) == (7, 0), "audited leaf key")
    identity = leaf["inherited_projection_identity"]
    expected_identity = {"inherited_branch_index": 2, "support_case_index": 6, "family": "rank_one", "source_file": "spectral_rank_one_odd.json", "source_sha256": REPORT["verified_input_sha256"]["spectral_rank_one_odd.json"], "projection_joint_class_index": 5}
    check(identity == expected_identity == audited_leaf["inherited_projection_identity"], "full inherited projection identity")
    check(norm["source_id"] == norm_container["source_id"] == 280, "norm source identity")
    norm_joint, inherited = norm["joint_class"][7], norm["inherited_branch"][2]
    check(norm["rationally_feasible_joint_class_index"] == [7] and norm_joint["inherited_branch_index"] == 2, "sole norm leaf and inherited branch")
    check(norm_joint["allowed_deletion_index"] == allowed, "norm leaf type coverage")
    check(inherited["support_case_index"] == 6 and inherited["family"] == "rank_one" and inherited["joint_class_index"] == 5, "support and projection joint class")
    check(inherited["source_file"] == "spectral_rank_one_odd.json" and inherited["source_sha256"] == expected_identity["source_sha256"], "inherited rational source binding")
    check(inherited["ordinary_record_file"] == parent["ordinary_record_file"] and inherited["ordinary_record_sha256"] == parent["ordinary_record_sha256"], "inherited ordinary binding")
    check(rational_parent["record_file"] == rational_audited_parent["record_file"] == parent["ordinary_record_file"], "rational ordinary identity")
    check(rational_parent["record_sha256"] == rational_audited_parent["record_sha256"] == parent["ordinary_record_sha256"], "rational ordinary hash")
    check(len(ordinary["deck"]) == ordinary["deck_size"] == rational_parent["deletion_deck_size"] == 998, "ordinary deck size")
    check(set(allowed) <= set(rational_parent["joint_class"][5]["allowed_deletion_index"]), "full allowed support in rational joint class")
    check(leaf["representative_deletion_index"] == audited_leaf["representative_deletion_index"] == 0, "field reference type")
    stage("all frozen input bindings and complete sole source-280 leaf")

    cubic = list(map(F, [-1786, 463, -38, 1]))
    check(cubic == list(map(F, reversed(parent["factor_polynomial_descending"]))), "selected cubic")
    factors = [record["factor"] for record in norm["factor_profile"]]
    check(len(factors) == 1 and factors[0]["multiplicity"] == 1 and factors[0]["simple"], "simple cubic factor")
    check(factors[0]["polynomial_descending"] == parent["factor_polynomial_descending"], "norm cubic identity")
    check({tuple(record["polynomial_descending"]): record["multiplicity"] for record in factor_profile["factor"]} == {(1, -15): 1, (1, -9): 1, (1, -11): 13, (1, -38, 463, -1786): 1}, "full factor profile multiplicities by polynomial")
    minimal = cubic
    for root in (-5, 9, 11, 15):
        minimal = times(minimal, [F(-root), F(1)])
    for record in (parent, audited_parent, norm, rational_parent, factor_profile):
        check(minimal == list(map(F, reversed(record["minimal_polynomial_descending"]))), "minimal factor product")
    check(ordinary["eleven_multiplicity"] == 13 and rational_parent["simple_integer_eigenvalue"] == [9, 15], "rational multiplicities")
    check(41 + 13 + 1 + 1 + 3 == 59 and -5 * 41 + 11 * 13 + 9 + 15 + 38 == 0, "degree and trace")
    check(25 * 41 + 121 * 13 + 81 + 225 + 38 ** 2 - 2 * 463 == 59 * 58, "second moment")
    minimal_derivative = diff(minimal)
    ordinary_poly = {t: list(map(F, reversed(ordinary["deck"][t]))) for t in allowed}
    h = {t: times_constant(compose(ordinary_poly[t], [F(-11, 2), F(1, 2)]), F(64)) for t in allowed}
    beta = {t: list(map(F, leaf["beta_ascending"][str(t)])) for t in allowed}
    check(set(leaf["beta_ascending"]) == set(map(str, allowed)), "complete beta certificate")
    derivative_inverse = inverse_mod(minimal_derivative, cubic)
    check(mod(times(minimal_derivative, derivative_inverse), cubic) == [F(1)], "independent derivative inverse")
    weight = mod(times(h[0], derivative_inverse), cubic)
    for t in allowed:
        check(len(beta[t]) == 3 and any(beta[t]), "nonzero cubic beta")
        check(mod(times(h[0], times(beta[t], beta[t])), cubic) == mod(h[t], cubic), "field square identity " + str(t))
    moments = [trace([F(0)] * k + weight, cubic) for k in range(6)]
    T = [[moments[i + j] for j in range(3)] for i in range(3)]
    weighted_weight = mod(times(weight, [F(5), F(1)]), cubic)
    T5 = [[trace([F(0)] * (i + j) + weighted_weight, cubic) for j in range(3)] for i in range(3)]
    check(T == mat(leaf["trace_form"]), "raw trace form")
    ldl = positive_ldl(T)
    Tinv = mat(leaf["trace_form_inverse"])
    check(all(dot(T[i], [Tinv[k][j] for k in range(3)]) == F(i == j) for i in range(3) for j in range(3)), "trace inverse")
    stage("raw cubic Euclid, eleven field square identities and multiplication traces")

    target_h = []
    for root, multiplicity in ((-5, 41), (9, 1), (11, 13), (15, 1)):
        quotient, residual = quotient_remainder(minimal, [F(-root), F(1)])
        check(not residual, "rational factor division")
        target_h = plus(target_h, times_constant(quotient, F(multiplicity)))
    quotient, residual = quotient_remainder(minimal, cubic)
    check(not residual, "cubic factor division")
    target_h = plus(target_h, times(quotient, diff(cubic)))
    ordinary_target = list(reversed(times_constant(compose(target_h, [F(11), F(2)]), F(1, 64))))
    check(ordinary_target == list(map(F, ordinary["target"])) == list(map(F, audited_parent["ordinary_target_rebuilt"])), "ordinary target reconstructed from chi derivative")
    coordinates = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]
    scales = [lcm(Tinv[i][j].denominator, *((beta[t][i] * beta[t][j]).denominator for t in allowed)) for i, j in coordinates]
    check(scales == leaf["frame_row_scale"] and coordinates == [tuple(item) for item in leaf["frame_upper_triangle_coordinate"]], "independent frame row normalization")
    frame_matrix = [[scale * beta[t][i] * beta[t][j] for t in allowed] for (i, j), scale in zip(coordinates, scales)]
    frame_target = [scale * Tinv[i][j] for (i, j), scale in zip(coordinates, scales)]
    check([[frame_matrix[i][j] for i in range(6)] for j in range(11)] == mat(leaf["frame_column_by_allowed_index"]), "all frozen frame columns")
    check(frame_target == list(map(F, leaf["frame_target"])), "all frozen frame targets")
    count_matrix = [[F(ordinary["deck"][t][i]) for t in allowed] for i in range(7)] + frame_matrix
    count_target = ordinary_target + frame_target
    witness = {int(t): F(value) for t, value in leaf["configuration"]["witness"]}
    check(all(dot(row, [witness.get(t, F(0)) for t in allowed]) == rhs for row, rhs in zip(count_matrix, count_target)), "frozen witness full count system")
    multiplier = [F(x) for x in [0, -2, -42, -11, -356, -2625]]
    column_products = [dot(multiplier, [row[j] for row in frame_matrix]) for j in range(11)]
    target_product = dot(multiplier, frame_target)
    check(column_products == [F(128 if t == 742 else 0) for t in allowed] and target_product == 256, "direct six-row n742 certificate")
    indicator = {}
    for t in allowed:
        u, v, w = beta[t]
        indicator[t] = (v + 21 * w) * (-u - 11 * v - 125 * w) / 2
        check(indicator[t] == F(t == 742), "hand quadratic indicator")
    left, right = [F(0), F(1), F(21)], [F(-1), F(-11), F(-125)]
    check(sum(left[i] * Tinv[i][j] * right[j] for i in range(3) for j in range(3)) / 2 == 2, "trace inverse indicator target")
    stage("complete thirteen-by-eleven count system and both direct count certificates")

    root_by_value = {row["eigenvalue"]: row for row in rational_parent["root"]}
    check(set(root_by_value) == {9, 15}, "join rank-one data by eigenvalue")
    joint = rational_parent["joint_class"][5]
    squareclass_by_root = dict(zip(rational_parent["simple_integer_eigenvalue"], joint["squarefree_class_by_simple_eigenvalue"]))
    check(squareclass_by_root == {9: 2, 15: 1}, "rational class attached to its eigenvalue")
    magnitude, norm_squared, raw_diagonal = {}, {}, {}
    for root in (9, 15):
        root_record = root_by_value[root]
        derivative_value = at(minimal_derivative, F(root))
        check(F(root_record["minimal_polynomial_derivative"]) == derivative_value, "raw rational derivative")
        check(F(root_record["positive_rank_one_trace"]) == abs(derivative_value), "positive rational projector trace")
        positive_diagonal, unnormalized = [], []
        for t in allowed:
            raw_value = at(h[t], F(root))
            positive = raw_value if derivative_value > 0 else -raw_value
            check(positive == root_record["diagonal"][t] and positive >= 0, "raw rank-one diagonal by root")
            certified_square = positive / squareclass_by_root[root]
            check(certified_square.denominator == 1, "certified rational magnitude square integral")
            magnitude_integer = isqrt(certified_square.numerator)
            check(magnitude_integer ** 2 == certified_square, "certified rational magnitude square")
            positive_diagonal.append(positive)
            unnormalized.append(magnitude_integer)
        common = 0
        for value in unnormalized:
            common = gcd(common, value)
        check(common > 0, "nonzero primitive rational magnitude")
        magnitude[root] = [F(value // common) for value in unnormalized]
        norm_squared[root] = abs(derivative_value) / (squareclass_by_root[root] * common ** 2)
        raw_diagonal[root] = positive_diagonal
    check(magnitude[9] == list(map(F, [0, 1, 0, 0, 2, 2, 1, 0, 1, 3, 2])) and norm_squared[9] == 42, "9-eigenvalue normalized magnitudes")
    check(magnitude[15] == list(map(F, [0, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1])) and norm_squared[15] == 30, "15-eigenvalue normalized magnitudes")
    diagonal, kernels, local = {}, {}, {}
    for j, t in enumerate(allowed):
        pminus5 = at(h[t], F(-5)) / at(minimal_derivative, F(-5))
        p9 = at(h[t], F(9)) / at(minimal_derivative, F(9))
        p11 = at(h[t], F(11)) / at(minimal_derivative, F(11))
        p15 = at(h[t], F(15)) / at(minimal_derivative, F(15))
        pcubic = trace(times(weight, times(beta[t], beta[t])), cubic)
        g = trace(times(weighted_weight, times(beta[t], beta[t])), cubic)
        check(p9 == magnitude[9][j] ** 2 / 42 and p15 == magnitude[15][j] ** 2 / 30, "magnitude projector diagonal")
        check(p11 == -at(ordinary_poly[t], F(0)) / 80, "11 projector endpoint")
        check(min(pminus5, p9, p11, p15, pcubic) >= 0 and g == 5 - 14 * p9 - 16 * p11 - 20 * p15, "raw residual diagonal")
        check(pminus5 + p9 + p11 + p15 + pcubic == 1, "complete projector diagonal partition")
        diagonal[t] = {"P_minus5": pminus5, "P9": p9, "P11": p11, "P15": p15, "P_cubic": pcubic, "G": g}
    triples = [(-1, -1, -1), (-1, -1, 1), (-1, 1, -1), (-1, 1, 1), (1, -1, -1), (1, -1, 1), (1, 1, -1), (1, 1, 1)]
    for i, t in enumerate(allowed):
        for j in range(i, 11):
            u = allowed[j]
            g = trace(times(weighted_weight, times(beta[t], beta[u])), cubic)
            check(g == sum(beta[t][a] * T5[a][b] * beta[u][b] for a in range(3) for b in range(3)), "direct versus trace-form kernel")
            kernels[(t, u)] = g
            records = []
            for s, r9, r15 in triples:
                residual = F(s) - g - magnitude[9][i] * magnitude[9][j] * r9 / 3 - 2 * magnitude[15][i] * magnitude[15][j] * r15 / 3
                rhs = 256 * diagonal[t]["P11"] * diagonal[u]["P11"]
                records.append({"s": s, "r9": r9, "r15": r15, "residual": residual, "squared_rhs": rhs, "passes": residual ** 2 <= rhs})
            local[(t, u)] = records
    check(len(kernels) == 66 and sum(map(len, local.values())) == 528, "all sixty-six pairs and 528 local checks")
    check({key: diagonal[742][key] for key in ("P9", "P11", "P15", "G")} == {"P9": F(1, 42), "P11": F(0), "P15": F(1, 30), "G": F(4)}, "closure exact diagonals")
    check(not any(record["passes"] for record in local[(742, 742)]), "every local state excludes two type-742 coordinates")
    check(all(1 - (F(s) - 4) ** 2 < 0 for s in (-1, 1)), "orientation-free residual two-by-two certificate")
    stage("root-value normalization, every diagonal, sixty-six kernels and 528 local conditions")

    rebuilt = {
        "allowed": allowed, "identity": identity, "minimal": minimal, "cubic": cubic,
        "h": h, "beta": beta, "weight": weight, "T": T, "Tinv": Tinv, "T5": T5,
        "moments": moments, "count_matrix": count_matrix, "count_target": count_target,
        "frame_matrix": frame_matrix, "frame_target": frame_target,
        "multiplier": multiplier, "column_products": column_products,
        "target_product": target_product, "magnitude": magnitude, "norm_squared": norm_squared,
        "diagonal": diagonal, "kernels": kernels, "local": local,
    }
    verify_producer(producer, rebuilt)
    stage("entire frozen producer certificate independently verified")
    REPORT["allowed_deletion_index"] = allowed
    REPORT["complete_sole_leaf_verified"] = True
    REPORT["raw_cubic_derivative_inverse_ascending"] = list(map(str, derivative_inverse))
    REPORT["raw_cubic_trace_weight_ascending"] = list(map(str, weight))
    REPORT["positive_trace_form_ldl_diagonal"] = list(map(str, ldl))
    REPORT["field_square_identity_verified_count"] = 11
    REPORT["count_matrix_dimension"] = [13, 11]
    REPORT["projector_diagonal_type_verified_count"] = 11
    REPORT["kernel_pair_verified_count"] = 66
    REPORT["local_three_sign_condition_verified_count"] = 528
    REPORT["closure_certificate"] = {
        "frame_multiplier": list(map(str, multiplier)),
        "column_products_in_allowed_order": list(map(str, column_products)),
        "target_product": str(target_product),
        "forced_count_type": 742, "forced_count": 2, "necessary_capacity": 1,
        "residual_diagonal": "1", "residual_off_diagonal_by_Seidel_sign": {"-1": "-5", "1": "-3"},
        "residual_two_by_two_determinant_by_Seidel_sign": {"-1": "-24", "1": "-8"},
    }
    REPORT["inherited_premise"] = "The hash-bound frame extension audit establishes the sole surviving complete source-280 leaf. Earlier global spectrum and deletion enumeration are not rerun."
    REPORT["audit_complete"] = True
    REPORT["source_280_excluded_by_verified_certificate"] = True
except Exception as failure:
    REPORT["audit_complete"] = False
    REPORT["source_280_excluded_by_verified_certificate"] = False
    REPORT["failure"] = {"type": type(failure).__name__, "message": str(failure)}
finally:
    signal.setitimer(signal.ITIMER_PROF, 0)
    signal.signal(signal.SIGPROF, expire_total)
    signal.setitimer(signal.ITIMER_PROF, max(0.000001, 2 - time.process_time()))
    REPORT["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    REPORT["cpu_seconds_including_import_before_output"] = round(time.process_time(), 6)
    temporary = OUTPUT.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(REPORT, indent=2) + "\n")
    temporary.replace(OUTPUT)
    after_write = time.process_time()
    digest = hashlib.sha256(OUTPUT.read_bytes()).hexdigest()
    after_hash = time.process_time()
    print(json.dumps({
        "audit_complete": REPORT["audit_complete"],
        "source_280_excluded_by_verified_certificate": REPORT["source_280_excluded_by_verified_certificate"],
        "output_sha256": digest,
        "cpu_seconds_including_import_and_output_write": round(after_write, 6),
        "cpu_seconds_after_output_hash_before_final_completion_line": round(after_hash, 6),
        "failure": REPORT.get("failure"),
    }), flush=True)
