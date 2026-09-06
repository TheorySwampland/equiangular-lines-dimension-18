"""Third frozen exclusion union; no LP, enumeration, or certificate solving.

The immutable previous summary supplies only I/O/identity helpers and its
audited 40 rank-one exclusions.  Its assess/main functions are never called.
Initial freeze requires final producer and auditor SHA-256 values.  Default
replay reads this third bundle's embedded final ordinary manifest and audit.
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import time

from spectral_exclusion_summary_next import Input, indexed, key, sha, unique


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_tail"
SOURCE = "spectral_general_enum.json"
MANIFEST = "spectral_deletion_resume.json"
DELETION_AUDIT = "spectral_deletion_resume_audit.json"
HIGHER = "spectral_higher_congruence.json"
PREVIOUS = "spectral_exclusion_summary_next.json"
PREVIOUS_AUDIT = "spectral_exclusion_summary_next_audit.json"
PREVIOUS_INPUT = "spectral_exclusion_summary_next_input.json"
TAIL = "spectral_rank_one_tail.json"
TAIL_AUDIT = "spectral_rank_one_tail_audit.json"
LAST = "spectral_rank_one_last.json"
LAST_AUDIT = "spectral_rank_one_last_audit.json"
LAST_FREEZE = "spectral_rank_one_last_freeze.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
PREVIOUS_SHA = "389daf302699c52319fabb2283087d8ab90530b81c034768670e5c86a3efc18d"
PREVIOUS_AUDIT_SHA = "514050ee08cdd892a19e2af0ab55b81c1140cd8a33d6276ac284698e8e2f70b4"
ORDINARY_MANIFEST_SHA = "77ad87bd6809693f91f754a3a455770f83249b7af32d629fcb116ba0edb26c08"
ORDINARY_AUDIT_SHA = "19ca5c36ca395a6cbac05497c84d02b6ddd23a6cc5c32917d831bf60ef654797"
LAST_SHA = "6f1cbb670d945dbc2d1cc88d89b7a4c16d1c6db457f16b7fc69baa83b785aeef"
LAST_AUDIT_SHA = "4eb5f79d26e315c3917ef0f4ec8f1be7a2321048d0526b59e46c80085021751f"
LAST_FREEZE_SHA = "e49db84a61cfba98e10fe7ed971fb3a9298c950da2d3e6f02e141b940066aafa"
TOP_INPUT = [SOURCE, MANIFEST, DELETION_AUDIT, HIGHER, PREVIOUS,
             PREVIOUS_AUDIT, PREVIOUS_INPUT, TAIL, TAIL_AUDIT, LAST, LAST_AUDIT, LAST_FREEZE]
METHOD = ["ordinary_deletion", "higher_congruence", "rank_one_general",
          "rank_one_odd", "rank_one_odd_parity", "rank_one_extension", "rank_one_tail", "rank_one_last"]


def dyadic_numerator(coefficient, numerator):
    """Return 2^degree times the polynomial at numerator/2, using integers."""
    value, denominator_power = coefficient[0], 1
    for c in coefficient[1:]:
        denominator_power *= 2
        value = value * numerator + c * denominator_power
    return value


def classify_six_deferred(coefficient, keys, source_id):
    """Fill only the six missing classification proofs; no LP/root solver.

    chi(x)=(x+5)^41 2^17 [t F(t)] at t=(x-11)/2.
    Every 59-order Seidel eigenvalue lies in [-58,58] by row-sum Gershgorin.
    The fixed eigenvalue -5 is never simple.  At x=11 the derivative of tF
    is F(0); elsewhere a simple zero is precisely F=0 and F' != 0.
    """
    answer = []
    for i in sorted(source_id):
        c = coefficient[i]
        derivative = [(len(c) - 1 - j) * value for j, value in enumerate(c[:-1])]
        simple = []
        small_roots = []
        for eigenvalue in range(-58, 59):
            numerator = eigenvalue - 11
            value = dyadic_numerator(c, numerator)
            if eigenvalue != 11 and value != 0:
                continue
            derivative_value = c[-1] if eigenvalue == 11 else dyadic_numerator(derivative, numerator)
            is_simple = eigenvalue != -5 and derivative_value != 0
            small_roots.append({"eigenvalue": eigenvalue,
                                "derivative_test_numerator": derivative_value,
                                "simple_in_full_characteristic": is_simple})
            if is_simple:
                simple.append(eigenvalue)
        assert simple == [], i
        answer.append({"source_id": i, "spectrum_key": keys[i],
                       "checked_integer_interval": [-58, 58], "checked_integer_count": 117,
                       "simple_integer_eigenvalue": simple,
                       "small_factor_integer_root": small_roots,
                       "fixed_minus_five_multiplicity_at_least": 41})
    return answer


def assess(inputs, final_tail_hash):
    for name, digest in {SOURCE: SOURCE_SHA, PREVIOUS: PREVIOUS_SHA,
                         PREVIOUS_AUDIT: PREVIOUS_AUDIT_SHA,
                         MANIFEST: ORDINARY_MANIFEST_SHA,
                         DELETION_AUDIT: ORDINARY_AUDIT_SHA, LAST: LAST_SHA,
                         LAST_AUDIT: LAST_AUDIT_SHA, LAST_FREEZE: LAST_FREEZE_SHA,
                         **final_tail_hash}.items():
        inputs.check(name, digest)
    data = {n: inputs.json(n) for n in TOP_INPUT}
    source, manifest, audit, higher, previous, previous_audit, previous_input, tail, tail_audit = [data[n] for n in TOP_INPUT[:9]]
    last, last_audit, last_freeze = [data[n] for n in TOP_INPUT[9:]]
    assert source["complete"] is True
    coefficient = {i: r["coefficient"] for i, r in enumerate(source["polynomial"], 1)}
    all_id = set(coefficient)
    assert len(all_id) == source["polynomial_count"] == 1718
    keys = {i: key(c) for i, c in coefficient.items()}
    unique(list(keys.values()))

    # Check all twelve preceding summary artifacts and their old frozen input
    # bytes without substituting today's production files for old snapshots.
    assert previous_audit["audit_complete"] is True and previous_audit["freeze_recommended"] is True
    inputs.check_map(previous_audit["artifact_sha256"])
    inputs.check_map(previous_audit["previous_six_file_sha256"])
    inputs.check("spectral_exclusion_summary_next_audit.py", previous_audit["audit_script_sha256"])
    assert previous["summary_complete"] is True
    assert previous["source_enumeration_complete"] is True
    assert previous["source_sha256"] == previous_audit["source_sha256"] == SOURCE_SHA
    assert previous_input["input_sha256"] == previous["input_sha256"]
    for name, entry in previous_input["embedded_utf8_file"].items():
        assert sha(entry["content"].encode()) == entry["sha256"] == previous_input["input_sha256"][name]
    for name in previous_input["external_file"]:
        inputs.check(name, previous_input["input_sha256"][name])
    previous_rows = indexed(previous["candidate"], keys)
    assert set(previous_rows) == all_id
    for i, r in previous_rows.items():
        assert r["F_coefficient_descending"] == coefficient[i]
    inherited = {m: unique(previous["method_source_id"][m]) for m in METHOD[2:6]}
    assert [len(inherited[m]) for m in METHOD[2:6]] == [17, 11, 3, 9]
    inherited_rank = set.union(*inherited.values())
    assert len(inherited_rank) == 40

    assert audit["complete"] is True
    inputs.check(MANIFEST, audit["manifest_sha256"])
    for r in [manifest, audit]:
        assert r["source_sha256"] == SOURCE_SHA
        assert r["source_snapshot_complete"] is True
        assert r["source_full_spectrum_coverage"] is True
        assert r["admissible_full_spectrum_coverage"] is True
        assert r["admissible_deletion_complete"] is True
        assert r["deletion_complete"] is False
        assert r["congruence_evidence_file"] == HIGHER
        inputs.check(HIGHER, r["congruence_evidence_sha256"])
    assert manifest["endpoint_conditional_fields_used"] is False
    assert manifest["input_candidate_count"] == manifest["input_unique_spectrum_count"] == 1718
    assert manifest["duplicate_input_count"] == 0
    assert higher["source_file"] == SOURCE and higher["source_sha256"] == SOURCE_SHA
    assert higher["source_enumeration_complete"] is True and higher["filter_complete"] is True
    congruence = unique(higher["excluded_source_id"])
    assert len(congruence) == 504
    assert congruence == unique(previous["method_source_id"]["higher_congruence"])
    assert congruence == unique([r["source_id"] for r in higher["excluded"]])
    for r in higher["excluded"]:
        assert r["spectrum_key"] == keys[r["source_id"]]
    ordinary_excluded = unique(manifest["excluded_source_id"])
    ordinary_feasible = unique(manifest["rationally_feasible_source_id"])
    ordinary_complete = ordinary_excluded | ordinary_feasible
    assert len(ordinary_excluded) == audit["excluded_count"] == 572
    assert len(ordinary_feasible) == audit["rationally_feasible_count"] == 642
    assert not ordinary_excluded & ordinary_feasible
    assert ordinary_complete | congruence == all_id and not ordinary_complete & congruence
    assert len(ordinary_complete) == manifest["completed_unique_count"] == manifest["admissible_completed_unique_count"] == audit["complete_record_count"] == audit["admissible_completed_count"] == 1214
    assert unique(manifest["unprocessed_source_id"]) == congruence
    assert unique(manifest["admissible_source_id"]) == ordinary_complete
    assert manifest["all_input_spectra_processed"] is False
    for r in [manifest, audit]:
        assert unique(r["congruence_excluded_source_id"]) == congruence
        assert r["admissible_pending_source_id"] == []
        assert r["remaining_to_enumerate"] == 0
    assert manifest["admissible_pending_unique_count"] == audit["admissible_pending_count"] == 0
    assert audit["combined_unconditional_excluded_count"] == 1076
    manifest_rows = indexed(manifest["candidate"], keys, True)
    audit_rows = indexed(audit["candidate"], keys, True)
    assert set(manifest_rows) == all_id and set(audit_rows) == ordinary_complete
    for i, r in manifest_rows.items():
        assert r["congruence_admissible"] == (i not in congruence)
        assert r["pending_enumeration"] is False
        assert r["complete"] == (i in ordinary_complete)
        if i not in ordinary_complete:
            continue
        checked = audit_rows[i]
        name = r["record_file"]
        assert Path(name).stem == keys[i]
        inputs.check(name, checked["record_sha256"])
        record = inputs.json(name)
        assert record["complete"] is True
        assert record["spectrum_key"] == keys[i] and record["F_coefficient"] == coefficient[i]
        status = "infeasible" if i in ordinary_excluded else "rationally feasible"
        assert r["configuration_status"] == checked["status"] == record["configuration"]["status"] == status
        assert r["deck_size"] == checked["deck_size"] == record["deck_size"] == len(record["deck"])
    previous_complete = {i for i, r in previous_rows.items() if r["ordinary_deletion_complete"]}
    assert len(previous_complete) == 1210 and previous_complete <= ordinary_complete
    for i in previous_complete:
        assert previous_rows[i]["ordinary_record_file"] == manifest_rows[i]["record_file"]
        assert previous_rows[i]["ordinary_record_sha256"] == audit_rows[i]["record_sha256"]
    assert ordinary_complete - previous_complete == {1651, 1653, 1700, 1706}

    # Tail metadata binds a rank-one checkpoint, not an ordinary deletion file.
    # Verify that outer byte hash before following its inner ordinary identity.
    assert tail_audit["audit_complete"] is True
    inputs.check_map(tail["input_sha256"])
    inputs.check_map(tail_audit["artifact_sha256"])
    inputs.check_map(tail_audit["checkpoint_sha256"])
    inputs.check_map(tail_audit["ordinary_record_sha256"])
    assert tail_audit["artifact_sha256"][TAIL] == sha(inputs.read(TAIL))
    assert tail["input_sha256"] == tail_audit["input_sha256"]
    assert tail["input_sha256"][SOURCE] == SOURCE_SHA
    selected = unique(tail["selected_source_id"])
    completed = unique(tail["completed_source_id"])
    pending = unique(tail["pending_source_id"])
    assert selected == completed | pending and not completed & pending
    assert len(selected) == tail["selected_count"] == 75
    assert tail["completed_count"] == len(completed)
    assert tail_audit["selected_count"] == len(selected)
    assert tail_audit["completed_count"] == len(completed)
    assert tail["last_fragment_complete"] is True
    assert unique(tail["unprocessed_source_id"]) == pending
    assert tail["assessment_complete"] == (not pending)
    assert tail_audit["audited_assessment_complete"] == tail["assessment_complete"]
    assert unique(tail_audit["selected_source_id"]) == selected
    assert unique(tail_audit["completed_source_id"]) == completed
    assert unique(tail_audit["unprocessed_source_id"]) == pending
    assert tail["interrupted_source_id"] is None or tail["interrupted_source_id"] in pending
    old_pending = unique(previous["extension_unprocessed_source_id"])
    old_deferred = unique(previous["extension_deferred_source_id"])
    assert len(old_pending) == 16 and len(old_deferred) == 59
    assert unique(tail["initial_sixteen_pending_source_id"]) == old_pending
    assert unique(tail["previous_fifty_nine_deferred_source_id"]) == old_deferred
    assert selected == old_pending | old_deferred
    assert unique(tail["baseline_completed_source_id"]) == unique(previous["extension_completed_source_id"])
    assert unique(tail["baseline_excluded_source_id"]) == inherited["rank_one_extension"]
    assert not selected & unique(previous["extension_completed_source_id"])
    tail_rows = indexed(tail["candidate"], keys)
    checked_tail = indexed(tail_audit["candidate"], keys)
    assert set(tail_rows) == set(checked_tail) == completed
    assert tail_audit["checkpoint_sha256"] == {r["record_file"]: r["record_sha256"] for r in tail_rows.values()}
    assert tail_audit["ordinary_record_sha256"] == {r["ordinary_record_file"]: r["ordinary_record_sha256"] for r in tail_rows.values()}
    tail_excluded = unique(tail["excluded_source_id"])
    assert tail_excluded == unique(tail["new_excluded_source_id"])
    assert tail_excluded == unique(tail_audit["excluded_source_id"])
    assert tail_excluded <= completed <= ordinary_feasible
    assert unique(tail["retained_source_id"]) == completed - tail_excluded
    assert unique(tail_audit["retained_source_id"]) == completed - tail_excluded
    square = unique(tail["excluded_by_square_class_source_id"])
    parity = unique(tail["new_excluded_by_primitive_parity_source_id"])
    assert square | parity == tail_excluded and not square & parity
    assert unique(tail_audit["excluded_by_square_class_source_id"]) == square
    assert unique(tail_audit["new_excluded_by_primitive_parity_source_id"]) == parity
    for i, metadata in tail_rows.items():
        checked = checked_tail[i]
        assert metadata["complete"] is True and checked["complete"] is True
        assert checked["base_certificate_coverage_complete"] is True
        assert checked["primitive_support_certificate_coverage_complete"] is True
        name = metadata["record_file"]
        inputs.check(name, metadata["record_sha256"])
        checkpoint = inputs.json(name)
        assert checkpoint["format"] == 1 and checkpoint["complete"] is True
        assert checkpoint["source_id"] == i
        assert checkpoint["input_sha256"] == tail["input_sha256"]
        inner = checkpoint["candidate"]
        assert inner["source_id"] == i
        assert metadata["ordinary_record_file"] == inner["record_file"] == manifest_rows[i]["record_file"]
        assert metadata["ordinary_record_sha256"] == inner["record_sha256"] == audit_rows[i]["record_sha256"]
        assert checked["ordinary_record_file"] == inner["record_file"]
        assert checked["ordinary_record_sha256"] == inner["record_sha256"]
        assert Path(inner["record_file"]).stem == keys[i]
        assert metadata["deletion_deck_size"] == inner["deletion_deck_size"] == manifest_rows[i]["deck_size"]
        for field, expected in [("excluded", i in tail_excluded),
                                ("excluded_by_square_class", i in square),
                                ("excluded_by_primitive_parity", i in parity)]:
            assert metadata[field] == inner[field] == checked[field] == expected
        # The final independent tail audit must bind this exact checkpoint.
        assert checked["record_file"] == name
        assert checked["record_sha256"] == metadata["record_sha256"]

    assert last_freeze["scope_complete"] is True
    inputs.check_map(last_freeze["artifact_sha256"])
    inputs.check_map(last_audit["artifact_sha256"])
    assert last["input_sha256"] == last_audit["input_sha256"]
    assert last["input_record_sha256"] == last_audit["input_record_sha256"]
    inputs.check_map(last["input_sha256"])
    inputs.check_map(last["input_record_sha256"])
    assert last["input_sha256"][SOURCE] == SOURCE_SHA
    assert last["input_sha256"]["spectral_rank_one_last_manifest.json"] == ORDINARY_MANIFEST_SHA
    assert last["input_sha256"]["spectral_rank_one_last_source_audit.json"] == ORDINARY_AUDIT_SHA
    for r in [last, last_audit]:
        assert r["scope_complete"] is True and r["assessment_complete"] is True
        assert r["all_completed_parent_branches_independently_verified"] is True
        assert r["completed_count"] == r["selected_count"] == 5
        assert r["unprocessed_source_id"] == [] and r["interrupted_source_id"] is None
    assert last_audit["audit_complete"] is True and last_audit["audited_assessment_complete"] is True
    last_selected = unique(last["selected_source_id"])
    assert last_selected == unique(last["completed_source_id"])
    assert last_selected == unique(last_audit["selected_source_id"]) == unique(last_audit["completed_source_id"])
    last_excluded = unique(last["excluded_source_id"])
    assert last_excluded == unique(last_audit["excluded_source_id"]) == unique(last_freeze["new_excluded_source_id"]) == {1408}
    assert last_excluded == unique(last["new_excluded_source_id"])
    assert unique(last["retained_source_id"]) == unique(last_audit["retained_source_id"]) == last_selected - last_excluded
    assert last_selected <= ordinary_feasible
    last_rows = indexed(last["candidate"], keys)
    checked_last = indexed(last_audit["candidate"], keys)
    assert set(last_rows) == set(checked_last) == last_selected
    for i, r in last_rows.items():
        checked = checked_last[i]
        assert checked["complete"] is True
        assert r["excluded"] == checked["excluded"] == (i in last_excluded)
        assert r["record_file"] == checked["record_file"] == manifest_rows[i]["record_file"]
        assert r["record_sha256"] == checked["record_sha256"] == audit_rows[i]["record_sha256"]
        assert Path(r["record_file"]).stem == keys[i]
        assert r["deletion_deck_size"] == checked["deletion_deck_size"] == manifest_rows[i]["deck_size"]
        assert r["simple_integer_eigenvalue"] == checked["simple_integer_eigenvalue"]
        assert r["simple_integer_eigenvalue"]

    # Reuse exhaustive audited classifications for the old 399 and new 232
    # domains.  Only the final six 'deferred' no-simple claims need new exact
    # classification arithmetic; the last-five branch audit did not prove it.
    general = inputs.json("spectral_rank_one_general.json")
    general_audit = inputs.json("spectral_rank_one_general_audit.json")
    odd = inputs.json("spectral_rank_one_odd.json")
    odd_audit = inputs.json("spectral_rank_one_odd_audit.json")
    profile = inputs.json("spectral_rank_one_extension_profile.json")
    extension_audit = inputs.json("spectral_rank_one_extension_audit.json")
    old_399 = unique(inputs.json("spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594.json")["rationally_feasible_source_id"])
    old_631 = unique(inputs.json("spectral_rank_one_extension_manifest.json")["rationally_feasible_source_id"])
    assert len(old_399) == 399 and len(old_631) == 631 and old_399 <= old_631 <= ordinary_feasible
    assert general_audit["audit_complete"] is True and odd_audit["audit_complete"] is True
    assert extension_audit["audit_complete"] is True and profile["classification_complete"] is True
    general_selected = unique(general["selected_source_id"])
    odd_selected = unique(odd["selected_source_id"])
    assert general_selected == unique(general_audit["selected_source_id"]) and len(general_selected) == 33
    assert odd_selected == unique(odd_audit["selected_source_id"]) and len(odd_selected) == 137
    assert general_selected | odd_selected <= old_399 and not general_selected & odd_selected
    new_232 = unique(profile["subset"]["all_new"]["source_id"])
    profile_simple = unique(profile["subset"]["applicable"]["source_id"])
    profile_no_simple = unique(profile["subset"]["no_simple_integer"]["source_id"])
    assert new_232 == old_631 - old_399 and len(new_232) == 232
    assert profile_simple | profile_no_simple == new_232 and not profile_simple & profile_no_simple
    assert len(profile_simple) == 114 and len(profile_no_simple) == 118
    extension_completed = unique(previous["extension_completed_source_id"])
    assert extension_completed | completed == profile_simple and not extension_completed & completed
    assert len(extension_completed) == 39 and len(completed) == 75 and not pending
    new_eleven = unique(last["new_ordinary_rational_source_id"])
    deferred_six = unique(last["deferred_source_id"])
    assert new_eleven == ordinary_feasible - old_631 and len(new_eleven) == 11
    assert deferred_six == {721, 1305, 1327, 1658, 1664, 1670}
    assert last_selected | deferred_six == new_eleven and not last_selected & deferred_six
    assert unique(last_audit["deferred_source_id"]) == deferred_six
    assert unique(last["previous_thirty_nine_source_id"]) == extension_completed
    assert unique(last["previous_seventy_five_source_id"]) == completed
    six_classification = classify_six_deferred(coefficient, keys, deferred_six)
    coverage_groups = {"general_33": general_selected, "odd_137": odd_selected,
                       "extension_39": extension_completed, "tail_75": completed, "last_5": last_selected}
    simple_covered = set.union(*coverage_groups.values())
    assert sum(map(len, coverage_groups.values())) == len(simple_covered) == 289
    no_simple = (old_399 - general_selected - odd_selected) | profile_no_simple | deferred_six
    assert len(no_simple) == 353 and no_simple == ordinary_feasible - simple_covered

    rank_union = inherited_rank | tail_excluded | last_excluded
    assert len(rank_union) == len(inherited_rank) + len(tail_excluded) + len(last_excluded) == 49
    assert rank_union <= ordinary_feasible
    methods = {"ordinary_deletion": ordinary_excluded, "higher_congruence": congruence,
               **inherited, "rank_one_tail": tail_excluded, "rank_one_last": last_excluded}
    excluded = set.union(*methods.values())
    assert len(excluded) == sum(map(len, methods.values()))
    assert unique(previous["excluded_source_id"]) <= excluded
    remaining = all_id - excluded
    assert remaining == ordinary_feasible - rank_union
    assert len(excluded) == 1125 and len(remaining) == 593
    candidate = []
    for i in sorted(all_id):
        method = [m for m in METHOD if i in methods[m]]
        deletion_status = "excluded" if i in ordinary_excluded else "ordinary-feasible" if i in ordinary_feasible else "not-enumerated-congruence-excluded"
        tail_status = "excluded" if i in tail_excluded else "retained" if i in completed else "pending" if i in pending else "outside-selected-75"
        row = {"source_id": i, "F_coefficient_descending": coefficient[i], "spectrum_key": keys[i],
               "status": "excluded" if method else "ordinary-feasible", "remain": i in remaining,
               "exclusion_method": method, "ordinary_deletion_status": deletion_status,
               "ordinary_deletion_complete": i in ordinary_complete,
               "rank_one_tail_status": tail_status, "rank_one_tail_parent_complete": i in completed,
               "rank_one_last_parent_complete": i in last_selected,
               "simple_integer_classification": "has-simple-integer-root" if i in simple_covered else "no-simple-integer-root" if i in no_simple else "outside-ordinary-feasible-domain",
               "simple_integer_rank_one_assessed": i in simple_covered,
               "previous_summary_status": previous_rows[i]["status"]}
        if i in ordinary_complete:
            row["ordinary_record_file"] = manifest_rows[i]["record_file"]
            row["ordinary_record_sha256"] = audit_rows[i]["record_sha256"]
        if i in completed:
            row["tail_checkpoint_file"] = tail_rows[i]["record_file"]
            row["tail_checkpoint_sha256"] = tail_rows[i]["record_sha256"]
        candidate.append(row)
    return {
        "format_version": 1, "summary_complete": True,
        "scope": "Third frozen union: final ordinary deletion, previous audited 40 rank-one exclusions, complete 75-spectrum tail and final five parents; six missing no-simple-integer-root classifications are checked by exact integer evaluation only",
        "source_file": SOURCE, "source_sha256": SOURCE_SHA,
        "source_enumeration_complete": True, "source_full_spectrum_coverage": True,
        "source_scope": source["scope"], "source_count": 1718,
        "spectrum_key_definition": "SHA-256 of compact UTF-8 JSON of the descending coefficient list; one-based source polynomial position",
        "previous_summary_file": PREVIOUS, "previous_summary_sha256": PREVIOUS_SHA,
        "previous_summary_audit_file": PREVIOUS_AUDIT, "previous_summary_audit_sha256": PREVIOUS_AUDIT_SHA,
        "previous_twelve_summary_files_unchanged": True,
        "previous_1210_complete_records_preserved_byte_for_byte": True,
        "ordinary_completed_count": 1214, "ordinary_excluded_count": 572,
        "ordinary_rationally_feasible_count": 642,
        "deletion_complete": False, "admissible_deletion_complete": True,
        "ordinary_pending_count": 0, "ordinary_pending_source_id": [],
        "congruence_skipped_deletion_count": 504,
        "tail_selected_count": 75, "tail_completed_count": len(completed),
        "tail_assessment_complete": tail["assessment_complete"],
        "tail_last_fragment_complete": tail["last_fragment_complete"],
        "tail_completed_source_id": sorted(completed), "tail_pending_source_id": sorted(pending),
        "tail_interrupted_source_id": tail["interrupted_source_id"],
        "tail_excluded_count": len(tail_excluded),
        "tail_completion_rule": "Only metadata/checkpoint/audit triples with complete parent evidence are admitted. last_fragment_complete describes the invocation only; assessment_complete describes the selected 75-spectrum scope.",
        "last_selected_count": 5, "last_assessment_complete": True,
        "last_excluded_source_id": sorted(last_excluded),
        "simple_integer_classification_domain": "The final 642 ordinary rationally feasible spectra",
        "simple_integer_classification_complete": True,
        "all_simple_integer_spectra_assessed": True,
        "simple_integer_spectrum_count": 289, "no_simple_integer_spectrum_count": 353,
        "simple_integer_coverage_source_id": {m: sorted(v) for m, v in coverage_groups.items()},
        "simple_integer_source_id": sorted(simple_covered), "no_simple_integer_source_id": sorted(no_simple),
        "classification_inherited_no_simple_count": 347,
        "classification_new_exact_integer_evaluation_count": 6,
        "six_deferred_classification": six_classification,
        "classification_eigenvalue_bound": "Every row of a 59-order Seidel matrix has absolute off-diagonal sum 58, so Gershgorin confines all eigenvalues to [-58,58]",
        "classification_polynomial_identity": "chi(x)=(x+5)^41*2^17*t*F(t), t=(x-11)/2; -5 has multiplicity at least 41 and cannot be simple",
        "classification_provenance": "The old 399-domain selection audits and the independent extension audit of the full 232-domain profile establish 284 simple and 347 no-simple cases. The last audit verifies its five simple-root parents. This summary newly verifies only the six deferred no-simple claims by integer evaluation and derivative tests.",
        "exclusion_method_count": {m: len(methods[m]) for m in METHOD},
        "pairwise_exclusion_overlap_count": {a + " & " + b: len(methods[a] & methods[b])
                                            for j, a in enumerate(METHOD) for b in METHOD[j + 1:]},
        "unconditional_excluded_count": len(excluded), "remaining_count": len(remaining),
        "remaining_ordinary_feasible_count": len(remaining), "remaining_pending_count": 0,
        "rank_one_excluded_union_count": len(rank_union),
        "all_rank_one_exclusions_in_ordinary_feasible": True,
        "status_count": dict(sorted(Counter(r["status"] for r in candidate).items())),
        "excluded_source_id": sorted(excluded), "remaining_source_id": sorted(remaining),
        "remaining_ordinary_feasible_source_id": sorted(remaining),
        "method_source_id": {m: sorted(methods[m]) for m in METHOD},
        "newly_excluded_since_previous_summary_source_id": sorted(excluded - unique(previous["excluded_source_id"])),
        "evidence_pair": {"ordinary_deletion": [MANIFEST, DELETION_AUDIT],
                          "higher_congruence": [HIGHER, DELETION_AUDIT],
                          "inherited_rank_one_40": [PREVIOUS, PREVIOUS_AUDIT],
                          "rank_one_tail": [TAIL, TAIL_AUDIT], "rank_one_last": [LAST, LAST_AUDIT]},
        "shared_helper": "Input, indexed, key, sha and unique from the immutable preceding summary; no prior assessment function is called",
        "conditional_structure_exclusions_used": False,
        "conditional_structure_not_counted": ["conditional q=46/general graph exclusions", "C4 and local three-dimensional structure exclusions"],
        "linear_programs_rerun": False, "decks_reenumerated": False,
        "certificate_arithmetic_rerun": False, "matrix_existence_status": "unsolved",
        "limitation": "Rational deletion feasibility is not an integer/sign-compatible Seidel matrix realization. Complete simple-integer-root classification and assessment concern the 642 ordinary rational survivors only. The 353 no-simple spectra are outside this rank-one method, and the 240 surviving simple-root spectra retain rational necessary-condition witnesses only.",
        "candidate": candidate,
    }


def markdown(result):
    rows = "\n".join(f"| `{m}` | {n} |" for m, n in result["exclusion_method_count"].items())
    hashes = "\n".join(f"| `{n}` | `{result['input_sha256'][n]}` |" for n in TOP_INPUT)
    return fr"""# 第三份冻结谱排除联合清单

