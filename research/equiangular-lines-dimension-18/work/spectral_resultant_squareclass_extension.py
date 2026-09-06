"""One bounded extension of audited low-degree branches by high-degree norms.

The B18 support and summary are frozen. Each inherited branch retains its
identity and its original ordered ordinary deck; no branch union is solved.
"""

import time

STARTED_CPU = time.process_time()

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import signal

from sage.all import QQ, PolynomialRing

from spectral_resultant_squareclass_screen import atomic_json, factor_data
from upper_spectrum import phase_one


class BudgetExpired(BaseException):
    pass


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def bind_inherited_branch(profile, support, ordinary, read_bound):
    identity = (profile["ordinary_record_file"], profile["ordinary_record_sha256"])
    assert identity == (support["ordinary_record_file"], support["ordinary_record_sha256"])
    assert support["complete"] and not support["parent_excluded"] and not support["ordinary_support_excluded"]
    assert support["case"][0]["family"] == "ordinary"
    assert support["case"][0]["allowed_deletion_index"] == list(range(len(ordinary["deck"])))
    branches, removed = [], []
    seen = set()
    for case_index, case in enumerate(support["case"][1:], 1):
        family, name, joint_index = case["family"], case["source_file"], case["joint_class_index"]
        key = (family, name, joint_index)
        assert key not in seen and family in ("rank_one", "rank_two")
        seen.add(key)
        if case["excluded"]:
            removed.append({"support_case_index": case_index, "family": family,
                            "source_file": name, "joint_class_index": joint_index})
            continue
        source, source_sha = read_bound(name)
        if isinstance(source["candidate"], list):
            candidates = [row for row in source["candidate"] if row["source_id"] == profile["source_id"]]
            assert len(candidates) == 1
            candidate = candidates[0]
        else:
            assert source["complete"] and source["source_id"] == profile["source_id"]
            candidate = source["candidate"]
        assert candidate["source_id"] == profile["source_id"] and not candidate["excluded"]
        old_identity = (candidate["record_file"], candidate["record_sha256"]) if family == "rank_one" else (
            candidate["ordinary_record_file"], candidate["ordinary_record_sha256"])
        assert old_identity == identity
        previous, previous_sha = read_bound(old_identity[0])
        assert previous_sha == old_identity[1] and previous["complete"]
        assert previous["target"] == ordinary["target"]
        assert len(previous["deck"]) == len(ordinary["deck"])
        old_group = candidate["joint_class"][joint_index]
        assert old_group["configuration"]["status"] == "rationally feasible"
        allowed = case["allowed_deletion_index"]
        assert allowed == old_group["allowed_deletion_index"] and allowed == sorted(set(allowed)) and allowed
        for index in allowed:
            assert 0 <= index < len(ordinary["deck"])
            assert previous["deck"][index] == ordinary["deck"][index]
        branches.append({
            "support_case_index": case_index, "family": family,
            "source_file": name, "source_sha256": source_sha,
            "joint_class_index": joint_index, "allowed_deletion_index": allowed,
            "ordinary_record_file": old_identity[0], "ordinary_record_sha256": old_identity[1],
            "ordinary_allowed_columns_checked_equal": True,
        })
    assert branches and len(branches) + len(removed) == support["projection_branch_count"]
    return branches, removed


