"""One bounded read-only inventory for the last four R1 quadratic parents."""

import resource
import signal
import time

CPU_LIMIT = 1
WORK_LIMIT = 0.65
if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT, CPU_LIMIT))

import hashlib
import json
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = Path(__file__).with_suffix(".json")
SELECTED = [296, 586, 778, 1042]
PREVIOUS = "spectral_quadratic_field_tail_input.json"
PREVIOUS_SHA256 = "797c86d8ca41e104d577e740875c8da57090c73541565217943fff4e90223bcb"
result = {
    "scope": "Last-four metadata planning only: no h_i evaluation, square decisions, classification, frame or LP",
    "scope_complete": False, "selected_source_id": SELECTED, "candidate": [],
    "active_source_id": None, "failure": None, "input_sha256": {},
    "budget_whole_process_cpu_seconds": CPU_LIMIT,
    "working_cpu_deadline_seconds_including_import": WORK_LIMIT,
    "new_square_decisions_run": False, "integer_or_polynomial_factorization_run": False,
    "linear_programs_run": False, "previous_mathematical_certificates_reverified": False,
    "serialized_byte_estimates_are_empirical_not_guarantees": True,
    "empirical_reference_comparison_count": 62909,
    "empirical_reference_output_bytes": 58354506,
}
parsed = {}


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


def read(name, expected, parse=False):
    if name not in result["input_sha256"] or parse and name not in parsed:
        raw = (WORK / name).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == expected, name
        result["input_sha256"][name] = expected
        if parse:
            parsed[name] = json.loads(raw)
    assert result["input_sha256"][name] == expected
    return parsed[name] if parse else None


