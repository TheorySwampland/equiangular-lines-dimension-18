"""Independent B18 frozen identity, parent coverage, and set-union audit.

No producer assessment, factorization, LP, or mathematical certificate verifier
is executed. Mathematical validity is inherited from exact frozen independent
audits. This audit checks their actual schemas and bindings, all parent and
branch identities, coefficient-key sets, and the final row-by-row union.
"""

import ast
from collections import Counter
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import time


def sha(content):
    return hashlib.sha256(content).hexdigest()


def main():
    started = time.process_time()
    work = Path(__file__).resolve().parent
    prefix = "spectral_exclusion_summary_resultant"
    old_prefix = "spectral_exclusion_summary_projection"
    source_name = "spectral_general_enum.json"
    source_hash = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
    old_audit_hash = "b26ce412f220e5fe7f8ac180e34f47f3de93c853e10937d93a08480d74396adc"
    main_four = {
        prefix + ".py": "c6c75c49f86ec621362e98fddd6b1c80528d72ff0edb6f1ae5bd810e2b0d5182",
        prefix + ".json": "63ba00c515e9c62c456fd42386526068c4535191779dc56d8f60ef6a0bf3a99b",
        prefix + ".md": "85897204b224bda7aac7c2facf678d60211202913f4f744c5eb33208d65b7f48",
        prefix + "_input.json": "f9e6c044fc57684415dbae47e034d32493408e557f7c38a9bfc418985ed164da",
    }
    raw, digest, parsed = {}, {}, {}

    def disk(name):
        assert not Path(name).is_absolute() and ".." not in Path(name).parts
        if name not in raw:
            raw[name] = (work / name).read_bytes()
        return raw[name]

    def file_sha(name):
        if name not in digest:
            digest[name] = sha(disk(name))
        return digest[name]

    def data(name):
        if name not in parsed:
            parsed[name] = json.loads(disk(name))
        return parsed[name]

    def check_map(mapping):
        for name, expected in mapping.items():
            assert file_sha(name) == expected, name

    snapshot = data(prefix + "_input.json")
    summary = data(prefix + ".json")
    check_map(main_four)
    embedded = snapshot["embedded_utf8_file"]
    assert set(embedded) == {"spectral_deletion_resume.json", "spectral_deletion_resume_audit.json"}
    for name, entry in embedded.items():
        raw[name] = entry["content"].encode("utf-8")
        assert file_sha(name) == entry["sha256"] == snapshot["input_sha256"][name]
    assert snapshot["format_version"] == 1 and snapshot["frozen_batch"] == "B18"
    assert snapshot["input_sha256"] == summary["input_sha256"]
    assert len(snapshot["external_file"]) == len(set(snapshot["external_file"])) == 1756
    assert set(snapshot["external_file"]) == set(snapshot["input_sha256"]) - set(embedded)
    assert len(snapshot["input_sha256"]) == summary["checked_input_file_count"] == 1758
    check_map(snapshot["input_sha256"])
    final_evidence = snapshot["final_evidence_sha256"]
    assert final_evidence == summary["fixed_new_evidence_file_sha256"] and len(final_evidence) == 22
    check_map(final_evidence)
    assert final_evidence.items() <= snapshot["input_sha256"].items()
    assert summary["summary_script_sha256"] == main_four[prefix + ".py"]
    assert summary["input_snapshot_file"] == prefix + "_input.json"
    assert summary["input_snapshot_sha256"] == main_four[prefix + "_input.json"]

    old = data(old_prefix + ".json")
    old_audit = data(old_prefix + "_audit.json")
    old_snapshot = data(old_prefix + "_input.json")
    assert file_sha(old_prefix + "_audit.json") == old_audit_hash
    assert old_audit["audit_complete"] is True and old_audit["freeze_recommended"] is True
    old_twenty_four = {
        **old_audit["previous_eighteen_file_sha256"], **old_audit["artifact_sha256"],
        old_prefix + "_audit.py": old_audit["audit_script_sha256"],
        old_prefix + "_audit.json": old_audit_hash,
    }
    assert len(old_twenty_four) == 24
    check_map(old_twenty_four)
    assert old_twenty_four.items() <= snapshot["input_sha256"].items()
    assert old_snapshot["embedded_utf8_file"] == embedded
    assert old_snapshot["input_sha256"] == old["input_sha256"]
    assert old["input_sha256"].items() <= snapshot["input_sha256"].items()
    assert old["summary_complete"] is True and old["source_enumeration_complete"] is True
    assert summary["baseline_summary_file"] == old_prefix + ".json"
    assert summary["baseline_summary_sha256"] == file_sha(old_prefix + ".json")
    assert summary["baseline_audit_file"] == old_prefix + "_audit.json"
    assert summary["baseline_audit_sha256"] == old_audit_hash
    assert summary["previous_twenty_four_summary_files_unchanged"] is True

    source = data(source_name)
    assert source["complete"] is True and source["polynomial_count"] == 1718
    assert file_sha(source_name) == source_hash == summary["source_sha256"]
    assert old["source_sha256"] == old_audit["source_sha256"] == source_hash
    coefficients = {i: tuple(row["coefficient"]) for i, row in enumerate(source["polynomial"], 1)}
    keys = {i: sha(json.dumps(list(c), separators=(",", ":")).encode()) for i, c in coefficients.items()}
    all_id = set(coefficients)
    assert len(all_id) == len(set(coefficients.values())) == len(set(keys.values())) == 1718

    def unique(values):
        answer = set(values)
        assert len(answer) == len(values)
        return answer

    def ids(values):
        answer = unique(values)
        assert answer <= all_id
        return answer

    def key_set(values):
        return {keys[i] for i in ids(values)}

    def indexed(rows):
        answer = {row["source_id"]: row for row in rows}
        assert len(answer) == len(rows) and set(answer) <= all_id
        return answer

    prior_rows, rows = indexed(old["candidate"]), indexed(summary["candidate"])
    assert set(prior_rows) == set(rows) == all_id
    prior_excluded = ids(old["excluded_source_id"])
    prior_remaining = ids(old["remaining_source_id"])
    assert len(prior_excluded) == old_audit["unconditional_excluded_count"] == 1141
    assert len(prior_remaining) == old_audit["remaining_count"] == 577
    assert prior_excluded.isdisjoint(prior_remaining) and prior_excluded | prior_remaining == all_id
    simple = {i for i, row in prior_rows.items() if row["simple_integer_classification"] == "has-simple-integer-root"}
    no_simple = {i for i, row in prior_rows.items() if row["simple_integer_classification"] == "no-simple-integer-root"}
    assert len(simple) == 289 and len(no_simple) == 353 and simple.isdisjoint(no_simple)
    assert len(simple & prior_remaining) == 239 and len(no_simple & prior_remaining) == 338
    manifest = data("spectral_deletion_resume.json")
    ordinary_audit = data("spectral_deletion_resume_audit.json")
    assert ordinary_audit["complete"] is True
    assert ordinary_audit["manifest_sha256"] == file_sha("spectral_deletion_resume.json")
    assert manifest["source_sha256"] == ordinary_audit["source_sha256"] == source_hash
    assert ids(manifest["rationally_feasible_source_id"]) == simple | no_simple
    ordinary_checked = {r["spectrum_key"]: r for r in ordinary_audit["candidate"]}
    assert len(ordinary_checked) == len(ordinary_audit["candidate"]) == 1214
    ordinary_records = {}

    def ordinary_identity(i, name, expected_hash):
        assert name == prior_rows[i]["ordinary_record_file"]
        assert expected_hash == prior_rows[i]["ordinary_record_sha256"] == file_sha(name)
        assert Path(name).stem == keys[i]
        checked = ordinary_checked[keys[i]]
        assert checked["source_id"] == [i] and checked["record_sha256"] == expected_hash
        if i not in ordinary_records:
            original = data(name)
            assert original["complete"] is True and original["spectrum_key"] == keys[i]
            assert tuple(original["F_coefficient"]) == coefficients[i]
            assert original["deck_size"] == len(original["deck"]) == checked["deck_size"]
            assert original["configuration"]["status"] == checked["status"] == "rationally feasible"
            ordinary_records[i] = original
        return ordinary_records[i]

    # Read the two complete parent proofs through their actual Markdown audits.
    pair = data("spectral_pair_projection.json")
    prior_pair = data("spectral_pair_deletion.json")
    pair_next = data("spectral_pair_next.json")
    pair_proofs = summary["pair_projection_proof_dependency_sha256"]
    next_proofs = summary["pair_next_proof_dependency_sha256"]
    assert set(pair_proofs) == {"spectral_pair_" + family + suffix for family in ("deletion", "projection")
                                for suffix in (".py", ".json", ".md", "_audit.md")}
    assert set(next_proofs) == {"spectral_pair_next" + suffix for suffix in (".py", ".json", ".md", "_audit.md")}
    check_map(pair_proofs)
    check_map(next_proofs)
    for item in (pair, prior_pair, pair_next):
        assert item["complete"] is True and "audit_complete" not in item
        check_map(item["input_sha256"])
        assert item["input_sha256"].items() <= snapshot["input_sha256"].items()
        assert item["input_sha256"][source_name] == source_hash
    assert pair["source_id"] == prior_pair["source_id"] == 9
    assert pair["excluded_source_id"] == [9] and prior_pair["new_parent_exclusion"] == []
    assert pair["implementation_sha256"] == file_sha("spectral_pair_projection.py")
    assert prior_pair["implementation_sha256"] == file_sha("spectral_pair_deletion.py")
    ordinary9 = ordinary_identity(9, prior_pair["record_file"], prior_pair["record_sha256"])
    assert prior_pair["deck"] == ordinary9["deck"] and prior_pair["target"] == ordinary9["target"]
    assert pair["deletion_type_index_base"] == prior_pair["deck_index_base"] == 0
    assert len(prior_pair["deck"]) == 12 and len(prior_pair["pair_evidence"]) == 12
    assert all(len(row) == 12 for row in prior_pair["pair_evidence"])
    assert prior_pair["maximal_compatible_type_clique"] == [[1], [2], [3], [6], [7], [8], [0, 4, 5, 9], [10], [11]]
    assert prior_pair["unique_compatible_integer_count"] == pair["unique_deletion_type_count"] == [0, 0, 0, 0, 30, 1, 0, 0, 0, 28, 0, 0]
    assert summary["pair_source_9_unique_compatible_count"] == pair["unique_deletion_type_count"]
    for field, expected in {
        "supported_eigenvalue": 11, "supported_eigenspace_dimension": 5, "support_deletion_type": [4],
        "principal_order": 30, "deleted_coordinates": 29, "retained_negative_eigenvalue": -5,
        "retained_negative_multiplicity_lower_bound": 12, "exact_Seidel_squared_trace": 870,
        "forced_squared_trace_lower_bound": 905, "strict_contradiction_margin": 35,
        "uses_rank_one_assumption": False, "uses_pair_quotient_geometry": False,
    }.items():
        assert pair["exclusion"][field] == expected
    assert pair["rank_three_auxiliary"]["used_for_exclusion"] is False
    assert pair_next["source_id"] == 7 and pair_next["assessment_complete"] is True
    assert pair_next["whole_parent_exclusion"] is True
    assert pair_next["selected_source_id"] == pair_next["completed_source_id"] == pair_next["excluded_source_id"] == [7]
    assert pair_next["pending_source_id"] == [] and pair_next["deletion_index_base"] == 0
    assert pair_next["implementation_sha256"] == file_sha("spectral_pair_next.py")
    assert tuple(pair_next["F_coefficient_descending"]) == coefficients[7] and pair_next["spectrum_key"] == keys[7]
    ordinary7_name = pair_next["ordinary_record_file"]
    ordinary7 = ordinary_identity(7, ordinary7_name, pair_next["input_sha256"][ordinary7_name])
    assert pair_next["deck"] == ordinary7["deck"] and pair_next["target"] == ordinary7["target"]
    assert len(pair_next["deck"]) == 16
    for field, expected in {
        "constant_coefficient_by_type": [0, 0, 0, 0, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        "target_constant_coefficient": -20, "forced_nonzero_projection_type": 4,
        "forced_support_size": 20, "supported_eigenvalue": 11, "projector_rank": 5,
        "retained_minus_five_multiplicity": 2, "exact_Seidel_squared_trace": 380,
        "forced_squared_trace_lower_bound": 655, "strict_contradiction_margin": 275,
        "uses_pair_compatibility": False, "uses_specific_integer_configuration": False,
        "uses_rank_one_assumption": False,
    }.items():
        assert pair_next["exclusion"][field] == expected
    assert pair_next["exclusion"]["constant_coefficient_by_type"] == [p[-1] for p in ordinary7["deck"]]
    assert pair_next["exclusion"]["target_constant_coefficient"] == ordinary7["target"][-1]
    for stem in ("spectral_pair_projection", "spectral_pair_next"):
        review = disk(stem + "_audit.md")
        assert b"PASS" in review
        for suffix in (".py", ".json", ".md"):
            assert file_sha(stem + suffix).encode() in review
    assert {7, 9} <= prior_remaining & no_simple
    assert summary["pair_source_7_exclusion_uses_auxiliary_pair_table"] is False

    profile_name = "spectral_resultant_squareclass_profile.json"
    profile_audit_name = "spectral_resultant_squareclass_profile_audit.json"
    profile, profile_audit = data(profile_name), data(profile_audit_name)
    assert profile["factor_profile_complete"] is True
    assert profile_audit["audit_complete"] is True and profile_audit["factor_profile_complete"] is True
    assert profile["input_sha256"] == profile_audit["input_sha256"]
    for mapping in (profile["input_sha256"], profile_audit["artifact_sha256"], profile_audit["independent_helper_sha256"]):
        check_map(mapping)
        assert mapping.items() <= snapshot["input_sha256"].items()
    for item in (profile, profile_audit):
        assert ids(item["selected_source_id"]) == prior_remaining
        assert item["selected_count"] == item["completed_factor_profile_count"] == 577
    profile_rows, profile_verified = indexed(profile["candidate"]), indexed(profile_audit["candidate"])
    assert set(profile_rows) == set(profile_verified) == prior_remaining
    high_only = set()
    for i, row in profile_rows.items():
        checked = profile_verified[i]
        assert checked["complete"] is True and checked["minimal_polynomial_and_factor_product_verified"] is True
        for field in ("factor", "simple_factor_count", "simple_factor_degree", "has_simple_integer_root",
                      "has_simple_quadratic_factor", "has_simple_factor_of_degree_at_least_three",
                      "high_degree_only", "deletion_deck_size", "ordinary_record_file", "ordinary_record_sha256"):
            assert row[field] == checked[field]
        original = ordinary_identity(i, row["ordinary_record_file"], row["ordinary_record_sha256"])
        assert row["deletion_deck_size"] == original["deck_size"]
        assert row["has_simple_integer_root"] == (i in simple)
        factor_degrees = [factor["degree"] for factor in row["factor"] if factor["simple"]]
        assert row["simple_factor_degree"] == factor_degrees and len(factor_degrees) == row["simple_factor_count"] > 0
        assert row["high_degree_only"] == all(degree >= 3 for degree in factor_degrees)
        if row["high_degree_only"]:
            high_only.add(i)
    assert len(high_only) == profile["high_degree_only_spectrum_count"] == profile_audit["high_degree_only_spectrum_count"] == 258
    assert high_only <= prior_remaining & no_simple and not high_only & {7, 9}
    assert all(profile_rows[i]["has_simple_quadratic_factor"] is True for i in (7, 9))

    screen_name = "spectral_resultant_squareclass_screen.json"
    screen_audit_name = "spectral_resultant_squareclass_screen_audit.json"
    screen, screen_audit = data(screen_name), data(screen_audit_name)
    assert screen_audit["audit_complete"] is True and screen_audit["audited_assessment_complete"] is True
    assert screen_audit["independent_standard_library_verifier"] is True
    assert screen_audit["imports_producer_sage_or_lp_solver"] is False
    assert screen["assessment_complete"] is True and screen["fragment_complete"] is True
    assert screen["input_sha256"] == screen_audit["input_sha256"]
    for mapping in (screen["input_sha256"], screen_audit["artifact_sha256"], screen_audit["independent_helper_sha256"],
                    screen_audit["profile_precedent_sha256"], screen_audit["checkpoint_sha256"], screen_audit["ordinary_record_sha256"]):
        check_map(mapping)
        assert mapping.items() <= snapshot["input_sha256"].items()
    for item in (screen, screen_audit):
        assert ids(item["selected_source_id"]) == ids(item["completed_source_id"]) == high_only
        assert item["selected_count"] == item["completed_count"] == 258
        assert item["pending_source_id"] == [] and item["interrupted_source_id"] is None
    assert screen_audit["complete_checkpoint_discovery_matches_manifest"] is True
    screen_rows, screen_checked = indexed(screen["candidate"]), indexed(screen_audit["candidate"])
    assert set(screen_rows) == set(screen_checked) == high_only
    screen_excluded = ids(screen["excluded_source_id"])
    assert screen_excluded == ids(screen_audit["excluded_source_id"]) and len(screen_excluded) == 236
    assert ids(screen["retained_source_id"]) == ids(screen_audit["retained_source_id"]) == high_only - screen_excluded
    checkpoint_hashes, screen_ordinary_hashes = {}, {}
    factor_total = joint_total = primal_total = diagonal_total = zero_cartesian_total = 0
    for i in sorted(high_only):
        meta, checked = screen_rows[i], screen_checked[i]
        assert meta["complete"] is True
        for flag in ("complete", "factor_certificate_coverage_complete", "joint_certificate_coverage_complete"):
            assert checked[flag] is True
        name = meta["record_file"]
        assert name == checked["record_file"]
        assert file_sha(name) == meta["record_sha256"] == checked["record_sha256"]
        record = data(name)
        assert record["format"] == 1 and record["complete"] is True and record["source_id"] == i
        assert record["input_sha256"] == screen["input_sha256"]
        inner = record["candidate"]
        assert inner["source_id"] == i and inner["complete"] is True
        for bound in (meta, checked, profile_rows[i], prior_rows[i]):
            assert bound["ordinary_record_file"] == inner["ordinary_record_file"]
            assert bound["ordinary_record_sha256"] == inner["ordinary_record_sha256"]
        original = ordinary_identity(i, inner["ordinary_record_file"], inner["ordinary_record_sha256"])
        deck_size = original["deck_size"]
        assert meta["deletion_deck_size"] == checked["deletion_deck_size"] == inner["deletion_deck_size"] == deck_size
        assert inner["minimal_polynomial_descending"] == profile_rows[i]["minimal_polynomial_descending"]
        factors = inner["factor_profile"]
        assert [f["factor"] for f in factors] == [f for f in profile_rows[i]["factor"] if f["simple"]]
        assert len(factors) == meta["simple_factor_count"] == checked["simple_factor_count"] == len(checked["factor_profile"])
        for factor, verified in zip(factors, checked["factor_profile"]):
            assert factor["factor"]["polynomial_descending"] == verified["polynomial_descending"]
            assert factor["factor"]["degree"] == verified["degree"] >= 3
            assert factor["factor"]["derivative_resultant"] == verified["derivative_resultant"]
            assert verified["fixed_norm_cross_check_verified"] is True
            assert any(verified["nonzero_target_residue_ascending"])
            assert len(factor["diagonal"]) == verified["verified_diagonal_resultant_count"] == deck_size
            assert len(factor["compatible_class"]) == verified["compatible_class_count"]
        joints = inner["joint_class"]
        assert len(joints) == meta["joint_class_count"] == checked["joint_class_count"] == len(checked["verified_joint_class"])
        assert [r["joint_class_index"] for r in checked["verified_joint_class"]] == list(range(len(joints)))
        statuses = [r["configuration"]["status"] for r in joints]
        assert statuses == [r["status"] for r in checked["verified_joint_class"]]
        assert set(statuses) <= {"infeasible", "rationally feasible"}
        feasible = [j for j, status in enumerate(statuses) if status == "rationally feasible"]
        assert feasible == inner["rationally_feasible_joint_class_index"]
        assert len(feasible) == meta["rationally_feasible_joint_class_count"] == checked["verified_rational_witness_count"]
        assert len(joints) - len(feasible) == checked["verified_farkas_count"]
        assert meta["excluded"] == inner["excluded"] == checked["excluded"] == (not feasible) == (i in screen_excluded)
        assert meta["omitted_zero_target_prefix_count"] == checked["omitted_zero_target_prefix_count"] == len(inner["omitted_zero_target_prefix"]) == 0
        signatures = [tuple(r["compatible_class_index_by_factor"]) for r in joints]
        omitted = checked["omitted_cartesian_zero_target_class"]
        omitted_signatures = [tuple(r["compatible_class_index_by_factor"]) for r in omitted]
        joint_signature_set, omitted_signature_set = unique(signatures), unique(omitted_signatures)
        cartesian = set(product(*(range(len(f["compatible_class"])) for f in factors)))
        assert joint_signature_set.isdisjoint(omitted_signature_set)
        assert joint_signature_set | omitted_signature_set == cartesian
        assert len(omitted) == checked["omitted_cartesian_zero_target_class_count"]
        assert all(0 <= r["zero_target_factor_index"] < len(factors) for r in omitted)
        for field, inner_field in (("deletion_type_count_after_local_divisibility", "deletion_index_after_local_divisibility"),
                                    ("deletion_type_count_after_feasible_joint_class_union", "deletion_index_after_feasible_joint_class_union")):
            assert meta[field] == checked[field] == len(unique(inner[inner_field]))
        checkpoint_hashes[name] = meta["record_sha256"]
        screen_ordinary_hashes[inner["ordinary_record_file"]] = inner["ordinary_record_sha256"]
        factor_total += len(factors)
        joint_total += len(joints)
        primal_total += len(feasible)
        diagonal_total += len(factors) * deck_size
        zero_cartesian_total += len(omitted)
    assert checkpoint_hashes == screen_audit["checkpoint_sha256"] and len(checkpoint_hashes) == 258
    assert screen_ordinary_hashes == screen_audit["ordinary_record_sha256"] and len(screen_ordinary_hashes) == 258
    assert factor_total == screen["completed_simple_factor_count"] == screen_audit["simple_factor_count"] == 271
    assert joint_total == screen["joint_class_count"] == screen_audit["joint_class_count"] == 1867
    assert primal_total == screen["rationally_feasible_joint_class_count"] == screen_audit["verified_rational_witness_count"] == 24
    assert joint_total - primal_total == screen_audit["verified_farkas_count"] == 1843
    assert diagonal_total == screen["completed_diagonal_resultant_count"] == screen_audit["verified_diagonal_resultant_count"] == 224695
    assert zero_cartesian_total == screen_audit["omitted_cartesian_zero_target_class_count"] == 260

    # Reconstruct only saved branch identities, inheriting their prior audits.
    expected_branches, branch_family_count = {}, {}
    parity = data("spectral_rank_one_odd_parity.json")
    assert parity["assessment_complete"] is True
    parity_removed = {(r["source_id"], r["joint_class_index"]) for r in parity["branch"] if r["excluded"]}
    extension_audit = data("spectral_rank_one_extension_audit.json")
    assert extension_audit["audit_complete"] is True
    extension_checked = indexed(extension_audit["candidate"])
    assert len(extension_checked) == extension_audit["completed_count"] == 39
    extension_unprocessed = ids(extension_audit["unprocessed_source_id"])

    def save_branches(i, family, source_file, inner, selector, apply_parity=False):
        assert i not in expected_branches and inner["excluded"] is False
        indices = unique(selector)
        assert indices <= set(range(len(inner["joint_class"])))
        retained = [j for j in selector if not apply_parity or (i, j) not in parity_removed]
        assert retained
        tuples = []
        for j in retained:
            allowed = inner["joint_class"][j]["allowed_deletion_index"]
            assert unique(allowed) <= set(range(ordinary_records[i]["deck_size"]))
            tuples.append((family, source_file, j, tuple(allowed)))
        expected_branches[i] = tuples
        return len(tuples)

    for stem in ("spectral_rank_one_general", "spectral_rank_one_odd", "spectral_rank_one_extension", "spectral_rank_one_last"):
        name = stem + ".json"
        assert name in old["input_sha256"]
        saved = data(name)
        if stem == "spectral_rank_one_extension":
            assert extension_audit["artifact_sha256"][name] == file_sha(name)
            assert set(indexed(saved["candidate"])) == set(extension_checked) == ids(extension_audit["completed_source_id"])
            assert saved["completed_count"] == 39 and extension_unprocessed.isdisjoint(extension_checked)
            for checked in extension_checked.values():
                assert checked["complete"] is True
                assert checked["base_certificate_coverage_complete"] is True
                assert checked["primitive_support_certificate_coverage_complete"] is True
        else:
            assert saved["assessment_complete"] is True
        parents = count = 0
        for i, inner in indexed(saved["candidate"]).items():
            if i not in prior_remaining:
                continue
            ordinary_identity(i, inner["record_file"], inner["record_sha256"])
            selector = inner.get("retained_joint_class_index_after_primitive_parity")
            if selector is None:
                selector = inner["rationally_feasible_joint_class_index"]
            if stem == "spectral_rank_one_extension":
                assert selector == extension_checked[i]["retained_joint_class_index_after_primitive_parity"]
            count += save_branches(i, "rank_one", name, inner, selector, stem == "spectral_rank_one_odd")
            parents += 1
        branch_family_count[stem] = {"parent_count": parents, "branch_count": count}

    for manifest_stem, family, selector_field in (
            ("spectral_rank_one_tail", "rank_one", "retained_joint_class_index_after_primitive_parity"),
            ("spectral_low_rank_projection_screen", "rank_two", "rationally_feasible_joint_class_index")):
        name = manifest_stem + ".json"
        saved = data(name)
        assert saved["assessment_complete"] is True and name in old["input_sha256"]
        saved_rows = indexed(saved["candidate"])
        if family == "rank_one":
            assert extension_unprocessed <= {i for i, r in saved_rows.items() if r["complete"]}
        parents = count = 0
        for i, meta in saved_rows.items():
            if i not in prior_remaining:
                continue
            assert meta["complete"] is True
            ordinary_identity(i, meta["ordinary_record_file"], meta["ordinary_record_sha256"])
            record_name = meta["record_file"]
            assert file_sha(record_name) == meta["record_sha256"]
            wrapper = data(record_name)
            assert wrapper["format"] == 1 and wrapper["complete"] is True and wrapper["source_id"] == i
            assert wrapper["input_sha256"] == saved["input_sha256"]
            inner = wrapper["candidate"]
            assert inner["source_id"] == i and inner["excluded"] is False
            if family == "rank_one":
                ordinary_identity(i, inner["record_file"], inner["record_sha256"])
            else:
                assert inner["complete"] is True
                ordinary_identity(i, inner["ordinary_record_file"], inner["ordinary_record_sha256"])
            count += save_branches(i, family, record_name, inner, inner[selector_field])
            parents += 1
        branch_family_count[manifest_stem] = {"parent_count": parents, "branch_count": count}
    assert branch_family_count == {
        "spectral_rank_one_general": {"parent_count": 15, "branch_count": 22},
        "spectral_rank_one_odd": {"parent_count": 123, "branch_count": 352},
        "spectral_rank_one_extension": {"parent_count": 30, "branch_count": 80},
        "spectral_rank_one_last": {"parent_count": 4, "branch_count": 8},
        "spectral_rank_one_tail": {"parent_count": 67, "branch_count": 149},
        "spectral_low_rank_projection_screen": {"parent_count": 80, "branch_count": 116},
    }
    assert len(expected_branches) == 319 and sum(map(len, expected_branches.values())) == 727
    rank_one_ids = {i for i, value in expected_branches.items() if value[0][0] == "rank_one"}
    rank_two_ids = {i for i, value in expected_branches.items() if value[0][0] == "rank_two"}
    assert rank_one_ids == prior_remaining & simple and len(rank_one_ids) == 239
    assert len(rank_two_ids) == 80 and rank_one_ids.isdisjoint(rank_two_ids)
    assert rank_two_ids == {i for i in prior_remaining if prior_rows[i]["rank_two_projection_status"] == "retained"}

    support_name = "spectral_projection_support.json"
    support_audit_name = "spectral_projection_support_audit.json"
    support, support_audit = data(support_name), data(support_audit_name)
    assert file_sha(support_audit_name) == "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b"
    assert support_audit["audit"] == "pass" and support_audit["audit_complete"] is True
    assert support_audit["failure"] is None
    assert support_audit["source_sha256"] == file_sha(support_name)
    assert support_audit["audit_source_sha256"] == file_sha("spectral_projection_support_audit.py")
    assert support_audit["branch_source_coverage_and_ordinary_index_binding_checked"] is True
    assert support_audit["all_claimed_new_exclusions_independently_verified"] is True
    assert support["input_sha256"] == support_audit["verified_input_sha256"]
    assert len(support["input_sha256"]) == 736
    check_map(support["input_sha256"])
    assert support["input_sha256"].items() <= snapshot["input_sha256"].items()
    assert support["baseline_file"] == old_prefix + ".json" and support["baseline_sha256"] == file_sha(old_prefix + ".json")
    assert support["input_sha256"][source_name] == source_hash
    assert support["complete"] is True and support["pending_source_id"] == []
    assert ids(support["planned_source_id"]) == ids(support["completed_source_id"]) == prior_remaining
    assert support["completed_count"] == support_audit["completed_parent_count"] == 577
    support_rows, support_checked = indexed(support["candidate"]), indexed(support_audit["candidate"])
    assert set(support_rows) == set(support_checked) == prior_remaining
    support_excluded = ids(support["support_excluded_source_id"])
    assert support_excluded == ids(support_audit["verified_support_excluded_source_id"]) and len(support_excluded) == 28
    assert ids(support["known_prior_source_id_not_counted_as_new"]) == {9}
    assert ids(support["new_support_excluded_source_id"]) == ids(support_audit["verified_new_support_excluded_source_id"]) == support_excluded - {9}
    assert support["planned_rank_one_parent_count"] == 239 and support["planned_rank_two_parent_count"] == 80
    rejected_branch_count = total_support_deck = 0
    for i in sorted(prior_remaining):
        meta, checked = support_rows[i], support_checked[i]
        assert meta["complete"] is True and checked["audit"] == "pass"
        original = ordinary_identity(i, meta["ordinary_record_file"], meta["ordinary_record_sha256"])
        assert support["input_sha256"][meta["ordinary_record_file"]] == meta["ordinary_record_sha256"]
        assert meta["deletion_deck_size"] == checked["ordinary_deletion_type_count"] == original["deck_size"]
        factors = meta["factor"]
        assert len(factors) == checked["factor_count"] == len(profile_rows[i]["factor"])
        support_factor_identity = {(tuple(r["factor_x_descending"]), r["degree"], r["multiplicity"]) for r in factors}
        prior_factor_identity = {(tuple(r["polynomial_descending"]), r["degree"], r["multiplicity"]) for r in profile_rows[i]["factor"]}
        assert support_factor_identity == prior_factor_identity and len(support_factor_identity) == len(factors)
        expected = [("ordinary", None, None, tuple(range(original["deck_size"])))] + expected_branches.get(i, [])
        actual = [(case["family"], case.get("source_file"), case.get("joint_class_index"), tuple(case["allowed_deletion_index"]))
                  for case in meta["case"]]
        assert actual == expected
        assert len(expected) - 1 == meta["projection_branch_count"] == checked["projection_branch_count"]
        for case in meta["case"]:
            if case["family"] != "ordinary":
                assert case["source_file"] in support["input_sha256"]
            assert [r["factor_index"] for r in case["factor_support"]] == list(range(len(factors)))
            assert case["excluded"] == any(r["excluded"] for r in case["factor_support"])
        ordinary_failed = meta["case"][0]["excluded"]
        branches_failed = bool(expected_branches.get(i)) and all(case["excluded"] for case in meta["case"][1:])
        assert meta["ordinary_support_excluded"] == ordinary_failed
        assert meta["all_projection_branches_support_excluded"] == branches_failed
        assert meta["parent_excluded"] == checked["parent_excluded"] == (ordinary_failed or branches_failed) == (i in support_excluded)
        assert meta["already_known_source_9"] == (i == 9)
        rejected = sum(case["excluded"] for case in meta["case"][1:])
        assert rejected == checked["excluded_projection_branch_count"]
        rejected_branch_count += rejected
        total_support_deck += original["deck_size"]
    assert rejected_branch_count == support["excluded_projection_branch_count"] == 219
    assert total_support_deck == support["planned_ordinary_deletion_type_count"] == 474885
    assert len(ordinary_records) == 577

    # Unite original coefficient keys, preserving every raw proof and assigning
    # its first available counting method according to the frozen priority.
    raw_ids = {"pair_projection": {9}, "pair_next": {7}, "resultant_squareclass": screen_excluded,
               "projection_support": support_excluded}
    priority = ["pair_projection", "pair_next", "resultant_squareclass", "projection_support"]
    assert summary["new_method_priority_order"] == snapshot["new_method_priority_order"] == priority
    raw_keys = {name: {keys[i] for i in value} for name, value in raw_ids.items()}
    assert all(value <= prior_remaining for value in raw_ids.values())
    assert {name: key_set(value) for name, value in summary["raw_new_evidence_source_id"].items()} == raw_keys
    old_methods = {name: key_set(value) for name, value in old["method_source_id"].items()}
    assert set().union(*old_methods.values()) == {keys[i] for i in prior_excluded}
    assert sum(map(len, old_methods.values())) == 1141
    new_methods = {}
    for position, name in enumerate(priority):
        earlier = set().union(*(raw_keys[n] for n in priority[:position]))
        new_methods[name] = raw_keys[name] - earlier
    methods = {**old_methods, **new_methods}
    added_keys = set().union(*raw_keys.values())
    excluded_keys = {keys[i] for i in prior_excluded} | added_keys
    remaining_keys = set(keys.values()) - excluded_keys
    added = {i for i in all_id if keys[i] in added_keys}
    remaining = {i for i in all_id if keys[i] in remaining_keys}
    overlaps = {first + " & " + second: sorted(raw_ids[first] & raw_ids[second]) for first, second in combinations(priority, 2)}
    assert {name: value for name, value in overlaps.items() if value} == {
        "pair_projection & projection_support": [9], "pair_next & projection_support": [7],
        "resultant_squareclass & projection_support": [497, 1474],
    }
    assert overlaps == summary["new_evidence_overlap_source_id"]
    assert sum(map(len, raw_ids.values())) == summary["new_evidence_raw_exclusion_count"] == 266
    assert 266 - len(added) == summary["new_evidence_duplicate_count"] == 4
    assert len(added) == summary["new_excluded_count"] == 262 and ids(summary["new_excluded_source_id"]) == added
    assert {name: key_set(value) for name, value in summary["new_method_source_id"].items()} == new_methods
    assert {name: key_set(value) for name, value in summary["method_source_id"].items()} == methods
    expected_method_count = {**old["exclusion_method_count"], "pair_projection": 1, "pair_next": 1,
                             "resultant_squareclass": 236, "projection_support": 24}
    assert {name: len(value) for name, value in methods.items()} == summary["exclusion_method_count"] == expected_method_count
    assert all(a.isdisjoint(b) for a, b in combinations(methods.values(), 2))
    assert set().union(*methods.values()) == excluded_keys and sum(map(len, methods.values())) == 1403
    assert key_set(summary["excluded_source_id"]) == excluded_keys and len(excluded_keys) == summary["unconditional_excluded_count"] == 1403
    assert key_set(summary["remaining_source_id"]) == remaining_keys
    assert len(remaining) == summary["remaining_count"] == summary["remaining_ordinary_feasible_count"] == 315
    assert remaining <= simple | no_simple
    assert len(remaining & simple) == summary["remaining_simple_integer_count"] == 223
    assert len(remaining & no_simple) == summary["remaining_no_simple_integer_count"] == 92
    assert len(remaining & high_only) == summary["remaining_high_degree_only_count"] == 22
    assert len((remaining & no_simple) - high_only) == summary["remaining_no_simple_integer_with_simple_quadratic_count"] == 70
    assert all(profile_rows[i]["has_simple_quadratic_factor"] for i in (remaining & no_simple) - high_only)
    assert summary["baseline_excluded_count"] == 1141 and summary["baseline_remaining_count"] == 577
    changed = {"previous_summary_status", "status", "remain", "exclusion_method"}
    introduced = {"previous_summary_file", "new_parent_exclusion_evidence", "pair_projection_excluded", "pair_next_excluded",
                  "resultant_screen_status", "resultant_screen_parent_complete", "resultant_screen_parent_independently_audited",
                  "resultant_record_file", "resultant_record_sha256", "projection_support_status",
                  "projection_support_parent_complete", "projection_support_parent_independently_audited"}
    for i, row in rows.items():
        prior = prior_rows[i]
        assert row["spectrum_key"] == prior["spectrum_key"] == keys[i]
        assert tuple(row["F_coefficient_descending"]) == tuple(prior["F_coefficient_descending"]) == coefficients[i]
        assert {k: v for k, v in row.items() if k not in changed | introduced} == {k: v for k, v in prior.items() if k not in changed}
        assert row["previous_summary_status"] == prior["status"] and row["previous_summary_file"] == old_prefix + ".json"
        assert row["status"] == ("excluded" if keys[i] in excluded_keys else "ordinary-feasible")
        assert row["remain"] == (i in remaining)
        assert row["exclusion_method"] == [name for name, value in methods.items() if keys[i] in value]
        assert row["new_parent_exclusion_evidence"] == [name for name in priority if i in raw_ids[name]]
        assert row["pair_projection_excluded"] == (i == 9) and row["pair_next_excluded"] == (i == 7)
        resultant_status = "excluded" if i in screen_excluded else "retained" if i in high_only else "outside-selected-high-degree-only"
        assert row["resultant_screen_status"] == resultant_status
        assert row["resultant_screen_parent_complete"] == row["resultant_screen_parent_independently_audited"] == (i in high_only)
        if i in high_only:
            assert row["resultant_record_file"] == screen_rows[i]["record_file"]
            assert row["resultant_record_sha256"] == screen_rows[i]["record_sha256"]
        else:
            assert "resultant_record_file" not in row and "resultant_record_sha256" not in row
        support_status = "excluded" if i in support_excluded else "retained" if i in prior_remaining else "outside-B17-remaining"
        assert row["projection_support_status"] == support_status
        assert row["projection_support_parent_complete"] == row["projection_support_parent_independently_audited"] == (i in prior_remaining)
    assert dict(Counter(row["status"] for row in rows.values())) == summary["status_count"] == {"excluded": 1403, "ordinary-feasible": 315}
    for field in ("profile_high_degree_only_source_id", "resultant_selected_source_id", "resultant_completed_source_id"):
        assert ids(summary[field]) == high_only
    assert ids(summary["resultant_retained_source_id"]) == high_only - screen_excluded
    for field in ("support_selected_source_id", "support_completed_source_id", "support_independently_audited_source_id"):
        assert ids(summary[field]) == prior_remaining
    assert summary["resultant_pending_source_id"] == summary["support_pending_source_id"] == []
    assert ids(summary["support_reported_new_excludes_known_source_9"]) == support_excluded - {9}
    for field, expected in {
        "profile_source_count": 577, "resultant_selected_count": 258, "resultant_completed_count": 258,
        "resultant_independently_audited_parent_count": 258, "resultant_simple_factor_count": 271,
        "resultant_joint_class_count": 1867, "resultant_verified_farkas_count": 1843,
        "resultant_verified_rational_witness_count": 24, "resultant_zero_target_omitted_cartesian_branch_count": 260,
        "ordinary_pending_count": 0, "ordinary_completed_count": 1214, "ordinary_excluded_count": 572,
        "ordinary_rationally_feasible_count": 642, "simple_integer_classification_domain_count": 642,
        "simple_integer_spectrum_count": 289, "no_simple_integer_spectrum_count": 353,
    }.items():
        assert summary[field] == expected
    for field in ("summary_complete", "source_enumeration_complete", "admissible_deletion_complete",
                  "resultant_assessment_complete", "resultant_scope_disjoint_from_pair_7_and_9",
                  "support_producer_assessment_complete", "support_independent_audit_covers_all_completed_parents",
                  "support_all_excluded_parents_independently_audited"):
        assert summary[field] is True
    for field in ("deletion_complete", "inherited_simple_integer_classification_recomputed",
                  "conditional_geometric_cases_counted_as_new_spectra", "lp_or_old_mathematical_verification_rerun"):
        assert summary[field] is False
    assert summary["source_count"] == 1718 and summary["frozen_batch"] == "B18"
    assert summary["matrix_existence_status"] == "unsolved"
    assert summary["excluded_from_union_scope"] == ["conditional 730-edge and triangle geometry",
        "conditional integer-spectrum-8 branches", "later resultant lattice, field, and extension screens"]

    # Extract only the pinned Input class and exercise its embedded-file path.
    helper_name = "spectral_exclusion_summary_next.py"
    module = ast.parse(disk(helper_name), filename=helper_name)
    reader_node = next(n for n in module.body if isinstance(n, ast.ClassDef) and n.name == "Input")
    namespace = {"Path": Path, "sha": sha, "json": json, "WORK": Path("/__unavailable_live_summary_input__")}
    exec(compile(ast.Module(body=[reader_node], type_ignores=[]), helper_name, "exec"), namespace)
    reader = namespace["Input"](snapshot)
    for name, entry in embedded.items():
        assert reader.read(name) == entry["content"].encode("utf-8")
    assert reader.checked_sha256 == {name: snapshot["input_sha256"][name] for name in embedded}

    result = {
        "audit_complete": True, "freeze_recommended": True, "frozen_batch": "B18",
        "scope": "Independent frozen fingerprints, complete source and parent identities, saved branch coverage, and coefficient-key union; mathematical correctness inherited from exact independent audits, with no certificate or classification rerun",
        "artifact_sha256": main_four, "previous_twenty_four_file_sha256": old_twenty_four,
        "previous_twenty_four_files_unchanged": True,
        "audit_script_sha256": sha(Path(__file__).read_bytes()), "source_sha256": source_hash,
        "verified_input_file_count": 1758, "verified_source_row_count": 1718,
        "verified_ordinary_parent_identity_count": 577, "inherited_excluded_count": 1141,
        "inherited_simple_integer_classification_count": 642,
        "final_evidence_sha256": final_evidence,
        "pair_projection_proof_dependency_sha256": pair_proofs,
        "pair_next_proof_dependency_sha256": next_proofs,
        "pair_source_9_full_deletion_type_count": 12, "pair_source_7_full_deletion_type_count": 16,
        "pair_proof_coverage_inherited_from_pinned_markdown_audits": True,
        "pair_json_audit_complete_fields_exist": False,
        "resultant_profile_parent_count": 577, "resultant_high_degree_only_parent_count": 258,
        "verified_resultant_checkpoint_count": 258, "verified_resultant_factor_count": 271,
        "verified_resultant_joint_metadata_count": 1867,
        "inherited_verified_farkas_count": 1843, "inherited_verified_rational_witness_count": 24,
        "verified_zero_target_omitted_cartesian_branch_count": 260,
        "all_cartesian_signatures_covered_once": True,
        "resultant_checkpoint_and_ordinary_coefficient_identity_match": True,
        "support_verified_input_file_count": 736, "support_independently_audited_parent_count": 577,
        "support_original_branch_parent_count": 319, "support_original_branch_count": 727,
        "support_original_branch_family_count": branch_family_count,
        "support_original_branch_source_and_ordinary_index_identity_match": True,
        "support_raw_excluded_count": 28, "support_verified_rejected_projection_branch_count": 219,
        "new_method_priority_order": priority,
        "raw_new_evidence_source_id": {name: sorted(value) for name, value in raw_ids.items()},
        "new_evidence_overlap_source_id": overlaps,
        "new_evidence_raw_exclusion_count": 266, "new_evidence_duplicate_count": 4,
        "new_excluded_count": 262, "new_excluded_source_id": sorted(added),
        "exclusion_method_count": expected_method_count, "pairwise_counting_methods_disjoint": True,
        "unconditional_excluded_count": 1403, "remaining_count": 315,
        "remaining_simple_integer_count": 223, "remaining_no_simple_integer_count": 92,
        "remaining_high_degree_only_count": 22, "remaining_no_simple_integer_with_simple_quadratic_count": 70,
        "ordinary_pending_count": 0, "all_row_status_and_classification_matches": True,
        "embedded_reader_works_without_live_paths": True,
        "summary_assessment_called": False, "lp_or_old_mathematical_verification_rerun": False,
        "new_factorization_or_simple_integer_classification_run": False,
        "conditional_or_later_batch_exclusions_counted": False,
        "matrix_existence_status": "unsolved", "cpu_seconds": time.process_time() - started,
    }
    (work / (prefix + "_audit.json")).write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({name: result[name] for name in (
        "audit_complete", "freeze_recommended", "verified_input_file_count", "new_excluded_count",
        "unconditional_excluded_count", "remaining_count", "support_original_branch_count", "cpu_seconds")}, indent=2))


if __name__ == "__main__":
    main()
