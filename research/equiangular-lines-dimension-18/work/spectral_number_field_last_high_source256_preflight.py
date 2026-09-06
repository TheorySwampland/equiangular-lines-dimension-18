"""Exact bounded source-256 diagnostic; no LP or assignment enumeration."""

import time
import signal


class Deadline(BaseException):
    pass


def expire(signum, frame):
    raise Deadline()


signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 1.5 - time.process_time()))

from fractions import Fraction as F
import hashlib
import itertools
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PREFIX = "spectral_number_field_last_high_source256_preflight"
EXPECTED = {
    "spectral_number_field_projection_frame.json": "fde2b4a773f4af64beb61f9f6a1638db74a005ece88416449ca23e91441f1bff",
    "spectral_number_field_projection_frame_audit.json": "3aa5acfb600da8d740b5bf37764c9242260edeb30f564a4ab08cde7e16755e63",
    "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    "spectral_deletion_resume_record/6a5def4358271409436015f4a649f3b2218511a2f4c6baebb6486f81ed1b3920.json": "3ddadfbd7afe669cb1f77ab7ed5b719c3ab1e317f7577a14a0d3195944b83b30",
}


def text_matrix(matrix):
    return [[str(value) for value in row] for row in matrix]


def trim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def add(a, b):
    c = [F(0)] * max(len(a), len(b))
    for i, v in enumerate(a):
        c[i] += v
    for i, v in enumerate(b):
        c[i] += v
    return trim(c)


def scale(a, s):
    return trim([s * v for v in a])


