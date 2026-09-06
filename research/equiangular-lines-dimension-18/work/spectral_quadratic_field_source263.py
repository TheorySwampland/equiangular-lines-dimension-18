"""B27 source-263 fixed scalar certificate; execution requires separate approval.

Only the fourteen retained columns receive new arithmetic. The other 318 leaf
exclusions and the common quadratic switching theorem are inherited by SHA.
No mathematical module, solver, factorizer, root search or assignment search is
imported. New weighted type-pair evaluations have exactly the declared 15 pairs.
"""

import resource

resource.setrlimit(resource.RLIMIT_CPU, (2, 2))

import signal
import time


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired("whole-process working CPU deadline")


signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 1.5 - time.process_time()))

import hashlib
import json
from fractions import Fraction as F
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = WORK / "spectral_quadratic_field_source263.json"
ORDINARY = "spectral_deletion_resume_record/09461edfc7966761280bf1db0b498b1874c001f6e2cbe20a2daea6fd36e390a0.json"
META = "spectral_resultant_squareclass_profile.json"
PREFIX = "spectral_quadratic_field_tail_"
I = [0, 1, 32, 57, 75, 83, 148, 229, 363, 605, 696, 755, 926, 1099]
FREE = [3, 5, 6, 8, 9, 10, 11, 12]
DEPENDENT = [0, 1, 2, 4, 7, 13]
FIXED = {
    PREFIX + "profile.py": "092da97f455591b1c6b8e9e46388ec52ab2f3b2994226e3e4365c5bf5c8fb088",
    PREFIX + "profile.json": "c5a196d02319da6c2e9576309e21a54192300c41c36d7789b76a8c94330fa949",
    PREFIX + "frame.py": "f2fc1c08af7d685e20193a128fb95d65ca8e6722bf3ac94a363526529edd25d7",
    PREFIX + "frame.json": "dff060bbba4c485afddcce068c680e92086a032353f71dccf5d8383fb845f564",
    PREFIX + "audit.py": "aa76d4bcc4475231250e4bd8049cb47e7f67231fff14d774e85629cbe3ef7b6d",
    PREFIX + "audit.json": "359f53a87e060a49d745f321d8b7edda756d6928b0640b0c52e5aee3ce2ca229",
    ORDINARY: "a0566e311e7fa7731af3abc13b1d6e2295503449e35ac7da089ead5cb799194d",
    "spectral_rank_one_odd.json": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
    "spectral_quadratic_field_source263_theory_audit.md": "70ceea927946e732b25327a75fbf9d81e683934402b1f00873f6bc0fd1483e27",
}
HASH = {}
RESULT = {
    "scope": "B27 source263: complete inherited six-branch 319-leaf binding; new fixed arithmetic on all fourteen retained columns and exactly fifteen weighted type pairs",
    "complete": False,
    "assessment_complete": False,
    "source263_excluded": False,
    "complete_frozen_incoming_scope_verified": False,
    "independent_audit_complete": False,
    "source_id": 263,
    "failure": None,
    "budget_whole_process_cpu_seconds": 2,
    "working_cpu_deadline_seconds_including_import": 1.5,
    "new_square_decisions_run": False,
    "integer_or_polynomial_factorization_run": False,
    "linear_programs_run": False,
    "graph_or_sign_or_count_enumeration_run": False,
    "old_mathematical_certificate_replayed": False,
    "mathematical_module_imported": False,
    "other_parent_mathematics_run": False,
    "certificate": None,
}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def deadline():
    if time.process_time() >= 1.5:
        raise BudgetExpired("whole-process working CPU deadline")


def fail_closed(message):
    for flag in ["complete", "assessment_complete", "source263_excluded", "complete_frozen_incoming_scope_verified"]:
        RESULT[flag] = False
    RESULT["certificate"] = None
    RESULT["failure"] = message


def path_for(name):
    path = (WORK / name).resolve()
    require(path.is_relative_to(WORK), "input path escaped work")
    return path


def bind(name, expected):
    if name not in HASH:
        digest = hashlib.sha256()
        with path_for(name).open("rb") as stream:
            for block in iter(lambda: stream.read(1048576), b""):
                digest.update(block)
                deadline()
        HASH[name] = digest.hexdigest()
    require(HASH[name] == expected, "SHA-256 mismatch: " + name)


def read_json(name):
    require(name in HASH, "unbound JSON input")
    raw = path_for(name).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == HASH[name], "JSON changed after hash binding")
    return json.loads(raw)


