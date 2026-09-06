"""Independent scalar verification of the source-334 Seidel border certificate.

Preparation alone does not authorize execution. Run only after the separate
fresh instruction for the sole independent arithmetic audit. No producer,
helper, earlier audit, classification, or search is imported or replayed.
"""

import resource
import signal
import time

resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
CPU_HARD = 1.0
CPU_WORK = 0.75


class AuditFailure(Exception):
    pass


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired("source334 independent arithmetic working deadline")


signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(0.000001, CPU_WORK - time.process_time()))

import hashlib
import json
from fractions import Fraction as F
from math import comb
from pathlib import Path


WORK = Path(__file__).resolve().parent
UNIT = WORK.parent
PREFIX = "spectral_quadratic_field_no_integer_preflight_source334"
PRODUCER_SHA256 = "f15d120892f51d85af8cbacb60bac19b9e889bbf8c438a59bee61a9566b7663c"
PRODUCTION_SHA256 = "f707bb002d1f8aa3f6ca3fc977999d78804a4d0ce449e7b60a24e336716e755b"
ORDINARY = "spectral_deletion_resume_record/c3472fc4d57aa3e11fc787a82e0450986c1804e91bad4e985983d393e2d34b45.json"
OLD_PROJECTION = "spectral_low_rank_projection_screen_record/source-334.json"
PROOF_FIXED = {
    "regularization.md": "a1121e44f4a3065e67db375af2ee920f5f4cc7c9ae67672b8bbe72b08814486c",
    "regularization-cycle.md": "d652fcbc51619c54b768617e1574c9a2d7ec366d62e367715914be1d7140ab5c",
    "regularization-audit.md": "5b86e0aa762b7db80df9c81a4d126a586f56df0af5554af37e41a972eda4e1d1",
    "regularization-support-audit.md": "134e3a416b13da0d4e838d35c703499ca551a57e0a39a99ab6e11d6f12336653",
    "../output/upper-bound.md": "277f611f4195cbc7621257657c830ae647c453489d52123e427b655d079d5881",
}
FIXED = {
    **PROOF_FIXED,
    PREFIX + "_theory_audit.md": "a7e5e11324bf67c4eb786140ad71df5f6ff034cda76812e6e1e6b45e16226986",
    "spectral_quadratic_field_profile.json": "8b9d54ec4ce517de4e17906bd9e2e545db8510792d2c68fc6da64ed094743ce4",
    "spectral_quadratic_field_frame.json": "a4ebd099284b8c711ff8c1a39360dfb738f5ee9f4a5a41b366cd9968469f61c0",
    "spectral_quadratic_field_audit.json": "9f4465bbdd6f21a3b14cc1ca485846180f8d5aebbb49e8ecd79f6cf6d2ef4158",
    "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    "spectral_resultant_squareclass_profile_audit.json": "6849ac7fd8edaa4ef09ebc785a50592ce1e0fbf09714ca74f8cd53961c8711d9",
    ORDINARY: "ad944d0d9e850753b3b099bba8cf1f51bd7d8f4b72e0e792473cae0b9edd3d31",
    OLD_PROJECTION: "7719d2808d14b86fa7b83d5e1f396b23d9a2dd28d10833aca0247025b72199e8",
}
ANALYTIC_PROOF = {name: digest for name, digest in PROOF_FIXED.items() if name != "../output/upper-bound.md"}
PRODUCER_INPUT = {
    **{name: digest for name, digest in FIXED.items() if name != "../output/upper-bound.md"},
    "spectral_quadratic_field_frame.py": "d6d6d8c717d4277b404b7ea5c76403595bc680f0c5627d16e1e11aa073181d01",
    "spectral_quadratic_field_profile.py": "776cb4c6daa9b6bf7f3a59c773d1fb360b612b8ce210045bb82ea684079a6554",
    "spectral_quadratic_field.py": "1d7bc916c8f0a4e2f9ed8a6a0a017e969abe2c02ef9fd144adce9379974a462b",
    "spectral_quadratic_field_audit.py": "a09c9285bfe5e4c80c3b2a9b265361a144e18eaed133ca7308304391f47a78ca",
    "spectral_projection_support.json": "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
    "spectral_projection_support_audit.json": "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
}
ALLOWED = [0, 2, 3, 16]
IDENTITY = {
    "inherited_branch_index": 0,
    "support_case_index": 1,
    "family": "rank_two",
    "source_file": OLD_PROJECTION,
    "source_sha256": FIXED[OLD_PROJECTION],
    "projection_joint_class_index": 1,
}
LEAF_IDENTITY = {
    "inherited_projection_identity": IDENTITY,
    "joint_leaf_index": 0,
    "field_class_index_by_factor": [0],
    "allowed_deletion_index": ALLOWED,
    "configuration_status": "rationally feasible",
}
RAW = {}
USED = {}


