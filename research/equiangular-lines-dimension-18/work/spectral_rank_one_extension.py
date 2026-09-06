"""Bounded rank-one screening of 55 newly rationally feasible spectra.

The ten simple-even-root spectra precede the 45 odd-only spectra with eight
distinct eigenvalues. All source records belong to a frozen 1124-record state.
Square-class certificates and primitive-odd-support certificates are separate.
"""

import argparse
import hashlib
import json
from pathlib import Path
import signal
import time

from sage.all import QQ, PolynomialRing

from spectral_rank_one_general import assess, BudgetExpired, expire


def valuation_two(value):
    assert type(value) is int and value > 0
    return (value & -value).bit_length() - 1


def add_primitive_odd_support(candidate):
    candidate["excluded_by_square_class"] = candidate["excluded"]
    branches = []
    retained = []
    for index in candidate["rationally_feasible_joint_class_index"]:
        group = candidate["joint_class"][index]
        support = []
        for root in candidate["root"]:
            if root["eigenvalue"] % 2 == 0:
                continue
            trace_valuation = valuation_two(root["positive_rank_one_trace"])
            low = [i for i in group["allowed_deletion_index"]
                   if root["diagonal"][i] > 0
                   and valuation_two(root["diagonal"][i]) < trace_valuation]
            support.append({"eigenvalue": root["eigenvalue"],
                            "trace_valuation_two": trace_valuation,
                            "low_valuation_deletion_index": low})
        blocked = any(not root["low_valuation_deletion_index"] for root in support)
        branches.append({"joint_class_index": index, "root_support": support,
                         "excluded": blocked})
        if not blocked:
            retained.append(index)
    candidate["primitive_odd_support_branch"] = branches
    candidate["retained_joint_class_index_after_primitive_parity"] = retained
    candidate["excluded_by_primitive_parity"] = bool(branches) and not retained
    candidate["excluded"] = not retained


