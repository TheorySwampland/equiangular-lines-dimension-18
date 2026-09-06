"""Independent next-union audit, adapted from the previous audit framework.

No previous auditor or either summary assessment is imported or executed.
Only the original summary Input classes are exercised for embedded replay.
Mathematical certificates are inherited from the fingerprinted audits.
"""

from collections import Counter
import hashlib
import json
from pathlib import Path
import time


def main():
    started = time.process_time()
    work = Path(__file__).resolve().parent
    prefix = "spectral_exclusion_summary_next"
    old_prefix = "spectral_exclusion_summary"
    old_hash = {
        ".py": "fa0e303ffc5b7f0f307977afff858177e9a46165054aa4af3dd73d7e8aa071cc",
        ".json": "0514ff45b33deb99dac6ddc8cdcc825aef9edf223a4441d81900bbc8953a1d0a",
        ".md": "cf905fe34eb896e46ba89b240712a7ca5c9c2a39c3c02d0fafa74d53453b0677",
        "_input.json": "543b3ab601575a403ef0baad2371da1f672e371d72fa5861ad2669264579125c",
        "_audit.py": "a0c159103dffc0f653ca091d3d30b4095c5c4523d0c1f61aead5f91ac29bdf02",
        "_audit.json": "25291e0051ab121b56e50d99c967ed13e9c0fc279902a426c6a98b06d69210ab",
    }
    raw = {}

    def sha(content):
        return hashlib.sha256(content).hexdigest()

    def disk(name):
        if name not in raw:
            raw[name] = (work / name).read_bytes()
        return raw[name]

    def data(name):
        return json.loads(disk(name))

    snapshot = data(prefix + "_input.json")
    summary = data(prefix + ".json")
    embedded = snapshot["embedded_utf8_file"]
    assert set(embedded) == {"spectral_deletion_resume.json", "spectral_deletion_resume_audit.json"}
    for name, saved in embedded.items():
        raw[name] = saved["content"].encode("utf-8")
        assert sha(raw[name]) == saved["sha256"] == snapshot["input_sha256"][name]
    assert set(snapshot["external_file"]) == set(snapshot["input_sha256"]) - set(embedded)
    assert len(snapshot["external_file"]) == len(set(snapshot["external_file"])) == 1243
    assert snapshot["input_sha256"] == summary["input_sha256"]
    for name, expected in snapshot["input_sha256"].items():
        assert sha(disk(name)) == expected, name
    assert len(snapshot["input_sha256"]) == summary["checked_input_file_count"] == 1245
    assert summary["input_snapshot_sha256"] == sha(disk(prefix + "_input.json"))
    assert summary["summary_script_sha256"] == sha(disk(prefix + ".py"))
    for name, expected in snapshot["final_freeze_sha256"].items():
        assert sha(disk(name)) == expected
    for suffix, expected in old_hash.items():
        assert sha(disk(old_prefix + suffix)) == expected

    old = data(old_prefix + ".json")
    old_audit = data(old_prefix + "_audit.json")
    old_snapshot = data(old_prefix + "_input.json")
    assert old_audit["audit_complete"] is True and old_audit["freeze_recommended"] is True
    assert old["input_sha256"] == old_snapshot["input_sha256"]
    for name, saved in old_snapshot["embedded_utf8_file"].items():
        assert sha(saved["content"].encode("utf-8")) == saved["sha256"] == old_snapshot["input_sha256"][name]
    for name in old_snapshot["external_file"]:
        assert sha(disk(name)) == old_snapshot["input_sha256"][name]

    source = data("spectral_general_enum.json")
    manifest = data("spectral_deletion_resume.json")
    deletion_audit = data("spectral_deletion_resume_audit.json")
    higher = data("spectral_higher_congruence.json")
    extension = data("spectral_rank_one_extension.json")
    extension_audit = data("spectral_rank_one_extension_audit.json")
    assert source["complete"] is True and source["polynomial_count"] == 1718
    source_hash = sha(disk("spectral_general_enum.json"))
    assert source_hash == summary["source_sha256"] == old["source_sha256"] == old_audit["source_sha256"]
    coefficients = {i: tuple(row["coefficient"]) for i, row in enumerate(source["polynomial"], 1)}
    keys = {i: sha(json.dumps(list(value), separators=(",", ":")).encode())
            for i, value in coefficients.items()}
    assert len(coefficients) == len(set(coefficients.values())) == len(set(keys.values())) == 1718

    def key_set(ids):
        assert len(ids) == len(set(ids))
        return {keys[i] for i in ids}

    def indexed(rows):
        result = {row["source_id"]: row for row in rows}
        assert len(result) == len(rows)
        return result

    methods = {"ordinary_deletion": key_set(manifest["excluded_source_id"]),
               "higher_congruence": key_set(higher["excluded_source_id"])}
    for name in ("rank_one_general", "rank_one_odd", "rank_one_odd_parity"):
        methods[name] = key_set(old["method_source_id"][name])
    methods["rank_one_extension"] = key_set(extension["excluded_source_id"])
    expected_counts = {"ordinary_deletion": 568, "higher_congruence": 504,
                       "rank_one_general": 17, "rank_one_odd": 11,
                       "rank_one_odd_parity": 3, "rank_one_extension": 9}
    assert {name: len(values) for name, values in methods.items()} == expected_counts
    assert summary["exclusion_method_count"] == expected_counts
    assert {name: key_set(ids) for name, ids in summary["method_source_id"].items()} == methods
    excluded = set().union(*methods.values())
    remaining = set(keys.values()) - excluded
    feasible = key_set(manifest["rationally_feasible_source_id"])
    pending = key_set(manifest["admissible_pending_source_id"])
    assert len(excluded) == sum(map(len, methods.values())) == 1112
    assert len(feasible) == 642 and len(remaining) == 606
    assert len(feasible - excluded) == 602 and len(pending) == 4
    assert remaining == (feasible - excluded) | pending
    for field, expected in [("excluded_source_id", excluded), ("remaining_source_id", remaining),
                            ("remaining_ordinary_feasible_source_id", feasible - excluded),
                            ("pending_source_id", pending)]:
        assert key_set(summary[field]) == expected
    assert len(summary["pairwise_exclusion_overlap_count"]) == 15
    assert all(value == 0 for value in summary["pairwise_exclusion_overlap_count"].values())
    assert key_set(old["excluded_source_id"]) <= excluded
    assert key_set(summary["newly_excluded_since_previous_summary_source_id"]) == excluded - key_set(old["excluded_source_id"])

    assert deletion_audit["complete"] is True
    assert manifest["source_sha256"] == deletion_audit["source_sha256"] == source_hash
    assert deletion_audit["manifest_sha256"] == sha(raw["spectral_deletion_resume.json"])
    assert deletion_audit["congruence_evidence_sha256"] == sha(disk("spectral_higher_congruence.json"))
    assert key_set(deletion_audit["congruence_excluded_source_id"]) == methods["higher_congruence"]
    assert higher["filter_complete"] is True and higher["source_enumeration_complete"] is True
    assert higher["source_sha256"] == source_hash

    assert extension["assessment_complete"] is False
    assert extension_audit["audit_complete"] is True and extension_audit["audited_assessment_complete"] is False
    assert extension["input_sha256"]["spectral_general_enum.json"] == source_hash
    assert extension["input_sha256"] == extension_audit["input_sha256"]
    assert extension["input_record_sha256"] == extension_audit["input_record_sha256"]
    for mapping in (extension["input_sha256"], extension["input_record_sha256"],
                    extension_audit["artifact_sha256"], extension_audit["independent_selection_input_sha256"]):
        for name, expected in mapping.items():
            assert sha(disk(name)) == expected
    ext_rows = indexed(extension["candidate"])
    ext_audit_rows = indexed(extension_audit["candidate"])
    assessed = set(ext_rows)
    unfinished = set(extension["unprocessed_source_id"])
    deferred = set(extension["deferred_odd_only_at_least_nine_distinct_source_id"])
    selected = set(extension["selected_source_id"])
    assert assessed == set(ext_audit_rows) == set(extension_audit["completed_source_id"])
    assert selected == assessed | unfinished and not assessed & unfinished
    assert selected.isdisjoint(deferred)
    assert (len(selected), len(assessed), len(unfinished), len(deferred)) == (55, 39, 16, 59)
    for field in ("selected_source_id", "unprocessed_source_id", "deferred_odd_only_at_least_nine_distinct_source_id"):
        assert extension[field] == extension_audit[field]
    assert extension["interrupted_source_id"] == extension_audit["interrupted_source_id"] == 593
    assert 593 in unfinished
    assert extension["excluded_source_id"] == extension_audit["excluded_source_id"] == [378, 515, 530, 546, 836, 920, 1126, 1165, 1406]
    assert extension["new_excluded_source_id"] == extension["excluded_source_id"]
    square = set(extension["excluded_by_square_class_source_id"])
    parity = set(extension["new_excluded_by_primitive_parity_source_id"])
    assert len(square) == 8 and parity == {1406} and not square & parity
    assert square | parity == set(extension["excluded_source_id"])
    assert set(extension_audit["excluded_by_square_class_source_id"]) == square
    assert set(extension_audit["new_excluded_by_primitive_parity_source_id"]) == parity
    assert set(extension["retained_source_id"]) == set(extension_audit["retained_source_id"]) == assessed - square - parity
    assert summary["extension_assessment_complete"] is False
    for field, expected in [("extension_completed_source_id", assessed),
                            ("extension_unprocessed_source_id", unfinished),
                            ("extension_deferred_source_id", deferred)]:
        assert set(summary[field]) == expected and len(summary[field]) == len(expected)

    manifest_rows = {row["spectrum_key"]: row for row in manifest["candidate"]}
    audit_rows = {row["spectrum_key"]: row for row in deletion_audit["candidate"]}
    old_rows = indexed(old["candidate"])
    assert len(manifest_rows) == len(manifest["candidate"]) == 1718
    assert len(audit_rows) == len(deletion_audit["candidate"]) == 1210
    old_complete = {i for i, row in old_rows.items() if row["ordinary_deletion_complete"]}
    assert len(old_complete) == 1124
    for i, row in ext_rows.items():
        checked = ext_audit_rows[i]
        for field in ("complete", "base_certificate_coverage_complete", "primitive_support_certificate_coverage_complete"):
            assert checked[field] is True
        assert row["excluded"] == checked["excluded"] == (i in square | parity)
        assert row["excluded_by_square_class"] == checked["excluded_by_square_class"] == (i in square)
        assert row["excluded_by_primitive_parity"] == checked["excluded_by_primitive_parity"] == (i in parity)
        assert row["record_file"] == checked["record_file"] == manifest_rows[keys[i]]["record_file"]
        assert row["record_sha256"] == checked["record_sha256"] == audit_rows[keys[i]]["record_sha256"]
        assert Path(row["record_file"]).stem == keys[i]

    seen = set()
    complete_ids = set()
    new_record_bodies = 0
    for row in summary["candidate"]:
        i = row["source_id"]
        key = keys[i]
        assert key not in seen
        seen.add(key)
        assert tuple(row["F_coefficient_descending"]) == coefficients[i] and row["spectrum_key"] == key
        expected_methods = {name for name, values in methods.items() if key in values}
        assert set(row["exclusion_method"]) == expected_methods and len(row["exclusion_method"]) == len(expected_methods)
        expected_status = "excluded" if key in excluded else "ordinary-feasible" if key in feasible else "pending"
        assert row["status"] == expected_status and row["remain"] == (key in remaining)
        ordinary_status = ("excluded" if key in methods["ordinary_deletion"] else "ordinary-feasible" if key in feasible
                           else "pending" if key in pending else "not-enumerated-congruence-excluded")
        assert row["ordinary_deletion_status"] == ordinary_status
        assert row["ordinary_deletion_complete"] == (key in audit_rows)
        ext_status = ("excluded" if i in square | parity else "retained" if i in assessed else
                      "unprocessed" if i in unfinished else "deferred" if i in deferred else "not-selected")
        assert row["rank_one_extension_status"] == ext_status
        assert row["rank_one_extension_parent_complete"] == (i in assessed)
        assert row["previous_summary_status"] == old_rows[i]["status"]
        meta = manifest_rows[key]
        assert meta["source_id"] == [i]
        if key in audit_rows:
            complete_ids.add(i)
            verified = audit_rows[key]
            filename = row["ordinary_record_file"]
            assert filename == meta["record_file"] and Path(filename).stem == key
            assert row["ordinary_record_sha256"] == verified["record_sha256"] == sha(disk(filename))
            assert verified["source_id"] == [i]
            if i in old_complete:
                assert old_rows[i]["ordinary_record_file"] == filename
                assert old_rows[i]["ordinary_record_sha256"] == row["ordinary_record_sha256"]
            else:
                record = data(filename)
                assert record["complete"] is True
                assert tuple(record["F_coefficient"]) == coefficients[i] and record["spectrum_key"] == key
                assert record["configuration"]["status"] == verified["status"] == meta["configuration_status"]
                assert record["deck_size"] == len(record["deck"]) == verified["deck_size"] == meta["deck_size"]
                new_record_bodies += 1
        else:
            assert "ordinary_record_file" not in row and "ordinary_record_sha256" not in row
    assert seen == set(keys.values()) and len(summary["candidate"]) == 1718
    assert old_complete <= complete_ids and len(complete_ids) == 1210 and new_record_bodies == 86
    assert set(summary["newly_completed_ordinary_source_id"]) == complete_ids - old_complete
    assert dict(Counter(row["status"] for row in summary["candidate"])) == summary["status_count"] == {
        "excluded": 1112, "ordinary-feasible": 602, "pending": 4}
    assert summary["conditional_structure_exclusions_used"] is False and manifest["endpoint_conditional_fields_used"] is False
    assert summary["matrix_existence_status"] == "unsolved"
    assert summary["deletion_complete"] is False and summary["admissible_deletion_complete"] is False

    # Test both readers against their respective embedded bytes without live paths.
    for script_prefix, saved_snapshot in [(old_prefix, old_snapshot), (prefix, snapshot)]:
        namespace = {"__name__": "frozen_reader_audit", "__file__": str(work / (script_prefix + ".py"))}
        exec(compile(disk(script_prefix + ".py"), str(work / (script_prefix + ".py")), "exec"), namespace)
        namespace["WORK"] = Path("/__unavailable_live_summary_input__")
        reader = namespace["Input"](saved_snapshot)
        for name, saved in saved_snapshot["embedded_utf8_file"].items():
            assert reader.read(name) == saved["content"].encode("utf-8")

    result = {
        "audit_complete": True, "freeze_recommended": True,
        "scope": "Independent coefficient-key union, all-row ordinary and extension status, frozen hash, 39 completed-parent evidence coverage, and separate embedded-reader verification; no mathematical certificate rerun",
        "framework_origin": "Adapted from the previous independent audit; no previous audit or summary assessment is called. Only the actual Input classes are exercised for replay.",
        "artifact_sha256": {prefix + suffix: sha(disk(prefix + suffix)) for suffix in (".py", ".json", ".md", "_input.json")},
        "previous_six_file_sha256": {old_prefix + suffix: expected for suffix, expected in old_hash.items()},
        "previous_six_files_unchanged": True,
        "audit_script_sha256": sha(Path(__file__).read_bytes()),
        "source_sha256": source_hash, "verified_input_file_count": 1245,
        "verified_source_row_count": 1718, "coefficient_key_unique_count": 1718,
        "verified_ordinary_record_hash_count": 1210,
        "preserved_previous_record_hash_count": 1124, "new_record_body_identity_count": new_record_bodies,
        "exclusion_method_count": expected_counts, "unconditional_excluded_count": 1112,
        "remaining_count": 606, "remaining_ordinary_feasible_count": 602, "remaining_pending_count": 4,
        "pairwise_exclusion_disjoint": True, "all_row_status_matches": True,
        "extension_global_assessment_complete": False, "extension_completed_parent_count": 39,
        "extension_three_completion_flags_per_parent_verified": True,
        "extension_excluded_source_id": sorted(square | parity),
        "extension_unprocessed_source_id": sorted(unfinished),
        "extension_deferred_source_id": sorted(deferred), "extension_interrupted_source_id": 593,
        "old_and_new_embedded_readers_work_without_live_paths": True,
        "conditional_graph_q46_or_C4_counted": False,
        "mathematical_solves_or_certificate_reverification": False,
        "matrix_existence_status": "unsolved", "cpu_seconds": time.process_time() - started,
    }
    (work / (prefix + "_audit.json")).write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({name: result[name] for name in
                      ("audit_complete", "freeze_recommended", "verified_input_file_count",
                       "unconditional_excluded_count", "remaining_count", "cpu_seconds")}, indent=2))


if __name__ == "__main__":
    main()
