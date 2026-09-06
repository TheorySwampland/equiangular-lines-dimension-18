"""Independent source79 count and sign-congruence arithmetic audit.

Usage: python spectral_quadratic_field_pair_support_79_preflight_audit.py
       <released-producer-program-sha256> <released-producer-output-sha256>

Only one launch is authorized after explicit release. The CPU limits include
imports and output: 1.5 working seconds and two total seconds. No producer,
old auditor, LP solver, sign enumerator, or kernel evaluator is imported.
"""

import resource
import signal


def expire(signum, frame):
    raise RuntimeError("Source79 audit exceeded its sole CPU allocation")


signal.signal(signal.SIGPROF, expire)
startup = resource.getrusage(resource.RUSAGE_SELF)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 1.5 - startup.ru_utime - startup.ru_stime))

import hashlib
import json
import sys
from fractions import Fraction as Q
from math import comb, gcd, isqrt
from pathlib import Path


assert len(sys.argv) == 3, "Supply the two frozen producer hashes from the release"
for supplied_hash in sys.argv[1:]:
    assert len(supplied_hash) == 64 and all(c in "0123456789abcdef" for c in supplied_hash)
ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "spectral_quadratic_field_pair_support_79_preflight_audit.json"
assert not OUTPUT.exists(), "Only one fresh independent arithmetic audit is authorized"
EXPECTED = {
    "spectral_quadratic_field_pair_support_79_preflight.py": sys.argv[1],
    "spectral_quadratic_field_pair_support_79_preflight.json": sys.argv[2],
    "spectral_quadratic_field_remaining_frame.json":
        "c3f45fc7b2686c22abe4adb4ab3674fc8bca15706337127192eee3b3e4b406da",
    "spectral_quadratic_field_remaining_profile.json":
        "4ea8a2ea02deb12f8318ff17571a84e9fcb93616dd6386a66bd35805265e95a8",
    "spectral_quadratic_field_remaining_audit.json":
        "e7e32ec0b928366ba5371d7d0e63b6ebeb901d0d12932c71e266a825e4602917",
    "spectral_quadratic_field_remaining_scope.json":
        "286ffe46188bfe8f0a27a7792f6b9f5fb341fc1c0759822c55916589fdc6b24b",
    "spectral_rank_one_general.json":
        "81e61946830d3d701c0328512bdc55fa0eae8e313a73f820b21d801e394b2eef",
    "spectral_rank_one_general_audit.json":
        "0784232fbee6a4dad9382ad1fb031a0ec66aa1231573201a2d78fddcf4d7ac22",
    "spectral_quadratic_field_remaining_frame.py":
        "ab578aebbe839fc07f4d80e6ed451e97fb6efaeb8f0aa9376ee606476b49fe0f",
    "spectral_quadratic_field_remaining_profile.py":
        "6b014eea512aedaa4501389186075e6ff14837a3ab60d33fd4abc1557fff2ba0",
    "spectral_quadratic_field_remaining_audit.py":
        "438cec8c5e438154ba677b5cdaa9db89387d2d6aad6efbdd557e0834fadc393e",
    "spectral_quadratic_field_remaining_scope.py":
        "a27ee525f18b7079ee3ebf5c4054ebc4bdcca65b814a931d5bb30d52654186bf",
    "spectral_rank_one_general.py":
        "0c90ab7a4e5ce3e4567e53615f853ebd7641f18be01dd3d7335c138d1831cfe6",
    "spectral_rank_one_general_audit.py":
        "e41903a4a5fb77a76fe769f75ea51fa9ab874253b727faa41fe563df90756fe7",
    "spectral_quadratic_field_pair_support_79_preflight_theory_audit.md":
        "a25be4abb9eba7484ac6b21299852a5e2cd2a9034d5feb47906785ec74d0067c",
    "spectral_deletion_resume_record/"
        "1460f7661a67d551d64019ed1a0d1e6f870169a8348d9519442f9098e7c89c58.json":
        "05995a79d4532e7c4cab4d49fb0a4001691a11518e3f100a250419754bf873f2",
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
    matches = [item for item in data["candidate"] if item["source_id"] == 79]
    assert len(matches) == 1
    return matches[0]


def rational_matrix(matrix):
    return [list(map(Q, row)) for row in matrix]


def horner(descending, argument):
    result = Q(0)
    for value in descending:
        result = result * argument + Q(value)
    return result


def trim(polynomial):
    result = list(map(Q, polynomial))
    while len(result) > 1 and not result[-1]:
        result.pop()
    return result


def add(left, right):
    result = [Q(0)] * max(len(left), len(right))
    for polynomial in (left, right):
        for i, value in enumerate(polynomial):
            result[i] += value
    return trim(result)


def multiply(left, right):
    result = [Q(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return trim(result)


def scale(polynomial, factor):
    return [factor * value for value in polynomial]


def affine(polynomial, constant, slope):
    result = [Q(0)]
    for coefficient in reversed(polynomial):
        result = add(multiply(result, [constant, slope]), [coefficient])
    return result


def quotient(dividend, divisor):
    rest = trim(dividend)
    result = [Q(0)] * max(1, len(rest) - len(divisor) + 1)
    while any(rest) and len(rest) >= len(divisor):
        shift = len(rest) - len(divisor)
        factor = rest[-1] / divisor[-1]
        result[shift] += factor
        for i, value in enumerate(divisor):
            rest[shift + i] -= factor * value
        rest = trim(rest)
    assert not any(rest)
    return trim(result)


def derivative(polynomial):
    return [i * value for i, value in enumerate(polynomial) if i]


def quadratic_product(left, right):
    a, b = left
    c, d = right
    return [a * c - 101 * b * d, a * d + b * c + 22 * b * d]


def quadratic_horner(descending, argument):
    result = [Q(0), Q(0)]
    for value in descending:
        result = quadratic_product(result, argument)
        result[0] += Q(value)
    return result


def quadratic_norm(value):
    a, b = value
    return a * a + 22 * a * b + 101 * b * b


def quadratic_inverse(value):
    a, b = value
    norm = quadratic_norm(value)
    assert norm
    inverse = [(a + 22 * b) / norm, -b / norm]
    assert quadratic_product(value, inverse) == [1, 0]
    return inverse


def bareiss_determinant(matrix):
    """Fraction-free elimination on one fixed six-by-six integer minor."""
    rows = [list(map(int, row)) for row in matrix]
    size = len(rows)
    assert size == 6 and all(len(row) == size for row in rows)
    previous, orientation = 1, 1
    for k in range(size - 1):
        found = next((i for i in range(k, size) if rows[i][k]), None)
        if found is None:
            return 0
        if found != k:
            rows[k], rows[found] = rows[found], rows[k]
            orientation = -orientation
        pivot = rows[k][k]
        for i in range(k + 1, size):
            for j in range(k + 1, size):
                numerator = rows[i][j] * pivot - rows[i][k] * rows[k][j]
                assert numerator % previous == 0
                rows[i][j] = numerator // previous
            rows[i][k] = 0
        previous = pivot
    return orientation * rows[-1][-1]


producer = DATA["spectral_quadratic_field_pair_support_79_preflight.json"]
frame = DATA["spectral_quadratic_field_remaining_frame.json"]
profile = DATA["spectral_quadratic_field_remaining_profile.json"]
old_audit = DATA["spectral_quadratic_field_remaining_audit.json"]
scope = DATA["spectral_quadratic_field_remaining_scope.json"]
r1 = DATA["spectral_rank_one_general.json"]
r1_audit = DATA["spectral_rank_one_general_audit.json"]
expected_input_names = set(EXPECTED) - {"spectral_quadratic_field_pair_support_79_preflight.py",
                                      "spectral_quadratic_field_pair_support_79_preflight.json"}
assert len(expected_input_names) == 14 and set(producer["input_sha256"]) == expected_input_names
assert all(HASH[name] == value for name, value in producer["input_sha256"].items())
assert producer["producer_sha256"] == sys.argv[1]
assert frame["assessment_complete"] and profile["assessment_complete"] and scope["scope_complete"]
for name, record in (("frame", frame), ("profile", profile), ("scope", scope)):
    assert record["producer_sha256"] == HASH[f"spectral_quadratic_field_remaining_{name}.py"]
for key in ("audit_complete", "frame_audit_complete", "profile_audit_complete",
            "all_selected_parents_audited", "all_cartesian_signatures_and_all_zero_omissions_checked",
            "full_ordinary_rows_and_signed_norm_rows_checked", "full_two_by_two_frame_reconstruction_checked",
            "complete_frozen_incoming_scope_verified"):
    assert old_audit[key]
assert old_audit["auditor_sha256"] == HASH["spectral_quadratic_field_remaining_audit.py"]
assert all(HASH[name] == value for name, value in old_audit["artifact_sha256"].items())
assert r1["assessment_complete"] and r1_audit["audit_complete"]
assert all(HASH[name] == value for name, value in r1_audit["artifact_sha256"].items())
parent, checked, profiled, scoped = map(selected, (frame, old_audit, profile, scope))
assert parent["complete"] and profiled["complete"]
assert not parent["excluded"] and not checked["excluded"]
assert checked["profile_audit"] == checked["frame_audit"] == "pass"
assert checked["verified_joint_leaf_count"] == checked["joint_leaf_count_before_lp"] == 112
assert len(parent["branch"]) == len(profiled["branch"]) == len(scoped["branch"]) == 2
saved_identity = {}
for identity in checked["verified_leaf_identity"]:
    key = (identity["inherited_projection_identity"]["inherited_branch_index"], identity["joint_leaf_index"])
    assert key not in saved_identity
    saved_identity[key] = identity
rebuilt_identity = {}
retained = []
for branch_index, branch in enumerate(parent["branch"]):
    assert len(branch["leaf"]) == (59, 53)[branch_index]
    branch_binding = branch["inherited_projection_identity"]
    assert branch_binding["inherited_branch_index"] == branch_index
    assert branch_binding["support_case_index"] == branch_index + 2
    assert branch_binding["projection_joint_class_index"] == branch_index + 1
    assert branch_binding["source_file"] == "spectral_rank_one_general.json"
    assert branch_binding["source_sha256"] == HASH[branch_binding["source_file"]]
    assert branch["excluded"] == (branch_index == 0)
    for leaf in branch["leaf"]:
        identity = {"inherited_projection_identity": branch_binding,
                    "joint_leaf_index": leaf["joint_leaf_index"],
                    "field_class_index_by_factor": leaf["field_class_index_by_factor"],
                    "allowed_deletion_index": leaf["allowed_deletion_index"],
                    "configuration_status": leaf["configuration"]["status"]}
        key = (branch_index, leaf["joint_leaf_index"])
        assert key not in rebuilt_identity
        rebuilt_identity[key] = identity
        if identity["configuration_status"] == "rationally feasible":
            retained.append((branch_binding, leaf))
        else:
            assert identity["configuration_status"] == "infeasible"
assert len(rebuilt_identity) == 112 and rebuilt_identity == saved_identity
assert len(retained) == 1
binding, leaf = retained[0]
assert binding == {"inherited_branch_index": 1, "support_case_index": 3, "family": "rank_one",
                   "source_file": "spectral_rank_one_general.json",
                   "source_sha256": HASH["spectral_rank_one_general.json"], "projection_joint_class_index": 2}
assert leaf["joint_leaf_index"] == 0 and leaf["field_class_index_by_factor"] == [0]
rejected = {"support_case_index": 1, "family": "rank_one",
            "source_file": "spectral_rank_one_general.json", "projection_joint_class_index": 0}
assert checked["inherited_support_rejected_branch"] == [rejected]
assert scoped["support_rejected_branch"] == [dict(rejected, source_sha256=HASH["spectral_rank_one_general.json"])]
allowed = [2, 4, 8, 31, 70, 98, 169, 246, 552, 805]
position = {value: i for i, value in enumerate(allowed)}
assert leaf["allowed_deletion_index"] == parent["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == allowed
assert profiled["branch"][1]["joint_class"][0]["allowed_deletion_index"] == allowed
assert producer["allowed_deletion_index"] == allowed
incoming = [{"source_id": 79, **binding, "joint_leaf_index": 0, "field_class_index_by_factor": [0]}]
assert producer["incoming_leaf_identity"] == incoming
assert producer["incoming_frozen_total_joint_leaf_count"] == 112
assert producer["incoming_retained_joint_leaf_count"] == 1
assert producer["complete_inherited_surviving_leaf_coverage_verified"]
ordinary_name = parent["ordinary_record_file"]
ordinary = DATA[ordinary_name]
assert parent["ordinary_record_sha256"] == HASH[ordinary_name]
assert old_audit["verified_frame_input_sha256"][ordinary_name] == HASH[ordinary_name]
assert old_audit["verified_profile_input_sha256"][ordinary_name] == HASH[ordinary_name]
assert ordinary["complete"] and ordinary["origin"]["original_source_id"] == 79
assert ordinary["deck_size"] == len(ordinary["deck"]) == 1130
rank_parent, rank_checked = selected(r1), selected(r1_audit)
assert rank_parent["record_file"] == rank_checked["record_file"] == ordinary_name
assert rank_parent["record_sha256"] == rank_checked["record_sha256"] == HASH[ordinary_name]
assert rank_parent["simple_integer_eigenvalue"] == rank_checked["simple_integer_eigenvalue"] == [14, 9]
assert rank_parent["joint_class"][2]["squarefree_class_by_simple_eigenvalue"] == [5, 10]
assert set(allowed) <= set(rank_parent["joint_class"][2]["allowed_deletion_index"])

q = list(map(Q, [101, -22, 1]))
linear_multiplicity = [(-5, 41), (9, 1), (11, 11), (13, 3), (14, 1)]
m = q
for eigenvalue, multiplicity in linear_multiplicity:
    m = multiply(m, [-eigenvalue, 1])
assert list(reversed(m)) == list(map(Q, parent["minimal_polynomial_descending"]))
assert list(reversed(m)) == list(map(Q, rank_parent["minimal_polynomial_descending"]))
assert len(parent["quadratic_factor"]) == 1
q_metadata = parent["quadratic_factor"][0]
assert q_metadata["polynomial_descending"] == [1, -22, 101]
assert q_metadata["simple"] and q_metadata["multiplicity"] == 1
assert 8 ** 2 < 22 ** 2 - 4 * 101 == 80 < 9 ** 2
assert ordinary["eleven_multiplicity"] == 11 and ordinary["distinct_eigenvalue_count"] == 7
assert list(reversed(scale(affine(m, 11, 2), Q(1, 128)))) == list(map(Q, ordinary["squarefree"]))
normalized_f = [Q(2)]
for polynomial, multiplicity in (([0, 1], 10), ([1, 1], 1), ([-1, 1], 3), ([Q(-3, 2), 1], 1), ([-5, 0, 1], 1)):
    for _ in range(multiplicity):
        normalized_f = multiply(normalized_f, polynomial)
assert list(reversed(normalized_f)) == list(map(Q, ordinary["F_coefficient"]))
target_x = multiply(derivative(q), quotient(m, q))
for eigenvalue, multiplicity in linear_multiplicity:
    target_x = add(target_x, scale(quotient(m, [-eigenvalue, 1]), multiplicity))
ordinary_target = list(reversed(scale(affine(target_x, 11, 2), Q(1, 64))))
assert ordinary_target == list(map(Q, ordinary["target"]))
assert ordinary_target == list(map(Q, parent["rebuilt_full_ordinary_target_descending"]))
m_prime = derivative(m)
assert horner(reversed(m_prime), 9) == 8960 and horner(reversed(m_prime), 14) == -3135
saved_spectrum = producer["spectrum"]
assert [list(item) for item in linear_multiplicity] == saved_spectrum["linear_eigenvalue_and_multiplicity"]
assert list(map(Q, saved_spectrum["minimal_polynomial_ascending"])) == m
assert list(map(Q, saved_spectrum["minimal_derivative_ascending"])) == m_prime
assert list(map(Q, saved_spectrum["quadratic_factor_descending"])) == list(reversed(q))
assert saved_spectrum["quadratic_multiplicity"] == 1 and saved_spectrum["quadratic_discriminant"] == 80
assert saved_spectrum["quadratic_irreducibility_verified"]
assert list(map(Q, saved_spectrum["ordinary_target_reconstructed_from_spectrum"])) == ordinary_target

# h_i(theta) is evaluated directly in K by Horner's rule on raw Q_i.
assert len(leaf["factor_frame"]) == 1
factor = leaf["factor_frame"][0]
partition = profiled["branch"][1]["factor_partition"][0]
field_class = partition["class"][0]
assert factor["representative_deletion_index"] == field_class["representative_deletion_index"] == 2
assert factor["field_class_index"] == field_class["class_index"] == 0
assert factor["factor_polynomial_descending"] == partition["factor_polynomial_descending"] == [1, -22, 101]
assert factor["beta_ascending"] == field_class["beta_ascending"]
assert partition["projection_weights_positive_at_both_embeddings_verified"]
beta = [list(map(Q, factor["beta_ascending"][str(i)])) for i in allowed]
h_pair = [scale(quadratic_horner(ordinary["deck"][i], [Q(-11, 2), Q(1, 2)]), 64) for i in allowed]
assert h_pair[0] == [-288, 32] and all(any(value) for value in h_pair)
assert all(any(value) for value in beta)
for i, value, h_value in zip(allowed, beta, h_pair):
    assert quadratic_product(h_pair[0], quadratic_product(value, value)) == h_value
    assert h_value == list(map(Q, partition["h_mod_factor_ascending"][str(i)]))
norm = [quadratic_norm(value) for value in beta]
assert norm == [1, -1, -1, -4, 4, 5, -5, 11, -16, 5]
assert norm == list(map(Q, factor["norm_by_allowed_index"])) == list(map(Q, factor["scaled_norm_by_allowed_index"]))
assert factor["positive_row_scale"] == 1 and factor["target"] == 0
m_prime_pair = quadratic_horner(reversed(m_prime), [Q(0), Q(1)])
weight = quadratic_product(h_pair[0], quadratic_inverse(m_prime_pair))
assert weight == [Q(-139, 25960), Q(27, 25960)]
assert weight == list(map(Q, field_class["reference_trace_weight_ascending"]))
assert quadratic_product(weight, m_prime_pair) == h_pair[0]
center = weight[0] + 11 * weight[1]
assert center > 0 and center * center > 20 * weight[1] * weight[1]
saved_quadratic = producer["quadratic"]
assert rational_matrix(saved_quadratic["beta_ascending_by_allowed_index"]) == beta
assert rational_matrix(saved_quadratic["h_mod_quadratic_by_allowed_index"]) == h_pair
assert list(map(Q, saved_quadratic["signed_norm_by_allowed_index"])) == norm
assert list(map(Q, saved_quadratic["reference_trace_weight_ascending"])) == weight
assert saved_quadratic["representative_deletion_index"] == 2
for key in ("all_ten_square_identities_verified", "reference_type_present_verified",
            "common_rational_coordinate_switch_across_both_embeddings_required",
            "actual_rational_eigenvector_signs_retained_after_common_quadratic_switch"):
    assert saved_quadratic[key]

# Verify supplied h coefficients separately by the binomial coefficient formula.
h_coefficient = []
for i in allowed:
    ascending = list(map(Q, reversed(ordinary["deck"][i])))
    h_coefficient.append([sum(ascending[j] * Q(64, 2 ** j) * comb(j, k) * (-11) ** (j - k)
                              for j in range(k, 7)) for k in range(7)])
assert rational_matrix(saved_spectrum["h_ascending_by_allowed_index"]) == h_coefficient

columns = [list(map(Q, ordinary["deck"][i])) + [value] for i, value in zip(allowed, norm)]
target = ordinary_target + [Q(0)]
assert columns == rational_matrix(leaf["full_column_by_allowed_index"])
assert target == list(map(Q, leaf["full_target"]))
assert all(value.denominator == 1 for column in columns for value in column)
assert all(value.denominator == 1 for value in target)
columns = [list(map(int, column)) for column in columns]
target = list(map(int, target))
rows = [list(row) for row in zip(*columns)]
assert len(rows) == 8 and all(len(row) == 10 for row in rows)
assert rows[1] == rows[0] and rows[2] == [-9 * value for value in rows[0]]
assert target[1] == target[0] and target[2] == -9 * target[0]
minor_row = [0, 3, 4, 5, 6, 7]
minor_type = [2, 31, 98, 169, 246, 552]
fixed_minor = [[rows[r][position[i]] for i in minor_type] for r in minor_row]
minor_determinant = bareiss_determinant(fixed_minor)
assert minor_determinant != 0
saved_count = producer["count"]
assert rational_matrix(saved_count["full_column_by_allowed_index"]) == columns
assert list(map(Q, saved_count["full_target"])) == target
assert saved_count["full_row_count"] == 8 and saved_count["full_column_count"] == 10
assert saved_count["rank"] == 6 and saved_count["affine_dimension"] == 4

# Certify the supplied RREF by span identities, without performing RREF.
supplied_rref = rational_matrix(saved_count["rref_including_target"])
pivots = saved_count["rref_pivot_column"]
assert len(supplied_rref) == 8 and all(len(row) == 11 for row in supplied_rref)
assert len(pivots) == 6 and pivots == sorted(set(pivots)) and all(0 <= p < 10 for p in pivots)
assert all(not any(row) for row in supplied_rref[6:])
for j, pivot in enumerate(pivots):
    assert supplied_rref[j][pivot] == 1 and not any(supplied_rref[j][:pivot])
    assert all(supplied_rref[i][pivot] == int(i == j) for i in range(6))
for row, right in zip(rows, target):
    assert [sum(row[pivot] * supplied_rref[j][k] for j, pivot in enumerate(pivots)) for k in range(11)] == row + [right]
specification = [
    ("A", [0, 0, 1, 0, 0, 1, 1, 0, 0, 0], 14),
    ("B", [0, 2, 0, 0, 2, 0, 3, 2, 0, 8], 18),
    ("C", [0, 2, 1, 0, 1, 0, 4, 0, 0, 6], 13),
    ("D", [0, 0, 0, 0, -2, 0, 3, 0, 6, 0], 16),
    ("E", [0, 3, 0, 3, 7, 0, 0, 3, 0, 12], 76),
    ("F", [2, 0, 0, 0, -2, 0, -1, 0, 0, -6], 34),
]
assert len(saved_count["six_original_row_identity"]) == 6
verified_count_identity = []
for saved, (name, coefficient, right) in zip(saved_count["six_original_row_identity"], specification):
    multiplier = list(map(Q, saved["original_row_multiplier"]))
    assert saved["name"] == name and len(multiplier) == 8
    evaluated = [sum(a * b for a, b in zip(multiplier, column)) for column in columns]
    value = sum(a * b for a, b in zip(multiplier, target))
    assert evaluated == saved["coefficient_in_allowed_order"] == coefficient
    assert value == saved["target"] == right and saved["every_full_column_and_target_verified"]
    verified_count_identity.append({"name": name, "original_row_multiplier": list(map(str, multiplier)),
                                    "coefficient_in_allowed_order": coefficient, "target": right,
                                    "all_ten_full_columns_and_target_verified": True})
example = saved_count["integral_nonnegative_witness"]
assert example == [18, 0, 12, 15, 1, 2, 0, 8, 3, 0]
assert all(type(value) is int and value >= 0 for value in example)
assert [sum(a * b for a, b in zip(row, example)) for row in rows] == target
assert not saved_count["integral_count_alone_excluded"]

# Direct raw-Q Horner evaluation determines both simple rational projectors.
rational_root = {item["eigenvalue"]: item for item in rank_parent["root"]}
amplitude = {}
normalization = {}
root_certificate = {}
for eigenvalue, square_class in ((9, 10), (14, 5)):
    m_value = horner(reversed(m_prime), eigenvalue)
    orientation = 1 if m_value > 0 else -1
    argument = Q(eigenvalue - 11, 2)
    h_value = [64 * horner(ordinary["deck"][i], argument) for i in allowed]
    positive = [orientation * value for value in h_value]
    assert positive == [rational_root[eigenvalue]["diagonal"][i] for i in allowed]
    assert rational_root[eigenvalue]["minimal_polynomial_derivative"] == m_value
    assert rational_root[eigenvalue]["positive_rank_one_trace"] == abs(m_value)
    square = [value / square_class for value in positive]
    assert all(value.denominator == 1 and value >= 0 for value in square)
    raw_magnitude = [isqrt(int(value)) for value in square]
    assert all(value * value == squared for value, squared in zip(raw_magnitude, square))
    common = 0
    for value in raw_magnitude:
        common = gcd(common, value)
    assert common > 0
    amplitude[eigenvalue] = [value // common for value in raw_magnitude]
    unit_scale = square_class * common * common
    normalization[eigenvalue] = abs(m_value) / unit_scale
    norm_multiplier = [Q(orientation * 64, unit_scale) * argument ** (6 - j) for j in range(7)] + [Q(0)]
    assert [sum(a * b for a, b in zip(norm_multiplier, column)) for column in columns] == [a * a for a in amplitude[eigenvalue]]
    assert sum(a * b for a, b in zip(norm_multiplier, target)) == normalization[eigenvalue]
    diagonal = [value / m_value for value in h_value]
    assert diagonal == [Q(value * value) / normalization[eigenvalue] for value in amplitude[eigenvalue]]
    supplied = saved_spectrum["rational_projector"][str(eigenvalue)]
    assert Q(supplied["minimal_derivative"]) == m_value
    assert list(map(Q, supplied["h_evaluation_in_allowed_order"])) == h_value
    assert list(map(Q, supplied["positive_polynomial_diagonal"])) == positive
    assert list(map(Q, supplied["normalized_projector_diagonal"])) == diagonal
    assert Q(supplied["positive_polynomial_trace"]) == abs(m_value)
    root_certificate[str(eigenvalue)] = {
        "minimal_derivative": str(m_value), "raw_h_evaluation_by_allowed_index": list(map(str, h_value)),
        "positive_rank_one_diagonal_by_allowed_index": list(map(str, positive)),
        "selected_squarefree_class": square_class, "raw_magnitude_common_divisor": common,
        "normalized_amplitude_by_allowed_index": amplitude[eigenvalue],
        "squared_norm_for_every_feasible_count_vector": str(normalization[eigenvalue]),
        "squared_norm_original_row_multiplier": list(map(str, norm_multiplier)),
        "squared_norm_full_column_and_target_identity_verified": True,
        "projector_diagonal_by_allowed_index": list(map(str, diagonal)),
    }
active = [i for i, value in zip(allowed, amplitude[9]) if value]
assert active == [8, 98, 169]
assert amplitude[9] == specification[0][1] and normalization[9] == 14
assert amplitude[14] == [1, 5, 3, 5, 7, 1, 3, 3, 1, 9] and normalization[14] == 627

# The remaining checks are exact coefficient identities, not sign enumeration.
type169 = [int(i == 169) for i in allowed]
type70 = [int(i == 70) for i in allowed]
four_type = [int(i in (4, 31, 70, 246)) for i in allowed]
assert [value % 2 for value in specification[1][1]] == type169 and specification[1][2] % 2 == 0
assert [value % 3 for value in specification[3][1]] == type70 and specification[3][2] % 3 == 1
assert [value % 2 for value in specification[4][1]] == four_type and specification[4][2] % 2 == 0
assert specification[2][1][position[169]] == 4 and all(value >= 0 for value in specification[2][1])
n169_upper = specification[2][2] // 4
assert n169_upper == 3 and 2 * (n169_upper // 2) == 2
n70_lower = 1
n8_upper_at_two = specification[2][2] - 4 * 2 - n70_lower
n2_lower = Q(specification[5][2] + 2 * n70_lower, 2)
assert n8_upper_at_two == 4 and n2_lower == 18
active_constant = [4 * beta[position[i]][0] for i in active]
active_negative_slope = [-4 * beta[position[i]][1] for i in active]
assert active_constant == [13, 21, 43] and active_negative_slope == [1, 1, 3]
minor9 = active_constant[0] * active_negative_slope[1] - active_constant[1] * active_negative_slope[0]
assert minor9 == -8
direction = [5, 1, -2]
assert all(sum(a * b for a, b in zip(row, direction)) == 0 for row in (active_constant, active_negative_slope))
assert [a - 13 * b for a, b in zip(active_constant, active_negative_slope)] == [0, 8, 4]
assert direction[1] == 1 and abs(direction[2]) == 2 and abs(direction[0]) > n8_upper_at_two
product_coefficient = [amplitude[14][position[i]] for i in active]
assert product_coefficient == [3, 1, 3]
S_vector = [amplitude[9][j] * amplitude[14][j] for j in range(10)]
assert S_vector == [0, 0, 3, 0, 0, 1, 3, 0, 0, 0]
assert [s - a for s, a in zip(S_vector, specification[0][1])] == [2 * int(i in (8, 169)) for i in allowed]
residue_from_products = specification[0][2] % 4
assert residue_from_products == 2
slope14 = [-4 * value * be[1] for value, be in zip(amplitude[14], beta)]
constant14 = [4 * value * be[0] for value, be in zip(amplitude[14], beta)]
assert slope14 == [0, 10, 3, 10, 14, 1, 9, 6, 4, 36]
difference = [a - s - 2 * e - 6 * d for a, s, e, d in zip(slope14, S_vector, four_type, type169)]
assert all(value.denominator == 1 and value % 4 == 0 for value in difference)
mod4_quotient = [value / 4 for value in difference]
assert mod4_quotient == [0, 2, 0, 2, 3, 0, 0, 1, 1, 9]
residue_from_quadratic = 0
assert residue_from_products != residue_from_quadratic

saved_orthogonal = producer["orthogonality"]
for key, value in (("active_type", active), ("lambda9_beta_constant_row_scaled4", active_constant),
                   ("lambda9_beta_negative_slope_row_scaled4", active_negative_slope),
                   ("lambda9_sign_sum_integer_null_direction", direction),
                   ("lambda14_positive_amplitude_by_allowed_index", amplitude[14]),
                   ("lambda9_lambda14_product_sign_coefficient", product_coefficient),
                   ("lambda14_beta_negative_slope_row_scaled4", slope14),
                   ("S_coefficient_in_allowed_order", S_vector),
                   ("four_type_indicator_in_allowed_order", four_type),
                   ("exact_mod4_difference_quotient", mod4_quotient)):
    assert list(map(Q, saved_orthogonal[key])) == value
for key in ("lambda9_sign_sums_forced_zero", "all_active_counts_forced_even",
            "uses_actual_coordinate_product_signs_not_independent_aggregate_signs", "incompatible_residues_verified"):
    assert saved_orthogonal[key]
assert saved_orthogonal["S_modulo4_from_rational_eigenvector_orthogonality"] == residue_from_products
assert saved_orthogonal["S_modulo4_from_quadratic_eigenvector_orthogonality"] == residue_from_quadratic
assert saved_count["forced_n169_values"] == [0, 2]
assert saved_count["n70_modulo3"] == saved_count["n70_lower_bound"] == 1
assert saved_count["n8_upper_bound_when_n169_is2"] == n8_upper_at_two
assert saved_count["n2_lower_bound"] == n2_lower
assert saved_count["four_type_even_sum"] == [4, 31, 70, 246] and saved_count["active_count_sum"] == 14
assert producer["assessment_complete"] and producer["source_id"] == 79
assert producer["source79_excluded"] and producer["new_excluded_parent_source_id"] == [79]
assert producer["pair_kernel_entries_evaluated"] == producer["linear_programs_run"] == 0
assert producer["sign_configurations_enumerated"] == producer["integer_count_vectors_enumerated"] == 0

result = {
    "audit_complete": True, "independent_standard_library_verifier": True,
    "source_id": 79, "source79_excluded": True, "new_excluded_parent_source_id": [79],
    "incoming_leaf_identity": incoming, "incoming_frozen_total_joint_leaf_count": 112,
    "incoming_retained_joint_leaf_count": 1, "preceding_rejected_support_branch_bound": rejected,
    "complete_inherited_surviving_leaf_coverage_verified": True,
    "all_fourteen_producer_input_sha256_verified": True,
    "producer_program_and_output_sha256_verified": True,
    "released_producer_program_sha256": sys.argv[1], "released_producer_output_sha256": sys.argv[2],
    "allowed_deletion_index": allowed,
    "numerical_audit_launch_count": 1, "single_process_single_core": True,
    "working_cpu_deadline_seconds_including_import": 1.5, "budget_whole_process_cpu_seconds": 2,
    "producer_or_old_auditor_imported": False, "producer_replayed": False,
    "rref_performed": False, "linear_programs_run": 0, "sign_configurations_enumerated": 0,
    "integer_count_vectors_enumerated": 0, "pair_kernel_entries_evaluated": 0,
    "integer_or_polynomial_factorization_run": False,
    "count": {
        "full_row_count": 8, "full_column_count": 10,
        "full_column_by_allowed_index": columns, "full_target": target,
        "ordinary_target_rebuilt_from_spectral_multiplicity": True,
        "signed_norm_row_rebuilt_by_quadratic_conjugation": True,
        "rank": 6, "affine_dimension": 4,
        "rank_lower_bound_method": "Fraction-free Bareiss determinant of one fixed six-by-six minor",
        "rank_minor_row_index": minor_row, "rank_minor_deletion_index": minor_type,
        "rank_minor_matrix": fixed_minor, "rank_minor_determinant": minor_determinant,
        "rank_upper_bound_from_two_universal_row_dependencies": True,
        "supplied_rref_verified_by_original_row_span_identities_without_rref": True,
        "six_verified_original_row_identity": verified_count_identity,
        "integral_nonnegative_witness": example, "witness_all_eight_rows_verified": True,
        "integral_count_alone_excluded": False,
        "forced_n169_values": [0, 2], "n70_modulo3": 1, "n70_lower_bound": 1,
        "n8_upper_bound_when_n169_is2": n8_upper_at_two, "n2_lower_bound": int(n2_lower),
        "four_type_even_sum": [4, 31, 70, 246], "active_count_sum": 14,
    },
    "spectrum": {
        "linear_eigenvalue_and_multiplicity": linear_multiplicity,
        "quadratic_factor_descending": [1, -22, 101], "quadratic_multiplicity": 1,
        "quadratic_discriminant": 80, "quadratic_irreducibility_verified": True,
        "minimal_polynomial_ascending": list(map(str, m)),
        "ordinary_F_and_squarefree_identities_verified": True,
        "h_coefficient_formula": "h_k=sum_{j=k}^6 Q_j*64*binomial(j,k)*(-11)^(j-k)/2^j",
        "all_producer_h_coefficients_verified_by_binomial_formula": True,
        "rational_projector": root_certificate,
    },
    "quadratic": {
        "arithmetic_method": "Direct pairs (a,b) for a+b*theta, using theta^2=22*theta-101",
        "raw_h_evaluation_method": "64 times Horner evaluation of raw Q at (-11/2,1/2)",
        "representative_deletion_index": 2,
        "beta_ascending_by_allowed_index": [list(map(str, value)) for value in beta],
        "h_mod_quadratic_by_allowed_index": [list(map(str, value)) for value in h_pair],
        "signed_norm_by_allowed_index": list(map(str, norm)),
        "minimal_derivative_mod_quadratic": list(map(str, m_prime_pair)),
        "reference_trace_weight_ascending": list(map(str, weight)),
        "reference_trace_weight_positive_at_both_embeddings": True,
        "all_ten_square_identities_verified": True,
        "common_rational_coordinate_switch_across_both_embeddings_valid": True,
        "common_switch_reason": "At a present type2 reference, the K-coordinate ratio divided by beta_type squares to 1. It is a rational sign fixed by both embeddings; the actual rational eigenvector signs after this switch are retained.",
    },
    "orthogonality": {
        "active_type": active,
        "lambda9_beta_constant_row_scaled4": list(map(str, active_constant)),
        "lambda9_beta_negative_slope_row_scaled4": list(map(str, active_negative_slope)),
        "lambda9_fixed_rank_minor_determinant": str(minor9),
        "lambda9_sign_sum_integer_null_direction": direction,
        "lambda9_sign_sums_forced_zero_by_count_bounds": True,
        "all_active_counts_forced_even": True,
        "lambda14_positive_amplitude_by_allowed_index": amplitude[14],
        "lambda9_lambda14_product_sign_coefficient": product_coefficient,
        "balanced_sign_identity": "W_i+P_i=2*sum_{epsilon=+1} eta congruent to n_i modulo4, because the positive epsilon class has n_i/2 coordinates",
        "uses_actual_coordinate_product_signs_not_independent_aggregate_signs": True,
        "lambda14_beta_constant_row_scaled4": list(map(str, constant14)),
        "lambda14_beta_negative_slope_row_scaled4": list(map(str, slope14)),
        "S_coefficient_in_allowed_order": S_vector, "four_type_indicator_in_allowed_order": four_type,
        "exact_mod4_difference_quotient": list(map(str, mod4_quotient)),
        "S_modulo4_from_rational_eigenvector_orthogonality": residue_from_products,
        "S_modulo4_from_quadratic_eigenvector_orthogonality": residue_from_quadratic,
        "incompatible_residues_verified": True,
    },
    "all_producer_count_spectrum_square_normalization_and_congruence_claims_verified": True,
    "independent_pure_theory_audit_bound": True,
    "verified_input_sha256": HASH,
    "auditor_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    "scope": "Only source79. All112 frozen incoming field leaves and the earlier support rejection are bound; exactly one retained leaf is excluded by six count identities and an orthogonality congruence. No kernel or sign enumeration is performed.",
}
usage = resource.getrusage(resource.RUSAGE_SELF)
before_output = usage.ru_utime + usage.ru_stime
assert before_output < 1.5
result["elapsed_cpu_seconds_including_import_before_output"] = before_output
signal.setitimer(signal.ITIMER_PROF, max(0.001, 2 - before_output))
with OUTPUT.open("x") as stream:
    json.dump(result, stream, indent=2)
    stream.write("\n")
usage = resource.getrusage(resource.RUSAGE_SELF)
assert usage.ru_utime + usage.ru_stime < 2
print(json.dumps({"audit_complete": True, "source_id": 79, "source79_excluded": True,
                  "S_modulo4_from_rational_orthogonality": residue_from_products,
                  "S_modulo4_from_quadratic_orthogonality": residue_from_quadratic,
                  "elapsed_process_cpu_seconds_including_import_and_full_json_output": usage.ru_utime + usage.ru_stime,
                  "output": OUTPUT.name}), flush=True)
