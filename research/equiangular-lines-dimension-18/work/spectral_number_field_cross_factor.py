"""Bounded source-120 cross-factor certificate and source-146 leaf integrality."""

import resource
import signal


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired("Two process CPU seconds including imports and output")


signal.signal(signal.SIGPROF, expire)
usage = resource.getrusage(resource.RUSAGE_SELF)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 2 - usage.ru_utime - usage.ru_stime))

import hashlib
import json
from fractions import Fraction as F
from math import isqrt, lcm, prod
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = WORK / "spectral_number_field_cross_factor.json"
assert not OUTPUT.exists(), "A replay requires a fresh output path"
input_hash = {}


def read(name, expected):
    raw = (WORK / name).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == expected, name
    input_hash[name] = digest
    return json.loads(raw)


def reduce_rows(matrix, width):
    rows = [[F(value) for value in row] for row in matrix]
    pivots = []
    for column in range(width):
        found = next((i for i in range(len(pivots), len(rows)) if rows[i][column]), None)
        if found is None:
            continue
        i = len(pivots)
        rows[i], rows[found] = rows[found], rows[i]
        divisor = rows[i][column]
        rows[i] = [value / divisor for value in rows[i]]
        for j in range(len(rows)):
            if j != i and rows[j][column]:
                multiplier = rows[j][column]
                rows[j] = [a - multiplier * b for a, b in zip(rows[j], rows[i])]
        pivots.append(column)
    return rows, pivots


def text_matrix(matrix):
    return [[str(value) for value in row] for row in matrix]


frame = read("spectral_number_field_projection_frame_extension.json",
             "0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7")
frame_audit = read("spectral_number_field_projection_frame_extension_audit.json",
                   "e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802")
rank_one = read("spectral_rank_one_odd.json",
                "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e")
rank_one_audit = read("spectral_rank_one_odd_audit.json",
                      "3c956ae78b189783dba84ca8109ce67d5e0f3718d0e7308eeaf5f606faa8080a")
assert frame["assessment_complete"] and frame_audit["audit_complete"]
assert frame_audit["all_selected_parents_audited"]
assert frame_audit["expected_output_sha256"] == input_hash["spectral_number_field_projection_frame_extension.json"]
assert rank_one["assessment_complete"] and rank_one_audit["audit_complete"]
assert rank_one_audit["artifact_sha256"]["spectral_rank_one_odd.json"] == input_hash["spectral_rank_one_odd.json"]


def count_system(source_id, norm_class):
    parent = next(p for p in frame["candidate"] if p["source_id"] == source_id)
    checked = next(p for p in frame_audit["candidate"] if p["source_id"] == source_id)
    assert parent["complete"] and checked["audit_complete"]
    assert not parent["excluded"] and not checked["excluded"]
    leaf = next(b for b in parent["branch"] if b["norm_joint_class_index"] == norm_class
                and b["number_field_class_index"] == 0)
    audited_leaf = next(b for b in checked["branch"] if b["norm_joint_class_index"] == norm_class
                        and b["number_field_class_index"] == 0)
    assert leaf["configuration"]["status"] == audited_leaf["configuration"]["status"] == "rationally feasible"
    assert leaf["inherited_projection_identity"] == audited_leaf["inherited_projection_identity"]
    assert audited_leaf["full_projection_source_and_support_case_binding_verified"]
    allowed = leaf["allowed_deletion_index"]
    assert allowed == audited_leaf["allowed_deletion_index"]
    ordinary = read(parent["ordinary_record_file"], parent["ordinary_record_sha256"])
    assert ordinary["complete"]
    assert list(map(F, ordinary["target"])) == list(map(F, checked["ordinary_target_rebuilt"]))
    target = ordinary["target"] + leaf["frame_target"]
    columns = [ordinary["deck"][i] + extra for i, extra in
               zip(allowed, leaf["frame_column_by_allowed_index"])]
    assert len(columns) == len(allowed) and all(len(c) == len(target) for c in columns)
    return parent, leaf, ordinary, allowed, columns, target


parent, leaf, ordinary, allowed, columns, target = count_system(120, 0)
assert allowed == [0, 11, 26, 71, 215, 295] and len(target) == 12
width = len(allowed)
count_matrix = [[column[j] for column in columns] + [target[j]] for j in range(len(target))]
count_rref, count_pivots = reduce_rows(count_matrix, width)
assert count_pivots == list(range(width))
assert all(all(value == 0 for value in row) for row in count_rref[width:])
counts_rational = [count_rref[j][-1] for j in range(width)]
assert all(value.denominator == 1 and value >= 0 for value in counts_rational)
counts = list(map(int, counts_rational))
assert counts == [14, 29, 9, 4, 3, 0]
assert all(sum(counts[j] * columns[j][i] for j in range(width)) == target[i]
           for i in range(len(target)))

