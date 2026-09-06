"""Independent bounded arithmetic verifier for the source-12 projector preflight.

Only Python standard-library modules are imported. The producer is read as data,
never imported or replayed. This file is not authorized to run until the sole
production preflight has completed successfully and a separate run is authorized.
"""

import resource
import signal
import time

resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
HARD_CPU_SECONDS = 1.0
WORK_CPU_SECONDS = 0.75


class AuditFailure(Exception):
    pass


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired("independent audit working CPU deadline exceeded")


signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(0.000001, WORK_CPU_SECONDS - time.process_time()))

import hashlib
import json
from fractions import Fraction
from math import comb
from pathlib import Path


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_quadratic_field_no_integer_preflight"
PRODUCTION_SHA256 = "246dee291de1d5ccf1c2cde8ab6a2480d54119501d90b97f41236c6cf0287658"
PRODUCER_SHA256 = "4409d7868de42c38e34d37324bae97bf34e99487cd4faa71d6c742ec3324d847"
ORDINARY = "spectral_deletion_resume_record/e4bcd85fdfe2396a2d3d853ed55081a422dad962f5bed38aa263245692838e57.json"
OLD_PROJECTION = "spectral_low_rank_projection_screen_record/source-12.json"
FIXED = {
    "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    "spectral_resultant_squareclass_profile_audit.json": "6849ac7fd8edaa4ef09ebc785a50592ce1e0fbf09714ca74f8cd53961c8711d9",
    "spectral_quadratic_field_profile.json": "8b9d54ec4ce517de4e17906bd9e2e545db8510792d2c68fc6da64ed094743ce4",
    "spectral_quadratic_field_frame.json": "a4ebd099284b8c711ff8c1a39360dfb738f5ee9f4a5a41b366cd9968469f61c0",
    "spectral_quadratic_field_audit.json": "9f4465bbdd6f21a3b14cc1ca485846180f8d5aebbb49e8ecd79f6cf6d2ef4158",
    ORDINARY: "e1c2e4e0018b3303a63f4e3bfa420108c0ec4aa494ed31561c2acf0a71de1f28",
    OLD_PROJECTION: "e5e42232fde1fa6b70e18279c7d63e3b209da690ae55cbd6babf23d857b2b28f",
    PREFIX + "_theory_audit.md": "203dc2a3a2b12097f97f09585cb919fc822301cac4ae63b45ed872ee9f1462ae",
}
PRODUCER_INPUT = {
    **FIXED,
    "spectral_quadratic_field_frame.py": "d6d6d8c717d4277b404b7ea5c76403595bc680f0c5627d16e1e11aa073181d01",
    "spectral_quadratic_field_profile.py": "776cb4c6daa9b6bf7f3a59c773d1fb360b612b8ce210045bb82ea684079a6554",
    "spectral_quadratic_field.py": "1d7bc916c8f0a4e2f9ed8a6a0a017e969abe2c02ef9fd144adce9379974a462b",
    "spectral_quadratic_field_audit.py": "a09c9285bfe5e4c80c3b2a9b265361a144e18eaed133ca7308304391f47a78ca",
    "spectral_projection_support.json": "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
    "spectral_projection_support_audit.json": "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
}
I = [0, 4, 6, 10, 47]
ALL_TYPES = [0, 4, 6, 10, 25, 47]
IDENTITY = {
    "inherited_branch_index": 0,
    "support_case_index": 1,
    "family": "rank_two",
    "source_file": OLD_PROJECTION,
    "source_sha256": FIXED[OLD_PROJECTION],
    "projection_joint_class_index": 5,
}
Q = Fraction
RAW = {}
USED = {}


def check(condition, label):
    if not condition:
        raise AuditFailure(label)


def read(name, expected=None, parse=True):
    check(not Path(name).is_absolute() and ".." not in Path(name).parts, "relative input path")
    if name not in RAW:
        RAW[name] = (WORK / name).read_bytes()
    digest = hashlib.sha256(RAW[name]).hexdigest()
    if expected is not None:
        check(digest == expected, "input hash: " + name)
    USED[name] = digest
    return json.loads(RAW[name]) if parse else RAW[name]


def source(data):
    match = [row for row in data["candidate"] if row["source_id"] == 12]
    check(len(match) == 1, "unique source-12 record")
    return match[0]


def rational(value):
    check(not isinstance(value, (bool, float)), "exact rational encoding")
    return Q(value)


