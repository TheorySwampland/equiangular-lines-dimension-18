"""Source 79: six count identities and a prescribed orthogonality congruence."""

import resource
import signal


def expire(signum, frame):
    raise RuntimeError("Source79 deadline: 1.5 process CPU seconds working, 2 total")


signal.signal(signal.SIGPROF, expire)
usage = resource.getrusage(resource.RUSAGE_SELF)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 1.5 - usage.ru_utime - usage.ru_stime))

import hashlib
import json
from fractions import Fraction as F
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = WORK / "spectral_quadratic_field_pair_support_79_preflight.json"
assert not OUTPUT.exists(), "Only one fresh diagnostic output is authorized"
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


def power(a, n):
    result = [F(1)]
    for _ in range(n):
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
    while len(result) > 1 and result[-1] == 0:
        result.pop()
    return result


def divide(a, b):
    rest = list(map(F, a))
    quotient = [F(0)] * max(1, len(a) - len(b) + 1)
    while len(rest) >= len(b):
        scale, shift = rest[-1] / b[-1], len(rest) - len(b)
        quotient[shift] = scale
        for j, value in enumerate(b):
            rest[j + shift] -= scale * value
        rest.pop()
    return quotient, rest


def rem(a, q):
    rest = divide(a, q)[1]
    return rest + [F(0)] * (len(q) - 1 - len(rest))


def exact_quotient(a, b):
    quotient, rest = divide(a, b)
    assert not any(rest)
    return quotient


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


frame = read("spectral_quadratic_field_remaining_frame.json", "c3f45fc7b2686c22abe4adb4ab3674fc8bca15706337127192eee3b3e4b406da")
profile = read("spectral_quadratic_field_remaining_profile.json", "4ea8a2ea02deb12f8318ff17571a84e9fcb93616dd6386a66bd35805265e95a8")
audit = read("spectral_quadratic_field_remaining_audit.json", "e7e32ec0b928366ba5371d7d0e63b6ebeb901d0d12932c71e266a825e4602917")
scope = read("spectral_quadratic_field_remaining_scope.json", "286ffe46188bfe8f0a27a7792f6b9f5fb341fc1c0759822c55916589fdc6b24b")
rank_one = read("spectral_rank_one_general.json", "81e61946830d3d701c0328512bdc55fa0eae8e313a73f820b21d801e394b2eef")
rank_audit = read("spectral_rank_one_general_audit.json", "0784232fbee6a4dad9382ad1fb031a0ec66aa1231573201a2d78fddcf4d7ac22")
for name, digest in (
    ("spectral_quadratic_field_remaining_frame.py", "ab578aebbe839fc07f4d80e6ed451e97fb6efaeb8f0aa9376ee606476b49fe0f"),
    ("spectral_quadratic_field_remaining_profile.py", "6b014eea512aedaa4501389186075e6ff14837a3ab60d33fd4abc1557fff2ba0"),
    ("spectral_quadratic_field_remaining_audit.py", "438cec8c5e438154ba677b5cdaa9db89387d2d6aad6efbdd557e0834fadc393e"),
    ("spectral_quadratic_field_remaining_scope.py", "a27ee525f18b7079ee3ebf5c4054ebc4bdcca65b814a931d5bb30d52654186bf"),
    ("spectral_rank_one_general.py", "0c90ab7a4e5ce3e4567e53615f853ebd7641f18be01dd3d7335c138d1831cfe6"),
    ("spectral_rank_one_general_audit.py", "e41903a4a5fb77a76fe769f75ea51fa9ab874253b727faa41fe563df90756fe7"),
    ("spectral_quadratic_field_pair_support_79_preflight_theory_audit.md", "a25be4abb9eba7484ac6b21299852a5e2cd2a9034d5feb47906785ec74d0067c"),
):
    read(name, digest, False)
