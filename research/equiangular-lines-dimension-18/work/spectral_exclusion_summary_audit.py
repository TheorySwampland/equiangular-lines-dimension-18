"""Independent frozen-input, coefficient-key, and status audit; no math solves."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import time


def main():
    started = time.process_time()
    work = Path(__file__).resolve().parent
    prefix = "spectral_exclusion_summary"
    raw = {}

    def sha(content):
        return hashlib.sha256(content).hexdigest()

    def disk(name):
        if name not in raw:
            raw[name] = (work / name).read_bytes()
        return raw[name]

    snapshot = json.loads(disk(prefix + "_input.json"))
    summary = json.loads(disk(prefix + ".json"))
    embedded = snapshot["embedded_utf8_file"]
    assert set(embedded) == {"spectral_deletion_resume.json", "spectral_deletion_resume_audit.json"}
    assert snapshot["embedded_file_count"] == 2
    assert snapshot["frozen_ordinary_completed_count"] == 1124
    for name, saved in embedded.items():
        raw[name] = saved["content"].encode("utf-8")
        assert sha(raw[name]) == saved["sha256"] == snapshot["input_sha256"][name]
    assert set(snapshot["external_file"]) == set(snapshot["input_sha256"]) - set(embedded)
    assert len(snapshot["external_file"]) == len(set(snapshot["external_file"])) == 1141
    assert snapshot["input_sha256"] == summary["input_sha256"]
    for name, expected in snapshot["input_sha256"].items():
        assert sha(disk(name)) == expected, name
    assert len(snapshot["input_sha256"]) == summary["checked_input_file_count"] == 1143
    assert summary["input_snapshot_sha256"] == sha(disk(prefix + "_input.json"))
    assert summary["summary_script_sha256"] == sha(disk(prefix + ".py"))

    def data(name):
        return json.loads(disk(name))

    source = data("spectral_general_enum.json")
    manifest = data("spectral_deletion_resume.json")
    deletion_audit = data("spectral_deletion_resume_audit.json")
    higher = data("spectral_higher_congruence.json")
    general = data("spectral_rank_one_general.json")
    odd = data("spectral_rank_one_odd.json")
    parity = data("spectral_rank_one_odd_parity.json")
    assert source["complete"] is True and source["polynomial_count"] == 1718
    assert summary["source_sha256"] == sha(disk("spectral_general_enum.json"))
    coefficients = {i: tuple(row["coefficient"]) for i, row in enumerate(source["polynomial"], 1)}
    keys = {i: sha(json.dumps(list(value), separators=(",", ":")).encode())
            for i, value in coefficients.items()}
    assert len(coefficients) == len(set(coefficients.values())) == len(set(keys.values())) == 1718

    def key_set(ids):
        assert len(ids) == len(set(ids))
        return {keys[i] for i in ids}

    methods = {
        "ordinary_deletion": key_set(manifest["excluded_source_id"]),
        "higher_congruence": key_set(higher["excluded_source_id"]),
        "rank_one_general": key_set(general["excluded_source_id"]),
        "rank_one_odd": key_set(odd["excluded_source_id"]),
        "rank_one_odd_parity": key_set(parity["new_excluded_source_id"]),
    }
    assert {name: len(values) for name, values in methods.items()} == {
        "ordinary_deletion": 493, "higher_congruence": 504,
        "rank_one_general": 17, "rank_one_odd": 11, "rank_one_odd_parity": 3}
    assert {name: key_set(ids) for name, ids in summary["method_source_id"].items()} == methods
    excluded = set().union(*methods.values())
    remaining = set(keys.values()) - excluded
    feasible = key_set(manifest["rationally_feasible_source_id"])
    pending = key_set(manifest["admissible_pending_source_id"])
    assert len(excluded) == sum(map(len, methods.values())) == 1028
    assert len(remaining) == 690 and len(feasible - excluded) == 600 and len(pending) == 90
    assert remaining == (feasible - excluded) | pending
    assert key_set(summary["excluded_source_id"]) == excluded
    assert key_set(summary["remaining_source_id"]) == remaining
    assert key_set(summary["remaining_ordinary_feasible_source_id"]) == feasible - excluded
    assert key_set(summary["pending_source_id"]) == pending
    assert all(value == 0 for value in summary["pairwise_exclusion_overlap_count"].values())

    assert deletion_audit["complete"] is True
    assert deletion_audit["manifest_sha256"] == sha(raw["spectral_deletion_resume.json"])
    assert deletion_audit["congruence_evidence_sha256"] == sha(disk("spectral_higher_congruence.json"))
    assert key_set(deletion_audit["congruence_excluded_source_id"]) == methods["higher_congruence"]
    assert higher["filter_complete"] is True and higher["source_enumeration_complete"] is True
    for name, artifact in [("general", general), ("odd", odd)]:
        audit = data("spectral_rank_one_" + name + "_audit.json")
        assert artifact["assessment_complete"] is True and audit["audit_complete"] is True
        assert artifact["input_sha256"]["spectral_general_enum.json"] == summary["source_sha256"]
        assert artifact["input_sha256"] == audit["input_sha256"]
        assert artifact["input_record_sha256"] == audit["input_record_sha256"]
        assert artifact["excluded_source_id"] == audit["excluded_source_id"]
        for filename, expected in audit["artifact_sha256"].items():
            assert sha(disk(filename)) == expected
    parity_audit = data("spectral_rank_one_odd_parity_audit.json")
    assert parity["assessment_complete"] is True and parity_audit["audit_complete"] is True
    assert parity["source_sha256"] == parity_audit["source_sha256"] == sha(disk("spectral_rank_one_odd.json"))
    assert parity["source_audit_sha256"] == parity_audit["source_audit_sha256"] == sha(disk("spectral_rank_one_odd_audit.json"))
    assert parity_audit["producer_sha256"] == sha(disk("spectral_rank_one_odd_parity.json"))
    assert parity["new_excluded_source_id"] == parity_audit["new_excluded_source_id"] == [92, 298, 330]

    manifest_rows = {row["spectrum_key"]: row for row in manifest["candidate"]}
    audit_rows = {row["spectrum_key"]: row for row in deletion_audit["candidate"]}
    assert len(manifest_rows) == len(manifest["candidate"]) == 1718
    assert len(audit_rows) == len(deletion_audit["candidate"]) == 1124
    general_assessed = key_set(general["selected_source_id"])
    odd_assessed = key_set(odd["selected_source_id"])
    parity_assessed = key_set(odd["retained_source_id"])
    seen = set()
    for row in summary["candidate"]:
        source_id = row["source_id"]
        key = keys[source_id]
        assert key not in seen
        seen.add(key)
        assert tuple(row["F_coefficient_descending"]) == coefficients[source_id]
        assert row["spectrum_key"] == key
        expected_methods = {name for name, values in methods.items() if key in values}
        assert set(row["exclusion_method"]) == expected_methods
        assert len(row["exclusion_method"]) == len(expected_methods)
        expected_status = "excluded" if key in excluded else "ordinary-feasible" if key in feasible else "pending"
        assert row["status"] == expected_status and row["remain"] == (key in remaining)
        ordinary_status = ("excluded" if key in methods["ordinary_deletion"] else
                           "ordinary-feasible" if key in feasible else
                           "pending" if key in pending else "not-enumerated-congruence-excluded")
        assert row["ordinary_deletion_status"] == ordinary_status
        assert row["ordinary_deletion_complete"] == (key in audit_rows)
        assert row["rank_one_general_assessed"] == (key in general_assessed)
        assert row["rank_one_odd_assessed"] == (key in odd_assessed)
        assert row["rank_one_odd_parity_assessed"] == (key in parity_assessed)
        meta = manifest_rows[key]
        assert meta["source_id"] == [source_id]
        if key in audit_rows:
            verified = audit_rows[key]
            filename = row["ordinary_record_file"]
            assert filename == meta["record_file"] and Path(filename).stem == key
            assert row["ordinary_record_sha256"] == verified["record_sha256"] == sha(disk(filename))
            assert verified["source_id"] == [source_id]
        else:
            assert "ordinary_record_file" not in row and "ordinary_record_sha256" not in row
    assert seen == set(keys.values()) and len(summary["candidate"]) == 1718
    assert dict(Counter(row["status"] for row in summary["candidate"])) == summary["status_count"] == {
        "excluded": 1028, "ordinary-feasible": 600, "pending": 90}
    assert summary["conditional_structure_exclusions_used"] is False
    assert manifest["endpoint_conditional_fields_used"] is False
    assert summary["matrix_existence_status"] == "unsolved"
    assert summary["deletion_complete"] is False and summary["admissible_deletion_complete"] is False
    assert summary["linear_programs_rerun"] is False and summary["decks_reenumerated"] is False

    # Exercise only the actual input reader with live-file fallback made unusable.
    namespace = {"__name__": "summary_reader_audit", "__file__": str(work / (prefix + ".py"))}
    exec(compile(disk(prefix + ".py"), str(work / (prefix + ".py")), "exec"), namespace)
    namespace["WORK"] = Path("/__unavailable_live_summary_input__")
    reader = namespace["Input"](snapshot)
    for name in embedded:
        assert reader.read(name) == raw[name]

    result = {
        "audit_complete": True, "freeze_recommended": True,
        "scope": "Independent coefficient-key set union, all-row identity/status, frozen fingerprint, and embedded-reader audit; mathematical certificates inherited from pinned audits",
        "artifact_sha256": {prefix + suffix: sha(disk(prefix + suffix))
                            for suffix in (".py", ".json", ".md", "_input.json")},
        "audit_script_sha256": sha(Path(__file__).read_bytes()),
        "source_sha256": summary["source_sha256"], "verified_input_file_count": 1143,
        "verified_source_row_count": 1718, "coefficient_key_unique_count": 1718,
        "verified_ordinary_record_hash_count": 1124,
        "exclusion_method_count": {name: len(values) for name, values in methods.items()},
        "unconditional_excluded_count": 1028, "remaining_count": 690,
        "remaining_ordinary_feasible_count": 600, "remaining_pending_count": 90,
        "pairwise_exclusion_disjoint": True, "all_row_status_matches": True,
        "embedded_original_byte_hashes_match": True,
        "actual_reader_works_with_live_fallback_unavailable": True,
        "frozen_external_files_required_for_replay": True,
        "conditional_graph_q46_or_C4_counted": False,
        "mathematical_solves_or_certificate_reverification": False,
        "summary_assess_function_called": False, "matrix_existence_status": "unsolved",
        "cpu_seconds": time.process_time() - started,
    }
    (work / (prefix + "_audit.json")).write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
