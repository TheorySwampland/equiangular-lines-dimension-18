"""Exact bounded square-class screening of 137 odd-simple-root spectra.

This reuses the frozen general rank-one implementation, but verifies that
every projector is zero modulo two and applies no odd-square norm condition.
"""

import argparse
import hashlib
import json
from pathlib import Path
import signal
import time

from sage.all import QQ, PolynomialRing

from spectral_rank_one_general import assess, BudgetExpired, expire


def main():
    work = Path(__file__).parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=58)
    parser.add_argument("--output", type=Path, default=work / "spectral_rank_one_odd.json")
    args = parser.parse_args()
    assert 0 < args.seconds <= 60
    manifest_name = "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594.json"
    audit_name = "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594-audit.json"
    names = [manifest_name, audit_name, "spectral_general_enum.json",
             "spectral_rank_one_general.json", "spectral_rank_one_general.py"]
    raw = {name: (work / name).read_bytes() for name in names}
    source = json.loads(raw["spectral_general_enum.json"])
    manifest = json.loads(raw[manifest_name])
    audit = json.loads(raw[audit_name])
    previous = json.loads(raw["spectral_rank_one_general.json"])
    assert source["complete"] and source["polynomial_count"] == 1718
    assert manifest["completed_unique_count"] == 594 and len(manifest["rationally_feasible_source_id"]) == 399
    assert audit["complete"] and audit["manifest_sha256"] == hashlib.sha256(raw[manifest_name]).hexdigest()
    assert audit["source_sha256"] == manifest["source_sha256"] == hashlib.sha256(raw["spectral_general_enum.json"]).hexdigest()
    assert previous["assessment_complete"] and previous["completed_count"] == 33
    record_manifest = {entry["source_id"][0]: entry for entry in manifest["candidate"] if entry["complete"]}
    record_hash = {entry["spectrum_key"]: entry["record_sha256"] for entry in audit["candidate"]}
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    selected = []
    for source_id in manifest["rationally_feasible_source_id"]:
        f = ring(list(reversed(source["polynomial"][source_id - 1]["coefficient"])))
        reduced = t * f
        factors = list(reduced.factor())
        simple = []
        for factor, multiplicity in factors:
            if factor.degree() == 1 and multiplicity == 1:
                eigenvalue = 11 - 2 * factor[0] / factor[1]
                if eigenvalue.denominator() == 1:
                    simple.append(int(eigenvalue))
        if not simple or any(value % 2 == 0 for value in simple):
            continue
        assert f(-8) != 0
        minimal_normalized = (t + 8) * reduced.radical().monic()
        selected.append((source_id, minimal_normalized, sorted(simple),
                         all(factor.degree() == 1 for factor, _ in factors)))
    assert len(selected) == 137 and all(not item[3] for item in selected)
    assert set(item[0] for item in selected).isdisjoint(previous["selected_source_id"])
    selected.sort(key=lambda item: item[0])
    completed = []
    input_record_hash = {}
    interrupted_id = None
    started = time.process_time()
    old_handler = signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, args.seconds)
    try:
        for item in selected:
            source_id = item[0]
            meta = record_manifest[source_id]
            record_raw = (work / meta["record_file"]).read_bytes()
            digest = hashlib.sha256(record_raw).hexdigest()
            assert digest == record_hash[meta["spectrum_key"]]
            record = json.loads(record_raw)
            assert record["complete"] and record["configuration"]["status"] == "rationally feasible"
            assert record["F_coefficient"] == source["polynomial"][source_id - 1]["coefficient"]
            result = assess(item, record, t)
            assert all(root["projector_value_mod_two_at_zero_one"] == [0, 0]
                       and not root["projector_matrix_mod_two_is_J"] for root in result["root"])
            assert all(status["discard_reason"] in (None, "square class does not divide the rank-one trace")
                       for root in result["root"] for status in root["class_status"])
            result["record_file"] = meta["record_file"]
            result["record_sha256"] = digest
            input_record_hash[meta["record_file"]] = digest
            completed.append(result)
            if result["excluded"] or len(completed) % 10 == 0:
                print("completed", len(completed), "source", source_id, "classes", len(result["joint_class"]),
                      "feasible", len(result["rationally_feasible_joint_class_index"]), flush=True)
    except BudgetExpired:
        interrupted_id = source_id
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_handler)
    excluded = [entry["source_id"] for entry in completed if entry["excluded"]]
    known = set(previous["excluded_source_id"])
    assert known.isdisjoint(excluded)
    result = {
        "scope": "Joint simple-integer-eigenvalue square-class tests on all 137 spectra having at least one simple odd integer eigenvalue and no simple even integer eigenvalue in the fixed 399 ordinary rational survivors",
        "input_sha256": {name: hashlib.sha256(content).hexdigest() for name, content in raw.items()},
        "input_record_sha256": input_record_hash,
        "selected_source_id": [item[0] for item in selected],
        "selected_count": 137,
        "completed_count": len(completed),
        "assessment_complete": len(completed) == len(selected),
        "interrupted_source_id": interrupted_id,
        "unprocessed_source_id": [item[0] for item in selected if item[0] not in {entry["source_id"] for entry in completed}],
        "excluded_source_id": excluded,
        "previous_rank_one_excluded_source_id": sorted(known),
        "new_excluded_source_id": excluded,
        "retained_source_id": [entry["source_id"] for entry in completed if not entry["excluded"]],
        "uses_even_eigenvalue_odd_square_norm_condition": False,
        "uses_additional_primitive_eigenvector_parity_condition": False,
        "candidate": completed,
        "elapsed_cpu_seconds": time.process_time() - started,
        "budget_cpu_seconds": args.seconds,
        "limitation": "Only the frozen 137-spectrum subclass is assessed; retained rational configurations need not be integer counts or Seidel realizations",
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("candidate", "input_record_sha256", "selected_source_id", "retained_source_id")}, indent=2))


if __name__ == "__main__":
    main()