def vector(value):
    return [rational(entry) for entry in value]


def matrix(value):
    return [vector(row) for row in value]


def trim(poly):
    out = list(poly)
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


def add(first, second):
    out = [Q(0)] * max(len(first), len(second))
    for j, value in enumerate(first):
        out[j] += value
    for j, value in enumerate(second):
        out[j] += value
    return trim(out)


def multiply(first, second):
    out = [Q(0)] * (len(first) + len(second) - 1)
    for i, a in enumerate(first):
        for j, b in enumerate(second):
            out[i + j] += a * b
    return trim(out)


def derivative(poly):
    return [j * poly[j] for j in range(1, len(poly))] or [Q(0)]


def exact_quotient(numerator, denominator):
    residue = trim(numerator)
    quotient = [Q(0)] * (len(numerator) - len(denominator) + 1)
    while len(residue) >= len(denominator) and residue != [0]:
        degree = len(residue) - len(denominator)
        coefficient = residue[-1] / denominator[-1]
        quotient[degree] += coefficient
        for j, value in enumerate(denominator):
            residue[degree + j] -= coefficient * value
        residue = trim(residue)
    check(residue == [0], "exact polynomial divisibility")
    return trim(quotient)


def evaluate(poly, value):
    total = Q(0)
    for coefficient in reversed(poly):
        total = total * value + coefficient
    return total


def affine_binomial(poly, scale, shift):
    out = [Q(0)] * len(poly)
    for degree, coefficient in enumerate(poly):
        for j in range(degree + 1):
            out[j] += coefficient * comb(degree, j) * scale**j * shift**(degree - j)
    return trim(out)


def field_reduce(poly):
    residue = list(poly) + [Q(0)] * max(0, 2 - len(poly))
    while len(residue) > 2:
        coefficient = residue.pop()
        residue[-1] += 23 * coefficient
        residue[-2] -= 118 * coefficient
    return tuple(residue)


def field_multiply(first, second):
    a, b = first
    c, d = second
    return a * c - 118 * b * d, a * d + b * c + 23 * b * d


def field_inverse(value):
    a, b = value
    determinant = a * (a + 23 * b) + 118 * b * b
    check(determinant != 0, "nonzero two-by-two field determinant")
    inverse = ((a + 23 * b) / determinant, -b / determinant)
    check(field_multiply(value, inverse) == (1, 0), "direct field inverse certificate")
    return inverse


def field_trace(value):
    return 2 * value[0] + 23 * value[1]


def field_norm(value):
    a, b = value
    return a * a + 23 * a * b + 118 * b * b


def dot(first, second):
    check(len(first) == len(second), "dot-product dimensions")
    return sum((a * b for a, b in zip(first, second)), Q(0))


def product(first, second):
    check(first and second and len(first[0]) == len(second), "matrix product dimensions")
    width = len(second[0])
    check(all(len(row) == len(first[0]) for row in first), "left rectangular matrix")
    check(all(len(row) == width for row in second), "right rectangular matrix")
    return [[sum((row[k] * second[k][j] for k in range(len(second))), Q(0))
             for j in range(width)] for row in first]


def solve_full_column_rank(coefficients, target):
    width = len(coefficients[0])
    reduced = [list(row) + [value] for row, value in zip(coefficients, target)]
    pivot_row = 0
    pivots = []
    for column in range(width):
        anchor = next((j for j in range(pivot_row, len(reduced)) if reduced[j][column]), None)
        if anchor is None:
            continue
        reduced[pivot_row], reduced[anchor] = reduced[anchor], reduced[pivot_row]
        divisor = reduced[pivot_row][column]
        reduced[pivot_row] = [entry / divisor for entry in reduced[pivot_row]]
        for j in range(len(reduced)):
            if j != pivot_row and reduced[j][column]:
                multiple = reduced[j][column]
                reduced[j] = [a - multiple * b for a, b in zip(reduced[j], reduced[pivot_row])]
        pivots.append(column)
        pivot_row += 1
    check(len(pivots) == width, "complete count matrix rank five")
    check(all(any(row[:width]) or row[-1] == 0 for row in reduced), "count consistency")
    solution = [Q(0)] * width
    for j, pivot in enumerate(pivots):
        solution[pivot] = reduced[j][-1]
    check(all(dot(row, solution) == value for row, value in zip(coefficients, target)), "direct unique count substitution")
    return len(pivots), solution


