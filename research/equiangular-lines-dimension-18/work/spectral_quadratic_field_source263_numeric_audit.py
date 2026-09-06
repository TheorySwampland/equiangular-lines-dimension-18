"""Independent fixed-scalar B27 source263 audit; preparation is not execution.

The only later authorized launch has a two-second whole-process CPU ceiling
and a 1.5-second working deadline, including imports and output.  All prior
certificate files are bound as bytes; no old mathematical program is run.
The quadratic field is represented by two-by-two multiplication matrices.
Counts use two prescribed row identities and a four-by-four cofactor minor.
Only the fourteen type1099 cross entries and the type32 diagonal are computed.
There is no count, sign, graph, factorization, or linear-program search.
"""

import resource
import signal
import time

CPU_HARD = 2.0
CPU_WORK = 1.5
resource.setrlimit(resource.RLIMIT_CPU, (2, 2))


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired("source263 audit working CPU deadline")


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
PREFIX = "spectral_quadratic_field_source263"
FRAME = "spectral_quadratic_field_tail_frame.json"
PROFILE = "spectral_quadratic_field_tail_profile.json"
AUDIT = "spectral_quadratic_field_tail_audit.json"
ORDINARY = "spectral_deletion_resume_record/09461edfc7966761280bf1db0b498b1874c001f6e2cbe20a2daea6fd36e390a0.json"
RANK = "spectral_rank_one_odd.json"
METADATA = "spectral_resultant_squareclass_profile.json"
FIXED = {
    FRAME: "dff060bbba4c485afddcce068c680e92086a032353f71dccf5d8383fb845f564",
    PROFILE: "c5a196d02319da6c2e9576309e21a54192300c41c36d7789b76a8c94330fa949",
    AUDIT: "359f53a87e060a49d745f321d8b7edda756d6928b0640b0c52e5aee3ce2ca229",
    "spectral_quadratic_field_tail_profile.py": "092da97f455591b1c6b8e9e46388ec52ab2f3b2994226e3e4365c5bf5c8fb088",
    "spectral_quadratic_field_tail_frame.py": "f2fc1c08af7d685e20193a128fb95d65ca8e6722bf3ac94a363526529edd25d7",
    "spectral_quadratic_field_tail_audit.py": "aa76d4bcc4475231250e4bd8049cb47e7f67231fff14d774e85629cbe3ef7b6d",
    ORDINARY: "a0566e311e7fa7731af3abc13b1d6e2295503449e35ac7da089ead5cb799194d",
    RANK: "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
    METADATA: "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    "spectral_resultant_squareclass_profile_audit.json": "6849ac7fd8edaa4ef09ebc785a50592ce1e0fbf09714ca74f8cd53961c8711d9",
    PREFIX + "_theory_audit.md": "70ceea927946e732b25327a75fbf9d81e683934402b1f00873f6bc0fd1483e27",
}
ALLOWED = [0, 1, 32, 57, 75, 83, 148, 229, 363, 605, 696, 755, 926, 1099]
VARIABLE = list("abcdefghijklmn")
FREE = ["d", "f", "g", "i", "j", "k", "l", "m"]
RCOORD = [(1, 0), (0, 1), (1, -2), (1, 2), (2, -1), (0, 3), (0, 1),
          (1, -4), (2, -1), (1, -4), (2, 1), (2, -3), (1, -2), (4, -3)]
ALPHA = [0, 2, 1, 1, 2, 1, 3, 2, 3, 3, 2, 4, 4, 4]
IDENTITY = {
    "inherited_branch_index": 4, "support_case_index": 5, "family": "rank_one",
    "source_file": RANK, "source_sha256": FIXED[RANK], "projection_joint_class_index": 11,
}
LEAF_IDENTITY = {
    "inherited_projection_identity": IDENTITY, "joint_leaf_index": 0,
    "field_class_index_by_factor": [0], "allowed_deletion_index": ALLOWED,
    "configuration_status": "rationally feasible",
}
USED = {}
PARSED = {}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def deadline():
    require(time.process_time() < CPU_WORK, "working CPU deadline including imports and output")


def read_bound(name, expected, parse=False):
    path = (WORK / name).resolve()
    path.relative_to(UNIT)
    if name not in USED:
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1048576), b""):
                digest.update(block)
        USED[name] = digest.hexdigest()
    require(USED[name] == expected, "SHA256 binding: " + name)
    if parse and name not in PARSED:
        raw = path.read_bytes()
        require(hashlib.sha256(raw).hexdigest() == expected, "JSON changed after binding: " + name)
        PARSED[name] = json.loads(raw)
    return PARSED[name] if parse else None


def source263(document):
    rows = [row for row in document["candidate"] if row["source_id"] == 263]
    require(len(rows) == 1, "unique source263 candidate")
    return rows[0]


def fraction(value):
    require(type(value) in (int, str), "exact rational encoding")
    return F(value)


def vec(values):
    return [fraction(value) for value in values]


def dot(left, right):
    require(len(left) == len(right), "dot dimensions")
    return sum((x * y for x, y in zip(left, right)), F(0))


