"""One exact source-235 nonnegative-count and cross-factor sign certificate."""

import resource
import signal


def expire(signum, frame):
    raise RuntimeError("Two process CPU seconds including imports and output")


signal.signal(signal.SIGPROF, expire)
usage = resource.getrusage(resource.RUSAGE_SELF)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 2 - usage.ru_utime - usage.ru_stime))

import hashlib
import json
from fractions import Fraction as F
from math import isqrt, lcm, prod
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = WORK / "spectral_number_field_cross_factor_extension.json"
assert not OUTPUT.exists(), "A replay requires a fresh output path"
input_hash = {}


def read(name, expected):
    raw = (WORK / name).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == expected, name
    input_hash[name] = digest
    return json.loads(raw)


def rref(matrix, width):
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
                scale = rows[j][column]
                rows[j] = [a - scale * b for a, b in zip(rows[j], rows[i])]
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
parent = next(p for p in frame["candidate"] if p["source_id"] == 235)
audited_parent = next(p for p in frame_audit["candidate"] if p["source_id"] == 235)
assert parent["complete"] and audited_parent["audit_complete"]
assert audited_parent["complete_feasible_class_coverage_verified"]
assert not parent["excluded"] and not audited_parent["excluded"]
assert len(parent["branch"]) == len(audited_parent["branch"]) == 1
leaf, audited_leaf = parent["branch"][0], audited_parent["branch"][0]
assert leaf["norm_joint_class_index"] == audited_leaf["norm_joint_class_index"] == 9
assert leaf["number_field_class_index"] == audited_leaf["number_field_class_index"] == 0
assert leaf["configuration"]["status"] == audited_leaf["configuration"]["status"] == "rationally feasible"
binding = leaf["inherited_projection_identity"]
assert binding == audited_leaf["inherited_projection_identity"]
assert audited_leaf["full_projection_source_and_support_case_binding_verified"]
allowed = leaf["allowed_deletion_index"]
assert allowed == audited_leaf["allowed_deletion_index"] == [1, 9, 10, 33, 82, 169, 261, 338, 360, 434, 519]
assert allowed == parent["retained_union_deletion_index"] == audited_parent["retained_union_deletion_index"]
position = {i: j for j, i in enumerate(allowed)}
ordinary = read(parent["ordinary_record_file"], parent["ordinary_record_sha256"])
assert ordinary["complete"]
assert list(map(F, ordinary["target"])) == list(map(F, audited_parent["ordinary_target_rebuilt"]))
columns = [ordinary["deck"][i] + extra for i, extra in zip(allowed, leaf["frame_column_by_allowed_index"])]
target = ordinary["target"] + leaf["frame_target"]
width, row_count = len(allowed), len(target)
assert width == 11 and row_count == 13 and all(len(c) == row_count for c in columns)
count_rows = [[column[a] for column in columns] + [target[a]] for a in range(row_count)]
tracked = [row + [int(a == b) for b in range(row_count)] for a, row in enumerate(count_rows)]
reduced, pivots = rref(tracked, width)
assert len(pivots) == 8
assert all(all(value == 0 for value in row[:width + 1]) for row in reduced[len(pivots):])
free_positions = [i for i in range(width) if i not in pivots]
assert [allowed[i] for i in free_positions] == [360, 434, 519]

identity_specification = [
    (169, {169: 1, 360: 1}, 0),
    (82, {82: 1, 519: 2}, 2),
    (33, {33: 1, 360: -1, 434: 1}, 2),
    (261, {261: 1, 360: 1, 434: -1, 519: -1}, -3),
]
identity = []
for leading_type, sparse_coefficient, wanted_rhs in identity_specification:
    row = reduced[pivots.index(position[leading_type])]
    multiplier = row[width + 1:]
    assert len(multiplier) == row_count
    coefficient = [sum(multiplier[a] * column[a] for a in range(row_count)) for column in columns]
    rhs = sum(multiplier[a] * target[a] for a in range(row_count))
    assert coefficient == [F(sparse_coefficient.get(i, 0)) for i in allowed]
    assert rhs == wanted_rhs
    identity.append({"leading_deletion_index": leading_type,
                     "original_row_multiplier": [str(value) for value in multiplier],
                     "coefficient_in_allowed_order": list(map(int, coefficient)),
                     "target": int(rhs)})
