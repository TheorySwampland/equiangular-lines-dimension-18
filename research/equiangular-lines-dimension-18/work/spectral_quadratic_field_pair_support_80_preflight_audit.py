#!/usr/bin/env python3
"""Independent source-80 raw identity and specified capacity audit.

One authorized run only, after the producer output and this checker receive
the required freeze and static review. No producer implementation is read.
"""

import time

IMPORT_CHECKPOINT = time.process_time()
import hashlib
import json
import os
import resource
import signal
import sys
from fractions import Fraction as Q
from pathlib import Path

resource.setrlimit(resource.RLIMIT_CPU, (2, 2))


def timeout(_number, _frame):
    raise TimeoutError("Two-second total process CPU deadline")


signal.signal(signal.SIGPROF, timeout)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 2 - time.process_time()))

BASE = Path(__file__).resolve().parent
PREFIX = "spectral_quadratic_field_pair_support_80_preflight"
PROFILE = "spectral_quadratic_field_tail_profile.json"
ORDINARY = "spectral_deletion_resume_record/b14ffe92efaa6c27ff7df2c67fc38c10c0d545c6781100a665345ffa87e86d95.json"
RANK_ONE = "spectral_rank_one_odd.json"
FROZEN = {
    "spectral_quadratic_field_tail_frame.json": "dff060bbba4c485afddcce068c680e92086a032353f71dccf5d8383fb845f564",
    PROFILE: "c5a196d02319da6c2e9576309e21a54192300c41c36d7789b76a8c94330fa949",
    "spectral_quadratic_field_tail_audit.json": "359f53a87e060a49d745f321d8b7edda756d6928b0640b0c52e5aee3ce2ca229",
    "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    ORDINARY: "51669dacf88166b31a99332361569e3bc556fff327ceeb017b78044daa2e2ae4",
    RANK_ONE: "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
}
ALLOWED = [0, 7, 13, 117, 123, 190, 205, 379]
ALPHA = [0, 0, 1, 0, 1, 1, 0, 2]
SELECTED_PAIR = [(117, 117), (190, 190), (379, 379), (117, 190), (190, 379)]
FIELD = [142, -25, 1]
IDENTITY_KEYS = ["inherited_branch_index", "support_case_index", "family", "source_file", "source_sha256", "projection_joint_class_index"]


def require(condition, description):
    if not condition:
        raise AssertionError(description)


def budget():
    require(time.process_time() < 1.5, "Working CPU deadline including imports")


def bound_bytes(name, digest):
    raw = (BASE / name).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == digest, "Frozen SHA-256: " + name)
    budget()
    return raw


def bound_json(name, digest):
    result = json.loads(bound_bytes(name, digest))
    budget()
    return result


def source(document):
    rows = [row for row in document["candidate"] if row["source_id"] == 80]
    require(len(rows) == 1, "Unique source-80 record")
    return rows[0]


def bound_first_profile():
    # The full frozen file is hashed. Only the header and its first source-80
    # candidate are decoded; no other source's classification is processed.
    raw = bound_bytes(PROFILE, FROZEN[PROFILE])
    text = raw.decode("utf-8")
    marker = text.index('"candidate": [')
    header = json.loads(text[:marker] + '"candidate": []}')
    start = text.index("{", marker)
    record, end = json.JSONDecoder().raw_decode(text, start)
    require(record["source_id"] == 80 and header["selected_source_id"][0] == 80, "First frozen profile candidate is source 80")
    require(text[end:].lstrip().startswith(","), "Complete first candidate boundary")
    require(header["complete"] is True and header["assessment_complete"] is True, "Completed frozen profile header")
    budget()
    return record, {"first_candidate_start_character": start, "first_candidate_end_character": end, "full_file_bytes_hashed": len(raw), "decoded_source_id": [80]}


# Ascending exact polynomials, independently implemented for this checker.
def trim(values):
    result = list(values)
    while len(result) > 1 and result[-1] == 0:
        result.pop()
    return result


def add(a, b):
    result = [0] * max(len(a), len(b))
    for i, value in enumerate(a):
        result[i] += value
    for i, value in enumerate(b):
        result[i] += value
    return trim(result)


def multiply(a, b):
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
        result = multiply(result, a)
    return result


def compose(a, linear):
    result = [0]
    for value in reversed(a):
        result = add(multiply(result, linear), [value])
    return result


def evaluate(a, value):
    result = Q(0)
    for coefficient in reversed(a):
        result = result * value + coefficient
    return result


def derivative(a):
    return trim([i * a[i] for i in range(1, len(a))])


def divide(a, b):
    remainder = list(map(Q, trim(a)))
    divisor = trim(b)
    quotient = [Q(0)] * max(1, len(remainder) - len(divisor) + 1)
    while len(remainder) >= len(divisor) and any(remainder):
        degree = len(remainder) - len(divisor)
        coefficient = remainder[-1] / divisor[-1]
        quotient[degree] = coefficient
        for i, value in enumerate(divisor):
            remainder[degree + i] -= coefficient * value
        remainder = trim(remainder)
    return trim(quotient), trim(remainder)


def quotient(a, b):
    result, remainder = divide(a, b)
    require(remainder == [0], "Exact polynomial quotient")
    return result


def field(a):
    remainder = divide(a, FIELD)[1]
    return remainder + [Q(0)] * (2 - len(remainder))


def field_multiply(a, b):
    return field(multiply(a, b))


def field_norm(a):
    x, y = a
    return x * x + 25 * x * y + 142 * y * y


def field_divide(a, b):
    x, y = b
    norm = field_norm(b)
    require(norm != 0, "Nonzero quadratic-field denominator")
    return [value / norm for value in field_multiply(a, [x + 25 * y, -y])]