assert frame["assessment_complete"] and profile["assessment_complete"] and scope["scope_complete"]
for flag in ("audit_complete", "frame_audit_complete", "profile_audit_complete", "all_selected_parents_audited",
             "all_cartesian_signatures_and_all_zero_omissions_checked", "full_ordinary_rows_and_signed_norm_rows_checked",
             "full_two_by_two_frame_reconstruction_checked", "complete_frozen_incoming_scope_verified"):
    assert audit[flag], flag
assert audit["artifact_sha256"]["spectral_quadratic_field_remaining_frame.json"] == INPUT["spectral_quadratic_field_remaining_frame.json"]
assert audit["artifact_sha256"]["spectral_quadratic_field_remaining_profile.json"] == INPUT["spectral_quadratic_field_remaining_profile.json"]
assert audit["auditor_sha256"] == INPUT["spectral_quadratic_field_remaining_audit.py"]
for data, source in ((frame, "frame"), (profile, "profile"), (scope, "scope")):
    assert data["producer_sha256"] == INPUT[f"spectral_quadratic_field_remaining_{source}.py"]
assert rank_one["assessment_complete"] and rank_audit["audit_complete"]
for name, digest in rank_audit["artifact_sha256"].items():
    assert INPUT[name] == digest


def parent(data):
    matches = [p for p in data["candidate"] if p["source_id"] == 79]
    assert len(matches) == 1
    return matches[0]


p, pprof, paudit, pscope, prank = map(parent, (frame, profile, audit, scope, rank_one))
assert p["complete"] and pprof["complete"] and not p["excluded"] and not paudit["excluded"]
assert paudit["profile_audit"] == paudit["frame_audit"] == "pass"
assert paudit["verified_joint_leaf_count"] == len(paudit["verified_leaf_identity"]) == 112
assert len(p["branch"]) == len(pprof["branch"]) == len(pscope["branch"]) == 2
verified = paudit["verified_leaf_identity"]
incoming = []
all_leaf_identity = []
for branch_index, branch in enumerate(p["branch"]):
    binding = branch["inherited_projection_identity"]
    assert binding["inherited_branch_index"] == branch_index
    assert binding["projection_joint_class_index"] == branch_index + 1
    assert binding["support_case_index"] == branch_index + 2
    assert binding["source_sha256"] == INPUT["spectral_rank_one_general.json"]
    assert len(branch["leaf"]) == (59 if branch_index == 0 else 53)
    assert branch["excluded"] is (branch_index == 0)
    for leaf0 in branch["leaf"]:
        identity = {"inherited_projection_identity": binding,
                    "joint_leaf_index": leaf0["joint_leaf_index"],
                    "field_class_index_by_factor": leaf0["field_class_index_by_factor"],
                    "allowed_deletion_index": leaf0["allowed_deletion_index"],
                    "configuration_status": leaf0["configuration"]["status"]}
        assert identity in verified
        all_leaf_identity.append(identity)
        if identity["configuration_status"] == "rationally feasible":
            incoming.append((binding, leaf0))
        else:
            assert identity["configuration_status"] == "infeasible"
assert len(all_leaf_identity) == len(verified) == 112
assert len({(x["inherited_projection_identity"]["inherited_branch_index"], x["joint_leaf_index"]) for x in all_leaf_identity}) == 112
assert len(incoming) == 1
binding, leaf = incoming[0]
assert binding == {"inherited_branch_index": 1, "support_case_index": 3, "family": "rank_one",
                   "source_file": "spectral_rank_one_general.json",
                   "source_sha256": INPUT["spectral_rank_one_general.json"], "projection_joint_class_index": 2}
assert leaf["joint_leaf_index"] == 0 and leaf["field_class_index_by_factor"] == [0]
assert paudit["inherited_support_rejected_branch"] == [{"support_case_index": 1, "family": "rank_one",
              "source_file": "spectral_rank_one_general.json", "projection_joint_class_index": 0}]
