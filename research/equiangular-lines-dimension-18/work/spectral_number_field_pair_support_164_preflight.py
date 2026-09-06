"""Source164: two prescribed pair obstructions and exact full count-row certificates."""

import resource
import signal


def expire(signum, frame):
    raise RuntimeError("Source164 allocation expired: 1.5 CPU seconds working, 2 total")


signal.signal(signal.SIGPROF, expire)
usage = resource.getrusage(resource.RUSAGE_SELF)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 1.5 - usage.ru_utime - usage.ru_stime))

import hashlib
import json
from fractions import Fraction as F
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = WORK / "spectral_number_field_pair_support_164_preflight.json"
assert not OUTPUT.exists(), "The authorization permits one fresh diagnostic output"
INPUT = {}


def read(name, expected, parse=True):
    raw = (WORK / name).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == expected, name
    INPUT[name] = digest
    return json.loads(raw) if parse else raw


def mul(a, b):
    result = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            result[i + j] += x * y
    return result


def power(a, exponent):
    result = [F(1)]
    for _ in range(exponent):
        result = mul(result, a)
    return result


def evaluate(a, x):
    result = F(0)
    for coefficient in reversed(a):
        result = result * x + coefficient
    return result


def compose(a, affine):
    result = [F(0)]
    for coefficient in reversed(a):
        result = mul(result, affine)
        result[0] += coefficient
    while len(result) > 1 and not result[-1]:
        result.pop()
    return result


def remainder(a, monic):
    result = list(map(F, a))
    while len(result) >= len(monic):
        scale = result[-1]
        shift = len(result) - len(monic)
        for j, coefficient in enumerate(monic):
            result[shift + j] -= scale * coefficient
        result.pop()
    return result + [F(0)] * (len(monic) - 1 - len(result))


def rref(matrix, width):
    rows = [list(map(F, row)) for row in matrix]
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


frame = read("spectral_number_field_projection_frame_extension.json",
             "0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7")
frame_audit = read("spectral_number_field_projection_frame_extension_audit.json",
                   "e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802")
rank_one = read("spectral_rank_one_odd.json",
                "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e")
rank_one_audit = read("spectral_rank_one_odd_audit.json",
                      "3c956ae78b189783dba84ca8109ce67d5e0f3718d0e7308eeaf5f606faa8080a")
for name, digest in (
    ("spectral_number_field_projection_frame_extension.py", "8482ff0b887872f3d9273e3b130266b19e06cdfea57dee686ca43772a6e98800"),
    ("spectral_number_field_projection_frame_extension_audit.py", "18f8e94ea88491db2e26588e929f57567351b7ae01eda05b6792981723c7f228"),
    ("spectral_rank_one_odd.py", "839ef550a6500354edfa53fed791850e9a65d4af45f14c7ef12aa966c2af38fa"),
    ("spectral_rank_one_odd_audit.py", "16d3154986c03bd5f469d9a8b61b3eacb966dd9cd782fa03fb9643647e257a6c"),
    ("spectral_number_field_cross_factor_preflight.md", "4d1b513e82593b11d2f123b3fa8f723e0cf0bde4c9b11c7864e940a685e2a0e6"),
    ("spectral_number_field_pair_support_164_preflight_theory_audit.md", "a589312f780599266a6c43753e8f74c24a61562b826c71331b20944cc92c99c5"),
):
    read(name, digest, False)
assert frame["assessment_complete"] and frame_audit["audit_complete"]
assert frame_audit["all_selected_parents_audited"]
assert frame_audit["expected_output_sha256"] == INPUT["spectral_number_field_projection_frame_extension.json"]
assert frame_audit["expected_producer_sha256"] == INPUT["spectral_number_field_projection_frame_extension.py"]
assert frame_audit["auditor_sha256"] == INPUT["spectral_number_field_projection_frame_extension_audit.py"]
assert rank_one["assessment_complete"] and rank_one_audit["audit_complete"]
assert rank_one_audit["artifact_sha256"]["spectral_rank_one_odd.json"] == INPUT["spectral_rank_one_odd.json"]

