"""One-shot exact source-4 verification; run only after explicit schema approval."""

import resource
import time

resource.setrlimit(resource.RLIMIT_CPU, (1, 1))

import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

WORK_CPU = 0.75
BASE = Path(__file__).resolve().parent
ORDINARY = "spectral_deletion_resume_record/f5685c5c905e8368dbc532cb83a46ae986e2a25907e72e8a9f3ff6c27a23194c.json"
KEY = "f5685c5c905e8368dbc532cb83a46ae986e2a25907e72e8a9f3ff6c27a23194c"
DIGEST = {
    "spectral_exclusion_summary_pair_capacity.json": "d3228d820264c8370eb5a00bf134b0c448b658e61b4dec25e4490ea9f64578c2",
    "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    ORDINARY: "092efd3cb07211340fb97788bd5f5d8a9309951940ef2600bd0e66d7146f2613",
    "spectral_rank_one.json": "52fd633d224993a05f651bb711cf25483e8abbcbc9564b9d8cb354ad6376e53a",
    "spectral_rank_one_audit.json": "b5f670a966dd23ca63183c2bda4c0ce5ec1010a19735ce7bde73cb24a605c2ab",
    "spectral_rank_one_general.json": "81e61946830d3d701c0328512bdc55fa0eae8e313a73f820b21d801e394b2eef",
    "spectral_rank_one_general_audit.json": "0784232fbee6a4dad9382ad1fb031a0ec66aa1231573201a2d78fddcf4d7ac22",
    "spectral_projection_support.json": "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
    "spectral_projection_support_audit.json": "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
}


def guard():
    assert time.process_time() < WORK_CPU, "cumulative process CPU reached 0.75 s"


