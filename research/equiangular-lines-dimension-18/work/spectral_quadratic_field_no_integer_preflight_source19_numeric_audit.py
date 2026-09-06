"""Independent certificate check for source19; one authorized CPU second.

Prepared independently before reading the producer.  This file must not be run
until the producer has succeeded and the research lead gives the separate GO.
Only the new audit JSON is written.  No producer module is imported or executed.
"""

import resource
import signal
import time

resource.setrlimit(resource.RLIMIT_CPU, (1, 1))

import hashlib
import json
from fractions import Fraction
from math import comb
from pathlib import Path


ROOT = Path(__file__).resolve().parent
WORKING_DEADLINE = 0.75
THEORY = "spectral_quadratic_field_no_integer_preflight_source19_theory_audit.md"
PRODUCER = "spectral_quadratic_field_no_integer_preflight_source19.py"
EXPECTED_PRODUCER_SHA256 = "46d417a6e7e224b5a985feaee2514df7090c858ce97adc9a469483f410fb4ba3"
RECORD = "spectral_quadratic_field_no_integer_preflight_source19.json"
EXPECTED_RECORD_SHA256 = "05bb3943809b18ad282c235c6e2e373e335cd2ad8daa14fb7c69943ad9709feb"
OUTPUT = "spectral_quadratic_field_no_integer_preflight_source19_numeric_audit.json"
FRAME = "spectral_quadratic_field_frame.json"
PROFILE = "spectral_quadratic_field_profile.json"
B22_AUDIT = "spectral_quadratic_field_audit.json"
FACTOR = "spectral_resultant_squareclass_profile.json"
FACTOR_AUDIT = "spectral_resultant_squareclass_profile_audit.json"
SUPPORT = "spectral_projection_support.json"
SUPPORT_AUDIT = "spectral_projection_support_audit.json"
ORDINARY = "spectral_deletion_resume_record/fe8aff9db86721ab9ea258812f3ef7731e2d4b895d802617de5ea220491429fb.json"
OLD_PROJECTION = "spectral_low_rank_projection_screen_record/source-19.json"
FIXED_SHA256 = {
    THEORY: "32896520520abefde3fb45328027c85062ad1babfb373a8653bcd1ec3d752139",
    FRAME: "a4ebd099284b8c711ff8c1a39360dfb738f5ee9f4a5a41b366cd9968469f61c0",
    PROFILE: "8b9d54ec4ce517de4e17906bd9e2e545db8510792d2c68fc6da64ed094743ce4",
    B22_AUDIT: "9f4465bbdd6f21a3b14cc1ca485846180f8d5aebbb49e8ecd79f6cf6d2ef4158",
    "spectral_quadratic_field_frame.py": "d6d6d8c717d4277b404b7ea5c76403595bc680f0c5627d16e1e11aa073181d01",
    "spectral_quadratic_field_profile.py": "776cb4c6daa9b6bf7f3a59c773d1fb360b612b8ce210045bb82ea684079a6554",
    "spectral_quadratic_field.py": "1d7bc916c8f0a4e2f9ed8a6a0a017e969abe2c02ef9fd144adce9379974a462b",
    "spectral_quadratic_field_audit.py": "a09c9285bfe5e4c80c3b2a9b265361a144e18eaed133ca7308304391f47a78ca",
    FACTOR: "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    FACTOR_AUDIT: "6849ac7fd8edaa4ef09ebc785a50592ce1e0fbf09714ca74f8cd53961c8711d9",
    SUPPORT: "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
    SUPPORT_AUDIT: "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
    ORDINARY: "ef85a8fe3a6ee7180bcdd6f484c9dc75a2aa73edd9c6fbf162c9c9ff342ebf90",
    OLD_PROJECTION: "4fddebe7eaaeda10598789cb7c84c758fcecfceb2e436f52d4d91111a0a56599",
}
TYPE_ORDER = [1, 4, 10, 49, 82, 107]
FULL_TARGET = [59, 59, -472, -562, 272, 320, 0]
FULL_COLUMNS = [
    [1, 1, -8, -11, 4, 7, 3],
    [1, 1, -8, -10, 3, 4, -6],
    [1, 1, -8, -9, 0, 0, 8],
    [1, 1, -8, -8, 7, 7, 27],
    [1, 1, -8, -6, 6, 0, 4],
    [1, 1, -8, -5, 7, 4, -54],
]
BRANCH_IDENTITY = {
    "inherited_branch_index": 0,
    "support_case_index": 1,
    "family": "rank_two",
    "source_file": OLD_PROJECTION,
    "source_sha256": FIXED_SHA256[OLD_PROJECTION],
    "projection_joint_class_index": 0,
}
REJECTED_IDENTITY = {
    "support_case_index": 2,
    "family": "rank_two",
    "source_file": OLD_PROJECTION,
    "projection_joint_class_index": 1,
}
RAW = {}
DOCUMENT = {}
RESULT = {
    "scope": "Independent source19 certificate check on all six retained columns and all three B22 leaves",
    "source_id": 19,
    "audit_complete": False,
    "audit": "incomplete",
    "failure": None,
    "budget_whole_process_cpu_seconds": 1,
    "working_cpu_deadline_seconds_including_import_and_output": WORKING_DEADLINE,
    "producer_or_old_auditor_imported_or_executed": False,
    "linear_programs_run": False,
    "rref_or_affine_solver_run": False,
    "new_factorization_or_field_classification_run": False,
    "count_or_coordinate_sign_enumeration_run": False,
    "pair_kernel_scan_run": False,
    "parent_excluded": False,
}


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired("Working CPU deadline reached")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def budget():
    require(time.process_time() < WORKING_DEADLINE, "Working CPU budget exhausted")