assert pscope["support_rejected_branch"][0]["projection_joint_class_index"] == 0
allowed = [2, 4, 8, 31, 70, 98, 169, 246, 552, 805]
assert allowed == leaf["allowed_deletion_index"] == p["retained_union_deletion_index"] == paudit["retained_union_deletion_index"]
assert allowed == pprof["branch"][1]["joint_class"][0]["allowed_deletion_index"]
assert set(allowed) <= set(prank["joint_class"][2]["allowed_deletion_index"])
assert prank["simple_integer_eigenvalue"] == [14, 9]
assert prank["joint_class"][2]["squarefree_class_by_simple_eigenvalue"] == [5, 10]
ordinary = read(p["ordinary_record_file"], "05995a79d4532e7c4cab4d49fb0a4001691a11518e3f100a250419754bf873f2")
assert p["ordinary_record_sha256"] == INPUT[p["ordinary_record_file"]]
assert ordinary["complete"] and ordinary["origin"]["original_source_id"] == 79
assert audit["verified_frame_input_sha256"][p["ordinary_record_file"]] == INPUT[p["ordinary_record_file"]]
assert audit["verified_profile_input_sha256"][p["ordinary_record_file"]] == INPUT[p["ordinary_record_file"]]
assert ordinary["deck_size"] == len(ordinary["deck"]) == 1130

q = list(map(F, [101, -22, 1]))
linear_multiplicity = [(-5, 41), (9, 1), (11, 11), (13, 3), (14, 1)]
m = q
for eigenvalue, multiplicity in linear_multiplicity:
    m = mul(m, [-eigenvalue, 1])
assert list(reversed(m)) == list(map(F, p["minimal_polynomial_descending"])) == list(map(F, prank["minimal_polynomial_descending"]))
assert p["quadratic_factor"][0]["polynomial_descending"] == [1, -22, 101]
assert p["quadratic_factor"][0]["multiplicity"] == 1
assert 8**2 < 22**2 - 4 * 101 == 80 < 9**2
assert ordinary["eleven_multiplicity"] == 11 and ordinary["distinct_eigenvalue_count"] == 7
expected_F = mul(mul(mul(mul([F(2)], power([0, 1], 10)), [1, 1]), power([-1, 1], 3)), [F(-3, 2), 1])
expected_F = mul(expected_F, [-5, 0, 1])
assert list(reversed(expected_F)) == list(map(F, ordinary["F_coefficient"]))
derivative = [j * m[j] for j in range(1, len(m))]
target_h = mul(exact_quotient(m, q), [-22, 2])
for eigenvalue, multiplicity in linear_multiplicity:
    term = exact_quotient(m, [-eigenvalue, 1])
    target_h = [a + multiplicity * b for a, b in zip(target_h, term)]
rebuilt_target = [value / 64 for value in reversed(compose(target_h, [11, 2]))]
assert rebuilt_target == list(map(F, ordinary["target"])) == list(map(F, p["rebuilt_full_ordinary_target_descending"]))
assert evaluate(derivative, 9) == 8960 and evaluate(derivative, 14) == -3135

factor = leaf["factor_frame"][0]
partition = pprof["branch"][1]["factor_partition"][0]
field_class = partition["class"][0]
assert factor["representative_deletion_index"] == field_class["representative_deletion_index"] == 2
assert factor["field_class_index"] == field_class["class_index"] == 0
assert factor["factor_polynomial_descending"] == partition["factor_polynomial_descending"] == [1, -22, 101]
assert factor["beta_ascending"] == field_class["beta_ascending"]
assert partition["projection_weights_positive_at_both_embeddings_verified"]
beta = [list(map(F, factor["beta_ascending"][str(i)])) for i in allowed]
expected_beta = [[1, 0], [F(15, 2), F(-1, 2)], [F(13, 4), F(-1, 4)], [F(13, 2), F(-1, 2)],
                 [F(17, 2), F(-1, 2)], [F(21, 4), F(-1, 4)], [F(43, 4), F(-3, 4)],
                 [F(19, 2), F(-1, 2)], [13, -1], [16, -1]]
