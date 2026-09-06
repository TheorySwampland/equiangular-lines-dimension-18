"""Read-only B25 four-parent scope inventory; no mathematical classification."""

import time
import hashlib
import json
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = Path(__file__).with_suffix(".json")
SELECTED = [80, 263, 282, 23]
FIXED = {
    "spectral_exclusion_summary_quadratic.json": "5f65bb6830f745428aeb7c10f32fc86efbff472b805c7a91a784b5e524c9cb52",
    "spectral_exclusion_summary_quadratic_audit.json": "e1120f35383e57e7f33b92cfe499882ea820ba2f1d39be2ed8b426227316af2b",
    "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    "spectral_resultant_squareclass_profile_audit.json": "6849ac7fd8edaa4ef09ebc785a50592ce1e0fbf09714ca74f8cd53961c8711d9",
    "spectral_projection_support.json": "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
    "spectral_projection_support_audit.json": "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
    "spectral_quadratic_field.py": "1d7bc916c8f0a4e2f9ed8a6a0a017e969abe2c02ef9fd144adce9379974a462b",
}
FROZEN_B23 = {
    "spectral_quadratic_field_extension.py": "f2245c3cfd8801864eebe4537e806db4f0f22851345ad914d30732c28a462388",
    "spectral_quadratic_field_extension_audit.json": "c077025c268a466e7c3a3a049b8bceb14b0b1e63cb0c1490f28caaee7b113747",
    "spectral_quadratic_field_extension_audit.py": "f082b0b6add1bf69ab42b102ed97c94e053ae8a8ea3b3e096900d7e89b1eea26",
    "spectral_quadratic_field_extension_frame.json": "75a2a64284b1c0cf9ae843a49cadda540d37d9374cd75bfd22ab6a122a589c27",
    "spectral_quadratic_field_extension_frame.py": "082623572b51352355cf6e8cc9b07baded96291f69283a9085dd0b7f8348d998",
    "spectral_quadratic_field_extension_next_audit.json": "3d34e0b29bf5dfbed0ad1fb6546440d475766734adb3acff6a4fc3efab8fdb44",
    "spectral_quadratic_field_extension_next_audit.py": "dc4d50f92334388abb8c02031570b1cd79a0b9cd266bc9654acb707ff4f43dc6",
    "spectral_quadratic_field_extension_next_frame.json": "6b8ad644197a935c78652779877dddf50396b88a8711a952a60bba8533aed11f",
    "spectral_quadratic_field_extension_next_frame.py": "955d6d76392c86b21b80a13026330a53db6ab6b3d81405856f2daf7ef92e6b80",
    "spectral_quadratic_field_extension_next_profile.json": "4bc05b652e60f2310f80d0627a8dc167a689cabf86298dff925ba56ef74810f6",
    "spectral_quadratic_field_extension_next_profile.py": "0c662156aee43ca2d9c4082cc4419cf3dce53b8d76c7c8680e4430f22f58aa72",
    "spectral_quadratic_field_extension_profile.json": "1afc7ca358bcd83ae3dc73374e45a2d21b17003079f6eedb7a376f504c91ee9f",
    "spectral_quadratic_field_extension_profile.md": "48ebc8cf53320f0f5bccfb94d5ec17077a3aaab46508db2a6743a68c0e8b6783",
    "spectral_quadratic_field_extension_profile.py": "81eb8daaeb9faf8e1c1de14659b23976ff5dd1e34a73270e1262132e34ca8d73",
    "spectral_quadratic_field_extension_tail_audit.json": "2cb140ac225b4c053e31750eb0cbc367a5f03dff7fcf03aeebf06bddbe612380",
    "spectral_quadratic_field_extension_tail_audit.py": "ea498db777ebb484266dc8b5c76a0318825a91594b122b24834bcc345e795ad0",
    "spectral_quadratic_field_extension_tail_frame.json": "308dc41a92a939a7f52d06856de14e290322e6721235964fd1df24a4f447482f",
    "spectral_quadratic_field_extension_tail_frame.py": "008b8472865b4c4df85c117a70c4d54f4c13ab251d1f5355a47d4da87fcfc09f",
    "spectral_quadratic_field_extension_tail_profile.json": "0b6159ecfe0696bb5b66e5d91fa853aec23e9089d8bd661253c8bbd0fd1038ff",
    "spectral_quadratic_field_extension_tail_profile.py": "424a0be3f8138e88f9699cf7e3d79e7a3dea35a04a9072c1fb18f9f7f1f0710a",
}
B24_MANIFEST = "spectral_quadratic_field_remaining_input.json"
B24_MANIFEST_SHA256 = "1a7f1f36c36d52290f884010d0ffb66d9f0b85c8524f4e0c7fe68fa6609c64d2"
cache = {}
input_sha256 = {}