def main():
    work = Path(__file__).parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=58)
    parser.add_argument("--output", type=Path, default=work / "spectral_rank_one_extension.json")
    args = parser.parse_args()
    assert 0 < args.seconds <= 58
    preparation_started = time.process_time()
    manifest_name = "spectral_rank_one_extension_manifest.json"
    audit_name = "spectral_rank_one_extension_source_audit.json"
    profile_name = "spectral_rank_one_extension_profile.json"
    names = [manifest_name, audit_name, profile_name, "spectral_general_enum.json",
             "spectral_rank_one_general.py", "spectral_rank_one.py", "upper_spectrum.py",
             "spectral_rank_one_odd_parity.py"]
    raw = {name: (work / name).read_bytes() for name in names}
    expected = {
        manifest_name: "fcf968daf8f76d3ed58d91ebeba0ce1a1a561c146557f7ed39fdbf3a7e7c49a9",
        audit_name: "36a7f4f2749f9a6d8e8c18dbc6c42d368135a6596e50f5756d002f146cf235fe",
        profile_name: "88b94476f54ee7d9b52f823739405c52d101acc885093d7c98d024b78b296bbd",
        "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    }
    for name, digest in expected.items():
        assert hashlib.sha256(raw[name]).hexdigest() == digest
    source = json.loads(raw["spectral_general_enum.json"])
    manifest = json.loads(raw[manifest_name])
    audit = json.loads(raw[audit_name])
    profile = json.loads(raw[profile_name])
    assert source["complete"] and source["polynomial_count"] == 1718
    assert manifest["completed_unique_count"] == 1124 and len(manifest["rationally_feasible_source_id"]) == 631
    assert audit["complete"] and audit["manifest_sha256"] == expected[manifest_name]
    assert audit["source_sha256"] == manifest["source_sha256"] == expected["spectral_general_enum.json"]
    assert profile["classification_complete"] and not profile["rank_one_screening_started"]
    assert all(profile["input_sha256"][name] == expected[name]
               for name in (manifest_name, audit_name, "spectral_general_enum.json"))
    record_manifest = {entry["source_id"][0]: entry for entry in manifest["candidate"] if entry["complete"]}
    record_hash = {entry["spectrum_key"]: entry["record_sha256"] for entry in audit["candidate"]}
    profile_candidate = {entry["source_id"]: entry for entry in profile["candidate"]}
    even = profile["subset"]["simple_even_integer"]["source_id"]
    odd = profile["subset"]["odd_only_eight_distinct"]["source_id"]
    assert len(even) == 10 and len(odd) == 45 and set(even).isdisjoint(odd)
    selected_id = even + odd
    assert len(set(selected_id)) == 55
    assert sum(profile_candidate[index]["deletion_deck_size"] for index in selected_id) == 66532
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    selected = []
    for source_id in selected_id:
        row = profile_candidate[source_id]
        f = ring(list(reversed(source["polynomial"][source_id - 1]["coefficient"])))
        reduced = t * f
        factors = list(reduced.factor())
        simple = []
        for factor, multiplicity in factors:
            if factor.degree() == 1 and multiplicity == 1:
                eigenvalue = 11 - 2 * factor[0] / factor[1]
                if eigenvalue.denominator() == 1:
                    simple.append(int(eigenvalue))
        assert sorted(simple) == row["simple_integer_eigenvalue"]
        assert not all(factor.degree() == 1 for factor, _ in factors)
        assert any(value % 2 == 0 for value in simple) == (source_id in even)
        assert f(-8) != 0
        minimal_normalized = (t + 8) * reduced.radical().monic()
        assert minimal_normalized.degree() == row["distinct_eigenvalue_count"]
        assert source_id in even or minimal_normalized.degree() == 8
        simple.sort(key=lambda value: (value % 2, value))
        selected.append((source_id, minimal_normalized, simple, False))
    preparation_seconds = time.process_time() - preparation_started
    completed = []
    input_record_hash = {}
    interrupted_id = None
    interrupted_seconds = None
    started = time.process_time()
    old_handler = signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, args.seconds)
    try:
        for item in selected:
            candidate_started = time.process_time()
            source_id = item[0]
            meta = record_manifest[source_id]
            row = profile_candidate[source_id]
            record_raw = (work / meta["record_file"]).read_bytes()
            digest = hashlib.sha256(record_raw).hexdigest()
            assert digest == record_hash[meta["spectrum_key"]] == row["expected_record_sha256_from_frozen_audit"]
            assert meta["record_file"] == row["record_file"]
            record = json.loads(record_raw)
            assert record["complete"] and record["configuration"]["status"] == "rationally feasible"
            assert record["F_coefficient"] == source["polynomial"][source_id - 1]["coefficient"]
            assert len(record["deck"]) == row["deletion_deck_size"]
            result = assess(item, record, t)
            add_primitive_odd_support(result)
            result["record_file"] = meta["record_file"]
            result["record_sha256"] = digest
            result["root_class"] = row["root_class"]
            result["distinct_eigenvalue_count"] = row["distinct_eigenvalue_count"]
            result["elapsed_cpu_seconds"] = time.process_time() - candidate_started
            input_record_hash[meta["record_file"]] = digest
            completed.append(result)
            print("completed", len(completed), "source", source_id,
                  "classes", len(result["joint_class"]),
                  "LP feasible", len(result["rationally_feasible_joint_class_index"]),
                  "parity retained", len(result["retained_joint_class_index_after_primitive_parity"]),
                  "CPU", round(result["elapsed_cpu_seconds"], 4), flush=True)
    except BudgetExpired:
        interrupted_id = source_id
        interrupted_seconds = time.process_time() - candidate_started
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_handler)
    screening_seconds = time.process_time() - started
    completed_id = {entry["source_id"] for entry in completed}
    excluded = sorted(entry["source_id"] for entry in completed if entry["excluded"])
    square_excluded = sorted(entry["source_id"] for entry in completed if entry["excluded_by_square_class"])
    parity_excluded = sorted(entry["source_id"] for entry in completed if entry["excluded_by_primitive_parity"])
    assert set(square_excluded).isdisjoint(parity_excluded)
    assert set(excluded) == set(square_excluded) | set(parity_excluded)
    result = {
        "scope": "First bounded extension block: all 10 newly rational spectra with a simple even integer root, then all 45 newly rational odd-only spectra with eight distinct eigenvalues, from the frozen 1124/631 snapshot",
        "input_sha256": {name: hashlib.sha256(content).hexdigest() for name, content in raw.items()},
        "input_record_sha256": input_record_hash,
        "selected_source_id": selected_id,
        "selected_even_source_id": even,
        "selected_odd_only_eight_distinct_source_id": odd,
        "selected_count": 55,
        "selected_deletion_deck_total_size": 66532,
        "completed_count": len(completed),
        "completed_deletion_deck_total_size": sum(row["deletion_deck_size"] for row in completed),
        "assessment_complete": len(completed) == len(selected),
        "interrupted_source_id": interrupted_id,
        "interrupted_candidate_cpu_seconds": interrupted_seconds,
        "unprocessed_source_id": [index for index in selected_id if index not in completed_id],
        "deferred_odd_only_at_least_nine_distinct_source_id": profile["subset"]["odd_only_at_least_nine_distinct"]["source_id"],
        "excluded_source_id": excluded,
        "excluded_by_square_class_source_id": square_excluded,
        "new_excluded_by_primitive_parity_source_id": parity_excluded,
        "new_excluded_source_id": excluded,
        "retained_source_id": sorted(row["source_id"] for row in completed if not row["excluded"]),
        "joint_class_count": sum(len(row["joint_class"]) for row in completed),
        "rationally_feasible_joint_class_count": sum(len(row["rationally_feasible_joint_class_index"]) for row in completed),
        "primitive_parity_excluded_rational_branch_count": sum(branch["excluded"] for row in completed for branch in row["primitive_odd_support_branch"]),
        "retained_joint_class_count_after_primitive_parity": sum(len(row["retained_joint_class_index_after_primitive_parity"]) for row in completed),
        "uses_even_eigenvalue_odd_square_norm_condition": True,
        "uses_additional_primitive_eigenvector_parity_condition": True,
        "candidate": completed,
        "preparation_cpu_seconds": preparation_seconds,
        "elapsed_cpu_seconds": screening_seconds,
        "total_measured_cpu_seconds": time.process_time() - preparation_started,
        "budget_cpu_seconds": args.seconds,
        "limitation": "Only this frozen 55-spectrum block is assessed. The other 59 applicable odd-only extension spectra are deferred; any interrupted candidate is unprocessed. Retained rational configurations need not be integer counts or Seidel realizations.",
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("candidate", "input_record_sha256", "retained_source_id",
                                     "selected_source_id", "selected_even_source_id",
                                     "selected_odd_only_eight_distinct_source_id",
                                     "deferred_odd_only_at_least_nine_distinct_source_id")}, indent=2))


if __name__ == "__main__":
    main()
