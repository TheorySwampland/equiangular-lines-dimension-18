"""Independent exact audit of source164 and its two prescribed pair obstructions.

One mathematical launch, one process/core, 1.5 working CPU seconds and two
total CPU seconds including imports and output. No producer is imported.
"""

import resource
import signal


def expire(signum, frame):
    raise RuntimeError("The sole source164 audit CPU allocation expired")


signal.signal(signal.SIGPROF, expire)
startup = resource.getrusage(resource.RUSAGE_SELF)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 1.5 - startup.ru_utime - startup.ru_stime))

import hashlib
import json
from fractions import Fraction as Q
from math import gcd, isqrt
from pathlib import Path


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "spectral_number_field_pair_support_164_preflight_audit.json"
assert not OUTPUT.exists(), "Only one fresh independent audit run is authorized"
EXPECTED = {
    "spectral_number_field_pair_support_164_preflight.py":
        "dd455a2ce252cca9f05fc8e8ab951614c721763a7efaba1c3ef4c607966c000d",
    "spectral_number_field_pair_support_164_preflight.json":
        "2d8e308eb06b67eec97b448f186161bbd683105144392364bae6891650c38a35",
    "spectral_number_field_projection_frame_extension.json":
        "0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7",
    "spectral_number_field_projection_frame_extension_audit.json":
        "e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802",
    "spectral_rank_one_odd.json":
        "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
    "spectral_rank_one_odd_audit.json":
        "3c956ae78b189783dba84ca8109ce67d5e0f3718d0e7308eeaf5f606faa8080a",
    "spectral_number_field_projection_frame_extension.py":
        "8482ff0b887872f3d9273e3b130266b19e06cdfea57dee686ca43772a6e98800",
    "spectral_number_field_projection_frame_extension_audit.py":
        "18f8e94ea88491db2e26588e929f57567351b7ae01eda05b6792981723c7f228",
    "spectral_rank_one_odd.py":
        "839ef550a6500354edfa53fed791850e9a65d4af45f14c7ef12aa966c2af38fa",
    "spectral_rank_one_odd_audit.py":
        "16d3154986c03bd5f469d9a8b61b3eacb966dd9cd782fa03fb9643647e257a6c",
    "spectral_number_field_cross_factor_preflight.md":
        "4d1b513e82593b11d2f123b3fa8f723e0cf0bde4c9b11c7864e940a685e2a0e6",
    "spectral_number_field_pair_support_164_preflight_theory_audit.md":
        "a589312f780599266a6c43753e8f74c24a61562b826c71331b20944cc92c99c5",
    "spectral_deletion_resume_record/"
        "8491e1205e3ac79f0051d30df8ab7d1a4313e08c0085eb4271213f05597d3cbc.json":
        "743525ba8c35a4d71c7fdc5effa7f010ba304c13d25aaa80906865dc4a135296",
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
    matches = [row for row in data["candidate"] if row["source_id"] == 164]
    assert len(matches) == 1
    return matches[0]


def trim(polynomial):
    result = list(map(Q, polynomial))
    while len(result) > 1 and not result[-1]:
        result.pop()
    return result


def add(left, right):
    result = [Q(0)] * max(len(left), len(right))
    for polynomial in (left, right):
        for k, value in enumerate(polynomial):
            result[k] += value
    return trim(result)


def scale(polynomial, factor):
    return [factor * value for value in polynomial]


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


def quotient(dividend, divisor):
    value, remainder = divide(dividend, divisor)
    assert not any(remainder)
    return value


def mod_q(polynomial):
    remainder = divide(polynomial, q)[1]
    return remainder + [Q(0)] * (3 - len(remainder))


def affine(polynomial, constant, slope):
    result = [Q(0)]
    for value in reversed(polynomial):
        result = add(multiply(result, [constant, slope]), [value])
    return result


def evaluate(polynomial, argument):
    result = Q(0)
    for value in reversed(polynomial):
        result = result * argument + value
    return result


def derivative(polynomial):
    return [i * value for i, value in enumerate(polynomial) if i]


def reduce_matrix(matrix, width):
    rows = [list(map(Q, row)) for row in matrix]
    pivots = []
    for column in range(width):
        found = next((i for i in range(len(pivots), len(rows)) if rows[i][column]), None)
        if found is None:
            continue
        at = len(pivots)
        rows[at], rows[found] = rows[found], rows[at]
        divisor = rows[at][column]
        rows[at] = [value / divisor for value in rows[at]]
        for i, row in enumerate(rows):
            if i != at and row[column]:
                factor = row[column]
                rows[i] = [a - factor * b for a, b in zip(row, rows[at])]
        pivots.append(column)
    assert all(any(row[:width]) or not any(row[width:]) for row in rows)
    return rows, pivots


def fractions(matrix):
    return [list(map(Q, row)) for row in matrix]


producer = DATA["spectral_number_field_pair_support_164_preflight.json"]
frame = DATA["spectral_number_field_projection_frame_extension.json"]
frame_audit = DATA["spectral_number_field_projection_frame_extension_audit.json"]
r1 = DATA["spectral_rank_one_odd.json"]
r1_audit = DATA["spectral_rank_one_odd_audit.json"]
producer_names = set(EXPECTED) - {"spectral_number_field_pair_support_164_preflight.py",
                                 "spectral_number_field_pair_support_164_preflight.json"}
assert len(producer_names) == 11 and set(producer["input_sha256"]) == producer_names
assert all(HASH[name] == value for name, value in producer["input_sha256"].items())
assert producer["producer_sha256"] == HASH["spectral_number_field_pair_support_164_preflight.py"]
assert frame["assessment_complete"] and frame_audit["audit_complete"]
assert frame_audit["all_selected_parents_audited"]
assert frame_audit["expected_output_sha256"] == HASH["spectral_number_field_projection_frame_extension.json"]
assert frame_audit["expected_producer_sha256"] == HASH["spectral_number_field_projection_frame_extension.py"]
assert frame_audit["auditor_sha256"] == HASH["spectral_number_field_projection_frame_extension_audit.py"]
assert r1["assessment_complete"] and r1_audit["audit_complete"]
assert all(HASH[name] == value for name, value in r1_audit["artifact_sha256"].items())
parent, checked_parent = selected(frame), selected(frame_audit)
assert parent["complete"] and checked_parent["audit_complete"]
assert checked_parent["complete_feasible_class_coverage_verified"]
assert not parent["excluded"] and not checked_parent["excluded"]
assert len(parent["branch"]) == len(checked_parent["branch"]) == 1
leaf, checked_leaf = parent["branch"][0], checked_parent["branch"][0]
allowed = [0, 1, 11, 19, 20, 28, 29, 45, 74, 144, 181, 233, 267]
position = {value: i for i, value in enumerate(allowed)}
binding = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one",
           "source_file": "spectral_rank_one_odd.json", "source_sha256": HASH["spectral_rank_one_odd.json"],
           "projection_joint_class_index": 0}