parent = next(p for p in frame["candidate"] if p["source_id"] == 164)
audited_parent = next(p for p in frame_audit["candidate"] if p["source_id"] == 164)
assert parent["complete"] and audited_parent["audit_complete"]
assert audited_parent["complete_feasible_class_coverage_verified"]
assert not parent["excluded"] and not audited_parent["excluded"]
assert len(parent["branch"]) == len(audited_parent["branch"]) == 1
leaf, audited_leaf = parent["branch"][0], audited_parent["branch"][0]
assert leaf["norm_joint_class_index"] == audited_leaf["norm_joint_class_index"] == 0
assert leaf["number_field_class_index"] == audited_leaf["number_field_class_index"] == 0
assert leaf["configuration"]["status"] == audited_leaf["configuration"]["status"] == "rationally feasible"
binding = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one",
           "source_file": "spectral_rank_one_odd.json", "source_sha256": INPUT["spectral_rank_one_odd.json"],
           "projection_joint_class_index": 0}
assert binding == leaf["inherited_projection_identity"] == audited_leaf["inherited_projection_identity"]
for key in ("full_projection_source_and_support_case_binding_verified",
            "square_root_source_and_square_identity_verified", "trace_form_and_inverse_verified",
            "all_frame_outer_products_and_target_verified"):
    assert audited_leaf[key]
allowed = [0, 1, 11, 19, 20, 28, 29, 45, 74, 144, 181, 233, 267]
assert allowed == leaf["allowed_deletion_index"] == audited_leaf["allowed_deletion_index"]
assert allowed == parent["retained_union_deletion_index"] == audited_parent["retained_union_deletion_index"]
assert leaf["representative_deletion_index"] == audited_leaf["representative_deletion_index"] == 0
position = {value: i for i, value in enumerate(allowed)}
ordinary = read(parent["ordinary_record_file"], parent["ordinary_record_sha256"])
assert ordinary["complete"] and ordinary["origin"]["original_source_id"] == 164
assert frame_audit["verified_input_sha256"][parent["ordinary_record_file"]] == INPUT[parent["ordinary_record_file"]]
assert list(map(F, ordinary["target"])) == list(map(F, audited_parent["ordinary_target_rebuilt"]))
columns = [ordinary["deck"][i] + extra for i, extra in zip(allowed, leaf["frame_column_by_allowed_index"])]
target = ordinary["target"] + leaf["frame_target"]
width, height = len(allowed), len(target)
assert (width, height) == (13, 13)
count_rows = [[column[a] for column in columns] + [target[a]] for a in range(height)]
tracked = [row + [int(a == b) for b in range(height)] for a, row in enumerate(count_rows)]
reduced, pivots = rref(tracked, width)
assert pivots == list(range(8))
assert all(not any(row[:width + 1]) for row in reduced[len(pivots):])
free = [allowed[i] for i in range(width) if i not in pivots]
assert free == [74, 144, 181, 233, 267]
identity = []
for leading, sparse, rhs in (
    (0, {0: 1, 74: -2, 144: -4, 181: -2, 233: -2, 267: -2}, 10),
    (29, {29: 1, 74: 1, 233: -1, 267: -2}, -4),
):
    row = reduced[pivots.index(position[leading])]
    multiplier = row[width + 1:]
    coefficient = [sum(a * b for a, b in zip(multiplier, column)) for column in columns]
    assert len(multiplier) == height
    assert coefficient == [sparse.get(i, 0) for i in allowed]
    assert sum(a * b for a, b in zip(multiplier, target)) == rhs
    identity.append({"leading_deletion_index": leading,
                     "original_row_multiplier": list(map(str, multiplier)),
                     "coefficient_in_allowed_order": list(map(int, coefficient)), "target": rhs})