def selected(rows):
    matches = [row for row in rows if row["source_id"] == 263]
    require(len(matches) == 1, "source263 identity not unique")
    return matches[0]


def qvec(value):
    return [F(x) for x in value]


def numbers(value):
    """Every numeric value in arithmetic is a canonical rational string."""
    if isinstance(value, (int, F)) and not isinstance(value, bool):
        return str(F(value))
    if isinstance(value, (list, tuple)):
        return [numbers(x) for x in value]
    if isinstance(value, dict):
        return {str(k): numbers(v) for k, v in value.items()}
    return value


def trim(poly):
    while len(poly) > 1 and poly[-1] == 0:
        poly.pop()
    return poly


def add(left, right):
    answer = [F(0)] * max(len(left), len(right))
    for j, value in enumerate(left):
        answer[j] += value
    for j, value in enumerate(right):
        answer[j] += value
    return trim(answer)


def scale(poly, value):
    return [value * c for c in poly]


def mul(left, right):
    answer = [F(0)] * (len(left) + len(right) - 1)
    for j, value in enumerate(left):
        for k, other in enumerate(right):
            answer[j + k] += value * other
    return trim(answer)


def deriv(poly):
    return [j * poly[j] for j in range(1, len(poly))]


def exact_div(poly, divisor):
    remainder = list(poly)
    quotient = [F(0)] * (len(poly) - len(divisor) + 1)
    for degree in range(len(quotient) - 1, -1, -1):
        coefficient = remainder[degree + len(divisor) - 1] / divisor[-1]
        quotient[degree] = coefficient
        for j, value in enumerate(divisor):
            remainder[degree + j] -= coefficient * value
    require(not any(remainder), "polynomial division not exact")
    return trim(quotient)


def compose(poly, constant, linear):
    answer = [F(0)]
    for value in reversed(poly):
        answer = add(mul(answer, [constant, linear]), [value])
    return answer


def evaluate(poly, point):
    answer = F(0)
    for value in reversed(poly):
        answer = answer * point + value
    return answer


def field(poly):
    remainder = qvec(poly) + [F(0)] * max(0, 2 - len(poly))
    for j in range(len(remainder) - 1, 1, -1):
        remainder[j - 1] += 25 * remainder[j]
        remainder[j - 2] -= 146 * remainder[j]
    return remainder[:2]


def fm(left, right):
    return field(mul(left, right))


def norm(value):
    a, b = value
    return a * a + 25 * a * b + 146 * b * b


def inverse(value):
    a, b = value
    denominator = norm(value)
    require(denominator != 0, "zero field denominator")
    return [(a + 25 * b) / denominator, -b / denominator]


def trace(value):
    return 2 * value[0] + 25 * value[1]


def affine_sum(coefficients, affine):
    return [sum(F(coefficients[j]) * affine[j][k] for j in range(14)) for k in range(9)]


def substitute(linear, coordinate, replacement):
    """Substitute one free coordinate in a length-nine affine expression."""
    value = linear[coordinate + 1]
    answer = [linear[j] + value * replacement[j] for j in range(9)]
    answer[coordinate + 1] -= value
    return answer