for record in (leaf, checked_leaf, producer):
    assert record["norm_joint_class_index"] == record["number_field_class_index"] == 0
    assert record["inherited_projection_identity"] == binding
    assert record["allowed_deletion_index"] == allowed
for record in (parent, checked_parent):
    assert record["retained_union_deletion_index"] == allowed
for record in (leaf, checked_leaf):
    assert record["representative_deletion_index"] == 0
    assert record["configuration"]["status"] == "rationally feasible"
for key in ("full_projection_source_and_support_case_binding_verified",
            "square_root_source_and_square_identity_verified", "trace_form_and_inverse_verified",
            "all_frame_outer_products_and_target_verified"):
    assert checked_leaf[key]
assert producer["incoming_feasible_frame_leaf_identity"] == [[164, 0, 0]]
assert producer["complete_inherited_surviving_leaf_coverage_verified"]
assert producer["inherited_projection_source_and_support_case_binding_verified"]
ordinary_name = parent["ordinary_record_file"]
ordinary = DATA[ordinary_name]
assert parent["ordinary_record_sha256"] == HASH[ordinary_name]
assert frame_audit["verified_input_sha256"][ordinary_name] == HASH[ordinary_name]
assert ordinary["complete"] and ordinary["origin"]["original_source_id"] == 164
r1_parent, r1_checked = selected(r1), selected(r1_audit)
assert r1_parent["record_file"] == r1_checked["record_file"] == ordinary_name
assert r1_parent["record_sha256"] == r1_checked["record_sha256"] == HASH[ordinary_name]
assert r1_parent["simple_integer_eigenvalue"] == r1_checked["simple_integer_eigenvalue"] == [7]
assert r1_parent["joint_class"][0]["squarefree_class_by_simple_eigenvalue"] == [1]
assert set(allowed) <= set(r1_parent["joint_class"][0]["allowed_deletion_index"])

