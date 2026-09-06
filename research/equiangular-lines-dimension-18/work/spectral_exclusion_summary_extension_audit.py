"""Independently reconstruct the B19 union from frozen upstream audits.

This verifier does not import the summary producer or rerun mathematical
certificates. It checks identities, complete upstream coverage, and set algebra.
"""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import resource


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_extension"
BASE = "spectral_exclusion_summary_resultant"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(values):
    result = set(values)
    assert len(result) == len(values), "Duplicate identity"
    return result


def rows(values):
    assert len(unique([row["source_id"] for row in values])) == len(values)
    return {row["source_id"]: row for row in values}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=WORK / (PREFIX + "_audit.json"))
    args = parser.parse_args()
    assert not args.output.exists(), "Use a fresh output path for replay"
    snapshot = json.loads((WORK / (PREFIX + "_input.json")).read_bytes())
    embedded = snapshot["embedded_utf8_file"]
    checked = {}

    def raw(name):
        if name in embedded:
            data = embedded[name]["content"].encode()
            assert digest(data) == embedded[name]["sha256"]
        else:
            data = (WORK / name).read_bytes()
        checked[name] = digest(data)
        return data

    def read(name):
        return json.loads(raw(name))

    def check_map(mapping):
        for name, expected in mapping.items():
            assert digest(raw(name)) == expected, name

    check_map(snapshot["input_sha256"])
    assert set(snapshot["external_file"]) == set(snapshot["input_sha256"]) - set(embedded)
    check_map(snapshot["final_evidence_sha256"])
    result = read(PREFIX + ".json")
    base = read(BASE + ".json")
    prior_audit = read(BASE + "_audit.json")
    assert prior_audit["audit_complete"] and prior_audit["freeze_recommended"]
    previous = dict(prior_audit["previous_twenty_four_file_sha256"])
    previous.update(prior_audit["artifact_sha256"])
    previous[BASE + "_audit.json"] = digest(raw(BASE + "_audit.json"))
    previous[BASE + "_audit.py"] = prior_audit["audit_script_sha256"]
    assert len(previous) == 30
    check_map(previous)
    assert result["input_sha256"] == snapshot["input_sha256"]
    assert result["fixed_new_evidence_file_sha256"] == snapshot["final_evidence_sha256"]
    assert result["input_snapshot_sha256"] == digest(raw(PREFIX + "_input.json"))
    assert result["summary_script_sha256"] == digest(raw(PREFIX + ".py"))
    assert result["baseline_summary_sha256"] == digest(raw(BASE + ".json"))
    assert result["baseline_audit_sha256"] == digest(raw(BASE + "_audit.json"))

    source = read("spectral_general_enum.json")
    assert source["complete"] and source["polynomial_count"] == 1718
    coefficients = {i: item["coefficient"] for i, item in enumerate(source["polynomial"], 1)}
    keys = {i: digest(json.dumps(v, separators=(",", ":")).encode()) for i, v in coefficients.items()}
    assert len(unique(list(keys.values()))) == 1718
    baseline_rows, actual_rows = rows(base["candidate"]), rows(result["candidate"])
    assert set(baseline_rows) == set(actual_rows) == set(coefficients)
    old_remaining = unique(base["remaining_source_id"])
    old_excluded = unique(base["excluded_source_id"])
    assert old_remaining.isdisjoint(old_excluded)
    assert old_remaining | old_excluded == set(coefficients)
    for i, row in baseline_rows.items():
        assert row["spectrum_key"] == keys[i]
        assert row["F_coefficient_descending"] == coefficients[i]
        assert row["remain"] == (i in old_remaining)

    profile = read("spectral_resultant_squareclass_profile.json")
    profile_rows = rows(profile["candidate"])
    pure = {i for i in old_remaining if profile_rows[i]["high_degree_only"]}
    mixed = {i for i in old_remaining if profile_rows[i]["has_simple_factor_of_degree_at_least_three"]
             and (profile_rows[i]["has_simple_integer_root"] or profile_rows[i]["has_simple_quadratic_factor"])}
    assert pure.isdisjoint(mixed)
    field = read("spectral_number_field_squareclass_screen.json")
    field_audit = read("spectral_number_field_squareclass_screen_audit.json")
    support = read("spectral_number_field_support.json")
    support_audit = read("spectral_number_field_support_audit.json")
    extension = read("spectral_resultant_squareclass_extension.json")
    extension_audit = read("spectral_resultant_squareclass_extension_audit.json")
    check_map(field_audit["verified_input_sha256"])
    check_map(support_audit["verified_input_sha256"])
    for mapping in ["artifact_sha256", "input_sha256", "independent_arithmetic_and_profile_sha256",
                    "verified_consumed_inherited_input_sha256", "checkpoint_sha256", "ordinary_record_sha256"]:
        check_map(extension_audit[mapping])
    families = [
        ("number_field_squareclass", "number_field", field, field_audit, pure),
        ("number_field_support", "number_field_support", support, support_audit,
         pure - unique(field_audit["excluded_source_id"])),
        ("resultant_squareclass_extension", "resultant_extension", extension, extension_audit, mixed),
    ]
    evidence, coverage = {}, {}
    for method, stem, production, audit, domain in families:
        assert production["assessment_complete"] and audit["audit_complete"]
        assert production["pending_source_id"] == []
        assert unique(production["selected_source_id"]) == unique(production["completed_source_id"]) == domain
        if "selected_source_id" in audit:
            assert unique(audit["selected_source_id"]) == domain
        else:
            assert audit["completed_parent_count"] == len(domain)
        p_rows, a_rows = rows(production["candidate"]), rows(audit["candidate"])
        assert set(p_rows) == set(a_rows) == domain
        rejected = set()
        for i in domain:
            p, a = p_rows[i], a_rows[i]
            assert a.get("audit_complete", a.get("complete", a.get("audit") == "pass")) is True
            assert p["excluded"] == a["excluded"]
            if a["excluded"]:
                rejected.add(i)
            for name in ["ordinary_record_file", "ordinary_record_sha256"]:
                assert p[name] == baseline_rows[i][name]
                if name in a:
                    assert a[name] == p[name]
            assert digest(raw(p["ordinary_record_file"])) == p["ordinary_record_sha256"]
        assert rejected == unique(production["excluded_source_id"]) == unique(audit["excluded_source_id"])
        assert domain - rejected == unique(production["retained_source_id"]) == unique(audit["retained_source_id"])
        for suffix in ["selected_source_id", "completed_source_id"]:
            assert unique(result[stem + "_" + suffix]) == domain
        assert result[stem + "_pending_source_id"] == []
        assert unique(result[stem + "_retained_source_id"]) == domain - rejected
        evidence[method] = rejected
        coverage[stem] = (domain, rejected)

    f_rows, fa_rows = rows(field["candidate"]), rows(field_audit["candidate"])
    for i, p in f_rows.items():
        a = fa_rows[i]
        assert p["complete"] and a["simple_factor_target_residue_nonzero"]
        assert p["old_feasible_joint_class_index"] == a["old_feasible_joint_class_index"]
        assert len(p["branch"]) == len(a["branch"])
        for pb, ab in zip(p["branch"], a["branch"]):
            assert ab["complete_class_coverage_verified"]
            assert pb["old_joint_class_index"] == ab["old_joint_class_index"]
            assert len(pb["subbranch"]) == len(ab["subbranch"])
            for ps, ass in zip(pb["subbranch"], ab["subbranch"]):
                assert ps["number_field_class_index"] == ass["number_field_class_index"]
                assert ps["allowed_deletion_index"] == ass["allowed_deletion_index"]
                assert ps["configuration"]["status"] == ass["status"]
        statuses = [s["status"] for b in a["branch"] for s in b["subbranch"]]
        assert a["excluded"] == all(s == "infeasible" for s in statuses)

    for i, a in rows(support_audit["candidate"]).items():
        expected = {(b["old_joint_class_index"], s["number_field_class_index"]): s["allowed_deletion_index"]
                    for b in fa_rows[i]["branch"] for s in b["subbranch"] if s["status"] == "rationally feasible"}
        actual = {(b["old_joint_class_index"], b["number_field_class_index"]): b["allowed_deletion_index"]
                  for b in a["branch"]}
        assert len(actual) == len(a["branch"]) and expected == actual
        assert all(b["audit"] == "pass" for b in a["branch"])
        assert a["excluded"] == all(b["excluded"] for b in a["branch"])

    assert extension_audit["audited_assessment_complete"]
    totals = Counter()
    for i, a in rows(extension_audit["candidate"]).items():
        for flag in ["inherited_branch_coverage_complete", "factor_certificate_coverage_complete", "joint_certificate_coverage_complete"]:
            assert a[flag]
        assert digest(raw(a["record_file"])) == a["record_sha256"]
        record = read(a["record_file"])
        assert record["complete"] and record["source_id"] == i
        p = record["candidate"]
        assert p["complete"] and p["source_id"] == i
        assert len(p["joint_class"]) == a["joint_class_count"] == len(a["verified_joint_class"])
        for j, (branch, verified) in enumerate(zip(p["joint_class"], a["verified_joint_class"])):
            assert verified["joint_class_index"] == j
            assert branch["configuration"]["status"] == verified["status"]
            assert branch["inherited_branch_index"] == verified["inherited_branch_index"]
        assert a["excluded"] == all(b["status"] == "infeasible" for b in a["verified_joint_class"])
        for key in ["inherited_branch_count", "support_rejected_old_projection_branch_count", "simple_high_degree_factor_count",
                    "joint_class_count", "verified_farkas_count", "rationally_feasible_joint_class_count",
                    "omitted_cartesian_zero_target_class_count", "omitted_zero_target_prefix_count"]:
            totals[key] += a[key]
    for key, value in totals.items():
        assert value == extension_audit[key]
    detail_fields = {
        "number_field_old_branch_count": (field_audit, "old_feasible_branch_count"),
        "number_field_subbranch_count": (field_audit, "subbranch_count"),
        "number_field_verified_farkas_count": (field_audit, "farkas_certificate_count"),
        "number_field_verified_rational_witness_count": (field_audit, "rational_witness_count"),
        "number_field_support_branch_count": (support_audit, "completed_branch_count"),
        "number_field_support_retained_branch_count": (support_audit, "retained_branch_count"),
        "resultant_extension_simple_high_degree_factor_count": (extension_audit, "simple_high_degree_factor_count"),
        "resultant_extension_selected_old_projection_branch_count": (extension_audit, "selected_old_projection_branch_count"),
        "resultant_extension_inherited_branch_count": (extension_audit, "inherited_branch_count"),
        "resultant_extension_support_rejected_old_projection_branch_count": (extension_audit, "support_rejected_old_projection_branch_count"),
        "resultant_extension_joint_class_count": (extension_audit, "joint_class_count"),
        "resultant_extension_verified_farkas_count": (extension_audit, "verified_farkas_count"),
        "resultant_extension_verified_rational_witness_count": (extension_audit, "rationally_feasible_joint_class_count"),
        "resultant_extension_omitted_cartesian_zero_target_class_count": (extension_audit, "omitted_cartesian_zero_target_class_count"),
        "resultant_extension_omitted_zero_target_prefix_count": (extension_audit, "omitted_zero_target_prefix_count"),
    }
    for name, (audit, field_name) in detail_fields.items():
        assert result[name] == audit[field_name]

    new_union = set().union(*evidence.values())
    assert new_union <= old_remaining
    assert sum(map(len, evidence.values())) == len(new_union)
    rejected, retained = old_excluded | new_union, old_remaining - new_union
    expected_methods = {name: unique(ids) for name, ids in base["method_source_id"].items()}
    expected_methods.update(evidence)
    assert {name: unique(ids) for name, ids in result["method_source_id"].items()} == expected_methods
    assert result["exclusion_method_count"] == {name: len(ids) for name, ids in expected_methods.items()}
    assert {name: unique(ids) for name, ids in result["raw_new_evidence_source_id"].items()} == evidence
    assert {name: unique(ids) for name, ids in result["new_method_source_id"].items()} == evidence
    assert all(not values for values in result["new_evidence_overlap_source_id"].values())
    assert unique(result["new_excluded_source_id"]) == new_union
    assert unique(result["excluded_source_id"]) == rejected
    assert unique(result["remaining_source_id"]) == retained
    for i, actual in actual_rows.items():
        old = baseline_rows[i]
        assert actual["F_coefficient_descending"] == coefficients[i]
        assert actual["spectrum_key"] == keys[i]
        assert actual["remain"] == (i in retained)
        assert actual["status"] == ("excluded" if i in rejected else "ordinary-feasible")
        assert set(actual["exclusion_method"]) == {name for name, ids in expected_methods.items() if i in ids}
        assert set(actual["new_parent_exclusion_evidence"]) == {name for name, ids in evidence.items() if i in ids}
        assert actual["simple_integer_classification"] == old["simple_integer_classification"]
        assert actual["ordinary_deletion_status"] == old["ordinary_deletion_status"]
        for stem, (domain, excluded) in coverage.items():
            status = "excluded" if i in excluded else "retained" if i in domain else "outside-selected-scope"
            assert actual[stem + "_status"] == status
            assert actual[stem + "_parent_complete"] == (i in domain)
            assert actual[stem + "_parent_independently_audited"] == (i in domain)
    simple = {i for i in retained if baseline_rows[i]["simple_integer_classification"] == "has-simple-integer-root"}
    no_simple = retained - simple
    assert (len(rejected), len(retained), len(new_union), len(simple), len(no_simple)) == (1605, 113, 202, 74, 39)
    for key, value in {"unconditional_excluded_count": len(rejected), "remaining_count": len(retained),
                       "new_excluded_count": len(new_union), "remaining_simple_integer_count": len(simple),
                       "remaining_no_simple_integer_count": len(no_simple), "remaining_high_degree_only_count": len(retained & pure),
                       "remaining_no_simple_integer_with_simple_quadratic_count": len(no_simple - pure),
                       "new_evidence_raw_exclusion_count": len(new_union), "new_evidence_duplicate_count": 0}.items():
        assert result[key] == value
    assert result["ordinary_pending_count"] == 0
    for name in ["ordinary_completed_count", "ordinary_excluded_count", "ordinary_rationally_feasible_count",
                 "simple_integer_classification_domain_count", "simple_integer_spectrum_count", "no_simple_integer_spectrum_count"]:
        assert result[name] == base[name]
    assert result["admissible_deletion_complete"] is True and result["deletion_complete"] is False
    assert result["matrix_existence_status"] == "unsolved"
    assert result["summary_complete"] and result["source_enumeration_complete"]
    assert result["previous_thirty_summary_files_unchanged"]
    assert result["new_parent_proof_sets_pairwise_disjoint"]
    assert result["conditional_geometric_cases_counted_as_new_spectra"] is False
    assert result["lp_or_old_mathematical_verification_rerun"] is False
    assert result["inherited_simple_integer_classification_recomputed"] is False
    assert result["remaining_ordinary_feasible_count"] == len(retained)
    assert result["status_count"] == dict(Counter(row["status"] for row in actual_rows.values()))
    assert result["new_method_priority_order"] == list(evidence) == snapshot["new_method_priority_order"]
    assert result["checked_input_file_count"] == len(snapshot["input_sha256"]) == 2031
    artifact = {PREFIX + suffix: digest(raw(PREFIX + suffix)) for suffix in [".py", ".json", ".md", "_input.json"]}
    usage = resource.getrusage(resource.RUSAGE_SELF)
    audit = {"audit_complete": True, "freeze_recommended": True,
             "scope": "B19 identities, upstream audit coverage and exact parent-set union; no mathematical rerun",
             "imports_producer_or_old_verifiers": False, "linear_programs_run": False,
             "old_mathematical_certificates_reverified": False,
             "source_sha256": digest(raw("spectral_general_enum.json")), "source_count": 1718,
             "artifact_sha256": artifact, "previous_thirty_file_sha256": previous,
             "input_sha256": snapshot["input_sha256"], "checked_input_file_count": 2031,
             "new_evidence_source_id": {name: sorted(ids) for name, ids in evidence.items()},
             "unconditional_excluded_count": len(rejected), "remaining_count": len(retained),
             "remaining_simple_integer_count": len(simple), "remaining_no_simple_integer_count": len(no_simple),
             "new_excluded_count": len(new_union), "ordinary_pending_count": 0,
             "extension_coverage_count": dict(totals),
             "candidate": [{"source_id": i, "spectrum_key": keys[i], "audit": "pass", "remain": i in retained}
                           for i in sorted(coefficients)],
             "audit_script_sha256": digest(Path(__file__).read_bytes()),
             "elapsed_process_cpu_seconds_before_output": usage.ru_utime + usage.ru_stime}
    args.output.write_text(json.dumps(audit, indent=2) + "\n")
    print(json.dumps({"audit_complete": True, "new_excluded_count": len(new_union),
                      "remaining_count": len(retained), "elapsed_process_cpu_seconds_before_output":
                      audit["elapsed_process_cpu_seconds_before_output"]}))


if __name__ == "__main__":
    main()
