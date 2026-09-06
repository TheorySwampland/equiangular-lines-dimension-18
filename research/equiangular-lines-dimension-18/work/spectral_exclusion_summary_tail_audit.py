"""Independent B16 identity/set audit and six full-polynomial classifications.

The hash/set audit follows the earlier independent audit framework. No summary
assessment, LP solver, or rank-one certificate verifier is executed. The only
new classification arithmetic expands six complete degree-59 characteristic
polynomials over the integers and evaluates each polynomial and derivative.
"""

from collections import Counter
import hashlib
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys
import time


def sha(content):
    return hashlib.sha256(content).hexdigest()


def evaluate(ascending, point):
    value = 0
    for coefficient in reversed(ascending):
        value = value * point + coefficient
    return value


def full_characteristic(descending):
    """Expand (x+5)^41 * 2^17 * tF(t), with t=(x-11)/2."""
    assert len(descending) == 18 and descending[0] == 2
    reduced = [0] * 19
    for power, coefficient in enumerate(reversed(descending)):
        twice_weight = coefficient * 2 ** (17 - power)
        assert twice_weight % 2 == 0
        weight = twice_weight // 2
        for exponent in range(power + 2):
            reduced[exponent] += weight * comb(power + 1, exponent) * (-11) ** (power + 1 - exponent)
    repeated = [comb(41, exponent) * 5 ** (41 - exponent) for exponent in range(42)]
    result = [0] * 60
    for i, left in enumerate(reduced):
        for j, right in enumerate(repeated):
            result[i + j] += left * right
    assert result[-1] == 1 and result[-2] == 0 and result[-3] == -1711
    return result


