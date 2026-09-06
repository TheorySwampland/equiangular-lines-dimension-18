"""B20 exact field refinement of only 50 frozen mixed-factor survivors.

Every one of the 63 feasible norm leaves retains its original projection-case
identity. Leaves may overlap; their unions never replace individual LP domains.
Run the bounded per-parent cost profile before the complete screen.
"""

import time

STARTED_CPU = time.process_time()

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import signal


class BudgetExpired(BaseException):
    pass


def digest(data):
    return hashlib.sha256(data).hexdigest()


def projection_identity(norm_parent, norm_index):
    leaf = norm_parent["joint_class"][norm_index]
    inherited_index = leaf["inherited_branch_index"]
    inherited = norm_parent["inherited_branch"][inherited_index]
    return {"inherited_branch_index": inherited_index,
            "support_case_index": inherited["support_case_index"],
            "family": inherited["family"], "source_file": inherited["source_file"],
            "source_sha256": inherited["source_sha256"],
            "projection_joint_class_index": inherited["joint_class_index"]}


def load_scope(work, result):
    fixed = {
        "spectral_resultant_squareclass_extension.md": "cc277765fadf195ecc8c29b6a6545290340c98ddf76d3d49b44d7e1d9d490668",
        "spectral_resultant_squareclass_extension.py": "1d18769b8dbaccb28b0eca1bd3dcb57bf32a9732805b4e1d7d8a7fd46b8a1122",
        "spectral_resultant_squareclass_extension.json": "0d7ca710ef8cc5150489b155c85795807e829ca8fb3f88c5d75355635122d1b2",
        "spectral_resultant_squareclass_extension_audit.py": "ebb7d9b2c9189656f5504879380962cf8c7990a0d3621d7c42ebb69e93b65020",
        "spectral_resultant_squareclass_extension_audit.json": "064bbd387e682681aff9e00beff25394d61fc970b35eb1bc4ec73bed475f1ec7",
        "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
        "spectral_number_field_squareclass.md": "1db48917791d8b2fbf8395af0dc80e27c47a7fd90169107aae10b077b62355fe",
        "spectral_number_field_squareclass_screen.py": "a1ce0ed87b0300c2e492ba7ab473c79c723cd6821634a9f5f41b0aedb0b17367",
        "spectral_number_field_squareclass_screen.json": "d48d591fb9504d5559689b48e733624f40d2d3be566bd6a2c1f45d2f2cdb2ce3",
        "spectral_number_field_squareclass_screen_audit.py": "43cd567cadef8d14a2951142520b3370dee6e4929e70cb7da3bbfe382346cfee",
        "spectral_number_field_squareclass_screen_audit.json": "6a75309beffd73b095daadc218515843e01a31f635f44cfccc838acc9220a311",
        "upper_spectrum.py": "b8575a3cdfb3ca2dd29057fe928b4c78cfd12265f7c648f57d42c8214dae03c4",
    }
    raw = {}

    def read(name, expected):
        if name not in raw:
            raw[name] = (work / name).read_bytes()
        assert digest(raw[name]) == expected, name
        result["input_sha256"][name] = expected
        return raw[name]

    for name, expected in fixed.items():
        read(name, expected)
    manifest = json.loads(raw["spectral_resultant_squareclass_extension.json"])
    audit = json.loads(raw["spectral_resultant_squareclass_extension_audit.json"])
    assert manifest["assessment_complete"] and manifest["fragment_complete"] and audit["audit_complete"] and audit["audited_assessment_complete"]
    assert audit["artifact_sha256"]["spectral_resultant_squareclass_extension.json"] == fixed["spectral_resultant_squareclass_extension.json"]
    assert manifest["retained_source_id"] == audit["retained_source_id"] and len(manifest["retained_source_id"]) == 50
    assert manifest["completed_rationally_feasible_joint_class_count"] == audit["rationally_feasible_joint_class_count"] == 63
    assert manifest["completed_deletion_type_count_after_feasible_joint_class_union"] == audit["deletion_type_count_after_feasible_joint_class_union"] == 1070
    assert manifest["uses_inherited_branch_union_as_lp_domain"] is False and audit["uses_inherited_branch_union_as_lp_domain"] is False
    assert manifest["support_moment_intervals_added_to_lp"] is False and audit["support_moment_intervals_added_to_lp"] is False
    metadata = {row["source_id"]: row for row in json.loads(raw["spectral_resultant_squareclass_profile.json"])["candidate"]}
    selected = [row for row in manifest["candidate"] if not row["excluded"]]
    assert sorted(row["source_id"] for row in selected) == manifest["retained_source_id"]
    result.update({"selected_source_id": [row["source_id"] for row in selected],
                   "selected_parent_count": 50, "old_feasible_norm_leaf_count": 63,
                   "old_feasible_norm_union_type_count": 1070,
                   "inherited_norm_excluded_source_id": manifest["excluded_source_id"]})
    from spectral_number_field_squareclass_screen import certify_configuration

    scope = []
    for row in selected:
        source_id = row["source_id"]
        assert row["complete"] and row["simple_high_degree_factor_count"] == 1
        assert audit["checkpoint_sha256"][row["record_file"]] == row["record_sha256"]
        assert audit["ordinary_record_sha256"][row["ordinary_record_file"]] == row["ordinary_record_sha256"]
        wrapper = json.loads(read(row["record_file"], row["record_sha256"]))
        ordinary = json.loads(read(row["ordinary_record_file"], row["ordinary_record_sha256"]))
        parent = wrapper["candidate"]
        assert wrapper["complete"] and parent["complete"] and ordinary["complete"] and not parent["excluded"]
        assert wrapper["source_id"] == parent["source_id"] == source_id
        assert parent["ordinary_record_file"] == row["ordinary_record_file"] and parent["ordinary_record_sha256"] == row["ordinary_record_sha256"]
        assert len(parent["factor_profile"]) == 1
        factor_profile = parent["factor_profile"][0]
        factor = factor_profile["factor"]
        meta = metadata[source_id]
        high_factors = [f for f in meta["factor"] if f["simple"] and f["degree"] >= 3]
        assert high_factors == [factor] and factor["multiplicity"] == 1 and factor["degree"] in (3, 4, 5)
        assert not meta["high_degree_only"]
        assert meta["ordinary_record_file"] == row["ordinary_record_file"] and meta["ordinary_record_sha256"] == row["ordinary_record_sha256"]
        assert meta["minimal_polynomial_descending"] == parent["minimal_polynomial_descending"]
        assert len(ordinary["deck"]) == row["deletion_deck_size"] == parent["deletion_deck_size"]
        feasible = parent["rationally_feasible_joint_class_index"]
        assert feasible == sorted(set(feasible)) and feasible
        assert feasible == [j for j, branch in enumerate(parent["joint_class"])
                            if branch["configuration"]["status"] == "rationally feasible"]
        assert len(feasible) == row["rationally_feasible_joint_class_count"]
        union = sorted({index for j in feasible for index in parent["joint_class"][j]["allowed_deletion_index"]})
        assert union == parent["deletion_index_after_feasible_joint_class_union"]
        assert len(union) == row["deletion_type_count_after_feasible_joint_class_union"]
        for j in feasible:
            leaf = parent["joint_class"][j]
            inherited_index = leaf["inherited_branch_index"]
            assert type(inherited_index) is int and 0 <= inherited_index < len(parent["inherited_branch"])
            inherited = parent["inherited_branch"][inherited_index]
            assert inherited["family"] in ("rank_one", "rank_two") and inherited["support_case_index"] >= 1
            assert (inherited["ordinary_record_file"], inherited["ordinary_record_sha256"]) == (row["ordinary_record_file"], row["ordinary_record_sha256"])
            assert inherited["ordinary_allowed_columns_checked_equal"]
            assert audit["verified_consumed_inherited_input_sha256"][inherited["source_file"]] == inherited["source_sha256"]
            read(inherited["source_file"], inherited["source_sha256"])
            allowed = leaf["allowed_deletion_index"]
            assert allowed == sorted(set(allowed)) and set(allowed) <= set(inherited["allowed_deletion_index"])
            assert len(leaf["compatible_class_index_by_factor"]) == 1
            norm_class = leaf["compatible_class_index_by_factor"][0]
            expected_allowed = [index for index in inherited["allowed_deletion_index"]
                                if factor_profile["diagonal"][index]["resultant"] == 0
                                or factor_profile["diagonal"][index]["compatible_group_index"] == norm_class]
            assert expected_allowed == allowed
            certify_configuration(leaf["configuration"], allowed, ordinary["deck"], ordinary["target"])
        scope.append({"metadata": row, "candidate": parent, "ordinary": ordinary,
                      "factor": factor, "feasible": feasible, "union": union})
    assert len(scope) == 50 and sum(len(entry["feasible"]) for entry in scope) == 63
    assert sum(len(entry["union"]) for entry in scope) == 1070
    result["old_feasible_norm_leaf_weighted_type_count"] = sum(
        len(entry["candidate"]["joint_class"][j]["allowed_deletion_index"])
        for entry in scope for j in entry["feasible"])
    assert result["old_feasible_norm_leaf_weighted_type_count"] == 1265
    return scope