# Identity 2/2 + identity 3 + identity 4 is a nonnegative zero sum.
zero_multiplier = [F(identity[1]["original_row_multiplier"][a]) / 2
                   + F(identity[2]["original_row_multiplier"][a])
                   + F(identity[3]["original_row_multiplier"][a]) for a in range(row_count)]
zero_coefficient = [sum(zero_multiplier[a] * column[a] for a in range(row_count)) for column in columns]
assert zero_coefficient == [F(1) if i in (33, 261) else F(1, 2) if i == 82 else F(0) for i in allowed]
assert sum(zero_multiplier[a] * target[a] for a in range(row_count)) == 0
forced_zero_types = [33, 82, 169, 261, 360]
# Nonnegativity and the two zero sums force these entries to vanish.
augmented_count_rows = count_rows + [[int(i == zero_type) for i in allowed] + [0]
                                    for zero_type in forced_zero_types]
unique_rref, unique_pivots = rref(augmented_count_rows, width)
assert unique_pivots == list(range(width))
assert all(all(value == 0 for value in row) for row in unique_rref[width:])
counts_q = [unique_rref[j][-1] for j in range(width)]
assert all(value.denominator == 1 and value >= 0 for value in counts_q)
counts = list(map(int, counts_q))
assert counts == [10, 33, 12, 0, 0, 0, 0, 1, 0, 2, 1]
assert all(sum(n * column[a] for n, column in zip(counts, columns)) == target[a] for a in range(row_count))