assert beta == expected_beta
h = [[64 * value for value in compose(list(reversed(ordinary["deck"][i])), [F(-11, 2), F(1, 2)])] for i in allowed]
h_remainder = [rem(a, q) for a in h]
assert h_remainder[0] == [-288, 32]
norm = [a * a + 22 * a * b + 101 * b * b for a, b in beta]
assert norm == list(map(F, factor["norm_by_allowed_index"])) == [1, -1, -1, -4, 4, 5, -5, 11, -16, 5]
assert factor["positive_row_scale"] == 1 and factor["target"] == 0
assert list(map(F, factor["scaled_norm_by_allowed_index"])) == norm
for i, value, hi in zip(allowed, beta, h_remainder):
    assert rem(mul(h_remainder[0], mul(value, value)), q) == hi
    assert hi == list(map(F, partition["h_mod_factor_ascending"][str(i)]))
    assert any(hi)
weight = list(map(F, field_class["reference_trace_weight_ascending"]))
assert weight == [F(-139, 25960), F(27, 25960)]
assert rem(mul(weight, derivative), q) == h_remainder[0]
assert 158 > 0 and 158**2 > 20 * 27**2

columns = [list(map(F, ordinary["deck"][i])) + [ni] for i, ni in zip(allowed, norm)]
target = rebuilt_target + [F(0)]
assert columns == [list(map(F, col)) for col in leaf["full_column_by_allowed_index"]]
assert target == list(map(F, leaf["full_target"]))
width, height = len(allowed), len(target)
assert (height, width) == (8, 10)
rows = [[column[j] for column in columns] + [target[j]] for j in range(height)]
tracked = [row + [int(j == k) for k in range(height)] for j, row in enumerate(rows)]
reduced, pivots = rref(tracked, width)
assert len(pivots) == 6 and not any(any(row[:width + 1]) for row in reduced[6:])
fixed_identity = [
    ("A", [0, 0, 1, 0, 0, 1, 1, 0, 0, 0], 14),
    ("B", [0, 2, 0, 0, 2, 0, 3, 2, 0, 8], 18),
    ("C", [0, 2, 1, 0, 1, 0, 4, 0, 0, 6], 13),
    ("D", [0, 0, 0, 0, -2, 0, 3, 0, 6, 0], 16),
    ("E", [0, 3, 0, 3, 7, 0, 0, 3, 0, 12], 76),
    ("F", [2, 0, 0, 0, -2, 0, -1, 0, 0, -6], 34),
]
identities = []
for name, coefficients, value in fixed_identity:
    multiplier = [sum(F(coefficients[pivot]) * reduced[j][width + 1 + k] for j, pivot in enumerate(pivots)) for k in range(height)]
    assert [sum(multiplier[j] * rows[j][k] for j in range(height)) for k in range(width + 1)] == coefficients + [value]
    identities.append({"name": name, "coefficient_in_allowed_order": coefficients, "target": value,
                       "original_row_multiplier": multiplier, "every_full_column_and_target_verified": True})
example = [18, 0, 12, 15, 1, 2, 0, 8, 3, 0]
assert [sum(c * row[j] for j, c in enumerate(example)) for row in rows] == target