def reconstruct():
    data = {name: read(name, digest, name.endswith(".json")) for name, digest in FIXED.items()}
    metadata_file = data["spectral_resultant_squareclass_profile.json"]
    metadata_audit = data["spectral_resultant_squareclass_profile_audit.json"]
    check(metadata_file["factor_profile_complete"] and metadata_audit["audit_complete"], "factor metadata audits complete")
    check(metadata_audit["artifact_sha256"]["spectral_resultant_squareclass_profile.json"] == FIXED["spectral_resultant_squareclass_profile.json"], "audited metadata hash")
    metadata = source(metadata_file)
    frame_file = data["spectral_quadratic_field_frame.json"]
    profile_file = data["spectral_quadratic_field_profile.json"]
    audit_file = data["spectral_quadratic_field_audit.json"]
    check(frame_file["assessment_complete"] and profile_file["assessment_complete"], "complete B22 production")
    check(audit_file["audit_complete"] and audit_file["profile_audit_complete"] and audit_file["frame_audit_complete"], "complete B22 independent audit")
    check(audit_file["complete_frozen_incoming_scope_verified"] and audit_file["all_selected_parents_audited"] and audit_file["failure"] is None, "complete incoming audit scope")
    for name in ("spectral_quadratic_field_profile.json", "spectral_quadratic_field_frame.json"):
        check(audit_file["artifact_sha256"][name] == FIXED[name], "B22 artifact hash binding")
    for name in ("spectral_resultant_squareclass_profile.json", ORDINARY, OLD_PROJECTION):
        check(audit_file["verified_profile_input_sha256"][name] == FIXED[name], "B22 profile input binding")
        check(audit_file["verified_frame_input_sha256"][name] == FIXED[name], "B22 frame input binding")
    frame, profile, audit = source(frame_file), source(profile_file), source(audit_file)
    check(frame["complete"] and profile["complete"] and audit["profile_audit"] == audit["frame_audit"] == "pass", "source completion")
    check(audit["inherited_branch_count"] == 1 and audit["support_rejected_branch_count"] == 0, "one complete inherited branch")
    check(audit["joint_leaf_count_before_lp"] == audit["verified_joint_leaf_count"] == 2, "two complete B22 leaves")
    check(audit["inherited_support_rejected_branch"] == [], "no omitted support branch")
    check(len(frame["branch"]) == len(profile["branch"]) == len(audit["verified_inherited_branch"]) == 1, "branch list completeness")
    branch, old_branch = frame["branch"][0], profile["branch"][0]
    check(branch["inherited_projection_identity"] == IDENTITY, "exact inherited projection identity")
    check({key: old_branch[key] for key in IDENTITY} == IDENTITY, "profile branch identity")
    check(branch["before_field_allowed_deletion_index"] == old_branch["allowed_deletion_index"] == ALL_TYPES, "complete incoming type order")
    check(branch["omitted_all_zero_joint_class"] == [], "no omitted zero class")
    check(len(branch["leaf"]) == 2, "two production leaves")
    expected_leaf_identities = []
    for number, allowed, status in ((0, I, "rationally feasible"), (1, [25], "infeasible")):
        leaf = branch["leaf"][number]
        check(leaf["joint_leaf_index"] == number and leaf["field_class_index_by_factor"] == [number], "full leaf identity")
        check(leaf["allowed_deletion_index"] == allowed and leaf["configuration"]["status"] == status, "leaf type order and status")
        expected_leaf_identities.append({"inherited_projection_identity": IDENTITY,
                                         "joint_leaf_index": number,
                                         "field_class_index_by_factor": [number],
                                         "allowed_deletion_index": allowed,
                                         "configuration_status": status})
    check(audit["verified_leaf_identity"] == expected_leaf_identities, "complete audited leaf identity list")
    check(audit["verified_inherited_branch"] == [{"inherited_projection_identity": IDENTITY,
          "before_field_allowed_deletion_index": ALL_TYPES, "omitted_all_zero_joint_class": [],
          "verified_joint_leaf_count": 2, "excluded": False}], "audited incoming branch identity")
    check(frame["retained_union_deletion_index"] == audit["retained_union_deletion_index"] == I, "retained source type list")
    check(len(old_branch["factor_partition"]) == 1, "single quadratic partition")
    partition = old_branch["factor_partition"][0]
    check(partition["zero_deletion_index"] == [], "no zero field types")
    check([entry["allowed_deletion_index"] for entry in partition["class"]] == [I, [25]], "complete field class partition")
    ordinary = data[ORDINARY]
    check(ordinary["complete"] and ordinary["deck_size"] == len(ordinary["deck"]) == 99, "complete original deletion deck")
    check(ordinary["distinct_eigenvalue_count"] == 6 and ordinary["eleven_multiplicity"] == 7, "original spectral multiplicity binding")
    check(ordinary["origin"]["original_source_id"] == 12, "original source identity")
    for entry in (metadata, frame, profile):
        check(entry["ordinary_record_file"] == ORDINARY and entry["ordinary_record_sha256"] == FIXED[ORDINARY], "ordinary record identity and hash")
    old_wrapper = data[OLD_PROJECTION]
    check(old_wrapper["complete"] and old_wrapper["source_id"] == 12, "old projection source identity")
    old_projection = old_wrapper["candidate"]
    check(old_projection["complete"] and old_projection["source_id"] == 12, "old projection candidate identity")
    check(old_projection["joint_class"][5]["allowed_deletion_index"] == ALL_TYPES, "old joint class type binding")

    actual_factors = [(vector(entry["polynomial_descending"])[::-1], entry["multiplicity"]) for entry in metadata["factor"]]
    check(actual_factors == [([Q(-9), Q(1)], 3), ([Q(-13), Q(1)], 6),
                             ([Q(-11), Q(1)], 7), ([Q(118), Q(-23), Q(1)], 1)], "all actual factor multiplicities")
    check(metadata["factor"][3]["simple"] and metadata["factor"][3]["degree"] == 2, "quadratic actual multiplicity one")
    actual_factors = [([Q(5), Q(1)], 41)] + actual_factors
    check(sum((len(factor) - 1) * multiplicity for factor, multiplicity in actual_factors) == 59, "all projector ranks sum to59")
    minimum = [Q(1)]
    for factor, multiplicity in actual_factors:
        minimum = multiply(minimum, factor)
    minimum_derivative = derivative(minimum)
    trace_numerator = [Q(0)]
    for factor, multiplicity in actual_factors:
        summand = multiply(exact_quotient(minimum, factor), derivative(factor))
        trace_numerator = add(trace_numerator, [multiplicity * value for value in summand])
    target = [value / 32 for value in affine_binomial(trace_numerator, Q(2), Q(11))][::-1]
    check(target == vector(ordinary["target"]) == vector(frame["rebuilt_full_ordinary_target_descending"]), "independent full ordinary target")
    for entry in (metadata, frame, profile, old_projection):
        check(minimum[::-1] == vector(entry["minimal_polynomial_descending"]), "independent complete minimum polynomial")
    check(minimum == [Q(-759330), Q(207949), Q(4773), Q(-7258), Q(956), Q(-51), Q(1)], "minimal polynomial hand expansion")

    leaf = branch["leaf"][0]
    factor_frame = leaf["factor_frame"][0]
    check(len(leaf["factor_frame"]) == 1 and factor_frame["factor_position"] == 0 and factor_frame["factor_index_in_metadata"] == 3,
          "exact factor frame identity")
    check(factor_frame["field_class_index"] == 0 and factor_frame["representative_deletion_index"] == 0, "field class reference identity")
    beta = [tuple(vector(factor_frame["beta_ascending"][str(index)])) for index in I]
    check(beta == [(Q(1), Q(0)), (Q(-5, 2), Q(1, 4)), (Q(6), Q(-1, 2)),
                   (Q(9, 2), Q(-1, 4)), (Q(3), Q(0))], "all five bound field amplitudes")
    h = []
    for index in I:
        coefficients = vector(ordinary["deck"][index])
        h.append([32 * value for value in affine_binomial(coefficients[::-1], Q(1, 2), Q(-11, 2))])
    residues = [field_reduce(poly) for poly in h]
    derivative_residue = field_reduce(minimum_derivative)
    check(derivative_residue == tuple(vector(partition["minimal_derivative_mod_factor_ascending"])), "minimal derivative field residue")
    for index, amplitude, residue in zip(I, beta, residues):
        check(residue == tuple(vector(partition["h_mod_factor_ascending"][str(index)])), "deletion field residue")
        check(field_multiply(residues[0], field_multiply(amplitude, amplitude)) == residue, "independent positive field square identity")
        check(tuple(vector(partition["class"][0]["beta_ascending"][str(index)])) == amplitude, "profile/frame amplitude binding")
    weight = field_multiply(residues[0], field_inverse(derivative_residue))
    check(weight == tuple(vector(partition["class"][0]["reference_trace_weight_ascending"])), "independent reference field weight")
    norm = [field_norm(amplitude) for amplitude in beta]
    check(norm == vector(factor_frame["norm_by_allowed_index"]), "all five signed field norms")
    scaled_norm = [4 * entry for entry in norm]
    check(factor_frame["positive_row_scale"] == 4 and scaled_norm == vector(factor_frame["scaled_norm_by_allowed_index"]), "scaled norm row")
    columns = [vector(ordinary["deck"][index]) + [norm_value] for index, norm_value in zip(I, scaled_norm)]
    full_target = target + [Q(0)]
    coefficients = [list(row) for row in zip(*columns)]
    check(columns == matrix(leaf["full_column_by_allowed_index"]) and full_target == vector(leaf["full_target"]), "entire seven-by-five count system")
    rank, counts = solve_full_column_rank(coefficients, full_target)
    check(counts == vector([3, 36, 9, 6, 5]) and all(value.denominator == 1 and value >= 0 for value in counts), "unique nonnegative integral counts")
    check(leaf["configuration"]["witness"] == [[index, int(count)] for index, count in zip(I, counts)], "saved B22 count witness agrees with unique solution")
    singleton = branch["leaf"][1]
    check(matrix(singleton["full_column_by_allowed_index"]) == [vector(ordinary["deck"][25]) + [Q(1)]], "complete singleton leaf column")
    check(vector(singleton["full_target"]) == full_target, "complete singleton leaf target")
    singleton_farkas = vector(singleton["configuration"]["certificate"])
    check(dot(singleton_farkas, vector(singleton["full_column_by_allowed_index"][0])) >= 0,
          "saved singleton Farkas column inequality")
    check(dot(singleton_farkas, full_target) == singleton["configuration"]["margin"] < 0, "saved singleton Farkas negative target")

    weighted_weight = field_multiply((Q(5), Q(1)), weight)
    quadratic_kernel = [[field_trace(field_multiply(weight, field_multiply(a, b))) for b in beta] for a in beta]
    weighted_kernel = [[field_trace(field_multiply(weighted_weight, field_multiply(a, b))) for b in beta] for a in beta]
    diagonal = []
    for poly, row in zip(h, quadratic_kernel):
        item = {str(eigenvalue): evaluate(poly, Q(eigenvalue)) / evaluate(minimum_derivative, Q(eigenvalue))
                for eigenvalue in (-5, 9, 11, 13)}
        index = len(diagonal)
        item["q"] = row[index]
        check(all(value >= 0 for value in item.values()) and sum(item.values()) == 1, "projector diagonal positivity and partition")
        check(14 * item["9"] + 16 * item["11"] + 18 * item["13"] + weighted_kernel[index][index] == 5,
              "weighted spectral diagonal identity")
        diagonal.append(item)
    traces = {key: sum((count * item[key] for count, item in zip(counts, diagonal)), Q(0))
              for key in ("-5", "9", "11", "13", "q")}
    check(traces == {"-5": 41, "9": 3, "11": 7, "13": 6, "q": 2}, "all actual projector trace ranks")
    check(evaluate(h[4], Q(9)) == evaluate(h[4], Q(13)) == 0 and evaluate(h[4], Q(11)) == 160, "type47 original deletion evaluations")
    check(evaluate(minimum_derivative, Q(11)) == 896 and diagonal[4]["11"] == Q(5, 28), "type47 true-rank projector diagonal")
    check(weighted_kernel[4][4] == Q(15, 7), "type47 constant weighted quadratic kernel")
    residual_diagonal = 5 - weighted_kernel[4][4]
    residual_off_upper = 1 - weighted_kernel[4][4]
    capacity = counts[4] * residual_diagonal + counts[4] * (counts[4] - 1) * residual_off_upper
    check(residual_diagonal == Q(20, 7) and residual_off_upper == Q(-8, 7) and capacity == Q(-60, 7) < 0,
          "negative type47 residual capacity")
    return {"leaf_identity": expected_leaf_identities, "minimum": minimum, "minimum_derivative": minimum_derivative,
            "ordinary_target": target, "h": h, "residue": residues, "beta": beta, "weight": weight,
            "norm": norm, "columns": columns, "coefficients": coefficients, "target": full_target,
            "rank": rank, "counts": counts, "quadratic_kernel": quadratic_kernel,
            "weighted_kernel": weighted_kernel, "diagonal": diagonal, "traces": traces,
            "residual_diagonal": residual_diagonal, "residual_off_upper": residual_off_upper,
            "capacity": capacity}