def pprod(left, right):
    out = [F(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            out[i + j] += a * b
    return out


def pderivative(poly):
    return [i * poly[i] for i in range(1, len(poly))]


def pvalue(poly, x):
    out = F(0)
    for c in reversed(poly):
        out = out * x + c
    return out


def affine_transform(poly, slope, shift):
    return [sum((poly[j] * comb(j, i) * slope ** i * shift ** (j - i)
                 for j in range(i, len(poly))), F(0)) for i in range(len(poly))]


def madd(left, right):
    return [[left[i][j] + right[i][j] for j in range(2)] for i in range(2)]


def mscale(scale, matrix):
    return [[scale * entry for entry in row] for row in matrix]


def mmul(left, right):
    return [[sum((left[i][k] * right[k][j] for k in range(2)), F(0))
             for j in range(2)] for i in range(2)]


def det2(matrix):
    return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]


def minverse(matrix):
    determinant = det2(matrix)
    require(determinant != 0, "invertible field multiplication matrix")
    a, b = matrix[0]
    c, d = matrix[1]
    return [[d / determinant, -b / determinant], [-c / determinant, a / determinant]]


def mtrace(matrix):
    return matrix[0][0] + matrix[1][1]


EYE = [[F(1), F(0)], [F(0), F(1)]]
ZERO = [[F(0), F(0)], [F(0), F(0)]]
THETA = [[F(0), F(-146)], [F(1), F(25)]]


def mevaluate(poly, matrix):
    out = ZERO
    for coefficient in reversed(poly):
        out = madd(mmul(out, matrix), mscale(coefficient, EYE))
    return out


def mcoeff(matrix):
    pair = [matrix[0][0], matrix[1][0]]
    require(matrix == madd(mscale(pair[0], EYE), mscale(pair[1], THETA)),
            "matrix is multiplication by one field element")
    return pair


def determinant(matrix):
    """Cofactor expansion used only for one prescribed four-by-four minor."""
    if len(matrix) == 1:
        return matrix[0][0]
    return sum(((-1) ** j * matrix[0][j] * determinant(
        [row[:j] + row[j + 1:] for row in matrix[1:]])
        for j in range(len(matrix))), F(0))


def vadd(*rows):
    require(rows and all(len(row) == len(rows[0]) for row in rows), "affine dimensions")
    return [sum(column, F(0)) for column in zip(*rows)]


def vscale(value, row):
    return [value * entry for entry in row]


def unit(variable=None, constant=0):
    out = [F(constant)] + [F(0)] * 8
    if variable is not None:
        out[1 + FREE.index(variable)] = F(1)
    return out


def substitute(row, replacement):
    out = list(row)
    for variable, expression in replacement.items():
        position = 1 + FREE.index(variable)
        coefficient = out[position]
        out[position] = F(0)
        out = vadd(out, vscale(coefficient, expression))
    return out


def bind_incoming():
    frame = read_bound(FRAME, FIXED[FRAME], parse=True)
    audit = read_bound(AUDIT, FIXED[AUDIT], parse=True)
    maps = [frame["input_sha256"]]
    for key in ("frozen_b23_artifact_sha256", "frozen_b24_artifact_sha256",
                "verified_profile_input_sha256", "verified_frame_input_sha256", "artifact_sha256"):
        require(type(audit[key]) is dict and audit[key], "complete inherited SHA map " + key)
        maps.append(audit[key])
    incoming = dict(FIXED)
    for mapping in maps:
        for name, digest in mapping.items():
            require(name not in incoming or incoming[name] == digest, "consistent inherited SHA map")
            incoming[name] = digest
    for name, digest in incoming.items():
        read_bound(name, digest)
    require(frame["complete"] is True and frame["assessment_complete"] is True and
            frame["failure"] is None and frame["pending_source_id"] == [], "complete frozen frame")
    for key in ("audit_complete", "profile_audit_complete", "frame_audit_complete",
                "complete_frozen_incoming_scope_verified", "all_selected_parents_audited",
                "all_cartesian_signatures_and_all_zero_omissions_checked",
                "full_ordinary_rows_and_signed_norm_rows_checked", "full_two_by_two_frame_reconstruction_checked"):
        require(audit[key] is True, "frozen complete audit flag " + key)
    require(audit["audit"] == "pass" and audit["failure"] is None and audit["pending_source_id"] == [],
            "frozen audit pass and no pending source")
    require(audit["profile_sha256"] == FIXED[PROFILE] and audit["source_sha256"] == FIXED[FRAME] and
            audit["auditor_sha256"] == FIXED["spectral_quadratic_field_tail_audit.py"] and
            frame["producer_sha256"] == FIXED["spectral_quadratic_field_tail_frame.py"],
            "frozen frame/profile/auditor self bindings")
    require(frame["input_sha256"] == audit["verified_frame_input_sha256"] and
            all(frame["input_sha256"].get(name) == digest
                for name, digest in audit["verified_profile_input_sha256"].items()),
            "full inherited frame and profile input map equality")
    parent, checked = source263(frame), source263(audit)
    require(parent["complete"] is True and parent["excluded"] is False and
            parent["retained_union_deletion_index"] == ALLOWED, "source263 full retained union")
    require(checked["profile_audit"] == checked["frame_audit"] == "pass" and
            checked["inherited_branch_count"] == 6 and checked["support_rejected_branch_count"] == 0 and
            checked["joint_leaf_count_before_lp"] == checked["verified_joint_leaf_count"] == 319 and
            checked["excluded"] is False and checked["retained_union_deletion_index"] == ALLOWED and
            checked["inherited_support_rejected_branch"] == [], "complete source263 coverage counts")
    require(len(parent["branch"]) == len(checked["verified_inherited_branch"]) == 6,
            "all six inherited branches")
    identities, survivors, live_leaf = [], [], None
    for branch_index, (branch, branch_audit) in enumerate(zip(parent["branch"], checked["verified_inherited_branch"])):
        identity = branch["inherited_projection_identity"]
        require(identity["inherited_branch_index"] == branch_index and identity["source_file"] == RANK and
                identity["source_sha256"] == FIXED[RANK], "ordered original branch identity")
        for key in ("inherited_projection_identity", "before_field_allowed_deletion_index",
                    "omitted_all_zero_joint_class", "excluded"):
            require(branch[key] == branch_audit[key], "branch audit metadata " + key)
        require(len(branch["leaf"]) == branch_audit["verified_joint_leaf_count"], "branch leaf coverage")
        for leaf_index, leaf in enumerate(branch["leaf"]):
            require(leaf["joint_leaf_index"] == leaf_index, "complete ordered leaf metadata")
            status = leaf["configuration"]["status"]
            require(status in ("infeasible", "rationally feasible"), "terminal inherited leaf status")
            entry = {"inherited_projection_identity": identity, "joint_leaf_index": leaf_index,
                     "field_class_index_by_factor": leaf["field_class_index_by_factor"],
                     "allowed_deletion_index": leaf["allowed_deletion_index"], "configuration_status": status}
            identities.append(entry)
            if status == "rationally feasible":
                survivors.append(entry)
                live_leaf = leaf
        require(branch["excluded"] is all(leaf["configuration"]["status"] == "infeasible"
                                            for leaf in branch["leaf"]), "inherited branch exclusion status")
    require(len(identities) == 319 and identities == checked["verified_leaf_identity"] and
            survivors == [LEAF_IDENTITY], "all319 audit identities and unique complete fourteen-type leaf")
    ordinary = read_bound(ORDINARY, FIXED[ORDINARY], parse=True)
    metadata_document = read_bound(METADATA, FIXED[METADATA], parse=True)
    metadata_audit = read_bound("spectral_resultant_squareclass_profile_audit.json",
                              FIXED["spectral_resultant_squareclass_profile_audit.json"], parse=True)
    rank_document = read_bound(RANK, FIXED[RANK], parse=True)
    metadata, old = source263(metadata_document), source263(rank_document)
    require(metadata_document["factor_profile_complete"] is True and metadata_audit["audit_complete"] is True and
            metadata_audit["artifact_sha256"][METADATA] == FIXED[METADATA], "original factor metadata audited")
    for row in (parent, metadata):
        require(row["ordinary_record_file"] == ORDINARY and row["ordinary_record_sha256"] == FIXED[ORDINARY],
                "original deletion record binding")
    require(ordinary["complete"] is True and ordinary["deck_size"] == len(ordinary["deck"]) == 1106 and
            ordinary["distinct_eigenvalue_count"] == 7 and ordinary["eleven_multiplicity"] == 12 and
            ordinary["origin"]["source_id_at_enumeration"] == [263], "complete original source263 ordinary record")
    require(rank_document["assessment_complete"] is True and old["record_file"] == ORDINARY and
            old["record_sha256"] == FIXED[ORDINARY] and old["rationally_feasible_joint_class_index"] == [0, 4, 5, 7, 11, 13],
            "original rational rank-one source binding")
    for branch in parent["branch"]:
        joint = old["joint_class"][branch["inherited_projection_identity"]["projection_joint_class_index"]]
        require(joint["configuration"]["status"] == "rationally feasible" and
                joint["allowed_deletion_index"] == branch["before_field_allowed_deletion_index"],
                "original projection class covers full inherited branch")
    return {"parent": parent, "checked": checked, "leaf": live_leaf, "ordinary": ordinary,
            "metadata": metadata, "old": old, "incoming": incoming, "identities": identities}


def reconstruct(data):
    metadata, ordinary, leaf = data["metadata"], data["ordinary"], data["leaf"]
    declared = [([1, -15], 1), ([1, -7], 1), ([1, -13], 2), ([1, -11], 12), ([1, -25, 146], 1)]
    require(len(metadata["factor"]) == 5, "all original characteristic factors")
    factors = [([F(5), F(1)], 41)]
    for saved, (descending, multiplicity) in zip(metadata["factor"], declared):
        require(saved["polynomial_descending"] == descending and saved["multiplicity"] == multiplicity and
                saved["degree"] == len(descending) - 1 and saved["simple"] is (multiplicity == 1),
                "original complete factor multiplicity")
        factors.append((vec(descending)[::-1], multiplicity))
    minimum, nonminus = [F(1)], [F(1)]
    degree = 0
    for position, (factor, multiplicity) in enumerate(factors):
        minimum = pprod(minimum, factor)
        degree += (len(factor) - 1) * multiplicity
        if position:
            for _ in range(multiplicity):
                nonminus = pprod(nonminus, factor)
    require(degree == 59 and len(nonminus) == 19, "full characteristic degree and multiplicities")
    for row in (metadata, data["parent"], data["old"]):
        require(vec(row["minimal_polynomial_descending"]) == minimum[::-1], "full degree7 minimal polynomial")
    require(minimum[::-1] == vec([1, -66, 1717, -21422, 111051, 147194, -3820865, 10960950]),
            "hand minimal polynomial expansion")
    require([value / (2 ** 17) for value in affine_transform(nonminus, F(2), F(11))] ==
            [F(0)] + vec(ordinary["F_coefficient"])[::-1], "entire original shifted F polynomial")
    characteristic = nonminus
    for _ in range(41):
        characteristic = pprod(characteristic, [F(5), F(1)])
    require(len(characteristic) == 60, "entire degree59 characteristic expansion")
    require([value / (2 ** 7) for value in affine_transform(minimum, F(2), F(11))][::-1] ==
            vec(ordinary["squarefree"]), "entire original squarefree polynomial")
    derivative = pderivative(minimum)
    weighted = [F(0)] * 7
    for position, (factor, multiplicity) in enumerate(factors):
        term = pderivative(factor)
        for other, (cofactor, _) in enumerate(factors):
            if position != other:
                term = pprod(term, cofactor)
        weighted = [a + multiplicity * b for a, b in zip(weighted, term)]
    target = [value / 64 for value in affine_transform(weighted, F(2), F(11))][::-1]
    require(target == vec(ordinary["target"]) == vec(data["parent"]["rebuilt_full_ordinary_target_descending"]) ==
            vec([59, 0, -590, 78, 1508, -152, -768]), "full ordinary weighted target")
    h = {index: [64 * value for value in affine_transform(vec(ordinary["deck"][index])[::-1], F(1, 2), F(-11, 2))]
         for index in ALLOWED}
    require(mevaluate(vec([146, -25, 1]), THETA) == ZERO, "quadratic companion relation")
    eta = mscale(F(1, 5), madd(mscale(F(13), EYE), mscale(F(-1), THETA)))
    beta = [madd(mscale(F(x), EYE), mscale(F(y), eta)) for x, y in RCOORD]
    frame = leaf["factor_frame"]
    require(len(frame) == 1, "one simple quadratic factor frame")
    frame = frame[0]
    for key, expected in {"factor_position": 0, "factor_index_in_metadata": 4,
                          "factor_polynomial_descending": [1, -25, 146], "field_class_index": 0,
                          "representative_deletion_index": 0, "positive_row_scale": 5, "target": 0}.items():
        require(frame[key] == expected, "complete quadratic interface " + key)
    require(set(frame["beta_ascending"]) == set(map(str, ALLOWED)), "all fourteen saved beta keys")
    residue = {index: mevaluate(poly, THETA) for index, poly in h.items()}
    mprime = mevaluate(derivative, THETA)
    require(mcoeff(mprime) == vec([3605, 425]) and
            mevaluate(weighted, THETA) == mprime, "full quadratic derivative and trace-target residue")
    normalized, squares = [], []
    for position, index in enumerate(ALLOWED):
        require(mcoeff(beta[position]) == vec(frame["beta_ascending"][str(index)]), "saved beta basis conversion")
        square = mmul(beta[position], beta[position])
        squares.append(mcoeff(square))
        require(mmul(square, residue[0]) == residue[index],
                "saved beta square ratio against original deletion")
        require(det2(beta[position]) == fraction(frame["norm_by_allowed_index"][position]), "full beta norm row")
        normalized.append(mmul(residue[index], minverse(mprime)))
        require(mmul(normalized[-1], mprime) == residue[index], "normalized original quadratic projector")
    norm_row = [5 * det2(matrix) for matrix in beta]
    require(norm_row == vec(frame["scaled_norm_by_allowed_index"]), "scaled original quadratic norm row")
    columns = [vec(ordinary["deck"][index]) + [norm_row[position]] for position, index in enumerate(ALLOWED)]
    require(columns == [vec(column) for column in leaf["full_column_by_allowed_index"]] and
            target + [F(0)] == vec(leaf["full_target"]), "complete 8 by14 original system")
    count_matrix = [list(row) for row in zip(*columns)]
    require(count_matrix[1] == [0] * 14 and count_matrix[2] == vscale(-10, count_matrix[0]),
            "both redundant original rows")
    full_target = target + [F(0)]
    derivative_at = {value: pvalue(derivative, F(value)) for value in [7, 11, 13, 15]}
    require(derivative_at == {7: -46080, 11: -4096, 13: 4320, 15: -5120}, "all full minimal derivative values")
    rational = {value: [pvalue(h[index], F(value)) / derivative_at[value] for index in ALLOWED]
                for value in derivative_at}
    scaled = {value: [(value + 5) * entry for entry in diagonal] for value, diagonal in rational.items()}
    expected_scaled = {
        7: [0, "2/5", "1/10", "1/10", "2/5", "1/10", "9/10", "2/5", "9/10", "9/10", "2/5", "8/5", "8/5", "8/5"],
        11: [3, 2, 4, 0, 2, 1, 1, 1, 1, 0, 0, 0, 1, 0],
        13: ["8/5", "12/5", 0, "12/5", "8/5", "8/5", "12/5", "8/5", "8/5", "8/5", 0, "12/5", 0, 0],
        15: [0, 0, "1/2", "1/2", 0, "1/2", "1/2", 0, "1/2", "1/2", 2, 0, 2, 0],
    }
    require(all(scaled[value] == vec(expected_scaled[value]) for value in scaled), "all56 weighted rational diagonals")
    require(rational[7] == [F(alpha * alpha, 120) for alpha in ALPHA], "all14 simple rational amplitudes")
    require(all(entry >= 0 for row in rational.values() for entry in row), "nonnegative rational projector diagonals")
    weighted_reference = mmul(madd(THETA, mscale(F(5), EYE)), normalized[0])
    coefficient = mcoeff(weighted_reference)
    require(mcoeff(residue[0]) == vec([367, -21]) and coefficient == vec(["141/205", "-8/205"]),
            "independent hand reference residue and weighted normalization")
    newton = [F(2), F(25)]
    for _ in range(2):
        newton.append(25 * newton[-1] - 146 * newton[-2])
    gamma = [[coefficient[0] * newton[i + j] + coefficient[1] * newton[i + j + 1]
              for j in range(2)] for i in range(2)]
    theta_powers = [EYE, THETA, mmul(THETA, THETA)]
    require(all(gamma[i][j] == mtrace(mmul(weighted_reference, theta_powers[i + j]))
                for i in range(2) for j in range(2)), "Newton and multiplication-matrix weighted traces")
    require(gamma == [vec(["2/5", "21/5"]), vec(["21/5", "233/5"])], "weighted power-basis trace matrix")
    change = [[F(1), F(0)], [F(13, 5), F(-1, 5)]]
    basis = [[sum((change[i][u] * gamma[u][v] * change[j][v] for u in range(2) for v in range(2)), F(0))
              for j in range(2)] for i in range(2)]
    require(basis == [vec(["2/5", "1/5"]), vec(["1/5", "1/5"])] and
            basis[0][0] > 0 and det2(basis) == F(1, 25), "positive definite eta-basis weighted form")
    pair_scope = [(1099, index) for index in ALLOWED] + [(32, 32)]
    kernels = []
    for left, right in pair_scope:
        lp, rp = ALLOWED.index(left), ALLOWED.index(right)
        value = mtrace(mmul(weighted_reference, mmul(beta[lp], beta[rp])))
        require(value == sum((RCOORD[lp][i] * basis[i][j] * RCOORD[rp][j]
                              for i in range(2) for j in range(2)), F(0)), "prescribed weighted pair identity")
        kernels.append([left, right, value])
    require([entry[2] for entry in kernels] == vec([1, "1/5", "3/5", "7/5", "9/5", "3/5", "1/5",
            "1/5", "9/5", "1/5", "11/5", "7/5", "3/5", "17/5", "2/5"]), "all15 prescribed weighted entries")
    orthogonal = [[F(alpha * row[k]) for alpha, row in zip(ALPHA, RCOORD)] for k in range(2)]
    require(orthogonal == [vec([0, 0, 1, 1, 4, 0, 0, 2, 6, 3, 4, 8, 4, 16]),
                           vec([0, 2, -2, 2, -2, 3, 3, -8, -3, -12, 2, -12, -8, -12])],
            "both complete fourteen-column orthogonality rows")
    return {"factors": factors, "characteristic": characteristic, "minimum": minimum, "derivative": derivative, "target": full_target,
            "weighted_target": weighted, "h": h, "beta": [mcoeff(value) for value in beta],
            "square": squares, "residue": [mcoeff(residue[index]) for index in ALLOWED], "rho": coefficient,
            "normalized": [mcoeff(value) for value in normalized], "norm_row": norm_row, "columns": columns,
            "count_matrix": count_matrix, "derivative_at": derivative_at, "rational": rational,
            "scaled": scaled, "gamma": gamma, "basis": basis, "kernels": kernels, "orthogonal": orthogonal}


def count_affine(rebuilt):
    matrix, target = rebuilt["count_matrix"], rebuilt["target"]
    lam = [value / 82 for value in vec([-136, 0, 0, 6, 8, -3, "25/4", -1])]
    mu = vec([48, 0, 0, -4, -2, -1, "-1/2", 0])
    lam_image = [dot(lam, column) for column in rebuilt["columns"]]
    mu_image = [dot(mu, column) for column in rebuilt["columns"]]
    require(lam_image == vec([0, 0, 0, 1, 0, 1, 0, 1, 0, 1, 1, 0, 0, 0]) and dot(lam, target) == 2,
            "full fourteen-column h row certificate")
    require(mu_image == vec([0, 0, 1, 1, 0, 1, 1, 0, 1, 1, 4, 0, 4, 0]) and dot(mu, target) == 40,
            "full fourteen-column c row certificate")
    affine = {variable: unit(variable) for variable in FREE}
    affine["h"] = vadd(unit(constant=2), *[vscale(-1, affine[x]) for x in ["d", "f", "j", "k"]])
    affine["c"] = vadd(unit(constant=40), *[vscale(-1, affine[x]) for x in ["d", "f", "g", "i", "j"]],
                        vscale(-4, affine["k"]), vscale(-4, affine["m"]))
    rows, dependent = [0, 3, 5, 6], ["a", "b", "e", "n"]
    minor = [[matrix[i][VARIABLE.index(x)] for x in dependent] for i in rows]
    det = determinant(minor)
    require(det == 24, "prescribed four-by-four cofactor determinant")
    rhs = [vadd(unit(constant=target[i]), *[vscale(-matrix[i][VARIABLE.index(x)], expression)
                                         for x, expression in affine.items()]) for i in rows]
    for column, variable in enumerate(dependent):
        values = []
        for coordinate in range(9):
            replaced = [[rhs[i][coordinate] if j == column else minor[i][j] for j in range(4)] for i in range(4)]
            values.append(determinant(replaced) / det)
        affine[variable] = values
    expected = {
        "h": [2, -1, -1, 0, 0, -1, -1, 0, 0],
        "b": [1, 3, 2, -1, 0, 0, 6, -3, 0],
        "e": [29, -14, -9, -5, -6, -5, -29, 3, -15],
        "n": [-3, 3, 2, 1, 1, 1, 6, -1, 3],
        "c": [40, -1, -1, -1, -1, -1, -4, 0, -4],
        "a": [-10, 9, 6, 5, 5, 5, 21, 0, 15],
    }
    require(all(affine[x] == vec(expression) for x, expression in expected.items()), "independent complete affine solution")
    row_substitution = [vadd(*[vscale(row[j], affine[variable]) for j, variable in enumerate(VARIABLE)]) for row in matrix]
    require(row_substitution == [unit(constant=value) for value in target], "all eight full affine row substitutions")
    require(lam_image[7] == mu_image[2] == 1 and lam_image[2] == mu_image[7] == 0 and
            all(lam_image[VARIABLE.index(x)] == mu_image[VARIABLE.index(x)] == 0 for x in dependent),
            "two row certificates plus invertible minor prove rank at least six")
    return {"affine": affine, "lambda": lam, "lambda_image": lam_image, "mu": mu, "mu_image": mu_image,
            "minor": minor, "minor_determinant": det, "row_substitution": row_substitution}


def closure(rebuilt, count):
    affine, scaled = count["affine"], rebuilt["scaled"]
    cross = [entry[2] for entry in rebuilt["kernels"][:14]]
    require(all(scaled[value][13] == 0 for value in [11, 13, 15]), "type1099 has zero repeated and15 rows")
    self_values = [cross[13] + scaled[7][13], cross[13] - scaled[7][13]]
    require(self_values == vec([5, "9/5"]) and all(value not in (-1, 1) for value in self_values),
            "two type1099 vertices impossible, so n at most one")
    forced = [0, 1, 1, -1, -1, 1, -1, 1, None, -1, None, None, -1]
    cross_table = []
    for position, index in enumerate(ALLOWED[:13]):
        simple = F(2 * ALPHA[position], 5)
        plus, minus = cross[position] + simple, cross[position] - simple
        if forced[position] is None:
            require(plus not in (-1, 1) and minus not in (-1, 1), "prescribed impossible1099 cross type")
        elif forced[position] == 0:
            require(simple == 0 and plus == minus == 1, "zero simple amplitude leaves vertex sign free")
        elif forced[position] == 1:
            require(plus in (-1, 1) and minus not in (-1, 1), "each individual plus sign forced")
        else:
            require(minus in (-1, 1) and plus not in (-1, 1), "each individual minus sign forced")
        cross_table.append([index, cross[position], simple, plus, minus, forced[position]])
    require([index for index, sign in zip(ALLOWED[:13], forced) if sign is None] == [363, 696, 755],
            "n1 forces precisely i,k,l zero")
    coefficient = [F(0) if sign is None else sign * rebuilt["orthogonal"][0][j]
                   for j, sign in enumerate(forced)] + [rebuilt["orthogonal"][0][13]]
    require(coefficient == vec([0, 0, 1, -1, -4, 0, 0, 2, 0, -3, 0, 0, -4, 16]),
            "n1 full first orthogonality coefficient after individual forced signs")
    n1_orthogonal = vadd(unit(constant=16), *[vscale(coefficient[j], affine[x])
                                            for j, x in enumerate(VARIABLE[:13])])
    zeros = {x: unit() for x in ["i", "k", "l"]}
    n1_orthogonal = substitute(n1_orthogonal, zeros)
    n1_count = substitute(vadd(affine["n"], unit(constant=-1)), zeros)
    require(n1_orthogonal == vec([-56, 52, 33, 19, 0, 14, 0, 0, 52]) and
            n1_count == vec([-4, 3, 2, 1, 0, 1, 0, 0, 3]), "both full n1 substituted equations")
    n1_difference = vadd(n1_orthogonal, vscale(-14, n1_count))
    require(n1_difference == vec([0, 10, 5, 5, 0, 0, 0, 0, 10]), "positive n1 elimination certificate")
    require(all(n1_difference[1 + FREE.index(x)] > 0 for x in ["d", "f", "g", "m"]),
            "nonnegativity forces d,f,g,m zero")
    n1_zero = {x: unit() for x in ["d", "f", "g", "i", "k", "l", "m"]}
    require(substitute(n1_count, n1_zero) == vadd(unit("j"), unit(constant=-4)), "n1 then forces j4")
    require(substitute(affine["h"], {**n1_zero, "j": unit(constant=4)}) == unit(constant=-2),
            "n1 forces negative h, hence n0")
    require(rebuilt["kernels"][-1] == [32, 32, F(2, 5)] and scaled[13][2] == 0,
            "type32 quadratic constant block and zero13 block")
    rank_sum = 1 + 1 + 12 + 1
    require(rank_sum == 15 and 25 - rank_sum == 10 and rank_sum * 24 == 360 and
            F(rank_sum * 24, 25 - rank_sum) == 36, "type32 PSD rank and trace capacity36")
    l_from_n0 = vadd(affine["n"], unit("l"))
    require(l_from_n0 == vec([-3, 3, 2, 1, 1, 1, 6, 0, 3]), "n0 determines l")
    b_from_n0 = substitute(affine["b"], {"l": l_from_n0})
    require(b_from_n0 == vec([10, -6, -4, -4, -3, -3, -12, 0, -9]), "n0 complete b inequality")
    require(-b_from_n0[1 + FREE.index("k")] > b_from_n0[0] and
            2 * -b_from_n0[1 + FREE.index("m")] > b_from_n0[0], "nonnegative integers force k0 and m at most1")
    positive_names = ["d", "f", "g", "i", "j"]
    require(all(-b_from_n0[1 + FREE.index(x)] >= 3 for x in positive_names) and
            3 * 3 <= 10 < 3 * 4, "m0 integer weighted bound gives sum at most3")
    c_m0 = substitute(affine["c"], {"k": unit(), "m": unit()})
    require(c_m0 == vadd(unit(constant=40), *[vscale(-1, unit(x)) for x in positive_names]) and
            40 - 3 == 37 > 36, "m0 contradicts capacity")
    b_m1 = substitute(b_from_n0, {"k": unit(), "m": unit(constant=1)})
    require(b_m1[0] == 1 and all(-b_m1[1 + FREE.index(x)] > 1 for x in positive_names),
            "m1 nonnegative inequality forces all five counts zero")
    final_free = {x: unit(constant=int(x == "m")) for x in FREE}
    require(substitute(l_from_n0, final_free) == unit(), "forced l0")
    forced_count = [substitute(affine[x], final_free)[0] for x in VARIABLE]
    require(forced_count == vec([5, 1, 36, 0, 14, 0, 0, 2, 0, 0, 0, 0, 1, 0]), "single forced complete vector")
    require([dot(row, forced_count) for row in rebuilt["count_matrix"]] == rebuilt["target"],
            "forced vector checked against every original row")
    supported = [[entry if forced_count[j] else F(0) for j, entry in enumerate(row)] for row in rebuilt["orthogonal"]]
    parity = [(2 * a + b) / 2 for a, b in zip(*supported)]
    require(parity == vec([0, 1, 0, 0, 3, 0, 0, -2, 0, 0, 0, 0, 0, 0]) and
            all(entry.denominator == 1 for entry in parity) and dot(parity, forced_count) % 2 == 1,
            "forced count-sign parity makes full orthogonality impossible")
    return {"self_values": self_values, "cross_table": cross_table, "n1_coefficient": coefficient,
            "n1_orthogonal": n1_orthogonal, "n1_count": n1_count, "n1_difference": n1_difference,
            "rank_bound": rank_sum, "capacity": 36, "l_from_n0": l_from_n0, "b_from_n0": b_from_n0,
            "b_m1": b_m1, "forced_count": forced_count, "supported_orthogonal": supported, "parity": parity}


def encode(value):
    if isinstance(value, F):
        return str(value)
    if isinstance(value, dict):
        return {str(key): encode(entry) for key, entry in value.items()}
    if isinstance(value, (list, tuple)):
        return [encode(entry) for entry in value]
    return value


def arithmetic_encoding(value):
    """Match the documented data schema, without importing producer code."""
    if isinstance(value, (F, int)) and not isinstance(value, bool):
        return str(F(value))
    if isinstance(value, dict):
        return {str(key): arithmetic_encoding(entry) for key, entry in value.items()}
    if isinstance(value, (list, tuple)):
        return [arithmetic_encoding(entry) for entry in value]
    return value


def expected_certificate(data, rebuilt, count, proof):
    """Every producer data field is independently reconstructed or SHA-bound."""
    polynomial = {
        "factor_ascending_and_multiplicity": rebuilt["factors"],
        "characteristic_ascending": rebuilt["characteristic"],
        "minimal_ascending": rebuilt["minimum"],
        "multiplicity_weighted_target_h_ascending": rebuilt["weighted_target"],
        "ordinary_target_descending": rebuilt["target"][:7],
        "h_ascending_by_type": {str(index): rebuilt["h"][index] for index in ALLOWED},
        "minimal_derivative_mod_q": [3605, 425], "target_h_mod_q": [3605, 425],
    }
    count_data = {
        "rows": rebuilt["count_matrix"], "target": rebuilt["target"],
        "free_type_order": [ALLOWED[VARIABLE.index(x)] for x in FREE],
        "dependent_type_order": [0, 1, 32, 75, 229, 1099], "rank": 6, "affine_dimension": 8,
        "affine_constant_then_free_coefficient_by_type": {
            str(index): count["affine"][variable] for index, variable in zip(ALLOWED, VARIABLE)},
        "full_row_substitution": count["row_substitution"],
        "direct_row_certificate": [
            {"multiplier": count["lambda"], "evaluated_row": count["lambda_image"], "target": 2},
            {"multiplier": count["mu"], "evaluated_row": count["mu_image"], "target": 40}],
        "direct_minor": count["minor"], "direct_minor_determinant": count["minor_determinant"],
    }
    quadratic = {
        "reference_type": 0, "reference_h_mod_q": rebuilt["residue"][0],
        "basis_eta_ascending": [F(13, 5), F(-1, 5)],
        "coefficient_row_by_type": dict(zip(map(str, ALLOWED), RCOORD)),
        "raw_saved_root_identity_by_type": {
            str(index): {"beta_ascending": rebuilt["beta"][j], "beta_squared_mod_q": rebuilt["square"][j],
                         "h_mod_q": rebuilt["residue"][j], "norm": rebuilt["norm_row"][j] / 5}
            for j, index in enumerate(ALLOWED)},
        "norm_row_scale": 5, "scaled_norm_row": rebuilt["norm_row"],
    }
    rational_order = [7, 11, 13, 15]
    diagonal = {str(index): [rebuilt["rational"][value][j] for value in rational_order]
                for j, index in enumerate(ALLOWED)}
    weighted = {str(index): [rebuilt["scaled"][value][j] for value in rational_order]
                for j, index in enumerate(ALLOWED)}
    residual = {index: 5 - sum(row, F(0)) for index, row in weighted.items()}
    require(residual["32"] == rebuilt["kernels"][-1][2] and
            residual["1099"] == rebuilt["kernels"][-2][2], "critical pair diagonals equal spectral residual")
    pair_certificate = [{"left_type": left, "right_type": right, "weighted_quadratic_entry": value}
                        for left, right, value in rebuilt["kernels"]]
    projector = {
        "rational_eigenvalue_order": rational_order, "rational_rank": [1, 12, 2, 1],
        "minimal_derivative_at_rational_eigenvalue": rebuilt["derivative_at"],
        "normalized_diagonal_by_type": diagonal, "weighted_diagonal_by_type": weighted,
        "quadratic_diagonal_from_residual_by_type": residual,
        "simple7_amplitude_by_type": dict(zip(map(str, ALLOWED), ALPHA)), "simple7_square_denominator": 120,
        "weighted_quadratic_rho_ascending": rebuilt["rho"], "weighted_quadratic_basis": rebuilt["basis"],
        "weighted_quadratic_basis_determinant": det2(rebuilt["basis"]),
        "new_weighted_pair_domain": [[left, right] for left, right, _ in rebuilt["kernels"]],
        "new_weighted_pair_certificate": pair_certificate, "full_orthogonality_rows": rebuilt["orthogonal"],
    }
    cross = []
    for index, value, amplitude, plus, minus, sign in proof["cross_table"]:
        allowed_sign = [1, -1] if sign == 0 else ([] if sign is None else [sign])
        cross.append({"type": index, "quadratic_entry": value, "simple7_amplitude": amplitude,
                      "same_opposite_values": [plus, minus], "allowed_sign_ratio": allowed_sign})
    cross.append({"type": 1099, "quadratic_entry": rebuilt["kernels"][-2][2],
                  "simple7_amplitude": rebuilt["scaled"][7][13],
                  "same_opposite_values": proof["self_values"], "allowed_sign_ratio": []})
    parity_value = dot(proof["parity"], proof["forced_count"])
    closure_data = {
        "type1099_cross_option": cross,
        "type1099_absence": {
            "maximum_count_from_self_pair": 1, "n1_forced_absent_type": [363, 696, 755],
            "n1_forced_orthogonality_count_row": proof["n1_coefficient"],
            "n1_orthogonality_constant_then_free_coefficient": proof["n1_orthogonal"],
            "n1_count_constant_then_free_coefficient": proof["n1_count"],
            "nonnegative_difference": proof["n1_difference"], "forced_zero_type": [57, 83, 148, 926],
            "forced_j_count": 4, "contradictory_h_count": -2, "conclusion_n": 0,
        },
        "type32_capacity": {"rank_part": [1, 1, 12, 1], "rank_upper": proof["rank_bound"],
                            "trace_coefficient": 5, "trace_square_quadratic_linear_coefficient": [1, 24],
                            "capacity": proof["capacity"]},
        "final_count_reduction": {
            "l_when_n0": proof["l_from_n0"], "b_when_n0": proof["b_from_n0"],
            "penalty_by_free_coordinate": [-entry for entry in proof["b_from_n0"][1:]],
            "forced_k": 0, "m_upper": 1, "m0_free_sum_upper": 3,
            "m0_c_lower": 37, "m1_remaining_budget": proof["b_m1"][0],
            "unique_final_count": proof["forced_count"], "reduced_orthogonality_rows": proof["supported_orthogonal"],
            "terminal_parity_row": proof["parity"], "terminal_count_dot_product": parity_value,
            "terminal_residue_mod2": parity_value % 2,
        },
    }
    return {
        "type_order": ALLOWED,
        "binding": {"input_sha256": data["incoming"],
                    "incoming_branch": data["checked"]["verified_inherited_branch"],
                    "incoming_leaf": data["identities"], "retained_leaf_identity": LEAF_IDENTITY,
                    "old_leaf_exclusions_inherited_without_replay": True,
                    "common_quadratic_switching_theorem_inherited": True},
        "arithmetic": arithmetic_encoding({"polynomial": polynomial, "count": count_data, "quadratic": quadratic,
                                          "projector": projector, "closure": closure_data}),
    }


def compare_exact(actual, expected, path="certificate"):
    if type(expected) is dict:
        require(type(actual) is dict and set(actual) == set(expected), "exact dictionary keys: " + path)
        for key, entry in expected.items():
            compare_exact(actual[key], entry, path + "." + key)
    elif type(expected) is list:
        require(type(actual) is list and len(actual) == len(expected), "exact list scope: " + path)
        for position, (got, wanted) in enumerate(zip(actual, expected)):
            compare_exact(got, wanted, path + "[" + str(position) + "]")
    else:
        require(type(actual) is type(expected) and actual == expected, "exact scalar comparison: " + path)


def verify_production(production, producer_sha, expected):
    for key in ("complete", "assessment_complete", "source263_excluded", "complete_frozen_incoming_scope_verified"):
        require(production[key] is True, "complete producer flag " + key)
    require(production["independent_audit_complete"] is False and production["source_id"] == 263 and
            production["failure"] is None and production["producer_sha256"] == producer_sha,
            "producer identity and historical audit status")
    require(production["budget_whole_process_cpu_seconds"] == 2 and
            production["working_cpu_deadline_seconds_including_import"] == 1.5 and
            0 <= production["elapsed_cpu_seconds_including_import_before_output"] < 1.5,
            "producer bounded process CPU")
    for key in ("new_square_decisions_run", "integer_or_polynomial_factorization_run", "linear_programs_run",
                "graph_or_sign_or_count_enumeration_run", "old_mathematical_certificate_replayed",
                "mathematical_module_imported", "other_parent_mathematics_run"):
        require(production[key] is False, "producer forbidden operation flag " + key)
    compare_exact(production["input_sha256"], expected["binding"]["input_sha256"], "producer input map")
    compare_exact(production["certificate"], expected)


def fail_closed(result, message):
    for key in ("audit_complete", "parent_excluded", "source263_excluded", "complete_frozen_incoming_scope_verified"):
        result[key] = False
    result["audit"] = "fail"
    result["failure"] = message


def main():
    output = WORK / (PREFIX + "_numeric_audit.json")
    result = {
        "scope": "Independent B27 source263 audit: all319 frozen leaf identities; all14 original columns; exactly15 new weighted pairs",
        "source_id": 263, "audit_complete": False, "parent_excluded": False, "source263_excluded": False,
        "complete_frozen_incoming_scope_verified": False, "audit": "fail", "failure": None,
        "input_sha256": USED, "budget_whole_process_cpu_seconds": CPU_HARD,
        "working_cpu_deadline_seconds_including_import": CPU_WORK,
        "standard_library_only": True, "producer_or_helper_or_old_auditor_imported": False,
        "new_square_decisions_run": False, "saved_square_identity_verification_only": True,
        "integer_or_polynomial_factorization_run": False, "linear_programs_run": False,
        "count_vector_enumeration_run": False, "sign_assignment_search_run": False,
        "graph_construction_or_enumeration_run": False, "other_parent_arithmetic_run": False,
        "old_mathematical_certificate_replayed": False, "unknown_projector_matrix_constructed": False,
        "independent_field_method": "two-by-two multiplication matrices, full minimal derivative, and Newton power-sum traces",
        "independent_count_method": "two prescribed full-column row certificates and Cramer cofactor determinants on rows0,3,5,6 and columns a,b,e,n",
        "geometric_theorem_in_frozen_hand_audit": "simple rational projector orthogonality; PSD zero rows and rank/trace capacity; individual-sign parity",
    }
    try:
        require(not output.exists(), "audit output already exists; exclusive output required")
        parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
        parser.add_argument("--expected-producer-sha256", required=True)
        parser.add_argument("--expected-output-sha256", required=True)
        args = parser.parse_args()
        for value in (args.expected_producer_sha256, args.expected_output_sha256):
            require(len(value) == 64 and all(character in "0123456789abcdef" for character in value),
                    "explicit frozen SHA256 command argument")
        data = bind_incoming()
        rebuilt = reconstruct(data)
        count = count_affine(rebuilt)
        proof = closure(rebuilt, count)
        expected = expected_certificate(data, rebuilt, count, proof)
        read_bound(PREFIX + ".py", args.expected_producer_sha256)
        production = read_bound(PREFIX + ".json", args.expected_output_sha256, parse=True)
        verify_production(production, args.expected_producer_sha256, expected)
        deadline()
        result.update({
            "audit_complete": True, "parent_excluded": True, "source263_excluded": True,
            "complete_frozen_incoming_scope_verified": True, "audit": "pass",
            "incoming_branch_count": 6, "incoming_joint_leaf_count": 319,
            "inherited_excluded_leaf_count": 318, "newly_excluded_leaf_count": 1,
            "verified_retained_leaf_identity": LEAF_IDENTITY,
            "verified_incoming_input_sha256": data["incoming"],
            "verified_producer_certificate_sections": list(expected["arithmetic"]),
            "entire_producer_certificate_compared": True,
            "original_F_polynomial_transform_verified": True,
            "full_count_matrix_shape": [8, 14], "coefficient_rank": 6, "affine_dimension": 8,
            "count_minor_row": [0, 3, 5, 6], "count_minor_type": [0, 1, 75, 1099],
            "count_minor_determinant": count["minor_determinant"],
            "count_affine_by_variable": count["affine"],
            "verified_beta_square_identity_count": 14,
            "normalized_quadratic_projector_ascending_by_type": dict(zip(map(str, ALLOWED), rebuilt["normalized"])),
            "verified_rational_projector_diagonal_count": 56,
            "verified_weighted_type_pair_count": 15,
            "verified_weighted_type_pair": rebuilt["kernels"],
            "weighted_power_basis_trace_matrix": rebuilt["gamma"],
            "weighted_eta_basis_matrix": rebuilt["basis"],
            "type1099_excluded": True, "type32_capacity": proof["capacity"],
            "unique_forced_count_vector": proof["forced_count"], "terminal_parity_row": proof["parity"],
            "terminal_count_residue_mod2": dot(proof["parity"], proof["forced_count"]) % 2,
            "artifact_sha256": {PREFIX + ".py": args.expected_producer_sha256,
                                PREFIX + ".json": args.expected_output_sha256},
            "theory_audit_sha256": FIXED[PREFIX + "_theory_audit.md"],
        })
    except BaseException as error:
        fail_closed(result, type(error).__name__ + ": " + str(error))
    finally:
        # Explicit working-budget checks cover serialization and output; hard2 stays active.
        signal.setitimer(signal.ITIMER_PROF, 0)
    result["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
    result["input_count"] = len(USED)
    result["peak_rss_bytes"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if result["elapsed_cpu_seconds_including_import_before_output"] >= CPU_WORK:
        fail_closed(result, "BudgetExpired: working CPU deadline before output")
    payload = json.dumps(encode(result), indent=2, sort_keys=True) + "\n"
    if time.process_time() >= CPU_WORK:
        fail_closed(result, "BudgetExpired: working CPU deadline during serialization")
        payload = json.dumps(encode(result), indent=2, sort_keys=True) + "\n"
    with output.open("x", encoding="utf-8") as stream:
        stream.write(payload)
        stream.flush()
        after_output_cpu = time.process_time()
        if after_output_cpu >= CPU_WORK and result["audit_complete"]:
            # Only this just-created artifact is rewritten; an existing file is never opened for writing.
            fail_closed(result, "BudgetExpired: working CPU deadline during output")
            stream.seek(0)
            stream.write(json.dumps(encode(result), indent=2, sort_keys=True) + "\n")
            stream.truncate()
            stream.flush()
    print(json.dumps({"audit_complete": result["audit_complete"], "source263_excluded": result["source263_excluded"],
                      "failure": result["failure"], "cpu_seconds_including_import_and_output": after_output_cpu}))
    return 0 if result["audit_complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