def require(condition, label):
    if not condition:
        raise AuditFailure(label)


def read_file(name, expected=None, parse=True):
    path = (WORK / name).resolve()
    path.relative_to(UNIT)
    if name not in RAW:
        RAW[name] = path.read_bytes()
    digest = hashlib.sha256(RAW[name]).hexdigest()
    require(expected is None or digest == expected, "input hash: " + name)
    USED[name] = digest
    return json.loads(RAW[name]) if parse else RAW[name]


def row334(document):
    found = [row for row in document["candidate"] if row["source_id"] == 334]
    require(len(found) == 1, "exactly one source334 record")
    return found[0]


def frac(value):
    require(not isinstance(value, (bool, float)), "exact rational encoding")
    return F(value)


def vec(values):
    return [frac(value) for value in values]


def mat(rows):
    return [vec(row) for row in rows]


def clean(poly):
    value = list(poly)
    while len(value) > 1 and value[-1] == 0:
        value.pop()
    return value


def poly_add(first, second):
    result = [F(0)] * max(len(first), len(second))
    for j, coefficient in enumerate(first):
        result[j] += coefficient
    for j, coefficient in enumerate(second):
        result[j] += coefficient
    return clean(result)


def poly_mul(first, second):
    result = [F(0)] * (len(first) + len(second) - 1)
    for i, left in enumerate(first):
        for j, right in enumerate(second):
            result[i + j] += left * right
    return clean(result)


def poly_derivative(poly):
    return [degree * poly[degree] for degree in range(1, len(poly))] or [F(0)]


def poly_divide_exact(numerator, denominator):
    residue = clean(numerator)
    quotient = [F(0)] * (len(numerator) - len(denominator) + 1)
    while len(residue) >= len(denominator) and residue != [0]:
        offset = len(residue) - len(denominator)
        leading = residue[-1] / denominator[-1]
        quotient[offset] += leading
        for j, value in enumerate(denominator):
            residue[offset + j] -= leading * value
        residue = clean(residue)
    require(residue == [0], "exact polynomial quotient")
    return clean(quotient)


def binomial_transform(poly, slope, shift):
    result = [F(0)] * len(poly)
    for degree, coefficient in enumerate(poly):
        for j in range(degree + 1):
            result[j] += coefficient * comb(degree, j) * slope**j * shift**(degree - j)
    return clean(result)


def field_reduce(poly):
    residue = list(poly) + [F(0)] * max(0, 2 - len(poly))
    while len(residue) > 2:
        leading = residue.pop()
        residue[-1] += 21 * leading
        residue[-2] -= 94 * leading
    return tuple(residue)


def field_product(first, second):
    a, b = first
    c, d = second
    return a * c - 94 * b * d, a * d + b * c + 21 * b * d


def field_inverse(value):
    a, b = value
    determinant = a * (a + 21 * b) + 94 * b * b
    require(determinant != 0, "nonzero quadratic multiplication determinant")
    inverse = ((a + 21 * b) / determinant, -b / determinant)
    require(field_product(value, inverse) == (1, 0), "direct two-by-two field inverse")
    return inverse


def signed_norm(value):
    a, b = value
    return a * a + 21 * a * b + 94 * b * b


def dot(first, second):
    require(len(first) == len(second), "scalar product dimensions")
    return sum((a * b for a, b in zip(first, second)), F(0))


def matrix_product(first, second):
    require(first and second and len(first[0]) == len(second), "matrix product dimensions")
    width = len(second[0])
    require(all(len(row) == len(first[0]) for row in first), "left matrix rectangular")
    require(all(len(row) == width for row in second), "right matrix rectangular")
    return [[sum((row[k] * second[k][j] for k in range(len(second))), F(0))
             for j in range(width)] for row in first]


def independent_solution(coefficients, target):
    width = len(coefficients[0])
    rows = [list(row) + [value] for row, value in zip(coefficients, target)]
    next_row = 0
    pivots = []
    for column in range(width):
        anchor = next((r for r in range(next_row, len(rows)) if rows[r][column] != 0), None)
        if anchor is None:
            continue
        rows[anchor], rows[next_row] = rows[next_row], rows[anchor]
        divisor = rows[next_row][column]
        rows[next_row] = [entry / divisor for entry in rows[next_row]]
        for r in range(len(rows)):
            if r != next_row and rows[r][column] != 0:
                coefficient = rows[r][column]
                rows[r] = [a - coefficient * b for a, b in zip(rows[r], rows[next_row])]
        pivots.append(column)
        next_row += 1
    require(len(pivots) == width, "full independent coefficient rank")
    require(all(any(row[:width]) or row[-1] == 0 for row in rows), "full augmented consistency")
    solution = [F(0)] * width
    for r, column in enumerate(pivots):
        solution[column] = rows[r][-1]
    require([dot(row, solution) for row in coefficients] == target, "direct independent count substitution")
    return len(pivots), solution


