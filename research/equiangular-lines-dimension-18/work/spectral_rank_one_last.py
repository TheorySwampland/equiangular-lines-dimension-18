"""One bounded screen and independent exact audit of five final survivors.

All outputs are exclusive new files. The final ordinary manifest and audit are
read from byte-preserving snapshots. No moving rank-one tail is consumed.
Only a parent whose entire branch set passes the independent verifier is saved.
"""

import time

PROCESS_STARTED_CPU = time.process_time()

import hashlib
import json
from pathlib import Path
import signal

from sage.all import QQ, PolynomialRing

from spectral_rank_one_general import assess, BudgetExpired, expire
from spectral_rank_one_extension import add_primitive_odd_support
from spectral_rank_one_extension_audit import (
    audit_candidate, audit_primitive_support, rebuild_profile,
)


SELECTED = [769, 776, 1408, 1409, 1411]
DEFERRED = [721, 1305, 1327, 1658, 1664, 1670]
ROOT_AND_DECK = {769: (9, 694), 776: (9, 898), 1408: (13, 1591),
                 1409: (13, 1582), 1411: (13, 942)}
PRIOR_INSPECTION_AND_SNAPSHOT_CPU = 0.026501 + 0.001237
TOTAL_BUDGET_CPU = 30.0
ACTIVE_LIMIT_CPU = 28.0


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def exclusive_json(path, value):
    raw = (json.dumps(value, indent=2) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
    return digest(raw)


def main():
    work = Path(__file__).resolve().parent
    names = ["spectral_rank_one_last_manifest.json", "spectral_rank_one_last_source_audit.json",
             "spectral_general_enum.json", "spectral_rank_one_extension_manifest.json",
             "spectral_rank_one_extension_source_audit.json", "spectral_rank_one_extension_profile.json",
             "spectral_rank_one_extension.json", "spectral_rank_one_extension_audit.json",
             "spectral_rank_one_general.py", "spectral_rank_one.py", "upper_spectrum.py",
             "spectral_rank_one_odd.py", "spectral_rank_one_odd_parity.py",
             "spectral_rank_one_extension.py", "spectral_rank_one_extension_audit.py",
             Path(__file__).name]
    expected = {
        "spectral_rank_one_last_manifest.json": "77ad87bd6809693f91f754a3a455770f83249b7af32d629fcb116ba0edb26c08",
        "spectral_rank_one_last_source_audit.json": "19ca5c36ca395a6cbac05497c84d02b6ddd23a6cc5c32917d831bf60ef654797",
        "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
        "spectral_rank_one_extension_manifest.json": "fcf968daf8f76d3ed58d91ebeba0ce1a1a561c146557f7ed39fdbf3a7e7c49a9",
        "spectral_rank_one_extension_source_audit.json": "36a7f4f2749f9a6d8e8c18dbc6c42d368135a6596e50f5756d002f146cf235fe",
        "spectral_rank_one_extension_profile.json": "88b94476f54ee7d9b52f823739405c52d101acc885093d7c98d024b78b296bbd",
        "spectral_rank_one_extension.json": "76234afc24ca2964319626a9c9321ebf59a5d2fce1a7a16776b8a75f187ea62f",
        "spectral_rank_one_extension_audit.json": "47863b1584b45c14b706a74891dffd49fde18789c0868b7db78b77070bdb660d",
    }
    raw = {name: (work / name).read_bytes() for name in names}
    hashes = {name: digest(content) for name, content in raw.items()}
    assert all(hashes[name] == value for name, value in expected.items())
    data = {name: json.loads(content) for name, content in raw.items() if name.endswith(".json")}
    source = data["spectral_general_enum.json"]
    manifest = data["spectral_rank_one_last_manifest.json"]
    source_audit = data["spectral_rank_one_last_source_audit.json"]
    previous = data["spectral_rank_one_extension_manifest.json"]
    previous_audit = data["spectral_rank_one_extension_source_audit.json"]
    baseline = data["spectral_rank_one_extension.json"]
    baseline_audit = data["spectral_rank_one_extension_audit.json"]
    profile = data["spectral_rank_one_extension_profile.json"]
    assert source["complete"] and source["polynomial_count"] == len(source["polynomial"]) == 1718
    assert manifest["admissible_deletion_complete"] and manifest["admissible_pending_unique_count"] == 0
    assert manifest["completed_unique_count"] == source_audit["complete_record_count"] == 1214
    assert source_audit["complete"] and source_audit["manifest_sha256"] == hashes["spectral_rank_one_last_manifest.json"]
    assert source_audit["source_sha256"] == manifest["source_sha256"] == hashes["spectral_general_enum.json"]
    assert len(manifest["rationally_feasible_source_id"]) == source_audit["rationally_feasible_count"] == 642
    assert previous["completed_unique_count"] == 1124 and len(previous["rationally_feasible_source_id"]) == 631
    assert previous_audit["complete"] and previous_audit["manifest_sha256"] == hashes["spectral_rank_one_extension_manifest.json"]
    assert previous_audit["source_sha256"] == previous["source_sha256"] == hashes["spectral_general_enum.json"]
    new_rational = sorted(set(manifest["rationally_feasible_source_id"]) - set(previous["rationally_feasible_source_id"]))
    assert new_rational == sorted(SELECTED + DEFERRED)
    assert set(previous["rationally_feasible_source_id"]).issubset(manifest["rationally_feasible_source_id"])
    old39 = baseline_audit["completed_source_id"]
    old75 = baseline["unprocessed_source_id"] + baseline["deferred_odd_only_at_least_nine_distinct_source_id"]
    assert baseline_audit["audit_complete"] and not baseline_audit["audited_assessment_complete"]
    assert all(hashes[name] == value for name, value in baseline_audit["artifact_sha256"].items())
    assert old39 == [row["source_id"] for row in baseline["candidate"]]
    assert len(old39) == 39 and all(row["complete"] for row in baseline_audit["candidate"])
    assert len(old75) == len(set(old75)) == 75 and set(old39).isdisjoint(old75)
    assert set(old39 + old75) == set(profile["subset"]["applicable"]["source_id"])
    assert set(SELECTED).isdisjoint(old39 + old75)
    assert set(SELECTED).issubset(manifest["rationally_feasible_source_id"])

    metadata = {row["source_id"][0]: row for row in manifest["candidate"] if row["complete"]}
    audited = {row["spectrum_key"]: row for row in source_audit["candidate"]}
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    selected = []
    records = {}
    record_hash = {}
    for source_id in SELECTED:
        coefficient = source["polynomial"][source_id - 1]["coefficient"]
        key = digest(json.dumps(coefficient, separators=(",", ":")).encode())
        meta = metadata[source_id]
        assert meta["source_id"] == [source_id] and meta["spectrum_key"] == key
        assert meta["configuration_status"] == audited[key]["status"] == "rationally feasible"
        assert audited[key]["source_id"] == [source_id]
        record_raw = (work / meta["record_file"]).read_bytes()
        assert digest(record_raw) == audited[key]["record_sha256"]
        record = json.loads(record_raw)
        assert record["complete"] and record["configuration"]["status"] == "rationally feasible"
        assert record["F_coefficient"] == coefficient and record["spectrum_key"] == key
        expected_root, expected_deck = ROOT_AND_DECK[source_id]
        assert len(record["deck"]) == record["deck_size"] == meta["deck_size"] == expected_deck
        f = ring(list(reversed(coefficient)))
        reduced = t * f
        factors = list(reduced.factor())
        simple = []
        for factor, multiplicity in factors:
            if factor.degree() == 1 and multiplicity == 1:
                eigenvalue = 11 - 2 * factor[0] / factor[1]
                if eigenvalue.denominator() == 1:
                    simple.append(int(eigenvalue))
        assert sorted(simple) == [expected_root] and f(-8) != 0
        assert not all(factor.degree() == 1 for factor, _ in factors)
        selected.append((source_id, (t + 8) * reduced.radical().monic(), simple, False))
        records[source_id] = record
        record_hash[meta["record_file"]] = digest(record_raw)
    assert sum(len(record["deck"]) for record in records.values()) == 5707
    # Independent exact polynomial reconstruction uses the original eigenvalue
    # variable and standard-library rational Euclidean division, without Sage.
    independent_profile = rebuild_profile(source, SELECTED)
    preparation_cpu = time.process_time() - PROCESS_STARTED_CPU
    completed = []
    verified = []
    interrupted = None
    stage = None
    screening_cpu = 0.0
    verification_cpu = 0.0
    try:
        for item in selected:
            source_id = item[0]
            stage = "rank-one screening"
            stamp = time.process_time()
            result = assess(item, records[source_id], t)
            add_primitive_odd_support(result)
            screening_cpu += time.process_time() - stamp
            result["record_file"] = metadata[source_id]["record_file"]
            result["record_sha256"] = record_hash[result["record_file"]]
            assert all(root["projector_value_mod_two_at_zero_one"] == [0, 0] for root in result["root"])
            stage = "independent exact verification"
            stamp = time.process_time()
            checked = audit_candidate(result, records[source_id], independent_profile[source_id])
            checked.update(audit_primitive_support(result))
            checked["complete"] = True
            verification_cpu += time.process_time() - stamp
            completed.append(result)
            verified.append(checked)
            print("verified", source_id, "branches", checked["joint_branch_count"],
                  "Farkas", checked["verified_farkas_count"],
                  "primal", checked["verified_rational_witness_count"],
                  "parity blocked", checked["primitive_parity_excluded_rational_branch_count"],
                  "excluded", checked["excluded"], flush=True)
    except BudgetExpired:
        interrupted = source_id
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    finished = [row["source_id"] for row in completed]
    excluded = [row["source_id"] for row in completed if row["excluded"]]
    square = [row["source_id"] for row in completed if row["excluded_by_square_class"]]
    parity = [row["source_id"] for row in completed if row["excluded_by_primitive_parity"]]
    retained = [row["source_id"] for row in completed if not row["excluded"]]
    assert set(square).isdisjoint(parity) and sorted(square + parity) == excluded
    assert excluded == [row["source_id"] for row in verified if row["excluded"]]
    assert all(digest((work / name).read_bytes()) == value for name, value in hashes.items())
    summary = {
        "scope": "Five simple-integer-root spectra among the eleven new ordinary rational survivors added after the frozen 1124/631 state; the six stated no-simple-integer-root spectra are deferred",
        "input_sha256": hashes, "input_record_sha256": record_hash,
        "new_ordinary_rational_source_id": new_rational,
        "previous_thirty_nine_source_id": old39, "previous_seventy_five_source_id": old75,
        "selected_source_id": SELECTED, "selected_count": 5,
        "selected_deletion_deck_total_size": 5707,
        "deferred_source_id": DEFERRED,
        "completed_source_id": finished, "completed_count": len(completed),
        "scope_complete": finished == SELECTED, "assessment_complete": finished == SELECTED,
        "all_completed_parent_branches_independently_verified": True,
        "unprocessed_source_id": [i for i in SELECTED if i not in finished],
        "interrupted_source_id": interrupted,
        "interrupted_stage": stage if interrupted is not None else None,
        "excluded_source_id": excluded, "new_excluded_source_id": excluded,
        "excluded_by_square_class_source_id": square,
        "new_excluded_by_primitive_parity_source_id": parity,
        "retained_source_id": retained,
        "completed_deletion_deck_total_size": sum(row["deletion_deck_size"] for row in completed),
        "preparation_cpu_seconds": preparation_cpu,
        "completed_screening_cpu_seconds": screening_cpu,
        "completed_independent_verification_cpu_seconds": verification_cpu,
        "measured_process_cpu_seconds_through_verification": time.process_time() - PROCESS_STARTED_CPU,
        "prior_inspection_and_snapshot_cpu_seconds": PRIOR_INSPECTION_AND_SNAPSHOT_CPU,
        "total_budget_cpu_seconds": TOTAL_BUDGET_CPU,
        "active_process_limit_cpu_seconds": ACTIVE_LIMIT_CPU,
        "single_core": True,
        "limitation": "This is a necessary count and projector test. Retained rational configurations establish neither integer counts nor Seidel matrix realizations; the 59-line existence problem remains open here.",
    }
    result_hash = exclusive_json(work / "spectral_rank_one_last.json", {**summary, "candidate": completed})
    counters = ["reconstructed_diagonal_count", "arithmetic_class_rejection_count", "joint_branch_count",
                "zero_trace_omitted_cartesian_branch_count", "verified_farkas_count",
                "verified_farkas_column_count", "verified_rational_witness_count",
                "fractional_rational_witness_count", "primitive_parity_checked_rational_branch_count",
                "primitive_parity_excluded_rational_branch_count", "retained_joint_class_count_after_primitive_parity"]
    audit_summary = {key: sum(row[key] for row in verified) for key in counters}
    audit_hash = exclusive_json(work / "spectral_rank_one_last_audit.json", {
        **summary, **audit_summary, "audit_complete": True,
        "audited_assessment_complete": finished == SELECTED,
        "independent_standard_library_mathematical_verifier": True,
        "verifier_function_imports_producer_sage_or_lp_solver": False,
        "artifact_sha256": {"spectral_rank_one_last.json": result_hash,
                            Path(__file__).name: hashes[Path(__file__).name]},
        "candidate": verified,
    })
    frozen = {name: hashes[name] for name in ["spectral_rank_one_last_manifest.json",
                                             "spectral_rank_one_last_source_audit.json", Path(__file__).name]}
    frozen.update({"spectral_rank_one_last.json": result_hash, "spectral_rank_one_last_audit.json": audit_hash})
    measured_cpu = time.process_time() - PROCESS_STARTED_CPU + PRIOR_INSPECTION_AND_SNAPSHOT_CPU
    assert measured_cpu < TOTAL_BUDGET_CPU
    exclusive_json(work / "spectral_rank_one_last_freeze.json", {
        "format": 1, "scope_complete": finished == SELECTED,
        "new_excluded_source_id": excluded, "artifact_sha256": frozen,
        "measured_total_cpu_seconds_through_output": measured_cpu,
        "total_budget_cpu_seconds": TOTAL_BUDGET_CPU,
        "new_file": sorted(list(frozen) + ["spectral_rank_one_last_freeze.json"]),
        "instruction": "Frozen after complete per-parent branch screening and independent exact certificate verification; do not mutate these artifacts.",
    })
    print(json.dumps({"scope_complete": finished == SELECTED, "new_excluded_source_id": excluded,
                      "retained_source_id": retained, "completed_count": len(completed),
                      **audit_summary, "measured_total_cpu_seconds_through_output": measured_cpu}, indent=2))


if __name__ == "__main__":
    previous_handler = signal.signal(signal.SIGPROF, expire)
    remaining = ACTIVE_LIMIT_CPU - (time.process_time() - PROCESS_STARTED_CPU)
    assert remaining > 0
    signal.setitimer(signal.ITIMER_PROF, remaining)
    try:
        main()
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, previous_handler)