# Reconstruct the square-free polynomial and full ordinary target in x.
q = list(map(Q, [-1306, 371, -34, 1]))
m = q
for root in (-5, 7, 11, 13):
    m = multiply(m, [-root, 1])
assert list(reversed(q)) == parent["factor_polynomial_descending"] == checked_parent["factor_polynomial_descending"]
assert list(reversed(m)) == parent["minimal_polynomial_descending"]
assert list(reversed(m)) == checked_parent["minimal_polynomial_descending"] == r1_parent["minimal_polynomial_descending"]
assert list(reversed(scale(affine(m, 11, 2), Q(1, 128)))) == list(map(Q, ordinary["squarefree"]))
normalized_f = scale(affine(q, 11, 2), Q(1, 4))
for root, multiplicity in ((0, 8), (-2, 1), (1, 5)):
    for _ in range(multiplicity):
        normalized_f = multiply(normalized_f, [-root, 1])
assert list(reversed(normalized_f)) == list(map(Q, ordinary["F_coefficient"]))
assert ordinary["eleven_multiplicity"] == 9 and ordinary["distinct_eigenvalue_count"] == 7
assert all(evaluate([int(value) % 5 for value in q], x) % 5 for x in range(5))
discriminant = (q[2] ** 2 * q[1] ** 2 - 4 * q[1] ** 3 - 4 * q[2] ** 3 * q[0]
                - 27 * q[0] ** 2 + 18 * q[2] * q[1] * q[0])
assert discriminant == 7396 and discriminant > 0
target_x = [Q(0)]
for factor, multiplicity in (([5, 1], 41), ([-7, 1], 1), ([-11, 1], 9), ([-13, 1], 5), (q, 1)):
    target_x = add(target_x, scale(multiply(derivative(factor), quotient(m, factor)), multiplicity))
ordinary_target = list(reversed(scale(affine(target_x, 11, 2), Q(1, 64))))
assert ordinary_target == ordinary["target"] == list(map(Q, checked_parent["ordinary_target_rebuilt"]))
assert len(ordinary_target) == 7 and ordinary_target[0] == 59

# Independently invert m'(theta) by solving its coefficient multiplication map.
m_prime = derivative(m)
inverse_columns = [mod_q([Q(0)] * k + m_prime) for k in range(3)]
inverse_rows, pivots = reduce_matrix(
    [[inverse_columns[j][i] for j in range(3)] + [int(i == 0)] for i in range(3)], 3)
assert pivots == [0, 1, 2]
m_prime_inverse = [row[-1] for row in inverse_rows]
assert mod_q(multiply(m_prime, m_prime_inverse)) == [1, 0, 0]
assert m_prime_inverse == list(map(Q, checked_parent["minimal_derivative_inverse_mod_factor_ascending"]))
deletion = {i: list(map(Q, reversed(ordinary["deck"][i]))) for i in allowed}
h = {i: scale(affine(deletion[i], Q(-11, 2), Q(1, 2)), 64) for i in allowed}
beta = {i: list(map(Q, leaf["beta_ascending"][str(i)])) for i in allowed}
assert beta[0] == [1, 0, 0] and beta[267] == [139, -24, 1]
assert beta[233] == [64, Q(-23, 2), Q(1, 2)]
assert all(any(beta[i]) and any(mod_q(h[i])) for i in allowed)
for i in allowed:
    assert mod_q(multiply(h[0], multiply(beta[i], beta[i]))) == mod_q(h[i])
w = mod_q(multiply(h[0], m_prime_inverse))
assert w == list(map(Q, checked_leaf["trace_weight_ascending"]))

# Newton traces are reconstructed from q, not taken from the producer's T.
newton = [Q(3)]
descending_q = list(reversed(q))
for k in range(1, 8):
    value = sum(descending_q[j] * newton[k - j] for j in range(1, min(k, 4)))
    if k <= 3:
        value += k * descending_q[k]
    newton.append(-value)
assert newton[:7] == checked_parent["newton_power_sum"]


def trace(polynomial):
    return sum(value * newton[k] for k, value in enumerate(mod_q(polynomial)))


trace_form = [[trace([Q(0)] * (i + j) + w) for j in range(3)] for i in range(3)]
assert trace_form == fractions(leaf["trace_form"])
inverse_rows, pivots = reduce_matrix(
    [row + [int(i == j) for j in range(3)] for i, row in enumerate(trace_form)], 3)