def reconstruct():
    documents = {name: read_file(name, digest, name.endswith(".json")) for name, digest in FIXED.items()}
    frame_file = documents["spectral_quadratic_field_frame.json"]
    profile_file = documents["spectral_quadratic_field_profile.json"]
    audit_file = documents["spectral_quadratic_field_audit.json"]
    require(frame_file["assessment_complete"] and profile_file["assessment_complete"], "complete frozen B22 production")
    require(audit_file["audit_complete"] and audit_file["profile_audit_complete"] and audit_file["frame_audit_complete"], "complete frozen B22 audit")
    require(audit_file["complete_frozen_incoming_scope_verified"] and audit_file["all_selected_parents_audited"] and audit_file["failure"] is None,
            "complete frozen incoming scope")
    for name in ("spectral_quadratic_field_profile.json", "spectral_quadratic_field_frame.json"):
        require(audit_file["artifact_sha256"][name] == FIXED[name], "B22 artifact digest binding")
    for name in ("spectral_resultant_squareclass_profile.json", ORDINARY, OLD_PROJECTION):
        require(audit_file["verified_profile_input_sha256"][name] == audit_file["verified_frame_input_sha256"][name] == FIXED[name],
                "B22 source input digest binding")
    frame, profile, audit = row334(frame_file), row334(profile_file), row334(audit_file)
    require(frame["complete"] and profile["complete"] and not frame["excluded"], "complete retained source334")
    require(audit["profile_audit"] == audit["frame_audit"] == "pass", "source334 profile/frame audited")
    require(audit["inherited_branch_count"] == 1 and audit["support_rejected_branch_count"] == 0, "sole inherited branch with no rejection omission")
    require(audit["joint_leaf_count_before_lp"] == audit["verified_joint_leaf_count"] == 1, "sole complete field leaf")
    require(audit["inherited_support_rejected_branch"] == profile["support_rejected_branch"] == [], "no missing support branch")
    require(len(frame["branch"]) == len(profile["branch"]) == 1, "complete branch lists")
    branch, profile_branch = frame["branch"][0], profile["branch"][0]
    require(branch["inherited_projection_identity"] == IDENTITY, "full inherited projection identity")
    require({key: profile_branch[key] for key in IDENTITY} == IDENTITY, "profile inherited identity")
    require(branch["before_field_allowed_deletion_index"] == profile_branch["allowed_deletion_index"] == ALLOWED, "complete allowed domain before field")
    require(branch["omitted_all_zero_joint_class"] == [], "no omitted all-zero class")
    require(len(branch["leaf"]) == 1, "exactly one retained production leaf")
    leaf = branch["leaf"][0]
    require(leaf["joint_leaf_index"] == 0 and leaf["field_class_index_by_factor"] == [0], "joint leaf identity")
    require(leaf["allowed_deletion_index"] == ALLOWED and leaf["configuration"]["status"] == "rationally feasible", "leaf complete type order and status")
    require(audit["verified_leaf_identity"] == [LEAF_IDENTITY], "complete audited leaf identity")
    expected_branch = {"inherited_projection_identity": IDENTITY, "before_field_allowed_deletion_index": ALLOWED,
                       "omitted_all_zero_joint_class": [], "verified_joint_leaf_count": 1, "excluded": False}
    require(audit["verified_inherited_branch"] == [expected_branch], "complete audited branch identity")
    require(frame["retained_union_deletion_index"] == audit["retained_union_deletion_index"] == ALLOWED, "retained type16 remains included")
    require(len(profile_branch["factor_partition"]) == 1, "single quadratic partition")
    partition = profile_branch["factor_partition"][0]
    require(partition["zero_deletion_index"] == [] and len(partition["class"]) == 1, "complete nonzero field class")
    require(partition["class"][0]["allowed_deletion_index"] == ALLOWED, "full field class type list")
    factor_profile = documents["spectral_resultant_squareclass_profile.json"]
    factor_audit = documents["spectral_resultant_squareclass_profile_audit.json"]
    require(factor_profile["factor_profile_complete"] and factor_audit["audit_complete"], "actual factor metadata audited")
    require(factor_audit["artifact_sha256"]["spectral_resultant_squareclass_profile.json"] == FIXED["spectral_resultant_squareclass_profile.json"],
            "actual factor metadata hash")
    metadata = row334(factor_profile)
    ordinary = documents[ORDINARY]
    require(ordinary["complete"] and ordinary["deck_size"] == len(ordinary["deck"]) == 21, "complete original ordinary deck")
    require(ordinary["distinct_eigenvalue_count"] == 5 and ordinary["eleven_multiplicity"] == 14, "original multiplicity binding")
    require(ordinary["origin"]["original_source_id"] == 334, "original ordinary source identity")
    for entry in (metadata, frame, profile):
        require(entry["ordinary_record_file"] == ORDINARY and entry["ordinary_record_sha256"] == FIXED[ORDINARY], "ordinary source/digest binding")
    old_wrapper = documents[OLD_PROJECTION]
    require(old_wrapper["complete"] and old_wrapper["source_id"] == 334, "old projection wrapper identity")
    old_projection = old_wrapper["candidate"]
    require(old_projection["complete"] and old_projection["source_id"] == 334, "old projection candidate identity")
    require(old_projection["joint_class"][1]["allowed_deletion_index"] == ALLOWED, "old joint class full allowed domain")

    metadata_factors = [(vec(entry["polynomial_descending"])[::-1], entry["multiplicity"]) for entry in metadata["factor"]]
    require(metadata_factors == [([F(-15), F(1)], 2), ([F(-11), F(1)], 14), ([F(94), F(-21), F(1)], 1)],
            "actual rational and quadratic characteristic multiplicities")
    require(metadata["factor"][2]["simple"] and metadata["factor"][2]["degree"] == 2, "actual simple quadratic factor")
    factors = [([F(5), F(1)], 41)] + metadata_factors
    require(sum((len(factor) - 1) * count for factor, count in factors) == 59, "complete characteristic degree59")
    minimum = [F(1)]
    for factor, count in factors:
        minimum = poly_mul(minimum, factor)
    derivative = poly_derivative(minimum)
    trace_numerator = [F(0)]
    for factor, count in factors:
        summand = poly_mul(poly_divide_exact(minimum, factor), poly_derivative(factor))
        trace_numerator = poly_add(trace_numerator, [count * value for value in summand])
    target = [entry / 16 for entry in binomial_transform(trace_numerator, F(2), F(11))][::-1]
    require(target == vec(ordinary["target"]) == vec(frame["rebuilt_full_ordinary_target_descending"]), "independent five-row trace target")
    for entry in (metadata, frame, profile, old_projection):
        require(minimum[::-1] == vec(entry["minimal_polynomial_descending"]), "independent complete minimum polynomial")
    require(minimum == vec([77550, -14035, -1884, 570, -42, 1]), "hand minimal polynomial expansion")
    require(len(leaf["factor_frame"]) == 1, "single factor frame")
    factor_frame = leaf["factor_frame"][0]
    require(factor_frame["factor_position"] == 0 and factor_frame["factor_index_in_metadata"] == 2, "factor frame metadata identity")
    require(factor_frame["field_class_index"] == 0 and factor_frame["representative_deletion_index"] == 0, "quadratic class reference")
    require(factor_frame["factor_polynomial_descending"] == [1, -21, 94], "exact quadratic factor")
    beta = [tuple(vec(factor_frame["beta_ascending"][str(index)])) for index in ALLOWED]
    require(beta == [(F(1), F(0)), (F(7, 2), F(-1, 4)), (F(6), F(-1, 2)), (F(8), F(-1, 2))], "all four frozen amplitudes")
    h = [[16 * value for value in binomial_transform(vec(ordinary["deck"][index])[::-1], F(1, 2), F(-11, 2))] for index in ALLOWED]
    residues = [field_reduce(poly) for poly in h]
    require(h[0] == vec([8715, -3926, 628, -42, 1]), "independent original h0 expansion")
    require(residues == [(F(-27), F(1)), (F(-131), F(9)), (F(-267), F(17)), (F(-835), F(57))], "all four independently reduced deletion numerators")
    for index, residue, amplitude in zip(ALLOWED, residues, beta):
        require(residue == tuple(vec(partition["h_mod_factor_ascending"][str(index)])), "frozen original deletion residue binding")
        require(field_product(residues[0], field_product(amplitude, amplitude)) == residue, "independent direct field square identity")
        require(tuple(vec(partition["class"][0]["beta_ascending"][str(index)])) == amplitude, "profile/frame amplitude identity")
    derivative_residue = field_reduce(derivative)
    require(derivative_residue == tuple(vec(partition["minimal_derivative_mod_factor_ascending"])) == (F(-6233), F(411)),
            "independent full minimal derivative residue")
    weight = field_product(residues[0], field_inverse(derivative_residue))
    require(weight == tuple(vec(partition["class"][0]["reference_trace_weight_ascending"])), "independent raw h/mprime weight")
    require(weight == (F(-51, 1820), F(19, 3640)), "hand reference weight identity")
    norms = [signed_norm(amplitude) for amplitude in beta]
    require(norms == vec(factor_frame["norm_by_allowed_index"]), "complete signed norm row")
    scaled_norms = [4 * entry for entry in norms]
    require(factor_frame["positive_row_scale"] == 4 and scaled_norms == vec(factor_frame["scaled_norm_by_allowed_index"]), "norm scaling identity")
    columns = [vec(ordinary["deck"][index]) + [entry] for index, entry in zip(ALLOWED, scaled_norms)]
    full_target = target + [F(0)]
    require(columns == mat(leaf["full_column_by_allowed_index"]) and full_target == vec(leaf["full_target"]), "complete six-row four-column frame system")
    coefficients = [list(row) for row in zip(*columns)]
    rank, counts = independent_solution(coefficients, full_target)
    require(rank == 4 and counts == vec([17, 40, 2, 0]), "independent unique full-domain count vector")
    require(all(count.denominator == 1 and count >= 0 for count in counts), "unique nonnegative integral counts")
    require(leaf["configuration"]["witness"] == [[index, int(count)] for index, count in zip(ALLOWED, counts) if count != 0], "saved witness agrees with independently unique counts")
    active = [index for index, count in zip(ALLOWED, counts) if count != 0]
    require(active == [0, 2, 3] and counts[3] == 0 and counts[0] > 0, "proved absent type16 and existing reference0")

    coefficient_action = [[F(0), F(1)], [F(-94), F(21)]]
    action_square = matrix_product(coefficient_action, coefficient_action)
    require([[action_square[i][j] - 21 * coefficient_action[i][j] + 94 * F(i == j) for j in range(2)] for i in range(2)] == [[0, 0], [0, 0]],
            "exact quadratic coefficient action")
    for basis_row in beta:
        transformed = [dot(basis_row, [coefficient_action[0][j], coefficient_action[1][j]]) for j in range(2)]
        require(tuple(transformed) == field_product((F(0), F(1)), basis_row), "coefficient action agrees with multiplication bytheta")
    functional = [F(1), F(10)]
    functional_values = [dot(amplitude, functional) for amplitude in beta]
    require(functional_values == vec([1, 1, 1, 3]), "full-domain a+10b functional")
    require(all(value == 1 for value, count in zip(functional_values, counts) if count != 0), "ones functional on every active coordinate")
    action_functional = [dot(row, functional) for row in coefficient_action]
    require(action_functional == vec([10, 116]), "S applied to ones coefficient vector")
    row_sum_values = [dot(amplitude, action_functional) for amplitude in beta]
    require(row_sum_values == vec([10, 6, 2, 22]), "all four type scalar row values")
    norm_ones = sum((count * value * value for count, value in zip(counts, functional_values)), F(0))
    moment_ones = sum((count * value * row_sum for count, value, row_sum in zip(counts, functional_values, row_sum_values)), F(0))
    require(norm_ones == 59 and moment_ones == 414, "independent scalar moments including zero-count type16")
    scalar_resolvent = [moment_ones - 21 * norm_ones, norm_ones]
    require(scalar_resolvent == vec([-825, 59]), "exact scalar resolvent numerator")
    quadratic = vec([94, -21, 1])
    border_numerator = poly_add([F(0)] + quadratic, [-entry for entry in scalar_resolvent])
    cubic_product = poly_mul(poly_mul(vec([5, 1]), vec([-11, 1])), vec([-15, 1]))
    require(border_numerator == cubic_product == vec([825, 35, -21, 1]), "exact bordered cubic factor identity")
    border_factors = [([F(5), F(1)], 42), ([F(-11), F(1)], 15), ([F(-15), F(1)], 3)]
    require(sum((len(factor) - 1) * multiplicity for factor, multiplicity in border_factors) == 60, "complete target characteristic degree60")
    return {"minimum": minimum, "derivative": derivative, "factors": factors,
            "ordinary_target": target, "columns": columns, "coefficients": coefficients,
            "target": full_target, "rank": rank, "counts": counts, "h": h,
            "residues": residues, "derivative_residue": derivative_residue, "beta": beta,
            "weight": weight, "norms": norms, "active": active, "action": coefficient_action,
            "functional": functional, "functional_values": functional_values,
            "action_functional": action_functional, "row_sum_values": row_sum_values,
            "norm_ones": norm_ones, "moment_ones": moment_ones,
            "resolvent": scalar_resolvent, "quadratic": quadratic,
            "border_numerator": border_numerator, "border_factors": border_factors}


