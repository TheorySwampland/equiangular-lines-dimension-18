"""Independent bounded arithmetic audit of the fixed source25 hand certificate.

The arithmetic core was authored before reading the source25 producer.
Execution requires a separate GO after the producer succeeds.  Root exhaustion
and universal dual-lattice arguments are bound hand-proof dependencies, not
searches performed by this checker.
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
DEADLINE = 0.75
STEM = "spectral_quadratic_field_no_integer_preflight_source25"
PRODUCER_SHA256 = "261bcdbb81215dbbd3ce8d9fbc5d2f25a5df6ecc3b1b3c3e82869d78aa8f69f4"
PRODUCER_OUTPUT_SHA256 = "ff522e7b102a0e3fa77ce730fa1c181d61e524114adc81c1245588eea10336f0"
FRAME = "spectral_quadratic_field_frame.json"
PROFILE = "spectral_quadratic_field_profile.json"
B22_AUDIT = "spectral_quadratic_field_audit.json"
FACTOR = "spectral_resultant_squareclass_profile.json"
FACTOR_AUDIT = "spectral_resultant_squareclass_profile_audit.json"
SUPPORT = "spectral_projection_support.json"
SUPPORT_AUDIT = "spectral_projection_support_audit.json"
ORDINARY = "spectral_deletion_resume_record/c043c4e615e9bc96ec66b5089c61e0e615d045cdc2646cb5117fd2ae0a07195d.json"
OLD_PROJECTION = "spectral_low_rank_projection_screen_record/source-25.json"
PARTIAL_THEORY = STEM + "_theory_audit.md"
ROOT_THEORY = STEM + "_root_theory_audit.md"
COMMON_THEORY = "spectral_quadratic_field_theory_audit.md"
FIXED = {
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
    ORDINARY: "4b97a189eaf0c94d7e43f0823eaad089d8af0d84429ba74aae5c803febc9f9b1",
    OLD_PROJECTION: "ccccd03b0bbbc723f6924d4af475360bd092e60def6a5eb69d522f2d230e2efd",
    PARTIAL_THEORY: "324eb8a88bc0328a722c19cfebd0021b457ddb147b7b2ecfec990c4463ddc666",
    ROOT_THEORY: "5123d8ac6e764970c5f393a5f108f0b9160af7084dafe3bfee0b80717350e6cc",
    COMMON_THEORY: "ee8d49c2be4d78adb657e451c152cf5fb7cf264a0032804116170804946fb11c",
}
TYPE = [0, 3, 26, 35, 78, 80]
COLUMN = [
    [1, 2, -7, -9, 9, 3], [1, 2, -7, -9, 12, -4],
    [1, 2, -7, -5, 0, -6], [1, 2, -7, -5, 9, -27],
    [1, 2, -7, 3, 0, -66], [1, 2, -7, 4, 0, 72],
]
TARGET = [59, 118, -413, -502, 576, 0]
ORIGIN = [24, 30, 4, 0, 0, 1]
DIRECTION_D = [3, -3, -1, 1, 0, 0]
DIRECTION_E = [8, -6, -3, 0, 1, 0]
IDENTITY = {
    "inherited_branch_index": 0, "support_case_index": 1, "family": "rank_two",
    "source_file": OLD_PROJECTION, "source_sha256": FIXED[OLD_PROJECTION],
    "projection_joint_class_index": 2,
}
DOCUMENT = {}
RESULT = {
    "source_id": 25,
    "scope": "Six fixed source25 columns, six h/beta identities, 21 quadratic kernel entries, two fixed five-root representatives",
    "audit": "incomplete", "audit_complete": False, "parent_excluded": False, "failure": None,
    "budget_whole_process_cpu_seconds": 1,
    "working_cpu_deadline_seconds_including_import_hash_and_output": DEADLINE,
    "producer_or_old_auditor_imported_or_executed": False,
    "linear_programs_run": False, "factorization_or_field_classification_run": False,
    "root_or_dual_vector_catalog_or_search_run": False,
    "count_or_sign_or_Seidel_entry_enumeration_run": False,
    "other_source_arithmetic_run": False,
    "new_affine_elimination_run": False,
    "ade_exhaustion_and_universal_dual_argument_are_bound_hand_dependencies": True,
}


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired("Working CPU deadline reached")


def require(condition, description):
    if not condition:
        raise ValueError(description)


def budget():
    require(time.process_time() < DEADLINE, "Working CPU budget exhausted")


def rational(values):
    return [Fraction(value) for value in values]


def encode(value):
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, dict):
        return {str(key): encode(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [encode(item) for item in value]
    return value


def one_source(document):
    matches = [row for row in document["candidate"] if row["source_id"] == 25]
    require(len(matches) == 1, "Unique source25 identity")
    return matches[0]


def dot(left, right):
    require(len(left) == len(right), "Dot-product dimension")
    return sum(a * b for a, b in zip(left, right))


def product(left, right):
    """Dense ascending polynomial convolution, independently implemented."""
    answer = [Fraction(0)] * (len(left) + len(right) - 1)
    for i, coefficient in enumerate(left):
        for j, other in enumerate(right):
            answer[i + j] += coefficient * other
    return answer


def derivative(poly):
    return [k * poly[k] for k in range(1, len(poly))]


def value(poly, argument):
    return sum(coefficient * argument**k for k, coefficient in enumerate(poly))


def transform_deletion(descending):
    require(len(descending) == 5, "Degree-four normalized deletion input")
    ascending = list(reversed(descending))
    return [sum(ascending[j] * 2 ** (4 - j) * comb(j, k) * (-11) ** (j - k)
                for j in range(k, 5)) for k in range(5)]


def field_product(left, right):
    a, b = left
    c, d = right
    return [a * c - 86 * b * d, a * d + b * c + 21 * b * d]


def field_norm(element):
    a, b = element
    return a * a + 21 * a * b + 86 * b * b


def field_inverse(element):
    a, b = element
    norm = field_norm(element)
    require(norm != 0, "Nonzero quadratic divisor")
    return [(a + 21 * b) / norm, -b / norm]


def residue(poly):
    answer = [Fraction(0), Fraction(0)]
    monomial = [Fraction(1), Fraction(0)]
    for coefficient in poly:
        answer = [answer[j] + coefficient * monomial[j] for j in range(2)]
        monomial = field_product(monomial, [Fraction(0), Fraction(1)])
    return answer


def trace(element):
    return 2 * element[0] + 21 * element[1]


def verify_input():
    for name, expected in FIXED.items():
        raw = (ROOT / name).read_bytes()
        require(hashlib.sha256(raw).hexdigest() == expected, "Frozen input digest: " + name)
        if name.endswith(".json"):
            DOCUMENT[name] = json.loads(raw)
        budget()
    audit = DOCUMENT[B22_AUDIT]
    for flag in ("audit_complete", "profile_audit_complete", "frame_audit_complete",
                 "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"):
        require(audit[flag] is True, "Complete incoming B22 audit: " + flag)
    require(audit["failure"] is None and audit["pending_source_id"] == [], "No pending incoming audit")
    for name in (FRAME, PROFILE):
        require(audit["artifact_sha256"][name] == FIXED[name], "Bound B22 artifact")
    for manifest in ("verified_profile_input_sha256", "verified_frame_input_sha256"):
        for name in (FACTOR, FACTOR_AUDIT, SUPPORT, SUPPORT_AUDIT, ORDINARY, OLD_PROJECTION):
            require(audit[manifest][name] == FIXED[name], "Bound B22 inherited input")
    require(DOCUMENT[FACTOR_AUDIT]["audit_complete"] is True
            and DOCUMENT[FACTOR_AUDIT]["factor_profile_complete"] is True, "Complete factor metadata audit")
    require(DOCUMENT[FACTOR_AUDIT]["artifact_sha256"][FACTOR] == FIXED[FACTOR], "Factor producer/audit binding")
    require(DOCUMENT[FACTOR_AUDIT]["input_sha256"] == DOCUMENT[FACTOR]["input_sha256"], "Factor input chain")
    support_audit = DOCUMENT[SUPPORT_AUDIT]
    require(support_audit["audit_complete"] is True and support_audit["audit"] == "pass"
            and support_audit["failure"] is None, "Complete independent support audit")
    require(support_audit["source_sha256"] == FIXED[SUPPORT], "Support producer/audit binding")
    require(support_audit["verified_input_sha256"] == DOCUMENT[SUPPORT]["input_sha256"], "Support input chain")
    RESULT["verified_input_sha256"] = dict(FIXED)


def verify_coverage():
    frame, profile, audit = [one_source(DOCUMENT[name]) for name in (FRAME, PROFILE, B22_AUDIT)]
    require(frame["complete"] is True and profile["complete"] is True, "Complete source25 records")
    require(audit["profile_audit"] == audit["frame_audit"] == "pass", "Source25 independent incoming pass")
    require(audit["inherited_branch_count"] == audit["quadratic_factor_count"] == 1,
            "Exactly one inherited source25 quadratic branch")
    require(audit["joint_leaf_count_before_lp"] == audit["verified_joint_leaf_count"] == 1,
            "Exactly one fully audited source25 leaf")
    require(audit["support_rejected_branch_count"] == 0
            and audit["inherited_support_rejected_branch"] == profile["support_rejected_branch"] == [],
            "No omitted source25 support-rejected branch")
    require(len(frame["branch"]) == len(profile["branch"]) == 1, "Exact inherited branch count")
    branch = frame["branch"][0]
    require(branch["inherited_projection_identity"] == IDENTITY, "Full retained projection identity")
    require(branch["before_field_allowed_deletion_index"] == TYPE
            and branch["omitted_all_zero_joint_class"] == [], "Full original domain without omitted zero leaf")
    require(len(branch["leaf"]) == 1, "Exact retained field leaf count")
    leaf = branch["leaf"][0]
    expected = {"inherited_projection_identity": IDENTITY, "joint_leaf_index": 0,
                "field_class_index_by_factor": [0], "allowed_deletion_index": TYPE,
                "configuration_status": "rationally feasible"}
    require(audit["verified_leaf_identity"] == [expected], "Full audited leaf identity")
    require(leaf["joint_leaf_index"] == 0 and leaf["field_class_index_by_factor"] == [0]
            and leaf["allowed_deletion_index"] == TYPE
            and leaf["configuration"]["status"] == "rationally feasible", "Full frame leaf identity")
    require(frame["retained_union_deletion_index"] == audit["retained_union_deletion_index"] == TYPE,
            "Parent retained original indices")
    require(profile["branch"][0]["omitted_joint_class"] == []
            and len(profile["branch"][0]["factor_partition"]) == 1, "No omitted profile alternative")
    partition = profile["branch"][0]["factor_partition"][0]
    require(partition["zero_deletion_index"] == [] and len(partition["class"]) == 1
            and partition["class"][0]["allowed_deletion_index"] == TYPE, "Complete frozen field partition")
    for row in (frame, profile, one_source(DOCUMENT[FACTOR])):
        require(row["ordinary_record_file"] == ORDINARY and row["ordinary_record_sha256"] == FIXED[ORDINARY],
                "Bound source25 ordinary record")
    ordinary = DOCUMENT[ORDINARY]
    require(ordinary["complete"] is True and ordinary["deck_size"] == len(ordinary["deck"]) == 81,
            "Complete ordinary source25 deck")
    require(ordinary["origin"]["original_source_id"] == 25, "Original source25 identity")
    old = DOCUMENT[OLD_PROJECTION]
    require(old["source_id"] == 25 and old["complete"] is True, "Complete old projection source")
    domains = [[5, 30, 53], [9, 29, 74], TYPE]
    require(len(old["candidate"]["joint_class"]) == 3, "Three exact old projection alternatives")
    old_identity = []
    for position, allowed in enumerate(domains):
        status = "rationally feasible" if position == 2 else "infeasible"
        observed = old["candidate"]["joint_class"][position]
        require(observed["allowed_deletion_index"] == allowed
                and observed["configuration"]["status"] == status, "Bound old alternative identity")
        old_identity.append({"projection_joint_class_index": position,
                             "allowed_deletion_index": allowed, "configuration_status": status})
    support = one_source(DOCUMENT[SUPPORT])
    support_audit = one_source(DOCUMENT[SUPPORT_AUDIT])
    require(support["complete"] is True and support_audit["audit"] == "pass", "Bound source25 support audit")
    require(len(support["case"]) == 2 and support["projection_branch_count"] == 1,
            "Exact source25 support coverage")
    require(support["case"][1]["joint_class_index"] == 2
            and support["case"][1]["allowed_deletion_index"] == TYPE
            and support["case"][1]["excluded"] is False, "Sole retained support alternative")
    RESULT["verified_inherited_projection_identity"] = IDENTITY
    RESULT["verified_leaf_identity"] = [expected]
    RESULT["verified_old_projection_joint_identity"] = old_identity
    budget()
    return leaf, partition


def reconstruct_spectrum():
    metadata = one_source(DOCUMENT[FACTOR])
    observed = [(f["polynomial_descending"], f["multiplicity"], f["degree"], f["simple"])
                for f in metadata["factor"]]
    require(observed == [([1, -13], 4, 1, False), ([1, -11], 12, 1, False),
                         ([1, -21, 86], 1, 2, True)], "Actual source25 eigenvalue ranks and simple quadratic")
    require(21**2 - 4 * 86 == 97 and 9**2 < 97 < 10**2, "Irreducible real quadratic discriminant")
    factor = [(rational([5, 1]), 41)]
    factor += [(rational(reversed(f["polynomial_descending"])), f["multiplicity"])
               for f in metadata["factor"]]
    require(sum((len(poly) - 1) * multiplicity for poly, multiplicity in factor) == 59,
            "Actual characteristic-polynomial degree")
    minimal = [Fraction(1)]
    for poly, _ in factor:
        minimal = product(minimal, poly)
    require(len(minimal) == 6 and list(reversed(minimal)) == metadata["minimal_polynomial_descending"],
            "Entire degree-five minimal polynomial")
    for name in (FRAME, PROFILE):
        require(one_source(DOCUMENT[name])["minimal_polynomial_descending"] == list(reversed(minimal)),
                "Bound B22 minimal polynomial")
    numerator = [Fraction(0)] * 5
    for i, (poly, multiplicity) in enumerate(factor):
        others = [Fraction(1)]
        for j, (other, _) in enumerate(factor):
            if i != j:
                others = product(others, other)
        term = product(others, derivative(poly))
        numerator = [numerator[k] + multiplicity * term[k] for k in range(5)]
    target = [Fraction(2**k, 16) * sum(numerator[j] * comb(j, k) * 11 ** (j - k)
                                      for j in range(k, 5)) for k in range(5)]
    target.reverse()
    require(target == DOCUMENT[ORDINARY]["target"] == TARGET[:5], "All original coefficient targets reconstructed")
    minimum_t = [Fraction(1)]
    for poly in ([5, 1], [-3, 1], [-11, 1], [-13, 1]):
        minimum_t = product(minimum_t, rational(poly))
    derivatives = {11: value(derivative(minimal), 11), 13: value(derivative(minimal), 13)}
    require(derivatives == {11: 768, 13: -648}, "Full source25 rational derivatives")
    require(value(derivative(minimum_t), 11) == -256, "Deleted matrix eigenvalue11 projector denominator")
    return {"characteristic_factor": [{"polynomial_descending": list(reversed(poly)), "multiplicity": mu}
                                      for poly, mu in factor],
            "minimal_ascending": minimal, "minimal_derivative_ascending": derivative(minimal),
            "minimal_t_ascending": minimum_t, "ordinary_target": target,
            "mS_prime_at_11_13": derivatives, "mT_prime_at_11": Fraction(-256)}


def reconstruct_field(leaf, partition, spectrum):
    require(len(leaf["factor_frame"]) == 1, "One source25 quadratic frame")
    frame = leaf["factor_frame"][0]
    require(frame["factor_index_in_metadata"] == 2 and frame["factor_polynomial_descending"] == [1, -21, 86]
            and frame["field_class_index"] == 0 and frame["representative_deletion_index"] == 0,
            "Exact source25 quadratic frame")
    h = {i: transform_deletion(DOCUMENT[ORDINARY]["deck"][i]) for i in TYPE}
    h_mod = {i: residue(h[i]) for i in TYPE}
    m_prime_mod = residue(spectrum["minimal_derivative_ascending"])
    require(m_prime_mod == rational(partition["minimal_derivative_mod_factor_ascending"]),
            "Full minimal derivative quadratic residue")
    beta = {i: rational(frame["beta_ascending"][str(i)]) for i in TYPE}
    for i in TYPE:
        require(h_mod[i] == rational(partition["h_mod_factor_ascending"][str(i)]), "Raw h residue at type " + str(i))
        require(beta[i] == rational(partition["class"][0]["beta_ascending"][str(i)]), "Frozen beta identity")
        require(field_product(h_mod[0], field_product(beta[i], beta[i])) == h_mod[i],
                "Independent h0 beta-square identity at type " + str(i))
    require(h_mod[0] != [0, 0], "Nonzero type0 field reference")
    weight = field_product(h_mod[0], field_inverse(m_prime_mod))
    require(weight == rational(partition["class"][0]["reference_trace_weight_ascending"]),
            "Raw reference trace weight")
    weighted = field_product([Fraction(5), Fraction(1)], weight)
    weighted_theta = field_product(weighted, [Fraction(0), Fraction(1)])
    metric = [[trace(weighted), trace(weighted_theta)],
              [trace(weighted_theta), trace(field_product(weighted_theta, [Fraction(0), Fraction(1)]))]]
    require(metric == [[Fraction(2, 9), Fraction(17, 9)], [Fraction(17, 9), Fraction(185, 9)]],
            "Weighted quadratic trace metric")
    kernel = [[Fraction(0)] * 6 for _ in TYPE]
    checked = 0
    for i in range(6):
        for j in range(i, 6):
            entry = trace(field_product(weighted, field_product(beta[TYPE[i]], beta[TYPE[j]])))
            kernel[i][j] = kernel[j][i] = entry
            require(entry == sum(beta[TYPE[i]][a] * metric[a][b] * beta[TYPE[j]][b]
                                 for a in range(2) for b in range(2)), "Trace metric/kernel consistency")
            checked += 1
    require(checked == 21, "Exactly the fixed 21 upper-triangle kernel entries")
    expected_kernel = [rational(row) for row in (
        ["2/9", "1/9", "1/3", 0, "-1/9", 1],
        ["1/9", "5/9", "-1/3", 1, "13/9", 1],
        ["1/3", "-1/3", 1, -1, "-5/3", 1],
        [0, 1, -1, 2, 3, 1],
        ["-1/9", "13/9", "-5/3", 3, "41/9", 1],
        [1, 1, 1, 1, 1, 5],
    )]
    require(kernel == expected_kernel, "Complete six-type weighted kernel")
    norm = [field_norm(beta[i]) for i in TYPE]
    require(norm == rational(frame["norm_by_allowed_index"]) and frame["positive_row_scale"] == 3,
            "Six signed norm coefficients")
    columns = [DOCUMENT[ORDINARY]["deck"][i] + [3 * norm[j]] for j, i in enumerate(TYPE)]
    require(columns == COLUMN == leaf["full_column_by_allowed_index"], "All six original full columns")
    require(spectrum["ordinary_target"] + [Fraction(0)] == rational(leaf["full_target"]) == TARGET,
            "All six full target rows")
    return {"h_ascending": h, "h_mod_q_ascending": h_mod, "minimal_derivative_mod_q": m_prime_mod,
            "beta_ascending": beta, "signed_norm": norm, "reference_weight": weight,
            "weighted_metric": metric, "kernel": kernel, "verified_upper_triangle_entry_count": checked,
            "full_columns": columns}


def verify_count_and_deletion(field, spectrum):
    rows = [list(row) for row in zip(*field["full_columns"])]
    require([dot(row, ORIGIN) for row in rows] == TARGET, "Count affine origin on every row")
    require([dot(row, DIRECTION_D) for row in rows] == [0] * 6, "Count d direction on every row")
    require([dot(row, DIRECTION_E) for row in rows] == [0] * 6, "Count e direction on every row")
    multiplier = [Fraction(x, 873) for x in [261, 0, 0, 45, 14, 6]]
    require([dot(multiplier, column) for column in field["full_columns"]] == [0, 0, 0, 0, 0, 1]
            and dot(multiplier, TARGET) == 1, "Original-row n80=1 multiplier")
    h80_factor = [Fraction(1)]
    for poly in ([-11, 1], [-13, 1], [-13, 1], [-3, 1]):
        h80_factor = product(h80_factor, rational(poly))
    require(h80_factor == field["h_ascending"][80], "Exact distinguished deletion factorization")
    beta = field["beta_ascending"]
    g = [beta[i][0] + 10 * beta[i][1] for i in TYPE]
    require(g == [1, 1, 1, 1, 1, 5], "Common switched distinguished vector")
    norm_g = [x * x for x in g]
    require(dot(norm_g, ORIGIN) == 83 and dot(norm_g, DIRECTION_D) == dot(norm_g, DIRECTION_E) == 0,
            "Distinguished vector norm over the full count family")
    g_inner = 15 * beta[80][0] + 174 * beta[80][1]
    require(g_inner == 83 and 58 + 25 == 83, "Euclidean norm-equality distinguished-row certificate")
    w = [3 * beta[i][1] - 1 for i in TYPE[:-1]]
    require(w == [-1, 0, -2, 1, 2], "Remaining type main vector")
    w_square = [x * x for x in w]
    require(dot(w, ORIGIN[:-1]) == -32 and dot(w_square, ORIGIN[:-1]) == 40,
            "Main vector first and second moments")
    for direction in (DIRECTION_D, DIRECTION_E):
        require(dot(w, direction[:-1]) == dot(w_square, direction[:-1]) == 0,
                "Main vector moment identity across the affine family")
    p11 = [Fraction(value(field["h_ascending"][i], 11), spectrum["mS_prime_at_11_13"][11]) for i in TYPE]
    p13 = [Fraction(value(field["h_ascending"][i], 13), spectrum["mS_prime_at_11_13"][13]) for i in TYPE]
    require(p11 == rational(["3/16", "1/4", 0, "3/16", 0, 0]), "All six rational11 projector diagonals")
    require(p13 == rational(["8/81", "2/81", "2/9", 0, "2/81", 0]), "All six rational13 projector diagonals")
    z = [16 * entry for entry in p11]
    r = [18 * entry for entry in p13]
    q = [field["kernel"][i][i] for i in range(6)]
    require([z[i] + r[i] + q[i] for i in range(6)] == [5] * 6, "All six weighted diagonal decompositions")
    require(r == rational(["16/9", "4/9", 4, 0, "4/9", 0]), "Residual projector diagonal")
    require(Fraction(4, 3)**2 == r[2] * r[1], "C-B Cauchy equality value")
    mixed = Fraction(-2, 3) / 3
    forbidden = [Fraction(1) - Fraction(1, 3), Fraction(-1) - Fraction(1, 3)]
    require(mixed == Fraction(-2, 9) and all(x.denominator == 3 for x in forbidden),
            "Mixed B pair has a forbidden non-dyadic Z entry")
    require(18 - 2 * 3 == 12 > 0 and (30 - 3 * 3) - (21 - 3 * 3) == 9,
            "Affine C-B degree bounds leave a neighbor and a nonneighbor")
    require(-2 - 13 == -15 > -20 and 22 - 4 * 2 == 14, "e=1 degree and weighted-degree contradiction")
    require(36 - 2 * 16 == 4, "Quarter-denominator intersection certificate")
    root_lower = -4 * Fraction(4, 9) + Fraction(2, 9)
    root_upper = 4 * Fraction(4, 9) + Fraction(2, 9)
    require(root_lower == Fraction(-14, 9) and root_upper == 2,
            "Integral root-Gram entry bounds")
    return {
        "count": {"full_rows": rows, "full_target": rational(TARGET), "origin": rational(ORIGIN),
                  "direction_d": rational(DIRECTION_D), "direction_e": rational(DIRECTION_E),
                  "multiplier": multiplier, "multiplier_columns": rational([0, 0, 0, 0, 0, 1]),
                  "multiplier_target": Fraction(1)},
        "deletion80": {"h_factor_ascending": h80_factor, "g_value": g,
                       "g_norm_squared": Fraction(83), "Gg80": g_inner,
                       "w_value": w, "w_sum": Fraction(-32), "w_norm_squared": Fraction(40)},
        "projector": {"P11": p11, "P13": p13, "Z": z, "R": r, "Q_diagonal": q},
        "mixed_B": {"C_B_nonedge": Fraction(4, 3), "C_B_edge": Fraction(-2, 3),
                    "B_B_value": mixed, "forbidden_Z": forbidden, "degree_lower": 12,
                    "nonneighbor_lower": 9, "root_off_diagonal_lower": root_lower,
                    "root_off_diagonal_upper": root_upper, "root_allowed_integer_entry": [-1, 0, 1, 2]},
    }


def inner(left, right, metric):
    require(len(left) == len(right) == len(metric), "Root coordinate dimension")
    return sum(a * b * weight for a, b, weight in zip(left, right, metric))


def root_case(name):
    weights = [4, 4, 4, 4, 2]
    if name == "A4+A1":
        metric = rational([1, 1, 1, 1, 1, 2])
        roots = [rational(row) for row in [
            [1, 0, 0, 0, -1, 0], [0, 1, 0, 0, -1, 0],
            [0, 0, -1, 0, 1, 0], [0, 0, 0, -1, 1, 0], [0, 0, 0, 0, 0, 1],
        ]]
        expected_gram = [rational(row) for row in [
            [2, 1, -1, -1, 0], [1, 2, -1, -1, 0],
            [-1, -1, 2, 1, 0], [-1, -1, 1, 2, 0], [0, 0, 0, 0, 2],
        ]]
        signs = [1, 1, -1, -1]
        inverse = [[Fraction(int(i == j)) - Fraction(signs[i] * signs[j], 5)
                    for j in range(4)] + [Fraction(0)] for i in range(4)]
        inverse.append(rational([0, 0, 0, 0, "1/2"]))
        probe = rational(["-1/5", "-1/5", "-1/5", "-1/5", "4/5", 0])
    else:
        require(name == "A2+A2+A1", "Only the two authorized fixed root representatives")
        metric = rational([1, 1, 1, 1, 1, 1, 2])
        roots = [rational(row) for row in [
            [1, -1, 0, 0, 0, 0, 0], [0, 1, -1, 0, 0, 0, 0],
            [0, 0, 0, 1, -1, 0, 0], [0, 0, 0, 0, 1, -1, 0], [0, 0, 0, 0, 0, 0, 1],
        ]]
        expected_gram = [rational(row) for row in [
            [2, -1, 0, 0, 0], [-1, 2, 0, 0, 0],
            [0, 0, 2, -1, 0], [0, 0, -1, 2, 0], [0, 0, 0, 0, 2],
        ]]
        inverse = [rational(row) for row in [
            ["2/3", "1/3", 0, 0, 0], ["1/3", "2/3", 0, 0, 0],
            [0, 0, "2/3", "1/3", 0], [0, 0, "1/3", "2/3", 0], [0, 0, 0, 0, "1/2"],
        ]]
        probe = rational([0, 0, 0, 0, 0, 0, 1])
    gram = [[inner(left, right, metric) for right in roots] for left in roots]
    require(gram == expected_gram, "Fixed root Gram: " + name)
    require([[dot(gram[i], [inverse[k][j] for k in range(5)]) for j in range(5)]
             for i in range(5)] == [[int(i == j) for j in range(5)] for i in range(5)],
            "Explicit inverse-Gram rank-five certificate: " + name)
    v = [sum(weights[i] * roots[i][j] for i in range(5)) for j in range(len(metric))]
    height = [inner(root, v, metric) for root in roots]
    require(sum(weights) == 18 and inner(v, v, metric) == 72 and height == [4] * 5,
            "Root count, V norm and all five heights: " + name)
    probe_norm = inner(probe, probe, metric)
    v_probe = inner(v, probe, metric)
    m_probe = [sum(weights[i] * roots[i][j] * inner(roots[i], probe, metric)
                   for i in range(5)) for j in range(len(metric))]
    moment = 18 * probe_norm - inner(probe, m_probe, metric) / 4 - v_probe * v_probe / 8
    result = {"name": name, "ambient_metric_diagonal": metric, "root": roots,
              "multiplicity": weights, "gram": gram, "inverse_gram_certificate": inverse,
              "rank": 5, "total_root_count": 18, "V": v, "V_norm_squared": inner(v, v, metric),
              "root_height": height, "probe": probe, "probe_norm_squared": probe_norm,
              "V_probe": v_probe, "M_B_probe": m_probe, "probe_second_moment": moment,
              "exhaustion_proof_dependency": {"file": ROOT_THEORY, "sha256": FIXED[ROOT_THEORY]}}
    if name == "A4+A1":
        require(probe_norm == Fraction(4, 5) and v_probe == 0
                and m_probe == [20 * coordinate for coordinate in probe], "A4 central probe certificate")
        require(moment == Fraction(52, 5) and 4 * moment == Fraction(208, 5), "A4 nonintegral coordinate-square sum")
        require((4 * moment).denominator == 5, "A4 exact integrality contradiction")
        result["contradiction"] = {"required_integer_square_sum": 4 * moment, "denominator": 5}
    else:
        require(probe_norm == 2 and v_probe == 4
                and m_probe == [4 * coordinate for coordinate in probe], "A1 coordinate probe certificate")
        coordinate_second_moment = moment / 4
        z_sum = 4 * v[-1]
        z_square_sum = 4 * coordinate_second_moment
        require(coordinate_second_moment == 8 and z_sum == 8 and z_square_sum == 32,
                "A1 coordinate first and second moments")
        require(z_sum + z_square_sum == 40 and 40 % 6 != 0, "A2+A2+A1 count congruence contradiction")
        result["contradiction"] = {"xi_A1_coordinate_second_moment": coordinate_second_moment,
                                   "z_sum": z_sum, "z_square_sum": z_square_sum,
                                   "allowed_z_from_bound_hand_proof": [-1, 0, 2],
                                   "six_times_n2": Fraction(40), "integer_solution": False}
    budget()
    return result


def compare_producer(evidence):
    # Only this adapter was written after reading the independently frozen producer.
    producer_source = ROOT / (STEM + ".py")
    producer_output = ROOT / (STEM + ".json")
    require(hashlib.sha256(producer_source.read_bytes()).hexdigest() == PRODUCER_SHA256,
            "Bound statically reviewed producer source")
    raw = producer_output.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == PRODUCER_OUTPUT_SHA256,
            "Bound successful producer output; separate root GO is required")
    produced = json.loads(raw)
    require(produced["source_id"] == 25 and produced["failure"] is None, "Source25 successful producer")
    for flag in ("assessment_complete", "parent_excluded", "complete_incoming_coverage_verified"):
        require(produced[flag] is True, "Complete producer flag: " + flag)
    for flag in ("independent_audit_complete", "new_square_decisions_run", "integer_or_polynomial_factorization_run",
                 "linear_programs_run", "count_vector_enumeration_run", "sign_assignment_search_run",
                 "kernel_support_search_run", "root_lattice_search_run", "dual_vector_catalog_run",
                 "old_classification_or_auditor_replayed", "other_parent_arithmetic_run"):
        require(produced[flag] is False, "No unapproved producer operation: " + flag)
    require(produced["budget_whole_process_cpu_seconds"] == 1
            and produced["working_cpu_deadline_seconds_including_import"] == DEADLINE
            and 0 < produced["elapsed_cpu_seconds_including_import_before_output"] < DEADLINE,
            "Declared and observed bounded producer CPU")
    require(produced["producer_sha256"] == PRODUCER_SHA256 and produced["input_sha256"] == FIXED,
            "Complete producer source and input manifest")
    require(produced["theory_dependency_sha256"] == {name: FIXED[name] for name in
                                                    (PARTIAL_THEORY, ROOT_THEORY, COMMON_THEORY)},
            "Complete bound hand-proof dependencies")
    require(produced["inherited_projection_identity"] == IDENTITY
            and produced["inherited_leaf_identity"] == RESULT["verified_leaf_identity"]
            and produced["allowed_deletion_index"] == TYPE and produced["ordinary_record_file"] == ORDINARY,
            "Producer complete incoming identity")

    def same(observed, expected, label):
        if isinstance(expected, dict):
            require(isinstance(observed, dict) and set(observed) == set(expected), "Exact saved keys: " + label)
            for key in expected:
                same(observed[key], expected[key], label + "." + str(key))
        elif isinstance(expected, (list, tuple)):
            require(isinstance(observed, list) and len(observed) == len(expected), "Exact saved length: " + label)
            for position, item in enumerate(expected):
                same(observed[position], item, label + "[" + str(position) + "]")
        elif isinstance(expected, (Fraction, int)) and not isinstance(expected, bool):
            require(not isinstance(observed, (bool, float)) and Fraction(observed) == expected,
                    "Exact saved rational: " + label)
        else:
            require(observed == expected, "Exact saved value: " + label)

    certificate = produced["certificate"]
    require(set(certificate) == {"spectrum", "field", "count", "projector", "deletion80", "mixed_B", "root_case",
                                 "ADE_classification_proof_dependency", "dual_integrality_proof_dependency"},
            "Complete producer certificate section coverage")
    spectrum, field = evidence["spectrum"], evidence["field"]
    same(certificate["spectrum"], {
        "factor": spectrum["characteristic_factor"],
        "minimal_polynomial_descending": list(reversed(spectrum["minimal_ascending"])),
        "ordinary_target": spectrum["ordinary_target"],
        "m_S_prime_at_11": spectrum["mS_prime_at_11_13"][11],
        "m_S_prime_at_13": spectrum["mS_prime_at_11_13"][13],
        "m_T_prime_at_11": spectrum["mT_prime_at_11"],
        "T_minimal_polynomial_descending": list(reversed(spectrum["minimal_t_ascending"])),
    }, "spectrum")
    same(certificate["field"], {
        "original_Q_descending": [DOCUMENT[ORDINARY]["deck"][i] for i in TYPE],
        "h_descending": [list(reversed(field["h_ascending"][i])) for i in TYPE],
        "h_mod_q_ascending": [field["h_mod_q_ascending"][i] for i in TYPE],
        "m_prime_mod_q_ascending": field["minimal_derivative_mod_q"],
        "beta_ascending": [field["beta_ascending"][i] for i in TYPE],
        "beta_square_ascending": [field_product(field["beta_ascending"][i], field["beta_ascending"][i]) for i in TYPE],
        "norm": field["signed_norm"], "reference_trace_weight_ascending": field["reference_weight"],
        "weighted_trace_weight_ascending": field_product(rational([5, 1]), field["reference_weight"]),
        "weighted_trace_metric": field["weighted_metric"], "weighted_kernel": field["kernel"],
        "fixed_upper_triangle_entry_count": field["verified_upper_triangle_entry_count"],
    }, "field")

    count = evidence["count"]
    saved_count = certificate["count"]
    require(set(saved_count) == {"full_column", "full_target", "original_row_multiplier_n80", "affine_origin",
                                 "affine_direction_d", "affine_direction_e", "rref", "left_transform",
                                 "pivot_column", "rank", "integer_parameter_domain"}, "Complete saved count certificate")
    require(isinstance(saved_count["left_transform"], list) and len(saved_count["left_transform"]) == 6
            and all(isinstance(row, list) and len(row) == 6 for row in saved_count["left_transform"]),
            "Six-by-six saved left transform")
    left = [rational(row) for row in saved_count["left_transform"]]
    pivots = [0, 1, 2, 5]
    reduced = []
    for column in pivots:
        row = [Fraction(int(j == column)) for j in range(6)]
        row[3], row[4] = -count["direction_d"][column], -count["direction_e"][column]
        reduced.append(row)
    reduced += [rational([0] * 6), rational([0] * 6)]
    require([[dot(row, column) for column in zip(*count["full_rows"])] for row in left] == reduced,
            "Direct saved row-transform certificate; no elimination replay")
    transformed_target = [count["origin"][i] for i in pivots] + rational([0, 0])
    require([dot(row, count["full_target"]) for row in left] == transformed_target,
            "Direct transformed full-target certificate")
    require(count["direction_d"][3] == count["direction_e"][4] == 1
            and count["direction_d"][4] == count["direction_e"][3] == 0,
            "Two independent null directions and all four witnessed pivots prove exact rank four")
    same(saved_count, {
        "full_column": field["full_columns"], "full_target": count["full_target"],
        "original_row_multiplier_n80": count["multiplier"], "affine_origin": count["origin"],
        "affine_direction_d": count["direction_d"], "affine_direction_e": count["direction_e"],
        "rref": reduced, "left_transform": left, "pivot_column": pivots, "rank": 4,
        "integer_parameter_domain": "e in {0,1}; 0 <= d <= 4-3e",
    }, "count")
    evidence["saved_affine_completeness_certificate"] = {
        "left_transform": left, "rref": reduced, "transformed_target": transformed_target,
        "pivot_column": pivots, "free_column": [3, 4], "rank": 4,
        "new_elimination_performed": False,
    }
    projector = evidence["projector"]
    same(certificate["projector"], {"P11_diagonal": projector["P11"], "P13_diagonal": projector["P13"],
                                     "Z_diagonal": projector["Z"], "R_diagonal": projector["R"],
                                     "Q_diagonal": projector["Q_diagonal"]}, "projector")
    deletion = evidence["deletion80"]
    same(certificate["deletion80"], {
        "h_factor_descending": [[1, -11], [1, -13], [1, -13], [1, -3]],
        "T_spectrum": [[-5, 40], [3, 1], [11, 12], [13, 5]],
        "g_type_value": deletion["g_value"],
        "Gg_type_value": [15 * field["beta_ascending"][i][0] + 174 * field["beta_ascending"][i][1] for i in TYPE],
        "g_squared_norm": deletion["g_norm_squared"], "w_type_value": deletion["w_value"],
        "w_squared_norm": deletion["w_norm_squared"], "w_sum": deletion["w_sum"],
        "T_row_sum_type_value": [13 + 8 * w for w in deletion["w_value"]],
        "e1_degree": 14, "e1_required_neighbor_weight": -20, "e1_lower_neighbor_weight": -15,
    }, "deletion80")
    mixed = evidence["mixed_B"]
    same(certificate["mixed_B"], {
        "C_B_nonedge_R": mixed["C_B_nonedge"], "C_B_edge_R": mixed["C_B_edge"], "mixed_B_R": mixed["B_B_value"],
        "forbidden_Z": mixed["forbidden_Z"], "Z_T_polynomial_denominator": 16,
        "C_B_degree_lower_affine_d": [18, -2], "C_B_degree_upper_affine_d": [21, -3],
        "B_count_affine_d": [30, -3], "R_polynomial_denominator": 36,
        "Q_denominator_bound": 9, "Z_common_denominator_bound": 4,
        "root_off_diagonal_interval": [mixed["root_off_diagonal_lower"], mixed["root_off_diagonal_upper"]],
        "root_integer_off_diagonal_value": mixed["root_allowed_integer_entry"],
    }, "mixed_B")
    require(len(certificate["root_case"]) == 2
            and [row["name"] for row in certificate["root_case"]] == ["A2+A2+A1", "A4+A1"],
            "Exactly the two saved fixed representatives")
    roots = {row["name"]: row for row in evidence["root_case"]}
    for saved in certificate["root_case"]:
        row = roots[saved["name"]]
        expected = {
            "name": row["name"], "root_ambient_coordinate": row["root"],
            "ambient_metric_diagonal": row["ambient_metric_diagonal"], "multiplicity": row["multiplicity"],
            "gram": row["gram"], "rank": row["rank"], "V": row["V"], "V_squared_norm": row["V_norm_squared"],
            "root_height": row["root_height"], "probe": row["probe"], "probe_squared_norm": row["probe_norm_squared"],
            "V_dot_probe": row["V_probe"], "M_B_probe": row["M_B_probe"],
            "probe_eigenvalue": 20 if row["name"] == "A4+A1" else 4,
            "A_first_moment_on_probe": 2 * row["V_probe"], "A_second_moment_on_probe": row["probe_second_moment"],
        }
        if row["name"] == "A4+A1":
            expected["forced_integer_square_sum"] = row["contradiction"]["required_integer_square_sum"]
        else:
            expected["allowed_A1_coordinate"] = row["contradiction"]["allowed_z_from_bound_hand_proof"]
            expected["integer_count_equation"] = {"coefficient": 6, "target": row["contradiction"]["six_times_n2"],
                                                   "target_mod_coefficient": 4}
        same(saved, expected, "root_case." + row["name"])
    for key in ("ADE_classification_proof_dependency", "dual_integrality_proof_dependency"):
        require(certificate[key] == ROOT_THEORY, "Bound universal proof dependency: " + key)
    RESULT["verified_producer_source_sha256"] = PRODUCER_SHA256
    RESULT["verified_producer_output_sha256"] = PRODUCER_OUTPUT_SHA256
    RESULT["complete_incoming_coverage_verified"] = True
    RESULT["all_saved_certificate_sections_verified"] = True
    budget()


def main():
    verify_input()
    leaf, partition = verify_coverage()
    spectrum = reconstruct_spectrum()
    field = reconstruct_field(leaf, partition, spectrum)
    arithmetic = verify_count_and_deletion(field, spectrum)
    evidence = {"spectrum": spectrum, "field": field, **arithmetic,
                "root_case": [root_case("A4+A1"), root_case("A2+A2+A1")]}
    compare_producer(evidence)
    RESULT["reconstructed_certificate"] = encode(evidence)
    RESULT["audit"] = "pass"
    RESULT["audit_complete"] = True
    RESULT["parent_excluded"] = True


def fail_closed(error):
    RESULT["audit"] = "fail"
    for flag in ("audit_complete", "parent_excluded", "complete_incoming_coverage_verified",
                 "all_saved_certificate_sections_verified"):
        RESULT[flag] = False
    RESULT["failure"] = {"kind": type(error).__name__, "message": str(error)}


def write_result(stream):
    RESULT["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    RESULT["cpu_seconds_before_output"] = time.process_time()
    payload = json.dumps(encode(RESULT), indent=2) + "\n"
    stream.seek(0)
    stream.truncate()
    stream.write(payload)
    stream.flush()
    return time.process_time()


def log_result(after_output):
    print(json.dumps({"audit": RESULT["audit"], "audit_complete": RESULT["audit_complete"],
                      "parent_excluded": RESULT["parent_excluded"], "failure": RESULT["failure"],
                      "cpu_seconds_before_output": RESULT["cpu_seconds_before_output"],
                      "cpu_seconds_including_import_and_output": after_output}), flush=True)


if __name__ == "__main__":
    output = ROOT / (STEM + "_numeric_audit.json")
    require(not output.exists(), "Audit output exists; no replay or overwrite authorized")
    with output.open("x") as stream:
        signal.signal(signal.SIGPROF, expire)
        signal.setitimer(signal.ITIMER_PROF, max(0.001, DEADLINE - time.process_time()))
        try:
            main()
            budget()
            after_output = write_result(stream)
            require(after_output < DEADLINE, "Working CPU deadline reached during serialization or output")
            log_result(after_output)
            budget()
            signal.setitimer(signal.ITIMER_PROF, 0)
        except BaseException as error:
            fail_closed(error)
            signal.setitimer(signal.ITIMER_PROF, 0)
            # Only this run's exclusively created handle is rewritten on failure.
            # The hard whole-process CPU limit remains active during failure output.
            after_output = write_result(stream)
            log_result(after_output)
    if not RESULT["audit_complete"]:
        raise SystemExit(1)