## 结果

完整 **1718** 谱源中，本次八项无条件全谱必要条件筛选联合排除 **{result['unconditional_excluded_count']}** 谱，剩余 **{result['remaining_count']}** 谱全部属于普通有理可行部分，普通删除待枚举谱为 **0**。八组排除两两不交。

| 排除方法 | 谱数 |
| --- | ---: |
{rows}

最终普通删除结果为 **1214 = 572 排除 + 642 有理可行**。旧 rank-one **40** 项继承已冻结的上一份联合清单与独审；本次 75 谱尾批增加 **8** 项，最后五谱批次再增加 **1** 项（编号 1408），rank-one 联合共有 **49** 项，全部位于这 642 个普通有理可行谱中。因此最终为 **1125 = 572 + 504 + 49** 项排除，以及 **593 = 642 − 49** 项未排除。旧 1210 个普通完整记录逐字节保留；原 summary 与 next 两批十二文件均保持原字节。

全部逐谱系数键、排除方法、`remain`、普通删除状态及 tail 状态见 [`spectral_exclusion_summary_tail.json`](spectral_exclusion_summary_tail.json)。

## 完成边界

本次普通删除的 **`admissible_deletion_complete=true`**，因为全部 1214 个同余适用谱的删除 deck 已完成；**`deletion_complete=false`** 仍然保留，因为 504 个同余排除谱被跳过，没有删除 deck。跳过同余谱与尚待普通删除枚举是不同状态。

