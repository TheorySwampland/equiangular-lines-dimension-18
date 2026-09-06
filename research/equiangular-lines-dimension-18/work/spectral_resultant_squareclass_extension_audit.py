"""Independent audit of all completed B19 inherited-branch norm certificates.

Frozen independent B18 arithmetic supplies the integer norm determinant and
polynomial reconstruction. No producer, Sage, LP, or old support test is run.
Old alternative branches are retained separately throughout this verification.
"""

from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import time

from spectral_resultant_squareclass_screen_audit import (
    affine, audit_factor, monic_remainder, original_deletion, rebuild_parent, require,
)


def inherited_branches(saved, profile, support, support_audit, ordinary, read_bound):
    source_id = profile["source_id"]
    identity = profile["ordinary_record_file"], profile["ordinary_record_sha256"]
    require(support["source_id"] == support_audit["source_id"] == source_id
            and support["complete"] is True and support_audit["audit"] == "pass"
            and support["parent_excluded"] is False and support_audit["parent_excluded"] is False
            and support["ordinary_support_excluded"] is False
            and identity == (support["ordinary_record_file"], support["ordinary_record_sha256"]),
            "complete surviving parent support certificate and ordinary identity")
    require(support["case"][0]["family"] == "ordinary"
            and support["case"][0]["allowed_deletion_index"] == list(range(len(ordinary["deck"])))
            and support["case"][0]["excluded"] is False, "ordinary support case is not an inherited alternative")
    answer, removed, seen = [], [], set()
    compared_columns = 0
    for case_index, case in enumerate(support["case"][1:], 1):
        family, source_name, old_index = case["family"], case["source_file"], case["joint_class_index"]
        identity_key = source_id, family, source_name, old_index
        require(family in ("rank_one", "rank_two") and identity_key not in seen, "unique full old branch identity")
        seen.add(identity_key)
        require(case["excluded"] == any(part["excluded"] for part in case["factor_support"]),
                "old support rejection flag agrees with its frozen factor certificates")
        if case["excluded"]:
            removed.append({"support_case_index": case_index, "family": family,
                            "source_file": source_name, "joint_class_index": old_index})
            continue
        old_source, old_source_hash = read_bound(source_name)
        if isinstance(old_source["candidate"], list):
            matches = [row for row in old_source["candidate"] if row["source_id"] == source_id]
            require(len(matches) == 1, "unique parent in the frozen monolithic old source")
            old = matches[0]
        else:
            require(old_source["complete"] is True and old_source["source_id"] == source_id,
                    "complete old parent checkpoint wrapper")
            old = old_source["candidate"]
        require(old["source_id"] == source_id and old["excluded"] is False,
                "old parent identity and retained source status")
        previous_identity = ((old["record_file"], old["record_sha256"]) if family == "rank_one"
                             else (old["ordinary_record_file"], old["ordinary_record_sha256"]))
        require(previous_identity == identity, "old branch uses the same ordered ordinary deck")
        previous, previous_hash = read_bound(previous_identity[0])
        require(previous_hash == previous_identity[1] and previous["complete"] is True
                and previous["configuration"]["status"] == "rationally feasible"
                and previous["target"] == ordinary["target"]
                and len(previous["deck"]) == len(ordinary["deck"]), "old and current ordinary targets and deck dimensions")
        require(type(old_index) is int and 0 <= old_index < len(old["joint_class"]), "old source-local joint index")
        old_group = old["joint_class"][old_index]
        allowed = case["allowed_deletion_index"]
        require(allowed and allowed == sorted(set(allowed))
                and old_group["configuration"]["status"] == "rationally feasible"
                and allowed == old_group["allowed_deletion_index"], "full original allowed list of each inherited branch")
        for index in allowed:
            require(type(index) is int and 0 <= index < len(ordinary["deck"])
                    and previous["deck"][index] == ordinary["deck"][index],
                    "each ordered old branch column equals the current ordinary column")
        compared_columns += len(allowed)
        answer.append({"support_case_index": case_index, "family": family,
                       "source_file": source_name, "source_sha256": old_source_hash,
                       "joint_class_index": old_index, "allowed_deletion_index": allowed,
                       "ordinary_record_file": previous_identity[0], "ordinary_record_sha256": previous_identity[1],
                       "ordinary_allowed_columns_checked_equal": True})
    require(answer and len(answer) + len(removed) == support["projection_branch_count"]
            == support_audit["projection_branch_count"]
            and len(removed) == support_audit["excluded_projection_branch_count"],
            "all old alternatives partition into strictly rejected and inherited cases")
    require(len({row["family"] for row in answer}) == 1, "old rank-one and rank-two families do not overlap on this parent")
    require(answer == saved["inherited_branch"] and removed == saved["support_excluded_inherited_branch"],
            "complete ordered inherited and support-rejected branch records")
    return answer, removed, compared_columns


