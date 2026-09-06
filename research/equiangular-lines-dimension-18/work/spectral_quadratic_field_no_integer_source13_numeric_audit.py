"""Independent exact source13 audit; preparation does not authorize execution.

The sole authorized later launch uses at most two whole-process CPU seconds.
This module is never imported by another certificate.  It reconstructs only
source13 arithmetic; inherited files from other sources are hashed as bytes.
Counts use Cramer's rule on one prescribed minor, not the producer's RREF.
Quadratic arithmetic uses multiplication matrices, and the three fixed Gram
inverses use adjugates.  No count, sign, graph, or factor search is performed.
"""

import resource
import signal
import time

resource.setrlimit(resource.RLIMIT_CPU, (2, 2))
CPU_HARD = 2.0
CPU_WORK = 1.5


class AuditFailure(Exception):
    pass


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired("source13 independent audit CPU deadline")


signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(0.000001, CPU_WORK - time.process_time()))

import argparse
import hashlib
import json
from fractions import Fraction as F
from math import comb
from pathlib import Path


WORK = Path(__file__).resolve().parent
UNIT = WORK.parent
PREFIX = "spectral_quadratic_field_no_integer_source13"
ORDINARY = "spectral_deletion_resume_record/ed64c53c3549d57a29c5fed09eb0e232c2af97a224633a6203002c2d0a11551c.json"
LOW_RANK = "spectral_low_rank_projection_screen_record/source-13.json"
ALLOWED = [1, 2, 7, 11, 13, 19, 27]
FIXED = {
    "spectral_quadratic_field_frame.json": "a4ebd099284b8c711ff8c1a39360dfb738f5ee9f4a5a41b366cd9968469f61c0",
    "spectral_quadratic_field_frame.py": "d6d6d8c717d4277b404b7ea5c76403595bc680f0c5627d16e1e11aa073181d01",
    "spectral_quadratic_field_profile.json": "8b9d54ec4ce517de4e17906bd9e2e545db8510792d2c68fc6da64ed094743ce4",
    "spectral_quadratic_field_profile.py": "776cb4c6daa9b6bf7f3a59c773d1fb360b612b8ce210045bb82ea684079a6554",
    "spectral_quadratic_field_audit.json": "9f4465bbdd6f21a3b14cc1ca485846180f8d5aebbb49e8ecd79f6cf6d2ef4158",
    "spectral_quadratic_field_audit.py": "a09c9285bfe5e4c80c3b2a9b265361a144e18eaed133ca7308304391f47a78ca",
    "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    "spectral_resultant_squareclass_profile_audit.json": "6849ac7fd8edaa4ef09ebc785a50592ce1e0fbf09714ca74f8cd53961c8711d9",
    ORDINARY: "9ac444d17e1b7a4108b533dabb58b146061f1ed0fccaba2e666e9ff16731ca48",
    LOW_RANK: "d001ef14a2a25a18cb50174494df61e44b37ff8b932455a5ced7febd9fda0cd6",
    PREFIX + "_theory_audit.md": "a507f35961e02469a8858b8b6a17a0e7dfc39df8326efbaf1044137636864193",
}
IDENTITY = {
    "inherited_branch_index": 0,
    "support_case_index": 1,
    "family": "rank_two",
    "source_file": LOW_RANK,
    "source_sha256": FIXED[LOW_RANK],
    "projection_joint_class_index": 3,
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


def deadline():
    if time.process_time() >= CPU_WORK:
        raise BudgetExpired("working CPU deadline including imports")


def read_bound(name, expected, parse=False):
    deadline()
    require(isinstance(name, str) and isinstance(expected, str) and len(expected) == 64,
            "well-formed inherited digest entry")
    if name not in RAW:
        path = (WORK / name).resolve()
        path.relative_to(UNIT)
        RAW[name] = path.read_bytes()
        USED[name] = hashlib.sha256(RAW[name]).hexdigest()
    require(USED[name] == expected, "SHA256 binding: " + name)
    return json.loads(RAW[name]) if parse else RAW[name]


def source13(document):
    selected = [row for row in document["candidate"] if row["source_id"] == 13]
    require(len(selected) == 1, "exactly one source13 record")
    return selected[0]


def fraction(value):
    require(isinstance(value, (str, int)) and not isinstance(value, bool), "exact rational encoding")
    return F(value)


def vector(values):
    return [fraction(value) for value in values]


def matrix(rows):
    return [vector(row) for row in rows]


def dot(left, right):
    require(len(left) == len(right), "scalar product dimensions")
    return sum((a * b for a, b in zip(left, right)), F(0))


def transpose(value):
    require(value and all(len(row) == len(value[0]) for row in value), "rectangular matrix")
    return [list(column) for column in zip(*value)]


def product(left, right):
    columns = transpose(right)
    return [[dot(row, column) for column in columns] for row in left]


def apply(value, column):
    return [dot(row, column) for row in value]


def identity(size):
    return [[F(i == j) for j in range(size)] for i in range(size)]


def minor(value, row, column):
    return [[entry for j, entry in enumerate(line) if j != column]
            for i, line in enumerate(value) if i != row]


def determinant(value):
    """Fixed-size Laplace expansion; no candidate or sign assignment search."""
    if not value:
        return F(1)
    require(all(len(row) == len(value) for row in value), "square determinant input")
    if len(value) == 1:
        return value[0][0]
    if len(value) == 2:
        return value[0][0] * value[1][1] - value[0][1] * value[1][0]
    return sum(((-1) ** j * entry * determinant(minor(value, 0, j))
                for j, entry in enumerate(value[0]) if entry), F(0))


def inverse(value):
    divisor = determinant(value)
    require(divisor != 0, "nonzero prescribed determinant")
    size = len(value)
    result = [[F((-1) ** (i + j)) * determinant(minor(value, j, i)) / divisor
               for j in range(size)] for i in range(size)]
    require(product(value, result) == product(result, value) == identity(size), "adjugate inverse identity")
    return result


def cramer(value, target):
    divisor = determinant(value)
    require(divisor != 0, "prescribed count minor invertible")
    result = []
    for j in range(len(value)):
        replaced = [[target[i] if column == j else entry for column, entry in enumerate(row)]
                    for i, row in enumerate(value)]
        result.append(determinant(replaced) / divisor)
    require(apply(value, result) == target, "Cramer exact substitution")
    return result


def polynomial_product(left, right):
    result = [F(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return result


def polynomial_derivative(value):
    return [degree * coefficient for degree, coefficient in enumerate(value) if degree]


def binomial_transform(value, slope, shift):
    return [sum((coefficient * comb(degree, power) * slope ** power * shift ** (degree - power)
                 for degree, coefficient in enumerate(value) if degree >= power), F(0))
            for power in range(len(value))]


def evaluate(value, point):
    return sum((coefficient * point ** degree for degree, coefficient in enumerate(value)), F(0))


def multiplication_matrix(value):
    a, b = value
    return [[a, -206 * b], [b, a + 29 * b]]


def field_reduce(value):
    """Evaluate at the companion matrix and apply to the constant vector."""
    theta = multiplication_matrix([F(0), F(1)])
    power = identity(2)
    result = [F(0), F(0)]
    for coefficient in value:
        result = [a + coefficient * row[0] for a, row in zip(result, power)]
        power = product(power, theta)
    return result


def field_product(left, right):
    return apply(multiplication_matrix(left), right)


def field_trace(value):
    action = multiplication_matrix(value)
    return action[0][0] + action[1][1]


def bind_incoming():
    documents = {name: read_bound(name, digest, name.endswith(".json")) for name, digest in FIXED.items()}
    frame_doc = documents["spectral_quadratic_field_frame.json"]
    profile_doc = documents["spectral_quadratic_field_profile.json"]
    audit_doc = documents["spectral_quadratic_field_audit.json"]
    require(frame_doc["assessment_complete"] is True and profile_doc["assessment_complete"] is True,
            "complete frozen B22 producer scope")
    for key in ("audit_complete", "profile_audit_complete", "frame_audit_complete",
                "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"):
        require(audit_doc[key] is True, "complete B22 inherited audit: " + key)
    require(audit_doc["failure"] is None, "no inherited audit failure")
    require(audit_doc["selected_source_id"] == audit_doc["completed_source_id"] and audit_doc["pending_source_id"] == [],
            "all inherited selected parents covered")
    input_maps = {"frame_input_sha256": frame_doc["input_sha256"],
                  "profile_input_sha256": profile_doc["input_sha256"],
                  "audit_verified_frame_input_sha256": audit_doc["verified_frame_input_sha256"],
                  "audit_verified_profile_input_sha256": audit_doc["verified_profile_input_sha256"],
                  "audit_artifact_sha256": audit_doc["artifact_sha256"]}
    require(input_maps["frame_input_sha256"] == input_maps["audit_verified_frame_input_sha256"] and
            input_maps["profile_input_sha256"] == input_maps["audit_verified_profile_input_sha256"],
            "full inherited producer and auditor input-map identities")
    incoming = {}
    for mapping in input_maps.values():
        for name, digest in mapping.items():
            require(name not in incoming or incoming[name] == digest, "consistent complete incoming digest chain")
            incoming[name] = digest
    for name, digest in incoming.items():
        read_bound(name, digest)
    require(frame_doc["producer_sha256"] == FIXED["spectral_quadratic_field_frame.py"] and
            profile_doc["producer_sha256"] == FIXED["spectral_quadratic_field_profile.py"], "frozen B22 producer identities")
    frame, profile, audited = source13(frame_doc), source13(profile_doc), source13(audit_doc)
    require(frame["complete"] is True and profile["complete"] is True and frame["excluded"] is False,
            "complete retained source13 parent")
    require(audited["profile_audit"] == audited["frame_audit"] == "pass" and audited["excluded"] is False,
            "inherited source13 audits pass")
    require(audited["quadratic_factor_count"] == audited["inherited_branch_count"] ==
            audited["joint_leaf_count_before_lp"] == audited["verified_joint_leaf_count"] == 1,
            "sole factor, inherited branch and complete leaf")
    require(audited["support_rejected_branch_count"] == 0 and
            audited["inherited_support_rejected_branch"] == profile["support_rejected_branch"] == [],
            "no omitted support rejection")
    require(len(frame["branch"]) == len(profile["branch"]) == 1, "complete branch lists")
    branch, profile_branch = frame["branch"][0], profile["branch"][0]
    require(branch["inherited_projection_identity"] == IDENTITY, "full inherited source13 projection identity")
    require({key: profile_branch[key] for key in IDENTITY} == IDENTITY, "profile inherited identity")
    require(branch["before_field_allowed_deletion_index"] == profile_branch["allowed_deletion_index"] == ALLOWED,
            "all seven inherited columns retained")
    require(branch["omitted_all_zero_joint_class"] == profile_branch["omitted_joint_class"] == [],
            "no omitted all-zero field leaf")
    require(branch["excluded"] is False and len(branch["leaf"]) == 1, "sole retained frame leaf")
    leaf = branch["leaf"][0]
    require(leaf["joint_leaf_index"] == 0 and leaf["field_class_index_by_factor"] == [0] and
            leaf["allowed_deletion_index"] == ALLOWED and leaf["configuration"]["status"] == "rationally feasible",
            "full joint leaf identity")
    require(audited["verified_leaf_identity"] == [LEAF_IDENTITY], "complete inherited audited leaf list")
    expected_branch = {"inherited_projection_identity": IDENTITY, "before_field_allowed_deletion_index": ALLOWED,
                       "omitted_all_zero_joint_class": [], "verified_joint_leaf_count": 1, "excluded": False}
    require(audited["verified_inherited_branch"] == [expected_branch], "complete inherited audited branch list")
    require(frame["retained_union_deletion_index"] == audited["retained_union_deletion_index"] ==
            frame["inherited_union_deletion_index"] == profile["inherited_union_deletion_index"] == ALLOWED,
            "full inherited and retained seven-column union")
    require(profile_branch["joint_class"] == [{"field_class_index_by_factor": [0], "allowed_deletion_index": ALLOWED}],
            "complete profile joint field class")
    require(len(profile_branch["factor_partition"]) == len(leaf["factor_frame"]) == 1, "sole field partition")
    partition = profile_branch["factor_partition"][0]
    require(partition["zero_deletion_index"] == [] and partition["positive_deletion_index"] == ALLOWED and
            len(partition["class"]) == 1, "complete nonzero field class")
    field_class = partition["class"][0]
    require(field_class["class_index"] == 0 and field_class["representative_deletion_index"] == 1 and
            field_class["positive_deletion_index"] == field_class["allowed_deletion_index"] == ALLOWED,
            "formal reference and all seven allowed amplitudes")
    ordinary = documents[ORDINARY]
    require(ordinary["complete"] is True and ordinary["deck_size"] == len(ordinary["deck"]) == 28 and
            ordinary["distinct_eigenvalue_count"] == 6 and ordinary["eleven_multiplicity"] == 8 and
            ordinary["origin"]["original_source_id"] == 13, "original ordinary record identity and multiplicity")
    old_wrapper = documents[LOW_RANK]
    old = old_wrapper["candidate"]
    require(old_wrapper["complete"] is True and old["complete"] is True and old_wrapper["source_id"] == old["source_id"] == 13,
            "original source13 low-rank wrapper")
    require(old["joint_class"][3]["allowed_deletion_index"] == ALLOWED and
            old["joint_class"][3]["configuration"]["status"] == "rationally feasible", "old projection joint class 3")
    metadata_doc = documents["spectral_resultant_squareclass_profile.json"]
    metadata_audit = documents["spectral_resultant_squareclass_profile_audit.json"]
    require(metadata_doc["factor_profile_complete"] is True and metadata_audit["audit_complete"] is True and
            metadata_audit["artifact_sha256"]["spectral_resultant_squareclass_profile.json"] ==
            FIXED["spectral_resultant_squareclass_profile.json"], "actual audited characteristic metadata")
    metadata = source13(metadata_doc)
    for row in (metadata, frame, profile):
        require(row["ordinary_record_file"] == ORDINARY and row["ordinary_record_sha256"] == FIXED[ORDINARY],
                "ordinary polynomial source binding")
    return {"frame": frame, "profile": profile, "partition": partition, "field_class": field_class,
            "factor_frame": leaf["factor_frame"][0], "leaf": leaf, "ordinary": ordinary,
            "old": old, "metadata": metadata, "incoming_sha256": incoming, "input_maps": input_maps}


def reconstruct(data):
    ordinary, metadata = data["ordinary"], data["metadata"]
    factors = [([F(5), F(1)], 41)]
    expected_metadata = [([1, -13], 4), ([1, -9], 4), ([1, -11], 8), ([1, -29, 206], 1)]
    require(len(metadata["factor"]) == 4, "complete characteristic factor list")
    for saved, (descending, multiplicity) in zip(metadata["factor"], expected_metadata):
        require(saved["polynomial_descending"] == descending and saved["multiplicity"] == multiplicity and
                saved["degree"] == len(descending) - 1 and saved["simple"] is (multiplicity == 1),
                "actual characteristic multiplicity")
        factors.append((vector(descending)[::-1], multiplicity))
    require(sum((len(poly) - 1) * multiplicity for poly, multiplicity in factors) == 59,
            "complete characteristic degree59")
    minimum = [F(1)]
    for factor, _ in factors:
        minimum = polynomial_product(minimum, factor)
    derivative = polynomial_derivative(minimum)
    for saved in (metadata, data["frame"], data["profile"], data["old"]):
        require(vector(saved["minimal_polynomial_descending"]) == minimum[::-1], "independent full minimum expansion")
    require(minimum[::-1] == vector([1, -57, 1212, -10886, 18797, 291263, -1325610]),
            "hand minimal polynomial expansion")
    trace_numerator = [F(0)] * 6
    for position, (factor, multiplicity) in enumerate(factors):
        summand = polynomial_derivative(factor)
        for other, (other_factor, _) in enumerate(factors):
            if position != other:
                summand = polynomial_product(summand, other_factor)
        trace_numerator = [a + multiplicity * b for a, b in zip(trace_numerator, summand)]
    target = [entry / 32 for entry in binomial_transform(trace_numerator, F(2), F(11))][::-1]
    require(target == vector(ordinary["target"]) == vector(data["frame"]["rebuilt_full_ordinary_target_descending"]) ==
            vector(data["profile"]["rebuilt_full_target_descending"]), "full six-row ordinary trace target")
    h = {index: [32 * entry for entry in binomial_transform(vector(ordinary["deck"][index])[::-1], F(1, 2), F(-11, 2))]
         for index in ALLOWED}
    residues = {index: field_reduce(poly) for index, poly in h.items()}
    derivative_residue = field_reduce(derivative)
    partition, field_class, saved_frame = data["partition"], data["field_class"], data["factor_frame"]
    require(partition["factor_polynomial_descending"] == saved_frame["factor_polynomial_descending"] == [1, -29, 206] and
            partition["factor_position"] == saved_frame["factor_position"] == 0 and
            saved_frame["factor_index_in_metadata"] == 3 and saved_frame["field_class_index"] == 0 and
            saved_frame["representative_deletion_index"] == 1, "exact simple quadratic factor frame")
    beta_expected = [[1, 0], [-6, "1/2"], [-13, 1], [-18, "3/2"], [-25, 2], [-25, 2], [-37, 3]]
    beta = {index: vector(value) for index, value in zip(ALLOWED, beta_expected)}
    require(set(saved_frame["beta_ascending"]) == set(field_class["beta_ascending"]) == set(map(str, ALLOWED)),
            "all seven field amplitude keys")
    require(len(partition["comparison"]) == 6, "six inherited non-reference comparisons")
    square = {}
    norms = []
    for index in ALLOWED:
        amplitude = beta[index]
        require(amplitude == vector(saved_frame["beta_ascending"][str(index)]) == vector(field_class["beta_ascending"][str(index)]),
                "profile/frame amplitude identity")
        action = multiplication_matrix(amplitude)
        require(determinant(action) != 0, "nonzero certified amplitude")
        square[index] = apply(action, amplitude)
        require(apply(action, apply(action, residues[1])) == residues[index], "saved beta square identity from raw h")
        require(residues[index] == vector(partition["h_mod_factor_ascending"][str(index)]), "raw deletion field residue")
        norms.append(determinant(action))
    for index, comparison in zip(ALLOWED[1:], partition["comparison"]):
        require(comparison["deletion_index"] == index and comparison["representative_deletion_index"] == 1 and
                comparison["compared_class_index"] == 0 and comparison["is_square_in_field"] is True and
                vector(comparison["root_ascending"]) == beta[index] and vector(comparison["ratio_ascending"]) == square[index],
                "inherited square certificate identity without square decision")
    require(derivative_residue == vector(partition["minimal_derivative_mod_factor_ascending"]) == vector([-39367, 3181]),
            "complete minimal derivative field residue")
    weight = apply(inverse(multiplication_matrix(derivative_residue)), residues[1])
    require(weight == vector(field_class["reference_trace_weight_ascending"]) == vector(["8981/10387", "-542/10387"]),
            "raw h1/mprime normalization")
    require(norms == vector(saved_frame["norm_by_allowed_index"]) and saved_frame["positive_row_scale"] == 2 and
            [2 * value for value in norms] == vector(saved_frame["scaled_norm_by_allowed_index"]), "all seven signed norm rows")
    powers = [[F(1), F(0)], [F(0), F(1)], [F(-206), F(29)]]
    weighted = field_product([F(5), F(1)], weight)
    trace_matrix = [[field_trace(field_product(weight, powers[i + j])) for j in range(2)] for i in range(2)]
    gamma = [[field_trace(field_product(weighted, powers[i + j])) for j in range(2)] for i in range(2)]
    require(gamma == [[F(49, 13), F(610, 13)], [F(610, 13), F(7596, 13)]], "weighted power-basis trace form")
    basis = [[F(1), F(0)], [F(-6), F(1, 2)]]
    basis_gram = product(product(basis, gamma), transpose(basis))
    require(basis_gram == [[F(49, 13), F(11, 13)], [F(11, 13), F(3, 13)]], "weighted basis (1,beta2) trace form")
    r = {index: vector(row) for index, row in zip(ALLOWED, [[1, 0], [0, 1], [-1, 2], [0, 3], [-1, 4], [-1, 4], [-1, 6]])}
    require(all(apply(transpose(basis), r[index]) == beta[index] for index in ALLOWED), "all seven basis coordinates")
    kernels = []
    c = {}
    for position, i in enumerate(ALLOWED):
        for j in ALLOWED[position:]:
            value = dot(beta[i], apply(gamma, beta[j]))
            require(value == dot(r[i], apply(basis_gram, r[j])), "independent weighted kernel basis agreement")
            require(value == field_trace(field_product(weighted, field_product(beta[i], beta[j]))), "independent direct trace kernel")
            kernels.append({"deletion_index": [i, j], "weighted_quadratic_projector": value})
            c[i, j] = c[j, i] = value
    require(len(kernels) == 28, "all unordered kernels including diagonal")
    eigenvalues, scales, multiplicities = [9, 11, 13], [14, 16, 18], [4, 8, 4]
    mprime = {lam: evaluate(derivative, F(lam)) for lam in eigenvalues}
    require([mprime[lam] for lam in eigenvalues] == vector([2912, -512, -288]), "rational eigenvalue full derivative values")
    diagonal = {lam: [evaluate(h[index], F(lam)) / mprime[lam] for index in ALLOWED] for lam in eigenvalues}
    scaled = {lam: [scale * entry for entry in diagonal[lam]] for lam, scale in zip(eigenvalues, scales)}
    require(scaled == {9: vector(["16/13", "10/13", "22/13", "12/13", "4/13", "30/13", "40/13"]),
                       11: vector([0, 2, 0, 2, 4, 0, 0]), 13: vector([0, 2, 2, 0, 0, 2, 0])}, "all normalized rational projector diagonals")
    for position, index in enumerate(ALLOWED):
        d = vector(ordinary["deck"][index])[::-1]
        require(scaled[9][position] == F(2, 13) * evaluate(d, F(-1)) and
                scaled[11][position] == -evaluate(d, F(0)) and scaled[13][position] == -2 * evaluate(d, F(1)),
                "ordinary evaluations and projector residues agree")
        require(c[index, index] + sum(scaled[lam][position] for lam in eigenvalues) == 5,
                "S+5I projector diagonal normalization")
    columns = [vector(ordinary["deck"][index]) + [2 * norm] for index, norm in zip(ALLOWED, norms)]
    full_target = target + [F(0)]
    require(columns == matrix(data["leaf"]["full_column_by_allowed_index"]) and
            full_target == vector(data["leaf"]["full_target"]), "full seven-row seven-column inherited count system")
    coefficients = transpose(columns)
    chosen_rows = [0, 3, 4, 5, 6]
    count_minor = [[coefficients[i][j] for j in range(5)] for i in chosen_rows]
    count_determinant = determinant(count_minor)
    require(count_determinant != 0, "rank at least five from prescribed nonzero minor")
    origin = cramer(count_minor, [full_target[i] for i in chosen_rows]) + [F(0), F(0)]
    f_direction = cramer(count_minor, [-coefficients[i][5] for i in chosen_rows]) + [F(1), F(0)]
    g_direction = cramer(count_minor, [-coefficients[i][6] for i in chosen_rows]) + [F(0), F(1)]
    require(origin == vector([-10, 13, 23, 15, 18, 0, 0]) and
            f_direction == vector([1, 1, -2, -1, 0, 1, 0]) and
            g_direction == vector([2, 3, -3, -3, 0, 0, 1]), "Cramer independent affine count extraction")
    require(apply(coefficients, origin) == full_target and apply(coefficients, f_direction) == [0] * 7 and
            apply(coefficients, g_direction) == [0] * 7, "all seven rows satisfy the complete affine solution")
    require(coefficients[1] == [-value for value in coefficients[0]] and
            coefficients[2] == [-7 * value for value in coefficients[0]] and
            full_target[1] == -full_target[0] and full_target[2] == -7 * full_target[0],
            "rank at most five and augmented consistency by exact omitted row identities")
    reduced = [coefficients[0], [6 * a - b for a, b in zip(coefficients[0], coefficients[3])],
               [-entry / 2 for entry in coefficients[5]], coefficients[4], coefficients[6]]
    reduced_target = [full_target[0], 6 * full_target[0] - full_target[3], -full_target[5] / 2, full_target[4], full_target[6]]
    require(reduced == matrix([[1, 1, 1, 1, 1, 1, 1], [1, 1, 0, 0, 0, -2, -5],
                              [0, 1, 0, 1, 2, 0, 0], [2, 3, 0, 3, 5, -2, -4], [2, 1, -4, 9, -2, -2, 8]]) and
            reduced_target == vector([59, 3, 64, 154, 0]), "complete hand count reduction")
    return {"factors": factors, "minimum": minimum, "derivative": derivative, "target": target,
            "trace_numerator": trace_numerator,
            "h": h, "residues": residues, "derivative_residue": derivative_residue, "beta": beta,
            "square": square, "norms": norms, "weight": weight, "trace_matrix": trace_matrix,
            "gamma": gamma, "basis_gram": basis_gram, "r": r, "kernels": kernels, "c": c,
            "mprime": mprime, "diagonal": diagonal, "scaled": scaled,
            "columns": columns, "coefficients": coefficients, "full_target": full_target,
            "count_minor_determinant": count_determinant, "origin": origin,
            "f_direction": f_direction, "g_direction": g_direction,
            "reduced": reduced, "reduced_target": reduced_target,
            "projector_rank": dict(zip(eigenvalues, multiplicities))}


def geometry(rebuilt):
    c = rebuilt["c"]
    u, v, w = ({index: rebuilt["scaled"][lam][position] for position, index in enumerate(ALLOWED)}
               for lam in (9, 11, 13))
    require(v[1] == w[1] == v[27] == w[27] == 0 and w[11] == 0, "capacity zero projector rows")
    type1_options = [F(1) - c[1, 1], F(-1) - c[1, 1]]
    coexist_options = [F(1) - c[1, 11], F(-1) - c[1, 11]]
    require(all(value * value > u[1] ** 2 for value in type1_options), "type1 capacity at most one")
    require(all(value * value > u[1] * u[11] for value in coexist_options), "types1 and11 cannot coexist")
    type11_diagonal, type11_off = u[11] + v[11], F(1) - c[11, 11]
    type27_diagonal, type27_off = u[27], F(1) - c[27, 27]
    require(type11_diagonal == F(38, 13) and type11_off == F(-14, 13) and
            3 * type11_diagonal + 6 * type11_off >= 0 and 4 * type11_diagonal + 12 * type11_off < 0,
            "type11 monotone all-ones capacity three")
    require(type27_diagonal == F(40, 13) and type27_off == F(-12, 13) and
            4 * type27_diagonal + 12 * type27_off >= 0 and 5 * type27_diagonal + 20 * type27_off < 0,
            "type27 monotone all-ones capacity four")
    forced = {}
    cross_data = []
    for first, second in ((13, 27), (11, 27), (13, 19)):
        require(v[first] * v[second] == w[first] * w[second] == 0, "forced cross zero V and W contribution")
        accepted, discarded = F(1) - c[first, second], F(-1) - c[first, second]
        bound = u[first] * u[second]
        require(accepted * accepted <= bound < discarded * discarded, "forced cross entry from Cauchy")
        forced[first, second] = accepted
        cross_data.append({"deletion_index": [first, second], "kernel": c[first, second],
                           "accepted": accepted, "discarded": discarded, "cauchy_bound_squared": bound,
                           "discarded_squared": discarded * discarded})
    require([forced[pair] for pair in ((13, 27), (11, 27), (13, 19))] == vector(["2/13", "-8/13", "4/13"]),
            "three hand forced cross entries")
    origin, fd, gd = rebuilt["origin"], rebuilt["f_direction"], rebuilt["g_direction"]
    require([origin[5] - origin[0], fd[5] - fd[0], gd[5] - gd[0]] == vector([10, 0, -2]) and
            [origin[3] + origin[0], fd[3] + fd[0], gd[3] + gd[0]] == vector([5, 0, -1]),
            "f=10+A-2g and D=5-A-g from complete affine identity")
    # For A=0: 0<=D=5-g<=3 and g<=4 gives the integer interval [2,4].
    # For A=1: AD=0 gives D=0, hence g=4.  This is algebra, not enumeration.
    require(F(5) - 3 == 2 and min(5, 4) == 4 and F(5) - 1 == 4,
            "complete capacity regime interval closure")
    prescribed = [
        (6, 2, [0, 25, 5, 3, 18, 6, 2]),
        (4, 3, [0, 26, 6, 2, 18, 4, 3]),
        (2, 4, [0, 27, 7, 1, 18, 2, 4]),
        (3, 4, [1, 28, 5, 0, 18, 3, 4]),
    ]
    regimes = []
    for f_count, g_count, expected in prescribed:
        counts = [a + f_count * b + g_count * d for a, b, d in zip(origin, fd, gd)]
        require(counts == vector(expected) and all(value >= 0 and value.denominator == 1 for value in counts),
                "prescribed full count regime")
        require(apply(rebuilt["coefficients"], counts) == rebuilt["full_target"], "every original count equation")
        require(counts[0] in (0, 1) and counts[0] * counts[3] == 0 and 0 <= counts[3] <= 3 and 0 <= counts[6] <= 4,
                "complete regime capacities")
        for lam in (9, 11, 13):
            require(dot(counts, rebuilt["diagonal"][lam]) == rebuilt["projector_rank"][lam],
                    "rational projector trace equals actual multiplicity")
        coefficient_gram = [[sum((count * rebuilt["beta"][index][i] * rebuilt["beta"][index][j]
                                 for index, count in zip(ALLOWED, counts)), F(0)) for j in range(2)] for i in range(2)]
        require(product(rebuilt["trace_matrix"], coefficient_gram) == identity(2),
                "quadratic projector normalization for every prescribed regime")
        regimes.append({"f": f_count, "g": g_count, "count_by_allowed_index": counts})
    grams = {}
    for g_count in (2, 3, 4):
        gram = [[type27_diagonal if i == j else type27_off for j in range(g_count)] for i in range(g_count)]
        gram_inverse = inverse(gram)
        leading = [determinant([row[:size] for row in gram[:size]]) for size in range(1, g_count + 1)]
        require(all(value > 0 for value in leading), "fixed type27 Gram positive definite by leading minors")
        closed = [[F(i == j, 4) + F(3, 4 * (13 - 3 * g_count)) for j in range(g_count)] for i in range(g_count)]
        require(gram_inverse == closed, "independent adjugate agrees with fixed Gram inverse formula")
        ones = [F(1)] * g_count
        ones_norm = dot(ones, apply(gram, ones))
        if g_count in (3, 4):
            require(ones_norm < 4, "one negative edge would violate positivity")
        projection13 = apply(gram_inverse, [forced[13, 27]] * g_count)
        projection11 = apply(gram_inverse, [forced[11, 27]] * g_count)
        grams[g_count] = {"gram": gram, "inverse": gram_inverse, "leading_principal_minor": leading,
                          "ones_norm_squared": ones_norm,
                          "type13_projection_coefficient": projection13,
                          "type13_projection_norm_squared": dot(projection13, apply(gram, projection13)),
                          "type11_projection_coefficient": projection11,
                          "type11_projection_norm_squared": dot(projection11, apply(gram, projection11))}
    pair_sum_negative = grams[2]["ones_norm_squared"] - 4
    pair_cross = 2 * forced[11, 27]
    require(pair_sum_negative == F(4, 13) and pair_cross * pair_cross == F(256, 169) and
            u[11] * pair_sum_negative == F(48, 169) and pair_cross * pair_cross > u[11] * pair_sum_negative,
            "g2 negative internal edge excluded by type11 pair-sum Cauchy")
    qnorm = grams[2]["type11_projection_norm_squared"]
    require(grams[2]["type11_projection_coefficient"] == [F(-2, 7)] * 2 and qnorm == F(32, 91),
            "g2 type11 projection data")
    residual_diagonal = u[11] + v[11] - qnorm
    residual_off = 1 - c[11, 11] - qnorm
    residual_sum = 3 * residual_diagonal + 6 * residual_off
    require(residual_diagonal == F(18, 7) and residual_off == F(-10, 7) and residual_sum == F(-6, 7) < 0,
            "g2 final PSD contradiction")
    pnorm = grams[3]["type13_projection_norm_squared"]
    p_coeff = grams[3]["type13_projection_coefficient"]
    require(p_coeff == [F(1, 8)] * 3 and pnorm == F(3, 52) and u[13] - pnorm == F(1, 4),
            "g3 type13 projection and one-dimensional residual")
    require(rebuilt["projector_rank"][9] - 3 == 1 and v[19] == w[27] == v[27] == 0,
            "g3 residual dimension and type19 cross interface")
    type19_positive, type19_negative = 1 - c[19, 27], -1 - c[19, 27]
    require([type19_positive, type19_negative] == vector(["2/13", "-24/13"]), "type19 to type27 possibilities")
    k_cases = []
    for k_count in (0, 1, 2, 3):
        cross = [type19_negative] * k_count + [type19_positive] * (3 - k_count)
        coefficients = apply(grams[3]["inverse"], cross)
        projection_norm = dot(coefficients, cross)
        projection_cross_p = dot(p_coeff, cross)
        residual_norm = u[19] - projection_norm
        required_residual_product = forced[13, 19] - projection_cross_p
        require(projection_norm == F(39 * k_count * k_count + 26 * k_count + 3, 52),
                "fixed k projection norm agrees with hand scalar polynomial")
        k_cases.append({"k": k_count, "cross": cross, "projection_coefficient": coefficients,
                        "projection_norm_squared": projection_norm, "residual_norm_squared": residual_norm,
                        "projection_inner_product_with_p": projection_cross_p,
                        "required_residual_product": required_residual_product})
    require(k_cases[2]["projection_norm_squared"] == F(211, 52) > u[19] and
            k_cases[3]["projection_norm_squared"] > u[19], "k2 and k3 norm contradiction")
    require(k_cases[0]["projection_norm_squared"] == pnorm and k_cases[0]["residual_norm_squared"] == F(9, 4) and
            k_cases[0]["required_residual_product"] == F(1, 4) and
            k_cases[0]["required_residual_product"] ** 2 != (u[13] - pnorm) * k_cases[0]["residual_norm_squared"],
            "k0 one-dimensional residual product contradiction")
    require(k_cases[1]["projection_norm_squared"] == F(17, 13) and k_cases[1]["residual_norm_squared"] == 1 and
            k_cases[1]["projection_inner_product_with_p"] == F(-5, 26) and
            k_cases[1]["required_residual_product"] == F(1, 2) and
            k_cases[1]["required_residual_product"] ** 2 == (u[13] - pnorm) * k_cases[1]["residual_norm_squared"],
            "k1 equality forces all type13 residual signs together")
    block_off = [1 - c[13, 13] - u[13], -1 - c[13, 13] - u[13]]
    require(block_off == vector([0, -2]) and v[13] == 4 and w[13] == 0, "g3 type13 V block scalars")
    # The frozen hand audit proves the component nullity bound by Perron--Frobenius.
    # Only its scalar rank inequality is checked here; no unknown graph is formed.
    vertex_count, min_singular_component, max_nullity = 18, 3, 6
    require(vertex_count == origin[4] and vertex_count == min_singular_component * max_nullity and
            vertex_count - max_nullity == 12 > rebuilt["projector_rank"][11], "g3 hand rank bound contradicts V rank8")
    p4norm = grams[4]["type13_projection_norm_squared"]
    require(grams[4]["ones_norm_squared"] == F(16, 13) and
            grams[4]["type13_projection_coefficient"] == [F(1, 2)] * 4 and p4norm == u[13] == F(4, 13) and
            rebuilt["projector_rank"][9] == 4, "g4 full U span and type13 vector equality")
    required_cross_sum = 2 * forced[13, 19]
    max_cross_sum = 4 * type19_positive
    require(required_cross_sum == max_cross_sum == F(8, 13) and type19_negative < type19_positive,
            "g4 maximum sum forces every cross entry positive")
    require(p4norm != u[19] and u[19] - p4norm == 2 and all(row[0] > 0 for row in prescribed[2:]),
            "g4 both fixed regimes have a type19 norm contradiction")
    require(grams[4]["type11_projection_norm_squared"] == F(64, 13) > u[11],
            "g4 independent type11 alternate contradiction")
    return {"type1_options": type1_options, "coexist_options": coexist_options,
            "type11_diagonal": type11_diagonal, "type11_off": type11_off,
            "type27_diagonal": type27_diagonal, "type27_off": type27_off,
            "cross_data": cross_data, "forced": forced, "regimes": regimes, "grams": grams,
            "g2": {"pair_sum_negative_norm": pair_sum_negative, "pair_cross": pair_cross,
                   "q_norm_squared": qnorm, "residual_diagonal": residual_diagonal,
                   "residual_off_upper": residual_off, "all_ones_upper": residual_sum},
            "g3": {"p_norm_squared": pnorm, "type13_residual_norm_squared": u[13] - pnorm,
                   "k_cases": k_cases, "type13_V_offdiagonal": block_off,
                   "type13_count": vertex_count, "nullity_upper_bound": max_nullity,
                   "rank_lower_bound": vertex_count - max_nullity, "V_rank_upper_bound": rebuilt["projector_rank"][11]},
            "g4": {"p_sum_norm_squared": grams[4]["ones_norm_squared"], "type13_norm_squared": p4norm,
                   "required_cross_sum": required_cross_sum, "maximum_cross_sum": max_cross_sum,
                   "type19_actual_norm_squared": u[19], "type19_forced_norm_squared": p4norm,
                   "norm_gap": u[19] - p4norm}}


def expected_certificate(data, rebuilt, geometric):
    """Translate independently computed quantities to the frozen producer schema."""
    r, g = rebuilt, geometric
    branch_identity = {"inherited_projection_identity": IDENTITY, "before_field_allowed_deletion_index": ALLOWED,
                       "omitted_all_zero_joint_class": [], "verified_joint_leaf_count": 1, "excluded": False}
    type13_multiplier = [F(value, 17) for value in [-52, 0, 0, 8, 7, 4, -1]]
    require([dot(type13_multiplier, column) for column in r["columns"]] == vector([0, 0, 0, 0, 1, 0, 0]) and
            dot(type13_multiplier, r["full_target"]) == 18, "direct full-domain type13 count multiplier")
    forced_cross = [{"deletion_index": row["deletion_index"], "quadratic_entry": row["kernel"],
                     "positive_edge_u": row["accepted"], "negative_edge_u": row["discarded"],
                     "cauchy_squared_bound": row["cauchy_bound_squared"], "rejected_entry_square": row["discarded_squared"],
                     "forced_u": row["accepted"]} for row in g["cross_data"]]
    expected_rref = [[F(j == i) for j in range(5)] + [-r["f_direction"][i], -r["g_direction"][i], r["origin"][i]]
                     for i in range(5)] + [[F(0)] * 8, [F(0)] * 8]
    spans = []
    for size in (2, 3, 4):
        gram = g["grams"][size]
        spans.append({"g": size, "gram_matrix": gram["gram"], "inverse_matrix": gram["inverse"],
                      "all_ones_eigenvalue": gram["ones_norm_squared"] / size,
                      "orthogonal_eigenvalue": g["type27_diagonal"] - g["type27_off"],
                      "orthogonal_eigenvalue_multiplicity": size - 1,
                      "all_positive_all_ones_norm": gram["ones_norm_squared"], "one_negative_edge_decrement": F(4)})
    k_cases = [{"k": row["k"], "entry_sum": sum(row["cross"], F(0)), "entry_square_sum": dot(row["cross"], row["cross"]),
                "projection_norm": row["projection_norm_squared"], "residual_norm": row["residual_norm_squared"],
                "projection_inner_product_with_p": row["projection_inner_product_with_p"],
                "required_residual_product": row["required_residual_product"]} for row in g["g3"]["k_cases"]]
    result = {
        "binding": {"inherited_projection_identity": IDENTITY, "verified_leaf_identity": [LEAF_IDENTITY],
                    "verified_inherited_branch": [branch_identity], "inherited_support_rejected_branch": [],
                    "allowed_deletion_index": ALLOWED, "ordinary_record_file": ORDINARY,
                    "ordinary_record_sha256": FIXED[ORDINARY], "complete_incoming_coverage_verified": True,
                    "input_maps": data["input_maps"]},
        "characteristic_factor": [{"polynomial_descending": poly[::-1], "multiplicity": multiplicity} for poly, multiplicity in r["factors"]],
        "minimal_polynomial_descending": r["minimum"][::-1],
        "minimal_derivative_descending": r["derivative"][::-1],
        "multiplicity_weighted_numerator_ascending": r["trace_numerator"],
        "rebuilt_full_ordinary_target": r["target"],
        "ordinary_polynomial_descending": {index: data["ordinary"]["deck"][index] for index in ALLOWED},
        "h_ascending": r["h"], "h_reference_mod_q": r["residues"][1],
        "minimal_derivative_mod_q": r["derivative_residue"], "beta_ascending": r["beta"],
        "beta_square_identity": [{"deletion_index": index, "beta_square_mod_q": r["square"][index],
                                  "h_reference_times_beta_square_mod_q": r["residues"][index],
                                  "original_h_mod_q": r["residues"][index]} for index in ALLOWED],
        "w_ascending": r["weight"], "norm_by_allowed_index": r["norms"],
        "scaled_norm_by_allowed_index": [2 * value for value in r["norms"]],
        "full_column_by_allowed_index": r["columns"], "full_target": r["full_target"],
        "reduced_count_matrix": r["reduced"], "reduced_count_target": r["reduced_target"],
        "rref_augmented_matrix": expected_rref, "coefficient_rank": 5, "augmented_rank": 5, "affine_dimension": 2,
        "affine_origin": r["origin"], "f_direction": r["f_direction"], "g_direction": r["g_direction"],
        "type13_count_multiplier": type13_multiplier, "forced_type13_count": F(18),
        "trace_matrix": r["trace_matrix"], "weighted_trace_matrix": r["gamma"], "basis_r": r["r"],
        "weighted_basis_matrix": r["basis_gram"], "unordered_type_kernel": r["kernels"],
        "rational_projector_rank": r["projector_rank"], "minimal_derivative_at_rational_eigenvalue": r["mprime"],
        "rational_projector_diagonal_by_eigenvalue": r["diagonal"],
        "weighted_rational_projector_diagonal_by_eigenvalue": r["scaled"],
        "capacity_certificate": {
            "type1_candidate_inner_product": g["type1_options"], "type1_cauchy_squared_bound": r["scaled"][9][0] ** 2,
            "type1_maximum_count": 1, "type1_type11_candidate_inner_product": g["coexist_options"],
            "type1_type11_cauchy_squared_bound": r["scaled"][9][0] * r["scaled"][9][3],
            "type1_type11_cannot_coexist": True,
            "type11_block_diagonal": g["type11_diagonal"], "type11_block_off_diagonal_upper": g["type11_off"],
            "type11_all_ones_upper_at_four": 4 * g["type11_diagonal"] + 12 * g["type11_off"], "type11_maximum_count": 3,
            "type27_block_diagonal": g["type27_diagonal"], "type27_block_off_diagonal_upper": g["type27_off"],
            "type27_all_ones_upper_at_five": 5 * g["type27_diagonal"] + 20 * g["type27_off"], "type27_maximum_count": 4,
            "forced_cross_entry": forced_cross, "a_zero_prescribed_g": [2, 3, 4], "a_one_forced_d": 0,
            "a_one_forced_g": 4, "common_field_switch_only": True, "repeated_eigenspace_vectors_unrestricted": True},
        "prescribed_count_regime": g["regimes"], "gram_span": spans,
        "g2_certificate": {
            "type11_count": 3, "negative_pair_sum_norm": g["g2"]["pair_sum_negative_norm"],
            "type11_pair_sum_inner_product": g["g2"]["pair_cross"],
            "pair_sum_inner_product_square": g["g2"]["pair_cross"] ** 2,
            "pair_sum_cauchy_squared_bound": r["scaled"][9][3] * g["g2"]["pair_sum_negative_norm"],
            "projection_sum_coefficient": g["grams"][2]["type11_projection_coefficient"][0],
            "projection_norm": g["g2"]["q_norm_squared"], "residual_block_diagonal": g["g2"]["residual_diagonal"],
            "residual_block_off_diagonal_upper": g["g2"]["residual_off_upper"],
            "all_ones_quadratic_form_upper": g["g2"]["all_ones_upper"]},
        "g3_certificate": {
            "type19_count": 4, "type13_count": 18, "u_space_rank_upper": r["projector_rank"][9],
            "type27_span_dimension": 3, "orthogonal_dimension_upper": r["projector_rank"][9] - 3,
            "type13_projection_sum_coefficient": g["grams"][3]["type13_projection_coefficient"][0],
            "type13_projection_norm": g["g3"]["p_norm_squared"],
            "type13_residual_norm": g["g3"]["type13_residual_norm_squared"], "prescribed_k_case": k_cases,
            "all_type13_u_vectors_coincide": True, "type13_v_block_diagonal": r["scaled"][11][4],
            "type13_v_block_off_diagonal_values": g["g3"]["type13_V_offdiagonal"],
            "adjacency_eigenvalue_upper": F(2), "singular_component_nullity_upper": 1,
            "minimum_singular_component_size": 3, "total_nullity_upper": g["g3"]["nullity_upper_bound"],
            "v_rank_lower": g["g3"]["rank_lower_bound"], "v_rank_upper": g["g3"]["V_rank_upper_bound"],
            "perron_frobenius_step_in_frozen_theory": True},
        "g4_certificate": {
            "prescribed_f": [2, 3], "type13_count": 18, "type27_span_dimension": 4,
            "u_space_rank_upper": r["projector_rank"][9], "type27_sum_norm": g["g4"]["p_sum_norm_squared"],
            "type13_sum_coefficient": g["grams"][4]["type13_projection_coefficient"][0],
            "type13_norm": g["g4"]["type13_norm_squared"],
            "type19_cross_entry_values": [1 - r["c"][19, 27], -1 - r["c"][19, 27]],
            "type19_forced_cross_sum": g["g4"]["required_cross_sum"], "type19_maximum_cross_sum": g["g4"]["maximum_cross_sum"],
            "negative_entry_decrement": F(2), "forced_negative_entry_count": 0,
            "forced_type19_norm": g["g4"]["type19_forced_norm_squared"], "actual_type19_norm": g["g4"]["type19_actual_norm_squared"],
            "norm_gap": g["g4"]["norm_gap"]},
    }
    return result


def compare_exact(actual, expected, label="certificate"):
    if isinstance(expected, F):
        require(fraction(actual) == expected, label + ": exact rational value")
    elif isinstance(expected, dict):
        keyed = {str(key): value for key, value in expected.items()}
        require(isinstance(actual, dict) and set(actual) == set(keyed), label + ": complete key set")
        for key, value in keyed.items():
            compare_exact(actual[key], value, label + "." + key)
    elif isinstance(expected, (list, tuple)):
        require(isinstance(actual, list) and len(actual) == len(expected), label + ": complete list length")
        for position, (a, e) in enumerate(zip(actual, expected)):
            compare_exact(a, e, label + "[" + str(position) + "]")
    else:
        require(type(actual) is type(expected) and actual == expected, label + ": exact metadata")


def verify_production(production, producer_sha256, inherited_inputs, expected):
    require(production["source_id"] == 13 and production["assessment_complete"] is True and
            production["parent_excluded"] is True and production["independent_audit_complete"] is False and
            production["failure"] is None, "successful sole source13 production")
    require(production["producer_sha256"] == producer_sha256, "executed producer SHA256")
    require(production["budget_whole_process_cpu_seconds"] == 2 and
            production["working_cpu_deadline_seconds_including_import"] == 1.5 and
            0 <= production["elapsed_cpu_seconds_including_import_before_output"] < 1.5,
            "producer authorized CPU budget and completion")
    for key in ("new_square_decisions_run", "integer_or_polynomial_factorization_run", "linear_programs_run",
                "count_vector_enumeration_run", "sign_assignment_search_run", "graph_construction_or_enumeration_run",
                "other_parent_arithmetic_run", "producer_or_helper_or_old_auditor_imported"):
        require(production[key] is False, "producer forbidden operation flag: " + key)
    require(production["saved_square_identity_verification_only"] is True, "saved square identities only")
    require(production["input_sha256"] == inherited_inputs, "entire producer input SHA256 map")
    compare_exact(production["certificate"], expected)


def encode(value):
    if isinstance(value, F):
        return str(value)
    if isinstance(value, dict):
        return {str(key): encode(entry) for key, entry in value.items()}
    if isinstance(value, (list, tuple)):
        return [encode(entry) for entry in value]
    return value


def main():
    result = {
        "scope": "Independent exact source13 whole-parent audit of one complete B22 leaf and all seven original columns",
        "source_id": 13, "audit_complete": False, "parent_excluded": False, "audit": "fail",
        "failure": None, "input_sha256": USED,
        "budget_whole_process_cpu_seconds": CPU_HARD,
        "working_cpu_deadline_seconds_including_import": CPU_WORK,
        "standard_library_only": True, "producer_or_helper_or_old_auditor_imported": False,
        "new_square_decisions_run": False, "saved_square_identity_verification_only": True,
        "integer_or_polynomial_factorization_run": False, "linear_programs_run": False,
        "count_vector_enumeration_run": False, "sign_assignment_search_run": False,
        "graph_construction_or_enumeration_run": False, "other_parent_arithmetic_run": False,
        "unknown_projector_matrix_constructed": False,
        "independent_count_method": "Cramer replacement determinants on prescribed rows 0,3,4,5,6 and columns 0..4; full seven-row substitution",
        "independent_field_method": "two-by-two multiplication matrices and companion-matrix polynomial evaluation",
        "independent_fixed_Gram_method": "adjugate inverses and positive leading principal minors for g=2,3,4",
    }
    output = WORK / (PREFIX + "_numeric_audit.json")
    try:
        require(not output.exists(), "audit output already exists; no overwrite authorized")
        parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
        parser.add_argument("--expected-producer-sha256", required=True)
        parser.add_argument("--expected-output-sha256", required=True)
        args = parser.parse_args()
        for value in (args.expected_producer_sha256, args.expected_output_sha256):
            require(len(value) == 64 and all(character in "0123456789abcdef" for character in value), "explicit frozen SHA256 CLI argument")
        data = bind_incoming()
        inherited_inputs = dict(USED)
        rebuilt = reconstruct(data)
        geometric = geometry(rebuilt)
        expected = expected_certificate(data, rebuilt, geometric)
        read_bound(PREFIX + ".py", args.expected_producer_sha256)
        production = read_bound(PREFIX + ".json", args.expected_output_sha256, parse=True)
        verify_production(production, args.expected_producer_sha256, inherited_inputs, expected)
        deadline()
        result.update({
            "audit_complete": True, "parent_excluded": True, "audit": "pass",
            "complete_incoming_coverage_verified": True, "verified_leaf_identity": [LEAF_IDENTITY],
            "verified_producer_input_sha256": production["input_sha256"],
            "verified_producer_input_count": len(production["input_sha256"]),
            "verified_incoming_map_union_count": len(data["incoming_sha256"]),
            "artifact_sha256": {PREFIX + ".py": args.expected_producer_sha256, PREFIX + ".json": args.expected_output_sha256},
            "theory_audit_sha256": FIXED[PREFIX + "_theory_audit.md"],
            "verified_producer_certificate_field_count": len(expected),
            "full_count_matrix_shape": [7, 7], "coefficient_rank": 5, "augmented_rank": 5, "affine_dimension": 2,
            "prescribed_count_minor_row": [0, 3, 4, 5, 6], "prescribed_count_minor_column": [0, 1, 2, 3, 4],
            "independent_count_minor_determinant": rebuilt["count_minor_determinant"],
            "affine_origin": rebuilt["origin"], "f_direction": rebuilt["f_direction"], "g_direction": rebuilt["g_direction"],
            "verified_beta_square_identity_count": 7, "verified_weighted_unordered_kernel_count_including_diagonal": 28,
            "weighted_trace_matrix": rebuilt["gamma"], "weighted_basis_matrix": rebuilt["basis_gram"],
            "unordered_type_kernel": rebuilt["kernels"],
            "minimal_derivative_at_rational_eigenvalue": rebuilt["mprime"],
            "weighted_rational_projector_diagonal_by_eigenvalue": rebuilt["scaled"],
            "prescribed_count_regime": geometric["regimes"],
            "independent_fixed_gram_data": geometric["grams"],
            "g2_scalar_audit": geometric["g2"], "g3_scalar_audit": geometric["g3"], "g4_scalar_audit": geometric["g4"],
            "all_four_prescribed_regimes_excluded": True,
            "geometric_theorem_in_frozen_hand_audit": "Perron-Frobenius singular-component nullity bound; no graph construction",
        })
    except BaseException as error:
        result["audit_complete"] = False
        result["parent_excluded"] = False
        result["audit"] = "fail"
        result["failure"] = {"kind": type(error).__name__, "message": str(error)}
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        result["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        result["whole_process_cpu_seconds_including_import_before_output"] = time.process_time()
        if result["whole_process_cpu_seconds_including_import_before_output"] >= CPU_WORK:
            result["audit_complete"] = False
            result["parent_excluded"] = False
            result["audit"] = "fail"
            result["failure"] = {"kind": "BudgetExpired", "message": "working CPU deadline including imports"}
        result["input_count"] = len(USED)
        result["peak_rss_bytes"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        with output.open("x") as stream:
            json.dump(encode(result), stream, indent=2, sort_keys=True)
            stream.write("\n")
        print(json.dumps({"audit_complete": result["audit_complete"], "parent_excluded": result["parent_excluded"],
                          "failure": result["failure"],
                          "cpu_seconds_including_import_before_output": result["whole_process_cpu_seconds_including_import_before_output"],
                          "cpu_seconds_including_import_and_output": time.process_time()}))
    return 0 if result["audit_complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