q = list(map(F, reversed(parent["factor_polynomial_descending"])))
assert q == [-1306, 371, -34, 1]
m = q
for root in (-5, 7, 11, 13):
    m = mul(m, [-root, 1])
assert list(reversed(m)) == parent["minimal_polynomial_descending"] == audited_parent["minimal_polynomial_descending"]
assert list(reversed([value / 128 for value in compose(m, [11, 2])])) == list(map(F, ordinary["squarefree"]))
f_normalized = [value / 4 for value in compose(q, [11, 2])]
f_normalized = mul(mul(mul(f_normalized, power([0, 1], 8)), [2, 1]), power([-1, 1], 5))
assert list(reversed(f_normalized)) == list(map(F, ordinary["F_coefficient"]))
assert ordinary["eleven_multiplicity"] == 9 and ordinary["distinct_eigenvalue_count"] == 7
assert all(evaluate([int(value) % 5 for value in q], x) % 5 for x in range(5))
discriminant = 18 * q[2] * q[1] * q[0] - 4 * q[2] ** 3 * q[0] + q[2] ** 2 * q[1] ** 2 - 4 * q[1] ** 3 - 27 * q[0] ** 2
assert discriminant == 7396
m_prime = [i * m[i] for i in range(1, len(m))]
derivative_values = {root: evaluate(m_prime, root) for root in (7, 11, 13)}
assert derivative_values == {7: -9216, 11: 1024, 13: -6912}

r1_parent = next(p for p in rank_one["candidate"] if p["source_id"] == 164)
r1_checked = next(p for p in rank_one_audit["candidate"] if p["source_id"] == 164)
assert r1_parent["record_file"] == r1_checked["record_file"] == parent["ordinary_record_file"]
assert r1_parent["record_sha256"] == r1_checked["record_sha256"] == parent["ordinary_record_sha256"]
assert r1_parent["minimal_polynomial_descending"] == parent["minimal_polynomial_descending"]
assert r1_parent["simple_integer_eigenvalue"] == r1_checked["simple_integer_eigenvalue"] == [7]
projection = r1_parent["joint_class"][0]
assert set(allowed) <= set(projection["allowed_deletion_index"])
assert projection["squarefree_class_by_simple_eigenvalue"] == [1]
r1_root = next(r for r in r1_parent["root"] if r["eigenvalue"] == 7)
assert r1_root["positive_rank_one_trace"] == 9216
a = list(map(F, [1, 1, 1, 0, 3, 1, 2, 2, 0, 2, 4, 4, 0]))
Q = {i: list(map(F, reversed(ordinary["deck"][i]))) for i in allowed}
h = {i: [64 * value for value in compose(Q[i], [F(-11, 2), F(1, 2)])] for i in allowed}
beta = {i: list(map(F, leaf["beta_ascending"][str(i)])) for i in allowed}
assert beta[0] == [1, 0, 0] and beta[267] == [139, -24, 1] and beta[233] == [64, F(-23, 2), F(1, 2)]
assert any(remainder(h[0], q))
for i in allowed:
    assert remainder(mul(h[0], mul(beta[i], beta[i])), q) == remainder(h[i], q)