def audit_parent(saved, profile, support, support_audit, ordinary, rebuilt, irreducible, read_bound):
    _, minimal, reduced_target, target = rebuilt
    dimension = len(minimal) - 1
    require(saved["source_id"] == profile["source_id"] and saved["complete"] is True
            and saved["distinct_eigenvalue_count"] == dimension
            and saved["minimal_polynomial_descending"] == minimal[::-1], "complete parent and original minimal polynomial")
    deck = ordinary["deck"]
    require(len(deck) == ordinary["deck_size"] == saved["deletion_deck_size"] == profile["deletion_deck_size"]
            and target == [Q(value) for value in ordinary["target"]], "full ordinary deck and reconstructed derivative target")
    require([Q(value, 2 ** dimension) for value in affine(minimal, 2, 11)][::-1]
            == [Q(value) for value in ordinary["squarefree"]], "normalized squarefree polynomial identity")
    inherited, rejected, compared_columns = inherited_branches(
        saved, profile, support, support_audit, ordinary, read_bound)
    original = [original_deletion(poly, dimension) for poly in deck]
    high = [factor for factor in profile["factor"] if factor["simple"] and factor["degree"] >= 3]
    require(high and any(factor["simple"] and factor["degree"] <= 2 for factor in profile["factor"])
            and len(saved["factor_profile"]) == len(high), "all new simple high-degree factors on a mixed parent")
    factors, diagonal = [], []
    for part, factor in zip(saved["factor_profile"], high):
        verified, rows = audit_factor(part, factor, original, minimal, reduced_target, irreducible)
        factors.append(verified)
        diagonal.append(rows)
    class_allowed = [[set(group["allowed_deletion_index_with_zero"]) for group in part["compatible_class"]]
                     for part in saved["factor_profile"]]
    class_positive = [[set(group["positive_deletion_index"]) for group in part["compatible_class"]]
                      for part in saved["factor_profile"]]
    zero = [set(part["zero_deletion_index"]) for part in saved["factor_profile"]]
    expected, omitted_cartesian, expected_omissions = {}, [], []
    inherited_joint_counts = [0] * len(inherited)
    for inherited_index, branch in enumerate(inherited):
        starting = set(branch["allowed_deletion_index"])
        # Independently cover every new factor-class tuple for this particular
        # old alternative. No union or intersection of different old alternatives
        # is substituted for this domain.
        for signature in product(*(range(factor["compatible_class_count"]) for factor in factors)):
            indices, omitted_at = set(starting), None
            for position, choice in enumerate(signature):
                indices &= class_allowed[position][choice]
                if not indices & class_positive[position][choice]:
                    require(indices <= zero[position] and all(
                        monic_remainder(original[i], high[position]["polynomial_descending"][::-1]) == [0]
                        for i in indices), "implicit omitted choice leaves only q-divisible columns")
                    omitted_at = position
                    break
            if omitted_at is None:
                expected[(inherited_index, signature)] = sorted(indices)
                inherited_joint_counts[inherited_index] += 1
            else:
                omitted_cartesian.append({"inherited_branch_index": inherited_index,
                                          "compatible_class_index_by_factor": list(signature),
                                          "zero_target_factor_index": omitted_at})
        # Independently account for the producer's narrower explicit omission
        # list: only a whole prefix with no admissible positive choice is logged.
        prefixes = {(): starting}
        for position, factor in enumerate(factors):
            following = {}
            for signature, indices in prefixes.items():
                choices = [choice for choice in range(factor["compatible_class_count"])
                           if indices & class_positive[position][choice]]
                if not choices:
                    valid_zero = indices & zero[position]
                    require(all(monic_remainder(original[i], high[position]["polynomial_descending"][::-1]) == [0]
                                for i in valid_zero), "whole omitted prefix valid types are all q-divisible")
                    expected_omissions.append({"inherited_branch_index": inherited_index,
                                               "factor_index": position, "prefix_class_index": list(signature),
                                               "reason": "No locally admissible nonzero class remains; zero types alone cannot attain the simple-factor target"})
                for choice in choices:
                    following[signature + (choice,)] = indices & class_allowed[position][choice]
            prefixes = following
        require({signature: sorted(indices) for signature, indices in prefixes.items()}
                == {signature: indices for (old_index, signature), indices in expected.items()
                    if old_index == inherited_index}, "recursive coverage agrees with independent Cartesian coverage")
    require(expected_omissions == saved["omitted_zero_target_prefix"]
            and len(expected) == len(saved["joint_class"]), "all explicit omissions and final joint branches present")
    seen, feasible, verified_groups = set(), [], []
    farkas_count = farkas_columns = fractional_count = 0
    old_feasible_counts = [0] * len(inherited)
    for joint_index, group in enumerate(saved["joint_class"]):
        key = group["inherited_branch_index"], tuple(group["compatible_class_index_by_factor"])
        require(key in expected and key not in seen, "unique old-branch/new-class identity")
        seen.add(key)
        allowed = expected[key]
        require(group["allowed_deletion_index"] == allowed, "complete allowed old-branch/new-class intersection")
        configuration = group["configuration"]
        if configuration["status"] == "infeasible":
            certificate = [Q(value) for value in configuration["certificate"]]
            require(len(certificate) == dimension, "full Farkas vector dimension")
            require(all(sum(a * b for a, b in zip(certificate, deck[i])) >= 0 for i in allowed),
                    "every inherited joint Farkas column has nonnegative value")
            margin = sum(a * b for a, b in zip(certificate, target))
            require(margin < 0 and margin == Q(configuration["margin"]), "strict exact full-target Farkas inequality")
            farkas_count += 1
            farkas_columns += len(allowed)
            verified_groups.append({"joint_class_index": joint_index, "inherited_branch_index": key[0],
                                    "status": "infeasible", "verified_column_count": len(allowed), "margin": str(margin)})
        elif configuration["status"] == "rationally feasible":
            witness = configuration["witness"]
            indices = [row[0] for row in witness]
            counts = [Q(row[1]) for row in witness]
            require(len(indices) == len(set(indices)) and all(i in allowed for i in indices)
                    and all(value > 0 for value in counts) and sum(counts) == 59,
                    "positive rational 59-coordinate witness on this inherited joint domain")
            for j, wanted in enumerate(target):
                require(sum(value * deck[i][j] for i, value in zip(indices, counts)) == wanted,
                        "witness satisfies every full derivative coefficient")
            fractional = any(value.denominator != 1 for value in counts)
            fractional_count += fractional
            feasible.append(joint_index)
            old_feasible_counts[key[0]] += 1
            verified_groups.append({"joint_class_index": joint_index, "inherited_branch_index": key[0],
                                    "status": "rationally feasible", "verified_coefficient_count": dimension,
                                    "fractional_witness": fractional})
        else:
            raise ValueError("unknown joint configuration status")
    require(seen == set(expected) and feasible == saved["rationally_feasible_joint_class_index"]
            and saved["excluded"] == (not feasible), "complete all-old-alternative parent exclusion criterion")
    inherited_union = sorted({i for branch in inherited for i in branch["allowed_deletion_index"]})
    local = [i for i in range(len(deck)) if all(part[i]["sign_matches_derivative_resultant"]
                                              and part[i]["square_class_divides_derivative_norm"] for part in diagonal)]
    intersection = sorted(set(inherited_union) & set(local))
    final = sorted({i for j in feasible for i in saved["joint_class"][j]["allowed_deletion_index"]})
    require(inherited_union == saved["deletion_index_in_inherited_branch_union"]
            and local == saved["deletion_index_after_local_divisibility"]
            and intersection == saved["deletion_index_after_inherited_and_local_intersection"]
            and final == saved["deletion_index_after_feasible_joint_class_union"]
            and set(final) <= set(intersection), "all four distinct compression statistics reconstructed")
    require(saved["uses_inherited_branch_union_as_lp_domain"] is False
            and saved["support_moment_intervals_added_to_lp"] is False
            and saved["original_integer_normalization_used"] is True and saved["uses_prime_factorization"] is False,
            "precise inherited-branch relaxation and arithmetic scope flags")
    old_branch_report = [{"inherited_branch_index": i, "support_case_index": row["support_case_index"],
                          "family": row["family"], "source_file": row["source_file"],
                          "source_sha256": row["source_sha256"], "joint_class_index": row["joint_class_index"],
                          "original_allowed_column_count": len(row["allowed_deletion_index"]),
                          "joint_class_count": inherited_joint_counts[i],
                          "rationally_feasible_joint_class_count": old_feasible_counts[i],
                          "complete": True, "excluded_after_new_norm_conditions": old_feasible_counts[i] == 0}
                         for i, row in enumerate(inherited)]
    return {
        "source_id": saved["source_id"], "complete": True,
        "inherited_branch_coverage_complete": True, "factor_certificate_coverage_complete": True,
        "joint_certificate_coverage_complete": True, "distinct_eigenvalue_count": dimension,
        "deletion_deck_size": len(deck), "simple_high_degree_factor_count": len(high),
        "inherited_branch_count": len(inherited), "inherited_branch_family": inherited[0]["family"],
        "support_rejected_old_projection_branch_count": len(rejected),
        "verified_inherited_ordered_column_count": compared_columns,
        "inherited_branch": old_branch_report, "factor_profile": factors,
        "diagonal_resultant_count": sum(row["verified_diagonal_resultant_count"] for row in factors),
        "zero_resultant_count": sum(row["zero_resultant_count"] for row in factors),
        "sign_rejected_diagonal_count": sum(row["sign_rejected_diagonal_count"] for row in factors),
        "arithmetic_rejected_diagonal_count": sum(row["arithmetic_rejected_diagonal_count"] for row in factors),
        "maximum_diagonal_resultant_bit_length": max(row["maximum_diagonal_resultant_bit_length"] for row in factors),
        "joint_class_count": len(expected), "omitted_zero_target_prefix_count": len(expected_omissions),
        "omitted_zero_target_prefix": expected_omissions,
        "omitted_cartesian_zero_target_class_count": len(omitted_cartesian),
        "omitted_cartesian_zero_target_class": omitted_cartesian,
        "verified_farkas_count": farkas_count, "verified_farkas_column_count": farkas_columns,
        "rationally_feasible_joint_class_count": len(feasible), "fractional_rational_witness_count": fractional_count,
        "verified_joint_class": verified_groups, "deletion_type_count_in_inherited_branch_union": len(inherited_union),
        "deletion_type_count_after_local_divisibility": len(local),
        "deletion_type_count_after_inherited_and_local_intersection": len(intersection),
        "deletion_type_count_after_feasible_joint_class_union": len(final), "excluded": not feasible,
    }