尾批选定 75 谱，来源恰为上一扩展的 16 个未处理谱和 59 个延后谱；本次完成 **75**，其 **`assessment_complete=true`** 仅针对这 75 谱。`last_fragment_complete` 只表示一次调用结束，不能代替范围完整性。最后五谱的独立批次也已完整评估并通过审计，本清单合并其正式排除结果。

## 简单整数根覆盖

在最终 642 个普通有理谱中，五个互不重叠的完整评估集合共覆盖 **289 = 33 + 137 + 39 + 75 + 5** 个含简单整数特征根的谱，其余 **353** 个没有简单整数特征根。这个完整性声明严格限于这 642 个普通有理谱；不表示所有筛选方法都已完成，也不表示矩阵存在性已解决。最终 593 个未排除谱分为 **240** 个保留有理必要条件见证的简单整数根谱，以及 **353** 个不适用本 rank-one 方法的谱。

分类证据分开记录：旧 399 谱域的两份选择审计，以及 extension 审计对新增 232 谱 profile 的完整独立重建，已证明 284 个含简单整数根、347 个无简单整数根。最后五谱的审计证明选定五谱及全部分支完整，不能据其 `scope_complete` 推断另六个被标作 deferred 的谱没有简单整数根。因此本汇总仅为编号 **721、1305、1327、1658、1664、1670** 补充新的精确分类算术，旧 284 个简单根谱及旧 347 个无简单根谱不重新分类。