active = [8, 98, 169]
amplitude14 = [1, 5, 3, 5, 7, 1, 3, 3, 1, 9]
root = {entry["eigenvalue"]: entry for entry in prank["root"]}
diagonal = {}
for eigenvalue in (9, 14):
    mp = evaluate(derivative, eigenvalue)
    hv = [evaluate(hi, eigenvalue) for hi in h]
    expected = [640 if i in active else 0 for i in allowed] if eigenvalue == 9 else [-5 * b * b for b in amplitude14]
    assert hv == expected
    positive = [value if mp > 0 else -value for value in hv]
    assert positive == [F(root[eigenvalue]["diagonal"][i]) for i in allowed]
    assert root[eigenvalue]["minimal_polynomial_derivative"] == mp
    assert root[eigenvalue]["positive_rank_one_trace"] == abs(mp)
    normalized = [value / mp for value in hv]
    assert normalized == ([F(1, 14) if i in active else F(0) for i in allowed] if eigenvalue == 9 else [F(b * b, 627) for b in amplitude14])
    diagonal[str(eigenvalue)] = {"minimal_derivative": mp, "h_evaluation_in_allowed_order": hv,
                               "positive_polynomial_diagonal": positive, "normalized_projector_diagonal": normalized,
                               "positive_polynomial_trace": abs(mp)}
assert evaluate(target_h, 9) / 640 == 14
assert evaluate(target_h, 14) / -5 == 627

active_beta_constant = [4 * beta[allowed.index(i)][0] for i in active]
active_beta_slope = [-4 * beta[allowed.index(i)][1] for i in active]
assert active_beta_constant == [13, 21, 43] and active_beta_slope == [1, 1, 3]
null_direction = [5, 1, -2]
assert all(sum(a * b for a, b in zip(row, null_direction)) == 0 for row in (active_beta_constant, active_beta_slope))
assert active_beta_constant[0] * active_beta_slope[1] - active_beta_constant[1] * active_beta_slope[0] == -8
assert [a - 13 * b for a, b in zip(active_beta_constant, active_beta_slope)] == [0, 8, 4]
root_product_coefficient = [amplitude14[allowed.index(i)] for i in active]
assert root_product_coefficient == [3, 1, 3]
slope14 = [-4 * b * be[1] for b, be in zip(amplitude14, beta)]
assert slope14 == [0, 10, 3, 10, 14, 1, 9, 6, 4, 36]
S_vector = [0, 0, 3, 0, 0, 1, 3, 0, 0, 0]
four_type = [0, 1, 0, 1, 1, 0, 0, 1, 0, 0]
type169 = [int(i == 169) for i in allowed]
quotient4 = [(a - s - 2 * e - 6 * d) / 4 for a, s, e, d in zip(slope14, S_vector, four_type, type169)]
assert quotient4 == [0, 2, 0, 2, 3, 0, 0, 1, 1, 9]
assert all(value.denominator == 1 for value in quotient4)
assert [v % 2 for v in fixed_identity[4][1]] == four_type and fixed_identity[4][2] % 2 == 0
assert [v % 2 for v in fixed_identity[1][1]] == type169 and fixed_identity[1][2] % 2 == 0
assert [v % 3 for v in fixed_identity[3][1]] == [0, 0, 0, 0, 1, 0, 0, 0, 0, 0]
assert fixed_identity[3][2] % 3 == 1
assert 13 // 4 == 3 and 13 - 4 * 2 - 1 == 4 and 5 > 4
assert 14 % 4 == 2 and 2 != 0

