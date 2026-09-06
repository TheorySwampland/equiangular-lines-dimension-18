"""Independent one-second exact audit of source120 pair-support preflight.

The full count system is rebuilt before rank is proved by integer elimination.
The cubic trace form and weighted projector are independently reconstructed
with polynomial Euclid and Newton sums. All actual type pairs and signs are
checked; the type71 contradiction uses only a two-sign pigeonhole argument.
No producer, prior audit, mathematical package, optimizer, or sign search is
imported or executed. Fresh producer/output SHA256 bindings are mandatory.
"""

import os
import signal
import time

CPU_LIMIT = 1.0
WORKING_CPU_LIMIT = 0.75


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
PRODUCER_NAME = "spectral_number_field_pair_support_preflight.py"
PRODUCTION_NAME = "spectral_number_field_pair_support_preflight.json"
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


def full_column_rank(columns):
    """Rank proof by gcd-normalized integer elimination of all original rows."""
    width = len(columns)
    rows = [list(row) for row in zip(*columns)]
    assert all(type(value) is int for row in rows for value in row)
    origins = list(range(len(rows)))
    rank, selected, pivots = 0, [], []
    for column in range(width):
        pivot = next((i for i in range(rank, len(rows)) if rows[i][column]), None)
        assert pivot is not None
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        origins[rank], origins[pivot] = origins[pivot], origins[rank]
        selected.append(origins[rank])
        pivots.append(rows[rank][column])
        for i in range(rank + 1, len(rows)):
            if rows[i][column]:
                left, right = rows[rank][column], rows[i][column]
                replacement = [left * a - right * b for a, b in zip(rows[i], rows[rank])]
                common = 0
                for value in replacement:
                    common = gcd(common, value)
                rows[i] = [value // common for value in replacement] if common else replacement
        rank += 1
    assert rank == width
    return {"coefficient_rank": rank, "augmented_rank": rank, "affine_solution_dimension": 0,
            "all_original_equation_count": len(rows), "independent_original_row_index": selected,
            "integer_elimination_pivot": pivots}


def candidate(document, source_id=120):
    matches = [row for row in document["candidate"] if row["source_id"] == source_id]
    assert len(matches) == 1
    return matches[0]


def independent_arithmetic(parent, audited, ordinary, rank_one_parent, cross, cross_audit):
    assert parent["source_id"] == audited["source_id"] == rank_one_parent["source_id"] == 120
    assert parent["complete"] and audited["audit_complete"]
    assert parent["excluded"] is audited["excluded"] is False
    assert audited["complete_feasible_class_coverage_verified"] is True
    assert len(parent["branch"]) == len(audited["branch"]) == 1
    branch, checked = parent["branch"][0], audited["branch"][0]
    identity = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one",
                "source_file": "spectral_rank_one_odd.json", "source_sha256": FROZEN["spectral_rank_one_odd.json"],
                "projection_joint_class_index": 0}
    allowed = [0, 11, 26, 71, 215, 295]
    for item in (branch, checked, cross, cross_audit):
        assert item["norm_joint_class_index"] == item["number_field_class_index"] == 0
        assert item["inherited_projection_identity"] == identity and item["allowed_deletion_index"] == allowed
    assert checked["full_projection_source_and_support_case_binding_verified"] is True
    assert checked["square_root_source_and_square_identity_verified"] is True
    assert checked["all_frame_outer_products_and_target_verified"] is True
    assert branch["configuration"]["status"] == checked["configuration"]["status"] == "rationally feasible"
    assert parent["retained_union_deletion_index"] == audited["retained_union_deletion_index"] == allowed
    assert ordinary["complete"] and ordinary["origin"]["original_source_id"] == 120
    assert (rank_one_parent["record_file"], rank_one_parent["record_sha256"]) == (parent["ordinary_record_file"], parent["ordinary_record_sha256"])
    m = list(reversed(parent["minimal_polynomial_descending"]))
    q = list(reversed(parent["factor_polynomial_descending"]))
    assert q == [-1658, 455, -38, 1] and len(m) == 7
    assert rank_one_parent["minimal_polynomial_descending"] == parent["minimal_polynomial_descending"]
    assert cross["factor_polynomial_descending"] == cross_audit["factor_polynomial_descending"] == list(reversed(q))
    assert parent["factor_degree"] == audited["factor_degree"] == 3
    assert poly_multiply(poly_multiply(poly_multiply(q, [5, 1]), [-11, 1]), [-13, 1]) == m
    assert ordinary["eleven_multiplicity"] == 14
    residual = [Fraction(0)] * 13 + poly_multiply([-1, 1], poly_scale(affine(q, 11, 2), Fraction(1, 4)))
    assert residual == list(map(Fraction, reversed(ordinary["F_coefficient"])))
    assert evaluate(q, 13) == 32
    assert ordinary["distinct_eigenvalue_count"] == 6 and 41 + 14 + 1 + 3 == 59
    original_target = []
    for factor, multiplicity in (([5, 1], 41), ([-11, 1], 14), ([-13, 1], 1), (q, 1)):
        original_target = poly_add(original_target, poly_scale(poly_multiply(derivative(factor), exact_quotient(m, factor)), multiplicity))
    target_ordinary = list(reversed(poly_scale(affine(original_target, 11, 2), Fraction(1, 32))))
    assert target_ordinary == list(map(Fraction, ordinary["target"])) == list(map(Fraction, audited["ordinary_target_rebuilt"]))
    deck = ordinary["deck"]
    assert all(type(index) is int and 0 <= index < len(deck) for index in allowed)
    assert all(len(deck[index]) == 6 and all(type(value) is int for value in deck[index]) for index in allowed)
    assert branch["representative_deletion_index"] == checked["representative_deletion_index"] == 0
    beta = [list(map(Fraction, branch["beta_ascending"][str(index)])) for index in allowed]
    assert all(len(vector) == 3 for vector in beta) and beta[0] == [1, 0, 0]
    assert beta == matrix(cross["beta_ascending_in_allowed_order"]) == matrix(cross_audit["beta_in_allowed_order"])
    h = {index: residue(original_horner(deck[index]), q) for index in allowed}
    assert all(h.values())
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
    assert trace == matrix(branch["trace_form"])
    assert trace == transpose(trace) and weighted_trace == transpose(weighted_trace)
    positive_minors = [trace[0][0], trace[0][0] * trace[1][1] - trace[0][1] ** 2, determinant3(trace)]
    assert all(value > 0 for value in positive_minors)
    trace_inverse = inverse3(trace)
    assert trace_inverse == matrix(branch["trace_form_inverse"])
    coordinates = [[a, b] for a in range(3) for b in range(a, 3)]
    scales = [lcm(trace_inverse[a][b].denominator, *((vector[a] * vector[b]).denominator for vector in beta))
              for a, b in coordinates]
    assert branch["frame_upper_triangle_coordinate"] == coordinates and branch["frame_row_scale"] == scales
    frame_columns = [[factor * vector[a] * vector[b] for (a, b), factor in zip(coordinates, scales)] for vector in beta]
    frame_target = [factor * trace_inverse[a][b] for (a, b), factor in zip(coordinates, scales)]
    assert all(value.denominator == 1 for values in frame_columns for value in values)
    assert all(value.denominator == 1 for value in frame_target + target_ordinary)
    assert frame_columns == branch["frame_column_by_allowed_index"] and frame_target == branch["frame_target"]
    columns = [deck[index] + list(map(int, values)) for index, values in zip(allowed, frame_columns)]
    target = list(map(int, target_ordinary + frame_target))
    assert columns == cross["full_ordinary_plus_frame_column_by_allowed_index"] == cross_audit["full_count_column_in_allowed_order"]
    assert target == cross["full_ordinary_plus_frame_target"] == cross_audit["full_count_target"]
    rank_certificate = full_column_rank(columns)
    assert rank_certificate["coefficient_rank"] == 6 and len(target) == 12
    counts = [14, 29, 9, 4, 3, 0]
    assert counts == cross["unique_count_in_allowed_order"] == cross_audit["unique_count_in_allowed_order"]
    assert sum(counts) == 59 and all(value >= 0 for value in counts)
    assert all(sum(count * column[j] for count, column in zip(counts, columns)) == wanted for j, wanted in enumerate(target))
    for key in ("coefficient_rank", "augmented_rank", "affine_solution_dimension", "all_original_equation_count"):
        assert rank_certificate[key] == cross_audit["full_count_system"][key]
    assert cross["count_coefficient_rank"] == 6 and cross["count_affine_dimension"] == 0
    witness = {index: Fraction(value) for index, value in branch["configuration"]["witness"]}
    assert len(witness) == len(branch["configuration"]["witness"])
    assert [witness.get(index, 0) for index in allowed] == counts
    assert multiply(multiply(transpose(beta), [[Fraction(counts[i] if i == j else 0) for j in range(6)] for i in range(6)]), beta) == trace_inverse

    assert not rank_one_parent["excluded"] and rank_one_parent["simple_integer_eigenvalue"] == [13]
    assert len(rank_one_parent["root"]) == 1
    root = rank_one_parent["root"][0]
    joint = rank_one_parent["joint_class"][0]
    assert joint["configuration"]["status"] == "rationally feasible"
    assert set(allowed) <= set(joint["allowed_deletion_index"])
    assert joint["squarefree_class_by_simple_eigenvalue"] == [1] and root["eigenvalue"] == 13
    numerator = [evaluate(original_horner(deck[index]), 13) for index in allowed]
    assert numerator == [root["diagonal"][index] for index in allowed] == [64, 0, 0, 64, 0, 0]
    assert numerator == cross["rational_projector_diagonal_in_allowed_order"] == cross_audit["diagonal_in_allowed_order"]
    denominator = evaluate(m_prime, 13)
    assert evaluate(m, 13) == 0
    assert denominator == root["minimal_polynomial_derivative"] == root["positive_rank_one_trace"] == 1152
    assert sum(count * value for count, value in zip(counts, numerator)) == denominator
    rank_one_diagonal = [value / denominator for value in numerator]
    assert rank_one_diagonal == [Fraction(1, 18), 0, 0, Fraction(1, 18), 0, 0]
    normalized_magnitude = [1 if value else 0 for value in rank_one_diagonal]
    assert list(map(Fraction, cross["normalized_rational_magnitude_in_allowed_order"])) == normalized_magnitude
    assert cross_audit["normalized_magnitude_in_allowed_order"] == normalized_magnitude
    assert all(value == Fraction(1, 18) * amplitude ** 2 for value, amplitude in zip(rank_one_diagonal, normalized_magnitude))
    present_positions = [j for j, count in enumerate(counts) if count]
    present = [allowed[j] for j in present_positions]
    present_counts = [counts[j] for j in present_positions]
    present_beta = [beta[j] for j in present_positions]
    assert present == [0, 11, 26, 71, 215] and [allowed[j] for j, count in enumerate(counts) if not count] == [295]
    cubic_core = multiply(multiply(present_beta, trace), transpose(present_beta))
    c = multiply(multiply(present_beta, weighted_trace), transpose(present_beta))
    assert cubic_core == transpose(cubic_core) and c == transpose(c)
    e13 = [rank_one_diagonal[j] for j in present_positions]
    e11 = [(5 - c[j][j] - 18 * e13[j]) / 16 for j in range(5)]
    e_minus5 = [1 - cubic_core[j][j] - e13[j] - e11[j] for j in range(5)]
    assert all(value >= 0 for values in (e11, e13, e_minus5) for value in values)
    assert sum(present_counts[j] * cubic_core[j][j] for j in range(5)) == 3
    assert sum(count * value for count, value in zip(present_counts, e11)) == 14
    assert sum(count * value for count, value in zip(present_counts, e13)) == 1
    assert sum(count * value for count, value in zip(present_counts, e_minus5)) == 41
    pair_rows, case_count = [], 0
    for i, left in enumerate(present):
        for j in range(i, len(present)):
            right = present[j]
            assert i != j or present_counts[i] >= 2
            supported = e13[i] != 0 and e13[j] != 0
            cases = []
            for sign in (-1, 1):
                for relative_sign in ((-1, 1) if supported else (0,)):
                    e13_cross = Fraction(relative_sign, 18)
                    assert e13_cross ** 2 == e13[i] * e13[j]
                    e11_cross = (sign - c[i][j] - 18 * e13_cross) / 16
                    minor = e11[i] * e11[j] - e11_cross ** 2
                    cases.append({"seidel_sign": sign, "relative_rank_one_sign": relative_sign,
                                  "E13_cross_entry": str(e13_cross), "E11_cross_entry": str(e11_cross),
                                  "E11_principal_minor": str(minor), "permitted": minor >= 0})
                    case_count += 1
            pair_rows.append({"type_pair": [left, right], "occurrence_count": [present_counts[i], present_counts[j]],
                              "distinct_coordinate_pair_present": True, "both_rank_one_supported": supported,
                              "weighted_cubic_cross_entry": str(c[i][j]), "case": cases,
                              "permitted_sign_pair": [[item["seidel_sign"], item["relative_rank_one_sign"]]
                                                      for item in cases if item["permitted"]]})
    assert len(pair_rows) == 15 and case_count == 36
    special = next(item for item in pair_rows if item["type_pair"] == [71, 71])
    i = present.index(71)
    assert c[i][i] == Fraction(12, 5) and e11[i] == Fraction(1, 10)
    assert special["permitted_sign_pair"] == [[1, -1]]
    cleared = []
    for item in special["case"]:
        sign, relative_sign = item["seidel_sign"], item["relative_rank_one_sign"]
        expression = 5 * sign - 12 - 5 * relative_sign
        square_value = expression ** 2
        assert (square_value <= 64) is item["permitted"]
        assert Fraction(item["E11_principal_minor"]) == Fraction(64 - square_value, 6400)
        cleared.append({"seidel_sign": sign, "relative_rank_one_sign": relative_sign,
                        "linear_expression": expression, "square": square_value,
                        "maximum_square": 64, "permitted": square_value <= 64})
    assert present_counts[i] == 4 and present_counts[i] > 2
    return {"source_id": 120, "norm_joint_class_index": 0, "number_field_class_index": 0,
            "inherited_projection_identity": identity, "complete_parent_frame_leaf_count": 1,
            "allowed_deletion_index": allowed, "unique_count_in_allowed_order": counts,
            "full_count_system": rank_certificate, "full_count_column_in_allowed_order": columns,
            "full_count_target": target, "present_deletion_index": present,
            "count_in_present_order": present_counts, "absent_deletion_index": [295],
            "factor_polynomial_descending": list(reversed(q)), "minimal_polynomial_descending": list(reversed(m)),
            "spectral_factor_multiplicity": {"x+5": 41, "x-11": 14, "x-13": 1, "q": 1},
            "beta_ascending_in_allowed_order": record(beta), "beta_ascending_in_present_order": record(present_beta),
            "full_minimal_derivative_inverse_mod_cubic": list(map(str, inverse_derivative)),
            "trace_weight_ascending": list(map(str, rho)), "newton_power_sum": sums,
            "trace_form": record(trace), "trace_form_inverse": record(trace_inverse),
            "trace_form_positive_leading_minor": list(map(str, positive_minors)),
            "weighted_trace_form": record(weighted_trace), "cubic_projector_type_core": record(cubic_core),
            "weighted_cubic_projector_type_core": record(c),
            "rank_one_diagonal_numerator_in_allowed_order": list(map(int, numerator)),
            "rank_one_trace_denominator": int(denominator),
            "normalized_rank_one_diagonal_in_allowed_order": list(map(str, rank_one_diagonal)),
            "E13_diagonal_in_present_order": list(map(str, e13)), "E11_diagonal_in_present_order": list(map(str, e11)),
            "E_minus5_diagonal_in_present_order": list(map(str, e_minus5)),
            "pair": pair_rows, "actual_type_pair_count": 15, "individual_sign_case_count": case_count,
            "type71_four_cleared_case": cleared,
            "type71_contradiction": {"occurrence_count": 4, "weighted_cubic_diagonal": "12/5",
                "E13_diagonal": "1/18", "E11_diagonal": "1/10", "only_permitted_sign_pair": [1, -1],
                "maximum_vertices_with_pairwise_opposite_sign": 2,
                "three_pair_relative_sign_product_required": -1,
                "three_pair_relative_sign_product_for_actual_vertex_signs": 1,
                "conclusion": "Four required type71 vertices cannot have pairwise opposite two-valued rank-one signs"}}


