"""One two-CPU-second exact classification pilot on the 12 frozen R2 parents."""

import resource
import signal
import time

CPU_LIMIT = 2.0
WORK_LIMIT = 1.75
resource.setrlimit(resource.RLIMIT_CPU, (2, 2))


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


signal.signal(signal.SIGPROF, expire)

import hashlib
import json
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from spectral_quadratic_field import (
    divide, full_target, integer_horner, multiply, norm, record,
    remainder, square_decision, trace,
)


WORK = Path(__file__).resolve().parent
OUTPUT = Path(__file__).with_suffix(".json")
SELECTED = [12, 13, 16, 19, 25, 27, 259, 334, 891, 968, 1105, 1190]
FIXED = {
    "spectral_exclusion_summary_frame_extension.json": "76e9e1079373d5d6e14219e0bcc02f9767920d3ceb5fedefa0ce09f64f137c12",
    "spectral_exclusion_summary_frame_extension_audit.json": "5bee537c724d645036be2c9064010d54752a01be45b6222ba2a17217e653c60b",
    "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    "spectral_resultant_squareclass_profile_audit.json": "6849ac7fd8edaa4ef09ebc785a50592ce1e0fbf09714ca74f8cd53961c8711d9",
    "spectral_projection_support.json": "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
    "spectral_projection_support_audit.json": "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
}
result = {
    "scope": "B22 exact quadratic field classification of only the 12 final-B21 rank-two survivors and their 13 simple quadratic factors",
    "assessment_complete": False, "independent_audit_complete": False,
    "selected_source_id": SELECTED, "candidate": [], "input_sha256": {},
    "active_source_id": None, "failure": None,
    "budget_whole_process_cpu_seconds": CPU_LIMIT,
    "working_cpu_deadline_seconds_including_import": WORK_LIMIT,
    "new_square_decisions_run": True, "integer_or_polynomial_factorization_run": False,
    "linear_programs_run": False, "parent_exclusions_decided": False,
    "uses_parent_union_as_feasibility_domain": False,
    "combines_alternative_branches": False,
    "inherited_assumption": "Supplied irreducibility, multiplicity, interlacing and preceding branch exclusions are inherited through the final frozen B21 and support audits",
}
raw = {}


def read(name, expected=None):
    if name not in raw:
        raw[name] = (WORK / name).read_bytes()
    sha = hashlib.sha256(raw[name]).hexdigest()
    if expected is not None:
        assert sha == expected, name
    result["input_sha256"][name] = sha
    return json.loads(raw[name]) if name.endswith(".json") else raw[name]


