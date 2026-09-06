"""One bounded exact source-80 certificate; only the five approved type pairs."""

import time
import signal
import resource


class Deadline(BaseException):
    pass


def stop_work(signum, frame):
    raise Deadline()


resource.setrlimit(resource.RLIMIT_CPU, (2, 2))
signal.signal(signal.SIGPROF, stop_work)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 1.5 - time.process_time()))

from fractions import Fraction as F
from pathlib import Path
import hashlib
import json
import os


ROOT = Path(__file__).resolve().parent
PREFIX = "spectral_quadratic_field_pair_support_80_preflight"
FRAME = "spectral_quadratic_field_tail_frame.json"
PROFILE = "spectral_quadratic_field_tail_profile.json"
AUDIT = "spectral_quadratic_field_tail_audit.json"
FACTORS = "spectral_resultant_squareclass_profile.json"
RANK_ONE = "spectral_rank_one_odd.json"
ORDINARY = "spectral_deletion_resume_record/b14ffe92efaa6c27ff7df2c67fc38c10c0d545c6781100a665345ffa87e86d95.json"
EXPECTED = {
    FRAME: "dff060bbba4c485afddcce068c680e92086a032353f71dccf5d8383fb845f564",
    PROFILE: "c5a196d02319da6c2e9576309e21a54192300c41c36d7789b76a8c94330fa949",
    AUDIT: "359f53a87e060a49d745f321d8b7edda756d6928b0640b0c52e5aee3ce2ca229",
    FACTORS: "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    RANK_ONE: "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
    ORDINARY: "51669dacf88166b31a99332361569e3bc556fff327ceeb017b78044daa2e2ae4",
}


def clean(poly):
    poly = list(poly)
    while poly and not poly[-1]:
        poly.pop()
    return poly


def add(a, b):
    result = [F(0)] * max(len(a), len(b))
    for i, value in enumerate(a):
        result[i] += value
    for i, value in enumerate(b):
        result[i] += value
    return clean(result)


def scale(poly, value):
    return clean([value * a for a in poly])


def multiply(a, b):
    if not a or not b:
        return []
    result = [F(0)] * (len(a) + len(b) - 1)
    for i, left in enumerate(a):
        for j, right in enumerate(b):
            result[i + j] += left * right
    return clean(result)


def power(poly, exponent):
    result = [F(1)]
    for unused in range(exponent):
        result = multiply(result, poly)
    return result


def divide(a, b):
    rest = clean(list(map(F, a)))
    quotient = [F(0)] * max(0, len(rest) - len(b) + 1)
    while rest and len(rest) >= len(b):
        offset = len(rest) - len(b)
        value = rest[-1] / b[-1]
        quotient[offset] += value
        for i, coefficient in enumerate(b):
            rest[offset + i] -= value * coefficient
        rest = clean(rest)
    return clean(quotient), rest


def exact_quotient(a, b):
    quotient, rest = divide(a, b)
    assert not rest
    return quotient


def derivative(poly):
    return [i * poly[i] for i in range(1, len(poly))]


def substitute(poly, a, b):
    result = []
    for value in reversed(poly):
        result = add(multiply(result, [a, b]), [value])
    return result


def evaluate(poly, value):
    total = F(0)
    for coefficient in reversed(poly):
        total = total * value + coefficient
    return total


def dot(a, b):
    assert len(a) == len(b)
    return sum((x * y for x, y in zip(a, b)), F(0))


def strings(matrix):
    return [[str(value) for value in row] for row in matrix]


def reduce_rows(matrix, width):
    work = [list(map(F, row)) for row in matrix]
    transform = [[F(i == j) for j in range(len(work))] for i in range(len(work))]
    pivots = []
    row = 0
    for col in range(width):
        pivot = next((i for i in range(row, len(work)) if work[i][col]), None)
        if pivot is None:
            continue
        work[row], work[pivot] = work[pivot], work[row]
        transform[row], transform[pivot] = transform[pivot], transform[row]
        factor = work[row][col]
        work[row] = [value / factor for value in work[row]]
        transform[row] = [value / factor for value in transform[row]]
        for i in range(len(work)):
            if i != row and work[i][col]:
                factor = work[i][col]
                work[i] = [x - factor * y for x, y in zip(work[i], work[row])]
                transform[i] = [x - factor * y for x, y in zip(transform[i], transform[row])]
        pivots.append(col)
        row += 1
        if row == len(work):
            break
    return work, pivots, transform


