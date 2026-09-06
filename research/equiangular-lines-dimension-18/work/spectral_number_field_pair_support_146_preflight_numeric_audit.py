"""Independent two-second exact audit of source146 norm3 pair support.

The full count space is rebuilt before rank is proved by integer elimination.
Polynomial Euclid and Newton sums reconstruct the cubic projector. All 78
potential type pairs, 212 local cases, and saved capacity certificates are
checked. A separate later certificate excludes w=1 by exact Cauchy and
cross-factor identities; w=0 and the whole parent remain unresolved.
No producer, prior audit, mathematical package, optimizer, or sign search is
imported or executed. Fresh producer/output SHA256 bindings are mandatory.
"""

import os
import resource
import signal
import time

CPU_LIMIT = 2.0
WORKING_CPU_LIMIT = 1.5
resource.setrlimit(resource.RLIMIT_CPU, (2, 2))


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


def hard_expire(signum, frame):
    os._exit(124)


OLD_HANDLER = signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(0.001, WORKING_CPU_LIMIT - time.process_time()))

import argparse
from fractions import Fraction
import hashlib
import json
from math import gcd, lcm
from pathlib import Path


FROZEN = {
    "spectral_number_field_cross_factor.json": "d70ed751810d63b4aceed1de5d1a39436235f45dd82b300ee831c0bbaf08072c",
    "spectral_number_field_cross_factor_audit.json": "1e59e4eecc51ba31e47ddc32dc93126313e3d25fad865eb896018b792612e802",
    "spectral_number_field_cross_factor.py": "4e0ef95b3ad1b2d884ee97fd57dc768e982e83f786125dcda1fd200dcc067733",
    "spectral_number_field_cross_factor_audit.py": "3d50166cff3aa59e4f1dc6b229afe9ec286426ec0cfdba72bf6b795bd11a6d72",
    "spectral_number_field_projection_frame_extension.json": "0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7",
    "spectral_number_field_projection_frame_extension_audit.json": "e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802",
    "spectral_number_field_projection_frame_extension.py": "8482ff0b887872f3d9273e3b130266b19e06cdfea57dee686ca43772a6e98800",
    "spectral_number_field_projection_frame_extension_audit.py": "18f8e94ea88491db2e26588e929f57567351b7ae01eda05b6792981723c7f228",
    "spectral_rank_one_odd.json": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
    "spectral_rank_one_odd_audit.json": "3c956ae78b189783dba84ca8109ce67d5e0f3718d0e7308eeaf5f606faa8080a",
    "spectral_rank_one_odd.py": "839ef550a6500354edfa53fed791850e9a65d4af45f14c7ef12aa966c2af38fa",
    "spectral_rank_one_odd_audit.py": "16d3154986c03bd5f469d9a8b61b3eacb966dd9cd782fa03fb9643647e257a6c",
}
PRODUCER_NAME = "spectral_number_field_pair_support_146_preflight.py"
PRODUCTION_NAME = "spectral_number_field_pair_support_146_preflight.json"
IDENTITY = [[Fraction(int(i == j)) for j in range(3)] for i in range(3)]


def trim(poly):
    result = list(poly)
    while result and result[-1] == 0:
        result.pop()
    return result


def poly_add(a, b):
    return trim([(a[j] if j < len(a) else 0) + (b[j] if j < len(b) else 0)
                 for j in range(max(len(a), len(b)))])


def poly_scale(a, scalar):
    return trim([scalar * value for value in a])


def poly_multiply(a, b):
    if not a or not b:
        return []
    result = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, left in enumerate(a):
        for j, right in enumerate(b):
            result[i + j] += left * right
    return trim(result)


def poly_divide(a, b):
    assert b and b[-1]
    rest = trim(list(map(Fraction, a)))
    quotient = [Fraction(0)] * max(0, len(rest) - len(b) + 1)
    while rest and len(rest) >= len(b):
        offset, value = len(rest) - len(b), rest[-1] / b[-1]
        quotient[offset] += value
        for j, coefficient in enumerate(b):
            rest[offset + j] -= value * coefficient
        rest = trim(rest)
    return trim(quotient), rest


def residue(a, q):
    return poly_divide(a, q)[1]


def exact_quotient(a, b):
    quotient, rest = poly_divide(a, b)
    assert not rest
    return quotient


def inverse_modulo(a, q):
    previous, current = list(map(Fraction, q)), residue(a, q)
    previous_u, current_u = [], [Fraction(1)]
    while current:
        quotient, rest = poly_divide(previous, current)
        previous, current = current, rest
        previous_u, current_u = current_u, poly_add(previous_u, poly_scale(poly_multiply(quotient, current_u), -1))
    assert len(previous) == 1 and previous[0]
    result = residue(poly_scale(previous_u, Fraction(1) / previous[0]), q)
    assert residue(poly_multiply(a, result), q) == [1]
    return result


def derivative(poly):
    return trim([j * poly[j] for j in range(1, len(poly))])


def evaluate(poly, point):
    result = Fraction(0)
    for value in reversed(poly):
        result = result * point + value
    return result


def affine(poly, shift, multiplier):
    result = []
    for coefficient in reversed(poly):
        result = poly_add(poly_multiply(result, [shift, multiplier]), [coefficient])
    return result


def original_horner(descending):
    assert descending and descending[0] == 1 and all(type(value) is int for value in descending)
    poly = [descending[0]]
    for j, coefficient in enumerate(descending[1:], 1):
        step = [0] * (len(poly) + 1)
        for k, value in enumerate(poly):
            step[k] -= 11 * value
            step[k + 1] += value
        step[0] += 2 ** j * coefficient
        poly = step
    return poly


def newton_sums(q, maximum):
    degree = len(q) - 1
    assert q[-1] == 1
    result = [degree]
    for k in range(1, maximum + 1):
        if k <= degree:
            value = -k * q[degree - k] - sum(q[degree - j] * result[k - j] for j in range(1, k))
        else:
            value = -sum(q[j] * result[k - degree + j] for j in range(degree))
        result.append(value)
    return result


def matrix(values):
    result = [list(map(Fraction, row)) for row in values]
    assert result and result[0] and all(len(row) == len(result[0]) for row in result)
    return result


def transpose(a):
    return [list(row) for row in zip(*a)]


def multiply(a, b):
    assert len(a[0]) == len(b)
    return [[sum(x * y for x, y in zip(row, column)) for column in transpose(b)] for row in a]


def determinant3(a):
    assert len(a) == 3 and all(len(row) == 3 for row in a)
    return (a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1])
            - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
            + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0]))