def verify_production(production, rebuilt):
    check(production["source_id"] == 12 and production["assessment_complete"] and production["parent_excluded"], "successful source12 production")
    check(production["failure"] is None and not production["independent_audit_complete"], "production execution status")
    check(production["budget_whole_process_cpu_seconds"] == 1 and production["working_cpu_deadline_seconds_including_import"] == 0.75,
          "authorized producer CPU limits")
    check(0 <= production["elapsed_cpu_seconds_including_import_before_output"] < 0.75, "producer completed within working deadline")
    for flag in ("new_square_decisions_run", "integer_or_polynomial_factorization_run", "linear_programs_run",
                 "count_vector_enumeration_run", "sign_assignment_search_run", "other_parent_arithmetic_run"):
        check(production[flag] is False, "producer forbidden-operation flag: " + flag)
    check(production["input_sha256"] == PRODUCER_INPUT, "complete fourteen-file producer input binding")
    for name, digest in PRODUCER_INPUT.items():
        read(name, digest, parse=False)
    check(production["producer_sha256"] == PRODUCER_SHA256, "frozen successfully executed producer source")
    read(PREFIX + ".py", PRODUCER_SHA256, parse=False)
    check(production["inherited_projection_identity"] == IDENTITY and production["inherited_leaf_identity"] == rebuilt["leaf_identity"],
          "production complete inherited leaf identities")
    check(production["complete_incoming_coverage_verified"] is True and production["earlier_rejected_leaf_inherited_without_replay"] == [1],
          "production complete incoming coverage")
    check(production["allowed_deletion_index"] == I and production["ordinary_record_file"] == ORDINARY, "production ordinary source and type order")
    expected_factors = [([1, 5], 41), ([1, -9], 3), ([1, -13], 6), ([1, -11], 7), ([1, -23, 118], 1)]
    check(len(production["characteristic_factor"]) == len(expected_factors), "complete production characteristic factor list")
    for entry, (factor, rank) in zip(production["characteristic_factor"], expected_factors):
        check(vector(entry["polynomial_descending"]) == vector(factor) and entry["multiplicity"] == rank, "production true characteristic multiplicity")
    check(vector(production["minimal_polynomial_descending"]) == rebuilt["minimum"][::-1], "production complete minimum polynomial")
    check(vector(production["rebuilt_full_ordinary_target"]) == rebuilt["ordinary_target"], "production six-row ordinary target")
    check(matrix(production["full_column_by_allowed_index"]) == rebuilt["columns"] and vector(production["full_target"]) == rebuilt["target"],
          "production complete seven-by-five count system")
    check(production["coefficient_rank"] == production["augmented_rank"] == rebuilt["rank"] == 5 and production["affine_dimension"] == 0,
          "production count rank and affine dimension")
    check(vector(production["unique_count_by_allowed_index"]) == rebuilt["counts"], "production unique count vector")
    left_inverse = matrix(production["count_left_inverse"])
    check(len(left_inverse) == 5 and all(len(row) == 7 for row in left_inverse), "saved five-by-seven left inverse")
    unit5 = [[Q(i == j) for j in range(5)] for i in range(5)]
    check(product(left_inverse, rebuilt["coefficients"]) == unit5, "independent direct left-inverse multiplication")
    check([dot(row, rebuilt["target"]) for row in left_inverse] == rebuilt["counts"], "left inverse count extraction")
    direct_multiplier = vector(production["type47_count_multiplier"])
    check([dot(direct_multiplier, column) for column in rebuilt["columns"]] == vector([0, 0, 0, 0, 1]), "direct type47 extracting multiplier")
    check(dot(direct_multiplier, rebuilt["target"]) == rebuilt["counts"][4], "direct type47 forced count")
    augmented = [row + [value] for row, value in zip(rebuilt["coefficients"], rebuilt["target"])]
    left_transform = matrix(production["rref_left_transform"])
    check(len(left_transform) == 7 and all(len(row) == 7 for row in left_transform), "saved seven-by-seven row transformation")
    expected_reduced = [row + [count] for row, count in zip(unit5, rebuilt["counts"])] + [[Q(0)] * 6 for _ in range(2)]
    check(matrix(production["rref_augmented_matrix"]) == expected_reduced, "full saved reduced augmented matrix")
    check(product(left_transform, augmented) == expected_reduced, "saved row-transform multiplication")
    check(left_transform[:5] == left_inverse, "left-inverse and row-transform consistency")
    check(solve_full_column_rank(left_transform, [Q(0)] * 7)[0] == 7, "saved row transform invertibility")

    check(set(production["ordinary_polynomial_descending"]) == set(map(str, I)), "complete original polynomial type keys")
    check(set(production["h_ascending"]) == set(map(str, I)) and set(production["beta_ascending"]) == set(map(str, I)), "complete h and beta type keys")
    for position, index in enumerate(I):
        check(vector(production["ordinary_polynomial_descending"][str(index)]) == rebuilt["columns"][position][:-1], "bound original deletion polynomial")
        check(vector(production["h_ascending"][str(index)]) == rebuilt["h"][position], "independent binomial deletion transform")
        check(tuple(vector(production["beta_ascending"][str(index)])) == rebuilt["beta"][position], "production field amplitudes")
    check(tuple(vector(production["h_reference_mod_q"])) == rebuilt["residue"][0], "production reference field residue")
    check(tuple(vector(production["minimal_derivative_mod_q"])) == field_reduce(rebuilt["minimum_derivative"]), "production complete derivative field residue")
    check(tuple(vector(production["w_ascending"])) == rebuilt["weight"], "production field weight from direct inverse")
    powers = [(Q(1), Q(0)), (Q(0), Q(1)), (Q(-118), Q(23))]
    weighted_weight = field_multiply((Q(5), Q(1)), rebuilt["weight"])
    trace_matrix = [[field_trace(field_multiply(rebuilt["weight"], powers[a + b])) for b in range(2)] for a in range(2)]
    weighted_trace_matrix = [[field_trace(field_multiply(weighted_weight, powers[a + b])) for b in range(2)] for a in range(2)]
    coefficient_gram = [[sum((count * beta[a] * beta[b] for count, beta in zip(rebuilt["counts"], rebuilt["beta"])), Q(0))
                         for b in range(2)] for a in range(2)]
    check(matrix(production["trace_matrix"]) == trace_matrix, "independent quadratic trace matrix")
    check(matrix(production["weighted_trace_matrix"]) == weighted_trace_matrix, "independent weighted quadratic trace matrix")
    check(matrix(production["count_coefficient_gram"]) == coefficient_gram, "independent count coefficient Gram matrix")
    check(product(trace_matrix, coefficient_gram) == [[1, 0], [0, 1]], "full quadratic frame normalization")
    expected_pairs = [(a, b) for a in range(5) for b in range(a, 5)]
    check(len(production["unordered_type_kernel"]) == len(expected_pairs) == 15, "complete fifteen unordered kernels")
    for entry, (a, b) in zip(production["unordered_type_kernel"], expected_pairs):
        check(entry["deletion_index"] == [I[a], I[b]], "unique ordered kernel type-pair identity")
        check(rational(entry["quadratic_projector"]) == rebuilt["quadratic_kernel"][a][b], "independent quadratic kernel pair")
        check(rational(entry["weighted_quadratic_projector"]) == rebuilt["weighted_kernel"][a][b], "independent weighted quadratic kernel pair")
    check(production["rational_projector_rank"] == {"-5": 41, "9": 3, "11": 7, "13": 6}, "production true rational projector ranks")
    check(set(production["minimal_derivative_at_rational_eigenvalue"]) == {"-5", "9", "11", "13"}, "complete rational derivative keys")
    for eigenvalue in (-5, 9, 11, 13):
        check(rational(production["minimal_derivative_at_rational_eigenvalue"][str(eigenvalue)]) == evaluate(rebuilt["minimum_derivative"], Q(eigenvalue)),
              "independent complete minimal derivative at rational eigenvalue")
    check(set(production["rational_projector_diagonal_by_type"]) == set(map(str, I)), "complete projector diagonal type keys")
    for position, index in enumerate(I):
        actual = production["rational_projector_diagonal_by_type"][str(index)]
        expected = {key: value for key, value in rebuilt["diagonal"][position].items() if key != "q"}
        check({key: rational(value) for key, value in actual.items()} == expected, "all rational projector diagonals by type")

    certificate = production["capacity_certificate"]
    check(certificate["deletion_index"] == 47 and rational(certificate["forced_count"]) == rebuilt["counts"][4], "capacity type and forced count")
    check(certificate["maximum_integer_count"] == 3 and certificate["zero_projector_eigenvalue"] == [9, 13], "capacity integer threshold and zero projectors")
    check(rational(certificate["weighted_quadratic_block_value"]) == rebuilt["weighted_kernel"][4][4], "capacity constant weighted block")
    check(certificate["residual_projector_coefficient"] == {"9": 14, "11": 16, "13": 18}, "positive residual spectral coefficients")
    check(rational(certificate["residual_diagonal"]) == rebuilt["residual_diagonal"], "capacity residual diagonal")
    check(rational(certificate["residual_off_diagonal_upper"]) == rebuilt["residual_off_upper"], "capacity residual off-diagonal bound")
    check(rational(certificate["all_ones_quadratic_form_upper_at_forced_count"]) == rebuilt["capacity"] < 0, "negative all-ones capacity certificate")
    threshold = 1 - rebuilt["residual_diagonal"] / rebuilt["residual_off_upper"]
    check(3 <= threshold < 4 and rebuilt["counts"][4] > threshold, "independent maximum integer type capacity")
    check(certificate["common_field_switch_only"] is True and certificate["rational_projector_sign_parametrization_used"] is False,
          "common conjugate switch without rational rank-one assumption")