def load(name):
    data = (BASE / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == DIGEST[name], name
    result = json.loads(data)
    guard()
    return result


def unique(rows, key, value):
    found = [r for r in rows if r[key] == value]
    assert len(found) == 1
    return found[0]


def multiply(a, b):
    """Descending coefficients, independently of the archived producers."""
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def factors(items):
    out = [F(1)]
    for root, multiplicity in items:
        for _ in range(multiplicity):
            out = multiply(out, [1, -root])
    return out


def evaluate(a, x):
    out = F(0)
    for v in a:
        out = out * x + F(v)
    return out


def substitute_q(a, scale=16):
    out = [F(0)]
    for v in a:
        out = multiply(out, [F(1, 2), F(-11, 2)])
        out[-1] += F(v)
    while len(out) > 1 and out[0] == 0:
        out.pop(0)
    return [scale * v for v in out]


def serial(value):
    if isinstance(value, F):
        return value.numerator if value.denominator == 1 else str(value)
    if isinstance(value, dict):
        return {k: serial(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [serial(v) for v in value]
    return value


def main():
    data = {name: load(name) for name in DIGEST}
    summary = data["spectral_exclusion_summary_pair_capacity.json"]
    assert summary["frozen_batch"] == "B24" and summary["summary_complete"]
    parent = unique(summary["candidate"], "source_id", 4)
    assert parent["remain"] and not parent["exclusion_method"]
    assert parent["ordinary_deletion_complete"]
    assert parent["ordinary_record_file"] == ORDINARY
    assert parent["ordinary_record_sha256"] == DIGEST[ORDINARY]
    assert parent["spectrum_key"] == KEY
    raw = data["spectral_general_enum.json"]
    assert raw["complete"] and raw["polynomial_count"] == 1718
    raw_f = raw["polynomial"][3]["coefficient"]
    record = data[ORDINARY]
    assert record["complete"] and record["deck_size"] == len(record["deck"]) == 49
    assert raw_f == parent["F_coefficient_descending"] == record["F_coefficient"]
    assert hashlib.sha256(json.dumps(raw_f, separators=(",", ":")).encode()).hexdigest() == KEY

    integer = unique(data["spectral_rank_one.json"]["candidate"], "general_source_id", 4)
    general = unique(data["spectral_rank_one_general.json"]["candidate"], "source_id", 4)
    support = unique(data["spectral_projection_support.json"]["candidate"], "source_id", 4)
    assert data["spectral_rank_one.json"]["assessment_complete"]
    assert data["spectral_rank_one_general.json"]["assessment_complete"]
    assert integer["integer_spectrum_id"] == 28
    assert integer["joint_class"] == general["joint_class"]
    assert general["record_file"] == support["ordinary_record_file"] == ORDINARY
    assert general["record_sha256"] == support["ordinary_record_sha256"] == DIGEST[ORDINARY]
    assert general["simple_integer_eigenvalue"] == [18]
    assert general["rationally_feasible_joint_class_index"] == [0, 1]
    assert len(general["joint_class"]) == 3 and support["complete"]
    assert support["projection_branch_count"] == 2 and not support["parent_excluded"]

    for stem, selection_key, selection_value in [
        ("spectral_rank_one", "integer_spectrum_id", 28),
        ("spectral_rank_one_general", "source_id", 4),
    ]:
        audit = data[stem + "_audit.json"]
        assert audit["audit_complete"]
        assert audit["artifact_sha256"][stem + ".json"] == DIGEST[stem + ".json"]
        row = unique(audit["candidate"], selection_key, selection_value)
        assert row["joint_branch_count"] == 3 and not row["excluded"]
    audit = data["spectral_projection_support_audit.json"]
    assert audit["audit_complete"] and audit["source_sha256"] == DIGEST["spectral_projection_support.json"]
    assert audit["branch_source_coverage_and_ordinary_index_binding_checked"]
    assert unique(audit["candidate"], "source_id", 4)["audit"] == "pass"

    retained = []
    for case_index, case in enumerate(support["case"]):
        if case["family"] == "ordinary":
            continue
        assert case["family"] == "rank_one"
        assert case["source_file"] == "spectral_rank_one_general.json"
        j = case["joint_class_index"]
        assert j in [0, 1]
        assert case["allowed_deletion_index"] == general["joint_class"][j]["allowed_deletion_index"]
        if not case["excluded"]:
            retained.append((case_index, j))
    assert retained == [(1, 0)]
    assert [c["joint_class_index"] for c in support["case"] if c["family"] != "ordinary"] == [0, 1]
    allowed = general["joint_class"][0]["allowed_deletion_index"]
    assert allowed == [3, 4, 13, 20, 28, 43]
    assert general["joint_class"][0]["squarefree_class_by_simple_eigenvalue"] == [7]

    factor_x = [(-5, 41), (9, 2), (11, 13), (13, 2), (18, 1)]
    chi = factors(factor_x)
    minimal = factors([(root, 1) for root, _ in factor_x])
    assert minimal == list(map(F, general["minimal_polynomial_descending"]))
    expected_f = multiply([2, -7], factors([(0, 12), (-1, 2), (1, 2)]))
    assert expected_f == list(map(F, raw_f))
    raw_chi = multiply(factors([(-5, 41), (11, 1)]), substitute_q(raw_f, 2**16))
    assert raw_chi == chi
    factor_t = [(F(-8), 41), (F(-1), 2), (F(0), 13), (F(1), 2), (F(7, 2), 1)]
    squarefree_t = factors([(r, 1) for r, _ in factor_t])
    assert squarefree_t == list(map(F, record["squarefree"]))
    target = [F(0)] * 5
    for root, multiplicity in factor_t:
        term = factors([(r, 1) for r, _ in factor_t if r != root])
        target = [a + multiplicity * b for a, b in zip(target, term)]
    assert target == record["target"] == [59, -59, -531, 77, 364]
    projector11 = factors([(root, 1) for root, _ in factor_x if root != 11])
    assert evaluate(projector11, 11) == 448
    projector18 = factors([(root, 1) for root, _ in factor_x if root != 18])
    assert evaluate(projector18, 18) == 7245
    rows = []
    cd = [(0, 7), (1, 0), (2, 0), (2, 7), (4, 0), (7, 0)]
    weights = [3, 1, 3, 5, 5, 7]
    for index, (c, d), weight in zip(allowed, cd, weights):
        q = record["deck"][index]
        assert q == [1, -1, -9, c, d]
        h = substitute_q(q)
        diag18 = evaluate(h, 18)
        assert diag18 == general["root"][0]["diagonal"][index] == 7 * weight * weight
        diag11 = evaluate(h, 11) / 448
        assert diag11 == F(d, 28) and diag11 in [0, F(1, 4)]
        rows.append({"deletion_index": index, "Q_coefficient_descending": q,
                     "h_x_coefficient_descending": h, "rank_one18_diagonal": diag18,
                     "weight18": weight, "projector11_diagonal": diag11})
    f11 = unique(support["factor"], "factor_x_descending", [1, -11])
    assert f11["rank"] == 13 and f11["projection_diagonal_denominator"] == 28
    assert f11["projection_diagonal_functional"] == [0, 0, 0, 0, 1]
    surviving_support = support["case"][1]["factor_support"]
    f11_index = support["factor"].index(f11)
    retained_support11 = unique(surviving_support, "factor_index", f11_index)
    assert retained_support11["forced_support_count"] == 52
    assert retained_support11["remaining_integer_support"] == [52]

    # Inherit the two rejected branches; inspect identities, not their old mathematics.
    j1 = general["joint_class"][1]
    assert j1["squarefree_class_by_simple_eigenvalue"] == [15]
    assert j1["allowed_deletion_index"] == [0, 12, 22, 45]
    rejected_support13 = unique(support["case"][2]["factor_support"], "factor_index", 1)
    assert support["factor"][1]["factor_x_descending"] == [1, -13]
    assert rejected_support13["trace_support_interval"] == [18, 18]
    assert rejected_support13["remaining_integer_support"] == []
    assert rejected_support13["excluded"]
    j2 = general["joint_class"][2]
    assert j2["squarefree_class_by_simple_eigenvalue"] == [23]
    assert j2["allowed_deletion_index"] == [5, 30]
    certificate = j2["configuration"]["certificate"]
    assert certificate == [2, 0, 0, 1, -3]
    assert j2["configuration"]["status"] == "infeasible"
    assert j2["configuration"]["margin"] == -897

    support_count = target[-1] / 7
    zero_count = target[0] - support_count
    rank_limit = 1 + 2 + 2
    gram_trace = 5 * zero_count
    gram_squared_trace = 25 * zero_count + zero_count * (zero_count - 1)
    gap = gram_trace**2 - rank_limit * gram_squared_trace
    assert support_count == 52 and zero_count == 7 and gap == 140
    assert gram_trace**2 / gram_squared_trace == F(175, 31) > rank_limit
    guard()
    result = {
        "format_version": 1, "source_id": 4, "scope": "source4-only", "complete": True,
        "parent_excluded": True, "input_sha256": DIGEST,
        "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "identity": {"spectrum_key": KEY, "ordinary_record_file": ORDINARY,
                     "ordinary_record_sha256": DIGEST[ORDINARY], "integer_spectrum_id": 28,
                     "general_joint_class_count": 3, "general_retained_joint_class_index": [0, 1],
                     "support_retained_case_index": [1], "support_retained_joint_class_index": [0],
                     "allowed_deletion_index": allowed},
        "spectrum": {"factor_x": factor_x, "F_coefficient_descending": raw_f,
                     "chi_x_coefficient_descending": chi, "minimal_x_coefficient_descending": minimal},
        "deletion": {"Q_target": target, "type": rows},
        "obstruction": {"projector11_rank": 13, "projector11_denominator": 448,
                        "projector11_polynomial_descending": projector11,
                        "positive_diagonal": F(1, 4), "support_count": support_count,
                        "zero_count": zero_count, "remaining_gram_rank_bound": rank_limit,
                        "gram_trace": gram_trace, "gram_squared_trace": gram_squared_trace,
                        "rank_bound": F(175, 31), "integer_gap": gap},
        "prior_rejected_branch": [
            {"joint_class_index": 1, "support_case_index": 2, "squarefree_class": 15,
             "allowed_deletion_index": [0, 12, 22, 45], "eigenvalue": 13,
             "forced_support": 18, "square_trace_gap": 32},
            {"joint_class_index": 2, "squarefree_class": 23, "allowed_deletion_index": [5, 30],
             "certificate": certificate, "margin": -897}],
        "audit_status": "pending-independent", "no_solver_kernel_or_sign_search": True,
        "budget": {"hard_cpu_seconds": 1, "work_cpu_seconds": WORK_CPU,
                   "cumulative_cpu_includes_imports": True, "work_guard_after_output": True},
        "cumulative_cpu_before_output": time.process_time(),
    }
    payload = json.dumps(serial(result), ensure_ascii=False, indent=2) + "\n"
    guard()
    output = BASE / "spectral_integer_source4_preflight.json"
    with output.open("x") as stream:
        stream.write(payload)
    guard()
    print(json.dumps({"source_id": 4, "parent_excluded": True,
                      "cumulative_cpu_after_output": time.process_time()}))
    guard()


if __name__ == "__main__":
    main()
