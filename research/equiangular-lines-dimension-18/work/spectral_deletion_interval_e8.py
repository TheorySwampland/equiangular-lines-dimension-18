"""Compare three frozen large e=8 deletion decks within one 60-second budget.

Only the separate benchmark report is written. The production driver, source,
manifest, record store, and both enumerators are imported or read without edits.
"""

from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import signal
import time


MANIFEST_SHA256 = "4c7519b9acc19d7ae83e804b5945745629a8e7225a4b5d14d36671fb221141c3"
ARCHIVE = "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594-format2.json"
IDENTIFIERS = [244, 493, 492]
DECK_SIZES = [2872, 1677, 1659]
SECONDS = 60
FIELDS = (
    "complete", "squarefree", "initial", "node_count", "deck_size", "deck",
    "target", "configuration",
)


class BudgetExpired(BaseException):
    pass


def normalized(value):
    return json.loads(json.dumps(value))


def assert_frozen_match(result, frozen):
    if not result["complete"]:
        raise BudgetExpired
    for field in FIELDS:
        assert normalized(result[field]) == frozen[field], field


def main():
    directory = Path(__file__).resolve().parent
    output = directory / "spectral_deletion_interval_e8.json"
    manifest_path = directory / ARCHIVE
    if not manifest_path.exists():
        manifest_path = directory / "spectral_deletion_resume.json"
    protected = {}
    records = []
    current_id = None
    current_method = None
    warmup_seconds = None
    status = "not started"
    failure = None
    selection_count = None
    imported_at = None
    started = time.monotonic()

    def expire(signum, frame):
        raise BudgetExpired

    old_handler = signal.signal(signal.SIGALRM, expire)
    signal.setitimer(signal.ITIMER_REAL, SECONDS)
    try:
        # Include Sage initialization and the small warmup in the total budget.
        from sage.all import QQ, PolynomialRing
        from sixty_deck_second import enumerate_children
        from spectral_deletion_interval import enumerate_children_interval

        imported_at = time.monotonic()
        for filename in ("sixty_deck_second.py", "spectral_deletion_interval.py"):
            path = directory / filename
            protected[path] = sha256(path.read_bytes()).hexdigest()
        manifest_raw = manifest_path.read_bytes()
        assert sha256(manifest_raw).hexdigest() == MANIFEST_SHA256
        protected[manifest_path] = MANIFEST_SHA256
        manifest = json.loads(manifest_raw)
        assert manifest["format_version"] == 2
        assert manifest["completed_unique_count"] == 594
        last_ids = {identifier for group in manifest["last_run"]["new_complete_source_id"]
                    for identifier in group}
        selected_pool = [entry for entry in manifest["candidate"]
                         if entry["complete"] and entry["distinct_eigenvalue_count"] == 8
                         and set(entry["source_id"]) & last_ids]
        selection_count = len(selected_pool)
        assert selection_count == 97
        largest = sorted(selected_pool, key=lambda entry: -entry["deck_size"])[:3]
        assert [entry["source_id"] for entry in largest] == [[i] for i in IDENTIFIERS]
        assert [entry["deck_size"] for entry in largest] == DECK_SIZES
        entries = {identifier: entry for entry in manifest["candidate"]
                   for identifier in entry["source_id"]}
        frozen = {}
        for identifier in [30] + IDENTIFIERS:
            entry = entries[identifier]
            path = directory / entry["record_file"]
            raw = path.read_bytes()
            protected[path] = sha256(raw).hexdigest()
            record = json.loads(raw)
            assert record["complete"] is True
            assert record["spectrum_key"] == entry["spectrum_key"]
            key = sha256(json.dumps(record["F_coefficient"], separators=(",", ":")).encode()).hexdigest()
            assert key == entry["spectrum_key"]
            assert record["deck_size"] == entry["deck_size"]
            frozen[identifier] = record

        ring = PolynomialRing(QQ, "t")
        t = ring.gen()

        def parent_for(identifier):
            parent = (t + 8) ** 41 * t * ring(list(reversed(frozen[identifier]["F_coefficient"]))) / 2
            assert parent.is_monic() and parent.degree() == 59
            return parent

        warmup_started = time.monotonic()
        warmup_parent = parent_for(30)
        assert_frozen_match(enumerate_children(warmup_parent, started, SECONDS), frozen[30])
        assert_frozen_match(enumerate_children_interval(warmup_parent, started, SECONDS), frozen[30])
        warmup_seconds = time.monotonic() - warmup_started
        for position, identifier in enumerate(IDENTIFIERS):
            current_id = identifier
            parent = parent_for(identifier)
            methods = ["original_AA", "certified_interval"]
            if position % 2:
                methods.reverse()
            results = {}
            timings = {}
            profiling = Counter()
            for method in methods:
                current_method = method
                method_started = time.monotonic()
                if method == "original_AA":
                    result = enumerate_children(parent, started, SECONDS)
                else:
                    result = enumerate_children_interval(parent, started, SECONDS,
                                                         statistics=profiling)
                timings[method] = time.monotonic() - method_started
                assert_frozen_match(result, frozen[identifier])
                results[method] = result
            assert normalized(results["original_AA"]) == normalized(results["certified_interval"])
            record = frozen[identifier]
            records.append({
                "source_id": identifier,
                "spectrum_key": record["spectrum_key"],
                "record_file": entries[identifier]["record_file"],
                "record_sha256": protected[directory / entries[identifier]["record_file"]],
                "F_coefficient": record["F_coefficient"],
                "distinct_eigenvalue_count": record["distinct_eigenvalue_count"],
                "deck_size": record["deck_size"],
                "node_count": record["node_count"],
                "configuration_status": record["configuration"]["status"],
                "execution_order": methods,
                "all_frozen_mathematical_fields_match": True,
                "original_and_interval_full_results_match": True,
                "full_result_sha256": sha256(json.dumps(normalized(results["original_AA"]),
                                                       sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
                "seconds": timings,
                "speedup": timings["original_AA"] / timings["certified_interval"],
                "interval_statistics": dict(profiling),
            })
            print(identifier, "complete match", record["deck_size"], timings, flush=True)
        for path, digest in protected.items():
            assert sha256(path.read_bytes()).hexdigest() == digest, str(path)
        current_id = current_method = None
        status = "all three complete comparisons passed"
    except BudgetExpired:
        status = "60-second budget exhausted"
    except Exception as error:
        status = "comparison failed"
        failure = {"type": type(error).__name__, "message": str(error)}
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old_handler)

    complete = status == "all three complete comparisons passed"
    aa_total = sum(record["seconds"]["original_AA"] for record in records)
    interval_total = sum(record["seconds"]["certified_interval"] for record in records)
    report = {
        "scope": "Independent bounded comparison of the three largest newly completed e=8 frozen decks; no production writer run",
        "complete": complete,
        "status": status,
        "failure": failure,
        "budget_seconds": SECONDS,
        "elapsed_seconds": time.monotonic() - started,
        "sage_import_seconds": imported_at - started if imported_at is not None else None,
        "warmup_seconds": warmup_seconds,
        "manifest_file": str(manifest_path.relative_to(directory)),
        "manifest_sha256": MANIFEST_SHA256,
        "last_run_e8_pool_count": selection_count,
        "selection": "Three largest deck sizes among the 97 e=8 records completed in the locked manifest's last run",
        "requested_source_id": IDENTIFIERS,
        "expected_deck_size": DECK_SIZES,
        "completed_comparison_count": len(records),
        "interrupted_source_id": current_id,
        "interrupted_method": current_method,
        "compared_frozen_fields": list(FIELDS),
        "full_old_new_result_comparison": True,
        "interval_precision_bits": 128,
        "fixed_denominator_bits": 96,
        "environment": {key: os.environ.get(key) for key in (
            "DOT_SAGE", "SAGE_NUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS",
            "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")},
        "protected_file_sha256": {str(path.relative_to(directory)): digest
                                  for path, digest in protected.items()},
        "protected_files_unchanged": complete,
        "record": records,
        "summed_original_seconds": aa_total,
        "summed_interval_seconds": interval_total,
        "summed_speedup": aa_total / interval_total if interval_total else None,
    }
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("record", "protected_file_sha256")}, indent=2), flush=True)
    if not complete:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