def field_trace(a):
    return 2 * a[0] + 25 * a[1]


def dot(a, b):
    require(len(a) == len(b), "Full dot-product dimensions")
    return sum(value * other for value, other in zip(a, b))


def rational(values):
    return list(map(Q, values))


def strings(values):
    return [str(value) for value in values]


def encode(value):
    if isinstance(value, Q):
        return str(value)
    if isinstance(value, dict):
        return {str(key): encode(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [encode(item) for item in value]
    return value


def row_reduce(augmented):
    result = [rational(row) for row in augmented]
    rank, pivot = 0, []
    for column in range(len(result[0]) - 1):
        chosen = next((i for i in range(rank, len(result)) if result[i][column]), None)
        if chosen is None:
            continue
        result[rank], result[chosen] = result[chosen], result[rank]
        divisor = result[rank][column]
        result[rank] = [value / divisor for value in result[rank]]
        for i, row in enumerate(result):
            if i != rank and row[column]:
                coefficient = row[column]
                result[i] = [a - coefficient * b for a, b in zip(row, result[rank])]
        pivot.append(column)
        rank += 1
    return result, pivot


def capacities(projector, kernel, alpha):
    """Verify only the fixed scalar cases in the approved hand proof."""
    pd, pf, ph = projector[117], projector[190], projector[379]
    gd, gf, gh = kernel[(117, 117)], kernel[(190, 190)], kernel[(379, 379)]
    require(pd[11] == ph[11] == pd[7] == 0, "Zero projector rows used in the proof")

    # Global type-117 capacity.
    d_diagonal = 18 * pd[13]
    d_plus, d_minus = 1 - gd, -1 - gd
    require(d_minus ** 2 > d_diagonal ** 2 and d_plus == Q(-12, 7), "Type-117 only Seidel plus allowed")
    d_identity, d_j = d_diagonal - d_plus, d_plus
    d_bound = d_identity / (-d_j)
    require((d_identity, d_j, d_bound) == (4, Q(-12, 7), Q(7, 3)) and 2 <= d_bound < 3, "Type-117 exact PSD capacity two")

    # Global capacity in a single type-190 7-sign class.
    f_diagonal = 16 * pf[11] + 18 * pf[13]
    f_same_base = gf + Q(alpha[190] ** 2, 2)
    f_plus, f_minus = 1 - f_same_base, -1 - f_same_base
    require(f_minus ** 2 > f_diagonal ** 2 and f_plus == Q(-10, 7), "Type-190 same-sign class only Seidel plus")
    f_identity, f_j = f_diagonal - f_plus, f_plus
    f_class_bound = f_identity / (-f_j)
    require((f_identity, f_j, f_class_bound) == (4, Q(-10, 7), Q(14, 5)) and 2 <= f_class_bound < 3, "Each type-190 sign class has capacity two")

    # A type-379 sign class cannot contain two positions.
    h_diagonal = 18 * ph[13]
    h_same_base = gh + Q(alpha[379] ** 2, 2)
    h_plus, h_minus = 1 - h_same_base, -1 - h_same_base
    require(h_diagonal == Q(8, 7) and h_plus ** 2 > h_diagonal ** 2 and h_minus ** 2 > h_diagonal ** 2, "Type-379 same-sign pair impossible")

    # Specified pair 190,379. These are two fixed relative-sign cases, not
    # sign assignments to coordinates or a search over a domain.
    hf_kernel = kernel[(190, 379)]
    hf_axis = Q(alpha[190] * alpha[379], 2)
    hf_squared_bound = 18 ** 2 * ph[13] * pf[13]
    hf_same = (1 - hf_kernel - hf_axis, -1 - hf_kernel - hf_axis)
    hf_opposite = (1 - hf_kernel + hf_axis, -1 - hf_kernel + hf_axis)
    require(hf_squared_bound == Q(32, 49) and all(value ** 2 > hf_squared_bound for value in hf_same), "Type-379/type-190 equal 7-sign impossible")
    require(hf_opposite[0] ** 2 <= hf_squared_bound < hf_opposite[1] ** 2, "Opposite 7-sign forces Seidel plus")

    # Specified pair 117,190 and its equality condition.
    df_kernel = kernel[(117, 190)]
    df_squared_bound = 18 ** 2 * pd[13] * pf[13]
    df_plus, df_minus = 1 - df_kernel, -1 - df_kernel
    require(df_plus < 0 and df_plus ** 2 == df_squared_bound == Q(64, 49) and df_minus ** 2 > df_squared_bound, "Type-117/type-190 negative Cauchy saturation")
    p13_cross = df_plus / 18
    ratio = p13_cross / pd[13]
    require(p13_cross == Q(-4, 63) and ratio == Q(-1, 2) and ratio ** 2 * pd[13] == pf[13], "Exact forced Gram-vector ratio minus one half")
    require(d_plus / 18 == Q(-6, 63) and d_plus / 18 != pd[13], "Two saturated type-117 vectors contradict their required pair product")

    # Under coexistence, all type-190 P13 vectors are identical. Verify the
    # remaining P11 block and the scalar implication f >= 3 is impossible.
    identical_p13 = 18 * pf[13]
    coexistence_base = gf + identical_p13
    p11_diagonal = 16 * pf[11]
    f_axis = Q(alpha[190] ** 2, 2)
    coexistence_same = (1 - coexistence_base - f_axis, -1 - coexistence_base - f_axis)
    coexistence_opposite = (1 - coexistence_base + f_axis, -1 - coexistence_base + f_axis)
    require(coexistence_base == Q(5, 2) and p11_diagonal == 2 and f_axis == Q(1, 2), "Saturated type-190 remaining projector constants")
    require(coexistence_same[1] ** 2 > p11_diagonal ** 2 and coexistence_opposite[1] ** 2 > p11_diagonal ** 2, "All saturated type-190 Seidel entries are plus")
    require(coexistence_same[0] == -2 and coexistence_opposite[0] == -1, "Saturated P11 pair products")
    block_identity, block_j, block_sign = Q(4), Q(-3, 2), Q(-1, 2)
    require(block_identity + block_j + block_sign == p11_diagonal and block_j + block_sign == coexistence_same[0] and block_j - block_sign == coexistence_opposite[0], "Full P11 block 4I-3J/2-signsignT/2")
    require(block_sign < 0 and block_j < 0 and block_identity + 3 * block_j < 0, "All-ones form is negative for every integer f at least three")

    # The four fixed logical cases exhaust nonnegative occurrence patterns;
    # no count vector is constructed or enumerated.
    d_global, f_global, h_global = 2, 2 * 2, 2 * 1
    d_with_f, f_with_d, h_with_f, f_with_h = 1, 2, 1, 2
    case_bound = [d_global + h_global, d_with_f + f_with_h + h_with_f, f_global, d_with_f + f_with_d]
    require(case_bound == [4, 4, 4, 3] and max(case_bound) < 5, "All occurrence patterns contradict required total five")
    return encode({
        "global_type117": {"residual_diagonal": d_diagonal, "residual_Seidel_plus": d_plus, "residual_Seidel_minus": d_minus, "identity_coefficient": d_identity, "all_ones_coefficient": d_j, "rational_capacity": d_bound, "integer_capacity": d_global},
        "global_type190_per_sign": {"residual_diagonal": f_diagonal, "simple_projection_base": f_same_base, "residual_Seidel_plus": f_plus, "residual_Seidel_minus": f_minus, "identity_coefficient": f_identity, "all_ones_coefficient": f_j, "rational_class_capacity": f_class_bound, "integer_class_capacity": 2, "global_capacity": f_global},
        "global_type379_per_sign": {"weighted_P13_diagonal": h_diagonal, "simple_projection_base": h_same_base, "residual_Seidel_plus": h_plus, "residual_Seidel_minus": h_minus, "integer_class_capacity": 1, "global_capacity": h_global},
        "pair190_379": {"kernel": hf_kernel, "weighted_P7_magnitude": hf_axis, "weighted_P13_squared_bound": hf_squared_bound, "same_sign_residual_plus_minus": hf_same, "opposite_sign_residual_plus_minus": hf_opposite, "forced_relative_sign": -1, "forced_Seidel_entry": 1, "coexistence_capacity_type190": f_with_h, "coexistence_capacity_type379": h_with_f},
        "pair117_190": {"kernel": df_kernel, "weighted_P13_squared_bound": df_squared_bound, "residual_plus_minus": [df_plus, df_minus], "P13_inner_product": p13_cross, "forced_vector_ratio": ratio, "required_distinct_type117_P13_product": d_plus / 18, "identical_type117_P13_product": pd[13], "coexistence_capacity_type117": d_with_f},
        "saturated_type190_P11_block": {"identical_weighted_P13_entry": identical_p13, "base_before_7_sign": coexistence_base, "weighted_P11_diagonal": p11_diagonal, "same_sign_residual_plus_minus": coexistence_same, "opposite_sign_residual_plus_minus": coexistence_opposite, "identity_coefficient": block_identity, "all_ones_coefficient": block_j, "sign_outer_product_coefficient": block_sign, "linear_factor_at_f3": block_identity + 3 * block_j, "coexistence_capacity_type190": f_with_d},
        "case_upper_bound": case_bound,
        "maximum_total_type117_type190_type379": max(case_bound),
    })


def audit(producer_hash):
    document = {name: bound_json(name, digest) for name, digest in FROZEN.items() if name != PROFILE}
    profile, profile_decode = bound_first_profile()
    frame = source(document["spectral_quadratic_field_tail_frame.json"])
    incoming = document["spectral_quadratic_field_tail_audit.json"]
    old = source(incoming)
    factor = source(document["spectral_resultant_squareclass_profile.json"])
    rank_one_document = document[RANK_ONE]
    rank_one = source(rank_one_document)
    raw = document[ORDINARY]
    producer = bound_json(PREFIX + ".json", producer_hash)

    for key in ("audit_complete", "frame_audit_complete", "profile_audit_complete", "complete_frozen_incoming_scope_verified"):
        require(incoming[key] is True, "Completed incoming audit: " + key)
    for name in ("spectral_quadratic_field_tail_frame.json", PROFILE):
        require(incoming["artifact_sha256"][name] == FROZEN[name], "Incoming artifact SHA binding")
    for name in (ORDINARY, RANK_ONE, "spectral_resultant_squareclass_profile.json"):
        require(incoming["verified_frame_input_sha256"][name] == FROZEN[name], "Incoming raw-input SHA binding")
    require(old["frame_audit"] == old["profile_audit"] == "pass" and old["inherited_branch_count"] == 4 and old["support_rejected_branch_count"] == 0, "Complete audited source-80 branch scope")
    require(old["verified_joint_leaf_count"] == old["joint_leaf_count_before_lp"] == 281, "All 281 prior field alternatives")
    require(old["inherited_support_rejected_branch"] == profile["support_rejected_branch"] == [], "No omitted support-rejected branch")
    require(frame["complete"] is True and profile["complete"] is True and raw["complete"] is True and rank_one_document["assessment_complete"] is True, "Complete frozen selected input")
    for record in (frame, profile, factor):
        require(record["ordinary_record_file"] == ORDINARY and record["ordinary_record_sha256"] == FROZEN[ORDINARY], "Exact ordinary record binding")
    require(rank_one["record_file"] == ORDINARY and rank_one["record_sha256"] == FROZEN[ORDINARY], "Original rank-one ordinary record binding")
    require(rank_one["simple_integer_eigenvalue"] == [7] and rank_one["rationally_feasible_joint_class_index"] == [0, 1, 2, 3], "All four inherited original rank-one classes")
    require(rank_one["joint_class"][2]["squarefree_class_by_simple_eigenvalue"] == [3], "Retained original rational-axis class")
    require(len(raw["deck"]) == raw["deck_size"] == 409 and raw["eleven_multiplicity"] == 11, "Complete raw ordinary deck and eleven multiplicity")
    require(hashlib.sha256(json.dumps(raw["F_coefficient"], separators=(",", ":")).encode()).hexdigest() == raw["spectrum_key"], "Raw spectrum-key identity")

    # Polynomial reconstruction uses the raw F record and an independent
    # fixed-product check; it invokes no factorization procedure.
    raw_f = list(reversed(raw["F_coefficient"]))
    y_parent = scale(multiply(multiply(power([8, 1], 41), [0, 1]), raw_f), Q(1, 2))
    factors = [([5, 1], 41), ([-7, 1], 1), ([-11, 1], 11), ([-13, 1], 4), (FIELD, 1)]
    chi, minimal, common = [1], [1], [1]
    for polynomial, multiplicity in factors:
        chi = multiply(chi, power(polynomial, multiplicity))
        minimal = multiply(minimal, polynomial)
        common = multiply(common, power(polynomial, multiplicity - 1))
    require(len(chi) == 60 and len(minimal) == 7 and len(common) == 54, "Full characteristic/minimal/common degrees")
    require(compose(chi, [11, 2]) == scale(y_parent, 2 ** 59) and multiply(common, minimal) == chi, "Raw F reconstructs exact full characteristic polynomial")
    expected_factor = sorted((tuple(reversed(polynomial)), multiplicity) for polynomial, multiplicity in factors[1:])
    require(sorted((tuple(row["polynomial_descending"]), row["multiplicity"]) for row in factor["factor"]) == expected_factor, "All residual factor multiplicities")
    for record in (frame, profile, factor, rank_one):
        require(record["minimal_polynomial_descending"] == list(reversed(minimal)), "Complete minimal-polynomial coefficient vector")
    y_minimal = scale(compose(minimal, [11, 2]), Q(1, 64))
    require(y_minimal == list(reversed(rational(raw["squarefree"]))), "Raw squarefree y-polynomial")
    y_q = [-3, Q(-3, 2), 1]
    fixed_f = scale(multiply(multiply(multiply(power([0, 1], 10), [2, 1]), power([-1, 1], 4)), y_q), 2)
    require(raw_f == fixed_f, "All raw F coefficients including ten trailing zeros")
    target_x = quotient(derivative(chi), common)
    target_y = scale(compose(target_x, [11, 2]), Q(1, 32))
    ordinary_target = list(reversed(target_y))
    require(ordinary_target == raw["target"] == [59, 118, -413, -838, 168, 528], "All six raw ordinary target coefficients")
    require(ordinary_target == rational(frame["rebuilt_full_ordinary_target_descending"]) == rational(profile["rebuilt_full_target_descending"]), "Both frozen complete targets")
    y_common = scale(compose(common, [11, 2]), Q(1, 2 ** 53))
    require(multiply(y_common, target_y) == derivative(y_parent), "Independent raw-y derivative identity")
    k = multiply(multiply(multiply([0, 1], [8, 1]), [2, 1]), [-1, 1])
    require(add(multiply([-176, 40, 187, 57], y_q), multiply(k, derivative(y_q))) == target_y, "Independent low-degree target formula")
    budget()

    # Identity/status binding only for old leaves. No old square-class,
    # Farkas, feasibility, or omission classification is recalculated.
    require(len(frame["branch"]) == len(profile["branch"]) == len(old["verified_inherited_branch"]) == 4, "All four complete inherited branches")
    identities, retained, sizes = [], [], []
    for branch_number, (fb, pb, ab) in enumerate(zip(frame["branch"], profile["branch"], old["verified_inherited_branch"])):
        identity = fb["inherited_projection_identity"]
        require(identity == ab["inherited_projection_identity"] == {key: pb[key] for key in IDENTITY_KEYS}, "Full inherited branch identity")
        require(identity["inherited_branch_index"] == identity["projection_joint_class_index"] == branch_number and identity["support_case_index"] == branch_number + 1, "Original branch/class numbering")
        require(identity["family"] == "rank_one" and identity["source_file"] == RANK_ONE and identity["source_sha256"] == FROZEN[RANK_ONE], "Original rank-one binding")
        require(fb["before_field_allowed_deletion_index"] == ab["before_field_allowed_deletion_index"] == pb["allowed_deletion_index"] == rank_one["joint_class"][branch_number]["allowed_deletion_index"], "Every full incoming branch domain")
        require(fb["omitted_all_zero_joint_class"] == ab["omitted_all_zero_joint_class"] == pb["omitted_joint_class"] == [], "Every audited omission list remains empty")
        require(len(fb["leaf"]) == len(pb["joint_class"]) == ab["verified_joint_leaf_count"], "Complete branch leaf list")
        sizes.append(len(fb["leaf"]))
        for leaf_index, (leaf, joint) in enumerate(zip(fb["leaf"], pb["joint_class"])):
            require(leaf["joint_leaf_index"] == leaf_index and leaf["field_class_index_by_factor"] == joint["field_class_index_by_factor"] and leaf["allowed_deletion_index"] == joint["allowed_deletion_index"], "Every full leaf identity and allowed domain")
            status = leaf["configuration"]["status"]
            require(status in ("infeasible", "rationally feasible"), "Known inherited leaf status")
            row = {"inherited_projection_identity": identity, "joint_leaf_index": leaf_index, "field_class_index_by_factor": leaf["field_class_index_by_factor"], "allowed_deletion_index": leaf["allowed_deletion_index"], "configuration_status": status}
            identities.append(row)
            if status == "rationally feasible":
                retained.append((row, leaf))
        budget()
    require(sizes == [71, 85, 54, 71] and identities == old["verified_leaf_identity"] and len(identities) == 281 and len(retained) == 1, "All 281 audited alternatives and unique retained leaf")
    identity, leaf = retained[0]
    require(identity["inherited_projection_identity"]["inherited_branch_index"] == 2 and identity["joint_leaf_index"] == 0 and identity["field_class_index_by_factor"] == [0], "Exact retained source-80 leaf")
    require(identity["allowed_deletion_index"] == frame["retained_union_deletion_index"] == old["retained_union_deletion_index"] == ALLOWED, "Complete retained eight-type domain")

    h = [scale(compose(list(reversed(raw["deck"][index])), [Q(-11, 2), Q(1, 2)]), 32) for index in ALLOWED]
    require(all(len(polynomial) == 6 and polynomial[-1] == 1 for polynomial in h), "All eight original monic degree-five h polynomials")
    require(all(scale(compose(polynomial, [11, 2]), Q(1, 32)) == list(reversed(raw["deck"][index])) for index, polynomial in zip(ALLOWED, h)), "Every inverse h/Q conversion")
    minimal_prime = derivative(minimal)
    derivative_residue, reference = field(minimal_prime), field(h[0])
    require(derivative_residue == [-33489, 3639] and reference == [-203, 13], "Raw quadratic resolvent reference data")
    require(field_norm(reference) != 0 and field(target_x) == derivative_residue, "Nonzero reference and simple quadratic target identity")
    require(len(leaf["factor_frame"]) == 1, "One complete quadratic norm row")
    ff = leaf["factor_frame"][0]
    require(ff["factor_position"] == 0 and ff["factor_index_in_metadata"] == 3 and ff["factor_polynomial_descending"] == [1, -25, 142] and ff["field_class_index"] == 0 and ff["representative_deletion_index"] == 0, "Retained field identity")
    beta, residues, norms, columns = [], [], [], []
    for index, polynomial in zip(ALLOWED, h):
        root = rational(ff["beta_ascending"][str(index)])
        beta.append(root)
        residue = field(polynomial)
        residues.append(residue)
        require(field_multiply(field_multiply(root, root), reference) == residue, "Every raw field-square identity")
        a, b, c = raw["deck"][index][3:]
        require(residue == [-2739 - 168 * a - 176 * b + 32 * c, 357 + 24 * a + 16 * b], "Independent direct h-residue formula")
        norm = field_norm(root)
        norms.append(norm)
        columns.append(raw["deck"][index] + [2 * norm])
    require(norms == rational(ff["norm_by_allowed_index"]) and ff["positive_row_scale"] == 2 and ff["target"] == 0, "All eight field norms and their normalization")
    require([2 * value for value in norms] == ff["scaled_norm_by_allowed_index"] == [2, -4, 3, 32, -19, 27, -42, 14], "Every scaled norm entry")
    require(columns == leaf["full_column_by_allowed_index"], "All 56 complete count-matrix entries")
    target = ordinary_target + [Q(0)]
    require(target == rational(leaf["full_target"]), "All seven complete target rows")
    rows = [list(row) for row in zip(*columns)]
    multiplier = [45, 0, 0, 3, 4, -1, 1]
    products, rhs = [dot(multiplier, column) for column in columns], dot(multiplier, target)
    require(products == [0, 0, 0, 57, 0, 57, 0, 57] and rhs == 285 and Q(rhs, 57) == 5, "Full count certificate for types 117,190,379")

    # All eight diagonal entries, preserving both repeated eigenspaces.
    expected_derivative = {7: 4608, 11: 1536, 13: -3024}
    diagonal = {}
    derivative_value = {}
    for eigenvalue in (7, 11, 13):
        denominator = evaluate(minimal_prime, eigenvalue)
        require(denominator == expected_derivative[eigenvalue], "Complete-minimal-polynomial derivative")
        derivative_value[eigenvalue] = denominator
        diagonal[eigenvalue] = [evaluate(polynomial, eigenvalue) / denominator for polynomial in h]
        require(all(value >= 0 for value in diagonal[eigenvalue]), "Nonnegative rational-projector diagonal")
    require(diagonal[7] == [Q(value * value, 24) for value in ALPHA], "Full simple rational eigenvector magnitude array")
    require(diagonal[11] == [Q(1, 8), Q(1, 4), Q(1, 8), 0, Q(1, 8), Q(1, 8), Q(1, 8), 0], "Full eleven-projector diagonal")
    require(diagonal[13] == [Q(value, 63) for value in [8, 2, 8, 8, 4, 2, 0, 4]], "Full thirteen-projector diagonal")
    weighted_reference = field_divide(field_multiply([5, 1], reference), derivative_residue)
    require(weighted_reference == [Q(605, 399), Q(-37, 399)], "Direct raw quadratic weighted-projector coefficient")
    trace_coefficient = [field_trace(weighted_reference), field_trace(field_multiply(weighted_reference, [0, 1])), field_trace(field_multiply(weighted_reference, field_multiply([0, 1], [0, 1])))]
    require(trace_coefficient == [Q(5, 7), Q(44, 7), Q(390, 7)], "Three exact quadratic kernel coefficients")
    quadratic_diagonal = [field_trace(field_divide(field_multiply([5, 1], residue), derivative_residue)) for residue in residues]
    require(quadratic_diagonal == [Q(5, 7), Q(3, 7), Q(3, 14), Q(19, 7), Q(19, 14), Q(27, 14), Q(3), Q(13, 7)], "Every raw weighted quadratic-projector diagonal")
    require(all(quadratic_diagonal[i] + 12 * diagonal[7][i] + 16 * diagonal[11][i] + 18 * diagonal[13][i] == 5 for i in range(8)), "All eight Gram diagonal decompositions")
    beta_by_type = dict(zip(ALLOWED, beta))
    kernel = {}
    for pair in SELECTED_PAIR:
        left, right = beta_by_type[pair[0]], beta_by_type[pair[1]]
        value = field_trace(field_multiply(weighted_reference, field_multiply(left, right)))
        a, b = left
        c, d = right
        bilinear = (5 * a * c + 44 * (a * d + b * c) + 390 * b * d) / 7
        require(value == bilinear, "Specified kernel pair independently checked by field trace")
        kernel[pair] = value
    require([kernel[pair] for pair in SELECTED_PAIR] == [Q(19, 7), Q(27, 14), Q(13, 7), Q(15, 7), Q(12, 7)], "All and only five authorized kernel pairs")
    projector = {index: {eigenvalue: diagonal[eigenvalue][position] for eigenvalue in (7, 11, 13)} for position, index in enumerate(ALLOWED)}
    capacity_certificate = capacities(projector, kernel, dict(zip(ALLOWED, ALPHA)))
    budget()

    # Ancillary full affine equality space, with no integer feasibility search.
    rref, pivots = row_reduce([row + [value] for row, value in zip(rows, target)])
    require(len(pivots) == 5 and all(row == [0] * 9 for row in rref[5:]), "Full coefficient and augmented rank five")
    constant = rational([6, 29, 15, 0, 4, 5, 0, 0])
    directions = [[-2, 1, 1, 1, 0, -1, 0, 0], [-1, 0, 2, 0, -2, 0, 1, 0], [2, 1, -2, 0, -1, -1, 0, 1]]
    require([dot(row, constant) for row in rows] == target and all(dot(row, direction) == 0 for row in rows for direction in directions), "Affine constant and all three directions in every row")
    free_position = [3, 6, 7]
    require([constant[position] for position in free_position] == [0, 0, 0] and [[direction[position] for position in free_position] for direction in directions] == [[1, 0, 0], [0, 1, 0], [0, 0, 1]], "Types 117,205,379 parameterize the complete three-dimensional equality space")
    witness = {index: Q(value) for index, value in leaf["configuration"]["witness"]}
    witness_vector = [witness.get(index, Q(0)) for index in ALLOWED]
    parameter = [witness_vector[position] for position in free_position]
    require(witness_vector == [constant[i] + sum(parameter[j] * directions[j][i] for j in range(3)) for i in range(8)], "Old integer witness verified without restricting the full domain")
    for eigenvalue, required_trace in ((7, 1), (11, 11), (13, 4)):
        require(dot(diagonal[eigenvalue], constant) == required_trace and all(dot(diagonal[eigenvalue], direction) == 0 for direction in directions), "Actual projector rank retained throughout full affine count space")
    require(dot(quadratic_diagonal, constant) == 35 and all(dot(quadratic_diagonal, direction) == 0 for direction in directions), "Weighted conjugate projector trace throughout affine count space")
    budget()

    result = encode({
        "source_id": 80,
        "verified_input_sha256": FROZEN,
        "producer_json_sha256": producer_hash,
        "audit_program_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "profile_decode_record": profile_decode,
        "verified_prior_leaf_identity": identities,
        "verified_inherited_branch_leaf_count": sizes,
        "retained_leaf_identity": identity,
        "allowed_deletion_index": ALLOWED,
        "complete_inherited_source_scope_verified": True,
        "complete_sole_retained_leaf_verified": True,
        "characteristic_polynomial_descending": list(reversed(chi)),
        "minimal_polynomial_descending": list(reversed(minimal)),
        "chi_over_minimal_polynomial_descending": list(reversed(common)),
        "raw_y_parent_descending": list(reversed(y_parent)),
        "raw_characteristic_derivative_quotient_ascending": target_x,
        "ordinary_target_descending": ordinary_target,
        "raw_h_ascending_by_type": dict(zip(ALLOWED, h)),
        "raw_h_mod_q_ascending_by_type": dict(zip(ALLOWED, residues)),
        "beta_ascending_by_type": beta_by_type,
        "full_count_matrix": rows,
        "full_count_target": target,
        "scaled_norm_row": rows[6],
        "count_certificate": {"row_multiplier": multiplier, "column_product": products, "target_product": rhs, "normalization_divisor": 57, "required_total_type117_type190_type379": 5},
        "minimal_derivative_by_rational_eigenvalue": derivative_value,
        "rational_projector_diagonal_by_eigenvalue": diagonal,
        "simple_rational_axis_magnitude": ALPHA,
        "simple_rational_axis_normalization": 24,
        "quadratic_reference_h_ascending": reference,
        "quadratic_minimal_derivative_ascending": derivative_residue,
        "weighted_quadratic_reference_ascending": weighted_reference,
        "weighted_quadratic_trace_coefficient": trace_coefficient,
        "weighted_quadratic_projector_diagonal": quadratic_diagonal,
        "selected_kernel_pair": [{"type_pair": list(pair), "value": kernel[pair]} for pair in SELECTED_PAIR],
        "selected_kernel_pair_count": 5,
        "capacity_certificate": capacity_certificate,
        "row_rank": len(pivots),
        "augmented_rank": len(pivots),
        "rref_augmented_matrix": rref,
        "pivot_column_index": pivots,
        "affine_free_type_order": [117, 205, 379],
        "affine_constant_in_allowed_order": constant,
        "affine_direction_in_parameter_order": directions,
        "full_affine_space_verified": True,
        "full_36_pair_sweep_run": False,
        "producer_implementation_read_imported_or_replayed": False,
        "previous_mathematical_certificate_or_classification_replayed": False,
        "new_field_square_classification_or_factorization_run": False,
        "linear_programs_run_count": 0,
        "count_or_sign_assignment_search_run": False,
    })
    compare_producer(producer, result)
    return result


def compare_producer(producer, result):
    """Data-only binding to frozen output, never producer computation."""
    require(producer["source_id"] == result["source_id"], "Producer source binding")
    require(result["producer_json_sha256"] == "b80ac2cca7ccc04266e04597cdff0d8a3758c4788c403368ce75872169df3c0d", "Exact authorized frozen producer JSON")
    require(producer["producer_sha256"] == "53b458a02095dff18a51867f2f0cc132101284899be179752806df8ff5155e38", "Declared frozen producer implementation hash")
    require(producer["verified_input_sha256"] == result["verified_input_sha256"], "Every producer input hash")
    for key in ("assessment_complete", "producer_certificate_complete", "complete_inherited_source_scope_verified", "complete_sole_retained_leaf_verified", "complete_leaf_projector_capacity_contradiction_verified", "source_exclusion_pending_independent_audit"):
        require(producer[key] is True, "Completed producer certificate: " + key)
    for key in ("independent_audit_complete", "full_type_pair_scan_run", "linear_programs_run", "count_vectors_or_global_sign_assignments_enumerated", "previous_infeasibility_certificates_rerun", "new_square_classification_or_factorization_run"):
        require(producer[key] is False, "Producer scope boundary: " + key)
    require(producer["mathematical_process_execution_count"] == 1 and producer["working_CPU_limit_seconds_including_import"] == 1.5 and producer["total_CPU_limit_seconds_including_output"] == 2, "Producer authorized execution record")
    require(producer["old_joint_leaf_identity_and_status"] == result["verified_prior_leaf_identity"] and producer["old_joint_leaf_count"] == 281 and producer["old_infeasible_joint_leaf_count"] == 280 and producer["old_support_rejected_branch"] == [], "Complete producer incoming scope")
    require(producer["retained_leaf_identity"] == result["retained_leaf_identity"] and producer["allowed_deletion_index"] == ALLOWED, "Complete producer retained domain")
    require(producer["complete_source80_profile_character_span"] == 9594403, "Producer complete selected profile span")
    require(producer["approved_type_pair"] == [list(pair) for pair in SELECTED_PAIR], "Producer uses exactly the five approved pairs")

    def numerical_tree(value):
        if isinstance(value, dict):
            return {key: numerical_tree(item) for key, item in value.items()}
        if isinstance(value, list):
            return [numerical_tree(item) for item in value]
        return Q(value)

    def same_numbers(actual, expected, description):
        require(numerical_tree(actual) == numerical_tree(expected), description)

    for key in ("characteristic_polynomial_descending", "minimal_polynomial_descending", "chi_over_minimal_polynomial_descending", "raw_y_parent_descending", "raw_characteristic_derivative_quotient_ascending", "raw_h_ascending_by_type", "raw_h_mod_q_ascending_by_type", "beta_ascending_by_type", "full_count_matrix", "full_count_target", "scaled_norm_row", "rref_augmented_matrix", "affine_constant_in_allowed_order", "rational_projector_diagonal_by_eigenvalue"):
        same_numbers(producer[key], result[key], "Full producer numerical record: " + key)
    same_numbers(producer["rational_minimal_derivative_by_eigenvalue"], result["minimal_derivative_by_rational_eigenvalue"], "All producer rational derivative values")
    same_numbers(producer["minimal_derivative_mod_q_ascending"], result["quadratic_minimal_derivative_ascending"], "Producer quadratic derivative residue")
    same_numbers(producer["quadratic_weight_w_ascending"], result["weighted_quadratic_reference_ascending"], "Producer raw weighted field coefficient")
    same_numbers(producer["quadratic_weight_trace_theta_power0through2"], result["weighted_quadratic_trace_coefficient"], "All producer field traces")
    same_numbers(producer["quadratic_kernel_form"], [["5/7", "44/7"], ["44/7", "390/7"]], "Complete producer bilinear coefficient array")
    same_numbers(producer["quadratic_kernel_diagonal_in_allowed_order"], result["weighted_quadratic_projector_diagonal"], "All producer quadratic diagonal entries")
    require(producer["rank_one_alpha_in_allowed_order"] == result["simple_rational_axis_magnitude"] and producer["norm_row_scale"] == 2, "Producer rational-axis magnitude and norm scale")
    require(producer["five_approved_kernel_value"] == result["selected_kernel_pair"], "All five producer pair values")
    require(producer["spectrum_factor_with_multiplicity"] == [
        {"polynomial_descending": [1, 5], "multiplicity": 41},
        {"polynomial_descending": [1, -7], "multiplicity": 1},
        {"polynomial_descending": [1, -11], "multiplicity": 11},
        {"polynomial_descending": [1, -13], "multiplicity": 4},
        {"polynomial_descending": [1, -25, 142], "multiplicity": 1},
    ], "Full producer spectrum factor metadata")

    certificate = producer["integer_row_certificate"]
    expected = result["count_certificate"]
    require(certificate["full_seven_row_multiplier"] == expected["row_multiplier"] and certificate["normalization_divisor"] == expected["normalization_divisor"], "Producer complete count multiplier")
    same_numbers(certificate["column_evaluation_in_allowed_order"], expected["column_product"], "All eight producer count-certificate products")
    same_numbers(certificate["target_evaluation"], expected["target_product"], "Producer count-certificate target product")
    require(certificate["normalized_count_identity"] == "n117+n190+n379=5", "Producer normalized identity description")
    require(producer["row_rank"] == result["row_rank"] and producer["augmented_rank"] == result["augmented_rank"] and producer["affine_dimension"] == 3, "Producer complete affine dimension")
    require(producer["pivot_deletion_index"] == [ALLOWED[position] for position in result["pivot_column_index"]] and producer["affine_free_type_order"] == result["affine_free_type_order"], "Producer RREF pivots and chosen affine parameters")
    same_numbers(producer["affine_coefficient_in_allowed_order"], [list(column) for column in zip(*result["affine_direction_in_parameter_order"])], "Full producer affine coefficient matrix")
    # The producer's auxiliary left-transform is not used as evidence. The
    # frozen core computes the full RREF independently and compares it above.

    capacity = result["capacity_certificate"]
    require(producer["global_capacity"] == {"n117": 2, "n190_per_axis_sign": 2, "n190": 4, "n379_per_axis_sign": 1, "n379": 2}, "All producer global capacities")
    require(producer["coexistence_117_190"] == {
        "P13_saturated_entry": capacity["pair117_190"]["P13_inner_product"],
        "P13_vector_ratio_190_to_117": capacity["pair117_190"]["forced_vector_ratio"],
        "n117_cap": capacity["pair117_190"]["coexistence_capacity_type117"],
        "n190_cap": capacity["saturated_type190_P11_block"]["coexistence_capacity_type190"],
        "weighted_P11_block_I_J_epsilon_coefficients": [capacity["saturated_type190_P11_block"][key] for key in ("identity_coefficient", "all_ones_coefficient", "sign_outer_product_coefficient")],
        "ones_form_nonpositive_square_coefficient": "-1/2",
        "first_forbidden_integer_size": 3,
    }, "Full producer saturation and remaining-P11 block certificate")
    require(producer["coexistence_190_379"] == {"every_cross_pair_has_opposite_axis_sign": True, "n190_cap": capacity["pair190_379"]["coexistence_capacity_type190"], "n379_cap": capacity["pair190_379"]["coexistence_capacity_type379"]}, "Full producer opposite-sign coexistence certificate")

    # These are data records for the fixed scalar cases already proved in
    # capacities(), not new pair kernels or assignments to coordinates.
    scalar_data = [
        ([117, 117], 1, -1, "19/7", "-26/7", "256/49", False),
        ([117, 117], 1, 1, "19/7", "-12/7", "256/49", True),
        ([190, 190], 1, -1, "17/7", "-24/7", "324/49", False),
        ([190, 190], 1, 1, "17/7", "-10/7", "324/49", True),
        ([379, 379], 1, -1, "27/7", "-34/7", "64/49", False),
        ([379, 379], 1, 1, "27/7", "-20/7", "64/49", False),
        ([117, 190], 0, -1, "15/7", "-22/7", "64/49", False),
        ([117, 190], 0, 1, "15/7", "-8/7", "64/49", True),
        ([190, 379], 1, -1, "19/7", "-26/7", "32/49", False),
        ([190, 379], 1, 1, "19/7", "-12/7", "32/49", False),
        ([190, 379], -1, -1, "5/7", "-12/7", "32/49", False),
        ([190, 379], -1, 1, "5/7", "2/7", "32/49", True),
    ]
    scalar_keys = ["type_pair", "axis_sign_product", "Seidel_entry", "known_center", "residual", "squared_Cauchy_Schwarz_bound", "passes"]
    require(producer["fixed_pair_scalar_check"] == [dict(zip(scalar_keys, row)) for row in scalar_data], "Every producer fixed pair scalar record")
    conditional_data = [(1, -1, "-4", False), (-1, -1, "-3", False), (1, 1, "-2", True), (-1, 1, "-1", True)]
    conditional_expected = [{"type_pair": [190, 190], "assumption": "types117and190_both_occur", "axis_sign_product": sign, "Seidel_entry": entry, "weighted_P11_residual": residual, "squared_Cauchy_Schwarz_bound": "4", "passes": passes} for sign, entry, residual, passes in conditional_data]
    require(producer["conditional_type190_scalar_check"] == conditional_expected, "Every producer fixed conditional-P11 scalar record")
    require(producer["exhaustive_occurrence_case_bound"] == [dict(condition=condition, upper_bound=bound) for condition, bound in zip(["f=0", "f>0,h>0", "f>0,d=h=0", "d>0,f>0,h=0"], capacity["case_upper_bound"])], "Every producer exhaustive occurrence case")
    same_numbers(producer["required_special_count"], expected["required_total_type117_type190_type379"], "Producer required count five")
    require(producer["maximum_special_count_from_projectors"] == capacity["maximum_total_type117_type190_type379"], "Producer global capacity four")
    result["complete_frozen_producer_output_compared"] = True
    result["producer_auxiliary_left_transform_used_as_evidence"] = False


def main():
    output = BASE / (PREFIX + "_audit.json")
    require(not output.exists(), "Audit output already exists; no rerun authorized")
    report = {
        "source_id": 80,
        "audit_complete": False,
        "assessment_complete": False,
        "parent_excluded": False,
        "status": "incomplete",
        "budget_whole_process_cpu_seconds": 2,
        "working_cpu_deadline_seconds_including_import": 1.5,
        "imports_start_cpu_checkpoint": IMPORT_CHECKPOINT,
    }
    try:
        require(len(sys.argv) == 2 and len(sys.argv[1]) == 64, "Expected frozen producer JSON SHA-256 argument")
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