assert pivots == [0, 1, 2]
trace_inverse = [row[3:] for row in inverse_rows]
assert trace_inverse == fractions(leaf["trace_form_inverse"])
weighted_weight = multiply(w, [5, 1])
weighted_form = [[trace([Q(0)] * (i + j) + weighted_weight) for j in range(3)] for i in range(3)]
assert weighted_form == [[Q(value, 4) for value in row] for row in
                         [[1, 11, 125], [11, 125, 1475], [125, 1475, 18141]]]
assert weighted_form == fractions(producer["cubic"]["weighted_trace_form"])
fresh_moments = [trace([Q(0)] * k + w) for k in range(6)]
assert fresh_moments == list(map(Q, producer["cubic"]["trace_weight_moments_degree_0_through_5"]))
pair_residue = {}


def prescribed_pair(left, right):
    assert (left, right) in ((267, 0), (233, 233))
    assert (left, right) not in pair_residue
    integrand = mod_q(multiply(weighted_weight, multiply(beta[left], beta[right])))
    pair_residue[left, right] = integrand
    return trace(integrand)


entry2670 = prescribed_pair(267, 0)
entry233233 = prescribed_pair(233, 233)
assert entry2670 == 0 and entry233233 == 2
assert list(pair_residue) == [(267, 0), (233, 233)]

# Rebuild every inherited frame row using the independently reconstructed T.
coordinates = [(i, j) for i in range(3) for j in range(i, 3)]
scales = [1, 1, 1, 4, 4, 4]
assert list(map(list, coordinates)) == leaf["frame_upper_triangle_coordinate"]
assert scales == leaf["frame_row_scale"]
frame_columns = [[beta[t][i] * beta[t][j] * factor for (i, j), factor in zip(coordinates, scales)]
                 for t in allowed]
frame_target = [trace_inverse[i][j] * factor for (i, j), factor in zip(coordinates, scales)]
assert frame_columns == leaf["frame_column_by_allowed_index"] and frame_target == leaf["frame_target"]
columns = [ordinary["deck"][i] + row for i, row in zip(allowed, frame_columns)]
target = ordinary_target + frame_target
assert len(columns) == len(target) == 13
assert all(Q(value).denominator == 1 for row in columns for value in row)
assert all(Q(value).denominator == 1 for value in target)
columns = [list(map(int, row)) for row in columns]
target = list(map(int, target))
saved_count = producer["count"]
assert columns == saved_count["full_ordinary_plus_frame_column_by_allowed_index"]
assert target == saved_count["full_ordinary_plus_frame_target"]
assert target == list(map(Q, checked_leaf["configuration"]["full_recomputed_target"]))
count_matrix = [[columns[j][i] for j in range(13)] + [target[i]] for i in range(13)]
count_rref, count_pivots = reduce_matrix(count_matrix, 13)
assert count_pivots == list(range(8))
assert all(not any(row) for row in count_rref[8:])
assert count_rref == fractions(saved_count["full_count_augmented_rref"])
free = [allowed[i] for i in range(13) if i not in count_pivots]
assert free == saved_count["free_count_deletion_index"] == [74, 144, 181, 233, 267]
assert saved_count["equality_coefficient_rank"] == 8 and saved_count["equality_affine_dimension"] == 5
assert saved_count["ordinary_row_count"] == 7 and saved_count["frame_row_count"] == 6
row_specification = [(0, {0: 1, 74: -2, 144: -4, 181: -2, 233: -2, 267: -2}, 10),
                     (29, {29: 1, 74: 1, 233: -1, 267: -2}, -4)]
identities = saved_count["two_original_row_identity"]
assert len(identities) == 2
verified_rows = []
for saved, (leading, sparse, right) in zip(identities, row_specification):
    multiplier = list(map(Q, saved["original_row_multiplier"]))
    assert len(multiplier) == 13 and saved["leading_deletion_index"] == leading
    coefficient = [sum(a * b for a, b in zip(multiplier, column)) for column in columns]
    assert coefficient == saved["coefficient_in_allowed_order"] == [sparse.get(i, 0) for i in allowed]
    assert sum(a * b for a, b in zip(multiplier, target)) == saved["target"] == right
    assert count_rref[count_pivots.index(position[leading])] == coefficient + [right]
    verified_rows.append({"leading_deletion_index": leading,
                          "original_row_multiplier": list(map(str, multiplier)),
                          "full_column_evaluation": list(map(str, coefficient)), "target_evaluation": str(right)})