def read(name, expected=None):
    if name not in cache:
        raw = (WORK / name).read_bytes()
        cache[name] = (json.loads(raw) if name.endswith(".json") else raw, hashlib.sha256(raw).hexdigest())
    value, sha = cache[name]
    assert expected is None or sha == expected, name
    input_sha256[name] = sha
    return value


def run():
    for name, sha in (FIXED | FROZEN_B23).items():
        read(name, sha)
    baseline = read("spectral_exclusion_summary_quadratic.json")
    baseline_audit = read("spectral_exclusion_summary_quadratic_audit.json")
    assert baseline["summary_complete"] and baseline["frozen_batch"] == "B22" and baseline["remaining_count"] == 50
    assert baseline_audit["audit_complete"] and baseline_audit["freeze_recommended"]
    assert baseline_audit["remaining_source_id"] == baseline["remaining_source_id"]
    assert baseline_audit["artifact_sha256"]["spectral_exclusion_summary_quadratic.json"] == FIXED["spectral_exclusion_summary_quadratic.json"]
    for name, sha in baseline_audit["artifact_sha256"].items():
        read(name, sha)
    read("spectral_exclusion_summary_quadratic_audit.py", baseline_audit["audit_script_sha256"])
    profile = read("spectral_resultant_squareclass_profile.json")
    profile_audit = read("spectral_resultant_squareclass_profile_audit.json")
    support = read("spectral_projection_support.json")
    support_audit = read("spectral_projection_support_audit.json")
    assert profile["factor_profile_complete"] and profile_audit["audit_complete"]
    assert profile_audit["artifact_sha256"]["spectral_resultant_squareclass_profile.json"] == FIXED["spectral_resultant_squareclass_profile.json"]
    assert support["complete"] and support_audit["audit_complete"] and support_audit["failure"] is None
    assert support_audit["source_sha256"] == FIXED["spectral_projection_support.json"]
    assert support_audit["verified_input_sha256"] == support["input_sha256"]
    assert support_audit["branch_source_coverage_and_ordinary_index_binding_checked"]
    old_completed, old_excluded = set(), set()
    for stem in ("spectral_quadratic_field_extension", "spectral_quadratic_field_extension_next", "spectral_quadratic_field_extension_tail"):
        audit = read(stem + "_audit.json")
        assert audit["audit_complete"] and audit["profile_audit_complete"] and audit["frame_audit_complete"]
        assert audit["failure"] is None and audit["audit"] == "pass"
        assert audit["source_sha256"] == FROZEN_B23[stem + "_frame.json"]
        assert audit["profile_sha256"] == FROZEN_B23[stem + "_profile.json"]
        assert old_completed.isdisjoint(audit["completed_source_id"])
        old_completed.update(audit["completed_source_id"])
        old_excluded.update(audit["excluded_source_id"])
    assert len(old_completed) == 15
    assert sorted(old_excluded) == [29, 45, 56, 64, 98, 99, 106, 116, 128, 189, 231, 281, 1024]
    old_b23_completed, old_b23_excluded = sorted(old_completed), sorted(old_excluded)
    accepted = read(B24_MANIFEST, B24_MANIFEST_SHA256)
    assert accepted["manifest_complete"] and accepted["independent_audit_complete"]
    assert accepted["frozen_b23_artifact_sha256"] == FROZEN_B23
    frozen_b24 = {B24_MANIFEST: B24_MANIFEST_SHA256, **accepted["frozen_new_artifact_sha256"]}
    assert len(frozen_b24) == 18
    for name, sha in frozen_b24.items():
        read(name, sha)
    previous = read("spectral_quadratic_field_remaining_profile.json")
    previous_audit = read("spectral_quadratic_field_remaining_audit.json")
    assert previous["complete"] and previous["assessment_complete"] and previous["failure"] is None
    assert previous_audit["audit_complete"] and previous_audit["profile_audit_complete"] and previous_audit["frame_audit_complete"]
    assert previous_audit["failure"] is None and previous_audit["audit"] == "pass"
    assert previous_audit["profile_sha256"] == frozen_b24["spectral_quadratic_field_remaining_profile.json"]
    assert previous_audit["source_sha256"] == frozen_b24["spectral_quadratic_field_remaining_frame.json"]
    assert previous_audit["completed_source_id"] == previous["completed_source_id"] == [75, 712, 79, 217, 673]
    assert previous_audit["excluded_source_id"] == [712, 673]
    assert previous["preceding_completed_source_id"] == old_b23_completed
    assert old_completed.isdisjoint(previous["completed_source_id"])
    old_completed.update(previous["completed_source_id"])
    old_excluded.update(previous_audit["excluded_source_id"])
    assert sorted(old_completed) == previous["collection_completed_source_id"]
    assert len(old_completed) == 20 and len(old_excluded) == 15
    assert set(SELECTED) <= set(previous["collection_pending_source_id"])
    assert sorted(set(previous["collection_pending_source_id"]) - set(SELECTED)) == [296, 586, 778, 1042]
    assert set(SELECTED) <= set(baseline["remaining_source_id"])
    assert set(SELECTED).isdisjoint(old_completed | old_excluded | {120})
    meta = {r["source_id"]: r for r in profile["candidate"]}
    sup = {r["source_id"]: r for r in support["candidate"]}
    checked = {r["source_id"]: r for r in support_audit["candidate"]}
    rows = []
    for sid in SELECTED:
        m, s = meta[sid], sup[sid]
        assert m["has_simple_integer_root"] and m["has_simple_quadratic_factor"] and not m["has_simple_factor_of_degree_at_least_three"]
        assert s["complete"] and not s["parent_excluded"] and not s["ordinary_support_excluded"]
        assert checked[sid]["audit"] == "pass" and not checked[sid]["parent_excluded"]
        ordinary_name, ordinary_sha = m["ordinary_record_file"], m["ordinary_record_sha256"]
        assert (ordinary_name, ordinary_sha) == (s["ordinary_record_file"], s["ordinary_record_sha256"])
        assert support["input_sha256"][ordinary_name] == ordinary_sha
        ordinary = read(ordinary_name, ordinary_sha)
        assert ordinary["complete"] and len(ordinary["deck"]) == m["deletion_deck_size"]
        factors = []
        for j, factor in enumerate(m["factor"]):
            if not factor["simple"] or factor["degree"] != 2:
                continue
            matches = [k for k, support_factor in enumerate(s["factor"])
                       if support_factor["factor_x_descending"] == factor["polynomial_descending"]]
            assert len(matches) == 1
            k = matches[0]
            assert s["factor"][k]["multiplicity"] == factor["multiplicity"] == 1
            factors.append({"factor_index_in_metadata": j, "factor_index_in_support": k, **factor})
        branches, rejected = [], []
        for case_index, case in enumerate(s["case"][1:], 1):
            identity = {"support_case_index": case_index, "family": case["family"], "source_file": case["source_file"], "projection_joint_class_index": case["joint_class_index"]}
            assert identity["family"] == "rank_one"
            source_sha = support["input_sha256"][identity["source_file"]]
            source = read(identity["source_file"], source_sha)
            identity["source_sha256"] = source_sha
            if case["excluded"]:
                rejected.append(identity)
                continue
            old = next(r for r in source["candidate"] if r["source_id"] == sid) if isinstance(source["candidate"], list) else source["candidate"]
            assert old["source_id"] == sid and not old["excluded"]
            assert (old["record_file"], old["record_sha256"]) == (ordinary_name, ordinary_sha)
            assert old["minimal_polynomial_descending"] == m["minimal_polynomial_descending"]
            old_joint = old["joint_class"][case["joint_class_index"]]
            allowed = case["allowed_deletion_index"]
            assert allowed == old_joint["allowed_deletion_index"] == sorted(set(allowed)) and allowed
            assert old_joint["configuration"]["status"] == "rationally feasible"
            assert all(0 <= i < len(ordinary["deck"]) for i in allowed)
            n = len(allowed)
            factor_inventory = []
            cartesian_bound = 1
            for position, factor in enumerate(factors):
                found = [f for f in case["factor_support"] if f["factor_index"] == factor["factor_index_in_support"]]
                assert len(found) == 1
                fs = found[0]
                positive, zero = fs["positive_deletion_type_count"], fs["zero_deletion_type_count"]
                assert positive > 0 and positive + zero == n
                factor_inventory.append({"factor_position": position,
                                         "factor_index_in_metadata": factor["factor_index_in_metadata"],
                                         "factor_index_in_support": factor["factor_index_in_support"],
                                         "factor_polynomial_descending": factor["polynomial_descending"],
                                         "positive_type_count": positive, "zero_type_count": zero})
                cartesian_bound *= positive
            if len(factor_inventory) == 1:
                assert factor_inventory[0]["zero_type_count"] == 0
                live_bound = column_bound = n
                omitted_bound = 0
            else:
                assert sid == 282 and len(factor_inventory) == 2
                assert [(f["positive_type_count"], f["zero_type_count"]) for f in factor_inventory] == [(188, 2), (190, 0)]
                # Each live leaf contains a type positive at both factors; such a
                # type belongs to only one signature. The two first-factor zeros
                # may each occur in every first-factor class.
                live_bound = 188
                column_bound = 188 + 2 * 188
                # If the class counts are a<=188,b<=190, at least max(a,b-2)
                # signatures are live. The maximum of a*b-max(a,b-2) is 35532.
                omitted_bound = 188 * 190 - 188
            branches.append({"inherited_branch_index": len(branches), **identity, "allowed_deletion_index": allowed,
                             "type_count": n, "simple_quadratic_factor_count": len(factors),
                             "all_pair_comparison_bound": len(factors) * n * (n - 1) // 2,
                             "factor_support_inventory": factor_inventory,
                             "nonzero_comparison_bound": sum(f["positive_type_count"] * (f["positive_type_count"] - 1) // 2 for f in factor_inventory),
                             "cartesian_signature_bound": cartesian_bound,
                             "live_joint_leaf_bound": live_bound,
                             "joint_leaf_weighted_type_bound": column_bound,
                             "omitted_joint_leaf_bound": omitted_bound})
        union = sorted({i for b in branches for i in b["allowed_deletion_index"]})
        rows.append({"source_id": sid, "ordinary_record_file": ordinary_name, "ordinary_record_sha256": ordinary_sha,
                     "ordinary_deck_size": m["deletion_deck_size"], "minimal_polynomial_descending": m["minimal_polynomial_descending"],
                     "quadratic_factor": factors, "branch": branches, "support_rejected_branch": rejected,
                     "inherited_union_deletion_index": union,
                     "all_pair_comparison_bound": sum(b["all_pair_comparison_bound"] for b in branches)})
    branches = [b for r in rows for b in r["branch"]]
    assert [r["all_pair_comparison_bound"] for r in rows] == [15610, 17819, 35910, 37156]
    statistics = {
        "simple_quadratic_factor_count": sum(len(r["quadratic_factor"]) for r in rows),
        "inherited_branch_count": len(branches),
        "support_rejected_branch_count": sum(len(r["support_rejected_branch"]) for r in rows),
        "inherited_union_type_count": sum(len(r["inherited_union_deletion_index"]) for r in rows),
        "inherited_branch_weighted_type_count": sum(b["type_count"] for b in branches),
        "factor_and_branch_weighted_type_count": sum(b["type_count"] * b["simple_quadratic_factor_count"] for b in branches),
        "all_pair_comparison_bound": sum(b["all_pair_comparison_bound"] for b in branches),
        "nonzero_comparison_bound": sum(b["nonzero_comparison_bound"] for b in branches),
        "factor_and_branch_weighted_zero_type_count": sum(f["zero_type_count"] for b in branches for f in b["factor_support_inventory"]),
        "factor_class_count_bound": sum(f["positive_type_count"] for b in branches for f in b["factor_support_inventory"]),
        "factor_class_allowed_index_and_beta_entry_bound": sum(f["positive_type_count"] * (1 + f["zero_type_count"]) for b in branches for f in b["factor_support_inventory"]),
        "cartesian_signature_bound": sum(b["cartesian_signature_bound"] for b in branches),
        "live_joint_leaf_bound": sum(b["live_joint_leaf_bound"] for b in branches),
        "joint_leaf_weighted_type_bound": sum(b["joint_leaf_weighted_type_bound"] for b in branches),
        "omitted_joint_leaf_bound": sum(b["omitted_joint_leaf_bound"] for b in branches),
    }
    assert statistics == {"simple_quadratic_factor_count": 5, "inherited_branch_count": 13,
                          "support_rejected_branch_count": 1, "inherited_union_type_count": 1093,
                          "inherited_branch_weighted_type_count": 1354, "factor_and_branch_weighted_type_count": 1544,
                          "all_pair_comparison_bound": 106495, "nonzero_comparison_bound": 106118,
                          "factor_class_count_bound": 1542, "factor_class_allowed_index_and_beta_entry_bound": 1918,
                          "factor_and_branch_weighted_zero_type_count": 2, "cartesian_signature_bound": 36884,
                          "live_joint_leaf_bound": 1352, "joint_leaf_weighted_type_bound": 1728,
                          "omitted_joint_leaf_bound": 35532}
    return {"scope": "B25 read-only inventory for precisely four fresh R1 quadratic parents; no square decision or LP", "scope_complete": True,
            "selected_source_id": SELECTED, "candidate": rows, "input_sha256": input_sha256,
            "frozen_b23_artifact_sha256": FROZEN_B23, "frozen_b24_artifact_sha256": frozen_b24,
            "frozen_b23_completed_source_id": old_b23_completed,
            "frozen_b23_excluded_source_id": old_b23_excluded,
            "frozen_b24_completed_source_id": previous["completed_source_id"],
            "frozen_b24_excluded_source_id": previous_audit["excluded_source_id"],
            "preceding_completed_source_id": sorted(old_completed), "preceding_excluded_source_id": sorted(old_excluded),
            "preceding_collection_pending_source_id": previous["collection_pending_source_id"],
            "remaining_collection_after_selected_source_id": [296, 586, 778, 1042],
            "full_r1_quadratic_domain_source_id": previous["full_r1_quadratic_domain_source_id"],
            "selected_disjoint_from_preceding_completed_and_excluded_verified": True,
            "baseline_b22_remaining_source_id": baseline["remaining_source_id"],
            "b22_remaining_after_inherited_quadratic_cuts_source_id": sorted(set(baseline["remaining_source_id"]) - old_excluded),
            "selected_disjoint_from_source_120_verified": True,
            **statistics, "cartesian_allowed_index_entry_bound": 1728,
            "potential_live_norm_frame_row_count_bound": 1540,
            "read_only_subtotal_first_two": 33429, "read_only_subtotal_last_two": 73066,
            "new_square_decisions_run": False, "integer_or_polynomial_factorization_run": False, "linear_programs_run": False,
            "preceding_mathematical_certificates_reverified": False,
            "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "elapsed_cpu_seconds_including_import_before_output": time.process_time()}



if __name__ == "__main__":
    assert not OUTPUT.exists(), "Scope inventory is written once"
    result = run()
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ("candidate", "input_sha256", "frozen_b23_artifact_sha256", "frozen_b24_artifact_sha256")}, indent=2))
    print(json.dumps({"elapsed_cpu_seconds_including_import_and_artifact_output": time.process_time()}))