def binding():
    for name, digest in FIXED.items():
        bind(name, digest)
    audit = read_json(PREFIX + "audit.json")
    frame = read_json(PREFIX + "frame.json")
    require(all(audit[k] is True for k in (
        "audit_complete", "profile_audit_complete", "frame_audit_complete",
        "complete_frozen_incoming_scope_verified", "all_selected_parents_audited")), "incoming audit incomplete")
    require(audit["failure"] is None and audit["pending_source_id"] == [], "incoming audit failure")
    require(audit["auditor_sha256"] == FIXED[PREFIX + "audit.py"], "incoming auditor identity")
    require(audit["source_sha256"] == FIXED[PREFIX + "frame.json"], "incoming frame audit identity")
    require(audit["profile_sha256"] == FIXED[PREFIX + "profile.json"], "incoming profile audit identity")
    require(frame["complete"] and frame["assessment_complete"] and frame["failure"] is None, "frame incomplete")
    require(frame["producer_sha256"] == FIXED[PREFIX + "frame.py"], "frame producer identity")
    require(frame["input_sha256"] == audit["verified_frame_input_sha256"], "full frame input map mismatch")
    for key in ("artifact_sha256", "verified_profile_input_sha256", "verified_frame_input_sha256",
                "frozen_b23_artifact_sha256", "frozen_b24_artifact_sha256"):
        for name, digest in audit[key].items():
            bind(name, digest)
    require(all(frame["input_sha256"].get(k) == v for k, v in audit["verified_profile_input_sha256"].items()),
            "profile input map not fully inherited")
    parent, checked = selected(frame["candidate"]), selected(audit["candidate"])
    require(parent["complete"] and not parent["excluded"] and not checked["excluded"], "source status mismatch")
    require(checked["profile_audit"] == checked["frame_audit"] == "pass", "source audit status")
    require(checked["inherited_branch_count"] == len(parent["branch"]) == 6, "branch scope")
    require(checked["joint_leaf_count_before_lp"] == checked["verified_joint_leaf_count"] == 319, "leaf scope")
    require(checked["inherited_support_rejected_branch"] == [] and checked["support_rejected_branch_count"] == 0,
            "unexpected inherited support rejection")
    require(parent["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == I,
            "complete retained type order")
    scope, branches, live = [], [], []
    for branch_number, branch in enumerate(parent["branch"]):
        identity = branch["inherited_projection_identity"]
        require(identity == {
            "inherited_branch_index": branch_number, "support_case_index": branch_number + 1,
            "family": "rank_one", "source_file": "spectral_rank_one_odd.json",
            "source_sha256": FIXED["spectral_rank_one_odd.json"],
            "projection_joint_class_index": [0, 4, 5, 7, 11, 13][branch_number]}, "branch identity")
        branch_record = {k: branch[k] for k in (
            "inherited_projection_identity", "before_field_allowed_deletion_index",
            "omitted_all_zero_joint_class", "excluded")}
        branch_record["verified_joint_leaf_count"] = len(branch["leaf"])
        require(branch_record == checked["verified_inherited_branch"][branch_number], "audited branch binding")
        require(len(branch["leaf"]) == [95, 65, 54, 41, 39, 25][branch_number], "branch leaf count")
        branches.append(branch_record)
        for leaf_number, leaf in enumerate(branch["leaf"]):
            require(leaf["joint_leaf_index"] == leaf_number, "leaf ordering")
            status = leaf["configuration"]["status"]
            require(status in ("infeasible", "rationally feasible"), "unknown inherited status")
            scope.append({"inherited_projection_identity": identity,
                          "joint_leaf_index": leaf_number,
                          "field_class_index_by_factor": leaf["field_class_index_by_factor"],
                          "allowed_deletion_index": leaf["allowed_deletion_index"],
                          "configuration_status": status})
            if status == "rationally feasible":
                live.append((branch_number, leaf_number, leaf))
    require(len(scope) == 319 and scope == checked["verified_leaf_identity"], "all319 identity/status comparison")
    require(len(live) == 1 and live[0][:2] == (4, 0), "unique retained leaf")
    leaf = live[0][2]
    require(leaf["field_class_index_by_factor"] == [0] and leaf["allowed_deletion_index"] == I,
            "retained full leaf identity")
    require(parent["ordinary_record_file"] == ORDINARY and parent["ordinary_record_sha256"] == FIXED[ORDINARY],
            "ordinary identity")
    ordinary, metadata = read_json(ORDINARY), selected(read_json(META)["candidate"])
    require(ordinary["complete"] and ordinary["deck_size"] == len(ordinary["deck"]) == 1106, "ordinary completeness")
    require(ordinary["origin"]["source_id_at_enumeration"] == [263], "ordinary origin")
    require(metadata["ordinary_record_file"] == ORDINARY and metadata["ordinary_record_sha256"] == FIXED[ORDINARY],
            "metadata ordinary identity")
    saved = {"input_sha256": dict(HASH), "incoming_branch": branches, "incoming_leaf": scope,
             "retained_leaf_identity": scope[95 + 65 + 54 + 41],
             "old_leaf_exclusions_inherited_without_replay": True,
             "common_quadratic_switching_theorem_inherited": True}
    return parent, leaf, ordinary, metadata, saved


def polynomial_interface(parent, ordinary, metadata):
    factors = [([5, 1], 41)] + [(qvec(f["polynomial_descending"][::-1]), f["multiplicity"])
                               for f in metadata["factor"]]
    require([(list(p), n) for p, n in factors] ==
            [([5, 1], 41), ([-15, 1], 1), ([-7, 1], 1), ([-13, 1], 2), ([-11, 1], 12), ([146, -25, 1], 1)],
            "full source factor/multiplicity identity")
    minimal, characteristic = [F(1)], [F(1)]
    for factor, multiplicity in factors:
        minimal = mul(minimal, factor)
        for _ in range(multiplicity):
            characteristic = mul(characteristic, factor)
    require(len(characteristic) == 60 and len(minimal) == 8, "source polynomial degree")
    require(minimal[::-1] == metadata["minimal_polynomial_descending"] == parent["minimal_polynomial_descending"],
            "full minimal polynomial")
    weighted_target = [F(0)]
    for factor, multiplicity in factors:
        weighted_target = add(weighted_target, scale(mul(exact_div(minimal, qvec(factor)), deriv(factor)), multiplicity))
    require(mul(weighted_target, exact_div(characteristic, minimal)) == deriv(characteristic),
            "multiplicity weighted chi derivative identity")
    ordinary_target = scale(compose(weighted_target, F(11), F(2)), F(1, 64))[::-1]
    require(ordinary_target == qvec(ordinary["target"]) == qvec(parent["rebuilt_full_ordinary_target_descending"]),
            "ordinary target reconstruction")
    require(scale(compose(qvec(ordinary["squarefree"])[::-1], F(-11, 2), F(1, 2)), F(128)) == minimal,
            "ordinary squarefree minimal transform")
    transformed = {str(i): scale(compose(qvec(ordinary["deck"][i])[::-1], F(-11, 2), F(1, 2)), F(64)) for i in I}
    target_h = scale(compose(ordinary_target[::-1], F(-11, 2), F(1, 2)), F(64))
    require(target_h == weighted_target, "target h64 transform")
    derivative = deriv(minimal)
    require(field(target_h) == field(derivative) == [3605, 425], "quadratic target derivative identity")
    return minimal, derivative, ordinary_target, transformed, {
        "factor_ascending_and_multiplicity": factors,
        "characteristic_ascending": characteristic,
        "minimal_ascending": minimal,
        "multiplicity_weighted_target_h_ascending": weighted_target,
        "ordinary_target_descending": ordinary_target,
        "h_ascending_by_type": transformed,
        "minimal_derivative_mod_q": field(derivative),
        "target_h_mod_q": field(target_h),
    }


def count_and_field(leaf, ordinary, ordinary_target, transformed):
    require(len(leaf["factor_frame"]) == 1, "quadratic frame count")
    saved = leaf["factor_frame"][0]
    require((saved["factor_position"], saved["factor_index_in_metadata"], saved["field_class_index"],
             saved["representative_deletion_index"]) == (0, 4, 0, 0), "saved root identity")
    require(saved["factor_polynomial_descending"] == [1, -25, 146] and saved["positive_row_scale"] == 5,
            "saved norm scale")
    require(set(saved["beta_ascending"]) == {str(i) for i in I}, "all14 saved beta domain")
    beta = {str(i): qvec(saved["beta_ascending"][str(i)]) for i in I}
    h_reference = field(transformed["0"])
    rows_beta = [[1, 0], [0, 1], [1, -2], [1, 2], [2, -1], [0, 3], [0, 1],
                 [1, -4], [2, -1], [1, -4], [2, 1], [2, -3], [1, -2], [4, -3]]
    root_identity, norms = {}, []
    for i, (x, y) in zip(I, rows_beta):
        value = beta[str(i)]
        require(value == [F(x) + F(13 * y, 5), F(-y, 5)], "eta basis conversion")
        square = fm(value, value)
        rebuilt = fm(h_reference, square)
        require(rebuilt == field(transformed[str(i)]), "raw saved beta square identity")
        norms.append(norm(value))
        root_identity[str(i)] = {"beta_ascending": value, "beta_squared_mod_q": square,
                                 "h_mod_q": rebuilt, "norm": norms[-1]}
    require(norms == qvec(saved["norm_by_allowed_index"]), "all14 beta norms")
    scaled_norms = scale(norms, F(5))
    require(scaled_norms == saved["scaled_norm_by_allowed_index"] and saved["target"] == 0, "scaled norm row")
    columns = [qvec(ordinary["deck"][i]) + [v] for i, v in zip(I, scaled_norms)]
    target = ordinary_target + [F(0)]
    require(columns == leaf["full_column_by_allowed_index"] and target == qvec(leaf["full_target"]), "full original8x14 rows")
    rows = [list(row) for row in zip(*columns)]
    require(rows[1] == [0] * 14 and rows[2] == scale(rows[0], -10), "two redundant rows")
    require(target[1] == 0 and target[2] == -10 * target[0], "redundant targets")
    active_rows = [0, 3, 4, 5, 6, 7]
    system = [[rows[r][j] for j in DEPENDENT] + [target[r]] + [-rows[r][j] for j in FREE] for r in active_rows]
    for pivot in range(6):
        selected_row = next((r for r in range(pivot, 6) if system[r][pivot] != 0), None)
        require(selected_row is not None, "fixed six-column count minor singular")
        system[pivot], system[selected_row] = system[selected_row], system[pivot]
        divisor = system[pivot][pivot]
        system[pivot] = [v / divisor for v in system[pivot]]
        for r in range(6):
            if r != pivot:
                multiple = system[r][pivot]
                system[r] = [a - multiple * b for a, b in zip(system[r], system[pivot])]
    affine = [[F(0)] * 9 for _ in I]
    for k, j in enumerate(FREE):
        affine[j][k + 1] = F(1)
    for r, j in enumerate(DEPENDENT):
        affine[j] = system[r][6:]
    expected = {
        0: [-10, 9, 6, 5, 5, 5, 21, 0, 15], 1: [1, 3, 2, -1, 0, 0, 6, -3, 0],
        2: [40, -1, -1, -1, -1, -1, -4, 0, -4], 4: [29, -14, -9, -5, -6, -5, -29, 3, -15],
        7: [2, -1, -1, 0, 0, -1, -1, 0, 0], 13: [-3, 3, 2, 1, 1, 1, 6, -1, 3],
    }
    require(all(affine[j] == expected[j] for j in DEPENDENT), "complete affine count formula")
    residual = [affine_sum(row, affine) for row in rows]
    require(residual == [[value] + [0] * 8 for value in target], "all8 count-affine substitution")
    multipliers = [scale(qvec([-136, 0, 0, 6, 8, -3, "25/4", -1]), F(1, 82)),
                   qvec([48, 0, 0, -4, -2, -1, "-1/2", 0])]
    row_certificate = []
    for multiplier, expected_row, expected_target in zip(multipliers,
            [[0, 0, 0, 1, 0, 1, 0, 1, 0, 1, 1, 0, 0, 0],
             [0, 0, 1, 1, 0, 1, 1, 0, 1, 1, 4, 0, 4, 0]], [2, 40]):
        evaluated = [sum(a * b for a, b in zip(multiplier, column)) for column in columns]
        rhs = sum(a * b for a, b in zip(multiplier, target))
        require(evaluated == expected_row and rhs == expected_target, "direct count row certificate")
        row_certificate.append({"multiplier": multiplier, "evaluated_row": evaluated, "target": rhs})
    minor = [[rows[r][j] for j in [0, 1, 4, 13]] for r in [0, 3, 5, 6]]
    require(minor == [[1, 1, 1, 1], [0, 1, 2, 9], [0, 2, -2, -12], [-12, -8, -8, 0]], "direct4x4 minor")
    minor3 = [[minor[r][j] - minor[r][0] * minor[0][j] for j in [1, 2, 3]] for r in [1, 2, 3]]
    u, v, w = minor3
    determinant = u[0] * (v[1] * w[2] - v[2] * w[1]) - u[1] * (v[0] * w[2] - v[2] * w[0]) + u[2] * (v[0] * w[1] - v[1] * w[0])
    require(determinant == 24, "direct rank minor determinant")
    return beta, rows_beta, affine, {
        "rows": rows, "target": target, "free_type_order": [I[j] for j in FREE],
        "dependent_type_order": [I[j] for j in DEPENDENT], "rank": 6, "affine_dimension": 8,
        "affine_constant_then_free_coefficient_by_type": {str(i): affine[j] for j, i in enumerate(I)},
        "full_row_substitution": residual, "direct_row_certificate": row_certificate,
        "direct_minor": minor, "direct_minor_determinant": determinant,
    }, {"reference_type": 0, "reference_h_mod_q": h_reference,
        "basis_eta_ascending": [F(13, 5), F(-1, 5)], "coefficient_row_by_type": dict(zip(map(str, I), rows_beta)),
        "raw_saved_root_identity_by_type": root_identity, "norm_row_scale": 5, "scaled_norm_row": scaled_norms}


def projector_interface(derivative, transformed, beta, coefficient_rows):
    alpha = [0, 2, 1, 1, 2, 1, 3, 2, 3, 3, 2, 4, 4, 4]
    derivatives = {str(lam): evaluate(derivative, F(lam)) for lam in [7, 11, 13, 15]}
    require(list(derivatives.values()) == [-46080, -4096, 4320, -5120], "full minimal derivative values")
    normalized, weighted, residual = {}, {}, {}
    for i, amplitude in zip(I, alpha):
        diagonal = [evaluate(transformed[str(i)], F(lam)) / derivatives[str(lam)] for lam in [7, 11, 13, 15]]
        require(all(v >= 0 for v in diagonal) and diagonal[0] == F(amplitude * amplitude, 120), "normalized rational projector diagonals")
        normalized[str(i)] = diagonal
        weighted[str(i)] = [v * weight for v, weight in zip(diagonal, [12, 16, 18, 20])]
        residual[str(i)] = F(5) - sum(weighted[str(i)])
    expected_weighted = [
        [0, 3, "8/5", 0], ["2/5", 2, "12/5", 0], ["1/10", 4, 0, "1/2"],
        ["1/10", 0, "12/5", "1/2"], ["2/5", 2, "8/5", 0], ["1/10", 1, "8/5", "1/2"],
        ["9/10", 1, "12/5", "1/2"], ["2/5", 1, "8/5", 0], ["9/10", 1, "8/5", "1/2"],
        ["9/10", 0, "8/5", "1/2"], ["2/5", 0, 0, 2], ["8/5", 0, "12/5", 0],
        ["8/5", 1, 0, 2], ["8/5", 0, 0, 0]]
    require(list(weighted.values()) == [qvec(v) for v in expected_weighted], "full rational projector table")
    rho = fm(fm([F(5), F(1)], field(transformed["0"])), inverse(field(derivative)))
    eta = [F(13, 5), F(-1, 5)]
    moments = [trace(rho), trace(fm(rho, eta)), trace(fm(rho, fm(eta, eta)))]
    matrix = [[moments[0], moments[1]], [moments[1], moments[2]]]
    require(matrix == [[F(2, 5), F(1, 5)], [F(1, 5), F(1, 5)]], "weighted quadratic basis matrix")
    determinant = matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]
    require(matrix[0][0] > 0 and determinant == F(1, 25), "positive definite quadratic basis")
    pair_domain = [(1099, i) for i in I] + [(32, 32)]
    pair_rows = []
    coefficients = dict(zip(I, coefficient_rows))
    for left, right in pair_domain:
        raw = trace(fm(rho, fm(beta[str(left)], beta[str(right)])))
        lrow, rrow = coefficients[left], coefficients[right]
        rebuilt = sum(lrow[a] * matrix[a][b] * rrow[b] for a in range(2) for b in range(2))
        require(raw == rebuilt, "declared weighted type-pair kernel")
        pair_rows.append({"left_type": left, "right_type": right, "weighted_quadratic_entry": raw})
    require(len(pair_rows) == 15 and pair_rows[-1]["weighted_quadratic_entry"] == residual["32"] == F(2, 5), "type32 constant block")
    require(pair_rows[-2]["weighted_quadratic_entry"] == residual["1099"] == F(17, 5), "type1099 quadratic diagonal")
    orthogonal_rows = [[amplitude * row[k] for amplitude, row in zip(alpha, coefficient_rows)] for k in range(2)]
    require(orthogonal_rows == [[0, 0, 1, 1, 4, 0, 0, 2, 6, 3, 4, 8, 4, 16],
                                [0, 2, -2, 2, -2, 3, 3, -8, -3, -12, 2, -12, -8, -12]], "full14 orthogonality rows")
    return alpha, orthogonal_rows, pair_rows, {
        "rational_eigenvalue_order": [7, 11, 13, 15], "rational_rank": [1, 12, 2, 1],
        "minimal_derivative_at_rational_eigenvalue": derivatives,
        "normalized_diagonal_by_type": normalized, "weighted_diagonal_by_type": weighted,
        "quadratic_diagonal_from_residual_by_type": residual,
        "simple7_amplitude_by_type": dict(zip(map(str, I), alpha)), "simple7_square_denominator": 120,
        "weighted_quadratic_rho_ascending": rho, "weighted_quadratic_basis": matrix,
        "weighted_quadratic_basis_determinant": determinant,
        "new_weighted_pair_domain": pair_domain, "new_weighted_pair_certificate": pair_rows,
        "full_orthogonality_rows": orthogonal_rows,
    }


