"""Independent B17 frozen identity, coverage, and exclusion-union audit.

The B16 audit supplies the previously proved exclusions and classifications.
New mathematical claims are inherited from pinned geometry reviews and the
independent projection screen audit. This script only verifies their exact
identity, complete parent coverage, and disjoint union; it runs no solver or
mathematical certificate verifier and never executes a summary assessment.
"""

import ast
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import time


def sha(content):
    return hashlib.sha256(content).hexdigest()


def main():
    started = time.process_time()
    work = Path(__file__).resolve().parent
    prefix = "spectral_exclusion_summary_projection"
    previous_prefix = "spectral_exclusion_summary_tail"
    source_name = "spectral_general_enum.json"
    source_sha = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
    prior_audit_sha = "2c588867a3e9b25b74bdbfe3edaea6d4c1210e29002990aab7e761287a6dbb63"
    screen_name = "spectral_low_rank_projection_screen.json"
    screen_audit_name = "spectral_low_rank_projection_screen_audit.json"
    final_screen_sha = {
        screen_name: "e1ff7569e947c67e2f57a6202e1400da91653034b1e46e65876214358cbc217e",
        screen_audit_name: "d16e24c1602037a4493dad7bed38a218bafab929d3264f14d5384399acb3229c",
    }
    geometry_sha = {
        "spectral_rank_one_two_core.py": "1637c602da3640ba4a2d5b9a23400eb9a9a4f154de62455234b405ee5336deda",
        "spectral_rank_one_two_core.json": "80db19a9cb7884295ecede37c468a1a3073a79cf858390ad16cf4b56793f8499",
        "spectral_rank_one_two_core.md": "24030126c2a39971ca30a622d78928a891b62776181aceebf044fa6dadc093b4",
        "spectral_rank_one_two_core_audit.md": "32654931fefc58e6d049db4d4a0c974c91a9d2a7fee926780df578bce6d1ec0b",
        "spectral_rank_one_two_core_code_audit.md": "a72b57ce8a9a8c78d1187363e4c3ba64fa4685cb8418a3bd0645db8910a000e3",
        "spectral_rank_one_two_core_projector_audit.py": "baa5ce878bc8b10949de557e349bbd8ab0ad20eed709a6f8dc54911350525ef2",
        "spectral_rank_one_two_core_projector_audit.json": "1fee8e391b3436ab9fad984c85a8a350b6066c6d0e926e358be9727a7a55865b",
        "spectral_rank_one_two_core_projector_audit.md": "df5c2cd631dca891b5053958c5eb8903ae9367df9f473b2926a291d66f40efa4",
    }
    raw, parsed, digest = {}, {}, {}

    def disk(name):
        assert not Path(name).is_absolute() and ".." not in Path(name).parts
        if name not in raw:
            raw[name] = (work / name).read_bytes()
        return raw[name]

    def data(name):
        if name not in parsed:
            parsed[name] = json.loads(disk(name))
        return parsed[name]

    def file_sha(name):
        if name not in digest:
            digest[name] = sha(disk(name))
        return digest[name]

    def check_map(mapping):
        for name, expected in mapping.items():
            assert file_sha(name) == expected, name

    snapshot = data(prefix + "_input.json")
    summary = data(prefix + ".json")
    embedded = snapshot["embedded_utf8_file"]
    assert set(embedded) == {"spectral_deletion_resume.json", "spectral_deletion_resume_audit.json"}
    for name, saved in embedded.items():
        raw[name] = saved["content"].encode("utf-8")
        assert file_sha(name) == saved["sha256"] == snapshot["input_sha256"][name]
    assert snapshot["format_version"] == 1 and snapshot["frozen_batch"] == "B17"
    assert snapshot["input_sha256"] == summary["input_sha256"]
    assert len(snapshot["external_file"]) == len(set(snapshot["external_file"])) == 1465
    assert set(snapshot["external_file"]) == set(snapshot["input_sha256"]) - set(embedded)
    assert len(snapshot["input_sha256"]) == summary["checked_input_file_count"] == 1467
    check_map(snapshot["input_sha256"])
    assert snapshot["final_screen_sha256"] == final_screen_sha
    check_map(final_screen_sha)
    check_map(geometry_sha)
    assert summary["input_snapshot_file"] == prefix + "_input.json"
    assert summary["input_snapshot_sha256"] == file_sha(prefix + "_input.json")
    assert summary["summary_script_sha256"] == file_sha(prefix + ".py")

    previous = data(previous_prefix + ".json")
    previous_audit = data(previous_prefix + "_audit.json")
    assert file_sha(previous_prefix + "_audit.json") == prior_audit_sha
    assert previous_audit["audit_complete"] is True and previous_audit["freeze_recommended"] is True
    previous_eighteen = {
        **previous_audit["previous_twelve_file_sha256"],
        **previous_audit["artifact_sha256"],
        previous_prefix + "_audit.py": previous_audit["audit_script_sha256"],
        previous_prefix + "_audit.json": prior_audit_sha,
    }
    assert len(previous_eighteen) == 18
    check_map(previous_eighteen)
    previous_snapshot = data(previous_prefix + "_input.json")
    assert previous_snapshot["embedded_utf8_file"] == embedded
    assert previous_snapshot["input_sha256"] == previous["input_sha256"]
    assert previous["input_sha256"].items() <= snapshot["input_sha256"].items()
    assert previous["summary_complete"] is True and previous["source_enumeration_complete"] is True
    assert previous["simple_integer_classification_complete"] is True
    assert previous["all_simple_integer_spectra_assessed"] is True
    assert summary["baseline_summary_file"] == previous_prefix + ".json"
    assert summary["baseline_summary_sha256"] == file_sha(previous_prefix + ".json")
    assert summary["baseline_audit_file"] == previous_prefix + "_audit.json"
    assert summary["baseline_audit_sha256"] == prior_audit_sha
    assert summary["previous_eighteen_summary_files_unchanged"] is True

    source = data(source_name)
    assert source["complete"] is True and source["polynomial_count"] == 1718
    assert file_sha(source_name) == source_sha == summary["source_sha256"]
    assert source_sha == previous["source_sha256"] == previous_audit["source_sha256"]
    coefficient = {i: tuple(row["coefficient"]) for i, row in enumerate(source["polynomial"], 1)}
    keys = {i: sha(json.dumps(list(c), separators=(",", ":")).encode()) for i, c in coefficient.items()}
    all_id = set(coefficient)
    assert len(all_id) == len(set(coefficient.values())) == len(set(keys.values())) == 1718

    def ids(values):
        result = set(values)
        assert len(result) == len(values) and result <= all_id
        return result

    def key_set(values):
        return {keys[i] for i in ids(values)}

    def indexed(rows):
        answer = {row["source_id"]: row for row in rows}
        assert len(answer) == len(rows) and set(answer) <= all_id
        return answer

    prior_rows = indexed(previous["candidate"])
    rows = indexed(summary["candidate"])
    assert set(prior_rows) == set(rows) == all_id
    prior_excluded = ids(previous["excluded_source_id"])
    prior_remaining = ids(previous["remaining_source_id"])
    assert len(prior_excluded) == previous_audit["unconditional_excluded_count"] == 1125
    assert len(prior_remaining) == previous_audit["remaining_count"] == 593
    assert prior_excluded.isdisjoint(prior_remaining) and prior_excluded | prior_remaining == all_id
    simple = ids(previous["simple_integer_source_id"])
    no_simple = ids(previous["no_simple_integer_source_id"])
    assert len(simple) == 289 and len(no_simple) == 353 and simple.isdisjoint(no_simple)
    manifest = data("spectral_deletion_resume.json")
    ordinary_audit = data("spectral_deletion_resume_audit.json")
    assert ordinary_audit["complete"] is True
    assert ordinary_audit["manifest_sha256"] == file_sha("spectral_deletion_resume.json")
    assert manifest["source_sha256"] == ordinary_audit["source_sha256"] == source_sha
    rational = ids(manifest["rationally_feasible_source_id"])
    assert simple | no_simple == rational and len(rational) == 642
    assert prior_remaining <= rational and no_simple <= prior_remaining
    ordinary_rows = {r["spectrum_key"]: r for r in ordinary_audit["candidate"]}
    assert len(ordinary_rows) == len(ordinary_audit["candidate"]) == 1214

    # The complete spectrum identity is expanded directly in coefficient space.
    # (2t+1)(t+2) = 2t^2+5t+2 and (t-2)^3 = t^3-6t^2+12t-8.
    identity = [0] * 6
    for i, a in enumerate((2, 5, 2)):
        for j, b in enumerate((1, -6, 12, -8)):
            identity[i + j] += a * b
    identity += [0] * 12
    assert tuple(identity) == coefficient[689]
    assert [i for i, c in coefficient.items() if c == tuple(identity)] == [689]
    assert keys[689] == "f71da7a2a75892590888b27ce3d15a5a4c88cd5bfa7b2ebce60f731fa5ba32bf"
    assert summary["integer_alias"] == {
        "integer_spectrum_id": 12, "general_source_id": 689,
        "F_coefficient_descending": identity, "spectrum_key": keys[689],
    }
    geometry = data("spectral_rank_one_two_core.json")
    projector = data("spectral_rank_one_two_core_projector_audit.json")
    rank_one = data("spectral_rank_one.json")
    rank_audit = data("spectral_rank_one_audit.json")
    upper = data("upper_integer_spectrum.json")
    assert geometry["complete"] is True and rank_one["assessment_complete"] is True
    assert rank_audit["audit_complete"] is True
    for mapping in (geometry["input_sha256"], projector["input_sha256"],
                    rank_one["input_sha256"], rank_audit["artifact_sha256"]):
        check_map(mapping)
    assert rank_one["input_sha256"] == rank_audit["input_sha256"]
    assert rank_one["input_sha256"][source_name] == source_sha
    assert geometry["input_sha256"]["spectral_rank_one.json"] == file_sha("spectral_rank_one.json")
    assert geometry["general_source_id"] == projector["general_source_id"] == 689
    assert projector["integer_spectrum_id"] == 12
    for item in (geometry, projector):
        assert item["excluded_general_source_id"] == [689]
        assert item["excluded_integer_spectrum_id"] == [12]
    assert "audit_complete" not in projector and "artifact_sha256" not in projector
    old_parent = next(r for r in rank_one["candidate"] if r["integer_spectrum_id"] == 12)
    checked_parent = next(r for r in rank_audit["candidate"] if r["integer_spectrum_id"] == 12)
    upper_parent = next(r for r in upper["candidate"] if r["id"] == 12)
    assert old_parent["general_source_id"] == checked_parent["general_source_id"] == 689
    assert old_parent["excluded"] is False and checked_parent["excluded"] is False
    assert geometry["spectrum"] == old_parent["spectrum"] == upper_parent["spectrum"] == {
        "-5": 41, "7": 1, "10": 1, "11": 13, "15": 3,
    }
    ordinary_name = prior_rows[689]["ordinary_record_file"]
    ordinary_parent = data(ordinary_name)
    assert Path(ordinary_name).stem == keys[689]
    assert file_sha(ordinary_name) == prior_rows[689]["ordinary_record_sha256"]
    assert ordinary_parent["complete"] is True and ordinary_parent["spectrum_key"] == keys[689]
    assert ordinary_parent["F_coefficient"] == identity
    assert ordinary_parent["deck_size"] == old_parent["deletion_deck_size"] == upper_parent["deletion_deck_size"] == 19
    assert len(ordinary_parent["deck"]) == len(upper_parent["deletion_deck"]) == 19
    assert Counter(map(tuple, ordinary_parent["deck"])) == Counter(map(tuple, upper_parent["deletion_deck"]))
    assert old_parent["joint_class_count"] == len(old_parent["joint_class"]) == 3
    assert old_parent["rationally_feasible_joint_class_index"] == [0, 1, 2]
    assert checked_parent["joint_branch_count"] == checked_parent["verified_rational_witness_count"] == 3
    assert checked_parent["verified_farkas_count"] == 0
    assert [r["joint_index"] for r in geometry["joint"]] == [0, 1, 2]
    for row, old in zip(geometry["joint"], old_parent["joint_class"]):
        assert row["excluded"] is True
        assert row["allowed_deletion_index"] == old["allowed_deletion_index"]
        assert row["squarefree_class"] == old["squarefree_class_by_simple_eigenvalue"]
        assert row["integer_configuration_count"] == len(row["configuration"])
    assert [r["integer_configuration_count"] for r in geometry["joint"]] == [1, 19, 3]
    assert projector["joint_class_count"] == 3 and projector["full_integer_configuration_count"] == [1, 19, 3]
    assert projector["excluded_joint_class_index"] == [0, 1, 2] and projector["retained_joint_class_index"] == []
    assert projector["independent_projector_diagonal_reconstruction"] is True
    assert summary["geometry_proof_dependency"] == sorted(geometry_sha)
    assert summary["geometry_deletion_deck_count"] == 19 and summary["geometry_joint_class_count"] == 3
    assert summary["geometry_integer_configuration_count"] == [1, 19, 3]
    for name in ("spectral_rank_one_two_core.py", "spectral_rank_one_two_core.json"):
        assert geometry_sha[name].encode() in disk("spectral_rank_one_two_core_code_audit.md")
    geometry_excluded = {689}
    assert geometry_excluded <= simple & prior_remaining
    other_alias = next(r for r in rank_one["candidate"] if r["integer_spectrum_id"] == 8)
    assert other_alias["general_source_id"] == 36

    profile = data("spectral_low_rank_projection_profile.json")
    profile_audit = data("spectral_low_rank_projection_profile_audit.json")
    screen = data(screen_name)
    screen_audit = data(screen_audit_name)
    assert profile["classification_complete"] is True and profile["quadratic_projector_profile_complete"] is True
    for field in ("audit_complete", "profile_classification_complete", "quadratic_projector_profile_complete"):
        assert profile_audit[field] is True
    assert profile["input_sha256"] == profile_audit["input_sha256"]
    for mapping in (profile["input_sha256"], profile_audit["artifact_sha256"],
                    screen["input_sha256"], screen_audit["artifact_sha256"],
                    screen_audit["independent_prerequisite_sha256"],
                    screen_audit["checkpoint_sha256"], screen_audit["ordinary_record_sha256"]):
        check_map(mapping)
        assert mapping.items() <= snapshot["input_sha256"].items()
    assert "spectral_low_rank_projection_condition.md" in snapshot["input_sha256"]
    assert ids(profile["selected_source_id"]) == ids(profile_audit["selected_source_id"]) == no_simple
    assert ids(profile_audit["simple_integer_root_source_id"]) == simple
    assert profile["completed_count"] == profile_audit["completed_count"] == 353
    assert screen_audit["audit_complete"] is True and screen_audit["audited_assessment_complete"] is True
    assert screen_audit["independent_standard_library_verifier"] is True
    assert screen_audit["imports_producer_sage_or_lp_solver"] is False
    assert screen_audit["complete_checkpoint_discovery_matches_manifest"] is True
    assert screen["assessment_complete"] is True and screen["fragment_complete"] is True
    assert screen["input_sha256"] == screen_audit["input_sha256"]
    assert screen["input_sha256"][source_name] == source_sha
    selected = ids(screen["selected_source_id"])
    assert selected == ids(profile["rank_two_applicable_source_id"]) == ids(profile_audit["rank_two_applicable_source_id"])
    for item in (screen, screen_audit):
        assert ids(item["selected_source_id"]) == ids(item["completed_source_id"]) == selected
        assert item["selected_count"] == item["completed_count"] == 95
        assert item["pending_source_id"] == [] and item["interrupted_source_id"] is None
    assert selected <= no_simple & prior_remaining and len(selected) == 95
    metadata = indexed(screen["candidate"])
    checked = indexed(screen_audit["candidate"])
    profile_rows = indexed(profile["candidate"])
    profile_checked = indexed(profile_audit["candidate"])
    assert set(metadata) == set(checked) == selected
    assert set(profile_rows) == set(profile_checked) == no_simple
    screen_excluded = ids(screen["excluded_source_id"])
    assert screen_excluded == ids(screen_audit["excluded_source_id"]) == {
        14, 22, 272, 370, 457, 512, 514, 666, 701, 731, 816, 844, 1090, 1663, 1667,
    }
    assert screen_excluded <= selected
    assert ids(screen["retained_source_id"]) == ids(screen_audit["retained_source_id"]) == selected - screen_excluded
    checkpoint_sha, ordinary_sha = {}, {}
    factor_count = 0
    joint_count = 0
    farkas_count = 0
    witness_count = 0
    for i in sorted(selected):
        meta, verified = metadata[i], checked[i]
        assert meta["complete"] is True
        for flag in ("complete", "projection_certificate_coverage_complete", "joint_certificate_coverage_complete"):
            assert verified[flag] is True
        name = meta["record_file"]
        assert name == verified["record_file"]
        assert file_sha(name) == meta["record_sha256"] == verified["record_sha256"]
        record = data(name)
        assert record["format"] == 1 and record["complete"] is True and record["source_id"] == i
        assert record["input_sha256"] == screen["input_sha256"]
        inner = record["candidate"]
        assert inner["source_id"] == i and inner["complete"] is True
        ordinary_name = inner["ordinary_record_file"]
        ordinary_hash = inner["ordinary_record_sha256"]
        for bound in (meta, verified, prior_rows[i], profile_rows[i], profile_checked[i]):
            assert bound["ordinary_record_file"] == ordinary_name
            assert bound["ordinary_record_sha256"] == ordinary_hash
        assert Path(ordinary_name).stem == keys[i]
        assert file_sha(ordinary_name) == ordinary_hash == ordinary_rows[keys[i]]["record_sha256"]
        assert ordinary_rows[keys[i]]["source_id"] == [i]
        ordinary = data(ordinary_name)
        assert ordinary["complete"] is True and ordinary["spectrum_key"] == keys[i]
        assert tuple(ordinary["F_coefficient"]) == coefficient[i]
        assert ordinary["configuration"]["status"] == ordinary_rows[keys[i]]["status"] == "rationally feasible"
        assert ordinary["deck_size"] == len(ordinary["deck"]) == inner["deletion_deck_size"]
        assert meta["deletion_deck_size"] == verified["deletion_deck_size"] == inner["deletion_deck_size"]
        factors = inner["rank_two_projection"]
        assert len(factors) == meta["rank_two_projection_count"] == verified["rank_two_projection_count"]
        assert len(verified["rank_two_projection"]) == len(factors)
        applicable = [r for r in profile_rows[i]["quadratic_projection"] if r["projection_rank"] == 2]
        assert len(applicable) == len(factors)
        assert {tuple(r["quadratic_descending"]) for r in factors} == {tuple(r["quadratic_descending"]) for r in applicable}
        assert len({tuple(r["quadratic_descending"]) for r in factors}) == len(factors)
        for factor, audit_factor in zip(factors, verified["rank_two_projection"]):
            assert factor["projection_rank"] == 2 and factor["factor_multiplicity"] == 1
            assert factor["quadratic_descending"] == audit_factor["quadratic_descending"]
            assert factor["denominator_N"] == audit_factor["denominator_N"]
            assert factor["possible_positive_squarefree_class"] == audit_factor["possible_positive_squarefree_class"]
            assert len(factor["diagonal"]) == audit_factor["reconstructed_diagonal_count"] == inner["deletion_deck_size"]
            for flag in ("crt_identity_verified", "coefficient_denominator_minimal", "full_A_and_B_functionals_verified", "positive_trace_identity_verified"):
                assert audit_factor[flag] is True
        joints = inner["joint_class"]
        assert len(joints) == meta["joint_class_count"] == verified["joint_class_count"]
        assert len(verified["verified_joint_class"]) == len(joints)
        assert [r["joint_class_index"] for r in verified["verified_joint_class"]] == list(range(len(joints)))
        statuses = [r["configuration"]["status"] for r in joints]
        assert statuses == [r["status"] for r in verified["verified_joint_class"]]
        assert set(statuses) <= {"rationally feasible", "infeasible"}
        feasible_joint = [j for j, status in enumerate(statuses) if status == "rationally feasible"]
        assert feasible_joint == inner["rationally_feasible_joint_class_index"]
        assert len(feasible_joint) == meta["rationally_feasible_joint_class_count"] == verified["verified_rational_witness_count"]
        assert len(joints) - len(feasible_joint) == verified["verified_farkas_count"]
        assert meta["excluded"] == inner["excluded"] == verified["excluded"] == (not feasible_joint) == (i in screen_excluded)
        for field, inner_field in (
                ("deletion_type_count_after_local_divisibility", "deletion_index_after_local_divisibility"),
                ("deletion_type_count_after_feasible_joint_class_union", "deletion_index_after_feasible_joint_class_union")):
            assert meta[field] == verified[field] == len(inner[inner_field])
        checkpoint_sha[name] = meta["record_sha256"]
        ordinary_sha[ordinary_name] = ordinary_hash
        factor_count += len(factors)
        joint_count += len(joints)
        farkas_count += verified["verified_farkas_count"]
        witness_count += len(feasible_joint)
    assert checkpoint_sha == screen_audit["checkpoint_sha256"] and len(checkpoint_sha) == 95
    assert ordinary_sha == screen_audit["ordinary_record_sha256"] and len(ordinary_sha) == 95
    assert factor_count == screen["completed_rank_two_projection_count"] == screen["selected_rank_two_projection_count"] == 99
    assert factor_count == screen_audit["rank_two_projection_count"] == profile["rank_two_projection_count"] == profile_audit["rank_two_projection_count"]
    assert joint_count == screen["joint_class_count"] == screen_audit["joint_class_count"] == 367
    assert farkas_count == screen_audit["verified_farkas_count"] == 251
    assert witness_count == screen_audit["verified_rational_witness_count"] == screen["rationally_feasible_joint_class_count"] == 116
    for field in ("deletion_type_count_after_local_divisibility", "deletion_type_count_after_feasible_joint_class_union"):
        assert sum(r[field] for r in metadata.values()) == screen[field] == screen_audit[field]

    # Independently unite coefficient keys; source IDs remain an explicit bijection.
    methods = {name: key_set(value) for name, value in previous["method_source_id"].items()}
    assert set().union(*methods.values()) == key_set(previous["excluded_source_id"])
    assert sum(map(len, methods.values())) == 1125
    methods["two_core_geometry"] = key_set(sorted(geometry_excluded))
    methods["rank_two_projection"] = key_set(sorted(screen_excluded))
    overlap = {left + "/" + right: len(methods[left] & methods[right]) for left, right in combinations(methods, 2)}
    assert all(count == 0 for count in overlap.values())
    excluded = set().union(*methods.values())
    remaining = set(keys.values()) - excluded
    added = geometry_excluded | screen_excluded
    assert len(added) == 16 and added.isdisjoint(prior_excluded)
    assert summary["new_excluded_count"] == 16 and ids(summary["new_excluded_source_id"]) == added
    assert summary["baseline_excluded_count"] == 1125 and summary["baseline_remaining_count"] == 593
    assert summary["new_method_overlap_with_baseline_count"] == summary["new_methods_mutual_overlap_count"] == 0
    expected_counts = {"ordinary_deletion": 572, "higher_congruence": 504,
                       "rank_one_general": 17, "rank_one_odd": 11, "rank_one_odd_parity": 3,
                       "rank_one_extension": 9, "rank_one_tail": 8, "rank_one_last": 1,
                       "two_core_geometry": 1, "rank_two_projection": 15}
    assert {name: len(value) for name, value in methods.items()} == summary["exclusion_method_count"] == expected_counts
    assert {name: key_set(value) for name, value in summary["method_source_id"].items()} == methods
    assert len(excluded) == summary["unconditional_excluded_count"] == 1141
    assert len(remaining) == summary["remaining_count"] == summary["remaining_ordinary_feasible_count"] == 577
    assert key_set(summary["excluded_source_id"]) == excluded and key_set(summary["remaining_source_id"]) == remaining
    assert remaining <= key_set(manifest["rationally_feasible_source_id"])
    assert len(remaining & {keys[i] for i in simple}) == summary["remaining_simple_integer_count"] == 239
    assert len(remaining & {keys[i] for i in no_simple}) == summary["remaining_no_simple_integer_count"] == 338
    assert summary["projection_selected_count"] == summary["projection_completed_count"] == 95
    assert summary["projection_assessment_complete"] is True and summary["projection_rank_two_factor_count"] == 99
    assert ids(summary["projection_completed_source_id"]) == selected and summary["projection_pending_source_id"] == []
    assert ids(summary["projection_excluded_source_id"]) == screen_excluded
    rewritten = {"status", "remain", "exclusion_method", "previous_summary_status"}
    introduced = {"two_core_geometry_excluded", "rank_two_projection_status", "rank_two_projection_parent_complete",
                  "projection_record_file", "projection_record_sha256"}
    for i, row in rows.items():
        old = prior_rows[i]
        assert tuple(old["F_coefficient_descending"]) == tuple(row["F_coefficient_descending"]) == coefficient[i]
        assert old["spectrum_key"] == row["spectrum_key"] == keys[i]
        assert {k: v for k, v in row.items() if k not in rewritten | introduced} == {k: v for k, v in old.items() if k not in rewritten}
        assert row["previous_summary_status"] == old["status"]
        assert row["status"] == ("excluded" if keys[i] in excluded else "ordinary-feasible")
        assert row["remain"] == (keys[i] in remaining)
        expected_methods = {name for name, value in methods.items() if keys[i] in value}
        assert set(row["exclusion_method"]) == expected_methods and len(row["exclusion_method"]) == len(expected_methods)
        assert row["two_core_geometry_excluded"] == (i == 689)
        expected_status = "excluded" if i in screen_excluded else "retained" if i in selected else "outside-selected-95"
        assert row["rank_two_projection_status"] == expected_status
        assert row["rank_two_projection_parent_complete"] == (i in selected)
        if i in selected:
            assert row["projection_record_file"] == metadata[i]["record_file"]
            assert row["projection_record_sha256"] == metadata[i]["record_sha256"]
        else:
            assert "projection_record_file" not in row and "projection_record_sha256" not in row
    assert dict(Counter(r["status"] for r in rows.values())) == summary["status_count"] == {"excluded": 1141, "ordinary-feasible": 577}
    for field, expected in (("ordinary_pending_count", 0), ("ordinary_completed_count", 1214),
                            ("ordinary_excluded_count", 572), ("ordinary_rationally_feasible_count", 642),
                            ("simple_integer_classification_domain_count", 642), ("simple_integer_spectrum_count", 289),
                            ("no_simple_integer_spectrum_count", 353)):
        assert summary[field] == expected
    assert summary["summary_complete"] is True and summary["source_enumeration_complete"] is True
    assert summary["source_count"] == 1718 and summary["frozen_batch"] == "B17"
    assert summary["admissible_deletion_complete"] is True and summary["deletion_complete"] is False
    assert summary["conditional_geometric_cases_counted_as_new_spectra"] is False
    assert summary["excluded_from_union_scope"] == ["730/a0 conditional geometry", "triangle H2 conditional geometry", "integer spectrum 8 conditional cases"]
    assert summary["integer_spectrum_8_general_source_36_remains"] is True and rows[36]["remain"] is True
    assert summary["lp_or_old_mathematical_verification_rerun"] is False
    assert summary["matrix_existence_status"] == "unsolved"

    # Exercise only the already pinned Input class, extracting no assessment code.
    helper_name = "spectral_exclusion_summary_next.py"
    module = ast.parse(disk(helper_name), filename=helper_name)
    reader_node = next(node for node in module.body if isinstance(node, ast.ClassDef) and node.name == "Input")
    reader_module = ast.Module(body=[reader_node], type_ignores=[])
    namespace = {"Path": Path, "sha": sha, "json": json, "WORK": Path("/__unavailable_live_summary_input__")}
    exec(compile(reader_module, helper_name, "exec"), namespace)
    reader = namespace["Input"](snapshot)
    for name, saved in embedded.items():
        assert reader.read(name) == saved["content"].encode("utf-8")
    assert reader.checked_sha256 == {name: snapshot["input_sha256"][name] for name in embedded}

    result = {
        "audit_complete": True, "freeze_recommended": True, "frozen_batch": "B17",
        "scope": "Independent frozen source and coefficient-key union audit, 95 complete two-layer projection records, and complete geometry parent identity; mathematical correctness inherited from pinned independent evidence, without rerunning it",
        "artifact_sha256": {prefix + suffix: file_sha(prefix + suffix) for suffix in (".py", ".json", ".md", "_input.json")},
        "previous_eighteen_file_sha256": previous_eighteen, "previous_eighteen_files_unchanged": True,
        "audit_script_sha256": sha(Path(__file__).read_bytes()), "source_sha256": source_sha,
        "verified_input_file_count": 1467, "verified_source_row_count": 1718,
        "inherited_excluded_count": 1125, "inherited_simple_integer_classification_count": 642,
        "geometry_proof_dependency_sha256": geometry_sha,
        "geometry_integer_spectrum_id": 12, "geometry_general_source_id": 689,
        "geometry_unique_coefficient_key": keys[689], "geometry_alias_counted_once": True,
        "geometry_source_binding": ["spectral_rank_one_two_core.json", "spectral_rank_one.json", source_name],
        "geometry_full_deletion_deck_count": 19, "geometry_full_joint_class_count": 3,
        "geometry_integer_configuration_count": [1, 19, 3],
        "geometry_all_joint_classes_excluded": True,
        "geometry_completion_uses_actual_coverage_and_frozen_markdown": True,
        "geometry_projector_audit_complete_field_exists": False,
        "final_screen_sha256": final_screen_sha,
        "verified_projection_parent_count": 95, "verified_projection_factor_count": 99,
        "verified_projection_joint_metadata_count": 367,
        "inherited_projection_verified_farkas_count": 251,
        "inherited_projection_verified_rational_witness_count": 116,
        "projection_checkpoint_and_ordinary_coefficient_identity_match": True,
        "projection_all_parent_certificate_coverage_complete": True,
        "projection_excluded_source_id": sorted(screen_excluded),
        "new_excluded_source_id": sorted(added), "new_excluded_count": 16,
        "exclusion_method_count": expected_counts,
        "pairwise_exclusion_overlap_count": overlap, "pairwise_exclusion_disjoint": True,
        "unconditional_excluded_count": 1141, "remaining_count": 577,
        "remaining_simple_integer_count": 239, "remaining_no_simple_integer_count": 338,
        "ordinary_pending_count": 0, "all_row_status_matches": True,
        "integer_spectrum_8_general_source_36_remains": True,
        "conditional_730_a0_triangle_H2_or_integer8_geometry_counted": False,
        "embedded_reader_works_without_live_paths": True,
        "summary_assessment_called": False, "lp_or_old_mathematical_verification_rerun": False,
        "new_simple_integer_classification_run": False,
        "matrix_existence_status": "unsolved", "cpu_seconds": time.process_time() - started,
    }
    (work / (prefix + "_audit.json")).write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({name: result[name] for name in (
        "audit_complete", "freeze_recommended", "verified_input_file_count", "new_excluded_count",
        "unconditional_excluded_count", "remaining_count", "cpu_seconds")}, indent=2))


if __name__ == "__main__":
    main()
