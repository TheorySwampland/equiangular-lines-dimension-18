"""Independent exact audit of the prescribed source-235 pair (338, 1).

One process, one core, one CPU second including imports and JSON output.
The cubic entry is rebuilt by inversion modulo q and Newton traces. No
producer is imported, and no pair, count, sign, graph, or LP search is run.
"""

import resource
import signal


def expire(signum, frame):
    raise RuntimeError("The sole one-second process CPU allocation expired")


signal.signal(signal.SIGPROF, expire)
startup = resource.getrusage(resource.RUSAGE_SELF)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 1 - startup.ru_utime - startup.ru_stime))

import hashlib
import json
from fractions import Fraction as Q
from pathlib import Path


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "spectral_number_field_pair_support_extension_audit.json"
assert not OUTPUT.exists(), "This authorization permits only a fresh single audit run"
EXPECTED = {
    "spectral_number_field_pair_support_extension.py":
        "34ba242982ca8f54a961250b0f78e9f89b321a222275f979df2bfbcaacecb3d2",
    "spectral_number_field_pair_support_extension.json":
        "bc4905c365b8f64dbaf06099267bc2916e752ed68abae9e4c483fd5c8e4d267c",
    "spectral_number_field_pair_support_extension_theory_audit.md":
        "5a6b6d47f5b34c3beb6bd7a813891694c31d1a7ec5e001b4d9edb5c5aea8eaa7",
    "spectral_number_field_projection_frame_extension.py":
        "8482ff0b887872f3d9273e3b130266b19e06cdfea57dee686ca43772a6e98800",
    "spectral_number_field_projection_frame_extension.json":
        "0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7",
    "spectral_number_field_projection_frame_extension_audit.py":
        "18f8e94ea88491db2e26588e929f57567351b7ae01eda05b6792981723c7f228",
    "spectral_number_field_projection_frame_extension_audit.json":
        "e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802",
    "spectral_number_field_cross_factor_extension.py":
        "e66acd4445764cf8c2d07c6a944381861712740e5e1e338172524c1569fff5c1",
    "spectral_number_field_cross_factor_extension.json":
        "6b1f6e94272e3e900d26c94d421471714c5be6611753ba3b1ac41be1d8b82e40",
    "spectral_number_field_cross_factor_extension.md":
        "dafe18f9179321255f06e7940c347473e2e6bc8f7bb48df6f696bbbf199cd36c",
    "spectral_number_field_cross_factor_extension_audit.py":
        "22d9cb7f744be676991d7ef6ac0e5b13fa712270c35e17f3951ef06962a7ba9d",
    "spectral_number_field_cross_factor_extension_audit.json":
        "553f1c3c6a9f93044d81c563d1d00d0fe836ea73bcb40bf97c6f29d2ffafbe99",
    "spectral_rank_one_odd.py":
        "839ef550a6500354edfa53fed791850e9a65d4af45f14c7ef12aa966c2af38fa",
    "spectral_rank_one_odd.json":
        "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
    "spectral_rank_one_odd_audit.py":
        "16d3154986c03bd5f469d9a8b61b3eacb966dd9cd782fa03fb9643647e257a6c",
    "spectral_rank_one_odd_audit.json":
        "3c956ae78b189783dba84ca8109ce67d5e0f3718d0e7308eeaf5f606faa8080a",
    "spectral_deletion_resume_record/"
        "17dc3f27dd2a454f179e3c531d71598e27cf11fa93c1f45b0fa0556dfbcece6e.json":
        "d3f71e1a1d359bff5dc9bf1c7e54aa61e2bb18217c370ffa0f863e8ae50a783a",
    "spectral_general_deletion_check.py":
        "090279b15b3d21d0f66900ca5939736301e0289b4907482b4368638390c0f750",
    "spectral_general_deletion_result.json":
        "296bdcbe9678699d2599064d289c87aee9eb9909a013649af825ff5c3f72fff8",
    "spectral_general_deletion_audit.py":
        "d6268d410ffc25ba9ed8df3838c0b498497981b6eb2ed115d13dfd98016ca10c",
    "spectral_general_deletion_audit.json":
        "a5154dd4cf7ea699bd65c9c869c24f7af63c9948e634e79d95fd85f1dd006b73",
}
HASH = {}
DATA = {}
for name, expected in EXPECTED.items():
    raw = (ROOT / name).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == expected, (name, digest)
    HASH[name] = digest
    if name.endswith(".json"):
        DATA[name] = json.loads(raw)