assert binding["family"] == "rank_one" and binding["source_file"] == "spectral_rank_one_odd.json"
assert binding["source_sha256"] == input_hash["spectral_rank_one_odd.json"]
r1_parent = next(p for p in rank_one["candidate"] if p["source_id"] == 235)
assert r1_parent["record_file"] == parent["ordinary_record_file"]
assert r1_parent["record_sha256"] == parent["ordinary_record_sha256"]
assert r1_parent["minimal_polynomial_descending"] == parent["minimal_polynomial_descending"]
projection = r1_parent["joint_class"][binding["projection_joint_class_index"]]
assert binding["projection_joint_class_index"] == 1
assert set(allowed) <= set(projection["allowed_deletion_index"])
assert r1_parent["simple_integer_eigenvalue"] == [15]
root = next(r for r in r1_parent["root"] if r["eigenvalue"] == 15)
delta = projection["squarefree_class_by_simple_eigenvalue"][0]
assert delta == 2
diagonal = [root["diagonal"][i] for i in allowed]
assert all(root["squarefree_class"][i] in (0, delta) for i in allowed)
assert sum(n * value for n, value in zip(counts, diagonal)) == root["positive_rank_one_trace"] == 5120
raw_magnitude = []
for value in diagonal:
    assert value >= 0 and value % delta == 0
    reconstructed = isqrt(value // delta)
    assert delta * reconstructed * reconstructed == value
    raw_magnitude.append(reconstructed)
reference = next(i for i, value in enumerate(raw_magnitude) if value)
magnitude = [F(value, raw_magnitude[reference]) for value in raw_magnitude]
assert magnitude == list(map(F, [0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 2]))
assert all(a * a * diagonal[reference] == value for a, value in zip(magnitude, diagonal))
beta = [list(map(F, leaf["beta_ascending"][str(i)])) for i in allowed]
assert parent["factor_degree"] == 3 and all(len(vector) == 3 for vector in beta)
factor_value = 0
for coefficient in parent["factor_polynomial_descending"]:
    factor_value = 15 * factor_value + coefficient
assert factor_value == 32
cross_columns = [[a * value for value in vector] for a, vector in zip(magnitude, beta)]
scale = lcm(*(value.denominator for column in cross_columns for value in column))
integer_columns = [[int(scale * value) for value in column] for column in cross_columns]
assert scale == 12
assert all(F(value, scale) == original for column, originals in zip(integer_columns, cross_columns)
           for value, original in zip(column, originals))
parity_sum = [sum(n * column[a] for n, column in zip(counts, integer_columns)) for a in range(3)]
parity_remainder = [value % 2 for value in parity_sum]
assert parity_sum == [3920, -808, 40] and parity_remainder == [0, 0, 0]

active = [j for j, (n, a) in enumerate(zip(counts, magnitude)) if n > 0 and a]
zero_amplitude_present = [j for j, (n, a) in enumerate(zip(counts, magnitude)) if n > 0 and not a]
absent = [j for j, n in enumerate(counts) if n == 0]
assert [allowed[j] for j in active] == [9, 338, 434, 519]
assert [allowed[j] for j in zero_amplitude_present] == [1, 10]
active_matrix = [[integer_columns[j][a] for j in active] + [0] for a in range(3)]
active_rref, active_pivots = rref(active_matrix, len(active))
assert active_pivots == [0, 1, 2]
assert active_rref == [[F(1), F(0), F(0), F(3), F(0)],
                       [F(0), F(1), F(0), F(-1), F(0)],
                       [F(0), F(0), F(1), F(2), F(0)]]
parameter_type = allowed[active[3]]
assert parameter_type == 519 and counts[active[3]] == 1
active_multiplier = [-3, 1, -2, 1]
assert all(sum(k * integer_columns[j][a] for j, k in zip(active, active_multiplier)) == 0
           for a in range(3))
assert all(abs(k) <= counts[j] and (k - counts[j]) % 2 == 0 for j, k in zip(active, active_multiplier))
assert all(all(value == 0 for value in integer_columns[j]) for j in zero_amplitude_present)
formal_solution_count = 2 * prod(counts[j] + 1 for j in zero_amplitude_present)
assert formal_solution_count == 286
witness = [0] * width
for j, multiplier in zip(active, active_multiplier):
    witness[j] = multiplier
for j in zero_amplitude_present:
    witness[j] = -counts[j]
assert all(abs(z) <= n and (z - n) % 2 == 0 for z, n in zip(witness, counts))
assert all(sum(z * column[a] for z, column in zip(witness, integer_columns)) == 0 for a in range(3))

result = {
    "assessment_complete": True,
    "independent_audit_complete": False,
    "source_id": 235,
    "norm_joint_class_index": 9,
    "number_field_class_index": 0,
    "scope": "Only source235's sole retained frame leaf; unique nonnegative counts and lambda15/cubic orthogonality",
    "inherited_projection_identity": binding,
    "complete_inherited_surviving_leaf_coverage_verified": True,
    "incoming_feasible_frame_leaf_identity": [[235, 9, 0]],
    "process_cpu_budget_seconds_including_import_and_output": 2,
    "numerical_production_launch_count": 1,
    "single_core": True,
    "linear_programs_run": 0,
    "integer_count_search_run": False,
    "signed_sum_vectors_enumerated": 0,
    "graph_search_run": False,
    "new_square_class_decision_run": False,
    "certified_integer_square_root_reconstruction_run": True,
    "allowed_deletion_index": allowed,
    "count": {
        "full_ordinary_plus_frame_column_by_allowed_index": columns,
        "full_ordinary_plus_frame_target": target,
        "ordinary_row_count": len(ordinary["target"]),
        "frame_row_count": len(leaf["frame_target"]),
        "equality_coefficient_rank": len(pivots),
        "equality_affine_dimension": width - len(pivots),
        "free_count_deletion_index": [allowed[j] for j in free_positions],
        "original_count_augmented_rref": text_matrix([row[:width + 1] for row in reduced]),
        "four_original_row_identity": identity,
        "additional_nonnegative_zero_sum_original_row_multiplier": [str(value) for value in zero_multiplier],
        "additional_nonnegative_zero_sum_coefficient_in_allowed_order": [str(value) for value in zero_coefficient],
        "additional_nonnegative_zero_sum_target": 0,
        "forced_zero_count_deletion_index": forced_zero_types,
        "rank_after_forced_zero_rows": len(unique_pivots),
        "unique_nonnegative_count_augmented_rref": text_matrix(unique_rref),
        "unique_nonnegative_count_in_allowed_order": counts,
        "forced_original_free_count": {"360": 0, "434": 2, "519": 1},
        "all_original_count_equations_verified": True,
    },
    "rational_root": {
        "eigenvalue": 15,
        "selected_squarefree_class": delta,
        "positive_projector_trace": root["positive_rank_one_trace"],
        "projector_diagonal_in_allowed_order": diagonal,
        "certified_integer_magnitude_in_allowed_order": raw_magnitude,
        "magnitude_reference_deletion_index": allowed[reference],
        "normalized_rational_magnitude_in_allowed_order": [str(value) for value in magnitude],
    },
    "orthogonality": {
        "factor_polynomial_descending": parent["factor_polynomial_descending"],
        "rational_eigenvalue_not_root_of_cubic_verified": True,
        "beta_ascending_in_allowed_order": text_matrix(beta),
        "cross_factor_coefficient_column_in_allowed_order": text_matrix(cross_columns),
        "common_denominator_scale": scale,
        "integer_coefficient_column_in_allowed_order": integer_columns,
        "count_weighted_integer_coefficient_sum": parity_sum,
        "count_weighted_mod2_remainder": parity_remainder,
        "mod2_obstruction": False,
        "active_nonzero_amplitude_deletion_index": [allowed[j] for j in active],
        "active_homogeneous_coefficient_rank": len(active_pivots),
        "active_homogeneous_augmented_rref": text_matrix(active_rref),
        "parameter_deletion_index": parameter_type,
        "parameter_range": {"minimum": -1, "maximum": 1, "step": 2},
        "active_signed_sum_multiplier_of_parameter": active_multiplier,
        "active_parameter_value_count": 2,
        "zero_amplitude_present_deletion_index": [allowed[j] for j in zero_amplitude_present],
        "zero_amplitude_free_range": [{"deletion_index": allowed[j], "minimum": -counts[j],
                                      "maximum": counts[j], "step": 2, "value_count": counts[j] + 1}
                                     for j in zero_amplitude_present],
        "absent_deletion_index_with_forced_zero_signed_sum": [allowed[j] for j in absent],
        "complete_formal_signed_sum_count": formal_solution_count,
        "complete_solution_method": "Exact active RREF gives (-3t,t,-2t,t), t=+-1; present zero-amplitude types have full independent parity ranges; absent types are zero",
        "complete_solution_description_verified": True,
        "integer_signed_sum_witness_in_allowed_order": witness,
        "all_bounds_parity_and_coefficient_equations_verified": True,
    },
    "excluded": False,
    "new_excluded_parent_source_id": [],
    "limitation": "Formal zero-amplitude signs are redundant; these aggregate conditions do not construct a Seidel matrix",
    "input_sha256": input_hash,
    "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
}
usage = resource.getrusage(resource.RUSAGE_SELF)
result["process_cpu_seconds_including_import_before_output"] = usage.ru_utime + usage.ru_stime
OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
usage = resource.getrusage(resource.RUSAGE_SELF)
elapsed = usage.ru_utime + usage.ru_stime
assert elapsed < 2
print(json.dumps({"assessment_complete": True, "source_id": 235, "excluded": False,
                  "unique_nonnegative_count": True, "formal_signed_sum_count": formal_solution_count,
                  "process_cpu_seconds_including_import_after_output": elapsed}))
