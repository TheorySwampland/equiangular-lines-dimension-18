"""Resume exact deletion checks from a frozen spectrum enumeration.

Each complete deck and certificate is written atomically to a coefficient-keyed
record.  The compact manifest is also atomic and can always be rebuilt from
those records.  An interrupted parent is never accepted as complete.
"""

import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime, timezone
import fcntl
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import signal
import time

from sage.all import QQ, PolynomialRing

from sixty_deck_second import enumerate_children


DEFAULT_SOURCE = "spectral_general_enum.json"
DEFAULT_SOURCE_SHA256 = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
SEED_NAME = "spectral_general_deletion_result.json"
SEED_SHA256 = "296bdcbe9678699d2599064d289c87aee9eb9909a013649af825ff5c3f72fff8"
ENDPOINT_NAME = "local_graph_endpoint_deletion.json"
ENDPOINT_SHA256 = "da7e867348e9a45f9d2c3d985ef0acb16b0f79639dccc985fc33ff247276b75b"
MANIFEST_NAME = "spectral_deletion_resume.json"
RECORD_DIRECTORY = "spectral_deletion_resume_record"
CHECKPOINT_DIRECTORY = "spectral_deletion_resume_checkpoint"


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired


def spectrum_key(coefficient):
    canonical = json.dumps(coefficient, separators=(",", ":")).encode()
    return hashlib.sha256(canonical).hexdigest()


def atomic_json(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w") as handle:
        json.dump(value, handle, separators=(",", ":"))
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)


def archive_bytes(path, raw):
    """Keep the exact old checkpoint; never rewrite an existing archive."""
    if path.exists():
        assert path.read_bytes() == raw
        return
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("wb") as handle:
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)


def descending(polynomial):
    return [polynomial[index] for index in range(polynomial.degree(), -1, -1)]


def read_hashed(path, expected):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected, f"Source digest changed: {path}"
    return json.loads(raw)


def validate_record(record, detail):
    """Check saved static evidence, never rerun an already complete search."""
    assert record["complete"] is True
    assert record["spectrum_key"] == detail["spectrum_key"]
    assert record["F_coefficient"] == detail["F_coefficient"]
    assert spectrum_key(record["F_coefficient"]) == detail["spectrum_key"]
    assert record["distinct_eigenvalue_count"] == detail["distinct_eigenvalue_count"]
    assert record["eleven_multiplicity"] == detail["eleven_multiplicity"]
    parent = detail["parent"]
    forced = parent.gcd(parent.derivative())
    squarefree = parent // forced
    assert descending(squarefree) == list(map(QQ, record["squarefree"]))
    assert all(value.denominator() == 1 for value in forced)
    target_polynomial, remainder = parent.derivative().quo_rem(forced)
    assert remainder == 0
    assert descending(target_polynomial) == list(map(QQ, record["target"]))
    degree = int(squarefree.degree()) - 1
    initial = [
        QQ(1), squarefree[degree] - QQ(11) / 2,
        squarefree[degree - 1] - QQ(11) * squarefree[degree] / 2 + QQ(179) / 4,
    ]
    assert initial == record["initial"]
    deck = record["deck"]
    assert len(deck) == record["deck_size"] == len({tuple(child) for child in deck})
    assert all(
        len(child) == degree + 1 and child[:3] == record["initial"]
        and all(type(value) is int for value in child)
        for child in deck
    )
    target = list(map(Fraction, record["target"]))
    assert target[0] == 59
    configuration = record["configuration"]
    status = configuration["status"]
    if status == "infeasible":
        certificate = configuration["certificate"]
        assert len(certificate) == len(target)
        assert all(type(value) is int for value in certificate)
        assert all(sum(a * b for a, b in zip(certificate, child)) >= 0 for child in deck)
        margin = sum(a * b for a, b in zip(certificate, target))
        assert margin == Fraction(configuration["margin"]) < 0
    elif status == "rationally feasible":
        witness = [(index, Fraction(value)) for index, value in configuration["witness"]]
        assert len(witness) == len({index for index, _ in witness})
        assert all(0 <= index < len(deck) and value >= 0 for index, value in witness)
        assert all(
            sum(value * deck[index][column] for index, value in witness) == expected
            for column, expected in enumerate(target)
        )
        assert sum(value for _, value in witness) == 59
    else:
        assert status == "empty deck" and not deck