binding = leaf["inherited_projection_identity"]
assert binding["family"] == "rank_one" and binding["source_file"] == "spectral_rank_one_odd.json"
assert binding["source_sha256"] == input_hash["spectral_rank_one_odd.json"]
r1_parent = next(p for p in rank_one["candidate"] if p["source_id"] == 120)
assert r1_parent["record_file"] == parent["ordinary_record_file"]
assert r1_parent["record_sha256"] == parent["ordinary_record_sha256"]
assert r1_parent["minimal_polynomial_descending"] == parent["minimal_polynomial_descending"]
projection = r1_parent["joint_class"][binding["projection_joint_class_index"]]
assert set(allowed) <= set(projection["allowed_deletion_index"])
assert r1_parent["simple_integer_eigenvalue"] == [13]
root = next(r for r in r1_parent["root"] if r["eigenvalue"] == 13)
root_position = r1_parent["simple_integer_eigenvalue"].index(13)
delta = projection["squarefree_class_by_simple_eigenvalue"][root_position]
assert delta == 1
diagonal = [root["diagonal"][i] for i in allowed]
assert diagonal == [64, 0, 0, 64, 0, 0]
assert all(root["squarefree_class"][i] in (0, delta) for i in allowed)
assert sum(n * value for n, value in zip(counts, diagonal)) == root["positive_rank_one_trace"]
assert root["positive_rank_one_trace"] == 1152
raw_magnitude = []
for value in diagonal:
    assert value >= 0 and value % delta == 0
    magnitude = isqrt(value // delta)
    assert delta * magnitude * magnitude == value
    raw_magnitude.append(magnitude)
reference_position = next(i for i, value in enumerate(raw_magnitude) if value)
magnitude = [F(value, raw_magnitude[reference_position]) for value in raw_magnitude]
assert all(a * a * diagonal[reference_position] == value for a, value in zip(magnitude, diagonal))
beta = [list(map(F, leaf["beta_ascending"][str(i)])) for i in allowed]
degree = parent["factor_degree"]
assert degree == 3 and all(len(vector) == degree for vector in beta)
factor_value = 0
for coefficient in parent["factor_polynomial_descending"]:
    factor_value = 13 * factor_value + coefficient
assert factor_value != 0
cross_columns = [[a * coefficient for coefficient in vector] for a, vector in zip(magnitude, beta)]
scale = lcm(*(value.denominator for column in cross_columns for value in column))
integer_columns = [[int(scale * value) for value in column] for column in cross_columns]
assert all(F(value, scale) == original for column, originals in zip(integer_columns, cross_columns)
           for value, original in zip(column, originals))
parity_sum = [sum(n * column[a] for n, column in zip(counts, integer_columns)) for a in range(degree)]
parity_remainder = [value % 2 for value in parity_sum]
assert parity_remainder == [0, 0, 0]

cross_matrix = [[column[a] for column in integer_columns] + [0] for a in range(degree)]
cross_rref, cross_pivots = reduce_rows(cross_matrix, width)
free_positions = [i for i in range(width) if i not in cross_pivots]
free_product = prod(counts[i] + 1 for i in free_positions)
assert free_product <= 10000
# All free columns vanish, so the exact full solution is a Cartesian parity box.
assert cross_pivots == [0, 3] and free_positions == [1, 2, 4, 5]
assert all(all(value == 0 for value in integer_columns[i]) for i in free_positions)
assert all(row[-1] == 0 and all(row[j] == 0 for j in free_positions) for row in cross_rref)
assert all(counts[j] % 2 == 0 for j in cross_pivots)
solution_witness = [0 if j in cross_pivots else -counts[j] for j in range(width)]
assert all(abs(z) <= n and (z - n) % 2 == 0 for z, n in zip(solution_witness, counts))
assert all(sum(z * column[a] for z, column in zip(solution_witness, integer_columns)) == 0
           for a in range(degree))

result = {
    "assessment_complete": False,
    "independent_audit_complete": False,
    "scope": "Source120 rational-root/cubic orthogonality, plus a separate source146 norm0 count-integrality certificate",
    "process_cpu_budget_seconds_including_import_and_output": 2,
    "numerical_production_launch_count": 1,
    "single_core": True,
    "linear_programs_run": 0,
    "integer_count_search_run": False,
    "signed_sum_vectors_enumerated": 0,
    "graph_search_run": False,
    "new_square_class_decision_run": False,
    "certified_integer_square_root_reconstruction_run": True,
    "orthogonality": {
        "source_id": 120,
        "norm_joint_class_index": 0,
        "number_field_class_index": 0,
        "inherited_projection_identity": binding,
        "allowed_deletion_index": allowed,
        "count_coefficient_rank": len(count_pivots),
        "count_affine_dimension": width - len(count_pivots),
        "complete_count_augmented_rref": text_matrix(count_rref),
        "unique_count_in_allowed_order": counts,
        "full_ordinary_plus_frame_column_by_allowed_index": columns,
        "full_ordinary_plus_frame_target": target,
        "rational_eigenvalue": 13,
        "selected_squarefree_class": delta,
        "rational_projector_diagonal_in_allowed_order": diagonal,
        "certified_integer_magnitude_in_allowed_order": raw_magnitude,
        "magnitude_reference_deletion_index": allowed[reference_position],
        "normalized_rational_magnitude_in_allowed_order": [str(value) for value in magnitude],
        "factor_polynomial_descending": parent["factor_polynomial_descending"],
        "rational_eigenvalue_not_root_of_cubic_verified": True,
        "beta_ascending_in_allowed_order": text_matrix(beta),
        "cross_factor_coefficient_column_in_allowed_order": text_matrix(cross_columns),
        "common_denominator_scale": scale,
        "integer_coefficient_column_in_allowed_order": integer_columns,
        "count_weighted_integer_coefficient_sum": parity_sum,
        "count_weighted_mod2_remainder": parity_remainder,
        "mod2_obstruction": False,
        "homogeneous_coefficient_rank": len(cross_pivots),
        "homogeneous_augmented_rref": text_matrix(cross_rref),
        "fixed_zero_signed_sum_deletion_index": [allowed[j] for j in cross_pivots],
        "free_signed_sum_deletion_index": [allowed[j] for j in free_positions],
        "all_free_coefficient_columns_zero": True,
        "free_signed_sum_range": [{"deletion_index": allowed[j], "minimum": -counts[j],
                                   "maximum": counts[j], "step": 2, "value_count": counts[j] + 1}
                                  for j in free_positions],
        "prospective_free_value_product": free_product,
        "maximum_authorized_free_value_product": 10000,
        "complete_bounded_solution_count": free_product,
        "complete_bounded_solution_method": "Exact RREF fixes the two nonzero-amplitude signed sums to zero; every free column is zero and its full parity range is retained",
        "complete_bounded_solution_description_verified": True,
        "integer_signed_sum_witness_in_allowed_order": solution_witness,
        "full_bounds_parity_and_coefficient_equations_verified": True,
        "excluded": False,
        "limitation": "Formal signs on zero-amplitude coordinates are redundant; aggregate orthogonality does not construct a Seidel matrix",
    },
}

other_parent, other_leaf, other_ordinary, other_allowed, other_columns, other_target = count_system(146, 0)
assert other_allowed == [0, 3, 10, 11, 12, 44, 56, 58, 121]
row_count, other_width = len(other_target), len(other_allowed)
assert row_count == 13
tracked = [[column[a] for column in other_columns] + [other_target[a]] +
           [int(a == b) for b in range(row_count)] for a in range(row_count)]
tracked_rref, other_pivots = reduce_rows(tracked, other_width)
forced_position = other_allowed.index(121)
assert forced_position in other_pivots
proof_row = tracked_rref[other_pivots.index(forced_position)]
multiplier = proof_row[other_width + 1:]
assert len(multiplier) == row_count
coefficient = [sum(multiplier[a] * column[a] for a in range(row_count)) for column in other_columns]
rhs = sum(multiplier[a] * other_target[a] for a in range(row_count))
assert coefficient == [F(i == forced_position) for i in range(other_width)]
assert rhs == F(1, 2)
retained_other_norm = [b["norm_joint_class_index"] for b in other_parent["branch"]
                       if b["configuration"]["status"] == "rationally feasible"
                       and b["norm_joint_class_index"] != 0]
assert retained_other_norm == [3]
result["count_integrality_certificate"] = {
    "source_id": 146,
    "norm_joint_class_index": 0,
    "number_field_class_index": 0,
    "inherited_projection_identity": other_leaf["inherited_projection_identity"],
    "allowed_deletion_index": other_allowed,
    "full_ordinary_plus_frame_column_by_allowed_index": other_columns,
    "full_ordinary_plus_frame_target": other_target,
    "coefficient_rank": len(other_pivots),
    "count_affine_dimension": other_width - len(other_pivots),
    "row_order": "All seven ordinary target coefficients, then the six frozen scaled frame rows",
    "rational_original_row_multiplier": [str(value) for value in multiplier],
    "all_allowed_column_evaluation": [str(value) for value in coefficient],
    "target_evaluation": str(rhs),
    "forced_deletion_index": 121,
    "forced_count": str(rhs),
    "integer_count_impossible": True,
    "leaf_excluded": True,
    "source_excluded": False,
    "other_frozen_feasible_norm_joint_class_index": retained_other_norm,
    "all_original_columns_and_target_verified": True,
}
result["assessment_complete"] = True
result["new_excluded_parent_source_id"] = []
result["new_excluded_leaf"] = [{"source_id": 146, "norm_joint_class_index": 0, "number_field_class_index": 0}]
result["source120_retained"] = True
result["input_sha256"] = input_hash
result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
usage = resource.getrusage(resource.RUSAGE_SELF)
result["process_cpu_seconds_including_import_before_output"] = usage.ru_utime + usage.ru_stime
OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
usage = resource.getrusage(resource.RUSAGE_SELF)
elapsed = usage.ru_utime + usage.ru_stime
assert elapsed < 2
print(json.dumps({
    "assessment_complete": result["assessment_complete"],
    "source120_retained": True,
    "complete_formal_signed_sum_count": free_product,
    "source146_norm0_excluded": True,
    "new_excluded_parent_source_id": [],
    "process_cpu_seconds_including_import_after_output": elapsed,
}))
