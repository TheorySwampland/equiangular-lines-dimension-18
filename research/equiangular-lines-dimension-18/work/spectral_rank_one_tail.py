"""One resumable CPU-bounded fragment on the remaining 75 extension spectra.

Only a fully assessed parent receives a durable record. A saved record can be
recovered even if execution stopped before its summary manifest was updated.
No earlier rank-one artifact or ordinary deletion record is changed.
"""

import time

PROCESS_STARTED_CPU = time.process_time()

import argparse
import hashlib
import json
import os
from pathlib import Path
import signal

from sage.all import QQ, PolynomialRing

from spectral_rank_one_general import assess, BudgetExpired, expire
from spectral_rank_one_extension import add_primitive_odd_support


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def atomic_json(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    raw = (json.dumps(value, indent=2) + "\n").encode()
    with temporary.open("wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    return digest(raw)


def metadata(record, filename, record_hash):
    candidate = record["candidate"]
    return {
        "source_id": candidate["source_id"],
        "complete": True,
        "record_file": filename,
        "record_sha256": record_hash,
        "ordinary_record_file": candidate["record_file"],
        "ordinary_record_sha256": candidate["record_sha256"],
        "simple_integer_eigenvalue": candidate["simple_integer_eigenvalue"],
        "distinct_eigenvalue_count": candidate["distinct_eigenvalue_count"],
        "deletion_deck_size": candidate["deletion_deck_size"],
        "joint_class_count": len(candidate["joint_class"]),
        "rationally_feasible_joint_class_count": len(candidate["rationally_feasible_joint_class_index"]),
        "primitive_parity_excluded_rational_branch_count": sum(branch["excluded"] for branch in candidate["primitive_odd_support_branch"]),
        "retained_joint_class_count_after_primitive_parity": len(candidate["retained_joint_class_index_after_primitive_parity"]),
        "excluded_by_square_class": candidate["excluded_by_square_class"],
        "excluded_by_primitive_parity": candidate["excluded_by_primitive_parity"],
        "excluded": candidate["excluded"],
        "elapsed_cpu_seconds": candidate["elapsed_cpu_seconds"],
    }


def main():
    work = Path(__file__).parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=298,
                        help="Total measured CPU budget for this invocation, at most 298 seconds")
    args = parser.parse_args()
    assert 0 < args.seconds <= 298
    output_path = work / "spectral_rank_one_tail.json"
    checkpoint = work / "spectral_rank_one_tail_checkpoint"
    checkpoint.mkdir(exist_ok=True)
    manifest_name = "spectral_rank_one_extension_manifest.json"
    audit_name = "spectral_rank_one_extension_source_audit.json"
    profile_name = "spectral_rank_one_extension_profile.json"
    baseline_name = "spectral_rank_one_extension.json"
    baseline_audit_name = "spectral_rank_one_extension_audit.json"
    names = [manifest_name, audit_name, profile_name, baseline_name, baseline_audit_name,
             "spectral_general_enum.json", "spectral_rank_one_general.py",
             "spectral_rank_one.py", "upper_spectrum.py", "spectral_rank_one_extension.py",
             "spectral_rank_one_extension_audit.py", "spectral_rank_one_tail.py"]
    raw = {name: (work / name).read_bytes() for name in names}
    input_hash = {name: digest(content) for name, content in raw.items()}
    expected = {
        manifest_name: "fcf968daf8f76d3ed58d91ebeba0ce1a1a561c146557f7ed39fdbf3a7e7c49a9",
        audit_name: "36a7f4f2749f9a6d8e8c18dbc6c42d368135a6596e50f5756d002f146cf235fe",
        profile_name: "88b94476f54ee7d9b52f823739405c52d101acc885093d7c98d024b78b296bbd",
        baseline_name: "76234afc24ca2964319626a9c9321ebf59a5d2fce1a7a16776b8a75f187ea62f",
        baseline_audit_name: "47863b1584b45c14b706a74891dffd49fde18789c0868b7db78b77070bdb660d",
        "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    }
    assert all(input_hash[name] == value for name, value in expected.items())
    source = json.loads(raw["spectral_general_enum.json"])
    manifest = json.loads(raw[manifest_name])
    source_audit = json.loads(raw[audit_name])
    profile = json.loads(raw[profile_name])
    baseline = json.loads(raw[baseline_name])
    baseline_audit = json.loads(raw[baseline_audit_name])
    assert manifest["completed_unique_count"] == 1124 and len(manifest["rationally_feasible_source_id"]) == 631
    assert source_audit["complete"] and source_audit["manifest_sha256"] == input_hash[manifest_name]
    assert source_audit["source_sha256"] == manifest["source_sha256"] == input_hash["spectral_general_enum.json"]
    assert source["complete"] and source["polynomial_count"] == 1718
    assert baseline_audit["audit_complete"] and not baseline_audit["audited_assessment_complete"]
    assert all(input_hash[name] == value for name, value in baseline_audit["artifact_sha256"].items())
    baseline_completed = baseline_audit["completed_source_id"]
    assert baseline_completed == [row["source_id"] for row in baseline["candidate"]]
    assert len(baseline_completed) == 39 and all(row["complete"] for row in baseline_audit["candidate"])
    initial_pending = baseline["unprocessed_source_id"]
    previous_deferred = baseline["deferred_odd_only_at_least_nine_distinct_source_id"]
    selected = initial_pending + previous_deferred
    assert len(initial_pending) == 16 and len(previous_deferred) == 59
    assert len(selected) == len(set(selected)) == 75 and set(selected).isdisjoint(baseline_completed)
    assert set(selected) | set(baseline_completed) == set(profile["subset"]["applicable"]["source_id"])
    profile_rows = {row["source_id"]: row for row in profile["candidate"]}
    ordinary_rows = {row["source_id"][0]: row for row in manifest["candidate"] if row["complete"]}
    ordinary_hash = {row["spectrum_key"]: row["record_sha256"] for row in source_audit["candidate"]}
    previous = json.loads(output_path.read_bytes()) if output_path.exists() else None
    previous_rows = {}
    fragment_history = []
    if previous is not None:
        assert previous["input_sha256"] == input_hash and previous["selected_source_id"] == selected
        previous_rows = {row["source_id"]: row for row in previous["candidate"]}
        fragment_history = previous["fragment"]
    completed = []
    recovered_unlisted = []
    for source_id in selected:
        filename = f"spectral_rank_one_tail_checkpoint/source-{source_id}.json"
        path = work / filename
        if not path.exists():
            assert source_id not in previous_rows
            continue
        record_raw = path.read_bytes()
        record_hash = digest(record_raw)
        record = json.loads(record_raw)
        assert record["format"] == 1 and record["complete"] and record["source_id"] == source_id
        assert record["input_sha256"] == input_hash
        assert record["candidate"]["source_id"] == source_id
        row = metadata(record, filename, record_hash)
        if source_id in previous_rows:
            assert row == previous_rows[source_id]
        else:
            recovered_unlisted.append(source_id)
        completed.append(row)
    assert [row["source_id"] for row in completed] == selected[:len(completed)]
    reused_ids = [row["source_id"] for row in completed]
    active_source_id = None
    active_started = None
    interrupted_id = None
    interrupted_seconds = None
    newly_completed = []
    new_record_cpu = 0.0
    fragment_start_preparation = time.process_time() - PROCESS_STARTED_CPU
    fragment = {
        "fragment_index": len(fragment_history) + 1,
        "complete": False,
        "stop_reason": "running",
        "budget_cpu_seconds": args.seconds,
        "preparation_cpu_seconds": fragment_start_preparation,
        "reused_complete_source_id": reused_ids,
        "recovered_complete_record_not_in_previous_manifest_source_id": recovered_unlisted,
        "new_completed_source_id": newly_completed,
        "interrupted_source_id": None,
        "interrupted_candidate_cpu_seconds": None,
    }
    fragment_history.append(fragment)

    def save_manifest(final=False):
        done = [row["source_id"] for row in completed]
        pending = selected[len(done):]
        square = sorted(row["source_id"] for row in completed if row["excluded_by_square_class"])
        parity = sorted(row["source_id"] for row in completed if row["excluded_by_primitive_parity"])
        excluded = sorted(row["source_id"] for row in completed if row["excluded"])
        assert set(square).isdisjoint(parity) and set(excluded) == set(square) | set(parity)
        fragment["elapsed_cpu_seconds"] = time.process_time() - PROCESS_STARTED_CPU
        fragment["new_complete_candidate_cpu_seconds"] = new_record_cpu
        fragment["new_completed_count"] = len(newly_completed)
        fragment["pending_source_id"] = pending
        result = {
            "format": 1,
            "scope": "Remaining 75 applicable spectra in the frozen 1124/631 extension scope: the earlier sixteen pending spectra followed by the earlier fifty-nine deferred odd-only spectra; one CPU-bounded invocation with complete per-parent checkpoints",
            "input_sha256": input_hash,
            "baseline_completed_source_id": baseline_completed,
            "baseline_completed_count": 39,
            "baseline_excluded_source_id": baseline["excluded_source_id"],
            "selected_source_id": selected,
            "selected_count": 75,
            "initial_sixteen_pending_source_id": initial_pending,
            "previous_fifty_nine_deferred_source_id": previous_deferred,
            "selected_deletion_deck_total_size": sum(profile_rows[index]["deletion_deck_size"] for index in selected),
            "completed_source_id": done,
            "completed_count": len(done),
            "completed_deletion_deck_total_size": sum(row["deletion_deck_size"] for row in completed),
            "assessment_complete": not pending,
            "pending_source_id": pending,
            "unprocessed_source_id": pending,
            "interrupted_source_id": interrupted_id,
            "excluded_by_square_class_source_id": square,
            "new_excluded_by_primitive_parity_source_id": parity,
            "excluded_source_id": excluded,
            "new_excluded_source_id": excluded,
            "retained_source_id": sorted(row["source_id"] for row in completed if not row["excluded"]),
            "joint_class_count": sum(row["joint_class_count"] for row in completed),
            "rationally_feasible_joint_class_count": sum(row["rationally_feasible_joint_class_count"] for row in completed),
            "primitive_parity_excluded_rational_branch_count": sum(row["primitive_parity_excluded_rational_branch_count"] for row in completed),
            "retained_joint_class_count_after_primitive_parity": sum(row["retained_joint_class_count_after_primitive_parity"] for row in completed),
            "candidate": completed,
            "fragment": fragment_history,
            "last_fragment_complete": final,
            "cumulative_complete_candidate_cpu_seconds": sum(row["elapsed_cpu_seconds"] for row in completed),
            "limitation": "Only complete per-parent records provide conclusions. Pending spectra have no tail conclusion, and rationally retained branches do not establish integer counts or Seidel realizations. Earlier thirty-nine records are only a disjoint audited coverage baseline.",
        }
        atomic_json(output_path, result)
        return result

    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    save_manifest()
    old_handler = signal.signal(signal.SIGPROF, expire)
    remaining = args.seconds - (time.process_time() - PROCESS_STARTED_CPU)
    signal.setitimer(signal.ITIMER_PROF, max(remaining, 0.001))
    try:
        for source_id in selected[len(completed):]:
            active_source_id = source_id
            active_started = time.process_time()
            row = profile_rows[source_id]
            ordinary = ordinary_rows[source_id]
            ordinary_raw = (work / ordinary["record_file"]).read_bytes()
            ordinary_digest = digest(ordinary_raw)
            assert ordinary_digest == ordinary_hash[ordinary["spectrum_key"]] == row["expected_record_sha256_from_frozen_audit"]
            assert ordinary["record_file"] == row["record_file"]
            ordinary_record = json.loads(ordinary_raw)
            assert ordinary_record["complete"] and ordinary_record["configuration"]["status"] == "rationally feasible"
            assert ordinary_record["F_coefficient"] == source["polynomial"][source_id - 1]["coefficient"]
            f = ring(list(reversed(ordinary_record["F_coefficient"])))
            reduced = t * f
            factors = list(reduced.factor())
            simple = []
            for factor, multiplicity in factors:
                if factor.degree() == 1 and multiplicity == 1:
                    eigenvalue = 11 - 2 * factor[0] / factor[1]
                    if eigenvalue.denominator() == 1:
                        simple.append(int(eigenvalue))
            simple.sort(key=lambda value: (value % 2, value))
            assert sorted(simple) == row["simple_integer_eigenvalue"]
            assert simple and all(value % 2 for value in simple)
            minimal_normalized = (t + 8) * reduced.radical().monic()
            assert f(-8) != 0 and minimal_normalized.degree() == row["distinct_eigenvalue_count"]
            assert not all(factor.degree() == 1 for factor, _ in factors)
            candidate = assess((source_id, minimal_normalized, simple, False), ordinary_record, t)
            add_primitive_odd_support(candidate)
            candidate["record_file"] = ordinary["record_file"]
            candidate["record_sha256"] = ordinary_digest
            candidate["root_class"] = row["root_class"]
            candidate["distinct_eigenvalue_count"] = row["distinct_eigenvalue_count"]
            candidate["elapsed_cpu_seconds"] = time.process_time() - active_started
            record = {"format": 1, "complete": True, "source_id": source_id,
                      "input_sha256": input_hash, "candidate": candidate}
            filename = f"spectral_rank_one_tail_checkpoint/source-{source_id}.json"
            path = work / filename
            # Defer budget delivery through the short record-and-manifest commit.
            # A crash after the record rename is recoverable by the scan above.
            previous_mask = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGPROF})
            try:
                assert not path.exists()
                record_hash = atomic_json(path, record)
                completed.append(metadata(record, filename, record_hash))
                newly_completed.append(source_id)
                new_record_cpu += candidate["elapsed_cpu_seconds"]
                active_source_id = None
                active_started = None
                save_manifest()
            finally:
                signal.pthread_sigmask(signal.SIG_SETMASK, previous_mask)
            print("tail completed", len(completed), "/75 source", source_id,
                  "classes", len(candidate["joint_class"]),
                  "LP feasible", len(candidate["rationally_feasible_joint_class_index"]),
                  "parity retained", len(candidate["retained_joint_class_index_after_primitive_parity"]),
                  "CPU", round(candidate["elapsed_cpu_seconds"], 4), flush=True)
    except BudgetExpired:
        interrupted_id = active_source_id
        interrupted_seconds = time.process_time() - active_started if active_started is not None else None
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_handler)
    fragment["complete"] = True
    fragment["stop_reason"] = "all selected spectra complete" if len(completed) == len(selected) else "CPU budget reached"
    fragment["interrupted_source_id"] = interrupted_id
    fragment["interrupted_candidate_cpu_seconds"] = interrupted_seconds
    result = save_manifest(final=True)
    print(json.dumps({key: result[key] for key in (
        "selected_count", "completed_count", "assessment_complete", "pending_source_id",
        "interrupted_source_id", "excluded_by_square_class_source_id",
        "new_excluded_by_primitive_parity_source_id", "excluded_source_id",
        "joint_class_count", "rationally_feasible_joint_class_count",
        "primitive_parity_excluded_rational_branch_count",
        "retained_joint_class_count_after_primitive_parity", "fragment")}, indent=2))


if __name__ == "__main__":
    main()
