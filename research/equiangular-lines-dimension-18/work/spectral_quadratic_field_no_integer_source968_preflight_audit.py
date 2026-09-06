#!/usr/bin/env python3
"""Independent raw-polynomial/count audit for source 968.

No producer or earlier mathematical implementation is imported. One audit
execution is authorized after the producer output and this code are frozen.
"""

import time

IMPORT_CHECKPOINT = time.process_time()
import hashlib
import json
import math
import os
import resource
import signal
import sys
from fractions import Fraction as Q
from pathlib import Path

resource.setrlimit(resource.RLIMIT_CPU, (1, 1))


def timeout(_number, _frame):
    raise TimeoutError("Total process CPU limit")


signal.signal(signal.SIGPROF, timeout)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 1 - time.process_time()))

BASE = Path(__file__).resolve().parent
PREFIX = "spectral_quadratic_field_no_integer_source968_preflight"
ORDINARY = "spectral_deletion_resume_record/2189805234164641a8a94b203602a6ae765294bf5e35f10e890343d1616768f3.json"
RANK_TWO = "spectral_low_rank_projection_screen_record/source-968.json"
FROZEN = {
    "spectral_quadratic_field_frame.json": "a4ebd099284b8c711ff8c1a39360dfb738f5ee9f4a5a41b366cd9968469f61c0",
    "spectral_quadratic_field_profile.json": "8b9d54ec4ce517de4e17906bd9e2e545db8510792d2c68fc6da64ed094743ce4",
    "spectral_quadratic_field_audit.json": "9f4465bbdd6f21a3b14cc1ca485846180f8d5aebbb49e8ecd79f6cf6d2ef4158",
    "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    ORDINARY: "31c9be06c23114be685b1db2e27390c14bc500e828d8b99f750eddc8b9cbaecc",
    RANK_TWO: "538f97fcef49e1ff1e32783498408ba80c7a46a9a2bad1473183e1619c2ffac8",
}
ALLOWED = [1, 3, 5, 13, 14, 25, 59, 75]
BEFORE_FIELD = [1, 2, 3, 5, 13, 14, 25, 59, 75]
IDENTITY = {
    "inherited_branch_index": 0,
    "support_case_index": 1,
    "family": "rank_two",
    "source_file": RANK_TWO,
    "source_sha256": FROZEN[RANK_TWO],
    "projection_joint_class_index": 3,
}
FIELD = [94, -21, 1]


def require(condition, description):
    if not condition:
        raise AssertionError(description)


def budget():
    require(time.process_time() < 0.75, "Working CPU deadline, including imports")


def bound(name, digest):
    payload = (BASE / name).read_bytes()
    require(hashlib.sha256(payload).hexdigest() == digest, "Frozen SHA-256: " + name)
    result = json.loads(payload)
    budget()
    return result


def selected(document):
    matches = [row for row in document["candidate"] if row["source_id"] == 968]
    require(len(matches) == 1, "Unique source-968 record")
    return matches[0]


# Ascending exact polynomials. These routines operate on the raw input data.
def trim(values):
    result = list(values)
    while len(result) > 1 and result[-1] == 0:
        result.pop()
    return result


def plus(a, b):
    result = [0] * max(len(a), len(b))
    for i, value in enumerate(a):
        result[i] += value
    for i, value in enumerate(b):
        result[i] += value
    return trim(result)


def times(a, b):
    result = [0] * (len(a) + len(b) - 1)
    for i, value in enumerate(a):
        for j, other in enumerate(b):
            result[i + j] += value * other
    return trim(result)


def scale(a, scalar):
    return trim([scalar * value for value in a])


def power(a, exponent):
    result = [1]
    for _ in range(exponent):
        result = times(result, a)
    return result


def compose(a, linear):
    result = [0]
    for value in reversed(a):
        result = plus(times(result, linear), [value])
    return result


def derivative(a):
    return trim([i * a[i] for i in range(1, len(a))])


def divide(a, b):
    remainder = list(map(Q, trim(a)))
    divisor = trim(b)
    quotient = [Q(0)] * max(1, len(remainder) - len(divisor) + 1)
    while len(remainder) >= len(divisor) and any(remainder):
        offset = len(remainder) - len(divisor)
        factor = remainder[-1] / divisor[-1]
        quotient[offset] = factor
        for i, value in enumerate(divisor):
            remainder[offset + i] -= factor * value
        remainder = trim(remainder)
    return trim(quotient), trim(remainder)