def main():
    started = time.process_time()
    sys.dont_write_bytecode = True
    work = Path(__file__).resolve().parent
    prefix = "spectral_exclusion_summary_tail"
    previous_prefix = "spectral_exclusion_summary_next"
    raw = {}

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
    assert len(snapshot["external_file"]) == len(set(snapshot["external_file"])) == 1338
    assert set(snapshot["external_file"]) == set(snapshot["input_sha256"]) - set(embedded)
    assert snapshot["input_sha256"] == summary["input_sha256"]

    def check_map(mapping):
        for name, expected in mapping.items():
            assert sha(disk(name)) == expected, name

    check_map(snapshot["input_sha256"])
    check_map(snapshot["final_tail_sha256"])
    assert len(snapshot["input_sha256"]) == summary["checked_input_file_count"] == 1340
    assert summary["input_snapshot_sha256"] == sha(disk(prefix + "_input.json"))
    assert summary["summary_script_sha256"] == sha(disk(prefix + ".py"))

    previous = data(previous_prefix + ".json")
    previous_audit = data(previous_prefix + "_audit.json")
    assert sha(disk(previous_prefix + "_audit.json")) == "514050ee08cdd892a19e2af0ab55b81c1140cd8a33d6276ac284698e8e2f70b4"
    assert previous_audit["audit_complete"] is True and previous_audit["freeze_recommended"] is True
    previous_twelve = {**previous_audit["previous_six_file_sha256"],
                       **previous_audit["artifact_sha256"],
                       previous_prefix + "_audit.py": previous_audit["audit_script_sha256"],
                       previous_prefix + "_audit.json": "514050ee08cdd892a19e2af0ab55b81c1140cd8a33d6276ac284698e8e2f70b4"}
    assert len(previous_twelve) == 12
    check_map(previous_twelve)
    previous_snapshot = data(previous_prefix + "_input.json")
    assert previous_snapshot["input_sha256"] == previous["input_sha256"]
    for name, saved in previous_snapshot["embedded_utf8_file"].items():
        assert sha(saved["content"].encode("utf-8")) == saved["sha256"] == previous_snapshot["input_sha256"][name]
    check_map({name: previous_snapshot["input_sha256"][name] for name in previous_snapshot["external_file"]})

    source = data("spectral_general_enum.json")
    manifest = data("spectral_deletion_resume.json")
    ordinary_audit = data("spectral_deletion_resume_audit.json")
    higher = data("spectral_higher_congruence.json")
    tail = data("spectral_rank_one_tail.json")
    tail_audit = data("spectral_rank_one_tail_audit.json")
    last = data("spectral_rank_one_last.json")
    last_audit = data("spectral_rank_one_last_audit.json")
    last_freeze = data("spectral_rank_one_last_freeze.json")
    source_hash = sha(disk("spectral_general_enum.json"))
    assert source_hash == summary["source_sha256"] == "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
    assert source["complete"] is True and source["polynomial_count"] == 1718
    coefficients = {i: tuple(row["coefficient"]) for i, row in enumerate(source["polynomial"], 1)}
    keys = {i: sha(json.dumps(list(value), separators=(",", ":")).encode()) for i, value in coefficients.items()}
    assert len(coefficients) == len(set(coefficients.values())) == len(set(keys.values())) == 1718

    def id_set(ids):
        assert len(ids) == len(set(ids))
        assert set(ids) <= set(coefficients)
        return set(ids)

    def key_set(ids):
        return {keys[i] for i in id_set(ids)}

    def indexed(rows):
        result = {row["source_id"]: row for row in rows}
        assert len(result) == len(rows)
        return result

    assert ordinary_audit["complete"] is True
    assert ordinary_audit["manifest_sha256"] == sha(raw["spectral_deletion_resume.json"])
    for item in (manifest, ordinary_audit):
        assert item["source_sha256"] == source_hash
        assert item["admissible_deletion_complete"] is True and item["deletion_complete"] is False
        assert item["admissible_pending_source_id"] == [] and item["remaining_to_enumerate"] == 0
        assert item["congruence_evidence_sha256"] == sha(disk("spectral_higher_congruence.json"))
    assert higher["filter_complete"] is True and higher["source_sha256"] == source_hash
    ordinary_excluded = id_set(manifest["excluded_source_id"])
    feasible = id_set(manifest["rationally_feasible_source_id"])
    congruence = id_set(higher["excluded_source_id"])
    assert (len(ordinary_excluded), len(feasible), len(congruence)) == (572, 642, 504)
    assert len(ordinary_excluded | feasible | congruence) == 1718
    assert sum(map(len, (ordinary_excluded, feasible, congruence))) == 1718
    assert id_set(manifest["unprocessed_source_id"]) == congruence
    ordinary_complete = ordinary_excluded | feasible
    manifest_rows = {row["spectrum_key"]: row for row in manifest["candidate"]}
    ordinary_rows = {row["spectrum_key"]: row for row in ordinary_audit["candidate"]}
    assert len(manifest_rows) == len(manifest["candidate"]) == 1718
    assert len(ordinary_rows) == len(ordinary_audit["candidate"]) == 1214
    previous_rows = indexed(previous["candidate"])

    assert tail["assessment_complete"] is True and tail["last_fragment_complete"] is True
    assert tail_audit["audit_complete"] is True and tail_audit["audited_assessment_complete"] is True
    assert tail["input_sha256"] == tail_audit["input_sha256"]
    assert tail["input_sha256"]["spectral_general_enum.json"] == source_hash
    for mapping in (tail["input_sha256"], tail_audit["artifact_sha256"],
                    tail_audit["checkpoint_sha256"], tail_audit["ordinary_record_sha256"]):
        check_map(mapping)
    tail_ids = id_set(tail["selected_source_id"])
    assert tail_ids == id_set(tail["completed_source_id"]) == id_set(tail_audit["completed_source_id"])
    assert len(tail_ids) == tail["selected_count"] == tail["completed_count"] == 75
    assert tail["pending_source_id"] == tail["unprocessed_source_id"] == tail_audit["unprocessed_source_id"] == []
    assert tail["interrupted_source_id"] is None and tail_audit["interrupted_source_id"] is None
    assert tail_ids == id_set(previous["extension_unprocessed_source_id"]) | id_set(previous["extension_deferred_source_id"])
    tail_rows = indexed(tail["candidate"])
    tail_checked = indexed(tail_audit["candidate"])
    assert set(tail_rows) == set(tail_checked) == tail_ids
    tail_excluded = id_set(tail["excluded_source_id"])
    assert tail_excluded == id_set(tail_audit["excluded_source_id"]) == id_set(tail["new_excluded_source_id"])
    assert len(tail_excluded) == 8
    assert id_set(tail["retained_source_id"]) == id_set(tail_audit["retained_source_id"]) == tail_ids - tail_excluded
    checkpoint_hashes, ordinary_hashes = {}, {}
    for i, meta in tail_rows.items():
        checked = tail_checked[i]
        assert meta["complete"] is True
        for field in ("complete", "base_certificate_coverage_complete", "primitive_support_certificate_coverage_complete"):
            assert checked[field] is True
        filename = meta["record_file"]
        assert checked["record_file"] == filename
        assert sha(disk(filename)) == meta["record_sha256"] == checked["record_sha256"]
        checkpoint = data(filename)
        assert checkpoint["format"] == 1 and checkpoint["complete"] is True and checkpoint["source_id"] == i
        assert checkpoint["input_sha256"] == tail["input_sha256"]
        inner = checkpoint["candidate"]
        assert inner["source_id"] == i
        ordinary_name = inner["record_file"]
        assert Path(ordinary_name).stem == keys[i]
        assert ordinary_name == meta["ordinary_record_file"] == checked["ordinary_record_file"] == manifest_rows[keys[i]]["record_file"]
        assert inner["record_sha256"] == meta["ordinary_record_sha256"] == checked["ordinary_record_sha256"] == ordinary_rows[keys[i]]["record_sha256"]
        assert inner["deletion_deck_size"] == meta["deletion_deck_size"] == checked["deletion_deck_size"] == manifest_rows[keys[i]]["deck_size"]
        for field in ("excluded", "excluded_by_square_class", "excluded_by_primitive_parity"):
            assert inner[field] == meta[field] == checked[field]
        assert meta["excluded"] == (i in tail_excluded)
        checkpoint_hashes[filename] = meta["record_sha256"]
        ordinary_hashes[ordinary_name] = inner["record_sha256"]
    assert checkpoint_hashes == tail_audit["checkpoint_sha256"]
    assert ordinary_hashes == tail_audit["ordinary_record_sha256"]

    assert last_freeze["scope_complete"] is True
    for mapping in (last_freeze["artifact_sha256"], last_audit["artifact_sha256"],
                    last["input_sha256"], last["input_record_sha256"]):
        check_map(mapping)
    assert last["input_sha256"] == last_audit["input_sha256"]
    assert last["input_record_sha256"] == last_audit["input_record_sha256"]
    assert last["input_sha256"]["spectral_general_enum.json"] == source_hash
    for item in (last, last_audit):
        assert item["scope_complete"] is True and item["assessment_complete"] is True
        assert item["all_completed_parent_branches_independently_verified"] is True
        assert item["unprocessed_source_id"] == [] and item["interrupted_source_id"] is None
    assert last_audit["audit_complete"] is True and last_audit["audited_assessment_complete"] is True
    last_ids = id_set(last["completed_source_id"])
    assert last_ids == id_set(last["selected_source_id"]) == id_set(last_audit["completed_source_id"])
    assert len(last_ids) == 5
    assert last["excluded_source_id"] == last_audit["excluded_source_id"] == last_freeze["new_excluded_source_id"] == [1408]
    last_checked = indexed(last_audit["candidate"])
    assert set(indexed(last["candidate"])) == set(last_checked) == last_ids
    for row in last["candidate"]:
        i = row["source_id"]
        checked = last_checked[i]
        assert checked["complete"] is True and checked["excluded"] == row["excluded"] == (i == 1408)
        assert row["record_file"] == checked["record_file"] == manifest_rows[keys[i]]["record_file"]
        assert Path(row["record_file"]).stem == keys[i]
        assert row["record_sha256"] == checked["record_sha256"] == ordinary_rows[keys[i]]["record_sha256"]

    methods = {"ordinary_deletion": key_set(manifest["excluded_source_id"]),
               "higher_congruence": key_set(higher["excluded_source_id"])}
    for name in ("rank_one_general", "rank_one_odd", "rank_one_odd_parity", "rank_one_extension"):
        methods[name] = key_set(previous["method_source_id"][name])
    methods["rank_one_tail"] = key_set(tail["excluded_source_id"])
    methods["rank_one_last"] = key_set(last["excluded_source_id"])
    expected_counts = {"ordinary_deletion": 572, "higher_congruence": 504,
                       "rank_one_general": 17, "rank_one_odd": 11, "rank_one_odd_parity": 3,
                       "rank_one_extension": 9, "rank_one_tail": 8, "rank_one_last": 1}
    assert {name: len(values) for name, values in methods.items()} == summary["exclusion_method_count"] == expected_counts
    assert {name: key_set(ids) for name, ids in summary["method_source_id"].items()} == methods
    excluded = set().union(*methods.values())
    remaining = set(keys.values()) - excluded
    assert len(excluded) == sum(map(len, methods.values())) == 1125 and len(remaining) == 593
    assert remaining <= key_set(manifest["rationally_feasible_source_id"])
    assert key_set(summary["excluded_source_id"]) == excluded
    assert key_set(summary["remaining_source_id"]) == key_set(summary["remaining_ordinary_feasible_source_id"]) == remaining
    assert key_set(summary["newly_excluded_since_previous_summary_source_id"]) == excluded - key_set(previous["excluded_source_id"])
    assert len(summary["pairwise_exclusion_overlap_count"]) == 28
    assert all(value == 0 for value in summary["pairwise_exclusion_overlap_count"].values())

    general_audit = data("spectral_rank_one_general_audit.json")
    odd_audit = data("spectral_rank_one_odd_audit.json")
    extension_audit = data("spectral_rank_one_extension_audit.json")
    groups = {"general_33": id_set(general_audit["selected_source_id"]),
              "odd_137": id_set(odd_audit["selected_source_id"]),
              "extension_39": id_set(extension_audit["completed_source_id"]),
              "tail_75": tail_ids, "last_5": last_ids}
    assert [len(values) for values in groups.values()] == [33, 137, 39, 75, 5]
    assert all(not left & right for left, right in combinations(groups.values(), 2))
    simple_ids = set().union(*groups.values())
    assert len(simple_ids) == 289 and simple_ids <= feasible
    assert {name: id_set(ids) for name, ids in summary["simple_integer_coverage_source_id"].items()} == groups
    old_399 = id_set(data("spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594.json")["rationally_feasible_source_id"])
    profile = data("spectral_rank_one_extension_profile.json")
    profile_no_simple = id_set(profile["subset"]["no_simple_integer"]["source_id"])
    inherited_no_simple = (old_399 - groups["general_33"] - groups["odd_137"]) | profile_no_simple
    assert len(old_399) == 399 and len(profile_no_simple) == 118 and len(inherited_no_simple) == 347
    six_ids = id_set(last["deferred_source_id"])
    assert six_ids == {721, 1305, 1327, 1658, 1664, 1670}
    assert not inherited_no_simple & six_ids
    classification_started = time.process_time()
    classification = []
    saved_classification = indexed(summary["six_deferred_classification"])
    assert set(saved_classification) == six_ids
    for i in sorted(six_ids):
        polynomial = full_characteristic(coefficients[i])
        derivative = [(j + 1) * polynomial[j + 1] for j in range(59)]
        roots = []
        simple = []
        for value in range(-58, 59):
            if evaluate(polynomial, value) == 0:
                slope = evaluate(derivative, value)
                roots.append({"eigenvalue": value, "full_characteristic_derivative": slope})
                if slope != 0:
                    simple.append(value)
        assert simple == []
        saved = saved_classification[i]
        assert saved["spectrum_key"] == keys[i] and saved["simple_integer_eigenvalue"] == simple
        assert {row["eigenvalue"] for row in roots} == {-5} | {row["eigenvalue"] for row in saved["small_factor_integer_root"]}
        assert all(row["simple_in_full_characteristic"] is False for row in saved["small_factor_integer_root"])
        classification.append({"source_id": i, "spectrum_key": keys[i],
                               "full_characteristic_degree": 59,
                               "full_characteristic_coefficient_sha256": sha(json.dumps(polynomial[::-1], separators=(",", ":")).encode()),
                               "checked_integer_interval": [-58, 58], "checked_integer_count": 117,
                               "integer_root": roots, "simple_integer_eigenvalue": simple})
    classification_cpu = time.process_time() - classification_started
    no_simple = inherited_no_simple | six_ids
    assert no_simple == feasible - simple_ids and len(no_simple) == 353
    assert id_set(summary["simple_integer_source_id"]) == simple_ids
    assert id_set(summary["no_simple_integer_source_id"]) == no_simple
    assert summary["simple_integer_classification_complete"] is True and summary["all_simple_integer_spectra_assessed"] is True
    assert len(remaining & {keys[i] for i in simple_ids}) == 240
    assert {keys[i] for i in no_simple} <= remaining

    seen, complete_ids = set(), set()
    new_record_count = 0
    previous_complete = {i for i, row in previous_rows.items() if row["ordinary_deletion_complete"]}
    assert len(previous_complete) == 1210
    for row in summary["candidate"]:
        i, key = row["source_id"], keys[row["source_id"]]
        assert key not in seen
        seen.add(key)
        assert tuple(row["F_coefficient_descending"]) == coefficients[i] and row["spectrum_key"] == key
        expected_methods = {name for name, values in methods.items() if key in values}
        assert set(row["exclusion_method"]) == expected_methods and len(row["exclusion_method"]) == len(expected_methods)
        assert row["status"] == ("excluded" if key in excluded else "ordinary-feasible")
        assert row["remain"] == (key in remaining)
        ordinary_status = "excluded" if i in ordinary_excluded else "ordinary-feasible" if i in feasible else "not-enumerated-congruence-excluded"
        assert row["ordinary_deletion_status"] == ordinary_status
        assert row["ordinary_deletion_complete"] == (i in ordinary_complete)
        tail_status = "excluded" if i in tail_excluded else "retained" if i in tail_ids else "outside-selected-75"
        assert row["rank_one_tail_status"] == tail_status and row["rank_one_tail_parent_complete"] == (i in tail_ids)
        assert row["rank_one_last_parent_complete"] == (i in last_ids)
        expected_class = "has-simple-integer-root" if i in simple_ids else "no-simple-integer-root" if i in no_simple else "outside-ordinary-feasible-domain"
        assert row["simple_integer_classification"] == expected_class
        assert row["simple_integer_rank_one_assessed"] == (i in simple_ids)
        assert row["previous_summary_status"] == previous_rows[i]["status"]
        meta = manifest_rows[key]
        assert meta["source_id"] == [i]
        if i in ordinary_complete:
            complete_ids.add(i)
            checked = ordinary_rows[key]
            filename = row["ordinary_record_file"]
            assert filename == meta["record_file"] and Path(filename).stem == key
            assert row["ordinary_record_sha256"] == checked["record_sha256"] == sha(disk(filename))
            assert checked["source_id"] == [i]
            if i in previous_complete:
                assert previous_rows[i]["ordinary_record_file"] == filename
                assert previous_rows[i]["ordinary_record_sha256"] == row["ordinary_record_sha256"]
            else:
                record = data(filename)
                assert record["complete"] is True and record["spectrum_key"] == key
                assert tuple(record["F_coefficient"]) == coefficients[i]
                assert record["configuration"]["status"] == checked["status"] == "infeasible"
                assert record["deck_size"] == len(record["deck"]) == checked["deck_size"]
                new_record_count += 1
        else:
            assert "ordinary_record_file" not in row and "ordinary_record_sha256" not in row
        if i in tail_ids:
            assert row["tail_checkpoint_file"] == tail_rows[i]["record_file"]
            assert row["tail_checkpoint_sha256"] == tail_rows[i]["record_sha256"]
        else:
            assert "tail_checkpoint_file" not in row and "tail_checkpoint_sha256" not in row
    assert len(summary["candidate"]) == len(seen) == 1718
    assert complete_ids == ordinary_complete and new_record_count == 4
    assert complete_ids - previous_complete == {1651, 1653, 1700, 1706}
    assert dict(Counter(row["status"] for row in summary["candidate"])) == summary["status_count"] == {"excluded": 1125, "ordinary-feasible": 593}
    assert summary["ordinary_pending_source_id"] == [] and summary["remaining_pending_count"] == 0
    assert summary["admissible_deletion_complete"] is True and summary["deletion_complete"] is False
    assert summary["conditional_structure_exclusions_used"] is False and summary["matrix_existence_status"] == "unsolved"

    # Exercise the exact frozen Input helper used by the producer, with no live files.
    namespace = {"__name__": "b16_input_reader_audit", "__file__": str(work / (previous_prefix + ".py"))}
    exec(compile(disk(previous_prefix + ".py"), str(work / (previous_prefix + ".py")), "exec"), namespace)
    namespace["WORK"] = Path("/__unavailable_live_summary_input__")
    reader = namespace["Input"](snapshot)
    for name, saved in embedded.items():
        assert reader.read(name) == saved["content"].encode("utf-8")

    result = {
        "audit_complete": True, "freeze_recommended": True, "frozen_batch": "B16",
        "scope": "Independent all-source identity/status and set union, frozen fingerprints, 75 two-layer checkpoints, last-five audited scope, and exact six-polynomial classification; no LP or rank-one certificate rerun",
        "artifact_sha256": {prefix + suffix: sha(disk(prefix + suffix)) for suffix in (".py", ".json", ".md", "_input.json")},
        "previous_twelve_file_sha256": previous_twelve, "previous_twelve_files_unchanged": True,
        "audit_script_sha256": sha(Path(__file__).read_bytes()), "source_sha256": source_hash,
        "verified_input_file_count": 1340, "verified_source_row_count": 1718,
        "verified_ordinary_record_hash_count": 1214, "preserved_previous_record_hash_count": 1210,
        "new_ordinary_record_body_count": 4, "verified_tail_checkpoint_count": 75,
        "tail_checkpoint_and_inner_ordinary_identity_match": True,
        "verified_last_parent_count": 5, "last_excluded_source_id": [1408],
        "exclusion_method_count": expected_counts, "pairwise_exclusion_disjoint": True,
        "unconditional_excluded_count": 1125, "remaining_count": 593,
        "ordinary_pending_count": 0, "all_row_status_matches": True,
        "simple_integer_classification_domain_count": 642,
        "audited_simple_integer_batch_count": {name: len(values) for name, values in groups.items()},
        "simple_integer_spectrum_count": 289, "no_simple_integer_spectrum_count": 353,
        "inherited_no_simple_integer_classification_count": 347,
        "new_independent_full_characteristic_classification_count": 6,
        "new_classification_method": "Expand chi(x)=(x+5)^41*2^17*tF(t), t=(x-11)/2, as a monic degree-59 integer polynomial. Evaluate chi and chi' at all 117 integers in [-58,58]. This differs from the producer's dyadic evaluation and special-case derivative test.",
        "new_classification": classification, "classification_cpu_seconds": classification_cpu,
        "remaining_simple_integer_count": 240, "remaining_no_simple_integer_count": 353,
        "embedded_reader_works_without_live_paths": True,
        "summary_assessment_called": False, "lp_or_exclusion_certificate_rerun": False,
        "conditional_q46_C4_or_later_batch_exclusions_counted": False,
        "matrix_existence_status": "unsolved", "cpu_seconds": time.process_time() - started,
    }
    (work / (prefix + "_audit.json")).write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({name: result[name] for name in
                      ("audit_complete", "freeze_recommended", "verified_input_file_count",
                       "unconditional_excluded_count", "remaining_count", "classification_cpu_seconds", "cpu_seconds")}, indent=2))


if __name__ == "__main__":
    main()