def encoded(value):
    if isinstance(value, Q):
        return str(value)
    if isinstance(value, dict):
        return {key: encoded(entry) for key, entry in value.items()}
    if isinstance(value, (list, tuple)):
        return [encoded(entry) for entry in value]
    return value


def main():
    result = {
        "scope": "Independent arithmetic verification of only source12 and its two inherited B22 leaves",
        "audit_complete": False, "source_id": 12, "parent_excluded": False,
        "failure": None, "input_sha256": USED,
        "budget_whole_process_cpu_seconds": HARD_CPU_SECONDS,
        "working_cpu_deadline_seconds_including_import": WORK_CPU_SECONDS,
        "imports_producer_or_old_auditor": False, "standard_library_only": True,
        "new_square_decisions_run": False, "integer_or_polynomial_factorization_run": False,
        "linear_programs_run": False, "count_enumeration_run": False, "sign_enumeration_run": False,
    }
    try:
        rebuilt = reconstruct()
        production = read(PREFIX + ".json", PRODUCTION_SHA256)
        verify_production(production, rebuilt)
        result.update({"audit_complete": True, "audit": "pass", "parent_excluded": True,
                       "complete_incoming_coverage_verified": True,
                       "source_file": PREFIX + ".json", "source_sha256": USED[PREFIX + ".json"],
                       "producer_sha256": USED[PREFIX + ".py"],
                       "verified_producer_input_sha256": production["input_sha256"],
                       "artifact_sha256": {PREFIX + ".json": USED[PREFIX + ".json"],
                                           PREFIX + ".py": USED[PREFIX + ".py"]},
                       "verified_leaf_count": 2, "verified_retained_leaf_count": 1,
                       "verified_field_square_identity_count": 5,
                       "verified_weighted_quadratic_unordered_pair_count": 15,
                       "verified_projector_diagonal_type_count": 5,
                       "full_count_matrix_shape": [7, 5], "full_count_matrix_rank": rebuilt["rank"],
                       "unique_count_by_allowed_index": rebuilt["counts"],
                       "projector_trace_by_factor": rebuilt["traces"],
                       "capacity_upper_bound": rebuilt["capacity"],
                       "verified_leaf_identity": rebuilt["leaf_identity"]})
    except BaseException as error:
        result["failure"] = type(error).__name__ + ": " + str(error)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        result["checker_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        result["whole_process_cpu_seconds_before_final_output"] = time.process_time()
        result["peak_rss_bytes"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        (WORK / (PREFIX + "_numeric_audit.json")).write_text(json.dumps(encoded(result), indent=2) + "\n")
        print(json.dumps({"audit_complete": result["audit_complete"], "parent_excluded": result["parent_excluded"],
                          "failure": result["failure"],
                          "cpu_seconds_including_import_before_output": result["whole_process_cpu_seconds_before_final_output"],
                          "cpu_seconds_including_import_and_output": time.process_time()}))
    return 0 if result["audit_complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
