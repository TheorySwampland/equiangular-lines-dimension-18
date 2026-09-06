"""One bounded exact source-129 count and projector-capacity certificate."""

import resource
import signal
import time

resource.setrlimit(resource.RLIMIT_CPU, (1, 1))


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


signal.signal(signal.SIGPROF, expire)

import hashlib
import json
from fractions import Fraction as F
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = Path(__file__).with_suffix(".json")
PREFIX = "spectral_quadratic_field_extension"
FIXED = {
    "spectral_quadratic_field_pair_preflight_theory_audit.md": "1df068e67039d664262e705fff8f9bbe6369f61b7652370f308e333d0aef78df",
    PREFIX + ".py": "f2245c3cfd8801864eebe4537e806db4f0f22851345ad914d30732c28a462388",
    PREFIX + "_profile.py": "81eb8daaeb9faf8e1c1de14659b23976ff5dd1e34a73270e1262132e34ca8d73",
    PREFIX + "_profile.json": "1afc7ca358bcd83ae3dc73374e45a2d21b17003079f6eedb7a376f504c91ee9f",
    PREFIX + "_frame.py": "082623572b51352355cf6e8cc9b07baded96291f69283a9085dd0b7f8348d998",
    PREFIX + "_frame.json": "75a2a64284b1c0cf9ae843a49cadda540d37d9374cd75bfd22ab6a122a589c27",
    PREFIX + "_audit.py": "f082b0b6add1bf69ab42b102ed97c94e053ae8a8ea3b3e096900d7e89b1eea26",
    PREFIX + "_audit.json": "c077025c268a466e7c3a3a049b8bceb14b0b1e63cb0c1490f28caaee7b113747",
    "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    "spectral_rank_one_odd.json": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
    "spectral_deletion_resume_record/e6ebdfce8059b99a601c45a0231f435fea5177de90c1bad5788ee0c44b2b9162.json": "4f4b54c9b510617469296d5f73cb4b2dcd958b92eb182b95b78a38907ccc3afb",
}
result = {
    "scope": "B24 source129 sole surviving quadratic leaf; four original types, six full coefficient rows, all nine occurring pair types and 28 local sign cases",
    "source_id": 129, "assessment_complete": False, "independent_audit_complete": False,
    "budget_whole_process_cpu_seconds": 1, "working_cpu_deadline_seconds_including_import": 0.75,
    "input_sha256": {}, "failure": None,
    "new_square_decisions_run": False, "linear_programs_run": False,
    "integer_or_polynomial_factorization_run": False, "sign_assignment_search_run": False,
    "other_parent_arithmetic_run": False,
}


