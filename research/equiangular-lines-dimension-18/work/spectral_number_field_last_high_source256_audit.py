#!/usr/bin/env python3
"""Independent exact audit of the sole source-256 projection-frame leaf.

Uses its own rational polynomial Euclidean arithmetic and multiplication traces.
No producer, prior audit implementation, numerical algebra package, or solver is
imported. One process has a 1.5-second computation deadline and a 2-second total
CPU limit, measured from process creation so imports are included.
"""

import time
import signal
import resource
import json
import hashlib
import os
from pathlib import Path
from fractions import Fraction as F
from math import lcm


COMPUTATION_LIMIT = 1.5
TOTAL_LIMIT = 2.0
ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "spectral_number_field_last_high_source256_audit.json"
result = {
    "source_id": 256,
    "audit_complete": False,
    "source_256_excluded_by_verified_certificate": False,
    "computation_cpu_deadline_seconds_including_import": COMPUTATION_LIMIT,
    "total_cpu_limit_seconds_including_output": TOTAL_LIMIT,
    "producer_or_prior_audit_implementation_imported": False,
    "linear_programs_run": False,
    "count_vector_or_graph_search_run": False,
    "mathematical_process_execution_count": 1,
    "verified_input_sha256": {},
    "completed_stage": [],
}


class ComputationDeadline(Exception):
    pass


def expire_computation(_signal, _frame):
    raise ComputationDeadline("1.5 process CPU seconds reached")


def expire_total(_signal, _frame):
    os._exit(124)


resource.setrlimit(resource.RLIMIT_CPU, (2, 2))
signal.signal(signal.SIGPROF, expire_computation)
signal.setitimer(signal.ITIMER_PROF, max(0.000001, COMPUTATION_LIMIT - time.process_time()))


def require(condition, label):
    if not condition:
        raise AssertionError(label)


def stage(label):
    require(time.process_time() < COMPUTATION_LIMIT, "computation deadline")
    result["completed_stage"].append(label)


def read_json(name, expected=None):
    content = (ROOT / name).read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    if expected is not None:
        require(digest == expected, "input hash: " + name)
    result["verified_input_sha256"][name] = digest
    return json.loads(content)


def selected(data):
    rows = [r for r in data["candidate"] if r["source_id"] == 256]
    require(len(rows) == 1, "unique source-256 record")
    return rows[0]


def clean(poly):
    poly = list(poly)
    while poly and not poly[-1]:
        poly.pop()
    return poly


def add(left, right):
    out = [F(0)] * max(len(left), len(right))
    for i, value in enumerate(left):
        out[i] += value
    for i, value in enumerate(right):
        out[i] += value
    return clean(out)


def scale(poly, factor):
    return clean([factor * value for value in poly])