def close_leaf(affine, alpha, orthogonal_rows, pair_rows):
    cross = []
    forced = [None, 1, 1, -1, -1, 1, -1, 1, None, -1, None, None, -1, None]
    for j, item in enumerate(pair_rows[:14]):
        base = item["weighted_quadratic_entry"]
        amplitude = F(2 * alpha[j], 5)
        values = [base + amplitude, base - amplitude]
        allowed = [sign for sign, value in zip([1, -1], values) if value in [-1, 1]]
        expected = [1, -1] if j == 0 else ([] if j in [8, 10, 11, 13] else [forced[j]])
        require(allowed == expected, "type1099 fixed scalar sign options")
        cross.append({"type": I[j], "quadratic_entry": base, "simple7_amplitude": amplitude,
                      "same_opposite_values": values, "allowed_sign_ratio": allowed})
    require(cross[-1]["same_opposite_values"] == [5, F(9, 5)], "no second type1099")
    # n=1 gives absent i,k,l and forces every other nonzero7 coordinate sign.
    signed_row = [orthogonal_rows[0][j] * (forced[j] or 0) for j in range(14)]
    signed_row[13] = 16
    require(signed_row == [0, 0, 1, -1, -4, 0, 0, 2, 0, -3, 0, 0, -4, 16], "forced full count orthogonality row")
    non_n = signed_row[:]
    non_n[13] = 0
    orthogonal_n1 = affine_sum(non_n, affine)
    orthogonal_n1[0] += 16
    n1_equation = affine[13][:]
    n1_equation[0] -= 1
    for coordinate in [3, 5, 6]:
        orthogonal_n1[coordinate + 1] = F(0)
        n1_equation[coordinate + 1] = F(0)
    require(orthogonal_n1 == [-56, 52, 33, 19, 0, 14, 0, 0, 52], "n1 orthogonal substitution")
    require(n1_equation == [-4, 3, 2, 1, 0, 1, 0, 0, 3], "n1 affine count equation")
    difference = [a - 14 * b for a, b in zip(orthogonal_n1, n1_equation)]
    require(difference == [0, 10, 5, 5, 0, 0, 0, 0, 10], "nonnegative n1 contradiction certificate")
    forced_zero = [j for j in range(8) if difference[j + 1] > 0]
    require(forced_zero == [0, 1, 2, 7], "n1 forced-zero free counts")
    after_zero_n = n1_equation[:]
    after_zero_h = affine[7][:]
    for coordinate in forced_zero + [3, 5, 6]:
        after_zero_n[coordinate + 1] = F(0)
        after_zero_h[coordinate + 1] = F(0)
    require(after_zero_n == [-4, 0, 0, 0, 0, 1, 0, 0, 0], "n1 j=4 equation")
    j_count = -after_zero_n[0] / after_zero_n[5]
    h_count = after_zero_h[0] + after_zero_h[5] * j_count
    require(j_count == 4 and h_count == -2, "n1 negative h contradiction")
    l_when_n0 = affine[13][:]
    require(l_when_n0[7] == -1, "n0 elimination of l")
    l_when_n0[7] = F(0)
    b_when_n0 = substitute(affine[1], 6, l_when_n0)
    require(b_when_n0 == [10, -6, -4, -4, -3, -3, -12, 0, -9], "n0 complete b inequality")
    penalties = [-c for c in b_when_n0[1:]]
    require(all(c >= 0 for c in penalties) and penalties[5] > 10 and 2 * penalties[7] > 10,
            "n0 k0 and m at most1")
    rank_parts = [1, 1, 12, 1]
    rank = sum(rank_parts)
    trace_diagonal = 5
    trace_square_linear = trace_diagonal * trace_diagonal - 1
    capacity = F(rank * trace_square_linear, trace_diagonal * trace_diagonal - rank)
    require(rank == 15 and trace_square_linear == 24 and capacity == 36, "type32 rank/trace capacity")
    active_coordinates = [0, 1, 2, 3, 4]
    require(all(penalties[j] >= 3 for j in active_coordinates), "m0 sum bound")
    free_sum_upper = 10 // 3
    require(affine[2] == [40, -1, -1, -1, -1, -1, -4, 0, -4], "full c count used")
    c_lower = affine[2][0] - free_sum_upper
    require(c_lower == 37 and c_lower > capacity, "m0 capacity contradiction")
    remaining_budget = 10 - penalties[7]
    require(remaining_budget == 1 and all(penalties[j] > remaining_budget for j in active_coordinates),
            "m1 forces every other free count except l zero")
    final_free = [F(0)] * 8
    final_free[7] = F(1)
    final_free[6] = l_when_n0[0] + sum(l_when_n0[j + 1] * final_free[j] for j in range(8))
    final_counts = [row[0] + sum(row[j + 1] * final_free[j] for j in range(8)) for row in affine]
    require(final_counts == [5, 1, 36, 0, 14, 0, 0, 2, 0, 0, 0, 0, 1, 0], "unique complete final count vector")
    reduced = [[coefficient if final_counts[j] else F(0) for j, coefficient in enumerate(row)] for row in orthogonal_rows]
    parity_row = [(2 * a + b) / F(2) for a, b in zip(*reduced)]
    require(parity_row == [0, 1, 0, 0, 3, 0, 0, -2, 0, 0, 0, 0, 0, 0], "terminal parity row")
    parity_value = sum(a * b for a, b in zip(parity_row, final_counts))
    require(parity_value.denominator == 1 and parity_value % 2 == 1, "odd required-zero parity contradiction")
    return {
        "type1099_cross_option": cross,
        "type1099_absence": {
            "maximum_count_from_self_pair": 1, "n1_forced_absent_type": [363, 696, 755],
            "n1_forced_orthogonality_count_row": signed_row,
            "n1_orthogonality_constant_then_free_coefficient": orthogonal_n1,
            "n1_count_constant_then_free_coefficient": n1_equation,
            "nonnegative_difference": difference, "forced_zero_type": [57, 83, 148, 926],
            "forced_j_count": j_count, "contradictory_h_count": h_count, "conclusion_n": 0,
        },
        "type32_capacity": {"rank_part": rank_parts, "rank_upper": rank, "trace_coefficient": 5,
                            "trace_square_quadratic_linear_coefficient": [1, trace_square_linear], "capacity": capacity},
        "final_count_reduction": {
            "l_when_n0": l_when_n0, "b_when_n0": b_when_n0, "penalty_by_free_coordinate": penalties,
            "forced_k": 0, "m_upper": 1, "m0_free_sum_upper": free_sum_upper,
            "m0_c_lower": c_lower, "m1_remaining_budget": remaining_budget,
            "unique_final_count": final_counts, "reduced_orthogonality_rows": reduced,
            "terminal_parity_row": parity_row, "terminal_count_dot_product": parity_value,
            "terminal_residue_mod2": parity_value % 2,
        },
    }


