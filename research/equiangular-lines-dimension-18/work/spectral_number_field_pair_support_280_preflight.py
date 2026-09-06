"""Bounded exact diagnostic for the entire surviving source-280 leaf."""

import time
import signal


class Deadline(BaseException):
    pass


def stop_work(signum, frame):
    raise Deadline()


signal.signal(signal.SIGPROF, stop_work)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 1.5 - time.process_time()))

from fractions import Fraction as F
from pathlib import Path
from math import isqrt
import hashlib
import itertools
import json
import os


ROOT = Path(__file__).resolve().parent
PREFIX = "spectral_number_field_pair_support_280_preflight"
EXPECTED = {
    "spectral_number_field_projection_frame_extension.json": "0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7",
    "spectral_number_field_projection_frame_extension_audit.json": "e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802",
    "spectral_rank_one_odd.json": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
    "spectral_rank_one_odd_audit.json": "3c956ae78b189783dba84ca8109ce67d5e0f3718d0e7308eeaf5f606faa8080a",
    "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    "spectral_resultant_squareclass_extension_record/source-280.json": "e7dd2cea6e2a0774fec664264c0ab90184027a144bd2988fc989de0a9cd01b96",
    "spectral_deletion_resume_record/835ec3731919449f597b38952dd7aad11f8e4aeafd0f55513b1acf0b4b279d21.json": "66b9c5e19f945713ab5e8d15560690d195daae5d8d61b16f1c8d89d6a44257cf",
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


def scale(a, coefficient):
    return clean([coefficient * x for x in a])


def multiply(a, b):
    if not a or not b:
        return []
    result = [F(0)] * (len(a) + len(b) - 1)
    for i, left in enumerate(a):
        for j, right in enumerate(b):
            result[i + j] += left * right
    return clean(result)


def divide(a, b):
    a = clean(list(map(F, a)))
    quotient = [F(0)] * max(0, len(a) - len(b) + 1)
    while a and len(a) >= len(b):
        offset = len(a) - len(b)
        coefficient = a[-1] / b[-1]
        quotient[offset] += coefficient
        for j, value in enumerate(b):
            a[offset + j] -= coefficient * value
        a = clean(a)
    return clean(quotient), a


def remainder(a, modulus):
    return divide(a, modulus)[1]


def exact_quotient(a, b):
    quotient, rest = divide(a, b)
    assert not rest
    return quotient


def derivative(poly):
    return [i * poly[i] for i in range(1, len(poly))]


def evaluate(poly, value):
    total = F(0)
    for coefficient in reversed(poly):
        total = total * value + coefficient
    return total


def substitute(poly, a, b):
    result = []
    for coefficient in reversed(poly):
        result = add(multiply(result, [a, b]), [coefficient])
    return result


def dot(a, b):
    return sum((x * y for x, y in zip(a, b)), F(0))


def bilinear(a, mat, b):
    return dot(a, [dot(row, b) for row in mat])


def strings(matrix):
    return [[str(value) for value in row] for row in matrix]


def row_reduce(matrix, width):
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
        value = work[row][col]
        work[row] = [x / value for x in work[row]]
        transform[row] = [x / value for x in transform[row]]
        for i in range(len(work)):
            if i != row and work[i][col]:
                value = work[i][col]
                work[i] = [x - value * y for x, y in zip(work[i], work[row])]
                transform[i] = [x - value * y for x, y in zip(transform[i], transform[row])]
        pivots.append(col)
        row += 1
        if row == len(work):
            break
    return work, pivots, transform


result = {
    "source_id": 280,
    "assessment_complete": False,
    "independent_audit_complete": False,
    "producer_certificate_complete": False,
    "source_exclusion_pending_independent_audit": True,
    "working_CPU_limit_seconds_including_import": 1.5,
    "total_CPU_limit_seconds_including_output": 2,
    "mathematical_process_execution_count": 1,
    "linear_programs_run": False,
    "count_vectors_or_global_sign_assignments_enumerated": False,
    "verified_input_sha256": {},
}

try:
    loaded = {}
    for name, expected in EXPECTED.items():
        data = (ROOT / name).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        assert digest == expected, (name, digest, expected)
        loaded[name] = json.loads(data)
        result["verified_input_sha256"][name] = digest

    def candidate(name):
        selected = [c for c in loaded[name]["candidate"] if c["source_id"] == 280]
        assert len(selected) == 1
        return selected[0]

    frame = candidate("spectral_number_field_projection_frame_extension.json")
    audit = candidate("spectral_number_field_projection_frame_extension_audit.json")
    rank_one = candidate("spectral_rank_one_odd.json")
    rank_audit = candidate("spectral_rank_one_odd_audit.json")
    profile = candidate("spectral_resultant_squareclass_profile.json")
    norm_wrapper = loaded["spectral_resultant_squareclass_extension_record/source-280.json"]
    norm = norm_wrapper["candidate"]
    ordinary = loaded[frame["ordinary_record_file"]]
    assert loaded["spectral_number_field_projection_frame_extension.json"]["assessment_complete"]
    assert loaded["spectral_number_field_projection_frame_extension_audit.json"]["audit_complete"]
    assert loaded["spectral_rank_one_odd_audit.json"]["audit_complete"]
    assert frame["complete"] and audit["audit_complete"] and audit["complete_feasible_class_coverage_verified"]
    assert ordinary["complete"] and norm_wrapper["complete"] and norm["complete"]
    assert len(frame["branch"]) == len(audit["branch"]) == 1
    branch, abranch = frame["branch"][0], audit["branch"][0]
    allowed = branch["allowed_deletion_index"]
    assert allowed == [0, 13, 21, 24, 36, 249, 393, 711, 742, 874, 933]
    assert allowed == abranch["allowed_deletion_index"] == frame["retained_union_deletion_index"] == audit["retained_union_deletion_index"]
    assert branch["norm_joint_class_index"] == abranch["norm_joint_class_index"] == 7
    assert branch["number_field_class_index"] == abranch["number_field_class_index"] == 0
    assert abranch["full_projection_source_and_support_case_binding_verified"]
    identity = branch["inherited_projection_identity"]
    assert identity == abranch["inherited_projection_identity"]
    assert identity == {"inherited_branch_index": 2, "support_case_index": 6, "family": "rank_one", "source_file": "spectral_rank_one_odd.json", "source_sha256": EXPECTED["spectral_rank_one_odd.json"], "projection_joint_class_index": 5}
    assert norm["rationally_feasible_joint_class_index"] == [7]
    norm_leaf = norm["joint_class"][7]
    inherited = norm["inherited_branch"][2]
    assert norm_leaf["inherited_branch_index"] == 2 and norm_leaf["allowed_deletion_index"] == allowed
    assert norm_leaf["configuration"]["status"] == "rationally feasible"
    assert inherited["support_case_index"] == 6 and inherited["joint_class_index"] == 5
    assert inherited["source_file"] == identity["source_file"] and inherited["source_sha256"] == identity["source_sha256"]
    original = rank_one["joint_class"][5]
    assert inherited["allowed_deletion_index"] == original["allowed_deletion_index"]
    assert set(allowed) <= set(original["allowed_deletion_index"])
    assert original["configuration"]["status"] == "rationally feasible"
    assert frame["ordinary_record_sha256"] == norm["ordinary_record_sha256"] == profile["ordinary_record_sha256"] == rank_one["record_sha256"] == rank_audit["record_sha256"] == EXPECTED[frame["ordinary_record_file"]]
    assert frame["old_norm_record_sha256"] == EXPECTED[frame["old_norm_record_file"]]
    assert len(ordinary["deck"]) == ordinary["deck_size"] == 998

    q = list(map(F, reversed(frame["factor_polynomial_descending"])))
    assert q == [-1786, 463, -38, 1]
    factors = {9: 1, 11: 13, 15: 1}
    m = q[:]
    for root in [-5, 9, 11, 15]:
        m = multiply(m, [-root, 1])
    assert m == list(map(F, reversed(frame["minimal_polynomial_descending"])))
    assert m == list(map(F, reversed(profile["minimal_polynomial_descending"])))
    actual_profile = {tuple(c["polynomial_descending"]): c["multiplicity"] for c in profile["factor"]}
    assert actual_profile == {(1, -9): 1, (1, -11): 13, (1, -15): 1, tuple(reversed(q)): 1}
    assert 41 + 13 + 1 + 1 + 3 == 59
    assert -5 * 41 + 11 * 13 + 9 + 15 + 38 == 0
    assert 25 * 41 + 121 * 13 + 81 + 225 + 518 == 59 * 58
    assert rank_one["simple_integer_eigenvalue"] == rank_audit["simple_integer_eigenvalue"] == [9, 15]
    assert original["squarefree_class_by_simple_eigenvalue"] == [2, 1]
    roots = {root["eigenvalue"]: root for root in rank_one["root"]}
    assert set(roots) == {9, 15}
    mprime = derivative(m)
    assert evaluate(mprime, 9) == 5376 and evaluate(mprime, 11) == -5120 and evaluate(mprime, 15) == -7680
    deck = {t: list(map(F, ordinary["deck"][t])) for t in allowed}
    h = {t: scale(substitute(list(reversed(deck[t])), F(-11, 2), F(1, 2)), 64) for t in allowed}
    beta = {t: list(map(F, branch["beta_ascending"][str(t)])) for t in allowed}
    assert set(branch["beta_ascending"]) == set(map(str, allowed))
    weight = list(map(F, abranch["trace_weight_ascending"]))
    assert remainder(multiply(weight, mprime), q) == remainder(h[0], q)
    for t in allowed:
        assert any(beta[t]) and remainder(multiply(h[0], multiply(beta[t], beta[t])), q) == remainder(h[t], q)

    def trace(poly):
        return dot(remainder(poly, q), [F(3), F(38), F(518)])

    moments = [trace([F(0)] * k + weight) for k in range(6)]
    T = [[moments[i + j] for j in range(3)] for i in range(3)]
    T5 = [[moments[i + j + 1] + 5 * moments[i + j] for j in range(3)] for i in range(3)]
    Tinv = [list(map(F, row)) for row in branch["trace_form_inverse"]]
    assert T == [list(map(F, row)) for row in branch["trace_form"]]
    assert T5 == [[F(value, 5) for value in row] for row in [[7, 92, 1222], [92, 1222, 16342], [1222, 16342, 219522]]]
    assert all(dot(T[i], [Tinv[k][j] for k in range(3)]) == F(i == j) for i in range(3) for j in range(3))
    target_h = scale(exact_quotient(m, [5, 1]), 41)
    for root, multiplicity in factors.items():
        target_h = add(target_h, scale(exact_quotient(m, [-root, 1]), multiplicity))
    target_h = add(target_h, multiply(derivative(q), exact_quotient(m, q)))
    ordinary_target = list(reversed(scale(substitute(target_h, 11, 2), F(1, 64))))
    assert ordinary_target == list(map(F, ordinary["target"])) == list(map(F, audit["ordinary_target_rebuilt"]))
    coordinates = [(i, j) for i in range(3) for j in range(i, 3)]
    scales = branch["frame_row_scale"]
    assert [list(p) for p in coordinates] == branch["frame_upper_triangle_coordinate"]
    assert scales == [16, 32, 32, 64, 64, 64]
    frame_columns = [[s * beta[t][i] * beta[t][j] for (i, j), s in zip(coordinates, scales)] for t in allowed]
    frame_target = [s * Tinv[i][j] for (i, j), s in zip(coordinates, scales)]
    assert frame_columns == branch["frame_column_by_allowed_index"] and frame_target == branch["frame_target"]
    columns = [deck[t] + frame_columns[k] for k, t in enumerate(allowed)]
    mat = [[column[i] for column in columns] for i in range(13)]
    target = ordinary_target + frame_target
    augmented = [row + [rhs] for row, rhs in zip(mat, target)]
    reduced, pivots, transform = row_reduce(augmented, 11)
    assert len(pivots) == 7 and all(not any(row) for row in reduced[7:])
    assert all(dot(transform[i], [row[j] for row in augmented]) == reduced[i][j] for i in range(13) for j in range(12))
    constants = list(map(F, [8, 14, 26, -5, 4, 0, 10, 0, 2, 0, 0]))
    affine = [list(map(F, row)) for row in [[1, -1, 2, 0], [0, 2, 3, 2], [-1, -1, -3, -1], [0, 1, 0, 1], [-1, 0, -3, -1], [1, 0, 0, 0], [0, -2, 0, -2], [0, 1, 0, 0], [0, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]]
    assert all(dot(row, constants) == rhs for row, rhs in zip(mat, target))
    assert all(dot(row, [a[j] for a in affine]) == 0 for row in mat for j in range(4))
    assert [affine[allowed.index(t)] for t in [249, 711, 874, 933]] == [[F(i == j) for j in range(4)] for i in range(4)]
    multiplier = list(map(F, [0, -2, -42, -11, -356, -2625]))
    evaluations = [dot(multiplier, column) for column in frame_columns]
    assert evaluations == [F(128 if t == 742 else 0) for t in allowed]
    assert dot(multiplier, frame_target) == 256
    witness = {int(t): F(n) for t, n in branch["configuration"]["witness"]}
    assert all(dot(row, [witness.get(t, 0) for t in allowed]) == rhs for row, rhs in zip(mat, target))

    magnitude = {}
    for eigenvalue, divisor, normalization in [(9, 128, 42), (15, 256, 30)]:
        root = roots[eigenvalue]
        assert root["minimal_polynomial_derivative"] == evaluate(mprime, eigenvalue)
        assert root["positive_rank_one_trace"] == abs(evaluate(mprime, eigenvalue)) == divisor * normalization
        current = []
        for t in allowed:
            D = root["diagonal"][t]
            assert D == abs(evaluate(h[t], eigenvalue)) and D % divisor == 0
            value = isqrt(D // divisor)
            assert value * value * divisor == D
            current.append(value)
        magnitude[eigenvalue] = current
    A, B = magnitude[9], magnitude[15]
    assert A == [0, 1, 0, 0, 2, 2, 1, 0, 1, 3, 2]
    assert B == [0, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1]
    diagonal = {}
    for k, t in enumerate(allowed):
        p9 = evaluate(h[t], 9) / evaluate(mprime, 9)
        p15 = evaluate(h[t], 15) / evaluate(mprime, 15)
        p11 = evaluate(h[t], 11) / evaluate(mprime, 11)
        pq = bilinear(beta[t], T, beta[t])
        pminus5 = evaluate(h[t], -5) / evaluate(mprime, -5)
        g = bilinear(beta[t], T5, beta[t])
        assert p9 == F(A[k] ** 2, 42) and p15 == F(B[k] ** 2, 30)
        assert p11 == -deck[t][-1] / 80
        assert pminus5 >= 0 and p11 >= 0 and pq >= 0 and p9 >= 0 and p15 >= 0
        assert pminus5 + p11 + pq + p9 + p15 == 1
        assert g == 5 - 14 * p9 - 20 * p15 - 16 * p11
        diagonal[t] = {"P_minus5": str(pminus5), "P11": str(p11), "P9": str(p9), "P15": str(p15), "P_cubic": str(pq), "G": str(g)}
    for name, rank in [("P_minus5", 41), ("P11", 13), ("P9", 1), ("P15", 1), ("P_cubic", 3)]:
        assert sum(witness.get(t, F(0)) * F(diagonal[t][name]) for t in allowed) == rank

    pairs = []
    local_test_count = 0
    for i, t in enumerate(allowed):
        for j in range(i, len(allowed)):
            u = allowed[j]
            g = bilinear(beta[t], T5, beta[u])
            rhs = 256 * F(diagonal[t]["P11"]) * F(diagonal[u]["P11"])
            cases = []
            for s, r9, r15 in itertools.product([-1, 1], repeat=3):
                C = g + F(r9 * A[i] * A[j], 3) + F(2 * r15 * B[i] * B[j], 3)
                residual = s - C
                cases.append({"Seidel_sign": s, "lambda9_pair_sign": r9, "lambda15_pair_sign": r15, "C_entry": str(C), "sixteen_P11_entry": str(residual), "squared_residual": str(residual * residual), "squared_Cauchy_bound": str(rhs), "passes_necessary_pair_test": residual * residual <= rhs})
                local_test_count += 1
            pairs.append({"type_pair": [t, u], "cubic_G_entry": str(g), "lambda9_magnitude_product": A[i] * A[j], "lambda15_magnitude_product": B[i] * B[j], "P11_zero_row_pair": rhs == 0, "local_case": cases, "any_local_case_passes": any(case["passes_necessary_pair_test"] for case in cases)})
    assert len(pairs) == 66 and local_test_count == 528
    pair742 = next(pair for pair in pairs if pair["type_pair"] == [742, 742])
    assert pair742["cubic_G_entry"] == "4" and not pair742["any_local_case_passes"]
    assert diagonal[742]["P11"] == "0" and diagonal[742]["P9"] == "1/42" and diagonal[742]["P15"] == "1/30"
    possible_C742 = sorted(set(F(case["C_entry"]) for case in pair742["local_case"]))
    assert possible_C742 == [F(3), F(11, 3), F(13, 3), F(5)]
    psd_certificate = [{"Seidel_sign": s, "residual_diagonal": "1", "residual_off_diagonal": str(s - 4), "two_by_two_determinant": str(1 - (s - 4) ** 2)} for s in [-1, 1]]
    assert all(F(row["two_by_two_determinant"]) < 0 for row in psd_certificate)
    result.update({
        "complete_sole_leaf_coverage_verified": True,
        "leaf_identity": {"norm_joint_class_index": 7, "number_field_class_index": 0, "inherited_projection_identity": identity},
        "allowed_deletion_index": allowed,
        "minimal_polynomial_descending": list(map(int, reversed(m))),
        "selected_cubic_descending": list(map(int, reversed(q))),
        "rational_eigenvalue_multiplicity": {"-5": 41, "9": 1, "11": 13, "15": 1},
        "simple_rational_eigenvalue_order": [9, 15],
        "squarefree_class_by_eigenvalue": {"9": 2, "15": 1},
        "mprime_at_simple_and_repeated_rational_root": {str(t): str(evaluate(mprime, t)) for t in [-5, 9, 11, 15]},
        "full_count_matrix": strings(mat),
        "full_count_target": list(map(str, target)),
        "rref_augmented_matrix": strings(reduced),
        "rref_left_transform": strings(transform),
        "pivot_deletion_index": [allowed[j] for j in pivots],
        "row_rank": 7,
        "augmented_rank": 7,
        "affine_dimension": 4,
        "affine_free_type_order": [249, 711, 874, 933],
        "affine_constant_in_allowed_order": list(map(str, constants)),
        "affine_coefficient_in_allowed_order": strings(affine),
        "nonnegative_count_space": {"free_type": [249, 874, 933], "free_parameter": ["t", "v", "w"], "inequality": ["t>=0", "v>=0", "w>=0", "t+3v+w<=4"], "consequence": {"n711": "5-w", "n24": "0", "n393": "0", "n742": "2"}},
        "frame_multiplier_certificate": {"scaled_frame_row_order": [list(p) for p in coordinates], "multiplier": list(map(str, multiplier)), "column_evaluation_in_allowed_order": list(map(str, evaluations)), "target_evaluation": "256", "forced_type": 742, "forced_count": "2"},
        "trace_weight_ascending": list(map(str, weight)),
        "trace_form": strings(T),
        "weighted_trace_form_theta_plus_five": strings(T5),
        "beta_ascending_by_type": {str(t): list(map(str, beta[t])) for t in allowed},
        "rational_magnitude_by_eigenvalue_in_allowed_order": {"9": A, "15": B},
        "rational_projector_normalization_by_eigenvalue": {"9": "42", "15": "30"},
        "projector_diagonal_by_type": {str(t): value for t, value in diagonal.items()},
        "lambda11_zero_row_type": [t for t in allowed if F(diagonal[t]["P11"]) == 0],
        "cubic_orthogonality_coefficient_by_eigenvalue": {str(eigenvalue): [[str(magnitude[eigenvalue][i] * value * 8) for value in beta[t]] for i, t in enumerate(allowed)] for eigenvalue in [9, 15]},
        "mutual_rational_orthogonality_coefficient": [a * b for a, b in zip(A, B)],
        "sign_scope": "Each coordinate retains two independent relative signs sigma_i at 9 and tau_i at 15. The 528 local cases only test possible pair products; they do not assign signs globally. Actual vectors require both cubic orthogonalities and sum sigma_i*tau_i*A_i*B_i=0.",
        "all_unordered_type_pair": pairs,
        "unordered_pair_count": 66,
        "fixed_local_case_count": local_test_count,
        "type742_possible_C_entry": list(map(str, possible_C742)),
        "type742_residual_PSD_certificate": psd_certificate,
        "type742_within_type_capacity": 1,
        "producer_certificate_complete": True,
        "assessment_complete": True,
        "interpretation": "The complete leaf forces n742=2 while a necessary projector capacity is n742<=1. Independent numerical verification and root review are pending; this diagnostic does not reinterpret any frozen artifact status.",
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
    temporary_output = ROOT / (PREFIX + ".json.tmp")
    temporary_output.write_text(json.dumps(result, indent=2) + "\n")
    temporary_output.replace(output)
    after_output = time.process_time()
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    after_hash = time.process_time()
    print(json.dumps({"assessment_complete": result["assessment_complete"], "producer_certificate_complete": result["producer_certificate_complete"], "CPU_seconds_including_import_and_JSON_output": after_output, "CPU_seconds_including_output_hash_before_completion_line": after_hash, "output_sha256": digest, "incomplete_reason": result.get("incomplete_reason")}), flush=True)