def exact_quotient(a, b):
    quotient, remainder = divide(a, b)
    require(remainder == [0], "Exact polynomial division")
    return quotient


def dot(a, b):
    require(len(a) == len(b), "Full dot-product dimension")
    return sum(value * other for value, other in zip(a, b))


def rational(values):
    return list(map(Q, values))


def strings(values):
    return [str(value) for value in values]


def row_reduce(augmented):
    result = [rational(row) for row in augmented]
    rank = 0
    pivots = []
    for column in range(len(result[0]) - 1):
        pivot = next((i for i in range(rank, len(result)) if result[i][column]), None)
        if pivot is None:
            continue
        result[rank], result[pivot] = result[pivot], result[rank]
        divisor = result[rank][column]
        result[rank] = [value / divisor for value in result[rank]]
        for i, row in enumerate(result):
            if i != rank and row[column]:
                coefficient = row[column]
                result[i] = [a - coefficient * b for a, b in zip(row, result[rank])]
        pivots.append(column)
        rank += 1
    return result, pivots


def audit(producer_hash):
    document = {name: bound(name, digest) for name, digest in FROZEN.items()}
    frame = selected(document["spectral_quadratic_field_frame.json"])
    profile = selected(document["spectral_quadratic_field_profile.json"])
    incoming = document["spectral_quadratic_field_audit.json"]
    old = selected(incoming)
    factor = selected(document["spectral_resultant_squareclass_profile.json"])
    rank_two_document = document[RANK_TWO]
    rank_two = rank_two_document["candidate"]
    raw = document[ORDINARY]
    producer = bound(PREFIX + ".json", producer_hash)

    for key in ("audit_complete", "frame_audit_complete", "profile_audit_complete", "complete_frozen_incoming_scope_verified"):
        require(incoming[key] is True, "Completed incoming scope: " + key)
    for name in ("spectral_quadratic_field_frame.json", "spectral_quadratic_field_profile.json"):
        require(incoming["artifact_sha256"][name] == FROZEN[name], "Incoming audited artifact binding")
    for name in (ORDINARY, RANK_TWO, "spectral_resultant_squareclass_profile.json"):
        require(incoming["verified_frame_input_sha256"][name] == FROZEN[name], "Incoming raw-input binding")
    require(old["frame_audit"] == old["profile_audit"] == "pass", "Source-968 incoming audit PASS")
    require(old["inherited_branch_count"] == 1 and old["support_rejected_branch_count"] == 0, "Complete source branch scope")
    require(old["verified_joint_leaf_count"] == old["joint_leaf_count_before_lp"] == 2, "Exactly two field alternatives")
    require(old["inherited_support_rejected_branch"] == profile["support_rejected_branch"] == [], "No further support-rejected branches")
    for record in (frame, profile, rank_two):
        require(record["complete"] is True, "Complete selected raw record")
    for record in (frame, profile, factor, rank_two):
        require(record["ordinary_record_file"] == ORDINARY and record["ordinary_record_sha256"] == FROZEN[ORDINARY], "Exact ordinary source binding")
    require(rank_two_document["complete"] is True and rank_two_document["source_id"] == rank_two["source_id"] == 968, "Complete original rank-two source")
    require(rank_two["rationally_feasible_joint_class_index"] == [3], "Sole inherited old rank-two class")
    require(rank_two["deletion_index_after_feasible_joint_class_union"] == BEFORE_FIELD and rank_two["joint_class"][3]["allowed_deletion_index"] == BEFORE_FIELD, "Original complete nine-type domain")
    require(raw["complete"] is True and len(raw["deck"]) == raw["deck_size"] == 103, "Complete raw ordinary deck")
    require(hashlib.sha256(json.dumps(raw["F_coefficient"], separators=(",", ":")).encode()).hexdigest() == raw["spectrum_key"], "Raw spectrum-key binding")

    # Reconstruct chi from raw F and independently from all irreducible factors.
    raw_f = list(reversed(raw["F_coefficient"]))
    y_parent = scale(times(times(power([8, 1], 41), [0, 1]), raw_f), Q(1, 2))
    factors = [([5, 1], 41), ([-13, 1], 2), ([-11, 1], 10), (FIELD, 1), ([139, -24, 1], 2)]
    chi, minimal, common = [1], [1], [1]
    for polynomial, multiplicity in factors:
        chi = times(chi, power(polynomial, multiplicity))
        minimal = times(minimal, polynomial)
        common = times(common, power(polynomial, multiplicity - 1))
    require(len(chi) == 60 and chi[-1] == 1, "Full monic degree-59 characteristic polynomial")
    require(compose(chi, [11, 2]) == scale(y_parent, 2 ** 59), "Raw F to full characteristic polynomial")
    require(times(common, minimal) == chi, "Exact full characteristic/minimal quotient")
    expected_factor = sorted((tuple(reversed(polynomial)), multiplicity) for polynomial, multiplicity in factors[1:])
    require(sorted((tuple(row["polynomial_descending"]), row["multiplicity"]) for row in factor["factor"]) == expected_factor, "Every residual eigenvalue multiplicity")
    require(raw["eleven_multiplicity"] == 10, "Actual eleven-eigenspace dimension")
    for record in (frame, profile, factor, rank_two):
        require(record["minimal_polynomial_descending"] == list(reversed(minimal)), "Full minimal-polynomial coefficients")
    y_minimal = scale(compose(minimal, [11, 2]), Q(1, 128))
    require(y_minimal == list(reversed(rational(raw["squarefree"]))), "Raw squarefree polynomial")
    y_a, y_b = [-4, Q(1, 2), 1], [-1, -1, 1]
    require(raw_f == scale(times(times(times(power([0, 1], 9), power([-1, 1], 2)), y_a), power(y_b, 2)), 2), "Explicit raw F factorization including all zero coefficients")
    target_x = exact_quotient(derivative(chi), common)
    target_y = scale(compose(target_x, [11, 2]), Q(1, 64))
    ordinary_target = list(reversed(target_y))
    require(ordinary_target == raw["target"] == [59, 59, -472, -139, 1018, -160, -320], "All seven raw ordinary target coefficients")
    require(ordinary_target == rational(frame["rebuilt_full_ordinary_target_descending"]) == rational(profile["rebuilt_full_target_descending"]), "Both frozen transformed targets")
    y_common = scale(compose(common, [11, 2]), Q(1, 2 ** 52))
    require(times(y_common, target_y) == derivative(y_parent), "Independent raw-y derivative identity")
    k = times(times([0, 1], [8, 1]), [-1, 1])
    target_hand_formula = plus(times([-80, 45, 53], times(y_a, y_b)), times(k, plus(times(derivative(y_a), y_b), scale(times(y_a, derivative(y_b)), 2))))
    require(target_hand_formula == target_y, "Independent low-degree target reconstruction")
    budget()

    # Rebind both field alternatives, without rerunning any earlier proof.
    require(len(frame["branch"]) == len(profile["branch"]) == len(old["verified_inherited_branch"]) == 1, "One complete inherited field branch")
    fb, pb, ab = frame["branch"][0], profile["branch"][0], old["verified_inherited_branch"][0]
    require(fb["inherited_projection_identity"] == ab["inherited_projection_identity"] == {key: pb[key] for key in IDENTITY} == IDENTITY, "Exact original branch identity")
    require(fb["before_field_allowed_deletion_index"] == ab["before_field_allowed_deletion_index"] == pb["allowed_deletion_index"] == BEFORE_FIELD, "Full incoming branch domain")
    require(fb["omitted_all_zero_joint_class"] == ab["omitted_all_zero_joint_class"] == pb["omitted_joint_class"] == [], "No omitted all-zero or joint alternatives")
    require(len(fb["leaf"]) == len(pb["joint_class"]) == ab["verified_joint_leaf_count"] == 2, "Both complete field leaves")
    identities = []
    for index, (leaf, joint) in enumerate(zip(fb["leaf"], pb["joint_class"])):
        require(leaf["joint_leaf_index"] == index and leaf["field_class_index_by_factor"] == joint["field_class_index_by_factor"] == [index], "Exact leaf and field-class indices")
        allowed = ALLOWED if index == 0 else [2]
        status = "rationally feasible" if index == 0 else "infeasible"
        require(leaf["allowed_deletion_index"] == joint["allowed_deletion_index"] == allowed and leaf["configuration"]["status"] == status, "Every complete leaf domain and inherited status")
        identities.append({"inherited_projection_identity": IDENTITY, "joint_leaf_index": index, "field_class_index_by_factor": [index], "allowed_deletion_index": allowed, "configuration_status": status})
    require(identities == old["verified_leaf_identity"], "Both frozen independently audited leaf identities")
    require(frame["retained_union_deletion_index"] == old["retained_union_deletion_index"] == ALLOWED, "Sole complete retained domain")
    leaf = fb["leaf"][0]
    require(len(leaf["factor_frame"]) == 1, "One full norm row")
    field = leaf["factor_frame"][0]
    require(field["factor_position"] == 0 and field["factor_index_in_metadata"] == 2 and field["factor_polynomial_descending"] == [1, -21, 94] and field["field_class_index"] == 0 and field["representative_deletion_index"] == 1, "Exact retained field identity")
    h = [scale(compose(list(reversed(raw["deck"][index])), [Q(-11, 2), Q(1, 2)]), 64) for index in ALLOWED]
    require(all(len(polynomial) == 7 and polynomial[-1] == 1 for polynomial in h), "All eight monic raw h polynomials")
    require(all(scale(compose(polynomial, [11, 2]), Q(1, 64)) == list(reversed(raw["deck"][index])) for index, polynomial in zip(ALLOWED, h)), "Every reverse h/Q substitution")
    reference = divide(h[0], FIELD)[1]
    require(reference == [-595, 41], "Nonzero field representative from raw ordinary polynomial")
    beta, norms, h_residue, columns = [], [], [], []
    for index, polynomial in zip(ALLOWED, h):
        u, v = rational(field["beta_ascending"][str(index)])
        beta.append([u, v])
        residue = divide(polynomial, FIELD)[1]
        h_residue.append(residue)
        require(divide(plus(times(times([u, v], [u, v]), h[0]), scale(polynomial, -1)), FIELD)[1] == [0], "Every raw field-square identity")
        a, b, c, d = raw["deck"][index][3:]
        require(residue == [-14043 - 1624 * a + 432 * b - 352 * c + 64 * d, 833 + 136 * a - 16 * b + 32 * c], "Independent direct raw-residue formula")
        norm = u * u + 21 * u * v + 94 * v * v
        norms.append(norm)
        columns.append(raw["deck"][index] + [2 * norm])
    require(norms == rational(field["norm_by_allowed_index"]), "All eight exact field norms")
    require(field["positive_row_scale"] == 2 and field["target"] == 0 and [2 * value for value in norms] == field["scaled_norm_by_allowed_index"] == [2, -5, 18, -45, -8, -28, -32, 80], "Every scaled norm-row entry and target")
    require(columns == leaf["full_column_by_allowed_index"], "Every entry of the full eight-column count system")
    target = ordinary_target + [Q(0)]
    require(target == rational(leaf["full_target"]), "All eight full target coefficients")
    rows = [list(row) for row in zip(*columns)]

    # Three fixed integer row certificates; no feasibility or count search.
    certificate_data = [
        ("divisibility", [-1496, 0, 0, 248, 152, 94, 53, -1], [0, 0, 0, 78, 0, 0, 0, -104], 0, 26),
        ("lower_bound", [-3374, 0, 0, 774, 349, 164, 59, 6], [-130, 0, 0, 0, 0, -65, 0, 1105], 3510, 65),
        ("upper_bound", [-1948, 0, 0, 388, 203, 98, 63, 2], [0, 0, 0, 0, 130, 65, 0, 455], 1950, 65),
    ]
    certificates = []
    for name, multiplier, expected, right, positive_scale in certificate_data:
        products = [dot(multiplier, column) for column in columns]
        rhs = dot(multiplier, target)
        require(products == expected and rhs == right, "Every full-row certificate product: " + name)
        certificates.append({"name": name, "row_multiplier": multiplier, "column_product": strings(products), "target_product": str(rhs), "positive_scale": positive_scale, "normalized_column_product": strings(Q(value, positive_scale) for value in products), "normalized_target": str(Q(rhs, positive_scale))})
    require(rational(certificates[0]["normalized_column_product"]) == [0, 0, 0, 3, 0, 0, 0, -4] and math.gcd(3, 4) == 1, "3*n13=4*n75 implies n75 divisible by three")
    require(rational(certificates[1]["normalized_column_product"]) == [-2, 0, 0, 0, 0, -1, 0, 17] and Q(certificates[1]["normalized_target"]) == 54, "17*n75=54+2*n1+n25")
    require(rational(certificates[2]["normalized_column_product"]) == [0, 0, 0, 0, 2, 1, 0, 7] and Q(certificates[2]["normalized_target"]) == 30, "7*n75=30-2*n14-n25")
    lower, upper = Q(54, 17), Q(30, 7)
    require(3 < lower <= upper < 6, "Exact bounds strictly between consecutive multiples of three")
    require(1 < lower / 3 <= upper / 3 < 2, "No integer n75/3 in the exact interval")
    budget()

    # Ancillary completeness of the full affine equality space.
    rref, pivots = row_reduce([row + [value] for row, value in zip(rows, target)])
    require(len(pivots) == 6 and all(row == [0] * 9 for row in rref[6:]), "Full coefficient and augmented rank six")
    constant = rational([-27, 48, 23, 0, 15, 0, 0, 0])
    direction_f = [Q(8), Q(-4), Q(-10, 3), Q(4, 3), Q(-4), Q(1), Q(0), Q(1)]
    direction_g = [Q(17), Q(-8), Q(-23, 3), Q(8, 3), Q(-7), Q(0), Q(1), Q(2)]
    require([dot(row, constant) for row in rows] == target, "Affine constant in all eight rows")
    require(all(dot(row, direction_f) == dot(row, direction_g) == 0 for row in rows), "Both independent affine directions in every row")
    require([constant[5], constant[6], direction_f[5], direction_f[6], direction_g[5], direction_g[6]] == [0, 0, 1, 0, 0, 1], "n25,n59 freely parameterize the entire two-dimensional equality space")
    witness = {index: Q(value) for index, value in leaf["configuration"]["witness"]}
    witness_vector = [witness.get(index, Q(0)) for index in ALLOWED]
    f, g = witness_vector[5:7]
    require(witness_vector == [c + f * df + g * dg for c, df, dg in zip(constant, direction_f, direction_g)] and all(value >= 0 for value in witness_vector), "Old sample witness verified in full affine domain")
    require([dot(row, witness_vector) for row in rows] == target, "Sample witness uses all eight rows without restricting the allowed domain")
    budget()

    result = {
        "source_id": 968,
        "verified_input_sha256": FROZEN,
        "producer_json_sha256": producer_hash,
        "audit_program_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "verified_prior_leaf_identity": identities,
        "retained_leaf_identity": identities[0],
        "allowed_deletion_index": ALLOWED,
        "complete_inherited_source_scope_verified": True,
        "complete_sole_retained_leaf_verified": True,
        "characteristic_polynomial_descending": strings(reversed(chi)),
        "minimal_polynomial_descending": strings(reversed(minimal)),
        "chi_over_minimal_polynomial_descending": strings(reversed(common)),
        "spectrum_factor_with_multiplicity": [{"polynomial_descending": list(reversed(polynomial)), "multiplicity": multiplicity} for polynomial, multiplicity in factors],
        "raw_parent_y_descending": strings(reversed(y_parent)),
        "raw_characteristic_derivative_quotient_ascending": strings(target_x),
        "ordinary_target_descending": strings(ordinary_target),
        "raw_h_ascending_by_type": {str(index): strings(polynomial) for index, polynomial in zip(ALLOWED, h)},
        "raw_h_mod_quadratic_ascending_by_type": {str(index): strings(residue) for index, residue in zip(ALLOWED, h_residue)},
        "beta_ascending_by_type": {str(index): strings(value) for index, value in zip(ALLOWED, beta)},
        "full_count_matrix": [strings(row) for row in rows],
        "full_count_target": strings(target),
        "scaled_norm_row": strings(rows[7]),
        "integer_count_certificate": certificates,
        "forced_divisor_of_n75": 3,
        "n75_lower_bound": str(lower),
        "n75_upper_bound": str(upper),
        "n75_over_three_strict_integer_bracket": [1, 2],
        "no_nonnegative_integer_count_vector": True,
        "row_rank": len(pivots),
        "augmented_rank": len(pivots),
        "rref_augmented_matrix": [strings(row) for row in rref],
        "pivot_column_index": pivots,
        "affine_free_type_order": [25, 59],
        "affine_constant_in_allowed_order": strings(constant),
        "affine_direction_n25": strings(direction_f),
        "affine_direction_n59": strings(direction_g),
        "full_affine_space_verified": True,
        "producer_implementation_read_imported_or_replayed": False,
        "previous_infeasibility_certificates_recalculated": False,
        "new_kernel_or_pair_calculation": False,
        "new_field_square_classification_or_factorization_run": False,
        "linear_programs_run_count": 0,
        "count_or_sign_enumeration_run": False,
    }
    compare_producer(producer, result)
    return result