def prepare(source):
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    by_key = {}
    for identifier, source_record in enumerate(source["polynomial"], 1):
        coefficient = source_record["coefficient"]
        assert all(type(value) is int for value in coefficient)
        assert len(coefficient) == 18 and coefficient[:3] == [2, -7, -4]
        key = spectrum_key(coefficient)
        if key in by_key:
            assert by_key[key]["F_coefficient"] == coefficient
            by_key[key]["source_id"].append(identifier)
            continue
        residual = ring(list(reversed(coefficient)))
        parent = (t + 8) ** 41 * t * residual / 2
        assert parent.is_monic() and parent.degree() == 59
        assert parent[58] == QQ(649) / 2
        assert parent[58] ** 2 - 2 * parent[57] == QQ(10561) / 4
        forced = parent.gcd(parent.derivative())
        squarefree = parent // forced
        assert all(value.denominator() == 1 for value in forced)
        eleven_multiplicity = int(parent.valuation(t))
        assert eleven_multiplicity == source_record["zero_multiplicity"] + 1
        by_key[key] = {
            "spectrum_key": key,
            "source_id": [identifier],
            "F_coefficient": coefficient,
            "distinct_eigenvalue_count": int(squarefree.degree()),
            "eleven_multiplicity": eleven_multiplicity,
            "parent": parent,
        }
    assert source["polynomial_count"] == len(source["polynomial"])
    return sorted(by_key.values(), key=lambda row: (
        row["distinct_eigenvalue_count"], row["source_id"][0], row["spectrum_key"]
    ))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=300)
    parser.add_argument("--source", default=DEFAULT_SOURCE)
    parser.add_argument("--source-sha256", default=DEFAULT_SOURCE_SHA256)
    parser.add_argument("--initialize-only", action="store_true")
    args = parser.parse_args()
    assert 0 < args.seconds <= 300
    work = Path(__file__).parent
    source_path = work / args.source
    source = read_hashed(source_path, args.source_sha256)
    seed = read_hashed(work / SEED_NAME, SEED_SHA256)
    endpoint = read_hashed(work / ENDPOINT_NAME, ENDPOINT_SHA256)
    assert seed["completed_count"] == len(seed["candidate"]) == 235
    assert all(row["complete"] is True for row in seed["candidate"])
    assert type(source["complete"]) is bool
    if source["complete"]:
        assert not source.get("frontier"), "A complete source cannot retain an enumeration frontier"
    assert endpoint["complete"] is True
    record_directory = work / RECORD_DIRECTORY
    record_directory.mkdir(exist_ok=True)
    # Separate processes must not write the same checkpoint simultaneously.
    lock_handle = (record_directory / ".writer.lock").open("a")
    fcntl.flock(lock_handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    manifest_path = work / MANIFEST_NAME
    previous = None
    previous_run = None
    previous_total_seconds = 0.0
    source_history = []
    prior_run_checkpoint = None
    if manifest_path.exists():
        previous_raw = manifest_path.read_bytes()
        previous = json.loads(previous_raw)
        previous_run = previous.get("last_run")
        previous_total_seconds = previous.get("cumulative_extension_seconds", 0.0)
        source_history = deepcopy(previous.get("source_history", []))
        prior_run_checkpoint = deepcopy(previous.get("prior_run_checkpoint"))
        source_changed = previous["source_sha256"] != args.source_sha256
        if source_changed or not args.initialize_only:
            archive_directory = work / CHECKPOINT_DIRECTORY
            archive_directory.mkdir(exist_ok=True)
            stem = f"source-{previous['source_sha256'][:12]}-{previous['completed_unique_count']}"
            archive_path = archive_directory / (stem + ".json")
            # A run that completes no new parent can still change its manifest.
            # Preserve both states instead of overwriting a same-count archive.
            if archive_path.exists() and archive_path.read_bytes() != previous_raw:
                stem += "-" + hashlib.sha256(previous_raw).hexdigest()[:12]
                archive_path = archive_directory / (stem + ".json")
            archive_bytes(archive_path, previous_raw)
            historical = {
                "source_file": previous["source_file"],
                "source_sha256": previous["source_sha256"],
                "source_full_spectrum_coverage": previous.get(
                    "source_full_spectrum_coverage", previous["source_snapshot_complete"]
                ),
                "input_candidate_count": previous["input_candidate_count"],
                "completed_unique_count": previous["completed_unique_count"],
                "manifest_archive": str(archive_path.relative_to(work)),
                "manifest_sha256": hashlib.sha256(previous_raw).hexdigest(),
            }
            audit_path = work / "spectral_deletion_resume_audit.json"
            if audit_path.exists():
                audit_raw = audit_path.read_bytes()
                audit = json.loads(audit_raw)
                if audit.get("manifest_sha256") == historical["manifest_sha256"]:
                    audit_archive = archive_directory / (stem + "-audit.json")
                    if audit_archive.exists() and audit_archive.read_bytes() != audit_raw:
                        audit_digest = hashlib.sha256(audit_raw).hexdigest()[:12]
                        audit_archive = archive_directory / (stem + "-audit-" + audit_digest + ".json")
                    archive_bytes(audit_archive, audit_raw)
                    historical["audit_archive"] = str(audit_archive.relative_to(work))
                    historical["audit_sha256"] = hashlib.sha256(audit_raw).hexdigest()
            if source_changed:
                source_history.append(historical)
            if not args.initialize_only:
                prior_run_checkpoint = historical
    order = prepare(source)
    by_key = {row["spectrum_key"]: row for row in order}
    assert len(order) == len(by_key)
    seed_by_key = {}
    for old in seed["candidate"]:
        key = spectrum_key(old["F_coefficient"])
        assert key not in seed_by_key
        assert key in by_key, "A complete seed spectrum is absent from the frozen input"
        seed_by_key[key] = old
    completed = {}
    migration = []
    existing_count = 0
    imported_now = 0
    seed_imported_now = 0
    endpoint_imported_now = 0
    for detail in order:
        key = detail["spectrum_key"]
        path = record_directory / (key + ".json")
        if path.exists():
            record = json.loads(path.read_text())
            validate_record(record, detail)
            completed[key] = record
            existing_count += 1
        elif key in seed_by_key:
            old = seed_by_key[key]
            record = deepcopy(old)
            record.pop("source_id")
            record["spectrum_key"] = key
            record["origin"] = {
                "kind": "imported_complete",
                "source_file": SEED_NAME,
                "source_sha256": SEED_SHA256,
                "original_source_id": old["source_id"],
            }
            validate_record(record, detail)
            atomic_json(path, record)
            completed[key] = record
            imported_now += 1
            seed_imported_now += 1
        if key in seed_by_key:
            migration.append({
                "spectrum_key": key,
                "original_source_id": seed_by_key[key]["source_id"],
                "current_source_id": detail["source_id"],
            })
    assert len(migration) == 235
    endpoint_migration = []
    endpoint_skipped = []
    for position, external in enumerate(endpoint["candidate"], 1):
        key = spectrum_key(external["F_coefficient"])
        assert key in by_key
        # Only the ordinary 59-deletion configuration is unconditional.
        # In particular remaining_54_configuration is never imported.
        if external["configuration"]["status"] != "infeasible":
            endpoint_skipped.append({
                "spectrum_key": key,
                "source_candidate_index": position,
                "original_source_id": external["previous_snapshot_id"],
                "ordinary_configuration_status": external["configuration"]["status"],
            })
            continue
        detail = by_key[key]
        record = {
            name: deepcopy(external[name]) for name in (
                "complete", "squarefree", "initial", "node_count", "deck_size",
                "deck", "target", "configuration", "F_coefficient"
            )
        }
        record.update({
            "spectrum_key": key,
            "distinct_eigenvalue_count": detail["distinct_eigenvalue_count"],
            "eleven_multiplicity": detail["eleven_multiplicity"],
            "origin": {
                "kind": "imported_unconditional_complete",
                "source_file": ENDPOINT_NAME,
                "source_sha256": ENDPOINT_SHA256,
                "source_candidate_index": position,
                "original_source_id": external["previous_snapshot_id"],
                "configuration_field": "configuration",
            },
        })
        validate_record(record, detail)
        already_complete = key in completed
        if already_complete:
            assert completed[key]["configuration"]["status"] == "infeasible"
            assert completed[key]["deck"] == record["deck"]
            assert completed[key]["target"] == record["target"]
        else:
            atomic_json(record_directory / (key + ".json"), record)
            completed[key] = record
            imported_now += 1
            endpoint_imported_now += 1
        endpoint_migration.append({
            "spectrum_key": key,
            "source_candidate_index": position,
            "original_source_id": external["previous_snapshot_id"],
            "current_source_id": detail["source_id"],
            "already_complete_on_load": already_complete,
        })
    initial_completed = set(completed)
    inherited_retry_keys = set()
    if previous is not None:
        inherited_retry_keys = {
            row["spectrum_key"] for row in previous["candidate"]
            if row.get("retry_from_start") and row["spectrum_key"] in by_key
            and row["spectrum_key"] not in completed
        }
    retry_keys = set(inherited_retry_keys)
    run_start_utc = datetime.now(timezone.utc).isoformat()
    started = time.monotonic()
    interrupted_key = None
    stop_reason = "initialized" if args.initialize_only else "running"
    new_keys = []

    def write_manifest():
        elapsed = time.monotonic() - started
        summary = []
        excluded = []
        feasible = []
        unprocessed = []
        histogram = Counter()
        active_retry_keys = retry_keys | ({interrupted_key} if interrupted_key else set())
        for detail in order:
            key = detail["spectrum_key"]
            row = {name: detail[name] for name in (
                "spectrum_key", "source_id", "distinct_eigenvalue_count", "eleven_multiplicity"
            )}
            if key in completed:
                record = completed[key]
                status = record["configuration"]["status"]
                row.update({
                    "complete": True,
                    "record_file": f"{RECORD_DIRECTORY}/{key}.json",
                    "configuration_status": status,
                    "deck_size": record["deck_size"],
                    "origin_kind": record["origin"]["kind"],
                })
                histogram[detail["distinct_eigenvalue_count"]] += 1
                (feasible if status == "rationally feasible" else excluded).extend(detail["source_id"])
            else:
                row["complete"] = False
                row["retry_from_start"] = key in active_retry_keys
                unprocessed.extend(detail["source_id"])
            summary.append(row)
        last_run = {
            "started_utc": run_start_utc,
            "budget_seconds": 0 if args.initialize_only else args.seconds,
            "elapsed_seconds": elapsed,
            "stop_reason": stop_reason,
            "loaded_existing_count": existing_count,
            "imported_now_count": imported_now,
            "seed_imported_now_count": seed_imported_now,
            "endpoint_imported_now_count": endpoint_imported_now,
            "initial_complete_count": len(initial_completed),
            "new_complete_count": len(new_keys),
            "new_complete_source_id": [by_key[key]["source_id"] for key in new_keys],
            "interrupted_spectrum_key": interrupted_key,
            "interrupted_source_id": None if interrupted_key is None else by_key[interrupted_key]["source_id"],
            "inherited_retry_spectrum_key": sorted(inherited_retry_keys),
        }
        manifest = {
            "format_version": 2,
            "scope": "Necessary 59-to-58 deletion checks; source enumeration coverage and deletion completion are separate",
            "source_file": args.source,
            "source_sha256": args.source_sha256,
            "source_snapshot_complete": source["complete"],
            "source_full_spectrum_coverage": source["complete"],
            "source_enumeration_scope": source["scope"],
            "deletion_complete": len(completed) == len(order),
            "input_candidate_count": len(source["polynomial"]),
            "input_unique_spectrum_count": len(order),
            "duplicate_input_count": len(source["polynomial"]) - len(order),
            "selection_order": "Increasing distinct eigenvalue count, then first current input position",
            "spectrum_key_definition": "SHA-256 of UTF-8 json.dumps(F_coefficient,separators=(',',':'))",
            "completed_unique_count": len(completed),
            "completed_input_count": len(excluded) + len(feasible),
            "all_input_spectra_processed": len(completed) == len(order),
            "completed_distinct_eigenvalue_histogram": dict(sorted(histogram.items())),
            "excluded_source_id": sorted(excluded),
            "rationally_feasible_source_id": sorted(feasible),
            "unprocessed_source_id": unprocessed,
            "retry_from_start_spectrum_key": sorted(active_retry_keys),
            "retry_from_start_source_id": sorted(
                identifier for key in active_retry_keys for identifier in by_key[key]["source_id"]
            ),
            "seed_file": SEED_NAME,
            "seed_sha256": SEED_SHA256,
            "seed_complete_count": 235,
            "seed_migration": migration,
            "endpoint_file": ENDPOINT_NAME,
            "endpoint_sha256": ENDPOINT_SHA256,
            "endpoint_configuration_field": "configuration",
            "endpoint_conditional_fields_used": False,
            "endpoint_migration": endpoint_migration,
            "endpoint_skipped": endpoint_skipped,
            "source_history": source_history,
            "prior_run_checkpoint": prior_run_checkpoint,
            "cumulative_extension_seconds": previous_total_seconds + (0 if args.initialize_only else elapsed),
            "previous_run": previous_run,
            "last_run": last_run,
            "candidate": summary,
        }
        assert set(excluded).isdisjoint(feasible)
        assert set(excluded + feasible).isdisjoint(unprocessed)
        assert set(excluded + feasible + unprocessed) == set(range(1, len(source["polynomial"]) + 1))
        atomic_json(manifest_path, manifest)
        return manifest

    manifest = write_manifest()
    print("prepared", len(order), "unique spectra; complete", len(completed),
          "pending", len(order) - len(completed), "imported now", imported_now, flush=True)
    previous_handler = signal.signal(signal.SIGALRM, expire)
    try:
        if not args.initialize_only:
            for detail in order:
                key = detail["spectrum_key"]
                if key in completed:
                    continue
                remaining = args.seconds - (time.monotonic() - started)
                if remaining <= 0:
                    stop_reason = "budget exhausted between parents"
                    break
                current_started = time.monotonic()
                interrupted_key = key
                try:
                    # The timer is armed only during the mathematical computation.
                    # Atomic writes remain uninterrupted; their time still counts.
                    signal.setitimer(signal.ITIMER_REAL, remaining)
                    record = enumerate_children(detail["parent"], started, args.seconds)
                except BudgetExpired:
                    stop_reason = "budget exhausted within parent; retry from start"
                    break
                finally:
                    signal.setitimer(signal.ITIMER_REAL, 0)
                if not record["complete"]:
                    stop_reason = "budget exhausted within parent; retry from start"
                    break
                record.pop("parent")
                record.pop("forced")
                record.update({
                    "spectrum_key": key,
                    "F_coefficient": detail["F_coefficient"],
                    "distinct_eigenvalue_count": detail["distinct_eigenvalue_count"],
                    "eleven_multiplicity": detail["eleven_multiplicity"],
                    "origin": {
                        "kind": "enumerated_complete",
                        "source_file": args.source,
                        "source_sha256": args.source_sha256,
                        "source_id_at_enumeration": detail["source_id"],
                    },
                    "enumeration_seconds": time.monotonic() - current_started,
                })
                validate_record(record, detail)
                atomic_json(record_directory / (key + ".json"), record)
                completed[key] = record
                new_keys.append(key)
                retry_keys.discard(key)
                interrupted_key = None
                manifest = write_manifest()
                if len(new_keys) % 10 == 0:
                    print("new complete", len(new_keys), "total", len(completed),
                          "excluded", len(manifest["excluded_source_id"]),
                          "current e", detail["distinct_eigenvalue_count"],
                          "elapsed", round(time.monotonic() - started, 2), flush=True)
            else:
                stop_reason = "all frozen input spectra processed"
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)
        if stop_reason == "running":
            stop_reason = "unexpected interruption; unfinished parent must be retried"
        manifest = write_manifest()
        fcntl.flock(lock_handle.fileno(), fcntl.LOCK_UN)
        lock_handle.close()
    print(json.dumps({
        key: manifest[key] for key in (
            "input_candidate_count", "input_unique_spectrum_count",
            "source_full_spectrum_coverage", "deletion_complete",
            "completed_unique_count", "all_input_spectra_processed",
            "completed_distinct_eigenvalue_histogram", "last_run"
        )
    }, indent=2), flush=True)
    print("excluded", len(manifest["excluded_source_id"]),
          "rationally feasible", len(manifest["rationally_feasible_source_id"]),
          "unprocessed", len(manifest["unprocessed_source_id"]), flush=True)


if __name__ == "__main__":
    main()