def profile_scope(scope, ring, NumberField, result):
    from spectral_number_field_squareclass_screen import prepare_field, compare

    for entry in scope:
        parent = entry["candidate"]
        source_id = parent["source_id"]
        result["active_source_id"] = source_id
        started = time.process_time()
        data = prepare_field(entry, ring, NumberField)
        norm_index = entry["feasible"][0]
        allowed = parent["joint_class"][norm_index]["allowed_deletion_index"]
        positive = [index for index in allowed if data["value"][index]]
        assert len(positive) >= 2
        comparison = compare(data, positive[1], positive[0])
        result["candidate"].append({"source_id": source_id, "complete": True,
                                    "factor_polynomial_descending": entry["factor"]["polynomial_descending"],
                                    "factor_degree": data["degree"], "factor_discriminant": data["discriminant"],
                                    "norm_joint_class_index": norm_index,
                                    "inherited_projection_identity": projection_identity(parent, norm_index),
                                    "old_feasible_norm_leaf_count": len(entry["feasible"]),
                                    "old_union_type_count": len(entry["union"]),
                                    "preparation_cpu_seconds": data["preparation_cpu_seconds"],
                                    "comparison": comparison,
                                    "elapsed_cpu_seconds": time.process_time() - started})
    result["active_source_id"] = None
    result["assessment_complete"] = True