def run():
    for name, expected in FIXED.items():
        read(name, expected)
    baseline = read("spectral_exclusion_summary_frame_extension.json")
    baseline_audit = read("spectral_exclusion_summary_frame_extension_audit.json")
    profile = read("spectral_resultant_squareclass_profile.json")
    profile_audit = read("spectral_resultant_squareclass_profile_audit.json")
    support = read("spectral_projection_support.json")
    support_audit = read("spectral_projection_support_audit.json")
    assert baseline["summary_complete"] and baseline["frozen_batch"] == "B21" and baseline["remaining_count"] == 54
    assert baseline_audit["audit_complete"] and baseline_audit["freeze_recommended"]
    assert baseline_audit["artifact_sha256"]["spectral_exclusion_summary_frame_extension.json"] == FIXED["spectral_exclusion_summary_frame_extension.json"]
    assert baseline_audit["remaining_source_id"] == baseline["remaining_source_id"]
    assert baseline_audit["input_sha256"] == baseline["input_sha256"]
    assert profile_audit["audit_complete"] and profile["factor_profile_complete"]
    assert profile_audit["artifact_sha256"]["spectral_resultant_squareclass_profile.json"] == FIXED["spectral_resultant_squareclass_profile.json"]
    assert support["complete"] and support_audit["audit_complete"] and support_audit["failure"] is None
    assert support_audit["source_sha256"] == FIXED["spectral_projection_support.json"]
    assert support_audit["verified_input_sha256"] == support["input_sha256"]
    assert support_audit["branch_source_coverage_and_ordinary_index_binding_checked"]
    for name, sha in FIXED.items():
        if name not in ("spectral_exclusion_summary_frame_extension.json", "spectral_exclusion_summary_frame_extension_audit.json"):
            assert baseline["input_sha256"][name] == sha
    metadata = {r["source_id"]: r for r in profile["candidate"]}
    support_rows = {r["source_id"]: r for r in support["candidate"]}
    support_audited = {r["source_id"]: r for r in support_audit["candidate"]}
    baseline_rows = {r["source_id"]: r for r in baseline["candidate"]}
    derived = [i for i in baseline["remaining_source_id"]
               if metadata[i]["has_simple_quadratic_factor"] and not metadata[i]["has_simple_integer_root"]]
    assert derived == SELECTED and all(not metadata[i]["has_simple_factor_of_degree_at_least_three"] for i in derived)
    read("spectral_quadratic_field.py")
    result["helper_sha256"] = result["input_sha256"]["spectral_quadratic_field.py"]
    for sid in SELECTED:
        result["active_source_id"] = sid
        started = time.process_time()
        meta, sup = metadata[sid], support_rows[sid]
        assert sup["complete"] and not sup["parent_excluded"] and not sup["ordinary_support_excluded"]
        assert support_audited[sid]["audit"] == "pass"
        ordinary_name, ordinary_sha = meta["ordinary_record_file"], meta["ordinary_record_sha256"]
        assert (ordinary_name, ordinary_sha) == (sup["ordinary_record_file"], sup["ordinary_record_sha256"])
        assert (ordinary_name, ordinary_sha) == (baseline_rows[sid]["ordinary_record_file"], baseline_rows[sid]["ordinary_record_sha256"])
        assert baseline["input_sha256"][ordinary_name] == support["input_sha256"][ordinary_name] == ordinary_sha
        ordinary = read(ordinary_name, ordinary_sha)
        assert ordinary["complete"] and len(ordinary["deck"]) == meta["deletion_deck_size"] == ordinary["deck_size"]
        m, target = full_target(meta)
        e = len(m) - 1
        deck = ordinary["deck"]
        assert ordinary["distinct_eigenvalue_count"] == e
        assert list(map(F, ordinary["target"])) == target
        assert all(len(c) == e and all(type(v) is int for v in c) for c in deck)
        assert all(c[0] == 1 and c[1] == deck[0][1] and c[2] == deck[0][2] for c in deck)
        assert target[0] == 59 and target[1] == 59 * deck[0][1] and target[2] == 59 * deck[0][2]
        assert sup["case"][0]["family"] == "ordinary" and sup["case"][0]["allowed_deletion_index"] == list(range(len(deck)))
        row = {"source_id": sid, "complete": False, "ordinary_record_file": ordinary_name,
               "ordinary_record_sha256": ordinary_sha, "ordinary_deck_size": len(deck),
               "minimal_polynomial_descending": m[::-1], "rebuilt_full_target_descending": record(target),
               "first_three_ordinary_rows_universal_verified": True,
               "quadratic_factor": [], "branch": [], "support_rejected_branch": []}
        factors = [(j, f) for j, f in enumerate(meta["factor"]) if f["simple"] and f["degree"] == 2]
        for j, f in factors:
            assert f["multiplicity"] == 1 and f["polynomial_descending"][0] == 1
            t, p = -f["polynomial_descending"][1], f["polynomial_descending"][2]
            assert t * t - 4 * p > 0
            assert remainder(m[::-1], t, p) == (0, 0)
            row["quadratic_factor"].append({"factor_index_in_metadata": j, **f, "t": t, "p": p, "discriminant": t*t-4*p})
        for case_index, case in enumerate(sup["case"][1:], 1):
            identity = {"support_case_index": case_index, "family": case["family"],
                        "source_file": case["source_file"], "projection_joint_class_index": case["joint_class_index"]}
            assert case["family"] == "rank_two"
            if case["excluded"]:
                row["support_rejected_branch"].append(identity)
                continue
            source_name = case["source_file"]
            source_sha = support["input_sha256"][source_name]
            assert baseline["input_sha256"][source_name] == source_sha
            wrapper = read(source_name, source_sha)
            old = wrapper["candidate"]
            assert wrapper["format"] == 1 and wrapper["complete"] and wrapper["source_id"] == sid
            assert old["complete"] and not old["excluded"] and old["source_id"] == sid
            assert old["minimal_polynomial_descending"] == m[::-1]
            assert (old["ordinary_record_file"], old["ordinary_record_sha256"]) == (ordinary_name, ordinary_sha)
            old_joint = old["joint_class"][case["joint_class_index"]]
            allowed = case["allowed_deletion_index"]
            assert allowed == old_joint["allowed_deletion_index"] == sorted(set(allowed)) and allowed
            assert old_joint["configuration"]["status"] == "rationally feasible"
            assert all(0 <= i < len(deck) for i in allowed)
            branch = {"inherited_branch_index": len(row["branch"]), **identity,
                      "source_sha256": source_sha, "allowed_deletion_index": allowed,
                      "old_area_class_by_quadratic_factor": old_joint["squarefree_class_by_quadratic_factor"],
                      "inherited_configuration": old_joint["configuration"], "factor_partition": [],
                      "joint_class": [], "omitted_joint_class": []}
            hs = {i: integer_horner(deck[i]) for i in allowed}
            for position, factor in enumerate(row["quadratic_factor"]):
                t, p = factor["t"], factor["p"]
                q = factor["polynomial_descending"]
                old_projections = [(j, v) for j, v in enumerate(old["rank_two_projection"]) if v["quadratic_descending"] == q]
                assert len(old_projections) == 1
                old_projection_index, old_projection = old_projections[0]
                assert old_projection["projection_rank"] == 2
                derivative = [j * m[j] for j in range(1, len(m))]
                derivative_value = remainder(derivative[::-1], t, p)
                values = {i: remainder(hs[i][::-1], t, p) for i in allowed}
                zeros = [i for i in allowed if values[i] == (0, 0)]
                positive = [i for i in allowed if i not in zeros]
                assert positive
                for i in allowed:
                    w = divide(values[i], derivative_value, t, p)
                    old_diagonal = old_projection["diagonal"][i]
                    N = old_projection["denominator_N"]
                    assert old_diagonal["deletion_index"] == i
                    assert N * trace(w, t) == old_diagonal["A"]
                    assert N * trace(multiply(w, (F(0), F(1)), t, p), t) == old_diagonal["B"]
                    assert N * N * factor["discriminant"] * norm(w, t, p) == old_diagonal["C"]
                    assert (i in zeros) == (old_diagonal["A"] == 0)
                    assert i in zeros or trace(w, t) > 0 and norm(w, t, p) > 0
                part = {"factor_position": position, "factor_polynomial_descending": q,
                        "old_rank_two_projection_index": old_projection_index,
                        "old_area_squarefree_class": branch["old_area_class_by_quadratic_factor"][old_projection_index],
                        "h_mod_factor_ascending": {str(i): record(values[i]) for i in allowed},
                        "minimal_derivative_mod_factor_ascending": record(derivative_value),
                        "zero_deletion_index": zeros, "positive_deletion_index": positive,
                        "class": [], "comparison": []}
                for i in positive:
                    chosen = None
                    for class_index, group in enumerate(part["class"]):
                        reference = group["representative_deletion_index"]
                        ratio = divide(values[i], values[reference], t, p)
                        decision = square_decision(ratio, t, p)
                        comparison_index = len(part["comparison"])
                        part["comparison"].append({"deletion_index": i, "representative_deletion_index": reference,
                                                   "compared_class_index": class_index, **decision})
                        if decision["is_square_in_field"]:
                            chosen = class_index
                            group["beta_ascending"][str(i)] = decision["root_ascending"]
                            group["positive_comparison_index"][str(i)] = comparison_index
                            break
                    if chosen is None:
                        chosen = len(part["class"])
                        part["class"].append({"class_index": chosen, "representative_deletion_index": i,
                                               "positive_deletion_index": [], "beta_ascending": {str(i): ["1", "0"]},
                                               "positive_comparison_index": {}})
                    part["class"][chosen]["positive_deletion_index"].append(i)
                for group in part["class"]:
                    group["allowed_deletion_index"] = sorted(zeros + group["positive_deletion_index"])
                    group["reference_trace_weight_ascending"] = record(divide(values[group["representative_deletion_index"]], derivative_value, t, p))
                    for i in zeros:
                        group["beta_ascending"][str(i)] = ["0", "0"]
                branch["factor_partition"].append(part)
            for signature in product(*(range(len(part["class"])) for part in branch["factor_partition"])):
                groups = [part["class"][k] for part, k in zip(branch["factor_partition"], signature)]
                subset = sorted(set(allowed).intersection(*(g["allowed_deletion_index"] for g in groups)))
                missing = [j for j, (g, part) in enumerate(zip(groups, branch["factor_partition"]))
                           if not set(subset).intersection(part["positive_deletion_index"])]
                leaf = {"field_class_index_by_factor": list(signature), "allowed_deletion_index": subset}
                if missing:
                    leaf["all_zero_factor_position"] = missing
                    leaf["reason"] = "The full ordinary target reduces to nonzero m-prime modulo each selected simple factor"
                    branch["omitted_joint_class"].append(leaf)
                else:
                    branch["joint_class"].append(leaf)
            row["branch"].append(branch)
        assert row["branch"] and len(row["branch"]) + len(row["support_rejected_branch"]) == sup["projection_branch_count"]
        row["inherited_union_deletion_index"] = sorted({i for b in row["branch"] for i in b["allowed_deletion_index"]})
        row["complete"] = True
        row["elapsed_cpu_seconds"] = time.process_time() - started
        result["candidate"].append(row)
    assert len(result["candidate"]) == 12
    assert sum(len(r["quadratic_factor"]) for r in result["candidate"]) == 13
    assert sum(len(r["branch"]) for r in result["candidate"]) == 12
    assert sum(len(r["support_rejected_branch"]) for r in result["candidate"]) == 2
    assert sum(len(r["inherited_union_deletion_index"]) for r in result["candidate"]) == 113
    assert sum(len(b["allowed_deletion_index"]) * len(b["factor_partition"])
               for r in result["candidate"] for b in r["branch"]) == 127
    result["assessment_complete"] = True
    result["active_source_id"] = None