def verify_producer(production, rebuilt):
    require(production["source_id"] == 334 and production["assessment_complete"] and production["parent_excluded"], "successful sole source334 producer")
    require(production["failure"] is None and production["independent_audit_complete"] is False, "production execution status")
    require(production["budget_whole_process_cpu_seconds"] == 1 and production["working_cpu_deadline_seconds_including_import"] == 0.75,
            "authorized producer CPU limits")
    require(0 <= production["elapsed_cpu_seconds_including_import_before_output"] < 0.75, "producer completed within working CPU limit")
    for key in ("new_square_decisions_run", "integer_or_polynomial_factorization_run", "linear_programs_run", "count_vector_enumeration_run",
                "sign_assignment_search_run", "kernel_pair_enumeration_run", "old_classification_or_auditor_replayed", "other_parent_arithmetic_run"):
        require(production[key] is False, "producer forbidden-operation flag: " + key)
    require(production["input_sha256"] == PRODUCER_INPUT, "complete eighteen-file production input map")
    for name, digest in PRODUCER_INPUT.items():
        read_file(name, digest, parse=False)
    require(production["producer_sha256"] == PRODUCER_SHA256, "frozen successfully executed producer source")
    read_file(PREFIX + ".py", PRODUCER_SHA256, parse=False)
    require(production["upper_bound_proof_sha256"] == ANALYTIC_PROOF, "independent exact target-spectrum proof-chain binding")
    require(production["inherited_projection_identity"] == IDENTITY and production["inherited_leaf_identity"] == [LEAF_IDENTITY],
            "production complete source334 incoming identity")
    require(production["complete_incoming_coverage_verified"] is True, "production complete incoming coverage")
    require(production["allowed_deletion_index"] == ALLOWED and production["ordinary_record_file"] == ORDINARY, "production full allowed domain and original source")
    expected_factors = [([1, 5], 41), ([1, -15], 2), ([1, -11], 14), ([1, -21, 94], 1)]
    require(len(production["characteristic_factor"]) == 4, "complete original characteristic factor list")
    for entry, (poly, multiplicity) in zip(production["characteristic_factor"], expected_factors):
        require(vec(entry["polynomial_descending"]) == vec(poly) and entry["multiplicity"] == multiplicity, "all actual original multiplicities")
    require(vec(production["minimal_polynomial_descending"]) == rebuilt["minimum"][::-1], "production full minimum polynomial")
    require(vec(production["rebuilt_full_ordinary_target"]) == rebuilt["ordinary_target"], "production complete five-row ordinary target")
    require(mat(production["full_column_by_allowed_index"]) == rebuilt["columns"] and vec(production["full_target"]) == rebuilt["target"],
            "production entire six-by-four count system")
    require(production["coefficient_rank"] == production["augmented_rank"] == rebuilt["rank"] == 4 and production["affine_dimension"] == 0,
            "production full count rank and zero affine dimension")
    require(vec(production["unique_count_by_allowed_index"]) == rebuilt["counts"], "production unique full-domain count vector")
    unit4 = [[F(i == j) for j in range(4)] for i in range(4)]
    left_inverse = mat(production["count_left_inverse"])
    require(len(left_inverse) == 4 and all(len(row) == 6 for row in left_inverse), "saved four-by-six left inverse")
    require(matrix_product(left_inverse, rebuilt["coefficients"]) == unit4, "direct independent left inverse multiplication")
    require([dot(row, rebuilt["target"]) for row in left_inverse] == rebuilt["counts"], "saved left inverse count extraction")
    zero_multiplier = vec(production["type16_zero_count_multiplier"])
    require([dot(zero_multiplier, column) for column in rebuilt["columns"]] == vec([0, 0, 0, 1]), "independent direct type16 count extraction")
    require(dot(zero_multiplier, rebuilt["target"]) == rebuilt["counts"][3] == 0, "direct type16 zero count proof")
    augmented = [row + [value] for row, value in zip(rebuilt["coefficients"], rebuilt["target"])]
    left_transform = mat(production["rref_left_transform"])
    require(len(left_transform) == 6 and all(len(row) == 6 for row in left_transform), "full saved six-by-six row transformation")
    expected_reduced = [row + [value] for row, value in zip(unit4, rebuilt["counts"])] + [[F(0)] * 5 for _ in range(2)]
    require(mat(production["rref_augmented_matrix"]) == expected_reduced, "complete saved reduced augmented matrix")
    require(matrix_product(left_transform, augmented) == expected_reduced, "saved exact row transformation multiplication")
    require(left_transform[:4] == left_inverse, "left inverse and row transformation consistency")
    require(independent_solution(left_transform, [F(0)] * 6)[0] == 6, "saved row transformation invertible")

    for field in ("ordinary_polynomial_descending", "h_ascending", "h_mod_q_ascending", "beta_ascending"):
        require(set(production[field]) == set(map(str, ALLOWED)), "complete original type keys: " + field)
    for position, index in enumerate(ALLOWED):
        require(vec(production["ordinary_polynomial_descending"][str(index)]) == rebuilt["columns"][position][:-1], "production original deletion polynomial")
        require(vec(production["h_ascending"][str(index)]) == rebuilt["h"][position], "independent binomial raw h transform")
        require(tuple(vec(production["h_mod_q_ascending"][str(index)])) == rebuilt["residues"][position], "all four raw h field residues")
        require(tuple(vec(production["beta_ascending"][str(index)])) == rebuilt["beta"][position], "all four bound field amplitudes")
    require(tuple(vec(production["minimal_derivative_mod_q"])) == rebuilt["derivative_residue"], "production complete derivative field residue")
    require(tuple(vec(production["w_ascending"])) == rebuilt["weight"], "production raw reference h/mprime")
    gram = [[sum((count * amplitude[a] * amplitude[b] for count, amplitude in zip(rebuilt["counts"], rebuilt["beta"])), F(0))
             for b in range(2)] for a in range(2)]
    powers = [(F(1), F(0)), (F(0), F(1)), (F(-94), F(21))]
    def exact_trace(value):
        return 2 * value[0] + 21 * value[1]
    trace_matrix = [[exact_trace(field_product(rebuilt["weight"], powers[a + b])) for b in range(2)] for a in range(2)]
    require(gram == mat([[579, -41], [-41, 3]]) and mat(production["count_coefficient_gram"]) == gram, "independent complete count coefficient Gram")
    require(mat(production["trace_matrix"]) == trace_matrix, "independent raw quadratic trace matrix")
    require(matrix_product(trace_matrix, gram) == [[1, 0], [0, 1]], "full quadratic frame normalization")
    require(mat(production["quadratic_action_matrix_in_coefficient_basis"]) == rebuilt["action"], "correct coefficient action orientation")
    gram_action = matrix_product(gram, rebuilt["action"])
    require(gram_action == [list(row) for row in zip(*gram_action)], "quadratic action self-adjoint for count Gram")
    require(vec(production["all_ones_coefficient_vector"]) == rebuilt["functional"], "ones coefficient vector")
    expected_functional = {str(index): value for index, value in zip(ALLOWED, rebuilt["functional_values"])}
    require({key: frac(value) for key, value in production["all_ones_functional_by_allowed_type"].items()} == expected_functional,
            "all four functional values including inactive value3")
    require(production["active_deletion_index"] == rebuilt["active"] == [0, 2, 3] and production["absent_deletion_index"] == [16],
            "proved active/absent coordinate sets")
    require(vec(production["S_all_ones_coefficient_vector"]) == rebuilt["action_functional"], "exact S1 coefficient vector")
    expected_row_sums = {str(index): value for index, count, value in zip(ALLOWED, rebuilt["counts"], rebuilt["row_sum_values"]) if count != 0}
    require({key: frac(value) for key, value in production["S_row_sum_by_active_type"].items()} == expected_row_sums, "all active Seidel row sums")
    require(frac(production["all_ones_squared_norm"]) == rebuilt["norm_ones"] == 59, "independent norm scalar")
    require(frac(production["all_ones_S_moment"]) == rebuilt["moment_ones"] == 414, "independent weighted moment scalar")
    require(production["common_field_switch_only"] is True and production["rational_projector_sign_parametrization_used"] is False,
            "one common quadratic switch without integer rank-one assumption")
    require(vec(production["resolvent_numerator_ascending"]) == rebuilt["resolvent"] == vec([-825, 59]), "exact scalar resolvent numerator")
    require(vec(production["resolvent_denominator_ascending"]) == rebuilt["quadratic"], "exact scalar resolvent denominator")
    require(vec(production["border_numerator_ascending"]) == rebuilt["border_numerator"], "exact bordered numerator")
    require(mat(production["border_cubic_factor_descending"]) == mat([[1, 5], [1, -11], [1, -15]]), "all three border cubic factors")
    require(len(production["bordered_characteristic_factor"]) == 3, "complete final characteristic factor list")
    for actual, (poly, multiplicity) in zip(production["bordered_characteristic_factor"], rebuilt["border_factors"]):
        require(vec(actual["polynomial_descending"]) == poly[::-1] and actual["multiplicity"] == multiplicity, "all final characteristic multiplicities")
    require(production["border_characteristic_factor_identity_verified"] is True and production["bordered_Seidel_order"] == 60,
            "complete sixty-order border identity")
    require(production["bordered_Gram_positive_eigenvalue"] == [{"eigenvalue": 16, "multiplicity": 15}, {"eigenvalue": 20, "multiplicity": 3}],
            "positive eigenvalues of the scaled Gram S_hat+5I")
    require(production["bordered_Gram_zero_multiplicity"] == 42 and production["bordered_Gram_rank"] == 18, "scaled bordered Gram zero multiplicity and rank")
    require(production["matches_independently_excluded_sixty_spectrum"] is True, "exact independent target-spectrum match")