def verify_metadata(meta, candidate, filename, digest):
    expected = {
        "source_id": candidate["source_id"], "complete": True, "record_file": filename, "record_sha256": digest,
        "ordinary_record_file": candidate["ordinary_record_file"], "ordinary_record_sha256": candidate["ordinary_record_sha256"],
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
    }
    require(meta == expected, "entire complete-parent metadata reconstruction")


def main():
    started = time.process_time()
    work = Path(__file__).resolve().parent
    manifest_name = "spectral_resultant_squareclass_extension.json"
    manifest_raw = (work / manifest_name).read_bytes()
    manifest = json.loads(manifest_raw)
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
        "spectral_resultant_squareclass_extension.py": "1d18769b8dbaccb28b0eca1bd3dcb57bf32a9732805b4e1d7d8a7fd46b8a1122",
    }
    require(set(manifest["input_sha256"]) == set(fixed), "exact sixteen-file producer input set")
    raw = {name: (work / name).read_bytes() for name in fixed}
    hashes = {name: sha256(value).hexdigest() for name, value in raw.items()}
    require(hashes == fixed == manifest["input_sha256"], "all fixed input fingerprints including final B18 audit gate")
    require(sha256(manifest_raw).hexdigest() == "0d7ca710ef8cc5150489b155c85795807e829ca8fb3f88c5d75355635122d1b2",
            "fixed complete extension manifest")
    helper_fixed = {
        "spectral_resultant_squareclass_screen_audit.py": "91b1323090ea73ffdd649901aed6888e8ac0b6fa883eb0a84f2e9cba6fce3525",
        "spectral_resultant_squareclass_profile_audit.py": "fbb95b370340380479148ae62b27b65762adf4e787edb9da943d3a16e97976c4",
        "spectral_low_rank_projection_example_audit.py": "fd1cfaf84bef25bef2dd8c9f8b25578040da8e089ce02b99799e1e5f70bee761",
        "spectral_resultant_squareclass_profile.py": "71cba36b28709ecf1a891c3e07ba2ae45faea346c62fb99cd8f25dcc64372703",
    }
    helper_hashes = {name: sha256((work / name).read_bytes()).hexdigest() for name in helper_fixed}
    require(helper_hashes == helper_fixed, "frozen independent arithmetic dependency chain and profile provenance")
    data = {name: json.loads(value) for name, value in raw.items() if name.endswith(".json")}
    baseline = data["spectral_exclusion_summary_resultant.json"]
    baseline_audit = data["spectral_exclusion_summary_resultant_audit.json"]
    support = data["spectral_projection_support.json"]
    support_audit = data["spectral_projection_support_audit.json"]
    profile = data["spectral_resultant_squareclass_profile.json"]
    profile_audit = data["spectral_resultant_squareclass_profile_audit.json"]
    require(baseline["summary_complete"] and baseline["remaining_count"] == baseline_audit["remaining_count"] == 315
            and baseline_audit["audit_complete"] and baseline_audit["freeze_recommended"]
            and baseline_audit["artifact_sha256"]["spectral_exclusion_summary_resultant.json"]
            == hashes["spectral_exclusion_summary_resultant.json"]
            and baseline_audit["audit_script_sha256"] == hashes["spectral_exclusion_summary_resultant_audit.py"],
            "final frozen B18 summary and independent audit bound")
    require(support["complete"] and support["completed_count"] == support_audit["completed_parent_count"] == 577
            and support["pending_source_id"] == [] and support_audit["audit_complete"]
            and support_audit["audit"] == "pass" and support_audit["failure"] is None
            and support_audit["source_sha256"] == hashes["spectral_projection_support.json"]
            and support_audit["audit_source_sha256"] == hashes["spectral_projection_support_audit.py"]
            and support_audit["branch_source_coverage_and_ordinary_index_binding_checked"]
            and support_audit["verified_input_sha256"] == support["input_sha256"], "complete independently audited old support branches")
    require(baseline_audit["support_original_branch_source_and_ordinary_index_identity_match"]
            and baseline_audit["support_independently_audited_parent_count"] == 577
            and baseline_audit["support_original_branch_count"] == 727
            and all(baseline["input_sha256"][name] == value for name, value in hashes.items()
                    if name.startswith("spectral_projection_support")), "final summary includes the exact frozen support evidence")
    all_hashes = {**hashes, **helper_hashes}
    require(profile["factor_profile_complete"] and profile_audit["audit_complete"] and profile_audit["factor_profile_complete"]
            and profile["completed_factor_profile_count"] == 577
            and all(all_hashes[name] == value for name, value in profile_audit["artifact_sha256"].items()),
            "frozen complete factor and fixed-resultant audit")
    profile_rows = {row["source_id"]: row for row in profile["candidate"]}
    audited_profile_rows = {row["source_id"]: row for row in profile_audit["candidate"]}
    support_rows = {row["source_id"]: row for row in support["candidate"]}
    support_audited = {row["source_id"]: row for row in support_audit["candidate"]}
    baseline_rows = {row["source_id"]: row for row in baseline["candidate"] if row["remain"]}
    remaining = baseline["remaining_source_id"]
    require(len(remaining) == len(set(remaining)) == 315 and set(remaining) == set(baseline_rows), "all B18 surviving parent identities")
    selected = sorted((source_id for source_id in remaining
                       if any(factor["simple"] and factor["degree"] <= 2 for factor in profile_rows[source_id]["factor"])
                       and any(factor["simple"] and factor["degree"] >= 3 for factor in profile_rows[source_id]["factor"])),
                      key=lambda source_id: (profile_rows[source_id]["deletion_deck_size"], source_id))
    require(selected == manifest["selected_source_id"] and len(selected) == manifest["selected_count"] == 246
            and manifest["baseline_remaining_count"] == 315, "independent exact mixed-factor B19 selection")
    planned_old = [case for source_id in selected for case in support_rows[source_id]["case"][1:]]
    planned_inherited = [case for case in planned_old if not case["excluded"]]
    require(len(planned_old) == manifest["selected_old_projection_branch_count"] == 597
            and sum(case["excluded"] for case in planned_old)
            == manifest["selected_support_rejected_old_projection_branch_count"] == 163
            and len(planned_inherited) == manifest["selected_inherited_branch_count"] == 434
            and Counter(case["family"] for case in planned_inherited) == {"rank_one": 358, "rank_two": 76}
            and sum(sum(factor["simple"] and factor["degree"] >= 3 for factor in profile_rows[i]["factor"])
                    for i in selected) == manifest["selected_simple_high_degree_factor_count"] == 247,
            "all hard-coded planned factor and branch totals independently reconstructed")
    require(manifest["assessment_complete"] is True and manifest["fragment_complete"] is True
            and manifest["completed_count"] == 246 and manifest["completed_source_id"] == selected
            and [row["source_id"] for row in manifest["candidate"]] == selected
            and manifest["pending_source_id"] == [] and manifest["interrupted_source_id"] is None
            and manifest["interrupted_candidate_cpu_seconds"] is None, "all 246 parents complete in the one final fragment")
    irreducible = {tuple(row["polynomial_descending"]) for row in profile_audit["irreducible_factor"] if row["irreducible"] is True}
    for source_id in selected:
        row, audited = profile_rows[source_id], audited_profile_rows[source_id]
        require(audited["complete"] and row["factor"] == audited["factor"]
                and all(tuple(factor["polynomial_descending"]) in irreducible for factor in row["factor"]),
                "all selected factor irreducibility and multiplicity certificates inherited exactly")
    ordinary_manifest = data["spectral_deletion_resume.json"]
    ordinary_audit = data["spectral_deletion_resume_audit.json"]
    source = data["spectral_general_enum.json"]
    require(ordinary_audit["complete"] and ordinary_audit["manifest_sha256"] == hashes["spectral_deletion_resume.json"]
            and ordinary_audit["source_sha256"] == ordinary_manifest["source_sha256"] == hashes["spectral_general_enum.json"]
            and baseline["source_sha256"] == hashes["spectral_general_enum.json"], "ordinary and final baseline source identity")
    ordinary_rows = {row["source_id"][0]: row for row in ordinary_manifest["candidate"] if row["complete"]}
    ordinary_checked = {row["spectrum_key"]: row for row in ordinary_audit["candidate"]}
    bound_cache, bound_hashes = {}, {}
    def read_bound(name):
        if name not in bound_cache:
            content = (work / name).read_bytes()
            digest = sha256(content).hexdigest()
            require(digest == support["input_sha256"][name] == support_audit["verified_input_sha256"][name],
                    "each consumed old source or ordinary byte hash independently rechecked")
            bound_cache[name] = json.loads(content), digest
            bound_hashes[name] = digest
        return bound_cache[name]
    answer, checkpoint_hashes, ordinary_hashes = [], {}, {}
    for meta in manifest["candidate"]:
        source_id = meta["source_id"]
        filename = "spectral_resultant_squareclass_extension_record/source-" + str(source_id) + ".json"
        require(meta["complete"] is True and meta["record_file"] == filename, "complete checkpoint path")
        content = (work / filename).read_bytes()
        digest = sha256(content).hexdigest()
        require(digest == meta["record_sha256"], "complete new checkpoint byte hash")
        wrapper = json.loads(content)
        require(wrapper["format"] == 1 and wrapper["complete"] is True and wrapper["source_id"] == source_id
                and wrapper["input_sha256"] == hashes, "new complete parent checkpoint identity and all static inputs")
        candidate = wrapper["candidate"]
        require(candidate["source_id"] == source_id, "new inner parent identity")
        verify_metadata(meta, candidate, filename, digest)
        row, old, baseline_row = profile_rows[source_id], ordinary_rows[source_id], baseline_rows[source_id]
        coefficient = source["polynomial"][source_id - 1]["coefficient"]
        key = sha256(json.dumps(coefficient, separators=(",", ":")).encode()).hexdigest()
        checked = ordinary_checked[key]
        require(old["spectrum_key"] == key and old["source_id"] == checked["source_id"] == [source_id]
                and old["configuration_status"] == checked["status"] == "rationally feasible", "ordinary source coefficient identity")
        name = candidate["ordinary_record_file"]
        record, record_hash = read_bound(name)
        require(name == meta["ordinary_record_file"] == row["ordinary_record_file"] == old["record_file"]
                == baseline_row["ordinary_record_file"]
                and record_hash == candidate["ordinary_record_sha256"] == meta["ordinary_record_sha256"]
                == row["ordinary_record_sha256"] == checked["record_sha256"] == baseline_row["ordinary_record_sha256"],
                "new checkpoint/profile/baseline/ordinary-audit paths and byte hashes all agree")
        require(record["complete"] and record["configuration"]["status"] == "rationally feasible"
                and record["F_coefficient"] == coefficient and record["spectrum_key"] == key
                and record["deck_size"] == old["deck_size"] == checked["deck_size"], "full original ordinary record")
        rebuilt = rebuild_parent(coefficient, row)
        verified = audit_parent(candidate, row, support_rows[source_id], support_audited[source_id],
                                record, rebuilt, irreducible, read_bound)
        verified.update({"record_file": filename, "record_sha256": digest,
                         "ordinary_record_file": name, "ordinary_record_sha256": record_hash})
        answer.append(verified)
        checkpoint_hashes[filename] = digest
        ordinary_hashes[name] = record_hash
    directory = work / "spectral_resultant_squareclass_extension_record"
    require({str(path.relative_to(work)) for path in directory.glob("*.json")} == set(checkpoint_hashes),
            "all 246 new checkpoint files exactly represented")
    temporaries = sorted(str(path.relative_to(work)) for path in directory.glob("*.tmp"))
    require(temporaries == [], "no incomplete temporary checkpoint")
    metadata_counters = ["simple_high_degree_factor_count", "inherited_branch_count", "support_rejected_old_projection_branch_count",
                         "deletion_deck_size", "diagonal_resultant_count", "joint_class_count", "rationally_feasible_joint_class_count",
                         "omitted_zero_target_prefix_count", "deletion_type_count_in_inherited_branch_union",
                         "deletion_type_count_after_local_divisibility", "deletion_type_count_after_inherited_and_local_intersection",
                         "deletion_type_count_after_feasible_joint_class_union"]
    audit_counters = ["verified_inherited_ordered_column_count", "zero_resultant_count", "sign_rejected_diagonal_count",
                      "arithmetic_rejected_diagonal_count", "omitted_cartesian_zero_target_class_count",
                      "verified_farkas_count", "verified_farkas_column_count", "fractional_rational_witness_count"]
    summary = {key: sum(row[key] for row in answer) for key in metadata_counters + audit_counters}
    require(all(summary[key] == manifest["completed_" + key] for key in metadata_counters),
            "every manifest completed counter independently reconstructed")
    require([summary[key] for key in ("simple_high_degree_factor_count", "inherited_branch_count",
                                     "support_rejected_old_projection_branch_count", "deletion_deck_size",
                                     "diagonal_resultant_count", "joint_class_count", "rationally_feasible_joint_class_count")]
            == [247, 434, 163, 236355, 236803, 2616, 63]
            and summary["verified_farkas_count"] == 2553 and summary["fractional_rational_witness_count"] == 53,
            "full factor, inherited alternative, determinant, and certificate totals")
    exclusions = sorted(row["source_id"] for row in answer if row["excluded"])
    retained = sorted(row["source_id"] for row in answer if not row["excluded"])
    require(exclusions == manifest["excluded_source_id"] and len(exclusions) == 196
            and retained == manifest["retained_source_id"] and len(retained) == 50
            and set(exclusions) <= set(remaining), "196 disjoint new whole-parent exclusions and 50 retained selected parents")
    omissions = [{"source_id": row["source_id"], **item} for row in answer for item in row["omitted_zero_target_prefix"]]
    require(len(omissions) == 1 and omissions[0]["source_id"] == 1043
            and omissions[0]["inherited_branch_index"] == 0 and omissions[0]["factor_index"] == 1
            and omissions[0]["prefix_class_index"] == [2], "single explicit whole-prefix omission")
    require([summary[key] for key in ("deletion_type_count_in_inherited_branch_union", "deletion_type_count_after_local_divisibility",
                                     "deletion_type_count_after_inherited_and_local_intersection", "deletion_type_count_after_feasible_joint_class_union")]
            == [168139, 12089, 7936, 1070], "separate old-union, local-norm, intersection, and feasible-union statistics")
    require(manifest["uses_prime_factorization"] is False and manifest["uses_inherited_branch_union_as_lp_domain"] is False
            and manifest["support_moment_intervals_added_to_lp"] is False
            and 0 < manifest["budget_cpu_seconds"] <= 28 and 0 < manifest["elapsed_cpu_seconds_including_import"] < 30
            and sum(row["elapsed_cpu_seconds"] for row in manifest["candidate"])
            == manifest["complete_candidate_cpu_seconds"] <= manifest["elapsed_cpu_seconds_including_import"],
            "one authorized bounded fragment, exact reported CPU accounting, and no strengthened unreported LP")
    family_count = Counter()
    for row in answer:
        family_count[row["inherited_branch_family"]] += row["inherited_branch_count"]
    require(family_count == {"rank_one": 358, "rank_two": 76}, "inherited branch families preserved")
    outside = sorted(set(remaining) - set(selected))
    output = {
        "audit_complete": True, "audited_assessment_complete": True,
        "independent_standard_library_verifier": True, "imports_producer_sage_or_lp_solver": False,
        "linear_programs_run": False, "old_support_or_projection_math_rerun": False,
        "uses_prime_factorization": False, "deletion_decks_reenumerated": False,
        "artifact_sha256": {manifest_name: sha256(manifest_raw).hexdigest(),
                            Path(__file__).name: sha256(Path(__file__).read_bytes()).hexdigest()},
        "input_sha256": hashes, "independent_arithmetic_and_profile_sha256": helper_hashes,
        "verified_consumed_inherited_input_sha256": bound_hashes,
        "checkpoint_sha256": checkpoint_hashes, "ordinary_record_sha256": ordinary_hashes,
        "baseline_remaining_count": 315, "selected_count": 246, "selected_source_id": selected,
        "completed_count": 246, "completed_source_id": selected, "pending_source_id": [], "interrupted_source_id": None,
        "checkpoint_file_count": 246, "complete_checkpoint_discovery_matches_manifest": True,
        "ignored_temporary_file": temporaries, "verified_fragment_count": 1,
        "fragment_reported_total_cpu_seconds": manifest["elapsed_cpu_seconds_including_import"],
        "selected_old_projection_branch_count": 597, "inherited_branch_family_count": dict(family_count), **summary,
        "omitted_zero_target_prefix": omissions,
        "maximum_diagonal_resultant_bit_length": max(row["maximum_diagonal_resultant_bit_length"] for row in answer),
        "excluded_count": len(exclusions), "excluded_source_id": exclusions,
        "retained_count": len(retained), "retained_source_id": retained,
        "out_of_scope_remaining_count": len(outside), "out_of_scope_remaining_source_id": outside,
        "remaining_count_after_this_batch": len(remaining) - len(exclusions),
        "uses_inherited_branch_union_as_lp_domain": False, "support_moment_intervals_added_to_lp": False,
        "candidate": answer, "elapsed_cpu_seconds": time.process_time() - started,
        "limitation": "All 246 selected parents inherit every surviving audited old alternative separately. All new norm and joint certificates are checked; 196 whole parents are excluded. The 50 retained selected parents have only rational count witnesses, and the other 69 B18 survivors were not screened. Old support-count interval constraints are not added to the new LP.",
    }
    (work / "spectral_resultant_squareclass_extension_audit.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items()
                      if key not in ("candidate", "checkpoint_sha256", "ordinary_record_sha256",
                                     "verified_consumed_inherited_input_sha256", "selected_source_id", "completed_source_id",
                                     "excluded_source_id", "retained_source_id", "out_of_scope_remaining_source_id")}, indent=2))


if __name__ == "__main__":
    main()