def run():
    parent, leaf, ordinary, metadata, bound = binding()
    minimal, derivative, target, transformed, polynomial = polynomial_interface(parent, ordinary, metadata)
    beta, coefficients, affine, count, quadratic = count_and_field(leaf, ordinary, target, transformed)
    alpha, orthogonal_rows, pairs, projector = projector_interface(derivative, transformed, beta, coefficients)
    closure = close_leaf(affine, alpha, orthogonal_rows, pairs)
    deadline()
    RESULT["certificate"] = {"type_order": I, "binding": bound,
                             "arithmetic": numbers({"polynomial": polynomial, "count": count,
                                                    "quadratic": quadratic, "projector": projector, "closure": closure})}
    for flag in ["complete", "assessment_complete", "source263_excluded", "complete_frozen_incoming_scope_verified"]:
        RESULT[flag] = True


if __name__ == "__main__":
    try:
        require(not OUTPUT.exists(), "exclusive output already exists")
        run()
        deadline()
    except BaseException as error:
        fail_closed(type(error).__name__ + ": " + str(error))
    finally:
        # The hard CPU limit remains active while the failure/success record is serialized and written.
        signal.setitimer(signal.ITIMER_PROF, 0)
    RESULT["input_sha256"] = HASH
    RESULT["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    RESULT["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
    if RESULT["elapsed_cpu_seconds_including_import_before_output"] >= 1.5:
        fail_closed("BudgetExpired: working CPU deadline before output")
    payload = json.dumps(RESULT, indent=2) + "\n"
    if time.process_time() >= 1.5:
        fail_closed("BudgetExpired: working CPU deadline during serialization")
        payload = json.dumps(RESULT, indent=2) + "\n"
    with OUTPUT.open("x", encoding="utf-8") as stream:
        stream.write(payload)
        stream.flush()
        after_output_cpu = time.process_time()
        if after_output_cpu >= 1.5 and RESULT["complete"]:
            # This handle owns the just-created file; no pre-existing artifact can be overwritten.
            fail_closed("BudgetExpired: working CPU deadline during output")
            stream.seek(0)
            stream.write(json.dumps(RESULT, indent=2) + "\n")
            stream.truncate()
            stream.flush()
    print(json.dumps({"complete": RESULT["complete"], "source_id": 263, "failure": RESULT["failure"],
                      "elapsed_cpu_seconds_including_import_after_output": after_output_cpu}))
    raise SystemExit(0 if RESULT["complete"] else 1)