# Recover rational amplitudes from raw h_i(7), including the negative m' sign.
denominator = {root: evaluate(m_prime, root) for root in (7, 11, 13)}
assert denominator == {7: -9216, 11: 1024, 13: -6912}
root7 = next(row for row in r1_parent["root"] if row["eigenvalue"] == 7)
assert root7["minimal_polynomial_derivative"] == denominator[7]
assert root7["positive_rank_one_trace"] == -denominator[7] == 9216
positive_diagonal = [-evaluate(h[i], 7) for i in allowed]
assert all(value.denominator == 1 and value >= 0 for value in positive_diagonal)
assert positive_diagonal == [root7["diagonal"][i] for i in allowed]
raw_magnitude = [isqrt(int(value)) for value in positive_diagonal]
assert all(a * a == value for a, value in zip(raw_magnitude, positive_diagonal))
magnitude_scale = 0
for value in raw_magnitude:
    magnitude_scale = gcd(magnitude_scale, value)
assert magnitude_scale == 8
amplitude = [value // magnitude_scale for value in raw_magnitude]
assert amplitude == [1, 1, 1, 0, 3, 1, 2, 2, 0, 2, 4, 4, 0]
norm_multiplier = [Q(-64, magnitude_scale ** 2) * (-2) ** (6 - k) for k in range(7)] + [Q(0)] * 6
assert [sum(a * b for a, b in zip(norm_multiplier, column)) for column in columns] == [a * a for a in amplitude]
normalization = sum(a * b for a, b in zip(norm_multiplier, target))
assert normalization == 144 and normalization * magnitude_scale ** 2 == root7["positive_rank_one_trace"]
diagonal7 = [evaluate(h[i], 7) / denominator[7] for i in allowed]
diagonal11 = [evaluate(h[i], 11) / denominator[11] for i in allowed]
diagonal13 = [evaluate(h[i], 13) / denominator[13] for i in allowed]
assert all(value >= 0 for row in (diagonal7, diagonal11, diagonal13) for value in row)
assert diagonal7 == [Q(a * a) / normalization for a in amplitude]
q0 = [evaluate(deletion[i], 0) for i in allowed]
q1 = [evaluate(deletion[i], 1) for i in allowed]
qminus2 = [evaluate(deletion[i], -2) for i in allowed]
assert diagonal11 == [value / 16 for value in q0]
assert diagonal13 == [-value / 108 for value in q1]
assert qminus2 == [-a * a for a in amplitude]
residual_diagonal = [16 * a + 18 * b for a, b in zip(diagonal11, diagonal13)]
cubic_diagonal = [5 - d - 12 * e for d, e in zip(residual_diagonal, diagonal7)]
saved_root = producer["rational_root"]
assert saved_root["eigenvalue"] == 7 and saved_root["multiplicity"] == saved_root["selected_squarefree_class"] == 1
assert saved_root["raw_magnitude_scale"] == magnitude_scale
assert saved_root["positive_rank_one_trace"] == root7["positive_rank_one_trace"]
assert list(map(Q, saved_root["normalized_magnitude_in_allowed_order"])) == amplitude
assert Q(saved_root["squared_norm_for_every_feasible_count_vector"]) == normalization
assert saved_root["norm_identity_verified_by_evaluating_original_count_target"]
assert list(map(Q, saved_root["orthogonal_projector_diagonal_in_allowed_order"])) == diagonal7
assert saved_root["signs_are_independent_per_coordinate_after_common_cubic_switch"]
saved_projector = producer["projector"]
assert list(map(Q, saved_projector["E11_diagonal_in_allowed_order"])) == diagonal11
assert list(map(Q, saved_projector["E13_diagonal_in_allowed_order"])) == diagonal13
assert list(map(Q, saved_projector["residual_diagonal_in_allowed_order"])) == residual_diagonal
assert list(map(Q, saved_projector["weighted_cubic_diagonal_from_spectral_decomposition"])) == cubic_diagonal
assert saved_projector["residual_positive_semidefinite"]

# Same-sign capacities follow symbolically from positivity of the all-ones form.
capacity = []
for i, a, d in zip(allowed, amplitude, residual_diagonal):
    if d < 4:
        upper = Q(4) / (4 - d)
        per_sign = upper.numerator // upper.denominator
        signs = 2 if a else 1
        capacity.append({"deletion_index": i, "residual_diagonal": str(d),
                         "same_sign_real_upper_bound": str(upper),
                         "same_sign_integer_capacity": per_sign, "sign_class_count": signs,
                         "total_type_capacity": signs * per_sign})
assert capacity == saved_projector["same_type_capacity"]
at267, at233 = position[267], position[233]
assert diagonal7[at267] == diagonal11[at267] == diagonal13[at267] == 0
assert residual_diagonal[at267] == amplitude[at267] == 0
assert q0[at267] == q1[at267] == qminus2[at267] == 0
assert q0[at233] == 0 and q1[at233] == -10
assert residual_diagonal[at233] == Q(5, 3) and amplitude[at233] == 4
assert entry233233 == cubic_diagonal[at233] == 2
known_same_sign = entry233233 + 12 * diagonal7[at233]
seidel_lower = known_same_sign - residual_diagonal[at233]
assert known_same_sign == Q(10, 3) and seidel_lower == Q(5, 3) > 1
same_pair_residual_values = [Q(sign) - known_same_sign for sign in (-1, 1)]
assert all(value * value > residual_diagonal[at233] ** 2 for value in same_pair_residual_values)
capacity233 = next(row for row in capacity if row["deletion_index"] == 233)
assert capacity233["same_sign_integer_capacity"] == 1 and capacity233["total_type_capacity"] == 2
assert row_specification[0][2] == 10 and row_specification[1][2] == -4
type0_lower_bound = row_specification[0][2]
type233_lower_bound = -row_specification[1][2]
assert type0_lower_bound > 0 and type233_lower_bound == 4 > capacity233["total_type_capacity"]

saved_zero = producer["zero_pair"]
assert saved_zero["deletion_index"] == [267, 0]
assert Q(saved_zero["weighted_cubic_entry"]) == Q(saved_zero["forced_seidel_off_diagonal_if_type267_present"]) == entry2670
assert list(map(Q, saved_zero["type267_E7_E11_E13_diagonal"])) == [0, 0, 0]
assert saved_zero["type0_required_count_at_least"] == type0_lower_bound
for key in ("type267_entire_residual_row_zero", "type267_rational_projector_entire_row_zero",
            "contradiction_to_off_diagonal_in_minus_one_plus_one", "type267_count_forced_zero"):
    assert saved_zero[key]
saved_same = producer["same_type_pair"]
assert saved_same["deletion_index"] == [233, 233]
assert Q(saved_same["weighted_cubic_entry"]) == entry233233
assert Q(saved_same["equal_lambda7_sign_known_spectral_entry"]) == known_same_sign
assert Q(saved_same["residual_diagonal"]) == residual_diagonal[at233]
assert Q(saved_same["cauchy_forced_seidel_entry_lower_bound"]) == seidel_lower
assert saved_same["independent_lambda7_sign_classes"] == saved_same["total_type_capacity"] == 2
assert saved_same["each_sign_class_capacity"] == 1
assert saved_same["forced_count_lower_bound_after_zero_pair"] == type233_lower_bound
assert saved_same["two_vertices_in_one_sign_class_impossible"] and saved_same["contradiction"]
saved_cubic = producer["cubic"]
assert saved_cubic["reference_deletion_index"] == 0
assert fractions(saved_cubic["beta_ascending_in_allowed_order"]) == [beta[i] for i in allowed]
for key in ("all_thirteen_beta_square_identities_verified", "reference_h_nonzero_mod_cubic_verified",
            "common_rational_coordinate_switch_valid_for_all_allowed_types",
            "same_coordinate_switch_sign_at_all_cubic_embeddings"):
    assert saved_cubic[key]
assert not saved_cubic["rational_eigenvalue_sign_alignment_assumed"]
for key, value in (("type0_count_lower_bound_from_nonnegativity", 10),
                   ("type267_forced_count_by_zero_pair", 0),
                   ("type233_count_lower_bound_after_type267_zero", 4),
                   ("type233_count_upper_bound_from_same_type_capacity", 2)):
    assert saved_count[key] == value
assert saved_count["both_original_row_multiplier_identities_verified"]
assert saved_count["full_frame_outer_products_and_target_rechecked"]
assert saved_count["full_nonnegative_countspace_excluded"]
saved_spectrum = producer["spectrum"]
assert saved_spectrum["minimal_polynomial_descending"] == list(reversed(m))
assert saved_spectrum["factor_polynomial_descending"] == list(reversed(q))
assert saved_spectrum["ordinary_F_and_squarefree_identities_verified"]
assert saved_spectrum["q_irreducible_by_no_root_mod5"] and Q(saved_spectrum["q_discriminant"]) == discriminant
assert {int(k): Q(v) for k, v in saved_spectrum["minimal_derivative_at_rational_eigenvalue"].items()} == denominator
assert producer["assessment_complete"] and producer["source_id"] == 164
assert producer["kernel_type_pair_count_evaluated"] == 2
assert producer["prescribed_kernel_type_pair"] == [[267, 0], [233, 233]]
assert producer["excluded"] and producer["new_excluded_parent_source_id"] == [164]

result = {
    "audit_complete": True, "independent_standard_library_verifier": True,
    "source_id": 164, "norm_joint_class_index": 0, "number_field_class_index": 0,
    "inherited_projection_identity": binding, "incoming_feasible_frame_leaf_identity": [[164, 0, 0]],
    "allowed_deletion_index": allowed,
    "complete_inherited_surviving_leaf_coverage_verified": True,
    "all_eleven_producer_input_sha256_verified": True,
    "producer_program_and_output_sha256_verified": True,
    "single_process_single_core": True, "numerical_audit_launch_count": 1,
    "working_cpu_limit_seconds_including_import": 1.5,
    "total_process_cpu_limit_seconds_including_import_and_output": 2,
    "producer_imported": False, "producer_replayed": False,
    "linear_programs_run": 0, "integer_count_search_run": False,
    "signed_sum_vectors_enumerated": 0, "all_pair_search_run": False,
    "graph_search_run": False, "new_square_class_decision_or_factorization_run": False,
    "kernel_type_pair_count_evaluated": 2, "prescribed_kernel_type_pair": [[267, 0], [233, 233]],
    "count": {
        "full_original_column_in_allowed_order": columns, "full_original_target": target,
        "ordinary_target_rebuilt_from_spectral_multiplicity": True,
        "full_frame_outer_products_and_target_rebuilt_from_independent_trace_form": True,
        "original_coefficient_rank": len(count_pivots), "original_affine_dimension": 13 - len(count_pivots),
        "full_count_augmented_rref": [list(map(str, row)) for row in count_rref],
        "free_count_deletion_index": free,
        "two_verified_original_row_identity": verified_rows,
        "both_saved_thirteen_original_row_multipliers_verified": True,
        "type0_count_lower_bound_from_nonnegativity": type0_lower_bound,
        "type267_forced_count_by_zero_pair": 0,
        "type233_count_lower_bound_after_type267_zero": type233_lower_bound,
        "type233_count_upper_bound_from_same_type_capacity": capacity233["total_type_capacity"],
        "full_nonnegative_countspace_excluded": True,
    },
    "field": {
        "factor_polynomial_descending": list(map(int, reversed(q))),
        "minimal_polynomial_descending": list(map(int, reversed(m))),
        "ordinary_F_and_squarefree_identities_verified": True,
        "q_irreducible_by_no_root_mod5": True, "q_discriminant": str(discriminant),
        "q_has_three_distinct_real_roots": True,
        "minimal_derivative_inverse_method": "Exact Fraction coefficient solve of multiplication by mprime modulo q",
        "minimal_derivative_inverse_mod_q_ascending": list(map(str, m_prime_inverse)),
        "trace_weight_h0_over_mprime_ascending": list(map(str, w)),
        "newton_power_sum_degree_0_through_7": list(map(str, newton)),
        "trace_form_recomputed": [list(map(str, row)) for row in trace_form],
        "trace_form_inverse_recomputed": [list(map(str, row)) for row in trace_inverse],
        "weighted_trace_form_recomputed": [list(map(str, row)) for row in weighted_form],
        "trace_weight_moments_degree_0_through_5_recomputed": list(map(str, fresh_moments)),
        "all_thirteen_beta_square_identities_rechecked_from_raw_ordinary": True,
        "producer_frozen_trace_form_used_to_compute_weight_or_entry": False,
    },
    "rational_root": {
        "eigenvalue": 7, "multiplicity": 1,
        "minimal_derivative_at_eigenvalue": str(denominator[7]),
        "positive_rank_one_trace": root7["positive_rank_one_trace"],
        "raw_positive_diagonal_in_allowed_order": list(map(str, positive_diagonal)),
        "raw_magnitude_common_divisor": magnitude_scale,
        "normalized_magnitude_in_allowed_order": amplitude,
        "squared_norm_for_every_feasible_count_vector": str(normalization),
        "squared_norm_original_row_multiplier": list(map(str, norm_multiplier)),
        "squared_norm_identity_verified_against_all_full_columns_and_target": True,
        "orthogonal_projector_diagonal_in_allowed_order": list(map(str, diagonal7)),
        "independent_vertex_sign_formula": "E7_ab=sigma_a*sigma_b*a_type(a)*a_type(b)/144",
        "signs_not_assumed_aligned_with_common_cubic_switch": True,
    },
    "projector": {
        "minimal_derivative_at_rational_eigenvalue": {str(k): str(v) for k, v in denominator.items()},
        "Q_at_zero_in_allowed_order": list(map(str, q0)),
        "Q_at_one_in_allowed_order": list(map(str, q1)),
        "Q_at_minus_two_in_allowed_order": list(map(str, qminus2)),
        "E11_diagonal_in_allowed_order": list(map(str, diagonal11)),
        "E13_diagonal_in_allowed_order": list(map(str, diagonal13)),
        "residual_definition": "L=Sprime+5I-C-12E7=16E11+18E13",
        "residual_positive_semidefinite": True,
        "residual_diagonal_in_allowed_order": list(map(str, residual_diagonal)),
        "cubic_diagonal_from_spectral_decomposition": list(map(str, cubic_diagonal)),
        "same_type_capacity": capacity,
        "same_sign_capacity_proof": "On k coordinates of one type and one lambda7 sign, L has diagonal d and off-diagonal at most d-4. Positivity gives 0<=ones^T L ones<=k*(4-k*(4-d)), hence k<=4/(4-d) for d<4.",
    },
    "switching": {
        "common_rational_coordinate_switch_valid_for_all_allowed_types": True,
        "same_coordinate_switch_sign_at_all_cubic_embeddings": True,
        "independent_pure_theory_audit_bound": True,
        "reason": "A present type0 reference has h0(theta) nonzero. The ratio of each actual K-eigenvector coordinate to its certified beta_type squares to 1, so its sign is rational and fixed by all three embeddings. This gives one cubic switch; lambda7 retains its actual vertex signs, with no prescribed alignment.",
    },
    "zero_pair": {
        "deletion_index": [267, 0],
        "trace_integrand_reduced_mod_q_ascending": list(map(str, pair_residue[267, 0])),
        "weighted_cubic_entry_from_newton_trace": str(entry2670),
        "type267_E7_E11_E13_diagonal": ["0", "0", "0"],
        "type0_required_count_at_least": type0_lower_bound,
        "zero_projector_row_forces_seidel_entry_zero_if_type267_present": True,
        "type267_forced_count": 0,
    },
    "same_type_pair": {
        "deletion_index": [233, 233],
        "trace_integrand_reduced_mod_q_ascending": list(map(str, pair_residue[233, 233])),
        "weighted_cubic_entry_from_newton_trace": str(entry233233),
        "same_type_cubic_entry_constant_after_common_switch": True,
        "equal_lambda7_sign_known_spectral_entry": str(known_same_sign),
        "residual_diagonal": str(residual_diagonal[at233]),
        "cauchy_forced_seidel_entry_lower_bound": str(seidel_lower),
        "residual_entry_for_seidel_minus_one_plus_one": list(map(str, same_pair_residual_values)),
        "both_principal_minor_values_negative": True,
        "sign_class_count": 2, "each_sign_class_capacity": 1, "total_type_capacity": 2,
        "count_lower_bound_after_zero_pair": type233_lower_bound,
        "count_lower_bound_exceeds_capacity": True,
    },
    "all_producer_count_projector_capacity_and_pair_claims_verified": True,
    "source164_excluded": True, "new_excluded_parent_source_id": [164],
    "scope": "Source164 only; no other leaf or pair search. Parent exclusion uses complete audited inherited single-leaf coverage and the two full original-row count identities.",
    "verified_input_sha256": HASH,
    "auditor_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
}
usage = resource.getrusage(resource.RUSAGE_SELF)
before_output = usage.ru_utime + usage.ru_stime
assert before_output < 1.5
result["process_cpu_seconds_including_import_before_output"] = before_output
signal.setitimer(signal.ITIMER_PROF, max(0.001, 2 - before_output))
OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
usage = resource.getrusage(resource.RUSAGE_SELF)
assert usage.ru_utime + usage.ru_stime < 2
print(json.dumps({"audit_complete": True, "source_id": 164,
                  "prescribed_kernel_type_pair": [[267, 0], [233, 233]],
                  "weighted_cubic_entry": [str(entry2670), str(entry233233)],
                  "process_cpu_seconds_including_import_and_full_json_output": usage.ru_utime + usage.ru_stime,
                  "output": OUTPUT.name}), flush=True)