def inverse3(a):
    determinant = determinant3(a)
    assert determinant
    cofactor = []
    for i in range(3):
        row = []
        for j in range(3):
            minor = [[a[r][c] for c in range(3) if c != j] for r in range(3) if r != i]
            row.append((-1) ** (i + j) * (minor[0][0] * minor[1][1] - minor[0][1] * minor[1][0]))
        cofactor.append(row)
    result = [[value / determinant for value in row] for row in transpose(cofactor)]
    assert multiply(a, result) == multiply(result, a) == IDENTITY
    return result


def record(a):
    return [[str(value) for value in row] for row in a]


def integer_rank(columns):
    rows = transpose(columns)
    assert all(type(value) is int for row in rows for value in row)
    origins = list(range(len(rows)))
    rank, pivot_columns, pivot_values, selected_rows = 0, [], [], []
    for column in range(len(columns)):
        pivot = next((i for i in range(rank, len(rows)) if rows[i][column]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        origins[rank], origins[pivot] = origins[pivot], origins[rank]
        selected_rows.append(origins[rank])
        pivot_values.append(rows[rank][column])
        for i in range(rank + 1, len(rows)):
            if rows[i][column]:
                left, right = rows[rank][column], rows[i][column]
                replacement = [left * a - right * b for a, b in zip(rows[i], rows[rank])]
                common = 0
                for value in replacement:
                    common = gcd(common, value)
                rows[i] = [value // common for value in replacement] if common else replacement
        pivot_columns.append(column)
        rank += 1
    return {"coefficient_rank": rank, "pivot_column": pivot_columns,
            "integer_elimination_pivot": pivot_values, "independent_original_row_index": selected_rows}


def candidate146(document):
    matches = [item for item in document["candidate"] if item["source_id"] == 146]
    assert len(matches) == 1
    return matches[0]


def selected_branch(parent):
    matches = [item for item in parent["branch"] if item["norm_joint_class_index"] == 3
               and item["number_field_class_index"] == 0]
    assert len(matches) == 1
    return matches[0]


def reconstruct(parent, audited, ordinary, rank_one, meta, current):
    assert parent["source_id"] == audited["source_id"] == rank_one["source_id"] == meta["source_id"] == 146
    assert parent["complete"] and audited["audit_complete"] and ordinary["complete"]
    assert parent["excluded"] is audited["excluded"] is False
    assert ordinary["origin"]["original_source_id"] == 146
    assert audited["complete_feasible_class_coverage_verified"] is True
    assert [(item["norm_joint_class_index"], item["number_field_class_index"], item["configuration"]["status"])
            for item in parent["branch"]] == [(0, 0, "rationally feasible"), (3, 0, "rationally feasible"), (7, 0, "infeasible")]
    branch, checked = selected_branch(parent), selected_branch(audited)
    identity = {"inherited_branch_index": 1, "support_case_index": 2, "family": "rank_one",
                "source_file": "spectral_rank_one_odd.json", "source_sha256": FROZEN["spectral_rank_one_odd.json"],
                "projection_joint_class_index": 1}
    allowed = [0, 2, 3, 10, 12, 16, 25, 29, 44, 101, 110, 132]
    for item in (branch, checked, current):
        assert item["norm_joint_class_index"] == 3 and item["number_field_class_index"] == 0
        assert item["inherited_projection_identity"] == identity and item["allowed_deletion_index"] == allowed
    assert branch["configuration"]["status"] == checked["configuration"]["status"] == "rationally feasible"
    for key in ("full_projection_source_and_support_case_binding_verified",
                "square_root_source_and_square_identity_verified", "all_frame_outer_products_and_target_verified"):
        assert checked[key] is True
    ordinary_identity = parent["ordinary_record_file"], parent["ordinary_record_sha256"]
    assert (rank_one["record_file"], rank_one["record_sha256"]) == ordinary_identity
    assert (meta["ordinary_record_file"], meta["ordinary_record_sha256"]) == ordinary_identity
    q = [-1094, 329, -32, 1]
    m = list(reversed(parent["minimal_polynomial_descending"]))
    assert parent["factor_polynomial_descending"] == list(reversed(q)) == current["factor_polynomial_descending"]
    assert {tuple(item["polynomial_descending"]): item["multiplicity"] for item in meta["factor"]} == {
        (1, -7): 1, (1, -11): 8, (1, -13): 6, (1, -32, 329, -1094): 1}
    assert parent["minimal_polynomial_descending"] == meta["minimal_polynomial_descending"] == rank_one["minimal_polynomial_descending"] == current["minimal_polynomial_descending"]
    product = q
    for root in (-5, 7, 11, 13):
        product = poly_multiply(product, [-root, 1])
    assert product == m and len(m) == 8 and ordinary["distinct_eigenvalue_count"] == 7
    multiplicities = {"x+5": 41, "x-7": 1, "x-11": 8, "x-13": 6, "q": 1}
    assert current["characteristic_factor_multiplicity"] == multiplicities and 41 + 1 + 8 + 6 + 3 == 59
    target_original = []
    for factor, multiplicity in (([5, 1], 41), ([-7, 1], 1), ([-11, 1], 8), ([-13, 1], 6), (q, 1)):
        target_original = poly_add(target_original, poly_scale(poly_multiply(derivative(factor), exact_quotient(m, factor)), multiplicity))
    target_ordinary = list(reversed(poly_scale(affine(target_original, 11, 2), Fraction(1, 64))))
    assert target_ordinary == list(map(Fraction, ordinary["target"])) == list(map(Fraction, audited["ordinary_target_rebuilt"]))
    deck = ordinary["deck"]
    assert all(0 <= index < len(deck) and len(deck[index]) == 7 for index in allowed)
    original_h = {index: original_horner(deck[index]) for index in allowed}
    h = {index: residue(value, q) for index, value in original_h.items()}
    assert all(h.values()) and branch["representative_deletion_index"] == 0
    beta = [list(map(Fraction, branch["beta_ascending"][str(index)])) for index in allowed]
    assert all(len(vector) == 3 for vector in beta) and beta[0] == [1, 0, 0]
    assert beta == matrix(current["beta_ascending_in_allowed_order"])
    assert all(residue(poly_multiply(h[0], poly_multiply(vector, vector)), q) == h[index]
               for index, vector in zip(allowed, beta))
    m_prime = derivative(m)
    inverse_derivative = inverse_modulo(m_prime, q)
    rho = residue(poly_multiply(h[0], inverse_derivative), q)
    assert residue(poly_multiply(rho, m_prime), q) == h[0]
    sums = newton_sums(q, 7)
    trace = [[sum(value * sums[j + a + b] for j, value in enumerate(rho)) for b in range(3)] for a in range(3)]
    weighted_trace = [[sum(value * (sums[j + a + b + 1] + 5 * sums[j + a + b]) for j, value in enumerate(rho))
                       for b in range(3)] for a in range(3)]
    assert trace == matrix(branch["trace_form"]) == matrix(current["frozen_trace_form"])
    assert weighted_trace == matrix(current["weighted_trace_form"])
    assert trace == transpose(trace) and weighted_trace == transpose(weighted_trace)
    minors = [trace[0][0], trace[0][0] * trace[1][1] - trace[0][1] ** 2, determinant3(trace)]
    assert all(value > 0 for value in minors)
    trace_inverse = inverse3(trace)
    assert trace_inverse == matrix(branch["trace_form_inverse"])
    coordinates = [[a, b] for a in range(3) for b in range(a, 3)]
    scales = [lcm(trace_inverse[a][b].denominator, *((vector[a] * vector[b]).denominator for vector in beta))
              for a, b in coordinates]
    assert branch["frame_upper_triangle_coordinate"] == coordinates and branch["frame_row_scale"] == scales
    frame_columns = [[factor * vector[a] * vector[b] for (a, b), factor in zip(coordinates, scales)] for vector in beta]
    frame_target = [factor * trace_inverse[a][b] for (a, b), factor in zip(coordinates, scales)]
    assert all(value.denominator == 1 for row in frame_columns for value in row)
    assert all(value.denominator == 1 for value in frame_target + target_ordinary)
    assert frame_columns == branch["frame_column_by_allowed_index"] and frame_target == branch["frame_target"]
    columns = [deck[index] + list(map(int, values)) for index, values in zip(allowed, frame_columns)]
    target = list(map(int, target_ordinary + frame_target))
    assert len(columns) == 12 and len(target) == 13
    assert columns == current["full_count_column_by_allowed_index"]
    assert target == list(map(Fraction, current["full_count_target"]))
    rank = integer_rank(columns)
    assert rank["coefficient_rank"] == 8 and rank["pivot_column"] == [0, 1, 2, 3, 4, 5, 6, 8]
    parametrization = matrix([
        [20, 0, 1, 2, 2], [10, 1, 0, -1, 1], [2, -1, 0, 0, -1],
        [4, 0, -1, 0, 0], [-4, 1, 1, 1, 2], [16, -1, -1, -2, -2],
        [10, -1, 0, -1, -3], [0, 1, 0, 0, 0], [1, 0, -1, 0, 0],
        [0, 0, 1, 0, 0], [0, 0, 0, 1, 0], [0, 0, 0, 0, 1],
    ])
    assert multiply(transpose(columns), parametrization) == [[value, 0, 0, 0, 0] for value in target]
    free_types = [29, 101, 110, 132]
    free = [allowed.index(index) for index in free_types]
    assert [parametrization[j] for j in free] == [[0] + [int(i == j) for j in range(4)] for i in range(4)]
    expected_rref = []
    for pivot in rank["pivot_column"]:
        row = [Fraction(int(j == pivot)) for j in range(12)]
        for j, free_index in enumerate(free):
            row[free_index] = -parametrization[pivot][j + 1]
        expected_rref.append(row + [parametrization[pivot][0]])
    expected_rref += [[Fraction(0)] * 13 for _ in range(5)]
    assert matrix(current["count_RREF"]) == expected_rref
    assert matrix(current["count_affine_constant_t_u_v_w"]) == parametrization
    assert current["count_parameter_deletion_index"] == free_types and current["count_pivot_column"] == rank["pivot_column"]
    assert current["full_count_coefficient_rank"] == current["full_count_augmented_rank"] == 8
    assert current["full_count_affine_dimension"] == 4 and current["full_affine_parametrization_verified"] is True
    witness = {index: Fraction(value) for index, value in branch["configuration"]["witness"]}
    assert len(witness) == len(branch["configuration"]["witness"]) and all(index in allowed and value > 0 for index, value in witness.items())
    counts = [witness.get(index, Fraction(0)) for index in allowed]
    assert all(sum(count * column[j] for count, column in zip(counts, columns)) == value for j, value in enumerate(target))
    gram = [[sum(count * vector[a] * vector[b] for count, vector in zip(counts, beta)) for b in range(3)] for a in range(3)]
    assert gram == trace_inverse
    theta = matrix([[0, 0, -q[0]], [1, 0, -q[1]], [0, 1, -q[2]]])
    assert theta == matrix(current["theta_column_action"])
    shifted = [[theta[i][j] + 5 * int(i == j) for j in range(3)] for i in range(3)]
    assert multiply(trace, shifted) == weighted_trace
    rational_roots = (7, 11, 13)
    derivatives = {root: evaluate(m_prime, root) for root in rational_roots}
    assert derivatives == {7: -4608, 11: 2048, 13: -6048}
    assert current["minimal_derivative_at_rational_root"] == {str(root): str(value) for root, value in derivatives.items()}
    projectors = {root: [evaluate(original_h[index], root) / derivatives[root] for index in allowed] for root in rational_roots}
    assert all(value >= 0 for values in projectors.values() for value in values)
    for root in rational_roots:
        assert projectors[root] == list(map(Fraction, current[f"E{root}_diagonal_in_allowed_order"]))
    assert rank_one["simple_integer_eigenvalue"] == [7]
    root_record = next(item for item in rank_one["root"] if item["eigenvalue"] == 7)
    assert root_record["minimal_polynomial_derivative"] == -4608 and root_record["positive_rank_one_trace"] == 4608
    assert rank_one["joint_class"][1]["configuration"]["status"] == "rationally feasible"
    assert rank_one["joint_class"][1]["squarefree_class_by_simple_eigenvalue"] == [2]
    assert set(allowed) <= set(rank_one["joint_class"][1]["allowed_deletion_index"])
    amplitude = [0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 2, 2]
    assert amplitude == current["E7_relative_amplitude_in_allowed_order"]
    assert [root_record["diagonal"][index] for index in allowed] == [128 * value ** 2 for value in amplitude]
    assert projectors[7] == [Fraction(value ** 2, 36) for value in amplitude]
    c = multiply(multiply(beta, weighted_trace), transpose(beta))
    cubic = multiply(multiply(beta, trace), transpose(beta))
    assert c == transpose(c) and cubic == transpose(cubic)
    assert c == matrix(current["weighted_cubic_kernel_in_allowed_order"])
    cubic_diagonal = [cubic[j][j] for j in range(12)]
    assert cubic_diagonal == list(map(Fraction, current["cubic_projector_diagonal_in_allowed_order"]))
    combined_diagonal = [16 * projectors[11][j] + 18 * projectors[13][j] for j in range(12)]
    assert combined_diagonal == [5 - c[j][j] - 12 * projectors[7][j] for j in range(12)]
    assert all(cubic_diagonal[j] + sum(projectors[root][j] for root in rational_roots) <= 1 for j in range(12))
    for root, multiplicity in ((7, 1), (11, 8), (13, 6)):
        assert multiply([projectors[root]], parametrization) == [[multiplicity, 0, 0, 0, 0]]
    assert multiply([cubic_diagonal], parametrization) == [[3, 0, 0, 0, 0]]
    for root in (11, 13):
        assert current[f"E{root}_zero_diagonal_type"] == [index for index, value in zip(allowed, projectors[root]) if value == 0]
    return {"source_id": 146, "norm_joint_class_index": 3, "number_field_class_index": 0,
            "inherited_projection_identity": identity, "allowed_deletion_index": allowed,
            "full_count_column_by_allowed_index": columns, "full_count_target": target,
            "count_rank_certificate": {**rank, "augmented_rank": 8, "affine_dimension": 4},
            "count_parameter_deletion_index": free_types, "count_affine_constant_t_u_v_w": record(parametrization),
            "count_RREF": record(expected_rref), "minimal_polynomial_descending": list(reversed(m)),
            "factor_polynomial_descending": list(reversed(q)), "characteristic_factor_multiplicity": multiplicities,
            "beta_ascending_in_allowed_order": record(beta), "full_minimal_derivative_inverse_mod_cubic": list(map(str, inverse_derivative)),
            "trace_weight_ascending": list(map(str, rho)), "newton_power_sum": sums,
            "trace_form": record(trace), "trace_form_inverse": record(trace_inverse),
            "trace_positive_leading_minor": list(map(str, minors)), "weighted_trace_form": record(weighted_trace),
            "weighted_cubic_kernel_in_allowed_order": record(c), "cubic_projector_diagonal_in_allowed_order": list(map(str, cubic_diagonal)),
            "minimal_derivative_at_rational_root": {str(root): str(value) for root, value in derivatives.items()},
            **{f"E{root}_diagonal_in_allowed_order": list(map(str, projectors[root])) for root in rational_roots},
            "combined_projector_diagonal": list(map(str, combined_diagonal)), "E7_relative_amplitude_in_allowed_order": amplitude}


def verify_pairs_and_capacities(current, rebuilt):
    allowed = rebuilt["allowed_deletion_index"]
    c = matrix(rebuilt["weighted_cubic_kernel_in_allowed_order"])
    diagonal = list(map(Fraction, rebuilt["combined_projector_diagonal"]))
    p11 = list(map(Fraction, rebuilt["E11_diagonal_in_allowed_order"]))
    p13 = list(map(Fraction, rebuilt["E13_diagonal_in_allowed_order"]))
    amplitude = rebuilt["E7_relative_amplitude_in_allowed_order"]
    pair_rows = []
    for i, left in enumerate(allowed):
        for j in range(i, 12):
            right = allowed[j]
            support = amplitude[i] != 0 and amplitude[j] != 0
            zero11, zero13 = p11[i] == 0 or p11[j] == 0, p13[i] == 0 or p13[j] == 0
            cases = []
            for tau in ((-1, 1) if support else (None,)):
                for sign in (-1, 1):
                    rational_term = Fraction(tau * amplitude[i] * amplitude[j], 3) if support else Fraction(0)
                    residual = Fraction(sign) - c[i][j] - rational_term
                    a, b = 256 * p11[i] * p11[j], 324 * p13[i] * p13[j]
                    difference = residual ** 2 - a - b
                    split_pass = difference <= 0 or difference ** 2 <= 4 * a * b
                    combined_margin = diagonal[i] * diagonal[j] - residual ** 2
                    fixed11 = residual if zero13 else (Fraction(0) if zero11 else None)
                    fixed13 = residual if zero11 else (Fraction(0) if zero13 else None)
                    pass11 = fixed11 is None or fixed11 ** 2 <= a
                    pass13 = fixed13 is None or fixed13 ** 2 <= b
                    if zero11 and zero13:
                        pass11 = pass13 = residual == 0
                    cases.append({"seidel_sign": sign, "relative_sign_product": tau,
                        "12_times_E7_entry": str(rational_term), "16E11_plus_18E13_entry": str(residual),
                        "combined_PSD_determinant": str(combined_margin), "separate_Cauchy_squared_term": [str(a), str(b)],
                        "separate_Cauchy_sum_bound_pass": split_pass,
                        "fixed_16E11_entry": str(fixed11) if fixed11 is not None else None,
                        "fixed_18E13_entry": str(fixed13) if fixed13 is not None else None,
                        "fixed_E11_PSD_pass": pass11, "fixed_E13_PSD_pass": pass13,
                        "permitted": combined_margin >= 0 and split_pass and pass11 and pass13})
            pair_rows.append({"type_pair": [left, right], "applies_when": "count at least2" if i == j else "both counts positive",
                "weighted_cubic_entry": str(c[i][j]), "E7_supported_at_both": support,
                "E11_entry_forced_zero": zero11, "E13_entry_forced_zero": zero13, "case": cases,
                "permitted_seidel_sign": sorted({item["seidel_sign"] for item in cases if item["permitted"]}),
                "permitted_relative_sign_product": sorted({item["relative_sign_product"] for item in cases if item["permitted"]}) if support else None})
    assert len(pair_rows) == current["potential_type_pair_count"] == 78
    assert sum(len(item["case"]) for item in pair_rows) == current["local_sign_case_count"] == 212
    assert current["pair"] == pair_rows
    assert current["forbidden_distinct_type_pair"] == [item["type_pair"] for item in pair_rows if item["type_pair"][0] != item["type_pair"][1] and not item["permitted_seidel_sign"]]
    lookup = {tuple(item["type_pair"]): item for item in pair_rows}
    capacities = []
    for i, index in enumerate(allowed):
        permitted = [item for item in lookup[index, index]["case"] if item["permitted"]]
        entry = {"deletion_index": index, "combined_projector_diagonal": str(diagonal[i]),
                 "E7_supported": bool(amplitude[i]), "whole_type_capacity": None,
                 "capacity_per_individual_sign": None, "maximum_same_sign_offdiagonal": None}
        if not permitted:
            entry.update({"whole_type_capacity": 1, "reason": "No distinct-coordinate local case is permitted"})
        else:
            same_sign = [item for item in permitted if item["relative_sign_product"] == 1] if amplitude[i] else permitted
            if not same_sign:
                cap = 1
                entry["reason"] = "Any pair with the same individual rational-root sign is forbidden"
            else:
                maximum = max(Fraction(item["16E11_plus_18E13_entry"]) for item in same_sign)
                entry["maximum_same_sign_offdiagonal"] = str(maximum)
                if maximum < 0:
                    rational_bound = 1 - diagonal[i] / maximum
                    cap = rational_bound.numerator // rational_bound.denominator
                    assert cap >= 1
                    entry["reason"] = "All-ones PSD bound using the maximum permitted offdiagonal"
                else:
                    cap = None
                    entry["reason"] = "No finite capacity from this all-ones bound"
            if amplitude[i]:
                entry["capacity_per_individual_sign"] = cap
                both_signs = any(item["relative_sign_product"] == -1 for item in permitted)
                entry["whole_type_capacity"] = (2 * cap if both_signs else cap) if cap is not None else None
            else:
                entry["whole_type_capacity"] = cap
        capacities.append(entry)
    assert capacities == current["same_type_capacity"]
    rebuilt.update({"pair": pair_rows, "potential_type_pair_count": 78, "local_sign_case_count": 212,
                    "same_type_capacity": capacities})
    return lookup, {item["deletion_index"]: item for item in capacities}


def verify_small_certificates(current, rebuilt, lookup, capacities):
    allowed = rebuilt["allowed_deletion_index"]
    c = matrix(rebuilt["weighted_cubic_kernel_in_allowed_order"])
    p7 = list(map(Fraction, rebuilt["E7_diagonal_in_allowed_order"]))
    p11 = list(map(Fraction, rebuilt["E11_diagonal_in_allowed_order"]))
    p13 = list(map(Fraction, rebuilt["E13_diagonal_in_allowed_order"]))
    diagonal = list(map(Fraction, rebuilt["combined_projector_diagonal"]))
    affine_count = matrix(rebuilt["count_affine_constant_t_u_v_w"])

    def cases(left, right):
        return [item for item in lookup[tuple(sorted((left, right)))]["case"] if item["permitted"]]

    i10, i101, i110, i132 = map(allowed.index, (10, 101, 110, 132))
    assert affine_count[i101] == [0, 0, 1, 0, 0]
    assert affine_count[allowed.index(44)] == [1, 0, -1, 0, 0]
    assert affine_count[i10] == [4, 0, -1, 0, 0]
    assert p7[i10] == p13[i10] == 0 and 16 * p11[i10] == 3 and 16 * p11[i101] == 1
    domain10 = sorted(Fraction(item["fixed_16E11_entry"]) for item in cases(10, 10))
    cross101 = sorted(Fraction(item["fixed_16E11_entry"]) for item in cases(10, 101))
    assert domain10 == [-3, -1] and cross101 == [-1]
    # Equality at -3 is antipodality; a third type10 cannot pair negatively with both.
    assert all(value < 0 for value in domain10)
    block = matrix([[3, -1, -1, -1], [-1, 3, -1, -1], [-1, -1, 3, -1], [-1, -1, -1, 1]])
    vector = [[Fraction(value) for value in (1, 1, 1, 3)]]
    negative_value = multiply(multiply(vector, block), transpose(vector))[0][0]
    absence = current["type101_absence_certificate"]
    assert absence["type10_pair_scaled_E11_domain"] == domain10
    assert matrix(absence["u1_forced_scaled_E11_principal_block"]) == block
    assert absence["negative_quadratic_vector"] == vector[0]
    assert Fraction(absence["negative_quadratic_value"]) == negative_value == -6
    assert absence["conclusion"] == "u=0, n10=4, n44=1" and absence["theory_review_required"] is True

    simplex = [[Fraction(4 * int(i == j) - 1) for j in range(4)] for i in range(4)]
    assert all(sum(row) == 0 for row in simplex)
    assert determinant3([row[:3] for row in simplex[:3]]) == 16
    assert multiply(simplex, simplex) == [[4 * value for value in row] for row in simplex]
    cubic_row = [0, 1, 1, 2, 1, 0, 1, 0, 1, 2, 1, 1]
    assert c[i10] == cubic_row
    positive_types, balanced_types = [2, 3, 12, 25, 44, 110, 132], [0, 16, 29]
    assert [index for index in allowed if index not in (10, 101) and c[i10][allowed.index(index)] == 1] == positive_types
    assert [index for index in allowed if index != 10 and c[i10][allowed.index(index)] == 0] == balanced_types
    for index in positive_types + balanced_types:
        assert all(item["relative_sign_product"] is None for item in cases(10, index))
        assert all(Fraction(item["fixed_16E11_entry"]) == item["seidel_sign"] - c[i10][allowed.index(index)]
                   for item in cases(10, index))
    # Every balanced +/-1 vector has zero sum and squared norm4; G^+=G/16.
    balanced = [[Fraction(value) for value in (1, 1, -1, -1)]]
    projection_norm = multiply(multiply(balanced, simplex), transpose(balanced))[0][0] / 16
    assert projection_norm == 1
    consequence = current["type10_simplex_consequence"]
    assert matrix(consequence["scaled_E11_principal_block"]) == simplex
    assert consequence["kernel_vector"] == [1, 1, 1, 1]
    assert list(map(Fraction, consequence["weighted_cubic_row_in_allowed_order"])) == cubic_row
    assert consequence["all_positive_cross_type"] == positive_types and consequence["two_positive_two_negative_cross_type"] == balanced_types
    assert consequence["absent_type"] == [101] and consequence["simplex_span_dimension"] == 3
    assert Fraction(consequence["balanced_pattern_projection_squared_norm"]) == projection_norm
    assert consequence["balanced_type_scaled_E11_diagonal"] == {str(index): str(16 * p11[allowed.index(index)]) for index in balanced_types}
    assert consequence["remaining_E11_dimension_at_most"] == 8 - 3 == 5

    assert capacities[132]["whole_type_capacity"] == 1 and not cases(132, 132)
    assert capacities[110]["capacity_per_individual_sign"] == 2 and capacities[110]["whole_type_capacity"] == 4
    same110 = [item for item in cases(110, 110) if item["relative_sign_product"] == 1]
    opposite110 = [item for item in cases(110, 110) if item["relative_sign_product"] == -1]
    assert [(item["seidel_sign"], 21 * Fraction(item["16E11_plus_18E13_entry"])) for item in same110] == [(1, -40)]
    opposite_values = sorted(21 * Fraction(item["16E11_plus_18E13_entry"]) for item in opposite110)
    assert opposite_values == [-26, 16] and 21 * diagonal[i110] == 44
    pair_sum_norm = 2 * (44 - 40)
    base, step = 4 * opposite_values[1], opposite_values[1] - opposite_values[0]
    remainder = base % step
    distance = min(remainder, step - remainder)
    assert pair_sum_norm == 8 and distance == 20 and distance > pair_sum_norm
    stronger = current["type110_stronger_capacity_certificate"]
    for key, expected in {"initial_capacity_per_individual_sign": 2,
        "four_vertices_would_have_two_of_each_sign": True, "21_times_combined_projector_diagonal": 44,
        "21_times_same_sign_offdiagonal": -40, "21_times_opposite_sign_offdiagonal": [-26, 16],
        "same_sign_pair_sum_squared_norm": pair_sum_norm,
        "two_pair_sum_inner_product_affine_integer": [base, -step],
        "Cauchy_absolute_bound": pair_sum_norm, "nearest_congruence_class_absolute_value": distance,
        "maximum_compatible_occurrence_count": 3, "enumerates_integer_k_or_sign_assignments": False,
        "theory_review_required": True}.items():
        assert stronger[key] == expected, key

    # All inequalities below are exact linear certificates in (1,t,v,w), after u=0.
    g = {"t": [0, 1, 0, 0], "v": [0, 0, 1, 0], "w": [0, 0, 0, 1],
         "3-v": [3, 0, -1, 0], "1-w": [1, 0, 0, -1],
         "n3": [2, -1, 0, -1], "n12": [-4, 1, 1, 2]}
    count_u0 = {index: [row[0], row[1], row[3], row[4]] for index, row in zip(allowed, affine_count)}
    assert g["n3"] == count_u0[3] and g["n12"] == count_u0[12]
    linear_certificate = []

    def inequality(name, expression, summands):
        value = [sum(coefficient * g[key][j] for coefficient, key in summands) for j in range(4)]
        assert value == expression, name
        assert all(coefficient > 0 for coefficient, key in summands)
        linear_certificate.append({"nonnegative_expression": name, "coefficient_constant_t_v_w": list(map(str, expression)),
                                   "positive_combination": [[coefficient, key] for coefficient, key in summands]})
        g[name] = expression

    inequality("v-1", [-1, 0, 1, 0], [(1, "n12"), (1, "n3"), (1, "1-w")])
    inequality("v+w-2", [-2, 0, 1, 1], [(1, "n12"), (1, "n3")])
    inequality("2(t+w)-1", [-1, 2, 0, 2], [(1, "n12"), (1, "3-v"), (1, "t")])
    # Integer t+w and 2(t+w)>=1 imply t+w>=1 without enumerating any tuple.
    g["t+w-1"] = [-1, 1, 0, 1]
    inequality("n25-3", [7, -1, -1, -3], [(1, "n3"), (1, "3-v"), (2, "1-w")])
    inequality("6-n25", [-4, 1, 1, 3], [(1, "n12"), (1, "w")])
    inequality("n16-7", [9, -1, -2, -2], [(1, "n3"), (2, "3-v"), (1, "1-w")])
    inequality("11-n16", [-5, 1, 2, 2], [(1, "n12"), (1, "v-1")])
    inequality("n2-8", [2, 1, -1, 1], [(1, "t+w-1"), (1, "3-v")])
    inequality("11-n2", [1, -1, 1, -1], [(1, "n3"), (1, "v-1")])
    inequality("2-n12", [6, -1, -1, -2], [(1, "n3"), (1, "3-v"), (1, "1-w")])
    inequality("1-n3", [-1, 1, 0, 1], [(1, "t+w-1")])
    inequality("4-v-w", [4, 0, -1, -1], [(1, "3-v"), (1, "1-w")])
    for index, lower, upper in ((25, 3, 6), (16, 7, 11), (2, 8, 11), (12, 0, 2), (3, 0, 1)):
        row = count_u0[index]
        if lower:
            assert g[f"n{index}-{lower}"] == [row[0] - lower] + row[1:]
        assert g[f"{upper}-n{index}"] == [upper - row[0]] + [-value for value in row[1:]]
    assert count_u0[0] == [20, 0, 2, 2]
    bounds = current["count_cap_necessary_condition"]
    for key, expected in {"u": 0, "v_lower": 1, "v_upper": 3, "w_upper": 1,
        "t_plus_w_lower": 1, "t_plus_w_upper": 2, "t_plus_v_plus_2w_lower": 4,
        "n0_possible_value": [24, 26, 28], "n2_interval": [8, 11], "n16_interval": [7, 11],
        "n25_interval": [3, 6], "n12_interval": [0, 2], "n3_interval": [0, 1]}.items():
        assert bounds[key] == expected, key
    assert bounds["parameter_domain"] == "t,u,v,w are nonnegative integer vertex occurrence counts"
    rebuilt.update({"type101_absence_certificate": absence, "type10_simplex_consequence": consequence,
                    "type110_stronger_capacity_certificate": stronger, "count_cap_necessary_condition": bounds,
                    "count_bound_positive_linear_certificate": linear_certificate,
                    "integer_rounding_certificate": {"integer_expression": "t+w", "twice_expression_lower_bound": 1,
                                                     "integer_expression_lower_bound": 1}})


def verify_later_w1_closure(rebuilt, lookup):
    allowed = rebuilt["allowed_deletion_index"]
    diagonal = list(map(Fraction, rebuilt["combined_projector_diagonal"]))

    def cases(left, right):
        return [item for item in lookup[tuple(sorted((left, right)))]["case"] if item["permitted"]]

    forced = {}
    for index, expected in ((25, (1, -1)), (110, (1, -1)), (29, (-1, 1))):
        pair_cases = cases(index, 132)
        assert [(item["seidel_sign"], item["relative_sign_product"]) for item in pair_cases] == [expected]
        forced[index] = expected[1]
    same110 = [item for item in cases(110, 110) if item["relative_sign_product"] == 1]
    assert len(same110) == 1
    d110, d132 = diagonal[allowed.index(110)], diagonal[allowed.index(132)]
    off110 = Fraction(same110[0]["16E11_plus_18E13_entry"])
    cross = Fraction(cases(110, 132)[0]["16E11_plus_18E13_entry"])
    pair_norm, pair_cross = 2 * (d110 + off110), 2 * cross
    assert (d110, d132, off110, cross) == (Fraction(44, 21), Fraction(8, 21), Fraction(-40, 21), Fraction(10, 21))
    assert pair_norm == Fraction(8, 21) and pair_cross == Fraction(20, 21)
    assert pair_cross ** 2 > pair_norm * d132
    # With w=1 all110 signs oppose132. Two110 already violate this Cauchy minor, so v<=1.
    # Under u=0,w=1, n3>=0 gives t<=1 and n12>=0 gives t+v>=2; hence t=v=1.
    affine_count = matrix(rebuilt["count_affine_constant_t_u_v_w"])
    assert affine_count[allowed.index(3)] == [2, -1, 0, 0, -1]
    assert affine_count[allowed.index(12)] == [-4, 1, 1, 1, 2]
    forced_parameter = [1, 1, 0, 1, 1]
    counts = [sum(a * b for a, b in zip(row, forced_parameter)) for row in affine_count]
    assert counts == [24, 11, 0, 4, 0, 11, 5, 1, 1, 0, 1, 1]
    assert multiply(transpose(rebuilt["full_count_column_by_allowed_index"]), [[value] for value in counts]) == [[value] for value in rebuilt["full_count_target"]]
    beta = matrix(rebuilt["beta_ascending_in_allowed_order"])
    amplitude = rebuilt["E7_relative_amplitude_in_allowed_order"]
    functional = [Fraction(-1, 2), Fraction(-5), Fraction(-54)]
    signed_columns = [[a * value for value in row] for a, row in zip(amplitude, beta)]
    evaluations = [sum(x * y for x, y in zip(functional, row)) for row in signed_columns]
    expected = {25: -1, 29: 1, 110: -1, 132: -3}
    assert evaluations == [expected.get(index, 0) for index in allowed]
    assert all(amplitude[allowed.index(index)] for index in expected)
    signed_sum_epsilon_coefficient = {25: -counts[allowed.index(25)], 29: counts[allowed.index(29)],
                                     110: -counts[allowed.index(110)], 132: counts[allowed.index(132)]}
    assert forced == {25: -1, 110: -1, 29: 1}
    contradiction = sum(expected[index] * coefficient for index, coefficient in signed_sum_epsilon_coefficient.items())
    assert contradiction == 4 and contradiction ** 2 > 0
    rebuilt["later_w1_closure"] = {
        "separate_from_frozen_producer_certificate": True,
        "unique132_forces110_relative_sign": -1,
        "two110_sum_squared_norm": str(pair_norm), "132_squared_norm": str(d132),
        "two110_sum_inner_product_with132": str(pair_cross),
        "negative_Cauchy_determinant": str(pair_norm * d132 - pair_cross ** 2),
        "w1_forces_v_upper_bound": 1, "w1_forced_t_u_v_w": forced_parameter[1:],
        "w1_count_in_allowed_order": list(map(int, counts)), "all13_count_equations_verified": True,
        "cross_factor_functional_ascending": list(map(str, functional)),
        "all12_signed_beta_column_evaluation": list(map(str, evaluations)),
        "cross_factor_relation": "z29-z25-z110-3z132=0",
        "signed_sum_multiple_of_epsilon": {str(index): int(value) for index, value in signed_sum_epsilon_coefficient.items()},
        "epsilon_squared": 1, "nonzero_relation_coefficient_of_epsilon": int(contradiction),
        "conclusion": "w=1 is impossible; w=0 remains unresolved", "integer_tuple_or_sign_assignment_enumeration": False}


def run(result, arguments):
    work = Path(__file__).resolve().parent
    raw, digest_cache, parsed = {}, {}, {}

    def verify(name, digest):
        assert isinstance(name, str) and isinstance(digest, str) and len(digest) == 64
        assert not Path(name).is_absolute() and ".." not in Path(name).parts
        if name not in raw:
            raw[name] = (work / name).read_bytes()
            digest_cache[name] = hashlib.sha256(raw[name]).hexdigest()
        assert digest_cache[name] == digest, name
        assert result["verified_input_sha256"].get(name, digest) == digest
        result["verified_input_sha256"][name] = digest

    def document(name):
        if name not in parsed:
            parsed[name] = json.loads(raw[name])
        return parsed[name]

    for name, digest in {**FROZEN, PRODUCER_NAME: arguments.expected_producer_sha256,
                         PRODUCTION_NAME: arguments.expected_output_sha256}.items():
        verify(name, digest)
    current = document(PRODUCTION_NAME)
    cross = document("spectral_number_field_cross_factor.json")
    cross_audit = document("spectral_number_field_cross_factor_audit.json")
    frame = document("spectral_number_field_projection_frame_extension.json")
    frame_audit = document("spectral_number_field_projection_frame_extension_audit.json")
    rank_one = document("spectral_rank_one_odd.json")
    rank_one_audit = document("spectral_rank_one_odd_audit.json")
    assert cross["assessment_complete"] and cross_audit["audit_complete"]
    assert cross["producer_sha256"] == FROZEN["spectral_number_field_cross_factor.py"]
    assert cross_audit["auditor_sha256"] == FROZEN["spectral_number_field_cross_factor_audit.py"]
    assert frame["assessment_complete"] and frame_audit["audit_complete"] and frame_audit["all_selected_parents_audited"]
    assert frame["producer_sha256"] == FROZEN["spectral_number_field_projection_frame_extension.py"]
    assert frame_audit["auditor_sha256"] == FROZEN["spectral_number_field_projection_frame_extension_audit.py"]
    assert rank_one_audit["audit_complete"]
    for name, digest in rank_one_audit["artifact_sha256"].items():
        assert FROZEN[name] == digest
    for source in (cross, cross_audit, frame, frame_audit, current):
        for key in ("input_sha256", "verified_input_sha256"):
            for name, digest in source.get(key, {}).items():
                verify(name, digest)
    for source in (cross, cross_audit, frame, frame_audit):
        for key in ("input_sha256", "verified_input_sha256"):
            for name, digest in source.get(key, {}).items():
                assert current["input_sha256"][name] == digest
    # The current producer inherited the cross auditor's digest through its frozen JSON.
    for name, digest in FROZEN.items():
        if name != "spectral_number_field_cross_factor_audit.py":
            assert current["input_sha256"][name] == digest
    assert current["producer_sha256"] == arguments.expected_producer_sha256
    assert current["preflight_complete"] is True and current["failure"] is None
    assert current["source_id"] == 146 and current["norm_joint_class_index"] == 3 and current["number_field_class_index"] == 0
    assert current["norm3_complete_leaf_covered"] is True and current["single_process_single_core"] is True
    assert current["numerical_launch_count"] == 1
    assert current["cpu_limit_seconds_including_import_and_output"] == 2.0
    assert current["working_cpu_limit_seconds_including_import"] == 1.5
    for key in ("linear_programs_run", "new_square_decision_or_factorization_run", "sign_assignment_search_run",
                "integer_count_or_graph_search_run", "other_parent_arithmetic_run", "independent_numeric_audit_complete",
                "source146_excluded", "canonical_exclusion_updated"):
        assert current[key] is False, key
    norm0 = cross_audit["source146_norm0_integrality"]
    inherited_norm0 = cross["count_integrality_certificate"]
    for item in (norm0, inherited_norm0):
        assert item["source_id"] == 146 and item["norm_joint_class_index"] == item["number_field_class_index"] == 0
        assert item["leaf_excluded"] is True and item["source_excluded"] is False
    assert norm0["integer_count_impossible"] is True and cross_audit["source146_parent_exclusion_claimed"] is False
    parent, audited = candidate146(frame), candidate146(frame_audit)
    name, digest = parent["ordinary_record_file"], parent["ordinary_record_sha256"]
    assert cross_audit["verified_input_sha256"][name] == rank_one_audit["input_record_sha256"][name] == digest
    verify(name, digest)
    ordinary = document(name)
    meta = candidate146(document("spectral_resultant_squareclass_profile.json"))
    rebuilt = reconstruct(parent, audited, ordinary, candidate146(rank_one), meta, current)
    norm0_branch = next(item for item in parent["branch"] if item["norm_joint_class_index"] == 0)
    assert norm0["inherited_projection_identity"] == inherited_norm0["inherited_projection_identity"] == norm0_branch["inherited_projection_identity"]
    assert norm0["allowed_deletion_index"] == norm0_branch["allowed_deletion_index"]
    lookup, capacities = verify_pairs_and_capacities(current, rebuilt)
    verify_small_certificates(current, rebuilt, lookup, capacities)
    verify_later_w1_closure(rebuilt, lookup)
    result.update({"reconstruction": rebuilt, "audit_complete": True, "independent_arithmetic_pass": True,
        "complete_source146_norm3_leaf_coverage_verified": True, "full_four_parameter_count_space_reverified": True,
        "full_minimal_derivative_newton_trace_reconstruction_verified": True,
        "normalized_rational_projector_diagonal_reverified": True,
        "all_78_potential_type_pairs_and_212_local_cases_verified": True,
        "all_saved_capacity_and_count_bound_certificates_verified": True,
        "producer_source146_excluded": False, "type101_absence_u_zero_verified": True,
        "type110_occurrence_upper_bound": 3, "type132_occurrence_upper_bound": 1,
        "later_w1_branch_excluded": True, "w0_retained": True,
        "w0_status": "Unresolved; no existence claim", "source146_whole_parent_excluded": False,
        "norm0_exclusion_inherited_without_replaying_arithmetic": True,
        "producer_input_sha256_count": len(current["input_sha256"])})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-producer-sha256", required=True)
    parser.add_argument("--expected-output-sha256", required=True)
    arguments = parser.parse_args()
    for value in (arguments.expected_producer_sha256, arguments.expected_output_sha256):
        assert len(value) == 64 and all(character in "0123456789abcdef" for character in value)
    destination = Path(__file__).with_suffix(".json")
    assert not destination.exists(), "The sole audit output cannot be overwritten"
    result = {"audit_complete": False, "independent_arithmetic_pass": False, "failure": None,
        "source_id": 146, "norm_joint_class_index": 3, "number_field_class_index": 0,
        "producer_source146_excluded": False, "type101_absence_u_zero_verified": False,
        "later_w1_branch_excluded": False, "source146_whole_parent_excluded": False,
        "w0_retained": True, "w0_status": "Unresolved; no existence claim", "verified_input_sha256": {},
        "expected_producer_sha256": arguments.expected_producer_sha256,
        "expected_output_sha256": arguments.expected_output_sha256,
        "cpu_limit_seconds_including_import_and_output": CPU_LIMIT,
        "working_cpu_limit_seconds_including_import": WORKING_CPU_LIMIT,
        "numerical_launch_count": 1, "single_process_single_core": True,
        "imports_producer_prior_audit_sage_or_solver": False,
        "linear_programs_run": False, "integer_or_graph_search_run": False,
        "new_square_decision_or_factorization_run": False, "sign_assignment_search_run": False,
        "other_parent_arithmetic_run": False, "canonical_exclusion_updated": False,
        "scope": "Source146 norm3 only; frozen norm0 exclusion inherited; later w=1 eliminated and w=0 unresolved",
        "count_method": "All13 ordinary/frame rows and12 allowed columns rebuilt; rank8 by integer elimination and the full4 parameter affine space checked",
        "cubic_method": "Full minimal derivative polynomial Euclid plus Newton sums; independently checked against frozen trace matrix",
        "rational_projector_method": "Original deletion polynomial evaluated at7,11,13 and divided by the full minimal derivative",
        "pair_method": "All78 potential type pairs and212 local Seidel/relative-sign cases; no global sign assignments",
        "later_closure_method": "A Cauchy principal minor forces w1 => v<=1; affine inequalities force t=v=1; cross-factor functional gives4epsilon=0 with epsilon squared1",
        "theory_dependency": "Orthogonal spectral projector positivity, simplex antipodality, integer rounding and cross-factor signed-coordinate interpretation require the separate pure-theory audit"}
    try:
        run(result, arguments)
    except BudgetExpired:
        result["interrupted_by_cpu_limit"] = True
        result["audit_complete"] = False
    except Exception as error:
        location = error.__traceback__
        while location.tb_next is not None:
            location = location.tb_next
        result["failure"] = {"type": type(error).__name__, "message": str(error), "auditor_line": location.tb_lineno}
        result["audit_complete"] = False
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    signal.signal(signal.SIGPROF, hard_expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_LIMIT - time.process_time()))
    if not result["audit_complete"]:
        result["independent_arithmetic_pass"] = False
        result["type101_absence_u_zero_verified"] = False
        result["later_w1_branch_excluded"] = False
        result["source146_whole_parent_excluded"] = False
    result["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result["process_cpu_seconds_including_import_before_output"] = time.process_time()
    with destination.open("x") as output:
        output.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("reconstruction", "verified_input_sha256")}, indent=2))
    assert time.process_time() <= CPU_LIMIT
    signal.setitimer(signal.ITIMER_PROF, 0)
    signal.signal(signal.SIGPROF, OLD_HANDLER)


if __name__ == "__main__":
    main()