def compare_producer(producer, result):
    """Only a frozen data comparison; never calls producer computation."""
    require(producer["source_id"] == result["source_id"], "Producer source binding")
    for key in ("assessment_complete", "producer_certificate_complete", "complete_inherited_source_scope_verified", "complete_sole_retained_leaf_verified", "source_exclusion_pending_independent_audit"):
        require(producer[key] is True, "Producer completion field: " + key)
    require(producer["independent_audit_complete"] is False, "Producer preserves pending independent-audit status")
    require(producer["producer_sha256"] == "967851e3b15b131612b68dfbb434f29947bc8357e3a66e6528441b7345ead4b9", "Frozen producer program SHA recorded by output")
    require(producer["mathematical_process_execution_count"] == 1, "Producer single execution record")
    require(producer["working_CPU_limit_seconds_including_import"] == 0.75 and producer["total_CPU_limit_seconds_including_output"] == 1, "Producer bounded execution limits")
    for key in ("new_kernel_or_pair_checks_run", "linear_programs_run", "count_vectors_or_sign_assignments_enumerated", "previous_infeasibility_certificates_rerun", "new_square_classification_or_factorization_run"):
        require(producer[key] is False, "Producer authorized scope: " + key)
    for name, digest in FROZEN.items():
        require(producer["verified_input_sha256"][name] == digest, "Producer raw-input digest binding")
    require(producer["old_joint_leaf_identity_and_status"] == result["verified_prior_leaf_identity"], "Producer both inherited leaf identities and statuses")
    require(producer["old_joint_leaf_count"] == 2 and producer["old_infeasible_joint_leaf_count"] == 1 and producer["old_support_rejected_branch"] == [], "Producer complete inherited alternative counts")
    require(producer["retained_leaf_identity"] == result["retained_leaf_identity"] and producer["allowed_deletion_index"] == ALLOWED, "Producer entire retained eight-column domain")
    factor_key = lambda row: (tuple(row["polynomial_descending"]), row["multiplicity"])
    require(sorted(map(factor_key, producer["spectrum_factor_with_multiplicity"])) == sorted(map(factor_key, result["spectrum_factor_with_multiplicity"])), "Producer every characteristic factor and multiplicity")
    for pkey, akey in (("characteristic_polynomial_descending", "characteristic_polynomial_descending"), ("minimal_polynomial_descending", "minimal_polynomial_descending"), ("chi_over_minimal_polynomial_descending", "chi_over_minimal_polynomial_descending"), ("raw_y_parent_descending", "raw_parent_y_descending"), ("raw_characteristic_derivative_quotient_ascending", "raw_characteristic_derivative_quotient_ascending"), ("full_count_target", "full_count_target"), ("scaled_norm_row", "scaled_norm_row"), ("affine_constant_in_allowed_order", "affine_constant_in_allowed_order")):
        require(rational(producer[pkey]) == rational(result[akey]), "Producer exact reconstructed vector: " + pkey)
    for pkey, akey in (("raw_h_ascending_by_type", "raw_h_ascending_by_type"), ("raw_h_mod_q_ascending_by_type", "raw_h_mod_quadratic_ascending_by_type"), ("beta_ascending_by_type", "beta_ascending_by_type")):
        require(set(producer[pkey]) == {str(index) for index in ALLOWED}, "Producer complete type-indexed record: " + pkey)
        for index in ALLOWED:
            require(rational(producer[pkey][str(index)]) == rational(result[akey][str(index)]), "Producer independently rebuilt polynomial/field coefficients")
    matrix = [rational(row) for row in result["full_count_matrix"]]
    require([rational(row) for row in producer["full_count_matrix"]] == matrix and producer["norm_row_scale"] == 2, "Producer all 64 full count-matrix entries")
    require(len(producer["three_integer_row_certificate"]) == 3, "Producer exactly three direct certificates")
    for supplied, rebuilt in zip(producer["three_integer_row_certificate"], result["integer_count_certificate"]):
        require(supplied["name"] == rebuilt["name"], "Producer certificate identity/order")
        for pkey, akey in (("full_eight_row_integer_multiplier", "row_multiplier"), ("column_evaluation_in_allowed_order", "column_product"), ("normalized_column_evaluation", "normalized_column_product")):
            require(rational(supplied[pkey]) == rational(rebuilt[akey]), "Producer certificate complete vector: " + pkey)
        require(Q(supplied["target_evaluation"]) == Q(rebuilt["target_product"]), "Producer full-row certificate target")
        require(Q(supplied["normalized_target_evaluation"]) == Q(rebuilt["normalized_target"]), "Producer normalized certificate target")
        require(supplied["normalization_divisor"] == rebuilt["positive_scale"], "Producer positive integer normalization divisor")
    require(producer["row_rank"] == producer["augmented_rank"] == 6 and producer["affine_dimension"] == 2 and producer["affine_free_type_order"] == [25, 59], "Producer full affine rank and parameter order")
    coefficients = [list(row) for row in zip(rational(result["affine_direction_n25"]), rational(result["affine_direction_n59"]))]
    require([rational(row) for row in producer["affine_coefficient_in_allowed_order"]] == coefficients, "Producer both complete affine directions")
    rref = [rational(row) for row in result["rref_augmented_matrix"]]
    require([rational(row) for row in producer["rref_augmented_matrix"]] == rref, "Independently reconstructed unique RREF")
    require(producer["pivot_deletion_index"] == [ALLOWED[index] for index in result["pivot_column_index"]], "Producer exact pivot type order")
    transform = [rational(row) for row in producer["rref_left_transform"]]
    require(len(transform) == 8 and all(len(row) == 8 for row in transform), "Producer left-transform dimensions")
    augmented = [row + [Q(value)] for row, value in zip(matrix, result["full_count_target"])]
    require([[dot(row, column) for column in zip(*augmented)] for row in transform] == rref, "Producer left-transform direct certificate")
    contradiction = producer["integer_count_contradiction"]
    require(contradiction["parameter_deletion_type"] == 75 and contradiction["divisibility_modulus"] == result["forced_divisor_of_n75"] == 3 and contradiction["coprime_coefficients"] == [3, 4], "Producer exact divisibility implication")
    require(Q(contradiction["lower_bound"]) == Q(result["n75_lower_bound"]) and Q(contradiction["upper_bound"]) == Q(result["n75_upper_bound"]), "Producer exact rational interval")
    require(contradiction["strict_enclosing_consecutive_multiples"] == [3, 6] and contradiction["nonnegative_count_types_used"] == [1, 14, 25] and contradiction["contains_no_multiple_of_three"] is True, "Producer exact nonnegative-integer contradiction")
    require(producer["normalized_count_identity"] == ["3*n13-4*n75=0", "17*n75-2*n1-n25=54", "7*n75+2*n14+n25=30"], "Producer three displayed normalized identities")
    budget()