q0 = [evaluate(Q[i], 0) for i in allowed]
q1 = [evaluate(Q[i], 1) for i in allowed]
qminus2 = [evaluate(Q[i], -2) for i in allowed]
assert q0 == [3, 1, 1, 4, 1, 1, 0, 0, 0, 0, 0, 0, 0]
assert q1 == [-10, -16, -10, 0, -18, -16, -16, -10, -18, -10, -16, -10, 0]
assert all(-value == amplitude * amplitude for value, amplitude in zip(qminus2, a))
assert [r1_root["diagonal"][i] for i in allowed] == [int(64 * amplitude * amplitude) for amplitude in a]
assert all(-evaluate(h[i], 7) == r1_root["diagonal"][i] for i in allowed)
normalization = -evaluate(list(map(F, reversed(ordinary["target"]))), -2)
assert normalization == 144 and 64 * normalization == r1_root["positive_rank_one_trace"]
e7 = [amplitude * amplitude / normalization for amplitude in a]
e11 = [value / 16 for value in q0]
e13 = [-value / 108 for value in q1]
assert all(evaluate(h[i], 11) / derivative_values[11] == diagonal for i, diagonal in zip(allowed, e11))
assert all(evaluate(h[i], 13) / derivative_values[13] == diagonal for i, diagonal in zip(allowed, e13))
assert all(evaluate(h[i], 7) / derivative_values[7] == diagonal for i, diagonal in zip(allowed, e7))
d = [16 * left + 18 * right for left, right in zip(e11, e13)]
c_diagonal = [5 - value - 12 * rational for value, rational in zip(d, e7)]
assert d == list(map(F, ["14/3", "11/3", "8/3", "4", "4", "11/3", "8/3", "5/3", "3", "5/3", "8/3", "5/3", "0"]))

trace_form = [list(map(F, row)) for row in leaf["trace_form"]]
trace_inverse = [list(map(F, row)) for row in leaf["trace_form_inverse"]]
assert all(sum(trace_form[i][k] * trace_inverse[k][j] for k in range(3)) == int(i == j)
           for i in range(3) for j in range(3))
frame_coordinate = [(i, j) for i in range(3) for j in range(i, 3)]
assert list(map(list, frame_coordinate)) == leaf["frame_upper_triangle_coordinate"]
frame_scale = leaf["frame_row_scale"]
assert frame_scale == [1, 1, 1, 4, 4, 4]
assert [[beta[t][i] * beta[t][j] * scale for (i, j), scale in zip(frame_coordinate, frame_scale)]
        for t in allowed] == leaf["frame_column_by_allowed_index"]
assert [trace_inverse[i][j] * scale for (i, j), scale in zip(frame_coordinate, frame_scale)] == leaf["frame_target"]
moments = [trace_form[0][0], trace_form[0][1], trace_form[0][2], trace_form[1][2], trace_form[2][2]]
assert moments == [F(value, 8272) for value in (131, 1413, 15683, 180085, 2149875)]
moments.append(34 * moments[4] - 371 * moments[3] + 1306 * moments[2])
weighted_form = [[5 * moments[i + j] + moments[i + j + 1] for j in range(3)] for i in range(3)]
integer_weighted_form = [[1, 11, 125], [11, 125, 1475], [125, 1475, 18141]]
assert weighted_form == [[F(value, 4) for value in row] for row in integer_weighted_form]


def entry(i, j):
    return sum(beta[i][a] * weighted_form[a][b] * beta[j][b] for a in range(3) for b in range(3))


c2670 = entry(267, 0)
c233233 = entry(233, 233)
assert c2670 == 0 and c233233 == c_diagonal[position[233]] == 2
assert d[position[267]] == a[position[267]] == 0
assert e11[position[267]] == e13[position[267]] == e7[position[267]] == 0
assert d[position[233]] == F(5, 3) and a[position[233]] == 4
equal_sign_known_entry = c233233 + 12 * a[position[233]] ** 2 / normalization
assert equal_sign_known_entry == F(10, 3)
assert equal_sign_known_entry - d[position[233]] == F(5, 3) > 1
capacity = []
for i, amplitude, diagonal in zip(allowed, a, d):
    if diagonal < 4:
        bound = F(4) / (4 - diagonal)
        per_sign = bound.numerator // bound.denominator
        sign_count = 2 if amplitude else 1
        capacity.append({"deletion_index": i, "residual_diagonal": str(diagonal),
                         "same_sign_real_upper_bound": str(bound),
                         "same_sign_integer_capacity": per_sign, "sign_class_count": sign_count,
                         "total_type_capacity": sign_count * per_sign})