def selected(data):
    matches = [row for row in data["candidate"] if row["source_id"] == 235]
    assert len(matches) == 1
    return matches[0]


def trim(values):
    values = list(map(Q, values))
    while len(values) > 1 and not values[-1]:
        values.pop()
    return values


def add(left, right):
    result = [Q(0)] * max(len(left), len(right))
    for polynomial in (left, right):
        for i, value in enumerate(polynomial):
            result[i] += value
    return trim(result)


def scale(values, coefficient):
    return [coefficient * value for value in values]


def multiply(left, right):
    result = [Q(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return trim(result)


def divide(dividend, divisor):
    remainder = trim(dividend)
    quotient = [Q(0)] * max(1, len(remainder) - len(divisor) + 1)
    while any(remainder) and len(remainder) >= len(divisor):
        shift = len(remainder) - len(divisor)
        factor = remainder[-1] / divisor[-1]
        quotient[shift] += factor
        for i, value in enumerate(divisor):
            remainder[shift + i] -= factor * value
        remainder = trim(remainder)
    return trim(quotient), remainder


def exact_quotient(dividend, divisor):
    quotient, remainder = divide(dividend, divisor)
    assert not any(remainder)
    return quotient


def mod_q(polynomial):
    remainder = divide(polynomial, q)[1]
    return remainder + [Q(0)] * (3 - len(remainder))


def affine(polynomial, constant, slope):
    result = [Q(0)]
    for value in reversed(polynomial):
        result = add(multiply(result, [constant, slope]), [value])
    return result


def evaluate(polynomial, argument):
    value = Q(0)
    for coefficient in reversed(polynomial):
        value = value * argument + coefficient
    return value


def derivative(polynomial):
    return [i * value for i, value in enumerate(polynomial) if i]


def reduce_matrix(matrix, width):
    rows = [list(map(Q, row)) for row in matrix]
    pivots = []
    for column in range(width):
        pivot = next((i for i in range(len(pivots), len(rows)) if rows[i][column]), None)
        if pivot is None:
            continue
        at = len(pivots)
        rows[at], rows[pivot] = rows[pivot], rows[at]
        divisor = rows[at][column]
        rows[at] = [value / divisor for value in rows[at]]
        for i, row in enumerate(rows):
            if i != at and row[column]:
                factor = row[column]
                rows[i] = [a - factor * b for a, b in zip(row, rows[at])]
        pivots.append(column)
    assert all(any(row[:width]) or not any(row[width:]) for row in rows)
    return rows, pivots


producer = DATA["spectral_number_field_pair_support_extension.json"]
frame = DATA["spectral_number_field_projection_frame_extension.json"]
frame_audit = DATA["spectral_number_field_projection_frame_extension_audit.json"]
cross = DATA["spectral_number_field_cross_factor_extension.json"]
cross_audit = DATA["spectral_number_field_cross_factor_extension_audit.json"]
r1 = DATA["spectral_rank_one_odd.json"]
r1_audit = DATA["spectral_rank_one_odd_audit.json"]
assert producer["producer_sha256"] == HASH["spectral_number_field_pair_support_extension.py"]
expected_producer_names = set(EXPECTED) - {
    "spectral_number_field_pair_support_extension.py",
    "spectral_number_field_pair_support_extension.json",
    "spectral_number_field_pair_support_extension_theory_audit.md",
    "spectral_general_deletion_check.py", "spectral_general_deletion_result.json",
    "spectral_general_deletion_audit.py", "spectral_general_deletion_audit.json",
}
assert set(producer["input_sha256"]) == expected_producer_names
assert all(HASH[name] == value for name, value in producer["input_sha256"].items())
assert frame["assessment_complete"] and frame_audit["audit_complete"]
assert frame_audit["all_selected_parents_audited"]
assert frame_audit["expected_output_sha256"] == HASH["spectral_number_field_projection_frame_extension.json"]
assert frame_audit["expected_producer_sha256"] == HASH["spectral_number_field_projection_frame_extension.py"]
assert frame_audit["auditor_sha256"] == HASH["spectral_number_field_projection_frame_extension_audit.py"]
assert cross["assessment_complete"] and cross_audit["audit_complete"]
assert cross["complete_inherited_surviving_leaf_coverage_verified"]
assert cross_audit["complete_inherited_surviving_leaf_coverage_verified"]
assert cross_audit["all_producer_count_magnitude_and_orthogonality_claims_verified"]
assert not cross["excluded"] and not cross_audit["source235_excluded"]
assert cross["producer_sha256"] == HASH["spectral_number_field_cross_factor_extension.py"]
assert cross_audit["auditor_sha256"] == HASH["spectral_number_field_cross_factor_extension_audit.py"]
for record, key in ((cross, "input_sha256"), (cross_audit, "verified_input_sha256")):
    assert all(HASH[name] == value for name, value in record[key].items())
assert r1["assessment_complete"] and r1_audit["audit_complete"]
assert all(HASH[name] == value for name, value in r1_audit["artifact_sha256"].items())

parent, parent_audit = selected(frame), selected(frame_audit)
assert parent["complete"] and parent_audit["audit_complete"]
assert parent_audit["complete_feasible_class_coverage_verified"]
assert not parent["excluded"] and not parent_audit["excluded"]
assert len(parent["branch"]) == len(parent_audit["branch"]) == 1
leaf, leaf_audit = parent["branch"][0], parent_audit["branch"][0]
for record in (leaf, leaf_audit, cross, cross_audit, producer):
    assert record["norm_joint_class_index"] == 9 and record["number_field_class_index"] == 0
binding = {"inherited_branch_index": 1, "support_case_index": 2, "family": "rank_one",
           "source_file": "spectral_rank_one_odd.json",
           "source_sha256": HASH["spectral_rank_one_odd.json"], "projection_joint_class_index": 1}
allowed = [1, 9, 10, 33, 82, 169, 261, 338, 360, 434, 519]
for record in (leaf, leaf_audit, cross, cross_audit, producer):
    assert record["inherited_projection_identity"] == binding
    assert record["allowed_deletion_index"] == allowed
for record in (parent, parent_audit):
    assert record["retained_union_deletion_index"] == allowed
for record in (leaf, leaf_audit):
    assert record["configuration"]["status"] == "rationally feasible"
    assert record["representative_deletion_index"] == 1
for key in ("full_projection_source_and_support_case_binding_verified",
            "square_root_source_and_square_identity_verified", "trace_form_and_inverse_verified",
            "all_frame_outer_products_and_target_verified"):
    assert leaf_audit[key]
for record in (cross, producer):
    assert record["incoming_feasible_frame_leaf_identity"] == [[235, 9, 0]]

ordinary_name = parent["ordinary_record_file"]
ordinary = DATA[ordinary_name]
assert parent["ordinary_record_sha256"] == HASH[ordinary_name]
assert frame_audit["verified_input_sha256"][ordinary_name] == HASH[ordinary_name]
assert ordinary["complete"] and ordinary["origin"]["original_source_id"] == 235
assert ordinary["origin"]["source_sha256"] == HASH[ordinary["origin"]["source_file"]]
raw_parent = selected(DATA[ordinary["origin"]["source_file"]])
assert raw_parent["complete"]
for key in ("deck", "deck_size", "target", "squarefree", "F_coefficient",
            "eleven_multiplicity", "distinct_eigenvalue_count"):
    assert raw_parent[key] == ordinary[key]
raw_audit = DATA["spectral_general_deletion_audit.json"]
assert raw_audit["complete"]
assert raw_audit["screening_result_sha256"] == HASH["spectral_general_deletion_result.json"]
assert selected(raw_audit)["status"] == "rationally feasible"
assert selected(raw_audit)["deck_size"] == ordinary["deck_size"]
r1_parent, r1_checked = selected(r1), selected(r1_audit)
assert r1_parent["record_file"] == r1_checked["record_file"] == ordinary_name
assert r1_parent["record_sha256"] == r1_checked["record_sha256"] == HASH[ordinary_name]
assert r1_parent["simple_integer_eigenvalue"] == r1_checked["simple_integer_eigenvalue"] == [15]
assert set(allowed) <= set(r1_parent["joint_class"][1]["allowed_deletion_index"])

q = list(map(Q, [-838, 283, -30, 1]))
m = q
for root in (-5, 11, 13, 15):
    m = multiply(m, [-root, 1])
assert list(reversed(q)) == parent["factor_polynomial_descending"] == parent_audit["factor_polynomial_descending"]
assert list(reversed(m)) == parent["minimal_polynomial_descending"]
assert list(reversed(m)) == parent_audit["minimal_polynomial_descending"] == r1_parent["minimal_polynomial_descending"]
assert list(reversed(scale(affine(m, 11, 2), Q(1, 128)))) == list(map(Q, ordinary["squarefree"]))
expected_f = scale(affine(q, 11, 2), Q(1, 4))
for root, multiplicity in ((0, 10), (1, 3), (2, 1)):
    for _ in range(multiplicity):
        expected_f = multiply(expected_f, [-root, 1])
assert list(reversed(expected_f)) == list(map(Q, ordinary["F_coefficient"]))
assert ordinary["eleven_multiplicity"] == 11 and ordinary["distinct_eigenvalue_count"] == 7
assert all(evaluate([int(value) % 5 for value in q], x) % 5 for x in range(5))
discriminant = (q[2] ** 2 * q[1] ** 2 - 4 * q[1] ** 3 - 4 * q[2] ** 3 * q[0]
                - 27 * q[0] ** 2 + 18 * q[2] * q[1] * q[0])
assert discriminant == 17924 and discriminant > 0
target_x = [Q(0)]
for factor, multiplicity in (([5, 1], 41), ([-11, 1], 11), ([-13, 1], 3), ([-15, 1], 1), (q, 1)):
    target_x = add(target_x, scale(multiply(derivative(factor), exact_quotient(m, factor)), multiplicity))
ordinary_target = list(reversed(scale(affine(target_x, 11, 2), Q(1, 64))))
assert ordinary_target == ordinary["target"] == list(map(Q, parent_audit["ordinary_target_rebuilt"]))

# Invert multiplication by m'(theta) on the basis 1, theta, theta^2.
m_prime = derivative(m)
inverse_columns = [mod_q([Q(0)] * k + m_prime) for k in range(3)]
inverse_rows, pivots = reduce_matrix(
    [[inverse_columns[j][i] for j in range(3)] + [int(i == 0)] for i in range(3)], 3)
assert pivots == [0, 1, 2]
m_prime_inverse = [row[-1] for row in inverse_rows]
assert mod_q(multiply(m_prime, m_prime_inverse)) == [1, 0, 0]
assert m_prime_inverse == list(map(Q, parent_audit["minimal_derivative_inverse_mod_factor_ascending"]))
beta = {i: list(map(Q, leaf["beta_ascending"][str(i)])) for i in allowed}
h = {i: scale(affine(list(map(Q, reversed(ordinary["deck"][i]))), Q(-11, 2), Q(1, 2)), 64)
     for i in allowed}
assert beta[1] == [1, 0, 0] and beta[338] == [Q(55, 6), Q(-19, 12), Q(1, 12)]
assert all(any(mod_q(h[i])) and any(beta[i]) for i in allowed)
for i in allowed:
    assert mod_q(multiply(h[1], multiply(beta[i], beta[i]))) == mod_q(h[i])
w = mod_q(multiply(h[1], m_prime_inverse))
assert w == list(map(Q, leaf_audit["trace_weight_ascending"]))

# Newton's identities, independent of the frozen trace-form moments.
newton = [Q(3)]
descending = list(reversed(q))
for k in range(1, 7):
    value = sum(descending[j] * newton[k - j] for j in range(1, min(k, 4)))
    if k <= 3:
        value += k * descending[k]
    newton.append(-value)
assert newton == [3, 30, 334, 4044, 51938, 693580, 9497818]
assert newton == parent_audit["newton_power_sum"]


def field_trace(polynomial):
    reduced = mod_q(polynomial)
    return sum(value * newton[k] for k, value in enumerate(reduced))


weighted_beta = multiply([5, 1], multiply(beta[338], beta[1]))
entry_residue = mod_q(multiply(w, weighted_beta))
entry = field_trace(entry_residue)
assert entry == 2 and entry not in (-1, 1)
trace_form = [[field_trace([Q(0)] * (i + j) + w) for j in range(3)] for i in range(3)]
assert trace_form == [list(map(Q, row)) for row in leaf["trace_form"]]
inverse_rows, pivots = reduce_matrix(
    [row + [int(i == j) for j in range(3)] for i, row in enumerate(trace_form)], 3)
assert pivots == [0, 1, 2]
trace_inverse = [row[3:] for row in inverse_rows]
assert trace_inverse == [list(map(Q, row)) for row in leaf["trace_form_inverse"]]
coordinates = [(i, j) for i in range(3) for j in range(i, 3)]
scales = leaf["frame_row_scale"]
assert list(map(list, coordinates)) == leaf["frame_upper_triangle_coordinate"]
assert scales == [36, 72, 72, 144, 144, 144]
frame_columns = [[beta[t][i] * beta[t][j] * scale_value for (i, j), scale_value in zip(coordinates, scales)]
                 for t in allowed]
frame_target = [trace_inverse[i][j] * scale_value for (i, j), scale_value in zip(coordinates, scales)]
assert frame_columns == leaf["frame_column_by_allowed_index"] and frame_target == leaf["frame_target"]
columns = [ordinary["deck"][i] + row for i, row in zip(allowed, frame_columns)]
target = ordinary_target + frame_target
assert len(columns) == 11 and len(target) == 13
assert all(Q(value).denominator == 1 for row in columns for value in row)
assert all(Q(value).denominator == 1 for value in target)
columns = [list(map(int, row)) for row in columns]
target = list(map(int, target))
for record in (cross, producer):
    assert columns == record["count"]["full_ordinary_plus_frame_column_by_allowed_index"]
    assert target == record["count"]["full_ordinary_plus_frame_target"]
assert columns == cross_audit["count"]["full_original_column_in_allowed_order"]
assert target == cross_audit["count"]["full_original_target"]

identities = cross["count"]["four_original_row_identity"]
assert identities == producer["count"]["four_original_row_identity"]
assert len(identities) == 4
row_spec = [({169: 1, 360: 1}, 0), ({82: 1, 519: 2}, 2),
            ({33: 1, 360: -1, 434: 1}, 2), ({261: 1, 360: 1, 434: -1, 519: -1}, -3)]
multiplier = []
for identity, (sparse, right) in zip(identities, row_spec):
    vector = list(map(Q, identity["original_row_multiplier"]))
    assert len(vector) == 13
    evaluation = [sum(a * b for a, b in zip(vector, column)) for column in columns]
    assert evaluation == identity["coefficient_in_allowed_order"] == [sparse.get(i, 0) for i in allowed]
    assert sum(a * b for a, b in zip(vector, target)) == identity["target"] == right
    multiplier.append(vector)
assert multiplier == [list(map(Q, row)) for row in cross_audit["count"]["four_original_row_multiplier"]]
zero_multiplier = [multiplier[1][k] / 2 + multiplier[2][k] + multiplier[3][k] for k in range(13)]
zero_row = [sum(a * b for a, b in zip(zero_multiplier, column)) for column in columns]
assert zero_row == [{33: 1, 82: Q(1, 2), 261: 1}.get(i, 0) for i in allowed]
assert sum(a * b for a, b in zip(zero_multiplier, target)) == 0
forced_zero = [33, 82, 169, 261, 360]
count_matrix = [[columns[j][i] for j in range(11)] + [target[i]] for i in range(13)]
for i in forced_zero:
    count_matrix.append([int(j == i) for j in allowed] + [0])
count_rows, pivots = reduce_matrix(count_matrix, 11)
assert pivots == list(range(11)) and all(not any(row) for row in count_rows[11:])
counts = [row[-1] for row in count_rows[:11]]
assert counts == [10, 33, 12, 0, 0, 0, 0, 1, 0, 2, 1]
assert all(n.denominator == 1 and n >= 0 for n in counts)
counts = list(map(int, counts))
assert counts[allowed.index(338)] == 1 and counts[allowed.index(1)] == 10
assert all(sum(n * row[i] for n, row in zip(counts, columns)) == target[i] for i in range(13))
for record in (cross, cross_audit, producer):
    assert record["count"]["unique_nonnegative_count_in_allowed_order"] == counts
for record in (cross, producer):
    saved = record["count"]
    assert list(map(Q, saved["additional_nonnegative_zero_sum_original_row_multiplier"])) == zero_multiplier
    assert list(map(Q, saved["additional_nonnegative_zero_sum_coefficient_in_allowed_order"])) == zero_row
    assert saved["additional_nonnegative_zero_sum_target"] == 0
    assert saved["forced_zero_count_deletion_index"] == forced_zero and saved["rank_after_forced_zero_rows"] == 11

denominator = {root: evaluate(m_prime, root) for root in (11, 13, 15)}
assert denominator == {11: -3072, 13: 2304, 15: 5120}
zeros = []
for deletion_index, root in ((338, 11), (338, 13), (1, 15)):
    value_q = evaluate(list(map(Q, reversed(ordinary["deck"][deletion_index]))), Q(root - 11, 2))
    value_h = evaluate(h[deletion_index], root)
    assert value_q == value_h == value_h / denominator[root] == 0
    zeros.append({"deletion_index": deletion_index, "eigenvalue": root,
                  "Q_at_normalized_eigenvalue": str(value_q), "h_at_eigenvalue": str(value_h),
                  "minimal_derivative_at_eigenvalue": str(denominator[root]), "orthogonal_projector_diagonal": "0"})
root15 = next(row for row in r1_parent["root"] if row["eigenvalue"] == 15)
assert root15["diagonal"][1] == 0
assert cross["rational_root"]["projector_diagonal_in_allowed_order"][0] == 0
assert Q(cross["rational_root"]["normalized_rational_magnitude_in_allowed_order"][0]) == 0

saved_pair = producer["pair"]
assert saved_pair["deletion_index"] == [338, 1]
assert saved_pair["zero_orthogonal_projector_diagonal"] == zeros
for i in (338, 1):
    assert saved_pair["Q_descending_by_deletion_index"][str(i)] == ordinary["deck"][i]
    assert list(map(Q, saved_pair["h_ascending_by_deletion_index"][str(i)])) == h[i]
    assert list(map(Q, saved_pair["beta_ascending_by_deletion_index"][str(i)])) == beta[i]
assert list(map(Q, saved_pair["weighted_beta_product_ascending"])) == weighted_beta
fresh_moments = [field_trace([Q(0)] * k + w) for k in range(4)]
assert list(map(Q, saved_pair["trace_weight_moment_degree_0_through_3"])) == fresh_moments
assert Q(saved_pair["weighted_cubic_projector_entry"]) == Q(saved_pair["forced_seidel_off_diagonal_entry"]) == entry
assert saved_pair["contradiction_to_off_diagonal_in_minus_one_plus_one"]
assert saved_pair["distinct_coordinates_forced_by_different_positive_count_types"]
assert saved_pair["E11_and_E13_entire_row_zero_at_type338"] and saved_pair["E15_entire_column_zero_at_type1"]
for key in ("common_rational_coordinate_switch_valid_for_all_allowed_types",
            "same_coordinate_switch_sign_at_all_cubic_embeddings",
            "frozen_full_beta_square_certificate_verified_by_bound_frame_audit",
            "prescribed_pair_beta_square_identity_rechecked", "reference_h_nonzero_mod_cubic"):
    assert producer["switching"][key]
assert producer["switching"]["reference_deletion_index"] == 1
assert not producer["switching"]["rational_eigenvalue_sign_alignment_used"]
assert not producer["switching"]["rational_eigenvector_magnitude_normalization_used"]
assert producer["assessment_complete"] and producer["excluded"] and producer["new_excluded_parent_source_id"] == [235]
assert producer["source_id"] == 235 and producer["pair_count_evaluated"] == 1

result = {
    "audit_complete": True, "independent_standard_library_verifier": True,
    "source_id": 235, "norm_joint_class_index": 9, "number_field_class_index": 0,
    "inherited_projection_identity": binding, "incoming_feasible_frame_leaf_identity": [[235, 9, 0]],
    "complete_inherited_surviving_leaf_coverage_verified": True,
    "all_producer_input_sha256_verified": True,
    "all_source235_ordinary_frame_and_rank_one_input_bindings_verified": True,
    "all_five_B23_files_bound": True,
    "allowed_deletion_index": allowed,
    "process_cpu_budget_seconds_including_import_and_output": 1,
    "single_process_single_core": True, "numerical_audit_launch_count": 1,
    "producer_imported": False, "linear_programs_run": 0, "integer_count_search_run": False,
    "signed_sum_vectors_enumerated": 0, "pair_count_evaluated": 1,
    "all_pair_search_run": False, "graph_search_run": False,
    "new_square_class_decision_or_factorization_run": False,
    "orchestration_replacement": "A pending predecessor was canceled before initialization or any mathematical launch; this is the sole numerical audit run.",
    "count": {
        "full_original_column_in_allowed_order": columns, "full_original_target": target,
        "ordinary_target_rebuilt_from_spectral_multiplicity": True,
        "frame_outer_products_and_target_rebuilt_from_independent_trace_form": True,
        "four_original_row_multiplier": [list(map(str, row)) for row in multiplier],
        "all_four_original_row_multiplier_identities_verified": True,
        "additional_nonnegative_zero_sum_original_row_multiplier": list(map(str, zero_multiplier)),
        "additional_nonnegative_zero_sum_coefficient_in_allowed_order": list(map(str, zero_row)),
        "additional_nonnegative_zero_sum_target": 0,
        "forced_zero_count_deletion_index": forced_zero, "rank_after_forced_zero_rows": 11,
        "unique_nonnegative_count_in_allowed_order": counts,
        "all_original_count_equations_verified": True, "required_pair_type_count": {"338": 1, "1": 10},
    },
    "field": {
        "factor_polynomial_descending": list(map(int, reversed(q))),
        "minimal_polynomial_descending": list(map(int, reversed(m))),
        "q_irreducible_by_no_root_mod5": True, "q_discriminant": str(discriminant),
        "q_has_three_distinct_real_roots": True,
        "ordinary_F_and_squarefree_identities_verified": True,
        "minimal_derivative_inverse_method": "Exact Fraction coefficient solve of multiplication by mprime modulo q",
        "minimal_derivative_inverse_mod_q_ascending": list(map(str, m_prime_inverse)),
        "trace_weight_h1_over_mprime_ascending": list(map(str, w)),
        "newton_power_sum_degree_0_through_6": list(map(str, newton)),
        "trace_form_recomputed": [list(map(str, row)) for row in trace_form],
        "trace_form_inverse_recomputed": [list(map(str, row)) for row in trace_inverse],
        "all_eleven_beta_square_identities_rechecked_from_raw_ordinary": True,
    },
    "switching": {
        "common_rational_coordinate_switch_valid_for_all_allowed_types": True,
        "same_coordinate_switch_sign_at_all_cubic_embeddings": True,
        "fresh_independent_theory_audit_bound": True,
        "reason": "A present type1 coordinate has h1(theta) nonzero. In K, the ratio of each actual simple-eigenvector coordinate to the type1 coordinate, divided by beta_type, squares to 1 and hence equals the rational number +1 or -1. This same sign is fixed by every embedding; the resulting rational diagonal switch works for all cubic projectors.",
        "rational_eigenvalue_sign_alignment_used": False,
    },
    "pair": {
        "deletion_index": [338, 1],
        "h_ascending_by_deletion_index": {str(i): list(map(str, h[i])) for i in (338, 1)},
        "zero_orthogonal_projector_diagonal": zeros,
        "projector_zero_diagonal_forces_entire_row_or_column_zero": True,
        "weighted_cubic_projector_entry_method": "Tr_K of reduced w*(theta+5)*beta338*beta1, evaluated with Newton sums",
        "weighted_cubic_product_residue_ascending": list(map(str, entry_residue)),
        "weighted_cubic_projector_entry": str(entry), "forced_seidel_off_diagonal_entry": str(entry),
        "producer_frozen_trace_moments_used_to_compute_entry": False,
        "distinct_coordinates_forced_by_positive_counts": True,
        "contradiction_to_off_diagonal_in_minus_one_plus_one": True,
    },
    "all_producer_pair_count_and_common_switch_claims_verified": True,
    "source235_excluded": True, "new_excluded_parent_source_id": [235],
    "scope": "Only source235 and prescribed pair (338,1); parent exclusion uses the complete independently audited inherited single-leaf coverage.",
    "verified_input_sha256": HASH,
    "auditor_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
}
usage = resource.getrusage(resource.RUSAGE_SELF)
result["process_cpu_seconds_including_import_before_output"] = usage.ru_utime + usage.ru_stime
OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
usage = resource.getrusage(resource.RUSAGE_SELF)
assert usage.ru_utime + usage.ru_stime < 1
print(json.dumps({"audit_complete": True, "source_id": 235, "pair": [338, 1],
                  "forced_entry": str(entry),
                  "process_cpu_seconds_including_import_and_full_json_output": usage.ru_utime + usage.ru_stime,
                  "output": OUTPUT.name}), flush=True)