def encode(value):
    if isinstance(value, F):
        return str(value)
    if isinstance(value, dict):
        return {key: encode(entry) for key, entry in value.items()}
    if isinstance(value, (tuple, list)):
        return [encode(entry) for entry in value]
    return value


def main():
    result = {
        "scope": "Independent scalar source334 border audit, sole B22 leaf, allfour types and allsix rows",
        "source_id": 334, "audit_complete": False, "parent_excluded": False,
        "failure": None, "input_sha256": USED,
        "budget_whole_process_cpu_seconds": CPU_HARD,
        "working_cpu_deadline_seconds_including_import": CPU_WORK,
        "standard_library_only": True, "imports_producer_or_old_auditor": False,
        "new_square_decisions_run": False, "integer_or_polynomial_factorization_run": False,
        "linear_programs_run": False, "count_enumeration_run": False,
        "sign_search_run": False, "old_classification_replayed": False,
        "other_source_arithmetic_run": False,
    }
    try:
        require(PRODUCTION_SHA256 is not None, "successful producer output hash must be frozen before the authorized audit")
        rebuilt = reconstruct()
        production = read_file(PREFIX + ".json", PRODUCTION_SHA256)
        verify_producer(production, rebuilt)
        result.update({"audit_complete": True, "audit": "pass", "parent_excluded": True,
                       "complete_incoming_coverage_verified": True,
                       "source_file": PREFIX + ".json", "source_sha256": USED[PREFIX + ".json"],
                       "producer_sha256": USED[PREFIX + ".py"],
                       "verified_producer_input_sha256": production["input_sha256"],
                       "artifact_sha256": {PREFIX + ".json": USED[PREFIX + ".json"], PREFIX + ".py": USED[PREFIX + ".py"]},
                       "verified_leaf_identity": [LEAF_IDENTITY],
                       "full_count_matrix_shape": [6, 4], "full_count_matrix_rank": rebuilt["rank"],
                       "unique_count_by_allowed_index": rebuilt["counts"],
                       "verified_field_square_identity_count": 4,
                       "verified_active_type": rebuilt["active"], "verified_absent_type": [16],
                       "ones_norm_squared": rebuilt["norm_ones"], "ones_S_ones": rebuilt["moment_ones"],
                       "scalar_resolvent_numerator_ascending": rebuilt["resolvent"],
                       "border_numerator_ascending": rebuilt["border_numerator"],
                       "conditional_target_spectrum_proof_sha256": ANALYTIC_PROOF,
                       "upper_bound_navigation_sha256": PROOF_FIXED["../output/upper-bound.md"],
                       "bordered_Gram_definition": "S_hat + 5I",
                       "target_spectrum_proof_depends_on_source334_or_59_classification": False})
    except BaseException as error:
        result["failure"] = type(error).__name__ + ": " + str(error)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        result["checker_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        result["whole_process_cpu_seconds_before_final_output"] = time.process_time()
        result["peak_rss_bytes"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        (WORK / (PREFIX + "_numeric_audit.json")).write_text(json.dumps(encode(result), indent=2) + "\n")
        print(json.dumps({"audit_complete": result["audit_complete"], "parent_excluded": result["parent_excluded"],
                          "failure": result["failure"],
                          "cpu_seconds_including_import_before_output": result["whole_process_cpu_seconds_before_final_output"],
                          "cpu_seconds_including_import_and_output": time.process_time()}))
    return 0 if result["audit_complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