def screen_scope(scope, ring, NumberField, result, work):
    from spectral_number_field_squareclass_screen import prepare_field, compare, certify_configuration
    from upper_spectrum import phase_one

    profile_name = "spectral_number_field_squareclass_extension_profile.json"
    profile_raw = (work / profile_name).read_bytes()
    cost_profile = json.loads(profile_raw)
    assert cost_profile["stage"] == "profile" and cost_profile["assessment_complete"]
    assert cost_profile["producer_sha256"] == result["producer_sha256"]
    assert cost_profile["selected_source_id"] == result["selected_source_id"]
    assert cost_profile["input_sha256"] == result["input_sha256"]
    result["input_sha256"][profile_name] = digest(profile_raw)
    result["preceding_profile_cpu_seconds"] = cost_profile["elapsed_cpu_seconds_including_import"]
    result["preceding_profile_maximum_comparison_cpu_seconds"] = max(
        row["comparison"]["elapsed_cpu_seconds"] for row in cost_profile["candidate"])
    profiled = {row["source_id"]: row for row in cost_profile["candidate"]}
    for entry in scope:
        source_id = entry["candidate"]["source_id"]
        result["active_source_id"] = source_id
        started = time.process_time()
        data = prepare_field(entry, ring, NumberField)
        old, ordinary = entry["candidate"], entry["ordinary"]
        cached = profiled[source_id]
        assert cached["factor_polynomial_descending"] == entry["factor"]["polynomial_descending"]
        cached_comparison = cached["comparison"]
        branches = []
        solver_count = inherited_primal_count = 0
        for norm_index in entry["feasible"]:
            old_leaf = old["joint_class"][norm_index]
            allowed = old_leaf["allowed_deletion_index"]
            zero = [index for index in allowed if not data["value"][index]]
            positive = [index for index in allowed if data["value"][index]]
            assert positive
            classes, comparisons = [], []
            fallback = False
            for index in positive:
                chosen = None
                for class_index, group in enumerate(classes):
                    representative = group["representative_deletion_index"]
                    if (norm_index == cached["norm_joint_class_index"]
                            and index == cached_comparison["deletion_index"]
                            and representative == cached_comparison["representative_deletion_index"]):
                        comparison = dict(cached_comparison)
                        comparison["reused_profile_comparison"] = True
                    else:
                        comparison = compare(data, index, representative)
                        comparison["reused_profile_comparison"] = False
                    comparisons.append(comparison)
                    if not comparison["independent_certificate_available"]:
                        fallback = True
                        break
                    if comparison["is_square_in_number_field"]:
                        chosen = class_index
                        break
                if fallback:
                    break
                if chosen is None:
                    chosen = len(classes)
                    classes.append({"representative_deletion_index": index, "positive_deletion_index": []})
                classes[chosen]["positive_deletion_index"].append(index)
            if fallback:
                classes = [{"representative_deletion_index": None, "positive_deletion_index": positive}]
            subbranches = []
            for class_index, group in enumerate(classes):
                subset = sorted(group["positive_deletion_index"] + zero)
                old_support = {index for index, value in old_leaf["configuration"]["witness"]}
                if old_support <= set(subset):
                    configuration = dict(old_leaf["configuration"])
                    origin = "inherited norm-leaf primal, all coefficients reverified"
                    inherited_primal_count += 1
                else:
                    configuration = phase_one([ordinary["deck"][index] for index in subset],
                                              [Fraction(value) for value in ordinary["target"]])
                    if configuration["status"] == "rationally feasible":
                        configuration["witness"] = [[subset[index], value] for index, value in configuration["witness"]]
                    origin = "new exact phase-one solve, full coefficient certificate verified"
                    solver_count += 1
                certify_configuration(configuration, subset, ordinary["deck"], ordinary["target"])
                subbranches.append({"number_field_class_index": class_index,
                                    "allowed_deletion_index": subset,
                                    "configuration": configuration, "configuration_origin": origin})
            branches.append({"norm_joint_class_index": norm_index,
                             "inherited_projection_identity": projection_identity(old, norm_index),
                             "norm_compatible_class_index_by_high_factor": old_leaf["compatible_class_index_by_factor"],
                             "old_allowed_deletion_index": allowed, "simple_high_factor_index": 0,
                             "zero_deletion_index": zero, "comparison": comparisons,
                             "number_field_partition_certified": not fallback,
                             "conservative_whole_leaf_fallback": fallback,
                             "permitted_class_block": classes, "subbranch": subbranches})
        retained = sorted({index for branch in branches for leaf in branch["subbranch"]
                           if leaf["configuration"]["status"] == "rationally feasible"
                           for index in leaf["allowed_deletion_index"]})
        result["candidate"].append({
            "source_id": source_id, "complete": True,
            "ordinary_record_file": entry["metadata"]["ordinary_record_file"],
            "ordinary_record_sha256": entry["metadata"]["ordinary_record_sha256"],
            "old_norm_record_file": entry["metadata"]["record_file"],
            "old_norm_record_sha256": entry["metadata"]["record_sha256"],
            "factor_polynomial_descending": entry["factor"]["polynomial_descending"],
            "minimal_polynomial_descending": old["minimal_polynomial_descending"],
            "factor_degree": data["degree"], "factor_discriminant": data["discriminant"],
            "old_feasible_norm_joint_class_index": entry["feasible"],
            "old_allowed_union_deletion_index": entry["union"],
            "branch": branches, "retained_union_deletion_index": retained,
            "excluded": not retained, "exact_phase_one_solve_count": solver_count,
            "inherited_primal_count": inherited_primal_count,
            "preparation_cpu_seconds": data["preparation_cpu_seconds"],
            "elapsed_cpu_seconds": time.process_time() - started})
        print("completed", source_id, "old leaves", len(branches),
              "new leaves", sum(len(branch["subbranch"]) for branch in branches),
              "retained types", len(retained), "CPU", round(time.process_time() - started, 6), flush=True)
    result["active_source_id"] = None
    result["assessment_complete"] = True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("profile", "screen"), required=True)
    parser.add_argument("--seconds", type=float, required=True)
    args = parser.parse_args()
    assert 0 < args.seconds <= (8 if args.stage == "profile" else 18)
    work = Path(__file__).parent
    destination = work / ("spectral_number_field_squareclass_extension_profile.json" if args.stage == "profile"
                          else "spectral_number_field_squareclass_extension.json")
    assert not destination.exists(), "Frozen output cannot be overwritten"
    result = {"stage": args.stage,
              "scope": "Only the 50 frozen mixed-factor norm-extension survivors and all 63 feasible norm leaves, 1070 union types",
              "assessment_complete": False, "active_source_id": None, "candidate": [], "input_sha256": {},
              "producer_sha256": digest(Path(__file__).read_bytes()),
              "budget_cpu_seconds_including_import": args.seconds,
              "arithmetic_helper": "Frozen spectral_number_field_squareclass_screen.py: prepare_field, compare, certify_configuration",
              "square_decision_algorithm": "Sage exact number-field is_square(root=True), with independently checkable rational roots or odd-prime nonsquare certificates",
              "negative_certificate_policy": "If a negative certificate is unavailable, keep the complete old norm leaf as one conservative block",
              "numerical_square_root_used": False, "integer_count_search_run": False,
              "uses_parent_union_as_lp_domain": False,
              "support_moment_intervals_added_to_lp": False,
              "only_simple_high_degree_factor_refined": True,
              "all_old_projection_and_norm_exclusions_inherited_from_frozen_audit": True}

    def expire(signum, frame):
        raise BudgetExpired

    previous_handler = signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(args.seconds - (time.process_time() - STARTED_CPU), 0.001))
    try:
        scope = load_scope(work, result)
        from sage.all import NumberField, PolynomialRing, QQ, version
        result["sage_version"] = version()
        ring = PolynomialRing(QQ, "x")
        if args.stage == "profile":
            profile_scope(scope, ring, NumberField, result)
        else:
            screen_scope(scope, ring, NumberField, result, work)
    except BudgetExpired:
        result["interrupted_by_cpu_limit"] = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, previous_handler)
    result["completed_parent_count"] = len(result["candidate"])
    result["completed_source_id"] = [row["source_id"] for row in result["candidate"]]
    result["pending_source_id"] = [source_id for source_id in result.get("selected_source_id", [])
                                   if source_id not in result["completed_source_id"]]
    if args.stage == "screen":
        result["excluded_source_id"] = sorted(row["source_id"] for row in result["candidate"] if row["excluded"])
        result["retained_source_id"] = sorted(row["source_id"] for row in result["candidate"] if not row["excluded"])
        branches = [branch for row in result["candidate"] for branch in row["branch"]]
        leaves = [leaf for branch in branches for leaf in branch["subbranch"]]
        comparisons = [comparison for branch in branches for comparison in branch["comparison"]]
        result["completed_old_feasible_norm_leaf_count"] = len(branches)
        result["subbranch_count"] = len(leaves)
        result["farkas_certificate_count"] = sum(leaf["configuration"]["status"] == "infeasible" for leaf in leaves)
        result["rational_witness_count"] = sum(leaf["configuration"]["status"] == "rationally feasible" for leaf in leaves)
        result["retained_union_type_count"] = sum(len(row["retained_union_deletion_index"]) for row in result["candidate"])
        result["retained_leaf_weighted_type_count"] = sum(len(leaf["allowed_deletion_index"]) for leaf in leaves
            if leaf["configuration"]["status"] == "rationally feasible")
        result["comparison_count"] = len(comparisons)
        result["positive_square_certificate_count"] = sum(row["is_square_in_number_field"] for row in comparisons)
        result["negative_residue_certificate_count"] = sum(not row["is_square_in_number_field"] and row["independent_certificate_available"] for row in comparisons)
        result["profile_comparison_reuse_count"] = sum(row["reused_profile_comparison"] for row in comparisons)
        result["conservative_whole_leaf_fallback_count"] = sum(branch["conservative_whole_leaf_fallback"] for branch in branches)
        result["exact_phase_one_solve_count"] = sum(row["exact_phase_one_solve_count"] for row in result["candidate"])
        result["inherited_primal_count"] = sum(row["inherited_primal_count"] for row in result["candidate"])
    else:
        result["linear_programs_run"] = False
        result["parent_exclusions_decided"] = False
    result["elapsed_cpu_seconds_including_import"] = time.process_time() - STARTED_CPU
    destination.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("candidate", "input_sha256", "inherited_norm_excluded_source_id")}, indent=2))


if __name__ == "__main__":
    main()