assert next(row for row in capacity if row["deletion_index"] == 233)["total_type_capacity"] == 2

# The working phase has finished; retain the absolute two-second process cap.
usage = resource.getrusage(resource.RUSAGE_SELF)
assert usage.ru_utime + usage.ru_stime < 1.5
signal.setitimer(signal.ITIMER_PROF, max(0.001, 2 - usage.ru_utime - usage.ru_stime))
result = {
    "assessment_complete": True,
    "independent_numerical_audit_complete": False,
    "source_id": 164, "norm_joint_class_index": 0, "number_field_class_index": 0,
    "scope": "Only source164's complete surviving leaf, two prescribed type pairs, and full original count-row certificates",
    "inherited_projection_identity": binding,
    "incoming_feasible_frame_leaf_identity": [[164, 0, 0]],
    "complete_inherited_surviving_leaf_coverage_verified": True,
    "inherited_projection_source_and_support_case_binding_verified": True,
    "allowed_deletion_index": allowed,
    "numerical_production_launch_count": 1,
    "process_cpu_budget_seconds_including_import_and_output": 2,
    "working_process_cpu_budget_seconds_including_import": 1.5,
    "single_process_single_core": True,
    "linear_programs_run": 0, "integer_count_search_run": False,
    "signed_sum_vectors_enumerated": 0, "all_pair_search_run": False,
    "graph_search_run": False, "new_square_class_decision_or_factorization_run": False,
    "kernel_type_pair_count_evaluated": 2,
    "prescribed_kernel_type_pair": [[267, 0], [233, 233]],
    "count": {
        "full_ordinary_plus_frame_column_by_allowed_index": columns,
        "full_ordinary_plus_frame_target": target,
        "ordinary_row_count": 7, "frame_row_count": 6,
        "equality_coefficient_rank": len(pivots), "equality_affine_dimension": width - len(pivots),
        "full_count_augmented_rref": [list(map(str, row[:width + 1])) for row in reduced],
        "free_count_deletion_index": free,
        "two_original_row_identity": identity,
        "both_original_row_multiplier_identities_verified": True,
        "full_frame_outer_products_and_target_rechecked": True,
        "type0_count_lower_bound_from_nonnegativity": 10,
        "type267_forced_count_by_zero_pair": 0,
        "type233_count_lower_bound_after_type267_zero": 4,
        "type233_count_upper_bound_from_same_type_capacity": 2,
        "full_nonnegative_countspace_excluded": True,
    },
    "spectrum": {
        "characteristic_polynomial_factorization": "(x+5)^41 (x-7) (x-11)^9 (x-13)^5 (x^3-34x^2+371x-1306)",
        "ordinary_F_factorization": "2 t^8 (t+2) (t-1)^5 (t^3-t^2/2-7t/2-1)",
        "ordinary_F_and_squarefree_identities_verified": True,
        "minimal_polynomial_descending": list(map(int, reversed(m))),
        "factor_polynomial_descending": list(map(int, reversed(q))),
        "q_irreducible_by_no_root_mod5": True, "q_discriminant": str(discriminant),
        "minimal_derivative_at_rational_eigenvalue": {str(k): str(v) for k, v in derivative_values.items()},
    },
    "rational_root": {
        "eigenvalue": 7, "multiplicity": 1, "selected_squarefree_class": 1,
        "positive_rank_one_trace": 9216, "raw_magnitude_scale": 8,
        "normalized_magnitude_in_allowed_order": list(map(str, a)),
        "squared_norm_for_every_feasible_count_vector": str(normalization),
        "norm_identity_verified_by_evaluating_original_count_target": True,
        "orthogonal_projector_diagonal_in_allowed_order": list(map(str, e7)),
        "off_diagonal_formula": "E7_uv=sigma_u*sigma_v*a_type(u)*a_type(v)/144",
        "signs_are_independent_per_coordinate_after_common_cubic_switch": True,
    },
    "projector": {
        "E11_diagonal_in_allowed_order": list(map(str, e11)),
        "E13_diagonal_in_allowed_order": list(map(str, e13)),
        "residual_definition": "L=Sprime+5I-C-12E7=16E11+18E13",
        "residual_positive_semidefinite": True,
        "residual_diagonal_in_allowed_order": list(map(str, d)),
        "weighted_cubic_diagonal_from_spectral_decomposition": list(map(str, c_diagonal)),
        "same_type_capacity": capacity,
        "same_sign_capacity_reason": "For k coordinates of one type and one lambda7 sign, L has diagonal d and off-diagonal at most d-4, so positivity on the all-ones vector gives k<=4/(4-d) when d<4.",
    },
    "cubic": {
        "reference_deletion_index": 0,
        "beta_ascending_in_allowed_order": [list(map(str, beta[i])) for i in allowed],
        "all_thirteen_beta_square_identities_verified": True,
        "reference_h_nonzero_mod_cubic_verified": True,
        "trace_weight_moments_degree_0_through_5": list(map(str, moments)),
        "weighted_trace_form": [list(map(str, row)) for row in weighted_form],
        "weighted_trace_form_definition": "U_ab=Tr_K((h0(theta)/mprime(theta))*(theta+5)*theta^(a+b))",
        "common_rational_coordinate_switch_valid_for_all_allowed_types": True,
        "same_coordinate_switch_sign_at_all_cubic_embeddings": True,
        "switch_reason": "The rank-one field coordinate normalized at a present type0 vertex has square beta_type^2; its ratio to beta_type is one rational sign, fixed by every embedding.",
        "rational_eigenvalue_sign_alignment_assumed": False,
    },
    "zero_pair": {
        "deletion_index": [267, 0], "weighted_cubic_entry": str(c2670),
        "type267_E7_E11_E13_diagonal": ["0", "0", "0"],
        "type267_entire_residual_row_zero": True,
        "type267_rational_projector_entire_row_zero": True,
        "forced_seidel_off_diagonal_if_type267_present": str(c2670),
        "type0_required_count_at_least": 10,
        "contradiction_to_off_diagonal_in_minus_one_plus_one": True,
        "type267_count_forced_zero": True,
    },
    "same_type_pair": {
        "deletion_index": [233, 233], "weighted_cubic_entry": str(c233233),
        "independent_lambda7_sign_classes": 2,
        "equal_lambda7_sign_known_spectral_entry": str(equal_sign_known_entry),
        "residual_diagonal": str(d[position[233]]),
        "cauchy_forced_seidel_entry_lower_bound": str(equal_sign_known_entry - d[position[233]]),
        "two_vertices_in_one_sign_class_impossible": True,
        "each_sign_class_capacity": 1, "total_type_capacity": 2,
        "forced_count_lower_bound_after_zero_pair": 4,
        "contradiction": True,
    },
    "excluded": True, "new_excluded_parent_source_id": [164],
    "limitation": "Only source164 is assessed. Its parent exclusion uses the inherited complete single-leaf coverage and the two exact count identities; independent numerical audit remains separate.",
    "input_sha256": INPUT,
    "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
}
usage = resource.getrusage(resource.RUSAGE_SELF)
result["process_cpu_seconds_including_import_before_output"] = usage.ru_utime + usage.ru_stime
OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
usage = resource.getrusage(resource.RUSAGE_SELF)
assert usage.ru_utime + usage.ru_stime < 2
print(json.dumps({"assessment_complete": True, "new_excluded_parent_source_id": [164],
                  "kernel_type_pair_count_evaluated": 2,
                  "process_cpu_seconds_including_import_and_output": usage.ru_utime + usage.ru_stime,
                  "output": OUTPUT.name}), flush=True)