def multiply(left, right):
    if not left or not right:
        return []
    out = [F(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            out[i + j] += a * b
    return clean(out)


def divide(dividend, divisor):
    require(bool(divisor), "nonzero polynomial divisor")
    remainder = clean(dividend)
    quotient = [F(0)] * max(0, len(remainder) - len(divisor) + 1)
    while len(remainder) >= len(divisor):
        degree = len(remainder) - len(divisor)
        coefficient = remainder[-1] / divisor[-1]
        quotient[degree] += coefficient
        for i, value in enumerate(divisor):
            remainder[i + degree] -= coefficient * value
        remainder = clean(remainder)
    return clean(quotient), remainder


def remainder(poly, modulus):
    return divide(poly, modulus)[1]


def inverse_modulo(poly, modulus):
    first, second = modulus, remainder(poly, modulus)
    coefficient_first, coefficient_second = [], [F(1)]
    while second:
        quotient, residual = divide(first, second)
        first, second = second, residual
        coefficient_first, coefficient_second = coefficient_second, add(
            coefficient_first, scale(multiply(quotient, coefficient_second), F(-1))
        )
    require(len(first) == 1, "coprime derivative and quartic")
    return remainder(scale(coefficient_first, 1 / first[0]), modulus)


def substitute(poly, linear):
    value = []
    for coefficient in reversed(poly):
        value = add(multiply(value, linear), [coefficient])
    return value


def evaluate(poly, point):
    value = F(0)
    for coefficient in reversed(poly):
        value = value * point + coefficient
    return value


def derivative(poly):
    return clean([i * value for i, value in enumerate(poly)][1:])


def multiplication_trace(poly, modulus):
    dimension = len(modulus) - 1
    total = F(0)
    for i in range(dimension):
        column = remainder([F(0)] * i + poly, modulus)
        total += column[i] if i < len(column) else F(0)
    return total


def matrix(values):
    return [[F(v) for v in row] for row in values]


def strings(values):
    return [str(v) for v in values]


def dot(left, right):
    return sum((a * b for a, b in zip(left, right)), F(0))


def positive_ldl(mat):
    size = len(mat)
    lower = [[F(i == j) for j in range(size)] for i in range(size)]
    diagonal = []
    for i in range(size):
        pivot = mat[i][i] - sum(lower[i][k] ** 2 * diagonal[k] for k in range(i))
        require(pivot > 0, "positive trace form LDL pivot")
        diagonal.append(pivot)
        for j in range(i + 1, size):
            lower[j][i] = (
                mat[j][i] - sum(lower[j][k] * lower[i][k] * diagonal[k] for k in range(i))
            ) / pivot
    return diagonal


try:
    frozen_name = "spectral_number_field_projection_frame.json"
    prior_name = "spectral_number_field_projection_frame_audit.json"
    profile_name = "spectral_resultant_squareclass_profile.json"
    preflight_name = "spectral_number_field_last_high_source256_preflight.json"
    prior = read_json(prior_name, "3aa5acfb600da8d740b5bf37764c9242260edeb30f564a4ab08cde7e16755e63")
    frame = read_json(frozen_name, prior["verified_input_sha256"][frozen_name])
    profile = read_json(profile_name, prior["verified_input_sha256"][profile_name])
    preflight = read_json(preflight_name)
    parent, old, factor_record = selected(frame), selected(prior), selected(profile)
    ordinary_name = parent["ordinary_record_file"]
    ordinary = read_json(ordinary_name, parent["ordinary_record_sha256"])
    producer_name = "spectral_number_field_last_high_source256_preflight.py"
    producer_digest = hashlib.sha256((ROOT / producer_name).read_bytes()).hexdigest()
    require(producer_digest == preflight["producer_sha256"], "preflight producer hash")
    result["verified_input_sha256"][producer_name] = producer_digest
    for name, expected in preflight["verified_input_sha256"].items():
        require(result["verified_input_sha256"].get(name) == expected, "preflight input binding: " + name)
    require(prior["audit_complete"] and old["audit_complete"], "prior audit completion")
    require(parent["complete"] and ordinary["complete"], "frozen parent and ordinary completion")
    require(old["complete_feasible_class_coverage_verified"], "prior complete leaf coverage")
    require(len(parent["branch"]) == len(old["branch"]) == 1, "sole leaf")
    branch, old_branch = parent["branch"][0], old["branch"][0]
    allowed = branch["allowed_deletion_index"]
    require(len(allowed) == len(set(allowed)) == 22, "22 distinct allowed types")
    require(allowed == sorted(allowed), "type order")
    require(allowed == old_branch["allowed_deletion_index"] == old["retained_union_deletion_index"], "complete type agreement")
    require(allowed == preflight["allowed_deletion_index"], "preflight complete type coverage")
    require((branch["old_joint_class_index"], branch["number_field_class_index"]) == (0, 0), "leaf key")
    require((old_branch["old_joint_class_index"], old_branch["number_field_class_index"]) == (0, 0), "audited leaf key")
    require(branch["representative_deletion_index"] == old_branch["representative_deletion_index"] == 0, "reference type")
    require(len(ordinary["deck"]) == ordinary["deck_size"] == 1465, "ordinary deck size")
    require(parent["ordinary_record_sha256"] == prior["verified_input_sha256"][ordinary_name], "prior ordinary hash")
    require(factor_record["ordinary_record_file"] == ordinary_name, "profile ordinary path")
    require(factor_record["ordinary_record_sha256"] == parent["ordinary_record_sha256"], "profile ordinary hash")
    require(preflight["assessment_complete"] and preflight["complete_old_leaf_coverage_verified"], "producer completion")
    stage("input hashes and sole complete 22-type leaf")

    quartic = list(map(F, reversed(parent["factor_polynomial_descending"])))
    require(quartic == list(map(F, [15506, -5853, 801, -47, 1])), "selected quartic")
    minimal = multiply(multiply(multiply(quartic, [F(5), F(1)]), [F(-11), F(1)]), [F(-13), F(1)])
    require(minimal == list(map(F, reversed(parent["minimal_polynomial_descending"]))), "minimal product")
    for source in (old, factor_record, preflight):
        require(minimal == list(map(F, reversed(source["minimal_polynomial_descending"]))), "minimal agreement")
    require(preflight["selected_factor_descending"] == parent["factor_polynomial_descending"], "preflight factor")
    expected_factors = {(-13, 1): 2, (-11, 1): 12, tuple(quartic): 1}
    actual_factors = {tuple(reversed(r["polynomial_descending"])): r["multiplicity"] for r in factor_record["factor"]}
    require(actual_factors == expected_factors, "factor multiplicities")
    require(41 + 12 + 2 + 4 == 59 and -5 * 41 + 11 * 12 + 13 * 2 + 47 == 0, "degree and trace")
    require(25 * 41 + 121 * 12 + 169 * 2 + 47 ** 2 - 2 * 801 == 59 * 58, "second moment")
    require(preflight["repeated_eigenvalue_multiplicity"] == {"-5": 41, "11": 12, "13": 2}, "residual ranks")
    ordinary_poly = {t: list(map(F, reversed(ordinary["deck"][t]))) for t in allowed}
    h = {t: scale(substitute(ordinary_poly[t], [F(-11, 2), F(1, 2)]), F(64)) for t in allowed}
    require(all(all(c.denominator == 1 for c in poly) for poly in h.values()), "integral h reconstruction")
    minimal_derivative = derivative(minimal)
    derivative_inverse = inverse_modulo(minimal_derivative, quartic)
    require(remainder(multiply(minimal_derivative, derivative_inverse), quartic) == [F(1)], "derivative inverse identity")
    weight = remainder(multiply(h[0], derivative_inverse), quartic)
    beta = {t: list(map(F, branch["beta_ascending"][str(t)])) for t in allowed}
    require(set(branch["beta_ascending"]) == set(map(str, allowed)), "complete beta dictionary")
    for t in allowed:
        require(len(beta[t]) == 4 and any(beta[t]), "nonzero quartic beta")
        require(remainder(multiply(h[0], multiply(beta[t], beta[t])), quartic) == remainder(h[t], quartic), "square identity type " + str(t))
    moments = [multiplication_trace([F(0)] * k + weight, quartic) for k in range(8)]
    trace_form = [[moments[i + j] for j in range(4)] for i in range(4)]
    weighted_weight = remainder(multiply(weight, [F(5), F(1)]), quartic)
    weighted_form = [[multiplication_trace([F(0)] * (i + j) + weighted_weight, quartic) for j in range(4)] for i in range(4)]
    require(trace_form == matrix(branch["trace_form"]) == matrix(preflight["trace_form"]), "raw trace form reconstruction")
    require(moments == list(map(F, preflight["trace_moment_0_through_7"])), "all eight raw trace moments")
    require(weighted_form == matrix(preflight["weighted_trace_form_theta_plus_five"]), "raw weighted trace form")
    ldl = positive_ldl(trace_form)
    inverse = matrix(branch["trace_form_inverse"])
    require(all(dot(trace_form[i], [inverse[k][j] for k in range(4)]) == F(i == j) for i in range(4) for j in range(4)), "trace inverse identity")
    result["raw_derivative_inverse_mod_quartic_ascending"] = strings(derivative_inverse)
    result["raw_trace_weight_ascending"] = strings(weight)
    result["positive_trace_form_ldl_diagonal"] = strings(ldl)
    stage("raw h, derivative inverse, 22 field square identities, trace and weighted form")

    target_h = []
    for eigenvalue, multiplicity in ((-5, 41), (11, 12), (13, 2)):
        quotient, rest = divide(minimal, [F(-eigenvalue), F(1)])
        require(not rest, "rational factor division")
        target_h = add(target_h, scale(quotient, F(multiplicity)))
    rational_product, rest = divide(minimal, quartic)
    require(not rest, "quartic factor division")
    target_h = add(target_h, multiply(rational_product, derivative(quartic)))
    ordinary_target = list(reversed(scale(substitute(target_h, [F(11), F(2)]), F(1, 64))))
    require(ordinary_target == list(map(F, ordinary["target"])), "ordinary target from chi derivative")
    coordinates = [(i, j) for i in range(4) for j in range(i, 4)]
    scales = [lcm(inverse[i][j].denominator, *( (beta[t][i] * beta[t][j]).denominator for t in allowed)) for i, j in coordinates]
    require(coordinates == [tuple(row) for row in branch["frame_upper_triangle_coordinate"]], "frame coordinate order")
    require(scales == branch["frame_row_scale"], "independent frame denominator scales")
    mat = [[F(ordinary["deck"][t][i]) for t in allowed] for i in range(7)]
    target = ordinary_target[:]
    for (i, j), multiplier in zip(coordinates, scales):
        mat.append([multiplier * beta[t][i] * beta[t][j] for t in allowed])
        target.append(multiplier * inverse[i][j])
    require(mat == matrix(preflight["full_count_matrix"]), "full 17-by-22 matrix")
    require(target == list(map(F, preflight["full_count_target"])), "full target")
    require(target[7:] == list(map(F, branch["frame_target"])), "frozen frame target")
    require([[mat[i][j] for i in range(7, 17)] for j in range(22)] == matrix(branch["frame_column_by_allowed_index"]), "frozen frame columns")
    witness = {int(t): F(value) for t, value in branch["configuration"]["witness"]}
    require(all(value >= 0 for value in witness.values()), "witness nonnegative")
    require({str(t): str(value) for t, value in witness.items()} == preflight["stored_witness_verified"], "witness record")
    require(all(dot(row, [witness.get(t, F(0)) for t in allowed]) == rhs for row, rhs in zip(mat, target)), "witness all count equations")
    stage("complete count matrix and target reconstructed from ordinary and frame data")

    augmented = [row + [rhs] for row, rhs in zip(mat, target)]
    transform = matrix(preflight["rref_left_transform"])
    reduced = matrix(preflight["rref_augmented_matrix"])
    require(len(transform) == 17 and all(len(row) == 17 for row in transform), "left transform dimension")
    require(len(reduced) == 17 and all(len(row) == 23 for row in reduced), "RREF dimension")
    for i in range(17):
        for j in range(23):
            require(dot(transform[i], [augmented[k][j] for k in range(17)]) == reduced[i][j], "left transform certificate")
    pivots = []
    for i, row in enumerate(reduced):
        support = [j for j, value in enumerate(row) if value]
        if support:
            require(i == len(pivots), "nonzero RREF rows first")
            pivot = support[0]
            require(pivot < 22 and row[pivot] == 1, "RREF count pivot")
            require(not pivots or pivot > pivots[-1], "increasing RREF pivots")
            require(all(reduced[k][pivot] == F(k == i) for k in range(17)), "RREF pivot unit column")
            pivots.append(pivot)
    free = [j for j in range(22) if j not in pivots]
    require(len(pivots) == 11 and len(free) == 11, "RREF rank and free dimension")
    require(preflight["row_rank"] == preflight["augmented_row_rank"] == preflight["affine_dimension"] == 11, "reported rank")
    require(preflight["pivot_deletion_index"] == [allowed[j] for j in pivots], "pivot types")
    require(preflight["free_deletion_index"] == [allowed[j] for j in free], "free types")
    expression = preflight["count_affine_expression"]
    require(set(expression) == set(map(str, allowed)), "affine expression coverage")
    constants = []
    kernel = []
    free_types = [allowed[j] for j in free]
    for t in allowed:
        item = expression[str(t)]
        coefficients = item["coefficient_by_free_type"]
        require(set(coefficients) <= set(map(str, free_types)), "only free coordinates in affine expression")
        constants.append(F(item["constant"]))
        kernel.append([F(coefficients.get(str(u), 0)) for u in free_types])
    for k, j in enumerate(free):
        require(constants[j] == 0 and kernel[j] == [F(k == ell) for ell in range(11)], "free-coordinate identity block")
    for i, row in enumerate(mat):
        require(dot(row, constants) == target[i], "affine particular solution")
        for ell in range(11):
            require(dot(row, [kernel[j][ell] for j in range(22)]) == 0, "eleven independent kernel columns")
    for i, row in enumerate(reduced[:11]):
        j = pivots[i]
        require(constants[j] == row[-1], "affine constant from RREF")
        require(kernel[j] == [-row[k] for k in free], "affine coefficients from RREF")
    result["rank_certificate"] = {"row_rank": 11, "augmented_row_rank": 11, "affine_dimension": 11, "left_transform_verified": True, "independent_free_kernel_columns_verified": 11}
    stage("full left transform, RREF structure and complete affine parametrization")

    diagonal = {}
    for t in allowed:
        a = evaluate(h[t], F(11)) / evaluate(minimal_derivative, F(11))
        b = evaluate(h[t], F(13)) / evaluate(minimal_derivative, F(13))
        require(a >= 0 and b >= 0, "nonnegative projector diagonals")
        require(a == -evaluate(ordinary_poly[t], F(0)) / 64, "11 endpoint formula")
        require(b == 2 * evaluate(ordinary_poly[t], F(1)) / 99, "13 endpoint formula")
        g = multiplication_trace(multiply(weighted_weight, multiply(beta[t], beta[t])), quartic)
        require(g == 5 - 16 * a - 18 * b, "weighted diagonal residual identity")
        diagonal[t] = (a, b, g)
        require(preflight["projector_diagonal_by_type"][str(t)] == {"P11": str(a), "P13": str(b), "G": str(g)}, "diagonal certificate")
    zero11 = [t for t in allowed if diagonal[t][0] == 0]
    zero13 = [t for t in allowed if diagonal[t][1] == 0]
    require(zero11 == preflight["P11_zero_row_type"] and zero13 == preflight["P13_zero_row_type"], "zero projector row sets")
    pair_records = preflight["all_unordered_type_pair"]
    expected_pairs = [(t, u) for i, t in enumerate(allowed) for u in allowed[i:]]
    require(len(pair_records) == preflight["all_pair_count"] == 253, "all unordered pair count")
    require([tuple(row["type_pair"]) for row in pair_records] == expected_pairs, "complete unordered pair coverage")
    computed_pairs = {}
    incompatibility = []
    for pair, reported in zip(expected_pairs, pair_records):
        t, u = pair
        g = multiplication_trace(multiply(weighted_weight, multiply(beta[t], beta[u])), quartic)
        require(g == sum(beta[t][i] * weighted_form[i][j] * beta[u][j] for i in range(4) for j in range(4)), "direct versus bilinear kernel")
        a, b = diagonal[t][:2]
        c, d = diagonal[u][:2]
        term11, term13 = 256 * a * c, 324 * b * d
        squared_rhs = 4 * term11 * term13
        tests = []
        permitted = []
        for sign in (-1, 1):
            left = (sign - g) ** 2 - term11 - term13
            passes = left <= 0 or left ** 2 <= squared_rhs
            tests.append({"sign": sign, "L": str(left), "squared_rhs": str(squared_rhs), "passes_necessary_Cauchy": passes})
            if passes:
                permitted.append(sign)
        rebuilt = {"type_pair": list(pair), "G_entry": str(g), "permitted_by_necessary_Cauchy": permitted, "sign_test": tests}
        require(reported == rebuilt, "complete pair certificate " + str(pair))
        computed_pairs[pair] = rebuilt
        if not permitted:
            incompatibility.append({"type_pair": list(pair), "consequence": "count <= 1" if t == u else "cannot both occur"})
    require(incompatibility == preflight["necessary_pair_incompatibility"], "all pair obstruction records")
    required_pairs = sorted({tuple(sorted((t, u))) for t in zero11 for u in zero13})
    require(len(required_pairs) == 16, "16 complementary zero-row pairs")
    require(preflight["required_zero_residual_pair"] == [computed_pairs[pair] for pair in required_pairs], "all required pair records")
    result["raw_projector_diagonal_verified_count"] = 22
    result["raw_weighted_kernel_verified_pair_count"] = 253
    result["exact_Cauchy_sign_certificate_verified_count"] = 506
    result["complementary_zero_row_pair_verified_count"] = 16
    stage("raw diagonal reconstruction and every weighted-kernel and Cauchy pair certificate")

    fixed_triples = [(-1, -1, -1), (-1, -1, 1), (-1, 1, -1), (-1, 1, 1), (1, -1, -1), (1, -1, 1), (1, 1, -1), (1, 1, 1)]
    capacity = {}
    fixed_triple_count = 0
    for t in allowed:
        a, b, g = diagonal[t]
        real_bound = F(4) / (g - 1) if g > 1 else None
        upper = min(59, 15, real_bound.numerator // real_bound.denominator) if real_bound is not None else 59
        record = preflight["within_type_capacity"][str(t)]
        require(record["P11_diagonal"] == str(a) and record["P13_diagonal"] == str(b) and record["G_diagonal"] == str(g), "capacity input values")
        require(record["all_ones_real_count_bound"] == (str(real_bound) if real_bound is not None else None), "all-ones real bound")
        if t in (40, 182):
            require(a == 0 and b == F(2, 11) and g == F(19, 11), "rank-two special inputs")
            inner = {sign: (sign - g) / (18 * b) for sign in (-1, 1)}
            require(record["normalized_P13_pair_inner_product"] == {str(sign): str(value) for sign, value in inner.items()}, "rank-two normalized inner products")
            certificates = []
            for signs in fixed_triples:
                x, y, z = (inner[s] for s in signs)
                determinant = 1 + 2 * x * y * z - x * x - y * y - z * z
                require(determinant != 0, "rank-two triple fails rank")
                certificates.append({"three_Seidel_pair_signs": list(signs), "normalized_Gram_determinant": str(determinant), "fails_PSD": determinant < 0, "fails_rank_at_most_2": determinant != 0})
                fixed_triple_count += 1
            require(record["rank_two_triple_certificate"] == certificates, "all fixed triple certificates")
            upper = min(upper, 2)
        require(record["upper_bound"] == upper, "necessary integer capacity type " + str(t))
        capacity[t] = upper
    require(set(preflight["within_type_capacity"]) == set(map(str, allowed)), "full capacity coverage")
    violations = [{"type": t, "witness_count": str(witness[t]), "upper_bound": capacity[t]} for t in allowed if witness.get(t, F(0)) > capacity[t]]
    require(violations == preflight["stored_witness_capacity_violation"], "witness capacity violations")
    result["within_type_capacity_verified_count"] = 22
    result["fixed_rank_two_triple_certificate_verified_count"] = fixed_triple_count
    stage("all capacities and sixteen fixed rank-two triple certificates")

    closure_vector = [F({33: 1, 182: -1, 522: 1, 550: 1, 1331: 1}.get(t, 0)) for t in allowed]
    closure_row = pivots.index(allowed.index(33))
    require(reduced[closure_row] == closure_vector + [F(10)], "complete closure count identity")
    require(capacity[33] == 8 and all(capacity[t] == 1 for t in (522, 550, 1331)), "closure capacities")
    require(diagonal[33][1] == 0 and diagonal[550][0] == diagonal[1331][0] == 0, "closure complementary zero rows")
    require(computed_pairs[(33, 550)]["G_entry"] == "2" and computed_pairs[(33, 1331)]["G_entry"] == "0", "closure exact kernel entries")
    require(not computed_pairs[(33, 550)]["permitted_by_necessary_Cauchy"] and not computed_pairs[(33, 1331)]["permitted_by_necessary_Cauchy"], "closure pair obstruction")
    require(10 - sum(capacity[t] for t in (522, 550, 1331)) == 7 > 0, "type 33 forced present")
    require(capacity[33] + capacity[522] == 9 < 10, "final strict contradiction")
    result["closure_certificate"] = {
        "identity_coefficient_by_type": {"33": "1", "182": "-1", "522": "1", "550": "1", "1331": "1"},
        "identity_target": "10",
        "identity_left_multiplier_on_full_17_count_rows": strings(transform[closure_row]),
        "required_capacity": {str(t): capacity[t] for t in (33, 522, 550, 1331)},
        "required_zero_residual_kernel": {"33,550": "2", "33,1331": "0"},
        "forced_present_type": 33,
        "forced_present_lower_bound": 7,
        "consequently_absent_type": [550, 1331],
        "final_count_identity_left_side_upper_bound": 9,
        "final_count_identity_target": 10,
        "proof": "The identity and singleton capacities force n33>=7. Its occurrence forbids 550 and 1331 by complementary zero rows and G=2,0. The identity then gives 10=n33-n182+n522<=8+1=9.",
    }
    result["inherited_premise"] = "The hash-bound prior frame audit establishes the sole complete surviving source-256 field leaf; this audit does not rerun earlier global spectral/deletion enumeration."
    result["complete_old_leaf_coverage_verified"] = True
    result["allowed_deletion_index"] = allowed
    result["source_256_excluded_by_verified_certificate"] = True
    result["audit_complete"] = True
    stage("complete source-256 leaf excluded by the verified count identity and zero-row pair obstruction")
except Exception as error:
    result["audit_complete"] = False
    result["source_256_excluded_by_verified_certificate"] = False
    result["failure"] = {"type": type(error).__name__, "message": str(error)}
finally:
    signal.setitimer(signal.ITIMER_PROF, 0)
    signal.signal(signal.SIGPROF, expire_total)
    signal.setitimer(signal.ITIMER_PROF, max(0.000001, TOTAL_LIMIT - time.process_time()))
    result["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result["cpu_seconds_including_import_before_output"] = round(time.process_time(), 6)
    temporary = OUTPUT.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(result, indent=2) + "\n")
    temporary.replace(OUTPUT)
    after_write = time.process_time()
    output_digest = hashlib.sha256(OUTPUT.read_bytes()).hexdigest()
    after_hash = time.process_time()
    print(json.dumps({
        "audit_complete": result["audit_complete"],
        "source_256_excluded_by_verified_certificate": result["source_256_excluded_by_verified_certificate"],
        "output_sha256": output_digest,
        "cpu_seconds_including_import_and_output_write": round(after_write, 6),
        "cpu_seconds_including_output_hash_before_final_completion_line": round(after_hash, 6),
        "failure": result.get("failure"),
    }), flush=True)