if __name__ == "__main__":
    assert not OUTPUT.exists(), "One new pilot only; frozen output cannot be overwritten"
    signal.setitimer(signal.ITIMER_PROF, max(0.001, WORK_LIMIT - time.process_time()))
    try:
        run()
    except BudgetExpired:
        result["failure"] = "Whole-process working CPU budget expired; incomplete parent discarded"
    except Exception as exc:
        result["failure"] = type(exc).__name__ + ": " + str(exc)
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        result["completed_source_id"] = [r["source_id"] for r in result["candidate"]]
        result["pending_source_id"] = [i for i in SELECTED if i not in result["completed_source_id"]]
        branches = [b for r in result["candidate"] for b in r["branch"]]
        parts = [p for b in branches for p in b["factor_partition"]]
        comparisons = [c for p in parts for c in p["comparison"]]
        result["completed_parent_count"] = len(result["candidate"])
        result["completed_quadratic_factor_count"] = sum(len(r["quadratic_factor"]) for r in result["candidate"])
        result["inherited_branch_count"] = len(branches)
        result["inherited_union_type_count"] = sum(len(r["inherited_union_deletion_index"]) for r in result["candidate"])
        result["inherited_branch_weighted_type_count"] = sum(len(b["allowed_deletion_index"]) for b in branches)
        result["factor_and_branch_weighted_type_count"] = sum(len(p["zero_deletion_index"]) + len(p["positive_deletion_index"]) for p in parts)
        result["field_class_count"] = sum(len(p["class"]) for p in parts)
        result["joint_leaf_count_before_lp"] = sum(len(b["joint_class"]) for b in branches)
        result["omitted_all_zero_joint_leaf_count"] = sum(len(b["omitted_joint_class"]) for b in branches)
        result["joint_leaf_weighted_type_count_before_lp"] = sum(len(c["allowed_deletion_index"]) for b in branches for c in b["joint_class"])
        result["square_comparison_count"] = len(comparisons)
        result["positive_square_certificate_count"] = sum(c["is_square_in_field"] for c in comparisons)
        result["negative_square_certificate_count"] = sum(not c["is_square_in_field"] for c in comparisons)
        result["zero_factor_type_count"] = sum(len(p["zero_deletion_index"]) for p in parts)
        result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        result["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({k: v for k, v in result.items() if k not in ("candidate", "input_sha256")}, indent=2))