def run():
    previous = read(PREVIOUS, PREVIOUS_SHA256, True)
    assert previous["manifest_complete"] and previous["independent_audit_complete"]
    assert previous["collection_pending_source_id"] == SELECTED
    assert len(previous["collection_completed_source_id"]) == 24
    frozen_b25 = {PREVIOUS: PREVIOUS_SHA256, **previous["frozen_new_artifact_sha256"]}
    assert len(frozen_b25) == 18
    for group, count in ((frozen_b25, 18), (previous["frozen_b24_artifact_sha256"], 18),
                         (previous["frozen_b23_artifact_sha256"], 20),
                         (previous["frozen_b22_summary_artifact_sha256"], 6)):
        assert len(group) == count
        for name, sha in group.items():
            read(name, sha)
    result["frozen_b25_artifact_sha256"] = frozen_b25
    result["frozen_b24_artifact_sha256"] = previous["frozen_b24_artifact_sha256"]
    result["frozen_b23_artifact_sha256"] = previous["frozen_b23_artifact_sha256"]
    result["frozen_b22_summary_artifact_sha256"] = previous["frozen_b22_summary_artifact_sha256"]
    result["preceding_completed_source_id"] = previous["collection_completed_source_id"]
    assert set(SELECTED).isdisjoint(result["preceding_completed_source_id"] + [120])
    input_map = previous["all_input_sha256"]
    for name, sha in input_map.items():
        read(name, sha)
    profile_name, support_name = "spectral_resultant_squareclass_profile.json", "spectral_projection_support.json"
    profile = read(profile_name, input_map[profile_name], True)
    support = read(support_name, input_map[support_name], True)
    assert profile["factor_profile_complete"] and support["complete"]
    metadata = {r["source_id"]: r for r in profile["candidate"]}
    support_rows = {r["source_id"]: r for r in support["candidate"]}
    for sid in SELECTED:
        result["active_source_id"] = sid
        meta, sup = metadata[sid], support_rows[sid]
        assert meta["has_simple_integer_root"] and meta["has_simple_quadratic_factor"]
        assert not meta["has_simple_factor_of_degree_at_least_three"]
        assert sup["complete"] and not sup["parent_excluded"] and not sup["ordinary_support_excluded"]
        ordinary_name, ordinary_sha = meta["ordinary_record_file"], meta["ordinary_record_sha256"]
        assert (ordinary_name, ordinary_sha) == (sup["ordinary_record_file"], sup["ordinary_record_sha256"])
        assert support["input_sha256"][ordinary_name] == ordinary_sha
        ordinary = read(ordinary_name, ordinary_sha, True)
        assert ordinary["complete"] and len(ordinary["deck"]) == meta["deletion_deck_size"]
        factors = []
        for index, factor in enumerate(meta["factor"]):
            if not factor["simple"] or factor["degree"] != 2:
                continue
            matches = [j for j, f in enumerate(sup["factor"]) if f["factor_x_descending"] == factor["polynomial_descending"]]
            assert len(matches) == 1 and factor["multiplicity"] == sup["factor"][matches[0]]["multiplicity"] == 1
            factors.append({"factor_index_in_metadata": index, "factor_index_in_support": matches[0], **factor})
        branches, rejected = [], []
        for case_index, case in enumerate(sup["case"][1:], 1):
            identity = {"support_case_index": case_index, "family": case["family"],
                        "source_file": case["source_file"], "projection_joint_class_index": case["joint_class_index"]}
            assert identity["family"] == "rank_one"
            source_sha = support["input_sha256"][identity["source_file"]]
            source = read(identity["source_file"], source_sha, True)
            identity["source_sha256"] = source_sha
            if case["excluded"]:
                rejected.append(identity)
                continue
            old = next(r for r in source["candidate"] if r["source_id"] == sid) if isinstance(source["candidate"], list) else source["candidate"]
            assert old["source_id"] == sid and not old["excluded"]
            assert (old["record_file"], old["record_sha256"]) == (ordinary_name, ordinary_sha)
            assert old["minimal_polynomial_descending"] == meta["minimal_polynomial_descending"]
            old_joint = old["joint_class"][case["joint_class_index"]]
            allowed = case["allowed_deletion_index"]
            assert allowed == old_joint["allowed_deletion_index"] == sorted(set(allowed)) and allowed
            assert old_joint["configuration"]["status"] == "rationally feasible"
            n = len(allowed)
            assert all(0 <= i < len(ordinary["deck"]) for i in allowed)
            inventory, cartesian = [], 1
            for position, factor in enumerate(factors):
                matching = [f for f in case["factor_support"] if f["factor_index"] == factor["factor_index_in_support"]]
                assert len(matching) == 1
                fs = matching[0]
                positive, zero = fs["positive_deletion_type_count"], fs["zero_deletion_type_count"]
                assert positive > 0 and positive + zero == n
                inventory.append({"factor_position": position, "factor_polynomial_descending": factor["polynomial_descending"],
                                  "positive_type_count": positive, "zero_type_count": zero})
                cartesian *= positive
            # With only zero-set cardinalities known, nested zero sets maximize
            # the sum of products of nonnegative wildcard multiplicities.
            entries = 0
            for i in range(n):
                multiplicity = 1
                for f in inventory:
                    if i < f["zero_type_count"]:
                        multiplicity *= f["positive_type_count"]
                entries += multiplicity
            pair_bound = len(factors) * n * (n - 1) // 2
            assert len(inventory) in (1, 2) and sum(f["zero_type_count"] > 0 for f in inventory) <= 1
            live_bound = min(f["positive_type_count"] for f in inventory)
            omitted_bound = 0 if len(inventory) == 1 else cartesian - live_bound
            branches.append({"inherited_branch_index": len(branches), **identity,
                             "allowed_deletion_index": allowed, "type_count": n,
                             "factor_support_inventory": inventory,
                             "all_pair_comparison_bound": pair_bound,
                             "nonzero_comparison_bound": sum(f["positive_type_count"] * (f["positive_type_count"] - 1) // 2 for f in inventory),
                             "factor_class_count_bound": sum(f["positive_type_count"] for f in inventory),
                             "factor_class_allowed_index_and_beta_entry_bound": sum(f["positive_type_count"] * (1 + f["zero_type_count"]) for f in inventory),
                             "cartesian_signature_bound": cartesian,
                             "cartesian_allowed_index_entry_bound": entries,
                             "live_joint_leaf_bound": live_bound,
                             "omitted_joint_leaf_bound": omitted_bound,
                             "potential_live_norm_frame_row_count_bound": len(factors) * live_bound})
        union = sorted({i for branch in branches for i in branch["allowed_deletion_index"]})
        bound = sum(b["all_pair_comparison_bound"] for b in branches)
        result["candidate"].append({"source_id": sid, "ordinary_record_file": ordinary_name,
                                    "ordinary_record_sha256": ordinary_sha, "ordinary_deck_size": len(ordinary["deck"]),
                                    "minimal_polynomial_descending": meta["minimal_polynomial_descending"],
                                    "quadratic_factor": factors, "branch": branches, "support_rejected_branch": rejected,
                                    "inherited_union_deletion_index": union, "all_pair_comparison_bound": bound,
                                    "empirical_uncompressed_comparison_scale_bytes": (bound * 58354506 + 62908) // 62909,
                                    "cartesian_signature_bound": sum(b["cartesian_signature_bound"] for b in branches),
                                    "cartesian_allowed_index_entry_bound": sum(b["cartesian_allowed_index_entry_bound"] for b in branches),
                                    "live_joint_leaf_bound": sum(b["live_joint_leaf_bound"] for b in branches),
                                    "omitted_joint_leaf_bound": sum(b["omitted_joint_leaf_bound"] for b in branches)})
    assert [r["source_id"] for r in result["candidate"]] == SELECTED
    rows = result["candidate"]
    branches = [b for r in rows for b in r["branch"]]
    statistics = {
        "simple_quadratic_factor_count": sum(len(r["quadratic_factor"]) for r in rows),
        "inherited_branch_count": len(branches),
        "support_rejected_branch_count": sum(len(r["support_rejected_branch"]) for r in rows),
        "inherited_union_type_count": sum(len(r["inherited_union_deletion_index"]) for r in rows),
        "inherited_branch_weighted_type_count": sum(b["type_count"] for b in branches),
        "factor_and_branch_weighted_type_count": sum(b["type_count"] * len(b["factor_support_inventory"]) for b in branches),
        "factor_and_branch_weighted_zero_type_count": sum(f["zero_type_count"] for b in branches for f in b["factor_support_inventory"]),
        "all_pair_comparison_bound": sum(b["all_pair_comparison_bound"] for b in branches),
        "nonzero_comparison_bound": sum(b["nonzero_comparison_bound"] for b in branches),
        "cartesian_signature_bound": sum(b["cartesian_signature_bound"] for b in branches),
        "cartesian_allowed_index_entry_bound": sum(b["cartesian_allowed_index_entry_bound"] for b in branches),
        "live_joint_leaf_bound": sum(b["live_joint_leaf_bound"] for b in branches),
        "omitted_joint_leaf_bound": sum(b["omitted_joint_leaf_bound"] for b in branches),
        "factor_class_allowed_index_and_beta_entry_bound": sum(b["factor_class_allowed_index_and_beta_entry_bound"] for b in branches),
        "potential_live_norm_frame_row_count_bound": sum(b["potential_live_norm_frame_row_count_bound"] for b in branches),
    }
    assert statistics == {"simple_quadratic_factor_count": 6, "inherited_branch_count": 9,
                          "support_rejected_branch_count": 4, "inherited_union_type_count": 1724,
                          "inherited_branch_weighted_type_count": 2420, "factor_and_branch_weighted_type_count": 3534,
                          "factor_and_branch_weighted_zero_type_count": 29, "all_pair_comparison_bound": 483450,
                          "nonzero_comparison_bound": 477075, "cartesian_signature_bound": 262461,
                          "cartesian_allowed_index_entry_bound": 8683, "live_joint_leaf_bound": 2391,
                          "omitted_joint_leaf_bound": 260070, "factor_class_allowed_index_and_beta_entry_bound": 9797,
                          "potential_live_norm_frame_row_count_bound": 3476}
    result["aggregate"] = statistics
    result["active_source_id"] = None


if __name__ == "__main__":
    assert not OUTPUT.exists(), "Exactly one read-only inventory; do not overwrite"
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, WORK_LIMIT - time.process_time()))
    try:
        run()
        signal.setitimer(signal.ITIMER_PROF, 0)
        result["scope_complete"] = True
    except BudgetExpired:
        result["scope_complete"] = False
        result["failure"] = "Read-only work deadline expired; partial metadata only"
    except Exception as exc:
        result["scope_complete"] = False
        result["failure"] = type(exc).__name__ + ": " + str(exc)
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        result["completed_source_id"] = [r["source_id"] for r in result["candidate"]]
        result["pending_source_id"] = [sid for sid in SELECTED if sid not in result["completed_source_id"]]
        result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        result["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({k: v for k, v in result.items() if k not in ("candidate", "input_sha256") and not k.endswith("artifact_sha256")}, indent=2))
        print(json.dumps({"elapsed_cpu_seconds_including_import_and_artifact_output": time.process_time()}))