def load_bound(name):
    raw = (ROOT / name).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == FIXED_SHA256[name], "Input digest: " + name)
    RAW[name] = raw
    if name.endswith(".json"):
        DOCUMENT[name] = json.loads(raw)
    budget()


def source19(document):
    rows = [row for row in document["candidate"] if row["source_id"] == 19]
    require(len(rows) == 1, "Unique source19 identity")
    return rows[0]


def rational_vector(values):
    return [Fraction(value) for value in values]


def strings(values):
    return [str(value) for value in values]


def multiply(left, right):
    """Independent dense ascending polynomial multiplication."""
    answer = [Fraction(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            answer[i + j] += a * b
    return answer


def evaluate(poly, value):
    return sum(coefficient * value**power for power, coefficient in enumerate(poly))


def derivative(poly):
    return [power * poly[power] for power in range(1, len(poly))]


def shift_deletion(descending):
    """Expand 32 Q((x-11)/2) by the binomial identity."""
    require(len(descending) == 6, "Degree-five normalized deletion polynomial")
    ascending = list(reversed(descending))
    return [
        sum(ascending[j] * 2 ** (5 - j) * comb(j, k) * (-11) ** (j - k)
            for j in range(k, 6))
        for k in range(6)
    ]


def q_product(left, right):
    """Pairs in the ascending basis (1, theta), theta^2=25 theta-138."""
    a, b = left
    c, d = right
    return [a * c - 138 * b * d, a * d + b * c + 25 * b * d]


def q_norm(value):
    a, b = value
    return a * a + 25 * a * b + 138 * b * b


def q_inverse(value):
    a, b = value
    denominator = q_norm(value)
    require(denominator != 0, "Nonzero quadratic field denominator")
    return [(a + 25 * b) / denominator, -b / denominator]


def q_residue(poly):
    result = [Fraction(0), Fraction(0)]
    power = [Fraction(1), Fraction(0)]
    for coefficient in poly:
        result = [result[k] + coefficient * power[k] for k in range(2)]
        power = q_product(power, [Fraction(0), Fraction(1)])
    return result


def q_trace(value):
    return 2 * value[0] + 25 * value[1]


def dot(left, right):
    require(len(left) == len(right), "Dot-product dimension")
    return sum(a * b for a, b in zip(left, right))


def verify_input_chain():
    for name in FIXED_SHA256:
        load_bound(name)
    b22 = DOCUMENT[B22_AUDIT]
    for flag in ("audit_complete", "profile_audit_complete", "frame_audit_complete",
                 "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"):
        require(b22[flag] is True, "Complete incoming B22 audit: " + flag)
    require(b22["pending_source_id"] == [] and b22["failure"] is None, "No pending B22 case")
    for name in (FRAME, PROFILE):
        require(b22["artifact_sha256"][name] == FIXED_SHA256[name], "B22 artifact binding")
    for key in ("verified_profile_input_sha256", "verified_frame_input_sha256"):
        for name in (FACTOR, FACTOR_AUDIT, SUPPORT, SUPPORT_AUDIT, ORDINARY, OLD_PROJECTION):
            require(b22[key][name] == FIXED_SHA256[name], "B22 inherited input binding")
    factor_audit = DOCUMENT[FACTOR_AUDIT]
    require(factor_audit["audit_complete"] is True, "Factor audit complete")
    require(factor_audit["factor_profile_complete"] is True, "Factor profile complete")
    require(factor_audit["artifact_sha256"][FACTOR] == FIXED_SHA256[FACTOR], "Factor artifact binding")
    require(factor_audit["input_sha256"] == DOCUMENT[FACTOR]["input_sha256"], "Factor inherited chain")
    support_audit = DOCUMENT[SUPPORT_AUDIT]
    require(support_audit["audit_complete"] is True and support_audit["audit"] == "pass",
            "Support audit complete")
    require(support_audit["failure"] is None, "Support audit has no failure")
    require(support_audit["source_sha256"] == FIXED_SHA256[SUPPORT], "Support artifact binding")
    require(support_audit["verified_input_sha256"] == DOCUMENT[SUPPORT]["input_sha256"],
            "Support inherited chain")
    for name in (ORDINARY, OLD_PROJECTION):
        require(DOCUMENT[SUPPORT]["input_sha256"][name] == FIXED_SHA256[name],
                "Support source19 binding")
    RESULT["verified_input_sha256"] = dict(FIXED_SHA256)
    budget()


def reconstruct_spectrum_and_target():
    metadata = source19(DOCUMENT[FACTOR])
    observed = [(f["polynomial_descending"], f["multiplicity"], f["degree"], f["simple"])
                for f in metadata["factor"]]
    require(observed == [([1, -9], 2, 1, False), ([1, -13], 4, 1, False),
                         ([1, -11], 10, 1, False), ([1, -25, 138], 1, 2, True)],
            "Actual factor multiplicity and projector rank")
    require(metadata["ordinary_record_file"] == ORDINARY, "Factor ordinary identity")
    require(metadata["ordinary_record_sha256"] == FIXED_SHA256[ORDINARY], "Factor ordinary digest")
    require(25 * 25 - 4 * 138 == 73 and 8 * 8 < 73 < 9 * 9,
            "Positive nonsquare quadratic discriminant")
    factor = [([Fraction(5), Fraction(1)], 41)]
    factor += [(rational_vector(reversed(f["polynomial_descending"])), f["multiplicity"])
               for f in metadata["factor"]]
    require(sum((len(poly) - 1) * multiplicity for poly, multiplicity in factor) == 59,
            "Characteristic-polynomial degree")
    minimal = [Fraction(1)]
    for poly, _ in factor:
        minimal = multiply(minimal, poly)
    require(list(reversed(minimal)) == metadata["minimal_polynomial_descending"],
            "Entire minimal polynomial reconstructed from metadata")
    for name in (FRAME, PROFILE):
        require(source19(DOCUMENT[name])["minimal_polynomial_descending"] == list(reversed(minimal)),
                "B22 full minimal polynomial")
    require(len(minimal) == 7, "Full minimal-polynomial degree six")
    numerator = [Fraction(0)] * 6
    for position, (poly, multiplicity) in enumerate(factor):
        other = [Fraction(1)]
        for j, (other_poly, _) in enumerate(factor):
            if j != position:
                other = multiply(other, other_poly)
        term = multiply(other, derivative(poly))
        numerator = [numerator[k] + multiplicity * term[k] for k in range(6)]
    target_ascending = [
        Fraction(2**k, 32) * sum(numerator[j] * comb(j, k) * 11 ** (j - k)
                                for j in range(k, 6))
        for k in range(6)
    ]
    target = list(reversed(target_ascending))
    ordinary = DOCUMENT[ORDINARY]
    require(ordinary["complete"] is True and ordinary["deck_size"] == len(ordinary["deck"]) == 139,
            "Complete ordinary source19 deck")
    require(ordinary["origin"]["original_source_id"] == 19, "Original source identity")
    require(ordinary["distinct_eigenvalue_count"] == 6 and ordinary["eleven_multiplicity"] == 10,
            "Ordinary spectral metadata")
    require(target == ordinary["target"] == FULL_TARGET[:6], "All six ordinary targets reconstructed")
    return minimal, derivative(minimal), target


def verify_branch_coverage():
    frame = source19(DOCUMENT[FRAME])
    profile = source19(DOCUMENT[PROFILE])
    audit = source19(DOCUMENT[B22_AUDIT])
    support = source19(DOCUMENT[SUPPORT])
    support_audit = source19(DOCUMENT[SUPPORT_AUDIT])
    old = DOCUMENT[OLD_PROJECTION]["candidate"]
    require(frame["complete"] is True and profile["complete"] is True, "Complete source19 B22 records")
    require(frame["ordinary_record_file"] == profile["ordinary_record_file"] == ORDINARY,
            "B22 ordinary source identity")
    require(frame["ordinary_record_sha256"] == profile["ordinary_record_sha256"] == FIXED_SHA256[ORDINARY],
            "B22 ordinary source digest")
    require(audit["profile_audit"] == audit["frame_audit"] == "pass", "Source19 incoming audit pass")
    require(audit["quadratic_factor_count"] == 1 and audit["inherited_branch_count"] == 1,
            "Exactly one source19 inherited quadratic branch")
    require(audit["support_rejected_branch_count"] == 1 and audit["joint_leaf_count_before_lp"] == 3,
            "Full inherited alternative count")
    require(audit["verified_joint_leaf_count"] == 3, "All three B22 leaves audited")
    require(audit["inherited_support_rejected_branch"] == [REJECTED_IDENTITY],
            "Exact previous support rejection identity")
    require(profile["support_rejected_branch"] == [REJECTED_IDENTITY], "Profile previous rejection identity")
    require(len(frame["branch"]) == len(profile["branch"]) == 1, "No omitted inherited branch")
    branch = frame["branch"][0]
    require(branch["inherited_projection_identity"] == BRANCH_IDENTITY, "Retained branch identity")
    before = [1, 4, 8, 10, 27, 49, 82, 107]
    require(branch["before_field_allowed_deletion_index"] == before, "Full incoming type domain")
    require(branch["omitted_all_zero_joint_class"] == [], "No omitted all-zero B22 leaf")
    require(profile["branch"][0]["omitted_joint_class"] == [], "No omitted profile leaf")
    require(len(branch["leaf"]) == len(audit["verified_leaf_identity"]) == 3, "Exact field leaf count")
    identities = []
    for position, allowed in enumerate((TYPE_ORDER, [8], [27])):
        leaf = branch["leaf"][position]
        expected_status = "rationally feasible" if position == 0 else "infeasible"
        require(leaf["joint_leaf_index"] == position, "Original field leaf index")
        require(leaf["field_class_index_by_factor"] == [position], "Original field class identity")
        require(leaf["allowed_deletion_index"] == allowed, "Exact field leaf domain")
        require(leaf["configuration"]["status"] == expected_status, "Frozen field leaf disposition")
        expected = {
            "inherited_projection_identity": BRANCH_IDENTITY,
            "joint_leaf_index": position,
            "field_class_index_by_factor": [position],
            "allowed_deletion_index": allowed,
            "configuration_status": expected_status,
        }
        require(audit["verified_leaf_identity"][position] == expected, "Exact audited field leaf identity")
        identities.append(expected)
        require(rational_vector(leaf["full_target"]) == FULL_TARGET, "Every leaf retains all seven targets")
        if position:
            require(len(leaf["factor_frame"]) == 1, "Singleton has one quadratic frame")
            ff = leaf["factor_frame"][0]
            require(ff["representative_deletion_index"] == allowed[0], "Singleton reference identity")
            require(rational_vector(ff["beta_ascending"][str(allowed[0])]) == [1, 0],
                    "Singleton beta root")
            require(ff["positive_row_scale"] == 1 and ff["target"] == 0
                    and rational_vector(ff["norm_by_allowed_index"]) == [1]
                    and ff["scaled_norm_by_allowed_index"] == [1], "Singleton signed-norm row")
            column = DOCUMENT[ORDINARY]["deck"][allowed[0]] + [1]
            require(leaf["full_column_by_allowed_index"] == [column], "Full singleton column")
            certificate = rational_vector(leaf["configuration"]["certificate"])
            require(dot(certificate, column) == 0 and dot(certificate, FULL_TARGET) == -1213,
                    "Complete singleton Farkas certificate")
            require(leaf["configuration"]["margin"] == -1213, "Singleton margin")
    require(frame["retained_union_deletion_index"] == audit["retained_union_deletion_index"] == TYPE_ORDER,
            "Retained source19 type identity")
    require(support["complete"] is True and support["projection_branch_count"] == 2,
            "Complete previous projection support coverage")
    require(support_audit["audit"] == "pass" and support_audit["projection_branch_count"] == 2
            and support_audit["excluded_projection_branch_count"] == 1,
            "Independently checked previous support coverage")
    require(len(support["case"]) == 3, "Ordinary case plus exactly two old projection cases")
    require(support["case"][1]["excluded"] is False, "Surviving support case1")
    rejected = support["case"][2]
    require(rejected["family"] == "rank_two" and rejected["source_file"] == OLD_PROJECTION
            and rejected["joint_class_index"] == 1 and rejected["excluded"] is True,
            "Exact rejected support case2")
    require(rejected["allowed_deletion_index"] == [0, 9, 28, 29, 35, 56, 93],
            "Previous rejected type domain")
    rejected_factor = rejected["factor_support"][2]
    require(rejected_factor["factor_index"] == 2 and rejected_factor["excluded"] is True
            and rejected_factor["trace_support_interval"] == [14, 14]
            and rejected_factor["remaining_integer_support"] == [], "Previous support contradiction bound")
    require(support["factor"][2]["factor_x_descending"] == [1, -9]
            and support["factor"][2]["rank"] == 2, "Rejected support factor rank")
    require(old["source_id"] == 19 and old["complete"] is True, "Complete old projection source")
    require(old["rationally_feasible_joint_class_index"] == [0, 1], "Old feasible joint class coverage")
    require(len(old["joint_class"]) == 4, "Exactly four old projection joint classes")
    old_identity = []
    old_domains = [before, [0, 9, 28, 29, 35, 56, 93], [45], [12, 30, 50, 55]]
    for index, allowed in enumerate(old_domains):
        status = "rationally feasible" if index < 2 else "infeasible"
        require(old["joint_class"][index]["allowed_deletion_index"] == allowed
                and old["joint_class"][index]["configuration"]["status"] == status,
                "Exact old projection joint identity")
        old_identity.append({"projection_joint_class_index": index, "allowed_deletion_index": allowed,
                             "configuration_status": status})
    require(old["joint_class"][0]["allowed_deletion_index"] == before
            and old["joint_class"][1]["allowed_deletion_index"] == rejected["allowed_deletion_index"],
            "Old projection domains bind both support cases")
    RESULT["verified_leaf_identity"] = identities
    RESULT["verified_inherited_support_rejected_branch"] = [REJECTED_IDENTITY]
    RESULT["verified_old_projection_joint_identity"] = old_identity
    budget()
    return branch["leaf"][0], profile["branch"][0]["factor_partition"][0]


def reconstruct_certificate(leaf, partition, minimal, minimal_derivative, target):
    require(leaf["allowed_deletion_index"] == TYPE_ORDER, "All six retained original columns")
    require(len(leaf["factor_frame"]) == 1, "One retained quadratic frame")
    frame = leaf["factor_frame"][0]
    require(frame["factor_index_in_metadata"] == 3 and frame["factor_polynomial_descending"] == [1, -25, 138]
            and frame["field_class_index"] == 0 and frame["representative_deletion_index"] == 1,
            "Exact retained quadratic frame identity")
    require(partition["zero_deletion_index"] == [], "No inherited zero quadratic type")
    require(partition["class"][0]["allowed_deletion_index"] == TYPE_ORDER, "Frozen retained field class")
    q_derivative = q_residue(minimal_derivative)
    require(q_derivative == rational_vector(partition["minimal_derivative_mod_factor_ascending"]),
            "Full minimal derivative quadratic residue")
    h_poly = {i: shift_deletion(DOCUMENT[ORDINARY]["deck"][i]) for i in TYPE_ORDER}
    residues = {i: q_residue(h_poly[i]) for i in TYPE_ORDER}
    require(residues[1] != [0, 0], "Nonzero frozen class reference")
    beta = {}
    norm = []
    for i in TYPE_ORDER:
        require(residues[i] == rational_vector(partition["h_mod_factor_ascending"][str(i)]),
                "Raw normalized deletion residue at type " + str(i))
        beta[i] = rational_vector(frame["beta_ascending"][str(i)])
        require(beta[i] == rational_vector(partition["class"][0]["beta_ascending"][str(i)]),
                "Bound field root at type " + str(i))
        require(q_product(residues[1], q_product(beta[i], beta[i])) == residues[i],
                "Raw beta-square identity at type " + str(i))
        norm.append(q_norm(beta[i]))
    require(beta[107] == [13, -1], "Type107 common-conjugate root")
    require(frame["positive_row_scale"] == 3 and frame["target"] == 0, "Signed-norm row normalization")
    require(norm == rational_vector(frame["norm_by_allowed_index"]), "All six signed norms")
    scaled_norm = [3 * value for value in norm]
    require(scaled_norm == frame["scaled_norm_by_allowed_index"], "Scaled signed-norm row")
    columns = [DOCUMENT[ORDINARY]["deck"][i] + [scaled_norm[j]] for j, i in enumerate(TYPE_ORDER)]
    require(columns == FULL_COLUMNS == leaf["full_column_by_allowed_index"], "All six complete seven-row columns")
    require(target + [Fraction(0)] == rational_vector(leaf["full_target"]), "Full retained target")
    numerator = [-236, 0, 0, -38, -2, -27, 5]
    multiplier = [Fraction(value, 146) for value in numerator]
    evaluations = [dot(multiplier, column) for column in columns]
    require(evaluations == [0, 0, 1, 0, 0, -3] and dot(multiplier, FULL_TARGET) == -12,
            "Direct full-row multiplier n10-3n107=-12")
    lower_bound = Fraction(-12, -3)
    require(lower_bound == 4, "Nonnegativity lower bound at type107")
    h_value = [evaluate(h_poly[107], root) for root in (9, 11, 13)]
    derivative_value = [evaluate(minimal_derivative, root) for root in (9, 11, 13)]
    require(h_value == [0, 128, 0] and derivative_value == [-672, 1024, -2592],
            "Type107 integer projector numerator and full derivative")
    projector_diagonal = [Fraction(h, d) for h, d in zip(h_value, derivative_value)]
    require(projector_diagonal == [0, Fraction(1, 8), 0], "Type107 integer projector diagonal")
    w107 = q_product(residues[107], q_inverse(q_derivative))
    reference_weight = q_product(residues[1], q_inverse(q_derivative))
    require(reference_weight == rational_vector(partition["class"][0]["reference_trace_weight_ascending"]),
            "Reconstructed reference quadratic projector diagonal")
    weighted_q = q_product([Fraction(5), Fraction(1)], w107)
    constant = q_trace(weighted_q)
    residual_diagonal = dot([14, 16, 18], projector_diagonal)
    require(constant == 3 and constant == 5 - residual_diagonal, "Raw quadratic weighted trace equals diagonal contribution")
    require(residual_diagonal == 2, "Positive residual diagonal")
    off_diagonal_values = [-1 - constant, 1 - constant]
    require(off_diagonal_values == [-4, -2], "All permitted Seidel residual off-diagonal values")
    upper_off_diagonal = max(off_diagonal_values)
    require(upper_off_diagonal < 0, "Strictly negative residual off-diagonal upper bound")
    capacity = 1 + residual_diagonal / (-upper_off_diagonal)
    require(capacity == 2 and lower_bound > capacity, "Residual capacity contradicts complete count lower bound")
    budget()
    return {
        "minimal_polynomial_descending": strings(reversed(minimal)),
        "minimal_derivative_descending": strings(reversed(minimal_derivative)),
        "ordinary_target_descending": strings(target),
        "allowed_deletion_index": TYPE_ORDER,
        "full_column_by_allowed_index": [strings(column) for column in columns],
        "full_target": strings(rational_vector(FULL_TARGET)),
        "h_descending_by_original_index": {str(i): strings(reversed(h_poly[i])) for i in TYPE_ORDER},
        "h_mod_quadratic_ascending_by_original_index": {str(i): strings(residues[i]) for i in TYPE_ORDER},
        "beta_ascending_by_original_index": {str(i): strings(beta[i]) for i in TYPE_ORDER},
        "minimal_derivative_mod_quadratic_ascending": strings(q_derivative),
        "reference_weight_ascending": strings(reference_weight),
        "signed_norm_by_allowed_index": strings(norm),
        "scaled_signed_norm_by_original_index": dict(zip(map(str, TYPE_ORDER), strings(scaled_norm))),
        "normalized_count_multiplier": strings(multiplier),
        "count_column_evaluation": strings(evaluations),
        "count_target_evaluation": "-12",
        "count_lower_bound_type107": str(lower_bound),
        "type107_h_at_9_11_13": strings(h_value),
        "minimal_derivative_at_9_11_13": strings(derivative_value),
        "type107_integer_projector_diagonal_at_9_11_13": strings(projector_diagonal),
        "type107_quadratic_projector_diagonal_ascending": strings(w107),
        "type107_weighted_quadratic_trace": str(constant),
        "type107_residual_diagonal": str(residual_diagonal),
        "type107_residual_off_diagonal_value": strings(off_diagonal_values),
        "type107_residual_capacity": str(capacity),
    }


def compare_producer(evidence):
    producer_raw = (ROOT / PRODUCER).read_bytes()
    require(hashlib.sha256(producer_raw).hexdigest() == EXPECTED_PRODUCER_SHA256,
            "Producer source digest changed since static review")
    raw = (ROOT / RECORD).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == EXPECTED_RECORD_SHA256,
            "Producer output digest changed since the successful authorized run")
    saved = json.loads(raw)
    require(saved["source_id"] == 19 and saved["assessment_complete"] is True
            and saved["parent_excluded"] is True and saved["failure"] is None,
            "Successful complete source19 producer")
    require(saved["independent_audit_complete"] is False, "Producer does not self-certify independent audit")
    require(saved["complete_incoming_coverage_verified"] is True, "Producer complete incoming coverage")
    require(saved["producer_sha256"] == EXPECTED_PRODUCER_SHA256, "Producer record source binding")
    require(saved["input_sha256"] == FIXED_SHA256, "Exact fourteen-input producer manifest")
    require(saved["budget_whole_process_cpu_seconds"] == 1
            and saved["working_cpu_deadline_seconds_including_import"] == WORKING_DEADLINE,
            "Producer authorized CPU bounds")
    require(0 <= saved["elapsed_cpu_seconds_including_import_before_output"] < WORKING_DEADLINE,
            "Producer recorded CPU budget")
    for flag in ("new_square_decisions_run", "integer_or_polynomial_factorization_run",
                 "linear_programs_run", "count_vector_enumeration_run", "sign_assignment_search_run",
                 "kernel_pair_enumeration_run", "full_affine_space_computed",
                 "old_classification_or_auditor_replayed", "other_parent_arithmetic_run", "count_integrality_used"):
        require(saved[flag] is False, "Producer scope flag: " + flag)
    require(saved["inherited_projection_identity"] == BRANCH_IDENTITY, "Producer complete branch identity")
    require(saved["inherited_leaf_identity"] == RESULT["verified_leaf_identity"], "Producer all three leaf identities")
    require(saved["inherited_support_rejected_branch"] == [REJECTED_IDENTITY], "Producer previous support rejection")
    require(saved["inherited_old_projection_joint_identity"] == RESULT["verified_old_projection_joint_identity"],
            "Producer all four old projection identities")
    require(saved["earlier_rejected_field_leaf_inherited_without_replay"] == [1, 2],
            "Producer inherited field rejection identities")
    require(saved["allowed_deletion_index"] == TYPE_ORDER and saved["ordinary_record_file"] == ORDINARY,
            "Producer original type and ordinary source identities")
    expected_factor = [{"polynomial_descending": [1, 5], "multiplicity": 41}]
    expected_factor += [{"polynomial_descending": f["polynomial_descending"], "multiplicity": f["multiplicity"]}
                       for f in source19(DOCUMENT[FACTOR])["factor"]]
    require(saved["characteristic_factor"] == expected_factor, "Producer actual characteristic multiplicity")
    correspondence = {
        "minimal_polynomial_descending": "minimal_polynomial_descending",
        "rebuilt_full_ordinary_target": "ordinary_target_descending",
        "full_column_by_allowed_index": "full_column_by_allowed_index",
        "full_target": "full_target",
        "h_mod_q_ascending": "h_mod_quadratic_ascending_by_original_index",
        "minimal_derivative_mod_q": "minimal_derivative_mod_quadratic_ascending",
        "reference_weight_ascending": "reference_weight_ascending",
        "beta_ascending": "beta_ascending_by_original_index",
        "signed_norm_by_allowed_index": "signed_norm_by_allowed_index",
        "count_multiplier": "normalized_count_multiplier",
        "count_multiplier_column_evaluation": "count_column_evaluation",
        "count_multiplier_target_evaluation": "count_target_evaluation",
        "type107_count_lower_bound": "count_lower_bound_type107",
        "type107_quadratic_weight_ascending": "type107_quadratic_projector_diagonal_ascending",
        "type107_weighted_quadratic_block_value": "type107_weighted_quadratic_trace",
    }
    for saved_key, reconstructed_key in correspondence.items():
        require(saved[saved_key] == evidence[reconstructed_key], "Producer reconstructed certificate: " + saved_key)
    require(saved["reference_deletion_index"] == 1, "Producer reference identity")
    require(saved["ordinary_polynomial_descending"] == {
        str(i): DOCUMENT[ORDINARY]["deck"][i] for i in TYPE_ORDER}, "Producer all six raw deletion polynomials")
    require(saved["h_ascending"] == {
        key: list(reversed(value)) for key, value in evidence["h_descending_by_original_index"].items()},
        "Producer all six raw transformed deletion polynomials")
    require(saved["count_identity_type_coefficient"] == {"10": "1", "107": "-3"},
            "Producer exact count identity type labels")
    require(saved["rational_projector_rank"] == {"-5": 41, "9": 2, "11": 10, "13": 4},
            "Producer actual rational projector ranks")
    for saved_key, evidence_key in (
        ("minimal_derivative_at_rational_eigenvalue", "minimal_derivative_at_9_11_13"),
        ("type107_h_at_rational_eigenvalue", "type107_h_at_9_11_13"),
        ("type107_rational_projector_diagonal", "type107_integer_projector_diagonal_at_9_11_13"),
    ):
        require(saved[saved_key] == dict(zip(("9", "11", "13"), evidence[evidence_key])),
                "Producer rational projector arithmetic: " + saved_key)
    lower = Fraction(evidence["count_lower_bound_type107"])
    diagonal = Fraction(evidence["type107_residual_diagonal"])
    off_upper = max(rational_vector(evidence["type107_residual_off_diagonal_value"]))
    polynomial = [Fraction(0), diagonal - off_upper, off_upper]
    require(strings(polynomial) == ["0", "4", "-2"], "All-ones residual quadratic polynomial")
    at_lower = evaluate(polynomial, lower)
    require(at_lower == -16, "Strictly negative residual upper bound at the count lower bound")
    expected_capacity = {
        "deletion_index": 107,
        "count_lower_bound": str(lower),
        "count_upper_bound_from_psd": evidence["type107_residual_capacity"],
        "zero_projector_eigenvalue": [9, 13],
        "residual_projector_coefficient": {"9": 14, "11": 16, "13": 18},
        "residual_diagonal": str(diagonal),
        "residual_off_diagonal_upper": str(off_upper),
        "all_ones_upper_polynomial_ascending_in_type_count": strings(polynomial),
        "all_ones_upper_at_count_lower_bound": str(at_lower),
        "common_conjugate_switch_on_type107": True,
        "actual_type107_reference_exists_from_lower_bound": True,
        "rational_projector_sign_parametrization_used": False,
    }
    require(saved["capacity_certificate"] == expected_capacity, "Complete producer residual capacity certificate")
    RESULT["verified_capacity_certificate"] = expected_capacity
    RESULT["source_sha256"] = hashlib.sha256(raw).hexdigest()
    RESULT["producer_sha256"] = EXPECTED_PRODUCER_SHA256
    RESULT["artifact_sha256"] = {RECORD: RESULT["source_sha256"]}
    budget()


def main():
    verify_input_chain()
    minimal, minimal_derivative, target = reconstruct_spectrum_and_target()
    leaf, partition = verify_branch_coverage()
    evidence = reconstruct_certificate(leaf, partition, minimal, minimal_derivative, target)
    compare_producer(evidence)
    RESULT["reconstructed_certificate"] = evidence
    RESULT["parent_excluded"] = True
    RESULT["audit_complete"] = True
    RESULT["audit"] = "pass"


if __name__ == "__main__":
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, WORKING_DEADLINE - time.process_time()))
    try:
        main()
    except BaseException as error:
        RESULT["audit_complete"] = False
        RESULT["audit"] = "fail"
        RESULT["parent_excluded"] = False
        RESULT["failure"] = str(error)
    RESULT["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    RESULT["cpu_seconds_before_output"] = time.process_time()
    if RESULT["cpu_seconds_before_output"] >= WORKING_DEADLINE:
        RESULT["audit_complete"] = False
        RESULT["audit"] = "fail"
        RESULT["parent_excluded"] = False
        RESULT["failure"] = "Working CPU deadline reached before output"
    payload = json.dumps(RESULT, indent=2) + "\n"
    require(not (ROOT / OUTPUT).exists(), "Audit output already exists; no overwrite authorized")
    with (ROOT / OUTPUT).open("x") as handle:
        handle.write(payload)
    after_output = time.process_time()
    require(after_output < WORKING_DEADLINE or not RESULT["audit_complete"],
            "Working CPU deadline reached during output; audit execution failed")
    RESULT["cpu_seconds_including_import_and_output"] = after_output
    print(json.dumps({key: RESULT[key] for key in ("audit", "audit_complete", "parent_excluded",
                                                 "failure", "cpu_seconds_before_output",
                                                 "cpu_seconds_including_import_and_output")}))
    signal.setitimer(signal.ITIMER_PROF, 0)
    if not RESULT["audit_complete"]:
        raise SystemExit(1)
