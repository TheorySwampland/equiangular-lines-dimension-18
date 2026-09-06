"""Single bounded arithmetic audit of the source-69 projector contradiction.

Only standard-library rational arithmetic is used. Frozen row and symmetry
audits supply the complete branch coverage and unique count vectors. The
normalized coordinates are rebound to the original power-basis field vectors
before every new matrix, projector diagonal, and chosen pair is checked.
No producer, previous audit, Sage, solver, or row enumeration is imported.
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
from pathlib import Path


FROZEN = {
    "spectral_number_field_frame_row.json": "7f15f264a8eeb1afb97c60cd19a57ac1970ca8c4687b72e053205633ff46e9e9",
    "spectral_number_field_frame_row_audit.json": "b47b5d575131b1943a6e8a3ae35425d4857cd59272d5f331d96f2afdaef687d5",
    "spectral_number_field_frame_row.py": "232337c6c1bb2cd0c487b7ee883b7fac3cf60063013e65d1c8526508a6d32033",
    "spectral_number_field_frame_row_audit.py": "23dd92ca7256eef0e7e8043cb84139a345eaa967a973b1a5aa85e125292dc1d5",
    "spectral_number_field_frame_symmetry.json": "32b62f95cdfe1edb6cdf7f6d66e3dba82196a1025648f672c22bab52c74abe2d",
    "spectral_number_field_frame_symmetry_audit.json": "c57207a5d45e15c592a7de21b8593bb93948a97cc2ca0581a8f6646881a2acea",
    "spectral_number_field_frame_symmetry.py": "327db050c2595e1c54a037d93ec9e9d0531eb562fbb67f8e275045fe75cd7117",
    "spectral_number_field_frame_symmetry_audit.py": "f5e2128e9ceddb114d97bfad8b2431581c83b59d4143cf3efff8bdf42f7ed262",
}
PRODUCER_NAME = "spectral_number_field_frame_block_preflight.py"
PRODUCTION_NAME = "spectral_number_field_frame_block_preflight.json"
IDENTITY = [[Fraction(int(i == j)) for j in range(3)] for i in range(3)]


def matrix(values):
    result = [list(map(Fraction, row)) for row in values]
    assert result and result[0] and all(len(row) == len(result[0]) for row in result)
    return result


def transpose(values):
    return [list(row) for row in zip(*values)]


def multiply(a, b):
    assert a and b and len(a[0]) == len(b)
    return [[sum(x * y for x, y in zip(row, column)) for column in transpose(b)] for row in a]


def add(a, b):
    assert len(a) == len(b) and all(len(left) == len(right) for left, right in zip(a, b))
    return [[x + y for x, y in zip(left, right)] for left, right in zip(a, b)]


def scale(a, scalar):
    return [[scalar * value for value in row] for row in a]


def determinant3(a):
    assert len(a) == 3 and all(len(row) == 3 for row in a)
    return (a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1])
            - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
            + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0]))


def inverse3(a):
    determinant = determinant3(a)
    assert determinant != 0
    cofactor = []
    for i in range(3):
        row = []
        for j in range(3):
            minor = [[a[r][c] for c in range(3) if c != j] for r in range(3) if r != i]
            row.append((-1) ** (i + j) * (minor[0][0] * minor[1][1] - minor[0][1] * minor[1][0]))
        cofactor.append(row)
    inverse = scale(transpose(cofactor), Fraction(1) / determinant)
    assert multiply(a, inverse) == multiply(inverse, a) == IDENTITY
    return inverse


def bilinear(left, kernel, right):
    return sum(left[i] * kernel[i][j] * right[j] for i in range(3) for j in range(3))


def theta_times(vector):
    a, b, c = vector
    return [818 * c, a - 279 * c, b + 30 * c]


def record(values):
    return [[str(value) for value in row] for row in values]


def unique_branch(document, old_index):
    branches = [branch for branch in document["branch"] if branch["old_joint_class_index"] == old_index
                and branch["number_field_class_index"] == 0]
    assert len(branches) == 1
    return branches[0]


def independent_arithmetic(row, row_audit, frame_parent, frame_audit_parent):
    assert row["factor_polynomial_descending"] == frame_parent["factor_polynomial_descending"] == [1, -30, 279, -818]
    assert row["characteristic_factor_multiplicity"] == {"x+5": 41, "x-11": 10, "x-13": 5, "q": 1}
    assert row["minimal_polynomial_identity_verified"] and row["residual_factorization_identity_verified"]
    spectrum = row_audit["spectrum"]
    assert spectrum["F_factorization_verified"] and spectrum["minimal_polynomial_verified"]
    assert spectrum["cubic_squarefree_verified"] and spectrum["spectral_factor_multiplicity"] == 1
    assert spectrum["linear_eigenvalue_multiplicity"] == [[-5, 41], [11, 10], [13, 5]]
    assert spectrum["degree_and_multiplicity_sum"] == 59
    assert len(row["branch"]) == len(row_audit["branch"]) == len(frame_parent["branch"]) == len(frame_audit_parent["branch"]) == 2
    branch = unique_branch(row, 0)
    checked = unique_branch(row_audit, 0)
    original = unique_branch(frame_parent, 0)
    checked_original = unique_branch(frame_audit_parent, 0)
    assert branch["excluded"] is checked["row_condition_excludes_branch"] is False
    assert checked["producer_count_rref_and_all_row_pattern_lists_verified"] is True
    assert checked["count_system"]["coefficient_rank"] == branch["ordinary_plus_frame_count_rank"] == 7
    assert checked["count_system"]["affine_solution_dimension"] == branch["count_affine_dimension"] == 0
    assert checked["all_ordinary_and_frame_rows_verified"] is True
    allowed = branch["allowed_deletion_index"]
    counts = branch["unique_count_in_allowed_order"]
    assert allowed == checked["allowed_deletion_index"] == original["allowed_deletion_index"] == checked_original["allowed_deletion_index"] == [0, 15, 49, 63, 95, 101, 245]
    assert counts == checked["unique_count_in_allowed_order"] == [30, 16, 5, 0, 2, 5, 1]
    assert all(type(value) is int and value >= 0 for value in counts) and sum(counts) == 59
    pivot = branch["pivot_deletion_index"]
    assert pivot == checked["row_enumeration"]["pivot_deletion_index"] == [0, 15, 49]
    raw_beta = {index: list(map(Fraction, original["beta_ascending"][str(index)])) for index in allowed}
    assert all(len(vector) == 3 for vector in raw_beta.values())
    pivot_matrix = transpose([raw_beta[index] for index in pivot])
    pivot_inverse = inverse3(pivot_matrix)
    normalized = matrix(branch["normalized_beta_matrix"])
    assert len(normalized) == 3 and all(len(values) == len(allowed) for values in normalized)
    rebuilt_normalized = multiply(pivot_inverse, transpose([raw_beta[index] for index in allowed]))
    assert normalized == rebuilt_normalized
    all_beta = {index: [normalized[a][j] for a in range(3)] for j, index in enumerate(allowed)}
    assert [all_beta[index] for index in pivot] == IDENTITY
    present = [index for index, count in zip(allowed, counts) if count]
    assert present == [0, 15, 49, 95, 101, 245]
    assert branch["absent_deletion_index_not_tested_as_rows"] == [63]
    rows = {item["deletion_index"]: item for item in branch["row"]}
    assert len(rows) == len(branch["row"]) == 6 and list(rows) == present
    targets = {}
    for index in present:
        theta_beta = theta_times(raw_beta[index])
        assert theta_beta == list(map(Fraction, rows[index]["theta_beta_ascending"]))
        rebuilt = [values[0] for values in multiply(pivot_inverse, [[value] for value in theta_beta])]
        assert rebuilt == list(map(Fraction, rows[index]["normalized_target"]))
        assert rows[index]["occurrence_count"] == counts[allowed.index(index)]
        targets[index] = rebuilt
    # T acts on the right because U has the normalized coordinates as rows.
    multiplication = [targets[index] for index in pivot]
    assert all(multiply([all_beta[index]], multiplication)[0] == targets[index] for index in present)
    square = multiply(multiplication, multiplication)
    cube = multiply(square, multiplication)
    assert add(add(cube, scale(square, -30)), add(scale(multiplication, 279), scale(IDENTITY, -818))) == scale(IDENTITY, 0)
    gram = [[sum(count * all_beta[index][a] * all_beta[index][b] for index, count in zip(allowed, counts))
             for b in range(3)] for a in range(3)]
    assert gram == transpose(gram)
    leading_minors = [gram[0][0], gram[0][0] * gram[1][1] - gram[0][1] * gram[1][0], determinant3(gram)]
    assert all(value > 0 for value in leading_minors)
    gram_inverse = inverse3(gram)
    assert multiply(gram, multiplication) == multiply(transpose(multiplication), gram)
    spectral_kernel = multiply(add(multiplication, scale(IDENTITY, 5)), gram_inverse)
    c13 = multiply(add(add(square, scale(multiplication, -6)), scale(IDENTITY, -55)), gram_inverse)
    c11 = multiply(add(add(square, scale(multiplication, -8)), scale(IDENTITY, -65)), gram_inverse)
    shifted = add(multiplication, scale(IDENTITY, 5))
    f = multiply(multiply(shifted, shifted), gram_inverse)
    assert f == add(c13, scale(spectral_kernel, 16))
    assert c11 == add(f, scale(spectral_kernel, -18))
    for kernel in (gram_inverse, spectral_kernel, c11, c13, f):
        assert kernel == transpose(kernel)
    diagonal = []
    for index in present:
        beta = all_beta[index]
        p = bilinear(beta, gram_inverse, beta)
        q11 = bilinear(beta, c11, beta)
        q13 = bilinear(beta, c13, beta)
        e11 = (7 + q11) / 32
        e13 = (3 - q13) / 36
        e_minus5 = 1 - p - e11 - e13
        d = bilinear(beta, spectral_kernel, beta)
        f_diagonal = bilinear(beta, f, beta)
        assert e11 == (7 - 18 * d + f_diagonal) / 32
        assert e13 == (3 + 16 * d - f_diagonal) / 36
        assert all(0 <= value <= 1 for value in (p, e11, e13, e_minus5))
        assert 16 * e11 + 18 * e13 + d == 5
        diagonal.append({"deletion_index": index, "occurrence_count": counts[allowed.index(index)],
                         "beta_row": list(map(str, beta)), "P_q_diagonal": str(p),
                         "C11_diagonal": str(q11), "C13_diagonal": str(q13),
                         "E11_diagonal": str(e11), "E13_diagonal": str(e13),
                         "E_minus5_diagonal": str(e_minus5), "D_diagonal": str(d),
                         "F_diagonal": str(f_diagonal)})
    traces = {key: sum(item["occurrence_count"] * Fraction(item[key]) for item in diagonal)
              for key in ("P_q_diagonal", "E11_diagonal", "E13_diagonal", "E_minus5_diagonal")}
    assert list(traces.values()) == [3, 10, 5, 41]
    by_type = {item["deletion_index"]: item for item in diagonal}
    left_type, right_type = 49, 15
    assert Fraction(by_type[left_type]["E11_diagonal"]) == 0
    assert Fraction(by_type[right_type]["E13_diagonal"]) == 0
    cross = bilinear(all_beta[left_type], spectral_kernel, all_beta[right_type])
    assert cross == 0
    assert by_type[left_type]["occurrence_count"] == 5 and by_type[right_type]["occurrence_count"] == 16
    pair = {"left_deletion_index": left_type, "right_deletion_index": right_type,
            "left_occurrence_count": 5, "right_occurrence_count": 16,
            "distinct_coordinate_pair_count": 80, "left_E11_diagonal": "0",
            "right_E13_diagonal": "0", "D_cross_entry": str(cross),
            "forced_Seidel_off_diagonal_entry": "0", "allowed_Seidel_off_diagonal_entry": [-1, 1]}

    # Recheck the inherited short branch-1 certificate, without row enumeration.
    other = unique_branch(row, 1)
    other_audit = unique_branch(row_audit, 1)
    other_original = unique_branch(frame_parent, 1)
    assert other["excluded"] is other_audit["row_condition_excludes_branch"] is True
    assert other_audit["producer_count_rref_and_all_row_pattern_lists_verified"] is True
    assert other_audit["count_system"]["affine_solution_dimension"] == other["count_affine_dimension"] == 0
    assert other_audit["count_system"]["coefficient_rank"] == 6
    other_allowed = other["allowed_deletion_index"]
    other_counts = other["unique_count_in_allowed_order"]
    assert other_allowed == other_audit["allowed_deletion_index"] == other_original["allowed_deletion_index"] == [1, 7, 48, 69, 121, 246]
    assert other_counts == other_audit["unique_count_in_allowed_order"] == [33, 11, 3, 5, 6, 1]
    other_beta = [list(map(Fraction, other_original["beta_ascending"][str(index)])) for index in other_allowed]
    functional = [value[1] + 21 * value[2] for value in other_beta]
    assert functional == [0, 0, 0, 0, -1, 1]
    required_type = 246
    required_index = other_allowed.index(required_type)
    assert other_counts[required_index] == 1
    theta_beta = theta_times(other_beta[required_index])
    required = theta_beta[1] + 21 * theta_beta[2]
    capacities = [count - int(j == required_index) for j, count in enumerate(other_counts)]
    bound = sum(abs(value) * capacity for value, capacity in zip(functional, capacities))
    assert required == 10 and bound == 6 and abs(required) > bound
    closure = {"required_deletion_index": required_type,
               "coefficient_functional_on_1_theta_theta2": [0, 1, 21],
               "signed_row_functional_in_allowed_order": list(map(int, functional)),
               "required_value": int(required), "absolute_capacity_bound": int(bound)}
    assert closure in other_audit["independent_short_impossibility_certificate"]
    return {"allowed_deletion_index": allowed, "unique_count_in_allowed_order": counts,
            "present_deletion_index": present, "absent_deletion_index": [63],
            "pivot_deletion_index": pivot, "original_pivot_matrix": record(pivot_matrix),
            "original_pivot_matrix_inverse": record(pivot_inverse),
            "beta_ascending_power_basis": record([raw_beta[index] for index in present]),
            "normalized_beta_matrix": record(normalized),
            "present_type_coordinate_row": record([all_beta[index] for index in present]),
            "T": record(multiplication), "T_squared": record(square), "M": record(gram),
            "M_inverse": record(gram_inverse), "M_positive_leading_minor": list(map(str, leading_minors)),
            "D": record(spectral_kernel), "F": record(f), "C13": record(c13), "C11": record(c11),
            "projector_diagonal_by_present_type": diagonal,
            "weighted_projector_trace": {key: str(value) for key, value in traces.items()},
            "contradictory_pair": pair, "independent_branch1_short_certificate": closure}


def compare_producer(current, rebuilt, symmetry, row):
    assert current["source_id"] == 69 and current["old_joint_class_index"] == current["number_field_class_index"] == 0
    assert current["preflight_complete"] is True and current["failure"] is None
    for key in ("source69_remaining_branch_contradiction_verified", "source69_whole_parent_contradiction",
                "old_other_branch_exclusion_verified_from_frozen_audit", "single_numeric_launch", "single_core"):
        assert current[key] is True
    for key in ("linear_programs_run", "new_pattern_enumeration_run", "graph_or_integer_search_run",
                "canonical_exclusion_updated", "independent_numeric_audit_complete"):
        assert current[key] is False
    present = rebuilt["present_deletion_index"]
    allowed = rebuilt["allowed_deletion_index"]
    indices = [allowed.index(index) for index in present]
    counts = [rebuilt["unique_count_in_allowed_order"][j] for j in indices]
    assert current["present_deletion_index"] == symmetry["present_deletion_index"] == present
    assert symmetry["allowed_deletion_index"] == allowed
    assert symmetry["unique_count_in_allowed_order"] == rebuilt["unique_count_in_allowed_order"]
    assert current["count_in_present_order"] == counts
    for producer_key, rebuilt_key in (("beta_ascending_power_basis", "beta_ascending_power_basis"),
                                      ("normalized_type_coefficient", "present_type_coordinate_row"),
                                      ("theta_action_matrix", "T"), ("coefficient_gram", "M"),
                                      ("coefficient_gram_inverse", "M_inverse"), ("weighted_cubic_core_D", "D"),
                                      ("quadratic_core_C13", "C13"), ("quadratic_core_C11", "C11")):
        assert matrix(current[producer_key]) == matrix(rebuilt[rebuilt_key]), producer_key
    beta = matrix(rebuilt["present_type_coordinate_row"])
    gram_inverse = matrix(rebuilt["M_inverse"])
    multiplication = matrix(rebuilt["T"])
    d = matrix(rebuilt["D"])
    cubic = multiply(multiply(beta, gram_inverse), transpose(beta))
    weighted = multiply(multiply(beta, d), transpose(beta))
    upper_kernel = multiply(add(scale(IDENTITY, 13), scale(multiplication, -1)), gram_inverse)
    upper = multiply(multiply(beta, upper_kernel), transpose(beta))
    assert cubic == transpose(cubic) and weighted == transpose(weighted) and upper == transpose(upper)
    for key, values in (("cubic_projector_type_core", cubic),
                        ("weighted_cubic_projector_type_core", weighted),
                        ("upper_cubic_projector_type_core", upper)):
        assert matrix(current[key]) == values, key
        rebuilt[key] = record(values)
    diagonals = rebuilt["projector_diagonal_by_present_type"]
    assert current["projector_diagonal_by_type"] == {
        "minus5": [item["E_minus5_diagonal"] for item in diagonals],
        "11": [item["E11_diagonal"] for item in diagonals],
        "13": [item["E13_diagonal"] for item in diagonals]}
    zero_types = {label: [item["deletion_index"] for item in diagonals if Fraction(item[key]) == 0]
                  for label, key in (("11", "E11_diagonal"), ("13", "E13_diagonal"))}
    assert current["zero_projector_type"] == zero_types
    pair = rebuilt["contradictory_pair"]
    assert current["zero_cross_certificate"] == {
        "type_pair": [pair["left_deletion_index"], pair["right_deletion_index"]],
        "positive_occurrence_count": [pair["left_occurrence_count"], pair["right_occurrence_count"]],
        "E11_diagonal_at_first_type": pair["left_E11_diagonal"],
        "E13_diagonal_at_second_type": pair["right_E13_diagonal"],
        "weighted_cubic_cross_entry": pair["D_cross_entry"],
        "forced_seidel_cross_entry": pair["forced_Seidel_off_diagonal_entry"],
        "permitted_seidel_cross_entry": pair["allowed_Seidel_off_diagonal_entry"]}

    # Check all 21 recorded two-coordinate PSD tests, including the absent
    # distinct-coordinate self-pair of the unique type245 vertex.
    pair_rows = []
    pair_allowed = {}
    for i, left in enumerate(present):
        for j in range(i, len(present)):
            right = present[j]
            tests = []
            assert 5 - weighted[i][i] >= 0 and 5 - weighted[j][j] >= 0
            assert 13 - upper[i][i] >= 0 and 13 - upper[j][j] >= 0
            for sign in (-1, 1):
                lower_minor = (5 - weighted[i][i]) * (5 - weighted[j][j]) - (sign - weighted[i][j]) ** 2
                upper_minor = (13 - upper[i][i]) * (13 - upper[j][j]) - (-sign - upper[i][j]) ** 2
                tests.append({"sign": sign, "residual_A_determinant": str(lower_minor),
                              "residual_upper_determinant": str(upper_minor),
                              "permitted": lower_minor >= 0 and upper_minor >= 0})
            signs = [item["sign"] for item in tests if item["permitted"]]
            vanishes = ((left in zero_types["11"] or right in zero_types["11"])
                        and (left in zero_types["13"] or right in zero_types["13"]))
            pair_rows.append({"type_pair": [left, right],
                              "distinct_coordinate_pair_present": i != j or counts[i] >= 2,
                              "sign_test": tests, "permitted_sign": signs,
                              "both_residual_projector_entries_forced_zero": vanishes,
                              "forced_seidel_entry_if_residual_zero": str(weighted[i][j]) if vanishes else None})
            pair_allowed[left, right] = signs
    assert len(pair_rows) == 21 and current["pair"] == pair_rows
    rebuilt["pair"] = pair_rows

    # Evaluate the existing 47-variable witness only; no new optimization,
    # pattern enumeration, or assignment of individual edges is performed.
    variables = symmetry["variable"]
    assert len(variables) == 47
    assert [item["variable_index"] for item in variables] == list(range(47))
    configuration = symmetry["configuration"]
    assert configuration["status"] == "rationally feasible"
    weights = [Fraction(0)] * 47
    used_indices = set()
    for index, value in configuration["witness"]:
        assert type(index) is int and 0 <= index < 47 and index not in used_indices
        used_indices.add(index)
        weights[index] = Fraction(value)
        assert weights[index] > 0
    assert sum(weights) == 59
    columns = symmetry["column_by_variable_index"]
    target = list(map(Fraction, symmetry["target"]))
    assert len(columns) == 47 and all(len(column) == len(target) for column in columns)
    assert [sum(weight * column[j] for weight, column in zip(weights, columns)) for j in range(len(target))] == target
    original_rows = {item["deletion_index"]: item for item in unique_branch(row, 0)["row"]}
    patterns = []
    variables_by_type = {index: [] for index in present}
    for k, item in enumerate(variables):
        index = item["deletion_index"]
        assert index in present
        pattern = item["signed_sum_pattern_in_allowed_order"]
        source_index = item["source_pattern_index"]
        assert type(source_index) is int and 0 <= source_index < len(original_rows[index]["all_feasible_signed_sum_pattern_in_allowed_order"])
        assert pattern == original_rows[index]["all_feasible_signed_sum_pattern_in_allowed_order"][source_index]
        assert len(pattern) == len(allowed) and all(type(value) is int for value in pattern)
        assert pattern[allowed.index(63)] == 0
        values = [Fraction(pattern[j]) for j in indices]
        i = present.index(index)
        assert multiply([values], beta)[0] == multiply([beta[i]], multiplication)[0]
        assert all(abs(values[j]) <= counts[j] - int(i == j)
                   and (values[j] - counts[j] + int(i == j)) % 2 == 0 for j in range(6))
        patterns.append(values)
        variables_by_type[index].append(k)
    assert all(sum(weights[k] for k in variables_by_type[index]) == counts[i] for i, index in enumerate(present))
    first = [[sum(weights[k] * patterns[k][j] for k in variables_by_type[index]) for j in range(6)]
             for index in present]
    second = [[sum(weight * pattern[i] * pattern[j] for weight, pattern in zip(weights, patterns))
               for j in range(6)] for i in range(6)]
    assert first == transpose(first) and second == transpose(second)
    retained, rejected = [], []
    for k, item in enumerate(variables):
        index = item["deletion_index"]
        i = present.index(index)
        keep = True
        for j, target_type in enumerate(present):
            capacity = counts[j] - int(i == j)
            signs = pair_allowed[tuple(sorted((index, target_type)))]
            if capacity and (not signs or len(signs) == 1 and patterns[k][j] != capacity * signs[0]):
                keep = False
        (retained if keep else rejected).append(k)
    type0_zero95 = sum(weights[k] for k in variables_by_type[0] if patterns[k][present.index(95)] == 0)
    n = [[Fraction(counts[i] if i == j else 0) for j in range(6)] for i in range(6)]
    # Derive a basis of ker(B^T) from the identity pivot rows; do not import
    # the producer's prescribed basis or its compressed matrices.
    null_basis = [[-beta[j + 3][i] for j in range(3)] for i in range(3)] + IDENTITY
    assert multiply(transpose(beta), null_basis) == scale(IDENTITY, 0)
    c = [[value / counts[i] for value in values] for i, values in enumerate(null_basis)]
    orthogonal_gram = multiply(multiply(transpose(c), n), c)
    assert multiply(multiply(transpose(beta), n), c) == scale(IDENTITY, 0)
    compressed = {}
    fixed_minor_indices = [[0], [1], [2], [0, 1], [0, 2], [1, 2], [0, 1, 2]]
    for label, numerator, denominator in (
        ("11", add(add(scale(first, 8), scale(second, -1)), scale(n, 65)), 32),
        ("13", add(add(second, scale(first, -6)), scale(n, -55)), 36),
        ("minus5", add(add(second, scale(first, -24)), scale(n, 143)), 288),
    ):
        value = scale(multiply(multiply(transpose(c), numerator), c), Fraction(1, denominator))
        assert value == transpose(value)
        minors = []
        for subset in fixed_minor_indices:
            if len(subset) == 1:
                determinant = value[subset[0]][subset[0]]
            elif len(subset) == 2:
                i, j = subset
                determinant = value[i][i] * value[j][j] - value[i][j] * value[j][i]
            else:
                determinant = determinant3(value)
            minors.append({"index": subset, "value": str(determinant)})
        compressed[label] = {"matrix": record(value), "principal_minor": minors,
                             "positive_semidefinite": all(Fraction(item["value"]) >= 0 for item in minors)}
    assert add(add(matrix(compressed["11"]["matrix"]), matrix(compressed["13"]["matrix"])),
               matrix(compressed["minus5"]["matrix"])) == orthogonal_gram
    witness_check = {"old_full_equation_witness_verified": True, "pattern_variable_count": 47,
                     "type_aggregate_first_moment": record(first), "type_aggregate_second_moment": record(second),
                     "orthogonal_type_basis_C": record(c), "orthogonal_type_gram": record(orthogonal_gram),
                     "compressed_projector": compressed, "type0_rows_with_zero_type95_sum": str(type0_zero95),
                     "pair_bound_retained_variable_index": retained, "pair_bound_rejected_variable_index": rejected}
    assert current["incumbent_pattern_witness_preflight"] == witness_check
    rebuilt["incumbent_pattern_witness_preflight"] = witness_check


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

    expected = {**FROZEN, PRODUCER_NAME: arguments.expected_producer_sha256,
                PRODUCTION_NAME: arguments.expected_output_sha256}
    for name, digest in expected.items():
        verify(name, digest)
    current = document(PRODUCTION_NAME)
    row = document("spectral_number_field_frame_row.json")
    row_audit = document("spectral_number_field_frame_row_audit.json")
    symmetry = document("spectral_number_field_frame_symmetry.json")
    symmetry_audit = document("spectral_number_field_frame_symmetry_audit.json")
    for producer, name in ((row, "spectral_number_field_frame_row.py"),
                           (symmetry, "spectral_number_field_frame_symmetry.py")):
        assert producer["producer_sha256"] == FROZEN[name]
        assert producer["assessment_complete"] and producer["source_id"] == 69
    for audit, name in ((row_audit, "spectral_number_field_frame_row_audit.py"),
                       (symmetry_audit, "spectral_number_field_frame_symmetry_audit.py")):
        assert audit["auditor_sha256"] == FROZEN[name]
        assert audit["audit_complete"] and audit["source_id"] == 69
    assert row["retained_old_joint_class_index"] == [0] and row["source_excluded"] is False
    assert row_audit["row_condition_excludes_source69"] is False
    assert symmetry["old_joint_class_index"] == symmetry["number_field_class_index"] == 0
    assert symmetry["retained_branch_excluded"] is symmetry["source_excluded"] is False
    assert symmetry["other_source69_branch_exclusion_inherited"] is True
    assert symmetry_audit["branch0_excluded"] is False
    assert symmetry_audit["source69_excluded_with_inherited_branch1_exclusion"] is False
    for source in (row, row_audit, symmetry, symmetry_audit, current):
        for key in ("input_sha256", "verified_input_sha256"):
            for name, digest in source.get(key, {}).items():
                verify(name, digest)
    for source in (row, row_audit, symmetry, symmetry_audit):
        for key in ("input_sha256", "verified_input_sha256"):
            for name, digest in source.get(key, {}).items():
                assert current["input_sha256"][name] == digest
    for name, digest in FROZEN.items():
        assert current["input_sha256"][name] == digest
    assert current["producer_sha256"] == arguments.expected_producer_sha256
    frame = document("spectral_number_field_projection_frame.json")
    frame_audit = document("spectral_number_field_projection_frame_audit.json")
    assert frame["assessment_complete"] and frame_audit["audit_complete"]
    verify("spectral_number_field_projection_frame_audit.py", frame_audit["auditor_sha256"])
    for name, digest in frame_audit["verified_input_sha256"].items():
        verify(name, digest)
    frame_parents = [parent for parent in frame["candidate"] if parent["source_id"] == 69]
    audited_parents = [parent for parent in frame_audit["candidate"] if parent["source_id"] == 69]
    assert len(frame_parents) == len(audited_parents) == 1
    assert audited_parents[0]["audit_complete"] and not audited_parents[0]["excluded"]
    assert frame_parents[0]["complete"] and not frame_parents[0]["excluded"]
    rebuilt = independent_arithmetic(row, row_audit, frame_parents[0], audited_parents[0])
    compare_producer(current, rebuilt, symmetry, row)
    result.update({"reconstruction": rebuilt, "independent_arithmetic_pass": True,
                   "normalized_beta_and_target_rebound_to_original_field_vectors": True,
                   "all_exact_matrices_and_projector_diagonals_verified": True,
                   "all_21_pair_tests_verified": True,
                   "all_47_incumbent_patterns_and_three_projector_compressions_verified": True,
                   "branch0_zero_off_diagonal_contradiction_verified": True,
                   "inherited_branch1_short_contradiction_reverified": True,
                   "all_source69_branches_covered": True, "source69_excluded": True,
                   "audit_complete": True})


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
              "source_id": 69, "old_joint_class_index": 0, "number_field_class_index": 0,
              "source69_excluded": False, "verified_input_sha256": {},
              "expected_producer_sha256": arguments.expected_producer_sha256,
              "expected_output_sha256": arguments.expected_output_sha256,
              "cpu_limit_seconds_including_import_and_output": CPU_LIMIT,
              "working_cpu_limit_seconds_including_import": WORKING_CPU_LIMIT,
              "numerical_launch_count": 1, "single_process_single_core": True,
              "imports_producer_prior_audit_sage_or_solver": False,
              "linear_programs_run": False, "row_pattern_enumeration_run": False,
              "integer_or_graph_search_run": False, "new_square_decision_or_factorization_run": False,
              "scope": "Source69 branch0 projector contradiction and frozen branch1 closure only",
              "matrix_method": "Independent Fraction matrix products and 3x3 cofactor inverse, both inverse identities verified",
              "coordinate_method": "Reconstruct pivot normalization from frozen original field vectors before consuming saved normalized beta or target",
              "projector_method": "Exact q-space kernels and all six present-type diagonals; chosen49/15 cross kernel entry",
              "theory_dependency": "Orthogonal-projector positivity, zero-diagonal row vanishing, and spectral decomposition receive separate pure-theory review",
              "canonical_scope": "This records the source69 contradiction; it does not change any global exclusion ledger"}
    try:
        run(result, arguments)
    except BudgetExpired:
        result["interrupted_by_cpu_limit"] = True
        result["audit_complete"] = False
    except Exception as error:
        location = error.__traceback__
        while location.tb_next is not None:
            location = location.tb_next
        result["failure"] = {"type": type(error).__name__, "message": str(error),
                             "auditor_line": location.tb_lineno}
        result["audit_complete"] = False
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    signal.signal(signal.SIGPROF, hard_expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_LIMIT - time.process_time()))
    if not result["audit_complete"]:
        result["independent_arithmetic_pass"] = False
        result["source69_excluded"] = False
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