59 阶 Seidel 矩阵每行的非对角绝对值和为 58，Gershgorin 定理保证全部特征根位于 **[-58,58]**。从源多项式使用恒等式 `χ(x)=(x+5)^41·2^17·tF(t)`，其中 `t=(x−11)/2`。固定特征根 −5 的重数至少为 41，不能是简单根。对六谱逐一检查该区间内全部 117 个整数：在 x=11 时简单性等价于 F(0) 非零；其余 x≠−5,11 时等价于 F(t)=0 且 F′(t)≠0。程序用整数 Horner 计算半整数点的分母清除值，六谱均无简单整数根，从而补齐 353 项分类。

## 身份与重放

尾批 metadata 的 `record_file` 指向逐父 rank-one checkpoint，其文件名不是谱系数键。程序先核 checkpoint 字节哈希、输入指纹、`source_id` 和完整标志，再从内层 `candidate` 的普通记录路径与哈希核对原始降幂系数键；还要求真正尾批独审绑定同一 checkpoint，并给出完整的基础证书及原始奇根支持证书覆盖。没有把旧基线审计误当成尾批审计。

[`spectral_exclusion_summary_tail_input.json`](spectral_exclusion_summary_tail_input.json) 内嵌最终普通生产 manifest 与 audit 的原始 UTF-8 字节，并固定全部外部文件的路径和哈希。默认重放只使用这份新冻结输入：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_exclusion_summary_tail.py
```

| 顶层输入 | SHA-256 |
| --- | --- |
{hashes}

## 语义

**矩阵存在性仍未解决。** 源枚举、联合清单、普通删除与特定 rank-one 范围的完整标志各有不同含义。普通有理可行只提供必要的有理计数见证，未保证整数计数、符号兼容或 Seidel 矩阵实现。条件 \(q=46\) 图、一般图搜索、C4 及局部三维结构排除均未计入全谱排除。本记录固定 B16 输入，不纳入后续批次的新排除。

本程序复核冻结证据的哈希、编号、系数键、完成状态及集合运算，并仅对上述六谱新增精确整点评价分类；不重新运行 LP、删除枚举或排除证书求解。共用前一冻结脚本的纯输入与身份辅助函数，不调用其评估函数。
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-input", action="store_true")
    parser.add_argument("--tail-sha256")
    parser.add_argument("--tail-audit-sha256")
    args = parser.parse_args()
    started = time.process_time()
    snapshot_path = WORK / (PREFIX + "_input.json")
    if args.freeze_input:
        assert not snapshot_path.exists(), "Refusing replacement of a frozen third input"
        assert args.tail_sha256 and args.tail_audit_sha256, "Final tail producer and auditor hashes required"
        final_tail_hash = {TAIL: args.tail_sha256, TAIL_AUDIT: args.tail_audit_sha256}
        inputs = Input()
    else:
        inputs = Input(json.loads(snapshot_path.read_bytes()))
        final_tail_hash = inputs.snapshot["final_tail_sha256"]
    result = assess(inputs, final_tail_hash)
    if args.freeze_input:
        snapshot = {
            "format_version": 1, "scope": "Third permanent exclusion input; twelve previous summary artifacts unchanged",
            "frozen_ordinary_completed_count": 1214, "final_tail_sha256": final_tail_hash,
            "embedded_utf8_file": {n: {"sha256": sha(inputs.read(n)), "content": inputs.read(n).decode()}
                                   for n in [MANIFEST, DELETION_AUDIT]},
            "input_sha256": dict(sorted(inputs.checked_sha256.items())),
            "external_file": sorted(set(inputs.checked_sha256) - {MANIFEST, DELETION_AUDIT}),
            "replay_rule": "Use embedded final ordinary bytes and pinned external evidence; never refresh from live production files.",
        }
        snapshot_path.write_text(json.dumps(snapshot, indent=2) + "\n")
    else:
        assert inputs.checked_sha256 == inputs.snapshot["input_sha256"]
    result["input_snapshot_file"] = snapshot_path.name
    result["input_snapshot_sha256"] = sha(snapshot_path.read_bytes())
    result["summary_script_sha256"] = sha(Path(__file__).read_bytes())
    result["input_sha256"] = dict(sorted(inputs.checked_sha256.items()))
    result["checked_input_file_count"] = len(inputs.checked_sha256)
    (WORK / (PREFIX + ".json")).write_text(json.dumps(result, indent=2) + "\n")
    (WORK / (PREFIX + ".md")).write_text(markdown(result))
    print(json.dumps({"summary_complete": True, "ordinary_completed_count": 1214,
                      "excluded_count": result["unconditional_excluded_count"],
                      "remaining_count": result["remaining_count"], "status_count": result["status_count"],
                      "tail_assessment_complete": result["tail_assessment_complete"],
                      "cpu_seconds": time.process_time() - started}, indent=2))


if __name__ == "__main__":
    main()