if (ROOT / (PREFIX + ".json")).exists():
    raise SystemExit("Existing output is frozen; no overwrite or rerun authorized")


result = {
    "source_id": 80,
    "assessment_complete": False,
    "producer_certificate_complete": False,
    "independent_audit_complete": False,
    "source_exclusion_pending_independent_audit": True,
    "working_CPU_limit_seconds_including_import": 1.5,
    "total_CPU_limit_seconds_including_output": 2,
    "mathematical_process_execution_count": 1,
    "approved_type_pair": [[117, 117], [190, 190], [379, 379], [117, 190], [190, 379]],
    "full_type_pair_scan_run": False,
    "linear_programs_run": False,
    "count_vectors_or_global_sign_assignments_enumerated": False,
    "previous_infeasibility_certificates_rerun": False,
    "new_square_classification_or_factorization_run": False,
    "verified_input_sha256": {},
}

try:
    loaded = {}
    for name, expected in EXPECTED.items():
        raw = (ROOT / name).read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        assert digest == expected, (name, digest, expected)
        result["verified_input_sha256"][name] = digest
        if name == PROFILE:
            # Hash the entire frozen profile, then decode its complete first
            # candidate. Its remaining source records require no new arithmetic.
            source = raw.decode()
            mark = source.index('"candidate": [')
            start = source.index('{', mark)
            first, end = json.JSONDecoder().raw_decode(source, start)
            assert first["source_id"] == 80
            header = json.loads(source[:mark] + '"candidate": []}')
            header["candidate"] = [first]
            loaded[name] = header
            result["complete_source80_profile_character_span"] = end - start
            del source, first, header
        else:
            loaded[name] = json.loads(raw)
        del raw

    def candidate(name):
        selected = [row for row in loaded[name]["candidate"] if row["source_id"] == 80]
        assert len(selected) == 1
        return selected[0]

    frame, profile, checked = candidate(FRAME), candidate(PROFILE), candidate(AUDIT)
    metadata, rank_one = candidate(FACTORS), candidate(RANK_ONE)
    ordinary, audit_root = loaded[ORDINARY], loaded[AUDIT]
    assert all(audit_root[key] for key in ["audit_complete", "profile_audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"])
    assert audit_root["source_sha256"] == EXPECTED[FRAME] and audit_root["profile_sha256"] == EXPECTED[PROFILE]
    for name in [FRAME, PROFILE]:
        assert audit_root["artifact_sha256"][name] == EXPECTED[name]
        assert loaded[name]["assessment_complete"] and loaded[name]["complete"]
    for name in [ORDINARY, RANK_ONE, FACTORS]:
        assert audit_root["verified_frame_input_sha256"][name] == EXPECTED[name]
    assert frame["complete"] and profile["complete"] and not frame["excluded"]
    assert checked["profile_audit"] == checked["frame_audit"] == "pass" and not checked["excluded"]
    assert loaded[RANK_ONE]["assessment_complete"] and loaded[FACTORS]["factor_profile_complete"]
    for evidence in [frame, profile, metadata]:
        assert evidence["ordinary_record_file"] == ORDINARY
        assert evidence["ordinary_record_sha256"] == EXPECTED[ORDINARY]
    assert rank_one["record_file"] == ORDINARY and rank_one["record_sha256"] == EXPECTED[ORDINARY]
    assert ordinary["complete"] and len(ordinary["deck"]) == ordinary["deck_size"] == 409
    assert hashlib.sha256(json.dumps(ordinary["F_coefficient"], separators=(",", ":")).encode()).hexdigest() == ordinary["spectrum_key"]
    assert len(frame["branch"]) == len(profile["branch"]) == len(checked["verified_inherited_branch"]) == checked["inherited_branch_count"] == 4
    assert profile["support_rejected_branch"] == checked["inherited_support_rejected_branch"] == []
    assert checked["support_rejected_branch_count"] == 0
    assert rank_one["simple_integer_eigenvalue"] == [7]
    assert rank_one["rationally_feasible_joint_class_index"] == [0, 1, 2, 3]
    assert len(rank_one["joint_class"]) == 4 and not rank_one["excluded"]
    old_leaf_identity, retained = [], []
    for bi, (branch, upstream, verified_branch) in enumerate(zip(frame["branch"], profile["branch"], checked["verified_inherited_branch"])):
        identity = {"inherited_branch_index": bi, "support_case_index": bi + 1, "family": "rank_one", "source_file": RANK_ONE, "source_sha256": EXPECTED[RANK_ONE], "projection_joint_class_index": bi}
        assert branch["inherited_projection_identity"] == verified_branch["inherited_projection_identity"] == identity
        assert {key: upstream[key] for key in identity} == identity
        before = branch["before_field_allowed_deletion_index"]
        assert before == upstream["allowed_deletion_index"] == verified_branch["before_field_allowed_deletion_index"] == rank_one["joint_class"][bi]["allowed_deletion_index"]
        assert rank_one["joint_class"][bi]["configuration"]["status"] == "rationally feasible"
        assert upstream["ordinary_path_sha_and_ordered_columns_verified"]
        assert branch["omitted_all_zero_joint_class"] == upstream["omitted_joint_class"] == verified_branch["omitted_all_zero_joint_class"] == []
        assert branch["excluded"] == verified_branch["excluded"] == (bi != 2)
        assert len(branch["leaf"]) == len(upstream["joint_class"]) == verified_branch["verified_joint_leaf_count"] == [71, 85, 54, 71][bi]
        for li, (old_leaf, old_class) in enumerate(zip(branch["leaf"], upstream["joint_class"])):
            assert old_leaf["joint_leaf_index"] == li
            assert old_leaf["field_class_index_by_factor"] == old_class["field_class_index_by_factor"]
            assert old_leaf["allowed_deletion_index"] == old_class["allowed_deletion_index"]
            assert len(old_leaf["full_column_by_allowed_index"]) == len(old_leaf["allowed_deletion_index"])
            assert list(map(F, old_leaf["full_target"])) == list(map(F, ordinary["target"])) + [F(0)]
            for deletion_type, full_column in zip(old_leaf["allowed_deletion_index"], old_leaf["full_column_by_allowed_index"]):
                assert full_column[:6] == ordinary["deck"][deletion_type]
                assert len(full_column) == 7
            status = old_leaf["configuration"]["status"]
            assert status == ("rationally feasible" if (bi, li) == (2, 0) else "infeasible")
            old_leaf_identity.append({"inherited_projection_identity": identity, "joint_leaf_index": li, "field_class_index_by_factor": old_leaf["field_class_index_by_factor"], "allowed_deletion_index": old_leaf["allowed_deletion_index"], "configuration_status": status})
            if status != "infeasible":
                retained.append((bi, li, old_leaf_identity[-1]))
    assert old_leaf_identity == checked["verified_leaf_identity"]
    assert len(old_leaf_identity) == checked["verified_joint_leaf_count"] == checked["joint_leaf_count_before_lp"] == 281
    assert len(retained) == 1 and retained[0][:2] == (2, 0)
    leaf, upstream = frame["branch"][2]["leaf"][0], profile["branch"][2]
    allowed = [0, 7, 13, 117, 123, 190, 205, 379]
    assert leaf["field_class_index_by_factor"] == [0]
    assert leaf["allowed_deletion_index"] == frame["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == allowed
    assert rank_one["joint_class"][2]["squarefree_class_by_simple_eigenvalue"] == [3]

    q = list(map(F, [142, -25, 1]))
    assert {tuple(row["polynomial_descending"]): row["multiplicity"] for row in metadata["factor"]} == {(1, -7): 1, (1, -11): 11, (1, -13): 4, (1, -25, 142): 1}
    factors = [([F(5), F(1)], 41), ([F(-7), F(1)], 1), ([F(-11), F(1)], 11), ([F(-13), F(1)], 4), (q, 1)]
    chi, m, common = [F(1)], [F(1)], [F(1)]
    for polynomial, multiplicity in factors:
        chi = multiply(chi, power(polynomial, multiplicity))
        m = multiply(m, polynomial)
        common = multiply(common, power(polynomial, multiplicity - 1))
    assert len(chi) == 60 and chi[-1] == 1 and chi[-2] == 0 and chi[-3] == -1711
    assert len(m) == 7 and multiply(m, common) == chi
    for evidence in [frame, profile, metadata, rank_one]:
        assert m == list(map(F, reversed(evidence["minimal_polynomial_descending"])))
    assert ordinary["eleven_multiplicity"] == 11
    raw_F = list(map(F, reversed(ordinary["F_coefficient"])))
    qY = [F(-3), F(-3, 2), F(1)]
    fixed_F = scale(multiply(multiply(multiply(power([F(0), F(1)], 10), [F(2), F(1)]), power([F(-1), F(1)], 4)), qY), 2)
    assert fixed_F == raw_F
    y_parent = scale(multiply(multiply(power([F(8), F(1)], 41), [F(0), F(1)]), raw_F), F(1, 2))
    assert substitute(chi, 11, 2) == scale(y_parent, 2 ** 59)
    assert scale(substitute(m, 11, 2), F(1, 64)) == list(map(F, reversed(ordinary["squarefree"])))
    target_h = exact_quotient(derivative(chi), common)
    target_h_from_factors = []
    for polynomial, multiplicity in factors:
        target_h_from_factors = add(target_h_from_factors, scale(multiply(derivative(polynomial), exact_quotient(m, polynomial)), multiplicity))
    assert target_h == target_h_from_factors
    target_y = scale(substitute(target_h, 11, 2), F(1, 32))
    K = multiply(multiply(multiply([F(0), F(1)], [F(8), F(1)]), [F(2), F(1)]), [F(-1), F(1)])
    assert target_y == add(multiply(list(map(F, [-176, 40, 187, 57])), qY), multiply(K, derivative(qY)))
    ordinary_target = list(reversed(target_y))
    assert ordinary_target == [59, 118, -413, -838, 168, 528]
    assert ordinary_target == list(map(F, ordinary["target"])) == list(map(F, frame["rebuilt_full_ordinary_target_descending"])) == list(map(F, profile["rebuilt_full_target_descending"]))
    assert multiply(scale(substitute(common, 11, 2), F(1, 2 ** 53)), target_y) == derivative(y_parent)
    ordinary_columns = [list(map(F, ordinary["deck"][t])) for t in allowed]
    hpoly = {t: scale(substitute(list(reversed(column)), F(-11, 2), F(1, 2)), 32) for t, column in zip(allowed, ordinary_columns)}
    assert all(len(poly) == 6 and poly[-1] == 1 and all(value.denominator == 1 for value in poly) for poly in hpoly.values())
    assert len(leaf["factor_frame"]) == len(upstream["factor_partition"]) == 1
    field, partition = leaf["factor_frame"][0], upstream["factor_partition"][0]
    assert field["factor_polynomial_descending"] == partition["factor_polynomial_descending"] == [1, -25, 142]
    assert field["field_class_index"] == 0 and field["representative_deletion_index"] == 0
    assert field["positive_row_scale"] == 2 and field["target"] == 0
    saved_class = partition["class"][0]
    assert saved_class["class_index"] == 0 and saved_class["allowed_deletion_index"] == allowed
    assert saved_class["beta_ascending"] == field["beta_ascending"]
    beta = {t: list(map(F, field["beta_ascending"][str(t)])) for t in allowed}
    assert set(field["beta_ascending"]) == set(map(str, allowed))
    expected_beta = [[1, 0], [-9, 1], [-4, F(1, 2)], [-7, 1], [-14, F(3, 2)], [-12, F(3, 2)], [-19, 2], [-17, 2]]
    assert [beta[t] for t in allowed] == expected_beta
    h_mod_q = {t: divide(poly, q)[1] for t, poly in hpoly.items()}
    assert h_mod_q[0] == [F(-203), F(13)]
    for t in allowed:
        assert h_mod_q[t] == list(map(F, partition["h_mod_factor_ascending"][str(t)]))
        assert not divide(add(multiply(multiply(beta[t], beta[t]), hpoly[0]), scale(hpoly[t], -1)), q)[1]
    norm = [u * u + 25 * u * v + 142 * v * v for u, v in [beta[t] for t in allowed]]
    assert norm == list(map(F, field["norm_by_allowed_index"]))
    norm_row = [2 * value for value in norm]
    assert norm_row == field["scaled_norm_by_allowed_index"] == [2, -4, 3, 32, -19, 27, -42, 14]
    columns = [column + [norm_row[i]] for i, column in enumerate(ordinary_columns)]
    target = ordinary_target + [F(0)]
    assert columns == leaf["full_column_by_allowed_index"] and target == list(map(F, leaf["full_target"]))
    matrix = [[column[i] for column in columns] for i in range(7)]
    multiplier = [45, 0, 0, 3, 4, -1, 1]
    products = [dot(multiplier, column) for column in columns]
    rhs = dot(multiplier, target)
    assert products == [0, 0, 0, 57, 0, 57, 0, 57] and rhs == 285
    required_special_count = rhs / 57
    assert required_special_count == 5
    augmented = [row + [value] for row, value in zip(matrix, target)]
    reduced, pivots, transform = reduce_rows(augmented, 8)
    assert len(pivots) == 5 and all(not any(row) for row in reduced[5:])
    assert all(dot(transform[i], [row[j] for row in augmented]) == reduced[i][j] for i in range(7) for j in range(9))
    constants = list(map(F, [6, 29, 15, 0, 4, 5, 0, 0]))
    affine = [[-2, -1, 2], [1, 0, 1], [1, 2, -2], [1, 0, 0], [0, -2, -1], [-1, 0, -1], [0, 1, 0], [0, 0, 1]]
    assert all(dot(row, constants) == value for row, value in zip(matrix, target))
    assert all(dot(row, [vector[j] for vector in affine]) == 0 for row in matrix for j in range(3))
    assert [affine[allowed.index(t)] for t in [117, 205, 379]] == [[1, 0, 0], [0, 1, 0], [0, 0, 1]]

    dm = derivative(m)
    derivatives = {value: evaluate(dm, value) for value in [7, 11, 13]}
    assert derivatives == {7: F(4608), 11: F(1536), 13: F(-3024)}
    diagonals = {value: [evaluate(hpoly[t], value) / derivatives[value] for t in allowed] for value in [7, 11, 13]}
    assert diagonals[7] == list(map(F, [0, 0, "1/24", 0, "1/24", "1/24", 0, "1/6"]))
    assert diagonals[11] == list(map(F, ["1/8", "1/4", "1/8", 0, "1/8", "1/8", "1/8", 0]))
    assert diagonals[13] == [F(n, 63) for n in [8, 2, 8, 8, 4, 2, 0, 4]]
    alpha = [0, 0, 1, 0, 1, 1, 0, 2]
    assert diagonals[7] == [F(a * a, 24) for a in alpha]
    raw_root = next(row for row in rank_one["root"] if row["eigenvalue"] == 7)
    assert raw_root["minimal_polynomial_derivative"] == raw_root["positive_rank_one_trace"] == derivatives[7]
    assert [raw_root["diagonal"][t] for t in allowed] == [evaluate(hpoly[t], 7) for t in allowed] == [192 * a * a for a in alpha]
    dmq = divide(dm, q)[1]
    assert dmq == list(map(F, partition["minimal_derivative_mod_factor_ascending"])) == [F(-33489), F(3639)]

    def field_product(a, b):
        remainder = divide(multiply(a, b), q)[1]
        return remainder + [F(0)] * (2 - len(remainder))

    def field_inverse(a):
        u, v = a
        determinant = u * u + 25 * u * v + 142 * v * v
        assert determinant
        inverse = [(u + 25 * v) / determinant, -v / determinant]
        assert field_product(a, inverse) == [1, 0]
        return inverse

    def trace(a):
        return 2 * a[0] + 25 * a[1]

    w = field_product(field_product([F(5), F(1)], h_mod_q[0]), field_inverse(dmq))
    assert w == [F(605, 399), F(-37, 399)]
    wtheta = field_product(w, [F(0), F(1)])
    wtheta2 = field_product(wtheta, [F(0), F(1)])
    traces = [trace(w), trace(wtheta), trace(wtheta2)]
    assert traces == [F(5, 7), F(44, 7), F(390, 7)]
    kernel_form = [[traces[0], traces[1]], [traces[1], traces[2]]]
    assert traces[0] > 0 and traces[0] * traces[2] - traces[1] ** 2 == F(2, 7)

    def kernel(t, s):
        value = trace(field_product(w, field_product(beta[t], beta[s])))
        assert value == dot(beta[t], [dot(row, beta[s]) for row in kernel_form])
        return value

    kernel_diagonal = [kernel(t, t) for t in allowed]
    assert kernel_diagonal == list(map(F, ["5/7", "3/7", "3/14", "19/7", "19/14", "27/14", 3, "13/7"]))
    assert all(kernel_diagonal[i] + F(alpha[i] ** 2, 2) + 16 * diagonals[11][i] + 18 * diagonals[13][i] == 5 for i in range(8))
    pairs = [(117, 117), (190, 190), (379, 379), (117, 190), (190, 379)]
    pair_value = {pair: kernel(*pair) for pair in pairs}
    assert list(pair_value.values()) == list(map(F, ["19/7", "27/14", "13/7", "15/7", "12/7"]))
    pos = {t: i for i, t in enumerate(allowed)}
    D11 = {t: 16 * diagonals[11][pos[t]] for t in [117, 190, 379]}
    D13 = {t: 18 * diagonals[13][pos[t]] for t in [117, 190, 379]}
    assert D11[117] == D11[379] == 0 and alpha[pos[117]] == 0
    assert D11[190] == 2 and [D13[t] for t in [117, 190, 379]] == [F(16, 7), F(4, 7), F(8, 7)]

    # This fixed list checks the alternatives in five already selected scalar
    # pair lemmas. It is not a search over type pairs or global sign assignments.
    fixed_case = [
        ((117, 117), 1, -1, False), ((117, 117), 1, 1, True),
        ((190, 190), 1, -1, False), ((190, 190), 1, 1, True),
        ((379, 379), 1, -1, False), ((379, 379), 1, 1, False),
        ((117, 190), 0, -1, False), ((117, 190), 0, 1, True),
        ((190, 379), 1, -1, False), ((190, 379), 1, 1, False),
        ((190, 379), -1, -1, False), ((190, 379), -1, 1, True),
    ]
    local_check = []
    for pair, sign_product, seidel, expected_pass in fixed_case:
        t, s = pair
        center = pair_value[pair] + F(alpha[pos[t]] * alpha[pos[s]] * sign_product, 2)
        residual = F(seidel) - center
        bound2 = (D11[t] + D13[t]) ** 2 if pair == (190, 190) else D13[t] * D13[s]
        passes = residual ** 2 <= bound2
        assert passes == expected_pass
        local_check.append({"type_pair": list(pair), "axis_sign_product": sign_product, "Seidel_entry": seidel, "known_center": str(center), "residual": str(residual), "squared_Cauchy_Schwarz_bound": str(bound2), "passes": passes})
    off117 = 1 - pair_value[(117, 117)]
    off190 = 1 - pair_value[(190, 190)] - F(1, 2)
    assert off117 == F(-12, 7) and D13[117] - off117 == 4
    assert off190 == F(-10, 7) and D11[190] + D13[190] - off190 == 4
    cap117 = (4 / -off117).__floor__()
    cap190_one_sign = (4 / -off190).__floor__()
    assert cap117 == cap190_one_sign == 2
    cap190, cap379 = 2 * cap190_one_sign, 2

    saturated_P13 = (1 - pair_value[(117, 190)]) / 18
    assert saturated_P13 == F(-4, 63)
    p117, p190 = D13[117] / 18, D13[190] / 18
    assert saturated_P13 ** 2 == p117 * p190
    vector_ratio = saturated_P13 / p117
    assert vector_ratio == F(-1, 2) and vector_ratio ** 2 * p117 == p190
    assert off117 / 18 == F(-6, 63) and off117 / 18 != p117
    conditional_center = pair_value[(190, 190)] + 18 * p190
    assert conditional_center == F(5, 2)
    conditional_check = []
    for sign_product, seidel, expected_pass in [(1, -1, False), (-1, -1, False), (1, 1, True), (-1, 1, True)]:
        residual = seidel - conditional_center - F(sign_product, 2)
        passes = residual ** 2 <= D11[190] ** 2
        assert passes == expected_pass
        conditional_check.append({"type_pair": [190, 190], "assumption": "types117and190_both_occur", "axis_sign_product": sign_product, "Seidel_entry": seidel, "weighted_P11_residual": str(residual), "squared_Cauchy_Schwarz_bound": str(D11[190] ** 2), "passes": passes})
    j_coefficient = 1 - conditional_center
    epsilon_coefficient = F(-1, 2)
    identity_coefficient = D11[190] - j_coefficient - epsilon_coefficient
    assert (identity_coefficient, j_coefficient, epsilon_coefficient) == (4, F(-3, 2), F(-1, 2))
    assert identity_coefficient + 3 * j_coefficient < 0 and j_coefficient < 0 and epsilon_coefficient < 0
    # For every integer f >= 3, f*(4 - 3*f/2) is negative; the additional
    # negative square in the ones form cannot restore positive semidefiniteness.
    conditional_cap190 = 2
    case_bounds = [
        {"condition": "f=0", "upper_bound": cap117 + cap379},
        {"condition": "f>0,h>0", "upper_bound": 1 + cap190_one_sign + 1},
        {"condition": "f>0,d=h=0", "upper_bound": cap190},
        {"condition": "d>0,f>0,h=0", "upper_bound": 1 + conditional_cap190},
    ]
    assert [case["upper_bound"] for case in case_bounds] == [4, 4, 4, 3]
    assert max(case["upper_bound"] for case in case_bounds) < required_special_count

    result.update({
        "complete_inherited_source_scope_verified": True,
        "complete_sole_retained_leaf_verified": True,
        "old_joint_leaf_count": 281,
        "old_infeasible_joint_leaf_count": 280,
        "old_joint_leaf_identity_and_status": old_leaf_identity,
        "old_support_rejected_branch": [],
        "retained_leaf_identity": retained[0][2],
        "allowed_deletion_index": allowed,
        "spectrum_factor_with_multiplicity": [{"polynomial_descending": list(map(int, reversed(polynomial))), "multiplicity": multiplicity} for polynomial, multiplicity in factors],
        "characteristic_polynomial_descending": list(map(int, reversed(chi))),
        "minimal_polynomial_descending": list(map(int, reversed(m))),
        "chi_over_minimal_polynomial_descending": list(map(str, reversed(common))),
        "raw_y_parent_descending": list(map(str, reversed(y_parent))),
        "raw_characteristic_derivative_quotient_ascending": list(map(str, target_h)),
        "raw_h_ascending_by_type": {str(t): list(map(str, poly)) for t, poly in hpoly.items()},
        "raw_h_mod_q_ascending_by_type": {str(t): list(map(str, poly)) for t, poly in h_mod_q.items()},
        "full_count_matrix": strings(matrix),
        "full_count_target": list(map(str, target)),
        "scaled_norm_row": list(map(str, norm_row)),
        "norm_row_scale": 2,
        "beta_ascending_by_type": {str(t): list(map(str, value)) for t, value in beta.items()},
        "integer_row_certificate": {"full_seven_row_multiplier": multiplier, "column_evaluation_in_allowed_order": list(map(str, products)), "target_evaluation": str(rhs), "normalization_divisor": 57, "normalized_count_identity": "n117+n190+n379=5"},
        "row_rank": 5,
        "augmented_rank": 5,
        "affine_dimension": 3,
        "rref_augmented_matrix": strings(reduced),
        "rref_left_transform": strings(transform),
        "pivot_deletion_index": [allowed[j] for j in pivots],
        "affine_free_type_order": [117, 205, 379],
        "affine_constant_in_allowed_order": list(map(str, constants)),
        "affine_coefficient_in_allowed_order": strings(affine),
        "rational_minimal_derivative_by_eigenvalue": {str(value): str(derivative_value) for value, derivative_value in derivatives.items()},
        "rational_projector_diagonal_by_eigenvalue": {str(value): list(map(str, diagonal)) for value, diagonal in diagonals.items()},
        "rank_one_alpha_in_allowed_order": alpha,
        "minimal_derivative_mod_q_ascending": list(map(str, dmq)),
        "quadratic_weight_w_ascending": list(map(str, w)),
        "quadratic_weight_trace_theta_power0through2": list(map(str, traces)),
        "quadratic_kernel_form": strings(kernel_form),
        "quadratic_kernel_diagonal_in_allowed_order": list(map(str, kernel_diagonal)),
        "five_approved_kernel_value": [{"type_pair": list(pair), "value": str(pair_value[pair])} for pair in pairs],
        "fixed_pair_scalar_check": local_check,
        "conditional_type190_scalar_check": conditional_check,
        "global_capacity": {"n117": cap117, "n190_per_axis_sign": cap190_one_sign, "n190": cap190, "n379_per_axis_sign": 1, "n379": cap379},
        "coexistence_117_190": {"P13_saturated_entry": str(saturated_P13), "P13_vector_ratio_190_to_117": str(vector_ratio), "n117_cap": 1, "n190_cap": conditional_cap190, "weighted_P11_block_I_J_epsilon_coefficients": [str(identity_coefficient), str(j_coefficient), str(epsilon_coefficient)], "ones_form_nonpositive_square_coefficient": str(epsilon_coefficient), "first_forbidden_integer_size": 3},
        "coexistence_190_379": {"every_cross_pair_has_opposite_axis_sign": True, "n190_cap": cap190_one_sign, "n379_cap": 1},
        "exhaustive_occurrence_case_bound": case_bounds,
        "required_special_count": str(required_special_count),
        "maximum_special_count_from_projectors": 4,
        "complete_leaf_projector_capacity_contradiction_verified": True,
        "producer_certificate_complete": True,
        "assessment_complete": True,
        "inherited_premise": "The frozen complete B25 tail audit certifies all earlier leaf exclusions and inherited projection/deletion coverage. This diagnostic joins all 281 old leaf identities and verifies the full sole retained domain and its new scalar projector certificate without rerunning prior proofs.",
    })
except Deadline:
    result["assessment_complete"] = False
    result["producer_certificate_complete"] = False
    result["incomplete_reason"] = "1.5 process CPU second working deadline"
except Exception as error:
    result["assessment_complete"] = False
    result["producer_certificate_complete"] = False
    result["incomplete_reason"] = {"type": type(error).__name__, "message": str(error)}
finally:
    signal.setitimer(signal.ITIMER_PROF, 0)
    signal.signal(signal.SIGPROF, lambda signum, frame: os._exit(124))
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 2 - time.process_time()))
    result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result["CPU_seconds_including_import_before_output"] = time.process_time()
    output = ROOT / (PREFIX + ".json")
    temporary = ROOT / (PREFIX + ".json.tmp")
    temporary.write_text(json.dumps(result, indent=2) + "\n")
    temporary.replace(output)
    after_write = time.process_time()
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    after_hash = time.process_time()
    print(json.dumps({"assessment_complete": result["assessment_complete"], "producer_certificate_complete": result["producer_certificate_complete"], "CPU_seconds_including_import_and_JSON_output": after_write, "CPU_seconds_including_output_hash_before_completion_line": after_hash, "output_sha256": digest, "incomplete_reason": result.get("incomplete_reason")}), flush=True)

raise SystemExit(0 if result["assessment_complete"] else 1)