def mul(a, b):
    c = [F(0)] * max(0, len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return trim(c)


def divide(a, b):
    a = trim(list(map(F, a)))
    quo = [F(0)] * max(0, len(a) - len(b) + 1)
    while a and len(a) >= len(b):
        k = len(a) - len(b)
        v = a[-1] / b[-1]
        quo[k] += v
        for i, c in enumerate(b):
            a[k + i] -= v * c
        a = trim(a)
    return trim(quo), a


def rem(a, q):
    return divide(a, q)[1]


def quotient(a, b):
    x, r = divide(a, b)
    assert not r
    return x


def derivative(a):
    return [i * a[i] for i in range(1, len(a))]


def affine(a, c, d):
    result = []
    for v in reversed(a):
        result = add(mul(result, [c, d]), [v])
    return result


def dot(a, b):
    return sum((x * y for x, y in zip(a, b)), F(0))


def bilinear(a, matrix, b):
    return dot(a, [dot(row, b) for row in matrix])


def rref(matrix, coefficient_width):
    a = [list(map(F, row)) for row in matrix]
    transform = [[F(i == j) for j in range(len(a))] for i in range(len(a))]
    pivots = []
    row = 0
    for col in range(coefficient_width):
        p = next((j for j in range(row, len(a)) if a[j][col]), None)
        if p is None:
            continue
        a[row], a[p] = a[p], a[row]
        transform[row], transform[p] = transform[p], transform[row]
        z = a[row][col]
        a[row] = [v / z for v in a[row]]
        transform[row] = [v / z for v in transform[row]]
        for j in range(len(a)):
            if j == row or not a[j][col]:
                continue
            z = a[j][col]
            a[j] = [v - z * w for v, w in zip(a[j], a[row])]
            transform[j] = [v - z * w for v, w in zip(transform[j], transform[row])]
        pivots.append(col)
        row += 1
        if row == len(a):
            break
    assert all(dot(transform[i], [r[j] for r in matrix]) == a[i][j]
               for i in range(len(a)) for j in range(coefficient_width + 1))
    return a, pivots, transform


result = {
    "source_id": 256,
    "assessment_complete": False,
    "parent_excluded": False,
    "independent_numerical_audit_complete": False,
    "scope": "One complete frozen field leaf, all 22 types, 17 count rows and 253 unordered pair entries",
    "computation_cpu_deadline_seconds_including_import": 1.5,
    "total_cpu_limit_seconds_including_output": 2,
    "linear_programs_run": False,
    "count_vectors_or_graph_sign_assignments_enumerated": False,
    "verified_input_sha256": {},
}

try:
    loaded = {}
    for name, expected in EXPECTED.items():
        raw = (ROOT / name).read_bytes()
        actual = hashlib.sha256(raw).hexdigest()
        assert actual == expected, (name, actual, expected)
        result["verified_input_sha256"][name] = actual
        loaded[name] = json.loads(raw)
    frame = next(c for c in loaded["spectral_number_field_projection_frame.json"]["candidate"] if c["source_id"] == 256)
    audit = next(c for c in loaded["spectral_number_field_projection_frame_audit.json"]["candidate"] if c["source_id"] == 256)
    profile = next(c for c in loaded["spectral_resultant_squareclass_profile.json"]["candidate"] if c["source_id"] == 256)
    ordinary = loaded[frame["ordinary_record_file"]]
    assert frame["complete"] and not frame["excluded"] and audit["audit_complete"]
    assert audit["complete_feasible_class_coverage_verified"] and ordinary["complete"]
    assert len(frame["branch"]) == len(audit["branch"]) == 1
    branch, abranch = frame["branch"][0], audit["branch"][0]
    allowed = branch["allowed_deletion_index"]
    assert len(allowed) == 22 and len(set(allowed)) == 22
    assert allowed == abranch["allowed_deletion_index"] == audit["retained_union_deletion_index"]
    assert branch["old_joint_class_index"] == abranch["old_joint_class_index"] == 0
    assert branch["number_field_class_index"] == abranch["number_field_class_index"] == 0
    assert branch["representative_deletion_index"] == abranch["representative_deletion_index"] == 0
    q = list(map(F, reversed(frame["factor_polynomial_descending"])))
    m = list(map(F, reversed(frame["minimal_polynomial_descending"])))
    assert q == [15506, -5853, 801, -47, 1]
    assert m == mul(mul(mul([5, 1], [-11, 1]), [-13, 1]), q)
    expected_factor = [([1, -13], 2), ([1, -11], 12), (list(reversed(q)), 1)]
    assert [(f["polynomial_descending"], f["multiplicity"]) for f in profile["factor"]] == expected_factor
    assert sum((len(p) - 1) * e for p, e in expected_factor) + 41 == 59
    target_poly = scale(quotient(m, [5, 1]), 41)
    for p, e in expected_factor:
        p = list(reversed(p))
        target_poly = add(target_poly, scale(mul(derivative(p), quotient(m, p)), e))
    ordinary_target = list(reversed(scale(affine(target_poly, 11, 2), F(1, 64))))
    assert ordinary_target == list(map(F, ordinary["target"])) == list(map(F, audit["ordinary_target_rebuilt"]))
    deck = [ordinary["deck"][t] for t in allowed]
    h = {t: scale(affine(list(reversed(Q)), F(-11, 2), F(1, 2)), 64) for t, Q in zip(allowed, deck)}
    beta = {t: list(map(F, branch["beta_ascending"][str(t)])) for t in allowed}
    assert set(map(int, branch["beta_ascending"])) == set(allowed)
    weight = list(map(F, abranch["trace_weight_ascending"]))
    assert rem(mul(weight, derivative(m)), q) == rem(h[0], q)
    for t in allowed:
        assert rem(mul(h[0], mul(beta[t], beta[t])), q) == rem(h[t], q)
        assert any(beta[t])
    power_sum = list(map(F, audit["newton_power_sum"]))
    assert power_sum[:4] == [4, 47, 607, 8441]

    def trace(p):
        r = rem(p, q)
        return dot(r, power_sum[:len(r)])

    mu = [trace([F(0)] * k + weight) for k in range(8)]
    T = [[mu[a + b] for b in range(4)] for a in range(4)]
    T5 = [[mu[a + b + 1] + 5 * mu[a + b] for b in range(4)] for a in range(4)]
    assert T == [list(map(F, row)) for row in branch["trace_form"]]
    Tinv = [list(map(F, row)) for row in branch["trace_form_inverse"]]
    assert [[dot(row, [Tinv[k][j] for k in range(4)]) for j in range(4)] for row in T] == [[F(i == j) for j in range(4)] for i in range(4)]
    coords = [(a, b) for a in range(4) for b in range(a, 4)]
    assert [list(p) for p in coords] == branch["frame_upper_triangle_coordinate"]
    scales = branch["frame_row_scale"]
    frame_columns = [[beta[t][a] * beta[t][b] * s for (a, b), s in zip(coords, scales)] for t in allowed]
    frame_target = [Tinv[a][b] * s for (a, b), s in zip(coords, scales)]
    assert frame_columns == branch["frame_column_by_allowed_index"] and frame_target == branch["frame_target"]
    columns = [list(map(F, Q)) + fc for Q, fc in zip(deck, frame_columns)]
    target = ordinary_target + frame_target
    A = [[column[i] for column in columns] for i in range(17)]
    augmented = [row + [z] for row, z in zip(A, target)]
    rr, pivots, transform = rref(augmented, len(allowed))
    assert all(not row[-1] for row in rr[len(pivots):])
    free = [j for j in range(len(allowed)) if j not in pivots]
    affine_count = {}
    for j in free:
        affine_count[str(allowed[j])] = {"constant": "0", "coefficient_by_free_type": {str(allowed[j]): "1"}}
    for k, j in enumerate(pivots):
        affine_count[str(allowed[j])] = {"constant": str(rr[k][-1]), "coefficient_by_free_type": {str(allowed[f]): str(-rr[k][f]) for f in free if rr[k][f]}}
    witness = {int(t): F(v) for t, v in branch["configuration"]["witness"]}
    assert all(dot(row, [witness.get(t, 0) for t in allowed]) == z for row, z in zip(A, target))
    result.update({
        "complete_old_leaf_coverage_verified": True,
        "allowed_deletion_index": allowed,
        "minimal_polynomial_descending": list(map(int, reversed(m))),
        "selected_factor_descending": list(map(int, reversed(q))),
        "repeated_eigenvalue_multiplicity": {"-5": 41, "11": 12, "13": 2},
        "full_count_matrix": text_matrix(A),
        "full_count_target": list(map(str, target)),
        "row_rank": len(pivots),
        "augmented_row_rank": len(pivots),
        "affine_dimension": len(free),
        "pivot_deletion_index": [allowed[j] for j in pivots],
        "free_deletion_index": [allowed[j] for j in free],
        "rref_augmented_matrix": text_matrix(rr),
        "rref_left_transform": text_matrix(transform),
        "count_affine_expression": affine_count,
        "full_nonnegative_count_space": "Every displayed affine expression is >=0; free variables are the listed free counts and are >=0. Integer count space additionally requires every displayed expression to be integral. No free variable is fixed by the stored witness.",
        "stored_witness_verified": {str(t): str(v) for t, v in witness.items()},
        "trace_form": text_matrix(T),
        "weighted_trace_form_theta_plus_five": text_matrix(T5),
        "trace_moment_0_through_7": list(map(str, mu)),
    })
    diag = {}
    for t, Q in zip(allowed, deck):
        a = F(-Q[-1], 64)
        b = F(2 * sum(Q), 99)
        g = bilinear(beta[t], T5, beta[t])
        assert a >= 0 and b >= 0 and g == 5 - 16 * a - 18 * b
        diag[t] = (a, b, g)
    Z11 = [t for t in allowed if not diag[t][0]]
    Z13 = [t for t in allowed if not diag[t][1]]
    assert Z11 == [40, 182, 550, 682, 1045, 1331, 1351, 1379] and Z13 == [33, 1012]
    pair = []
    incompat = []
    required = []
    for i, t in enumerate(allowed):
        for u in allowed[i:]:
            a, b, _ = diag[t]
            aa, bb, _ = diag[u]
            g = bilinear(beta[t], T5, beta[u])
            sign_result = []
            admissible = []
            for s in [-1, 1]:
                L = (s - g) ** 2 - 256 * a * aa - 324 * b * bb
                bound = 4 * 256 * 324 * a * aa * b * bb
                accept = L <= 0 or L * L <= bound
                sign_result.append({"sign": s, "L": str(L), "squared_rhs": str(bound), "passes_necessary_Cauchy": accept})
                if accept:
                    admissible.append(s)
            row = {"type_pair": [t, u], "G_entry": str(g), "permitted_by_necessary_Cauchy": admissible, "sign_test": sign_result}
            pair.append(row)
            if not admissible:
                incompat.append({"type_pair": [t, u], "consequence": "count <= 1" if t == u else "cannot both occur"})
            if (t in Z11 and u in Z13) or (u in Z11 and t in Z13):
                assert not a * aa and not b * bb
                assert admissible == ([int(g)] if g in [-1, 1] else [])
                required.append(row)
    assert len(pair) == 253 and len(required) == 16
    capacities = {}
    for t, (a, b, g) in diag.items():
        cap = 59
        why = ["total count"]
        bound = None
        if g > 1:
            bound = 4 / (g - 1)
            basic = bound.numerator // bound.denominator
            cap = min(cap, basic, 15)
            why = ["all-ones PSD", "strictly negative Gram off-diagonal and residual rank <= 14"]
        cert = {"P11_diagonal": str(a), "P13_diagonal": str(b), "G_diagonal": str(g), "all_ones_real_count_bound": str(bound) if bound is not None else None, "upper_bound": cap, "reason": why}
        if t in [40, 182]:
            assert not a and b == F(2, 11) and g == F(19, 11)
            cos = {s: (s - g) / (18 * b) for s in [-1, 1]}
            triples = []
            for signs in itertools.product([-1, 1], repeat=3):
                x, y, z = [cos[s] for s in signs]
                det = 1 + 2 * x * y * z - x * x - y * y - z * z
                assert det != 0
                triples.append({"three_Seidel_pair_signs": list(signs), "normalized_Gram_determinant": str(det), "fails_PSD": det < 0, "fails_rank_at_most_2": det != 0})
            cert["rank_two_triple_certificate"] = triples
            cert["normalized_P13_pair_inner_product"] = {str(s): str(c) for s, c in cos.items()}
            cert["upper_bound"] = 2
            cert["reason"].append("every three-vertex P13 Gram determinant is nonzero")
        capacities[str(t)] = cert
    violated = [{"type": t, "witness_count": str(v), "upper_bound": capacities[str(t)]["upper_bound"]} for t, v in witness.items() if v > capacities[str(t)]["upper_bound"]]
    result.update({
        "projector_diagonal_by_type": {str(t): {"P11": str(a), "P13": str(b), "G": str(g)} for t, (a, b, g) in diag.items()},
        "P11_zero_row_type": Z11,
        "P13_zero_row_type": Z13,
        "all_unordered_type_pair": pair,
        "all_pair_count": len(pair),
        "required_zero_residual_pair": required,
        "necessary_pair_incompatibility": incompat,
        "within_type_capacity": capacities,
        "stored_witness_capacity_violation": violated,
        "assessment_complete": True,
        "interpretation": "The complete count-space and necessary projector data are recorded; no feasibility solve or parent exclusion is claimed.",
    })
except Deadline:
    result["incomplete_reason"] = "1.5 process CPU second computation deadline"
except Exception as error:
    result["incomplete_reason"] = repr(error)
finally:
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 2.0 - time.process_time()))
    result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result["cpu_seconds_including_import_before_output"] = time.process_time()
    destination = ROOT / (PREFIX + ".json")
    destination.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"assessment_complete": result["assessment_complete"], "cpu_seconds_including_import_and_json_output": time.process_time(), "result_file": destination.name, "result_sha256": hashlib.sha256(destination.read_bytes()).hexdigest(), "incomplete_reason": result.get("incomplete_reason")}))