def main():
    output = BASE / (PREFIX + "_audit.json")
    require(not output.exists(), "Audit output exists; no rerun authorized")
    report = {
        "source_id": 968,
        "audit_complete": False,
        "assessment_complete": False,
        "parent_excluded": False,
        "status": "incomplete",
        "budget_whole_process_cpu_seconds": 1,
        "working_cpu_deadline_seconds_including_import": 0.75,
        "imports_start_cpu_checkpoint": IMPORT_CHECKPOINT,
    }
    try:
        require(len(sys.argv) == 2 and len(sys.argv[1]) == 64, "Expected frozen producer JSON SHA-256")
        report.update(audit(sys.argv[1]))
        budget()
        report.update(audit_complete=True, assessment_complete=True, parent_excluded=True, status="pass")
    except BaseException as error:
        report.update(audit_complete=False, assessment_complete=False, parent_excluded=False, status="incomplete", failure=type(error).__name__ + ": " + str(error))
    report["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
    temporary = output.with_suffix(".json.tmp")
    try:
        payload = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()
        temporary.write_bytes(payload)
        os.replace(temporary, output)
        digest = hashlib.sha256(payload).hexdigest()
        print(json.dumps({"status": report["status"], "audit_complete": report["audit_complete"], "audit_json_sha256": digest, "elapsed_cpu_seconds_including_import_and_output_hash": time.process_time()}, sort_keys=True), flush=True)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    return 0 if report["audit_complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