def assess_parent(profile, support, ordinary, variable, read_bound):
    inherited, removed = bind_inherited_branch(profile, support, ordinary, read_bound)
    deck = ordinary["deck"]
    ring, degree = variable.parent(), profile["distinct_eigenvalue_count"] - 1
    original = [2 ** degree * ring(list(reversed(poly)))((variable - 11) / 2) for poly in deck]
    assert all(h.is_monic() and all(value.denominator() == 1 for value in h) for h in original)
    factors = [factor_data(factor, original, ring) for factor in profile["factor"]
               if factor["simple"] and factor["degree"] >= 3]
    assert factors
    joint, feasible, omissions = [], [], []
    target = [Fraction(value) for value in ordinary["target"]]
    for inherited_index, branch in enumerate(inherited):
        groups = [(tuple(branch["allowed_deletion_index"]), [])]
        for position, factor in enumerate(factors):
            following = []
            for indices, signature in groups:
                choices = sorted({factor["diagonal"][index]["compatible_group_index"] for index in indices} - {None})
                if not choices:
                    omissions.append({"inherited_branch_index": inherited_index,
                                      "factor_index": position, "prefix_class_index": signature,
                                      "reason": "No locally admissible nonzero class remains; zero types alone cannot attain the simple-factor target"})
                for choice in choices:
                    allowed = tuple(index for index in indices
                                    if factor["diagonal"][index]["resultant"] == 0
                                    or factor["diagonal"][index]["compatible_group_index"] == choice)
                    following.append((allowed, signature + [choice]))
            groups = following
        for indices, signature in groups:
            configuration = phase_one([deck[index] for index in indices], target)
            if configuration["status"] == "rationally feasible":
                configuration["witness"] = [[indices[index], value] for index, value in configuration["witness"]]
                feasible.append(len(joint))
            joint.append({"inherited_branch_index": inherited_index,
                          "compatible_class_index_by_factor": signature,
                          "allowed_deletion_index": list(indices), "configuration": configuration})
    local = [index for index in range(len(deck)) if all(
        factor["diagonal"][index]["sign_matches_derivative_resultant"]
        and factor["diagonal"][index]["square_class_divides_derivative_norm"] for factor in factors)]
    inherited_union = sorted({index for branch in inherited for index in branch["allowed_deletion_index"]})
    joint_local = sorted(set(inherited_union) & set(local))
    final = sorted({index for group in feasible for index in joint[group]["allowed_deletion_index"]})
    return {
        "source_id": profile["source_id"], "complete": True,
        "distinct_eigenvalue_count": profile["distinct_eigenvalue_count"],
        "minimal_polynomial_descending": profile["minimal_polynomial_descending"],
        "deletion_deck_size": len(deck), "factor_profile": factors,
        "inherited_branch": inherited, "support_excluded_inherited_branch": removed,
        "joint_class": joint, "omitted_zero_target_prefix": omissions,
        "rationally_feasible_joint_class_index": feasible, "excluded": not feasible,
        "deletion_index_in_inherited_branch_union": inherited_union,
        "deletion_index_after_local_divisibility": local,
        "deletion_index_after_inherited_and_local_intersection": joint_local,
        "deletion_index_after_feasible_joint_class_union": final,
        "uses_inherited_branch_union_as_lp_domain": False,
        "support_moment_intervals_added_to_lp": False,
        "original_integer_normalization_used": True, "uses_prime_factorization": False,
    }