def encode(value):
    if isinstance(value, F):
        return str(value)
    if isinstance(value, dict):
        return {str(k): encode(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [encode(v) for v in value]
    return value


def trim(poly):
    poly = list(map(F, poly))
    while len(poly) > 1 and not poly[-1]:
        poly.pop()
    return poly


def add(a, b):
    return trim([(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)
                 for i in range(max(len(a), len(b)))])


def mul(a, b):
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return trim(out)


def divide(a, b):
    a, b = trim(a), trim(b)
    out = [F(0)] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b) and any(a):
        j, v = len(a) - len(b), a[-1] / b[-1]
        out[j] = v
        a = add(a, [F(0)] * j + [-v * z for z in b])
    return trim(out), trim(a)


def derivative(a):
    return [i * a[i] for i in range(1, len(a))]


def evaluate(poly, x):
    out = F(0)
    for c in reversed(poly):
        out = out * x + c
    return out


def substitute(poly, a, b):
    out = [F(0)]
    for c in reversed(poly):
        out = add(mul(out, [a, b]), [c])
    return out


def h_from_column(column):
    degree = len(column) - 1
    return [v * 2 ** degree for v in substitute(list(map(F, column[::-1])), F(-11, 2), F(1, 2))]


Q = [F(118), F(-23), F(1)]


def field(poly):
    _, r = divide(poly, Q)
    return tuple(r + [F(0)] * (2 - len(r)))


def fm(a, b):
    return field(mul(a, b))


def conjugate(a):
    return a[0] + 23 * a[1], -a[1]


def norm(a):
    value = fm(a, conjugate(a))
    assert value[1] == 0
    return value[0]


def inverse(a):
    value = norm(a)
    assert value
    return tuple(v / value for v in conjugate(a))


def trace(a):
    return 2 * a[0] + 23 * a[1]


def mm(a, b):
    return [[sum(x * y for x, y in zip(row, column)) for column in zip(*b)] for row in a]


def reduction(a, b):
    rows, cols = len(a), len(a[0])
    work = [[F(x) for x in a[i]] + [F(b[i])] + [F(i == j) for j in range(rows)] for i in range(rows)]
    pivots = []
    for j in range(cols + 1):
        pivot = next((i for i in range(len(pivots), rows) if work[i][j]), None)
        if pivot is None:
            continue
        r = len(pivots)
        work[r], work[pivot] = work[pivot], work[r]
        value = work[r][j]
        work[r] = [x / value for x in work[r]]
        for i in range(rows):
            if i != r:
                value = work[i][j]
                work[i] = [x - value * y for x, y in zip(work[i], work[r])]
        pivots.append(j)
    return work, pivots


def candidate(data):
    rows = data["candidate"] if isinstance(data, dict) else data
    found = [row for row in rows if row["source_id"] == 129]
    assert len(found) == 1
    return found[0]


def run():
    loaded = {}
    for name, expected in FIXED.items():
        raw = (WORK / name).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == expected, name
        result["input_sha256"][name] = expected
        if name.endswith(".json"):
            loaded[name] = json.loads(raw)
    profile = loaded[PREFIX + "_profile.json"]
    frame = loaded[PREFIX + "_frame.json"]
    audit = loaded[PREFIX + "_audit.json"]
    for source in (profile, frame):
        assert source["assessment_complete"] and source["failure"] is None and not source["pending_source_id"]
    assert all(audit[k] for k in ("audit_complete", "profile_audit_complete", "frame_audit_complete", "all_selected_parents_audited"))
    assert audit["failure"] is None and not audit["pending_source_id"]
    assert audit["artifact_sha256"] == {name: FIXED[name] for name in (PREFIX + "_profile.json", PREFIX + "_frame.json")}
    assert audit["auditor_sha256"] == FIXED[PREFIX + "_audit.py"]
    assert profile["producer_sha256"] == FIXED[PREFIX + "_profile.py"]
    assert frame["producer_sha256"] == FIXED[PREFIX + "_frame.py"]
    meta = candidate(loaded["spectral_resultant_squareclass_profile.json"])
    pp, pf, pa = map(candidate, (profile, frame, audit))
    assert pp["complete"] and pf["complete"] and pa["profile_audit"] == pa["frame_audit"] == "pass"
    assert not pf["excluded"] and not pa["excluded"]
    assert len(pf["branch"]) == len(pp["branch"]) == len(pa["verified_inherited_branch"]) == 1
    branch, pb = pf["branch"][0], pp["branch"][0]
    identity = branch["inherited_projection_identity"]
    expected_identity = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one",
                         "source_file": "spectral_rank_one_odd.json", "source_sha256": FIXED["spectral_rank_one_odd.json"],
                         "projection_joint_class_index": 1}
    assert identity == expected_identity
    assert all(pb[k] == v for k, v in identity.items())
    assert len(branch["leaf"]) == pa["verified_joint_leaf_count"] == 17
    actual_identities = [{"inherited_projection_identity": identity,
                          "joint_leaf_index": l["joint_leaf_index"], "field_class_index_by_factor": l["field_class_index_by_factor"],
                          "allowed_deletion_index": l["allowed_deletion_index"],
                          "configuration_status": l["configuration"]["status"]} for l in branch["leaf"]]
    assert actual_identities == pa["verified_leaf_identity"]
    retained = [l for l in branch["leaf"] if l["configuration"]["status"] == "rationally feasible"]
    assert len(retained) == 1
    leaf = retained[0]
    indices = [2, 7, 41, 60]
    assert leaf["joint_leaf_index"] == 1 and leaf["field_class_index_by_factor"] == [1]
    assert leaf["allowed_deletion_index"] == pf["retained_union_deletion_index"] == pa["retained_union_deletion_index"] == indices
    result["inherited_leaf_identity"] = actual_identities[1]
    result["complete_incoming_parent_coverage_bound"] = True
    ordinary_name = pp["ordinary_record_file"]
    ordinary = loaded[ordinary_name]
    old = candidate(loaded[identity["source_file"]])
    assert ordinary["complete"] and len(ordinary["deck"]) == 67
    assert old["record_file"] == ordinary_name == pf["ordinary_record_file"] == meta["ordinary_record_file"]
    assert old["record_sha256"] == pp["ordinary_record_sha256"] == pf["ordinary_record_sha256"] == FIXED[ordinary_name]
    assert old["joint_class"][1]["allowed_deletion_index"] == pb["allowed_deletion_index"] == branch["before_field_allowed_deletion_index"]
    assert profile["input_sha256"]["spectral_resultant_squareclass_profile.json"] == FIXED["spectral_resultant_squareclass_profile.json"]
    assert [(f["polynomial_descending"], f["multiplicity"]) for f in meta["factor"]] == [([1, -17], 1), ([1, -11], 15), ([1, -23, 118], 1)]
    factors = [([F(5), F(1)], 41)] + [(list(map(F, f["polynomial_descending"][::-1])), f["multiplicity"]) for f in meta["factor"]]
    m = [F(1)]
    for factor, multiplicity in factors:
        m = mul(m, factor)
    assert m[::-1] == list(map(F, meta["minimal_polynomial_descending"])) == list(map(F, pp["minimal_polynomial_descending"]))
    original_target = [F(0)]
    for factor, multiplicity in factors:
        quotient, rem = divide(m, factor)
        assert rem == [0]
        original_target = add(original_target, [multiplicity * x for x in mul(quotient, derivative(factor))])
    rebuilt_target = [x / 16 for x in substitute(original_target, F(11), F(2))][::-1]
    assert rebuilt_target == list(map(F, ordinary["target"])) == [F(59), F(-59), F(-590), F(332), F(1260)]
    cols = [list(map(F, ordinary["deck"][i])) for i in indices]
    h = [h_from_column(c) for c in cols]
    betas = [tuple(map(F, leaf["factor_frame"][0]["beta_ascending"][str(i)])) for i in indices]
    assert betas == [(1, 0), (13, -1), (15, -1), (17, -1)]
    md = derivative(m)
    w = fm(field(h[0]), inverse(field(md)))
    assert w == (F(-142, 17157), F(47, 34314))
    part = pb["factor_partition"][0]
    assert part["class"][1]["representative_deletion_index"] == 2
    assert part["class"][1]["allowed_deletion_index"] == indices
    assert field(md) == tuple(map(F, part["minimal_derivative_mod_factor_ascending"]))
    for i, hi, beta in zip(indices, h, betas):
        assert field(hi) == tuple(map(F, part["h_mod_factor_ascending"][str(i)]))
        assert fm(field(h[0]), fm(beta, beta)) == field(hi)
        assert fm(w, fm(beta, beta)) == tuple(map(F, part["projection_weight_ascending"][str(i)]))
    norms = [norm(beta) for beta in betas]
    assert norms == [1, -12, -2, 16]
    full_cols = [col + [nr] for col, nr in zip(cols, norms)]
    target = rebuilt_target + [F(0)]
    assert full_cols == [list(map(F, c)) for c in leaf["full_column_by_allowed_index"]]
    assert target == list(map(F, leaf["full_target"]))
    a = [list(row) for row in zip(*full_cols)]
    reduced, pivots = reduction(a, target)
    assert pivots == [0, 1, 2, 3]
    multipliers = [row[5:] for row in reduced[:4]]
    count = [row[4] for row in reduced[:4]]
    assert count == list(map(F, [50, 5, 3, 1]))
    assert leaf["configuration"]["witness"] == [[i, int(n)] for i, n in zip(indices, count)]
    assert mm(multipliers, a) == [[F(i == j) for j in range(4)] for i in range(4)]
    assert [sum(x * y for x, y in zip(row, target)) for row in multipliers] == count
    ordinary_a = a[:5]
    ordinary_reduced, ordinary_pivots = reduction(ordinary_a, rebuilt_target)
    assert len(ordinary_pivots) == 3 and all(p < 4 for p in ordinary_pivots)
    base = list(map(F, [49, F(23, 4), F(17, 4), 0]))
    direction = list(map(F, [1, F(-3, 4), F(-5, 4), 1]))
    assert [sum(x * y for x, y in zip(row, base)) for row in ordinary_a] == rebuilt_target
    assert all(sum(x * y for x, y in zip(row, direction)) == 0 for row in ordinary_a)
    assert sum(x * y for x, y in zip(norms, base)) == F(-57, 2)
    assert sum(x * y for x, y in zip(norms, direction)) == F(57, 2)
    result["count_system"] = {"allowed_deletion_index": indices, "full_column_by_allowed_index": full_cols,
                              "full_target": target, "ordinary_rank": 3, "coefficient_rank": 4, "augmented_rank": 4,
                              "ordinary_affine_base": base, "ordinary_affine_direction": direction,
                              "parameter": "n60", "norm_row_affine_constant": F(-57, 2), "norm_row_affine_slope": F(57, 2),
                              "unique_count": count, "row_multiplier_by_type": multipliers,
                              "type7_count_row_multiplier": multipliers[1], "type7_forced_count": count[1]}
    powers = [(F(1), F(0))]
    for j in range(3):
        powers.append(fm(powers[-1], (F(0), F(1))))
    moments = [trace(fm(w, power)) for power in powers]
    trace_matrix = [[moments[i + j] for j in range(2)] for i in range(2)]
    gram = [[sum(n * beta[i] * beta[j] for n, beta in zip(count, betas)) for j in range(2)] for i in range(2)]
    assert mm(trace_matrix, gram) == [[F(1), F(0)], [F(0), F(1)]]
    weighted = [[moments[i + j + 1] + 5 * moments[i + j] for j in range(2)] for i in range(2)]
    assert weighted == [[F(2, 7), F(29, 7)], [F(29, 7), F(431, 7)]]
    kernel_q = mm(mm(betas, trace_matrix), list(zip(*betas)))
    kernel_c = mm(mm(betas, weighted), list(zip(*betas)))
    root = old["root"][0]
    assert old["simple_integer_eigenvalue"] == [17] and root["eigenvalue"] == 17
    normalization = evaluate(md, F(17))
    numerators = [evaluate(hi, F(17)) for hi in h]
    assert normalization == root["minimal_polynomial_derivative"] == root["positive_rank_one_trace"] == 2112
    assert numerators == [F(root["diagonal"][i]) for i in indices] == [32, 0, 128, 128]
    rational_diagonal = [v / normalization for v in numerators]
    amplitude = [1, 0, 2, 2]
    assert rational_diagonal == [F(k * k, 66) for k in amplitude]
    p11 = [(5 - kernel_c[i][i] - 22 * rational_diagonal[i]) / 16 for i in range(4)]
    pminus5 = [1 - kernel_q[i][i] - rational_diagonal[i] - p11[i] for i in range(4)]
    assert p11 == [F(23, 84), F(5, 28), F(11, 84), F(1, 42)]
    assert p11 == [evaluate(hi, F(11)) / evaluate(md, F(11)) for hi in h]
    assert pminus5 == [evaluate(hi, F(-5)) / evaluate(md, F(-5)) for hi in h]
    for diagonal, multiplicity in ((rational_diagonal, 1), (p11, 15), (pminus5, 41), ([kernel_q[i][i] for i in range(4)], 2)):
        assert all(v >= 0 for v in diagonal)
        assert sum(n * v for n, v in zip(count, diagonal)) == multiplicity
    result["projector"] = {"full_minimal_polynomial_descending": m[::-1],
                           "characteristic_factor": [{"polynomial_descending": f[::-1], "multiplicity": n} for f, n in factors],
                           "h_polynomial_ascending_by_type": h, "quadratic_factor_descending": Q[::-1],
                           "beta_ascending_by_type": betas, "reference_weight_ascending": w,
                           "trace_matrix": trace_matrix, "count_gram_matrix": gram,
                           "weighted_trace_matrix": weighted, "quadratic_projector_type_kernel": kernel_q,
                           "weighted_quadratic_type_kernel": kernel_c,
                           "rational17_unnormalized_diagonal": numerators, "rational17_normalization": normalization,
                           "rational17_amplitude_numerator": amplitude, "rational17_amplitude_squared_denominator": 66,
                           "rational17_diagonal": rational_diagonal, "eleven_diagonal": p11, "minus5_diagonal": pminus5,
                           "common_quadratic_coordinate_switch": "One rational sign per coordinate, shared at both embeddings; beta is then fixed by type",
                           "rational17_coordinate_sign": "Independent sigma_v for every nonzero coordinate, including coordinates of the same type",
                           "rational17_zero_row_type": [indices[i] for i, d in enumerate(rational_diagonal) if d == 0]}
    pairs = []
    for i in range(4):
        for j in range(i, 4):
            if i == j and count[i] < 2:
                continue
            cases = []
            for s in (-1, 1):
                for tau in ((-1, 1) if amplitude[i] * amplitude[j] else (0,)):
                    r17 = F(tau * amplitude[i] * amplitude[j], 66)
                    e11 = (s - kernel_c[i][j] - 22 * r17) / 16
                    eminus5 = -kernel_q[i][j] - r17 - e11
                    d11 = p11[i] * p11[j] - e11 * e11
                    dm5 = pminus5[i] * pminus5[j] - eminus5 * eminus5
                    cases.append({"seidel_entry": s, "rational_sign_product": tau if tau else None,
                                  "rational17_off_diagonal": r17, "eleven_off_diagonal": e11,
                                  "minus5_off_diagonal": eminus5, "eleven_two_by_two_determinant": d11,
                                  "minus5_two_by_two_determinant": dm5,
                                  "passes_both_projector_pair_bounds": d11 >= 0 and dm5 >= 0})
            pairs.append({"type_pair": [indices[i], indices[j]], "case": cases})
    assert len(pairs) == 9 and sum(len(p["case"]) for p in pairs) == 28
    result["local_pair"] = pairs
    result["local_pair_count"] = 9
    result["local_sign_case_count"] = 28
    k = count[1]
    diag_scaled = 16 * p11[1]
    max_off_scaled = 1 - kernel_c[1][1]
    upper = k * diag_scaled + k * (k - 1) * max_off_scaled
    assert rational_diagonal[1] == 0 and kernel_c[1][1] == F(15, 7)
    assert diag_scaled == F(20, 7) and max_off_scaled == F(-8, 7)
    assert upper == 4 * k * (7 - 2 * k) / 7 == F(-60, 7) < 0
    decisive = next(p for p in pairs if p["type_pair"] == [7, 7])
    assert [c["seidel_entry"] for c in decisive["case"] if c["passes_both_projector_pair_bounds"]] == [1]
    result["capacity_certificate"] = {"type_index": 7, "forced_count": k,
                                      "rational17_zero_diagonal_and_row": True,
                                      "weighted_quadratic_diagonal": kernel_c[1][1],
                                      "scaled_eleven_diagonal": diag_scaled,
                                      "scaled_eleven_off_diagonal_upper_bound": max_off_scaled,
                                      "integer_capacity": 3, "forced_count_exceeds_capacity": True,
                                      "all_ones_scaled_quadratic_form_upper_bound": upper,
                                      "all_ones_unscaled_quadratic_form_upper_bound": upper / 16,
                                      "bound_formula": "4*n7*(7-2*n7)/7 for 16*P11; positivity requires n7<=7/2"}
    result["retained_leaf_contradiction_verified"] = True
    result["parent_exclusion_follows_conditional_on_independent_audit"] = True
    result["assessment_complete"] = True


if __name__ == "__main__":
    assert not OUTPUT.exists(), "One new numerical pass only; frozen output cannot be overwritten"
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.75 - time.process_time()))
    try:
        run()
    except BudgetExpired:
        result["failure"] = "Whole-process working CPU limit expired"
    except Exception as exc:
        result["failure"] = type(exc).__name__ + ": " + str(exc)
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        result["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
        OUTPUT.write_text(json.dumps(encode(result), indent=2) + "\n")
        print(json.dumps({"assessment_complete": result["assessment_complete"], "failure": result["failure"],
                          "elapsed_cpu_seconds_including_import_before_output": result["elapsed_cpu_seconds_including_import_before_output"],
                          "elapsed_cpu_seconds_including_import_and_output": time.process_time(),
                          "producer_sha256": result["producer_sha256"]}, indent=2))