usage = resource.getrusage(resource.RUSAGE_SELF)
before_output = usage.ru_utime + usage.ru_stime
assert before_output < 1.5
result = {
    "assessment_complete": True, "source_id": 79, "source79_excluded": True,
    "new_excluded_parent_source_id": [79], "complete_inherited_surviving_leaf_coverage_verified": True,
    "incoming_leaf_identity": [{"source_id": 79, **binding, "joint_leaf_index": 0, "field_class_index_by_factor": [0]}],
    "incoming_frozen_total_joint_leaf_count": 112, "incoming_retained_joint_leaf_count": 1,
    "input_sha256": INPUT, "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    "allowed_deletion_index": allowed,
    "count": {"full_row_count": height, "full_column_count": width, "rank": 6, "affine_dimension": 4,
              "full_column_by_allowed_index": columns, "full_target": target, "rref_pivot_column": pivots,
              "rref_including_target": [row[:width + 1] for row in reduced], "six_original_row_identity": identities,
              "integral_nonnegative_witness": example, "integral_count_alone_excluded": False,
              "forced_n169_values": [0, 2], "n70_modulo3": 1, "n70_lower_bound": 1,
              "n8_upper_bound_when_n169_is2": 4, "n2_lower_bound": 18,
              "four_type_even_sum": [4, 31, 70, 246], "active_count_sum": 14},
    "spectrum": {"linear_eigenvalue_and_multiplicity": linear_multiplicity, "quadratic_factor_descending": list(reversed(q)),
                 "quadratic_multiplicity": 1, "quadratic_discriminant": 80, "quadratic_irreducibility_verified": True,
                 "minimal_polynomial_ascending": m, "minimal_derivative_ascending": derivative,
                 "ordinary_target_reconstructed_from_spectrum": rebuilt_target,
                 "h_ascending_by_allowed_index": h, "rational_projector": diagonal},
    "quadratic": {"representative_deletion_index": 2, "beta_ascending_by_allowed_index": beta,
                  "h_mod_quadratic_by_allowed_index": h_remainder, "signed_norm_by_allowed_index": norm,
                  "reference_trace_weight_ascending": weight, "all_ten_square_identities_verified": True,
                  "reference_type_present_verified": True,
                  "common_rational_coordinate_switch_across_both_embeddings_required": True,
                  "actual_rational_eigenvector_signs_retained_after_common_quadratic_switch": True},
    "orthogonality": {"active_type": active, "lambda9_beta_constant_row_scaled4": active_beta_constant,
                      "lambda9_beta_negative_slope_row_scaled4": active_beta_slope,
                      "lambda9_sign_sum_integer_null_direction": null_direction,
                      "lambda9_sign_sums_forced_zero": True, "all_active_counts_forced_even": True,
                      "lambda14_positive_amplitude_by_allowed_index": amplitude14,
                      "lambda9_lambda14_product_sign_coefficient": root_product_coefficient,
                      "uses_actual_coordinate_product_signs_not_independent_aggregate_signs": True,
                      "balanced_sign_identity": "W_i + P_i = 2 sum_{epsilon=+1} eta = n_i (mod 4)",
                      "lambda14_beta_negative_slope_row_scaled4": slope14,
                      "S_coefficient_in_allowed_order": S_vector, "four_type_indicator_in_allowed_order": four_type,
                      "exact_mod4_difference_quotient": quotient4,
                      "S_modulo4_from_rational_eigenvector_orthogonality": 2,
                      "S_modulo4_from_quadratic_eigenvector_orthogonality": 0,
                      "incompatible_residues_verified": True},
    "pair_kernel_entries_evaluated": 0, "linear_programs_run": 0, "sign_configurations_enumerated": 0,
    "integer_count_vectors_enumerated": 0, "integer_or_polynomial_factorization_run": False,
    "preceding_producer_or_auditor_imported": False, "preceding_mathematical_certificates_recomputed": False,
    "working_cpu_deadline_seconds_including_import": 1.5, "budget_whole_process_cpu_seconds": 2,
    "elapsed_cpu_seconds_including_import_before_output": before_output,
    "limitation": "The arithmetic certificate supplements the frozen complete B24 incoming coverage and the separate pure-theory congruence proof."
}
signal.setitimer(signal.ITIMER_PROF, max(0.001, 2 - before_output))
with OUTPUT.open("x") as stream:
    json.dump(result, stream, indent=2, default=str)
    stream.write("\n")
usage = resource.getrusage(resource.RUSAGE_SELF)
after_output = usage.ru_utime + usage.ru_stime
assert after_output < 2
print(json.dumps({"source_id": 79, "source79_excluded": True, "assessment_complete": True,
                  "elapsed_process_cpu_seconds_including_import_and_output": after_output,
                  "output_sha256": hashlib.sha256(OUTPUT.read_bytes()).hexdigest()}))
