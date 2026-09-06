"""Independent one-second audit of source235 cross-factor orthogonality.

All thirteen ordinary/frame equations are rebuilt. Four supplied row-space
identities prove the unique nonnegative count vector. The complete formal
signed-count solution box is verified symbolically, without enumeration.
"""

import signal
import time

CPU_LIMIT = 1.0


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired("The single one-second audit allocation expired")


signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_LIMIT - time.process_time()))

import ast
from fractions import Fraction
import hashlib
import json
from math import gcd, isqrt, lcm, prod
from pathlib import Path
import resource


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "spectral_number_field_cross_factor_extension_audit.json"
EXPECTED_HASH = {
    "spectral_number_field_projection_frame_extension.json":
        "0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7",
    "spectral_number_field_projection_frame_extension_audit.json":
        "e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802",
    "spectral_rank_one_odd.json":
        "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
    "spectral_rank_one_odd_audit.json":
        "3c956ae78b189783dba84ca8109ce67d5e0f3718d0e7308eeaf5f606faa8080a",
    "spectral_deletion_resume_record/"
        "17dc3f27dd2a454f179e3c531d71598e27cf11fa93c1f45b0fa0556dfbcece6e.json":
        "d3f71e1a1d359bff5dc9bf1c7e54aa61e2bb18217c370ffa0f863e8ae50a783a",
    "spectral_number_field_cross_factor_extension.json":
        "6b1f6e94272e3e900d26c94d421471714c5be6611753ba3b1ac41be1d8b82e40",
    "spectral_number_field_cross_factor_extension.py":
        "e66acd4445764cf8c2d07c6a944381861712740e5e1e338172524c1569fff5c1",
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


def selected(data):
    matches = [row for row in data["candidate"] if row["source_id"] == 235]
    assert len(matches) == 1
    return matches[0]


def horner(descending, argument):
    value = Fraction(0)
    for coefficient in descending:
        value = value * argument + Fraction(coefficient)
    return value


def multiply(left, right):
    result = [Fraction(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return result


def shifted(descending):
    result = [Fraction(0)]
    for value in descending:
        result = multiply(result, [11, 2])
        result[0] += value
        while len(result) > 1 and result[-1] == 0:
            result.pop()
    return result


def exact_rref(matrix, target):
    """Integer forward elimination with gcd normalization, then rational back reduction."""
    width = len(matrix[0])
    rows = [list(map(int, row)) + [int(value)] for row, value in zip(matrix, target)]
    rank, pivots = 0, []
    for column in range(width):
        pivot = next((i for i in range(rank, len(rows)) if rows[i][column]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        for i in range(rank + 1, len(rows)):
            if rows[i][column]:
                a, b = rows[rank][column], rows[i][column]
                new = [a * x - b * y for x, y in zip(rows[i], rows[rank])]
                divisor = 0
                for value in new:
                    divisor = gcd(divisor, value)
                rows[i] = [value // divisor for value in new] if divisor else new
        pivots.append(column)
        rank += 1
    assert not any(not any(row[:width]) and row[-1] for row in rows)
    rows = [list(map(Fraction, row)) for row in rows]
    for i in range(rank - 1, -1, -1):
        column = pivots[i]
        pivot = rows[i][column]
        rows[i] = [value / pivot for value in rows[i]]
        for j in range(i):
            factor = rows[j][column]
            if factor:
                rows[j] = [x - factor * y for x, y in zip(rows[j], rows[i])]
    return rows, pivots


def frozen_system():
    frame = read_json("spectral_number_field_projection_frame_extension.json")
    prior = read_json("spectral_number_field_projection_frame_extension_audit.json")
    rank_one = read_json("spectral_rank_one_odd.json")
    rank_one_audit = read_json("spectral_rank_one_odd_audit.json")
    assert frame["assessment_complete"] and prior["audit_complete"]
    assert rank_one_audit["audit_complete"]
    assert prior["expected_output_sha256"] == HASH["spectral_number_field_projection_frame_extension.json"]
    read_bytes("spectral_number_field_projection_frame_extension.py", prior["expected_producer_sha256"])
    read_bytes("spectral_number_field_projection_frame_extension_audit.py", prior["auditor_sha256"])
    assert rank_one_audit["artifact_sha256"]["spectral_rank_one_odd.json"] == HASH["spectral_rank_one_odd.json"]
    for name, expected in rank_one_audit["artifact_sha256"].items():
        read_bytes(name, expected)
    source, checked = selected(frame), selected(prior)
    assert source["complete"] and checked["audit_complete"]
    assert not source["excluded"] and not checked["excluded"]
    assert len(source["branch"]) == len(checked["branch"]) == 1
    branch, verified = source["branch"][0], checked["branch"][0]
    assert branch["norm_joint_class_index"] == verified["norm_joint_class_index"] == 9
    assert branch["number_field_class_index"] == verified["number_field_class_index"] == 0
    for key in ("allowed_deletion_index", "inherited_projection_identity", "representative_deletion_index"):
        assert branch[key] == verified[key]
    assert checked["complete_feasible_class_coverage_verified"]
    assert verified["full_projection_source_and_support_case_binding_verified"]
    assert verified["square_root_source_and_square_identity_verified"]
    assert branch["configuration"]["status"] == verified["configuration"]["status"] == "rationally feasible"
    ordinary_name = source["ordinary_record_file"]
    ordinary = read_json(ordinary_name)
    assert HASH[ordinary_name] == source["ordinary_record_sha256"] == prior["verified_input_sha256"][ordinary_name]
    assert ordinary["complete"] and ordinary["origin"]["original_source_id"] == 235
    assert ordinary["target"] == list(map(int, checked["ordinary_target_rebuilt"]))
    r1, r1_checked = selected(rank_one), selected(rank_one_audit)
    assert r1["record_sha256"] == r1_checked["record_sha256"] == HASH[ordinary_name]
    assert r1["simple_integer_eigenvalue"] == r1_checked["simple_integer_eigenvalue"] == [15]
    allowed = branch["allowed_deletion_index"]
    assert allowed == [1, 9, 10, 33, 82, 169, 261, 338, 360, 434, 519]
    beta = [list(map(Fraction, branch["beta_ascending"][str(index)])) for index in allowed]
    coordinates = [(i, j) for i in range(3) for j in range(i, 3)]
    assert list(map(list, coordinates)) == branch["frame_upper_triangle_coordinate"]
    trace = [list(map(Fraction, row)) for row in branch["trace_form"]]
    inverse = [list(map(Fraction, row)) for row in branch["trace_form_inverse"]]
    assert all(sum(trace[i][k] * inverse[k][j] for k in range(3)) == int(i == j)
               for i in range(3) for j in range(3))
    scales = branch["frame_row_scale"]
    frame_columns = [[vector[i] * vector[j] * scale
                      for (i, j), scale in zip(coordinates, scales)] for vector in beta]
    frame_target = [inverse[i][j] * scale for (i, j), scale in zip(coordinates, scales)]
    assert frame_columns == branch["frame_column_by_allowed_index"]
    assert frame_target == branch["frame_target"]
    assert all(value.denominator == 1 for column in frame_columns for value in column)
    assert all(value.denominator == 1 for value in frame_target)
    columns = [ordinary["deck"][index] + list(map(int, frame_columns[j]))
               for j, index in enumerate(allowed)]
    target = ordinary["target"] + list(map(int, frame_target))
    assert len(target) == 13
    assert target == list(map(int, verified["configuration"]["full_recomputed_target"]))
    reduced, pivots = exact_rref(list(map(list, zip(*columns))), target)
    assert len(pivots) == 8
    return source, branch, ordinary, r1, beta, columns, target, reduced


def count_certificate(supplied, allowed, columns, target):
    identities = supplied["four_original_row_identity"]
    assert len(identities) == 4
    assert [row["leading_deletion_index"] for row in identities] == [169, 82, 33, 261]
    multipliers = []
    for row in identities:
        multiplier = list(map(Fraction, row["original_row_multiplier"]))
        assert len(multiplier) == 13
        evaluation = [sum(a * b for a, b in zip(multiplier, column)) for column in columns]
        value = sum(a * b for a, b in zip(multiplier, target))
        assert evaluation == list(map(Fraction, row["coefficient_in_allowed_order"]))
        assert value == Fraction(row["target"])
        multipliers.append(multiplier)
    return multipliers


def nonnegative_count_proof(multiplier, allowed, columns, target):
    identities = [
        {169: 1, 360: 1}, {82: 1, 519: 2},
        {33: 1, 360: -1, 434: 1}, {261: 1, 360: 1, 434: -1, 519: -1},
    ]
    right = [0, 2, 2, -3]
    assert len(multiplier) == 4
    for row, coefficients, value in zip(multiplier, identities, right):
        assert len(row) == len(target) == 13
        assert [sum(a * b for a, b in zip(row, column)) for column in columns] == (
            [coefficients.get(index, 0) for index in allowed])
        assert sum(a * b for a, b in zip(row, target)) == value
    combined = [multiplier[1][j] / 2 + multiplier[2][j] + multiplier[3][j] for j in range(13)]
    positive_row = [sum(a * b for a, b in zip(combined, column)) for column in columns]
    assert positive_row == [{33: 1, 82: Fraction(1, 2), 261: 1}.get(index, 0) for index in allowed]
    assert sum(a * b for a, b in zip(combined, target)) == 0
    # The first and combined identities force these five nonnegative counts to zero.
    forced_zero = [33, 82, 169, 261, 360]
    fixed = {360: 0, 434: 2, 519: 1}
    augmented = list(map(list, zip(*columns)))
    augmented_target = list(target)
    for index, value in fixed.items():
        augmented.append([int(j == index) for j in allowed])
        augmented_target.append(value)
    reduced, pivots = exact_rref(augmented, augmented_target)
    assert len(pivots) == len(allowed) == 11
    counts = [reduced[i][-1] for i in range(11)]
    assert all(value.denominator == 1 and value >= 0 for value in counts)
    counts = list(map(int, counts))
    assert counts == [10, 33, 12, 0, 0, 0, 0, 1, 0, 2, 1]
    assert all(counts[allowed.index(index)] == 0 for index in forced_zero)
    assert all(sum(counts[j] * columns[j][i] for j in range(11)) == value
               for i, value in enumerate(target))
    return counts, {"original_coefficient_rank": 8, "original_affine_dimension": 3,
                    "original_equation_count": 13, "original_column_count": 11,
                    "four_original_row_multiplier": [list(map(str, row)) for row in multiplier],
                    "four_original_column_evaluation": [[str(coefficients.get(index, 0))
                                                         for index in allowed] for coefficients in identities],
                    "four_original_target_evaluation": list(map(str, right)),
                    "all_four_row_multiplier_identities_verified": True,
                    "additional_nonnegative_row_multiplier": list(map(str, combined)),
                    "additional_nonnegative_column_evaluation": list(map(str, positive_row)),
                    "additional_nonnegative_target_evaluation": "0",
                    "counts_forced_zero_by_nonnegativity": forced_zero,
                    "additional_forced_count": [[434, 2], [519, 1]],
                    "rank_after_three_forced_equalities": 11,
                    "unique_nonnegative_count_in_allowed_order": counts,
                    "uniqueness_uses_nonnegativity": True,
                    "all_original_equations_rechecked_at_count": True}


def determinant3(matrix):
    a, b, c = matrix
    return a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])


def orthogonality(source, branch, ordinary, r1, beta, counts):
    allowed = branch["allowed_deletion_index"]
    identity = branch["inherited_projection_identity"]
    assert identity["source_file"] == "spectral_rank_one_odd.json"
    assert identity["source_sha256"] == HASH[identity["source_file"]]
    assert identity["projection_joint_class_index"] == 1
    eigenvalues = r1["simple_integer_eigenvalue"]
    eigenvalue_index = eigenvalues.index(15)
    root = next(row for row in r1["root"] if row["eigenvalue"] == 15)
    joint = r1["joint_class"][identity["projection_joint_class_index"]]
    delta = joint["squarefree_class_by_simple_eigenvalue"][eigenvalue_index]
    assert delta == 2 and set(allowed) <= set(joint["allowed_deletion_index"])
    diagonal = [root["diagonal"][index] for index in allowed]
    assert diagonal == [64 * horner(ordinary["deck"][index], 2) for index in allowed]
    quotient = [value // delta for value in diagonal]
    assert all(value >= 0 and value % delta == 0 for value in diagonal)
    assert quotient == [0, 64, 0, 0, 64, 64, 0, 64, 64, 64, 256]
    magnitude = [isqrt(value) for value in quotient]
    assert all(a * a == value for a, value in zip(magnitude, quotient))
    divisor = 0
    for value in magnitude:
        divisor = gcd(divisor, value)
    assert divisor == 8
    normalized = [value // divisor for value in magnitude]
    assert normalized == [0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 2]
    assert sum(n * d for n, d in zip(counts, diagonal)) == root["positive_rank_one_trace"] == 5120
    minimal = source["minimal_polynomial_descending"]
    assert minimal == r1["minimal_polynomial_descending"]
    derivative = [(len(minimal) - i - 1) * value for i, value in enumerate(minimal[:-1])]
    assert horner(minimal, 15) == 0 and horner(derivative, 15) == root["minimal_polynomial_derivative"] == 5120
    q = source["factor_polynomial_descending"]
    assert q == [1, -30, 283, -838] and horner(q, 15) != 0
    residual = [value / 4 for value in shifted(q)]
    for _ in range(3):
        residual = multiply(residual, [-1, 1])
    residual = [Fraction(0)] * 10 + multiply(residual, [-2, 1])
    assert residual == list(map(Fraction, reversed(ordinary["F_coefficient"])))
    products = [[a * value for value in vector] for a, vector in zip(normalized, beta)]
    scale = lcm(*(value.denominator for vector in products for value in vector))
    assert scale == 12
    columns = [[int(scale * value) for value in vector] for vector in products]
    matrix = list(map(list, zip(*columns)))
    weighted = [sum(n * a for n, a in zip(counts, row)) for row in matrix]
    assert weighted == [3920, -808, 40] and [value % 2 for value in weighted] == [0, 0, 0]
    active = [index for index, n, a in zip(allowed, counts, normalized) if n and a]
    assert active == [9, 338, 434, 519]
    active_columns = [columns[allowed.index(index)] for index in active]
    assert active_columns == [[86, -19, 1], [110, -19, 1], [206, -31, 1], [560, -100, 4]]
    minor = list(map(list, zip(*active_columns[:3])))
    determinant = determinant3(minor)
    assert determinant == -288
    kernel = [-3, 1, -2, 1]
    assert all(sum(vector[k] * value for vector, value in zip(active_columns, kernel)) == 0 for k in range(3))
    assert kernel[-1] == 1 and counts[allowed.index(519)] == 1
    assert all(abs(value) <= counts[allowed.index(index)]
               and (value - counts[allowed.index(index)]) % 2 == 0
               for index, value in zip(active, kernel))
    absent = [index for index, n in zip(allowed, counts) if n == 0]
    assert absent == [33, 82, 169, 261, 360]
    free = [index for index, n, a in zip(allowed, counts, normalized) if n and not a]
    assert free == [1, 10]
    boxes = [{"deletion_index": index, "minimum": -counts[allowed.index(index)],
              "maximum": counts[allowed.index(index)], "step": 2,
              "value_count": counts[allowed.index(index)] + 1} for index in free]
    total = 2 * prod(box["value_count"] for box in boxes)
    assert total == 286
    return {"rational_eigenvalue": 15, "selected_squarefree_class": 2,
            "diagonal_in_allowed_order": diagonal, "diagonal_divided_by_class": quotient,
            "integer_magnitude_in_allowed_order": magnitude, "magnitude_common_divisor": divisor,
            "normalized_magnitude_in_allowed_order": normalized,
            "rational_eigenvalue_simple_factor_identity_verified": True,
            "beta_ascending_in_allowed_order": [list(map(str, vector)) for vector in beta],
            "common_denominator_scale": scale, "integer_coefficient_column_in_allowed_order": columns,
            "integer_coefficient_matrix": matrix, "count_weighted_integer_coefficient_sum": weighted,
            "count_weighted_mod2_remainder": [0, 0, 0], "mod2_obstruction": False,
            "active_present_nonzero_magnitude_deletion_index": active,
            "active_kernel_coefficient_in_active_order": kernel,
            "active_rank_minor_deletion_index": active[:3], "active_rank_minor_determinant": determinant,
            "active_coefficient_rank": 3, "active_kernel_dimension": 1,
            "kernel_parameter_deletion_index": 519, "complete_parameter_value": [-1, 1],
            "absent_signed_sum_forced_zero_deletion_index": absent,
            "free_zero_magnitude_signed_sum_range": boxes,
            "complete_formal_signed_sum_vector_count": total,
            "complete_solution_description_verified_without_enumeration": True,
            "source235_excluded": False}


def compare_producer(producer, source, branch, beta, columns, target, reduced, counts, cross, proof):
    assert producer["assessment_complete"]
    assert producer["source_id"] == 235
    assert producer["norm_joint_class_index"] == 9 and producer["number_field_class_index"] == 0
    assert producer["inherited_projection_identity"] == branch["inherited_projection_identity"]
    allowed = branch["allowed_deletion_index"]
    assert producer["allowed_deletion_index"] == allowed
    assert producer["incoming_feasible_frame_leaf_identity"] == [[235, 9, 0]]
    assert producer["complete_inherited_surviving_leaf_coverage_verified"]
    supplied = producer["count"]
    assert supplied["full_ordinary_plus_frame_column_by_allowed_index"] == columns
    assert supplied["full_ordinary_plus_frame_target"] == target
    assert supplied["ordinary_row_count"] == 7 and supplied["frame_row_count"] == 6
    assert supplied["equality_coefficient_rank"] == 8 and supplied["equality_affine_dimension"] == 3
    assert [list(map(Fraction, row)) for row in supplied["original_count_augmented_rref"]] == reduced
    pivots = [next(j for j in range(11) if row[j]) for row in reduced if any(row[:11])]
    assert supplied["free_count_deletion_index"] == [allowed[j] for j in range(11) if j not in pivots] == [360, 434, 519]
    assert list(map(Fraction, supplied["additional_nonnegative_zero_sum_original_row_multiplier"])) == (
        list(map(Fraction, proof["additional_nonnegative_row_multiplier"])))
    assert list(map(Fraction, supplied["additional_nonnegative_zero_sum_coefficient_in_allowed_order"])) == (
        list(map(Fraction, proof["additional_nonnegative_column_evaluation"])))
    assert supplied["additional_nonnegative_zero_sum_target"] == 0
    assert supplied["forced_zero_count_deletion_index"] == proof["counts_forced_zero_by_nonnegativity"]
    assert supplied["rank_after_forced_zero_rows"] == 11
    assert supplied["unique_nonnegative_count_in_allowed_order"] == counts
    expected_unique = [[int(i == j) for j in range(11)] + [counts[i]] for i in range(11)]
    expected_unique += [[0] * 12 for _ in range(13 + len(proof["counts_forced_zero_by_nonnegativity"]) - 11)]
    assert [list(map(Fraction, row)) for row in supplied["unique_nonnegative_count_augmented_rref"]] == expected_unique
    assert supplied["forced_original_free_count"] == {"360": 0, "434": 2, "519": 1}
    frozen_witness = {index: Fraction(value) for index, value in branch["configuration"]["witness"]}
    assert counts == [frozen_witness.get(index, 0) for index in allowed]
    root = producer["rational_root"]
    assert root["eigenvalue"] == cross["rational_eigenvalue"] == 15
    assert root["selected_squarefree_class"] == cross["selected_squarefree_class"] == 2
    assert root["positive_projector_trace"] == 5120
    assert root["projector_diagonal_in_allowed_order"] == cross["diagonal_in_allowed_order"]
    assert root["certified_integer_magnitude_in_allowed_order"] == cross["integer_magnitude_in_allowed_order"]
    assert root["magnitude_reference_deletion_index"] == 9
    assert list(map(Fraction, root["normalized_rational_magnitude_in_allowed_order"])) == (
        cross["normalized_magnitude_in_allowed_order"])
    orthogonal = producer["orthogonality"]
    assert orthogonal["factor_polynomial_descending"] == source["factor_polynomial_descending"]
    assert [list(map(Fraction, row)) for row in orthogonal["beta_ascending_in_allowed_order"]] == beta
    for key in ("common_denominator_scale", "integer_coefficient_column_in_allowed_order",
                "count_weighted_integer_coefficient_sum", "count_weighted_mod2_remainder", "mod2_obstruction"):
        assert orthogonal[key] == cross[key]
    assert [list(map(Fraction, row)) for row in orthogonal["cross_factor_coefficient_column_in_allowed_order"]] == (
        [[Fraction(value, 12) for value in column] for column in cross["integer_coefficient_column_in_allowed_order"]])
    assert orthogonal["active_nonzero_amplitude_deletion_index"] == cross["active_present_nonzero_magnitude_deletion_index"]
    assert orthogonal["active_homogeneous_coefficient_rank"] == cross["active_coefficient_rank"] == 3
    expected_active = [[1, 0, 0, 3, 0], [0, 1, 0, -1, 0], [0, 0, 1, 2, 0]]
    assert [list(map(Fraction, row)) for row in orthogonal["active_homogeneous_augmented_rref"]] == expected_active
    assert orthogonal["parameter_deletion_index"] == cross["kernel_parameter_deletion_index"] == 519
    assert orthogonal["parameter_range"] == {"minimum": -1, "maximum": 1, "step": 2}
    assert orthogonal["active_parameter_value_count"] == len(cross["complete_parameter_value"]) == 2
    assert orthogonal["active_signed_sum_multiplier_of_parameter"] == cross["active_kernel_coefficient_in_active_order"]
    assert orthogonal["zero_amplitude_present_deletion_index"] == [1, 10]
    assert orthogonal["zero_amplitude_free_range"] == cross["free_zero_magnitude_signed_sum_range"]
    assert orthogonal["absent_deletion_index_with_forced_zero_signed_sum"] == (
        cross["absent_signed_sum_forced_zero_deletion_index"])
    assert orthogonal["complete_formal_signed_sum_count"] == cross["complete_formal_signed_sum_vector_count"] == 286
    assert orthogonal["complete_solution_description_verified"]
    witness = orthogonal["integer_signed_sum_witness_in_allowed_order"]
    assert len(witness) == 11 and all(type(value) is int for value in witness)
    assert all(abs(value) <= n and (value - n) % 2 == 0 for value, n in zip(witness, counts))
    assert all(sum(a * b for a, b in zip(row, witness)) == 0 for row in cross["integer_coefficient_matrix"])
    cross["verified_integer_signed_sum_witness_in_allowed_order"] = witness
    assert producer["excluded"] is False and producer["new_excluded_parent_source_id"] == []
    assert producer["signed_sum_vectors_enumerated"] == 0


def main():
    result = {"audit_complete": False, "source_id": 235, "norm_joint_class_index": 9,
              "number_field_class_index": 0,
              "cpu_limit_seconds_including_import_and_output": CPU_LIMIT,
              "single_process_single_core": True, "numerical_launch_count": 1,
              "linear_programs_run": False, "integer_count_or_graph_search_run": False,
              "signed_sum_vectors_enumerated": 0,
              "new_number_field_square_decision_or_factorization_run": False,
              "scope": "Source235 only: full nonnegative count proof and complete cross-factor signed-count box"}
    try:
        tree = ast.parse(Path(__file__).read_text())
        imports = sorted({alias.name for node in ast.walk(tree) if isinstance(node, ast.Import)
                          for alias in node.names}
                         | {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)})
        assert imports == ["ast", "fractions", "hashlib", "json", "math", "pathlib", "resource", "signal", "time"]
        result["auditor_import_module_verified_from_ast"] = imports
        source, branch, ordinary, r1, beta, columns, target, reduced = frozen_system()
        producer = read_json("spectral_number_field_cross_factor_extension.json")
        expected_producer_input = {name: value for name, value in EXPECTED_HASH.items()
                                   if "cross_factor_extension" not in name}
        assert producer["input_sha256"] == expected_producer_input
        for name, expected in producer["input_sha256"].items():
            read_bytes(name, expected)
        read_bytes("spectral_number_field_cross_factor_extension.py", producer["producer_sha256"])
        allowed = branch["allowed_deletion_index"]
        multiplier = count_certificate(producer["count"], allowed, columns, target)
        counts, proof = nonnegative_count_proof(multiplier, allowed, columns, target)
        cross = orthogonality(source, branch, ordinary, r1, beta, counts)
        compare_producer(producer, source, branch, beta, columns, target, reduced, counts, cross, proof)
        proof["full_original_column_in_allowed_order"] = columns
        proof["full_original_target"] = target
        proof["original_augmented_rref"] = [list(map(str, row)) for row in reduced]
        result["allowed_deletion_index"] = allowed
        result["inherited_projection_identity"] = branch["inherited_projection_identity"]
        result["count"] = proof
        result["orthogonality"] = cross
        result["all_producer_count_magnitude_and_orthogonality_claims_verified"] = True
        result["complete_inherited_surviving_leaf_coverage_verified"] = True
        result["source235_excluded"] = False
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
    print(json.dumps({"audit_complete": result["audit_complete"], "source_id": 235,
                      "process_cpu_seconds_including_import_and_full_output": time.process_time()}))


if __name__ == "__main__":
    main()