def main():
    work = Path(__file__).parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=28)
    args = parser.parse_args()
    assert 0 < args.seconds <= 28
    fixed = {
        "spectral_exclusion_summary_resultant.json": "63ba00c515e9c62c456fd42386526068c4535191779dc56d8f60ef6a0bf3a99b",
        "spectral_exclusion_summary_resultant_audit.json": "f837ae50253d969ed52abe2d8e65f284c8c699e4506b9d341047e689cfc81806",
        "spectral_exclusion_summary_resultant_audit.py": "dab6da625f1b1e9b75b8af6bb2d92860f09e7ed57a8fb3d51a73dd4bab79af29",
        "spectral_projection_support.json": "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
        "spectral_projection_support_audit.json": "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
        "spectral_projection_support.py": "8db1dc4bc324ae9e719424951e0448e0673162a5ea35f143712eccb4c05eecb6",
        "spectral_projection_support_audit.py": "a040a4f702303d552c5ba623bd204c61229342aac62ede9df69de1f9a4a487ad",
        "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
        "spectral_resultant_squareclass_profile_audit.json": "6849ac7fd8edaa4ef09ebc785a50592ce1e0fbf09714ca74f8cd53961c8711d9",
        "spectral_resultant_squareclass_screen.py": "c1ed623d44a5d8489f78eb71ede8fa222664494dcbc4da8f7126b753e741d8ef",
        "spectral_resultant_squareclass.md": "e5816caeebf6072fd0507c6f42edab1330ff4a1b20a25d840b0cd7802109b21a",
        "spectral_deletion_resume.json": "77ad87bd6809693f91f754a3a455770f83249b7af32d629fcb116ba0edb26c08",
        "spectral_deletion_resume_audit.json": "19ca5c36ca395a6cbac05497c84d02b6ddd23a6cc5c32917d831bf60ef654797",
        "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
        "upper_spectrum.py": "b8575a3cdfb3ca2dd29057fe928b4c78cfd12265f7c648f57d42c8214dae03c4",
    }
    names = list(fixed) + [Path(__file__).name]
    raw = {name: (work / name).read_bytes() for name in names}
    input_hash = {name: digest(value) for name, value in raw.items()}
    assert all(input_hash[name] == value for name, value in fixed.items())
    data = {name: json.loads(value) for name, value in raw.items() if name.endswith(".json")}
    baseline = data["spectral_exclusion_summary_resultant.json"]
    baseline_audit = data["spectral_exclusion_summary_resultant_audit.json"]
    support = data["spectral_projection_support.json"]
    support_audit = data["spectral_projection_support_audit.json"]
    profile = data["spectral_resultant_squareclass_profile.json"]
    profile_audit = data["spectral_resultant_squareclass_profile_audit.json"]
    assert baseline["summary_complete"] and baseline["remaining_count"] == 315
    assert baseline_audit["audit_complete"] and baseline_audit["freeze_recommended"]
    assert baseline_audit["artifact_sha256"]["spectral_exclusion_summary_resultant.json"] == input_hash["spectral_exclusion_summary_resultant.json"]
    assert support["complete"] and support_audit["audit_complete"] and support_audit["failure"] is None
    assert support_audit["branch_source_coverage_and_ordinary_index_binding_checked"]
    assert support_audit["verified_input_sha256"] == support["input_sha256"]
    assert support_audit["source_sha256"] == input_hash["spectral_projection_support.json"]
    assert profile["factor_profile_complete"] and profile_audit["audit_complete"]
    assert profile_audit["artifact_sha256"]["spectral_resultant_squareclass_profile.json"] == input_hash["spectral_resultant_squareclass_profile.json"]
    selected = sorted((row for row in profile["candidate"] if row["source_id"] in baseline["remaining_source_id"]
                       and row["has_simple_factor_of_degree_at_least_three"] and not row["high_degree_only"]),
                      key=lambda row: (row["deletion_deck_size"], row["source_id"]))
    assert len(selected) == 246
    support_rows = {row["source_id"]: row for row in support["candidate"]}
    support_audited = {row["source_id"]: row for row in support_audit["candidate"]}
    baseline_rows = {row["source_id"]: row for row in baseline["candidate"] if row["remain"]}
    for row in selected:
        sid = row["source_id"]
        assert support_audited[sid]["audit"] == "pass" and not support_audited[sid]["parent_excluded"]
        assert (row["ordinary_record_file"], row["ordinary_record_sha256"]) == (
            baseline_rows[sid]["ordinary_record_file"], baseline_rows[sid]["ordinary_record_sha256"])
    bound_cache = {}

    def read_bound(name):
        if name not in bound_cache:
            value = (work / name).read_bytes()
            fingerprint = digest(value)
            assert fingerprint == support["input_sha256"][name]
            bound_cache[name] = (json.loads(value), fingerprint)
        return bound_cache[name]

    checkpoint = work / "spectral_resultant_squareclass_extension_record"
    output_path = work / "spectral_resultant_squareclass_extension.json"
    assert not output_path.exists(), "One new fragment only; never overwrite frozen output"
    checkpoint.mkdir(exist_ok=True)
    assert not list(checkpoint.glob("*.json"))
    completed = []
    active_id = active_started = interrupted_id = interrupted_cpu = None
    committing = deferred_expiry = False

    def expire(signum, frame):
        nonlocal deferred_expiry
        if committing:
            deferred_expiry = True
        else:
            raise BudgetExpired

    def save(final=False):
        pending = [row["source_id"] for row in selected[len(completed):]]
        result = {
            "scope": "One bounded extension on B18 survivors with both a simple factor of degree at least three and a simple linear or quadratic factor; all surviving audited old projection branches are inherited separately",
            "input_sha256": input_hash, "baseline_remaining_count": 315,
            "selected_source_id": [row["source_id"] for row in selected], "selected_count": 246,
            "selected_simple_high_degree_factor_count": 247,
            "selected_old_projection_branch_count": 597,
            "selected_support_rejected_old_projection_branch_count": 163,
            "selected_inherited_branch_count": 434,
            "completed_source_id": [row["source_id"] for row in completed], "completed_count": len(completed),
            "assessment_complete": not pending, "fragment_complete": final,
            "pending_source_id": pending, "interrupted_source_id": interrupted_id,
            "interrupted_candidate_cpu_seconds": interrupted_cpu,
            "excluded_source_id": sorted(row["source_id"] for row in completed if row["excluded"]),
            "retained_source_id": sorted(row["source_id"] for row in completed if not row["excluded"]),
            "candidate": completed, "budget_cpu_seconds": args.seconds,
            "elapsed_cpu_seconds_including_import": time.process_time() - STARTED_CPU,
            "complete_candidate_cpu_seconds": sum(row["elapsed_cpu_seconds"] for row in completed),
            "uses_prime_factorization": False, "uses_inherited_branch_union_as_lp_domain": False,
            "support_moment_intervals_added_to_lp": False,
            "limitation": "Only complete parents establish conclusions. Surviving rational counts are necessary relaxations, and all out-of-scope or pending parents are unaffected.",
        }
        for key in ("simple_high_degree_factor_count", "inherited_branch_count", "support_rejected_old_projection_branch_count",
                    "deletion_deck_size", "diagonal_resultant_count", "joint_class_count", "rationally_feasible_joint_class_count",
                    "omitted_zero_target_prefix_count", "deletion_type_count_in_inherited_branch_union",
                    "deletion_type_count_after_local_divisibility", "deletion_type_count_after_inherited_and_local_intersection",
                    "deletion_type_count_after_feasible_joint_class_union"):
            result["completed_" + key] = sum(row[key] for row in completed)
        atomic_json(output_path, result)
        return result

    ring = PolynomialRing(QQ, "x")
    x = ring.gen()
    save()
    old_handler = signal.signal(signal.SIGPROF, expire)
    try:
        signal.setitimer(signal.ITIMER_PROF, max(args.seconds - (time.process_time() - STARTED_CPU), 0.001))
        for row in selected:
            active_id, active_started = row["source_id"], time.process_time()
            ordinary, ordinary_sha = read_bound(row["ordinary_record_file"])
            assert ordinary_sha == row["ordinary_record_sha256"]
            assert ordinary["complete"] and ordinary["configuration"]["status"] == "rationally feasible"
            assert len(ordinary["deck"]) == row["deletion_deck_size"]
            candidate = assess_parent(row, support_rows[active_id], ordinary, x, read_bound)
            candidate["ordinary_record_file"] = row["ordinary_record_file"]
            candidate["ordinary_record_sha256"] = row["ordinary_record_sha256"]
            candidate["elapsed_cpu_seconds"] = time.process_time() - active_started
            record = {"format": 1, "complete": True, "source_id": active_id,
                      "input_sha256": input_hash, "candidate": candidate}
            filename = f"spectral_resultant_squareclass_extension_record/source-{active_id}.json"
            committing = True
            try:
                record_sha = atomic_json(work / filename, record)
                completed.append({
                    "source_id": active_id, "complete": True, "record_file": filename, "record_sha256": record_sha,
                    "ordinary_record_file": row["ordinary_record_file"], "ordinary_record_sha256": row["ordinary_record_sha256"],
                    "simple_high_degree_factor_count": len(candidate["factor_profile"]),
                    "inherited_branch_count": len(candidate["inherited_branch"]),
                    "support_rejected_old_projection_branch_count": len(candidate["support_excluded_inherited_branch"]),
                    "deletion_deck_size": candidate["deletion_deck_size"],
                    "diagonal_resultant_count": candidate["deletion_deck_size"] * len(candidate["factor_profile"]),
                    "joint_class_count": len(candidate["joint_class"]),
                    "rationally_feasible_joint_class_count": len(candidate["rationally_feasible_joint_class_index"]),
                    "omitted_zero_target_prefix_count": len(candidate["omitted_zero_target_prefix"]),
                    "deletion_type_count_in_inherited_branch_union": len(candidate["deletion_index_in_inherited_branch_union"]),
                    "deletion_type_count_after_local_divisibility": len(candidate["deletion_index_after_local_divisibility"]),
                    "deletion_type_count_after_inherited_and_local_intersection": len(candidate["deletion_index_after_inherited_and_local_intersection"]),
                    "deletion_type_count_after_feasible_joint_class_union": len(candidate["deletion_index_after_feasible_joint_class_union"]),
                    "excluded": candidate["excluded"], "elapsed_cpu_seconds": candidate["elapsed_cpu_seconds"],
                })
                active_id = active_started = None
                save()
            finally:
                committing = False
            if deferred_expiry:
                raise BudgetExpired
            print("complete", len(completed), "/246 source", row["source_id"],
                  "inherited", len(candidate["inherited_branch"]), "newfactor", len(candidate["factor_profile"]),
                  "branches", len(candidate["joint_class"]), "feasible", len(candidate["rationally_feasible_joint_class_index"]),
                  "CPU", round(candidate["elapsed_cpu_seconds"], 4), flush=True)
    except BudgetExpired:
        interrupted_id = active_id
        interrupted_cpu = time.process_time() - active_started if active_started is not None else None
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_handler)
    result = save(final=True)
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("candidate", "input_sha256", "selected_source_id", "completed_source_id",
                                     "retained_source_id", "pending_source_id", "excluded_source_id")}, indent=2))


if __name__ == "__main__":
    main()