def compare_producer(current, rebuilt):
    assert current["preflight_complete"] is True and current["failure"] is None
    assert current["source_id"] == 120 and current["norm_joint_class_index"] == current["number_field_class_index"] == 0
    for key in ("all_retained_source120_frame_leaves_covered", "count_gram_equals_frozen_trace_form_inverse",
                "source120_pair_capacity_contradiction_verified", "source120_excluded", "single_process_single_core"):
        assert current[key] is True
    for key in ("linear_programs_run", "new_square_decision_or_factorization_run", "sign_assignment_search_run",
                "integer_count_or_graph_search_run", "other_parent_arithmetic_run",
                "independent_numeric_audit_complete", "canonical_exclusion_updated"):
        assert current[key] is False
    assert current["numerical_launch_count"] == 1
    for key in ("inherited_projection_identity", "allowed_deletion_index", "unique_count_in_allowed_order",
                "present_deletion_index", "absent_deletion_index", "factor_polynomial_descending",
                "minimal_polynomial_descending", "E13_diagonal_in_present_order", "E11_diagonal_in_present_order"):
        assert current[key] == rebuilt[key], key
    assert current["present_count"] == rebuilt["count_in_present_order"]
    assert current["characteristic_factor_multiplicity"] == rebuilt["spectral_factor_multiplicity"]
    rank = rebuilt["full_count_system"]
    assert current["full_count_coefficient_rank"] == rank["coefficient_rank"] == 6
    assert current["full_count_augmented_rank"] == rank["augmented_rank"] == 6
    assert current["full_count_affine_dimension"] == rank["affine_solution_dimension"] == 0
    columns = rebuilt["full_count_column_in_allowed_order"]
    target = rebuilt["full_count_target"]
    assert current["full_count_column_by_allowed_index"] == columns
    assert list(map(Fraction, current["full_count_target"])) == target
    certificate = current["count71_certificate"]
    multiplier = list(map(Fraction, certificate["row_multiplier"]))
    assert len(multiplier) == len(target) == 12
    column_evaluation = [sum(a * b for a, b in zip(multiplier, column)) for column in columns]
    target_evaluation = sum(a * b for a, b in zip(multiplier, target))
    assert column_evaluation == certificate["column_evaluation"] == [0, 0, 0, 1, 0, 0]
    assert target_evaluation == Fraction(certificate["target_evaluation"]) == 4
    rebuilt["count71_certificate"] = {"row_multiplier": list(map(str, multiplier)),
                                      "column_evaluation": list(map(int, column_evaluation)),
                                      "target_evaluation": str(target_evaluation),
                                      "all_original_columns_and_target_verified": True}
    for producer_key, independent_key in (("beta_ascending_in_allowed_order", "beta_ascending_in_allowed_order"),
                                          ("frozen_trace_form", "trace_form"),
                                          ("weighted_trace_form", "weighted_trace_form"),
                                          ("weighted_cubic_kernel_in_present_order", "weighted_cubic_projector_type_core")):
        assert matrix(current[producer_key]) == matrix(rebuilt[independent_key]), producer_key
    q = rebuilt["factor_polynomial_descending"][::-1]
    theta_action = matrix([[0, 0, -q[0]], [1, 0, -q[1]], [0, 1, -q[2]]])
    assert matrix(current["theta_column_action"]) == theta_action
    shifted_action = [[theta_action[i][j] + 5 * int(i == j) for j in range(3)] for i in range(3)]
    assert multiply(matrix(rebuilt["trace_form"]), shifted_action) == matrix(rebuilt["weighted_trace_form"])
    rebuilt["theta_column_action_independently_verified"] = record(theta_action)
    assert current["rank_one_positive_trace"] == rebuilt["rank_one_trace_denominator"] == 1152
    assert current["rank_one_unnormalized_diagonal_in_allowed_order"] == rebuilt["rank_one_diagonal_numerator_in_allowed_order"]
    present = rebuilt["present_deletion_index"]
    assert current["E11_zero_diagonal_present_type"] == [index for index, value in zip(present, rebuilt["E11_diagonal_in_present_order"]) if Fraction(value) == 0] == []
    assert current["actual_type_pair_count"] == rebuilt["actual_type_pair_count"] == 15
    assert current["local_sign_case_count"] == rebuilt["individual_sign_case_count"] == 36
    assert len(current["pair"]) == len(rebuilt["pair"]) == 15
    for supplied, checked in zip(current["pair"], rebuilt["pair"]):
        assert supplied["type_pair"] == checked["type_pair"]
        left, right = checked["type_pair"]
        n_left, n_right = checked["occurrence_count"]
        pair_count = n_left * n_right if left != right else n_left * (n_left - 1) // 2
        assert supplied["distinct_coordinate_pair_count"] == pair_count > 0
        assert supplied["rational13_supported_at_both"] is checked["both_rank_one_supported"]
        assert Fraction(supplied["weighted_cubic_entry"]) == Fraction(checked["weighted_cubic_cross_entry"])
        supported = checked["both_rank_one_supported"]
        checked_cases = {(item["seidel_sign"], item["relative_rank_one_sign"]): item for item in checked["case"]}
        seen = set()
        for case in supplied["case"]:
            sign, tau = case["seidel_sign"], case["relative_sign_product"]
            assert type(sign) is int and sign in (-1, 1)
            if supported:
                assert type(tau) is int and tau in (-1, 1)
            else:
                assert tau is None
            identity = sign, tau if supported else 0
            assert identity not in seen and identity in checked_cases
            seen.add(identity)
            independently = checked_cases[identity]
            assert Fraction(case["18_times_E13_entry"]) == 18 * Fraction(independently["E13_cross_entry"])
            assert Fraction(case["16_times_E11_entry"]) == 16 * Fraction(independently["E11_cross_entry"])
            assert Fraction(case["scaled_PSD_determinant"]) == 256 * Fraction(independently["E11_principal_minor"])
            assert case["permitted"] is independently["permitted"]
        assert seen == set(checked_cases)
        assert supplied["permitted_seidel_sign"] == sorted({item[0] for item in checked["permitted_sign_pair"]})
        expected_tau = sorted({item[1] for item in checked["permitted_sign_pair"]}) if supported else None
        assert supplied["permitted_relative_sign_product"] == expected_tau
    checked_integer = {(item["seidel_sign"], item["relative_rank_one_sign"]): item for item in rebuilt["type71_four_cleared_case"]}
    assert len(current["type71_integer_PSD_case"]) == len(checked_integer) == 4
    seen = set()
    for case in current["type71_integer_PSD_case"]:
        identity = case["seidel_sign"], case["relative_sign_product"]
        assert identity not in seen and identity in checked_integer
        seen.add(identity)
        independently = checked_integer[identity]
        assert case["integer_residual"] == independently["linear_expression"]
        assert case["squared_residual"] == independently["square"]
        assert case["square_bound"] == independently["maximum_square"] == 64
        assert case["permitted"] is independently["permitted"]
    assert seen == set(checked_integer)
    capacity = current["capacity_certificate"]
    assert capacity["deletion_index"] == 71 and capacity["required_occurrence_count"] == 4
    assert capacity["permitted_pair_relative_sign_product"] == [-1]
    assert capacity["relative_sign_alphabet"] == [-1, 1]
    assert capacity["maximum_compatible_occurrence_count"] == len(capacity["relative_sign_alphabet"]) == 2
    assert capacity["required_occurrence_count"] > capacity["maximum_compatible_occurrence_count"]
    assert capacity["uses_prior_zero_signed_sum"] is False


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
    assert cross["source120_retained"] is True and cross["orthogonality"]["excluded"] is False
    assert cross_audit["source120"]["source_excluded_by_this_test"] is False
    for source in (cross, cross_audit, frame, frame_audit, current):
        for key in ("input_sha256", "verified_input_sha256"):
            for name, digest in source.get(key, {}).items():
                verify(name, digest)
    for source in (cross, cross_audit):
        for key in ("input_sha256", "verified_input_sha256"):
            for name, digest in source.get(key, {}).items():
                assert current["input_sha256"][name] == digest
    for name, digest in FROZEN.items():
        assert current["input_sha256"][name] == digest
    assert current["producer_sha256"] == arguments.expected_producer_sha256
    parent, audited = candidate(frame), candidate(frame_audit)
    name, digest = parent["ordinary_record_file"], parent["ordinary_record_sha256"]
    assert cross_audit["verified_input_sha256"][name] == digest
    verify(name, digest)
    ordinary = document(name)
    rebuilt = independent_arithmetic(parent, audited, ordinary, candidate(rank_one), cross["orthogonality"], cross_audit["source120"])
    compare_producer(current, rebuilt)
    result.update({"reconstruction": rebuilt, "audit_complete": True, "independent_arithmetic_pass": True,
                   "complete_source120_leaf_coverage_verified": True, "full_count_uniqueness_reverified": True,
                   "full_minimal_derivative_newton_trace_reconstruction_verified": True,
                   "normalized_rational_projector_diagonal_reverified": True,
                   "all_15_actual_type_pairs_and_36_sign_cases_verified": True,
                   "type71_four_case_exhaustion_verified": True, "source120_whole_parent_contradiction": True})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-producer-sha256", required=True)
    parser.add_argument("--expected-output-sha256", required=True)
    arguments = parser.parse_args()
    for value in (arguments.expected_producer_sha256, arguments.expected_output_sha256):
        assert len(value) == 64 and all(character in "0123456789abcdef" for character in value)
    destination = Path(__file__).with_suffix(".json")
    assert not destination.exists(), "Frozen audit output cannot be overwritten"
    result = {"audit_complete": False, "independent_arithmetic_pass": False, "failure": None,
              "source_id": 120, "norm_joint_class_index": 0, "number_field_class_index": 0,
              "source120_whole_parent_contradiction": False, "verified_input_sha256": {},
              "expected_producer_sha256": arguments.expected_producer_sha256,
              "expected_output_sha256": arguments.expected_output_sha256,
              "cpu_limit_seconds_including_import_and_output": CPU_LIMIT,
              "working_cpu_limit_seconds_including_import": WORKING_CPU_LIMIT,
              "numerical_launch_count": 1, "single_process_single_core": True,
              "imports_producer_prior_audit_sage_or_solver": False,
              "linear_programs_run": False, "integer_or_graph_search_run": False,
              "new_square_decision_or_factorization_run": False, "sign_assignment_search_run": False,
              "scope": "Source120's sole surviving complete frame leaf; no source69 or other parent calculation",
              "count_method": "All ordinary and frame rows rebuilt; full-column rank by integer elimination and all forced-count equations checked",
              "cubic_method": "Full minimal derivative polynomial Euclid plus Newton power sums; no producer multiplication matrix imported",
              "rational_projector_method": "Original deletion polynomial at13 divided by full minimal derivative1152",
              "pair_method": "Every actual present-type pair and all possible Seidel/relative rank-one signs; no sign assignment enumeration",
              "theory_dependency": "Orthogonal spectral projector positivity and the two-sign pigeonhole closure receive separate pure-theory review",
              "canonical_scope": "This verifies source120 only; it does not write a global exclusion ledger"}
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
        result["source120_whole_parent_contradiction"] = False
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
