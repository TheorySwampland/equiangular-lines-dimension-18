"""One bounded end-to-end verification of the configuration callback.

The production helper is called once for frozen source 244 with engine=verify
and configuration=verified. Only this harness's separate JSON report is written.
"""

from copy import deepcopy
from hashlib import sha256
import inspect
import json
import os
from pathlib import Path
import signal
import time


SOURCE_ID = 244
SECONDS = 60
ARCHIVE = "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594-format2.json"
AUDIT = "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594-format2-audit.json"
SPECTRUM_KEY = "485be83c2483904dfb952059cb2df3d3bdb69096fa16e4d99f70d8d0a6fb6957"
RECORD = f"spectral_deletion_resume_record/{SPECTRUM_KEY}.json"
PINNED = {
    "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    ARCHIVE: "4c7519b9acc19d7ae83e804b5945745629a8e7225a4b5d14d36671fb221141c3",
    AUDIT: "c754a6eca743517a3d9eb8fd63e4e908971f9ea064897caa6ff6c95e3bd7f79d",
    RECORD: "b0dedc9e586f14a2c5df4ad9da05fd8044035ec1867e34b09db8dcb7fd507eec",
    "spectral_configuration_fast.py": "1755192aa517d196d4d420843e0dd8b70227e54c0c8dc6575312e94816d8aa9d",
    "spectral_configuration_fast.json": "a8d2c9b7e26d8c104194d4ac07883361a2cb959c187ee029a04825644462d3d3",
    "spectral_configuration_fast.md": "0bc5995538cb8627a6a35f15cf19bd2e17a4c28ae35e8d3477c6e867dee47008",
    "spectral_configuration_fast_audit.md": "44cfa64744135ceb850caa6c029015074d40b5bddcfa0c01f481e1e45cdd87d8",
}
NON_CONFIGURATION_FIELDS = (
    "complete", "squarefree", "initial", "node_count", "deck_size", "deck", "target",
)


class BudgetExpired(BaseException):
    pass


def normalized(value):
    return json.loads(json.dumps(value))


def value_digest(value):
    return sha256(json.dumps(normalized(value), sort_keys=True,
                             separators=(",", ":")).encode()).hexdigest()


def without_configuration(result):
    return {key: value for key, value in result.items() if key != "configuration"}


def store_snapshot(directory):
    return {path.name: sha256(path.read_bytes()).hexdigest()
            for path in sorted((directory / "spectral_deletion_resume_record").glob("*.json"))}


def main():
    directory = Path(__file__).resolve().parent
    output = directory / "spectral_deletion_configuration_integration.json"
    started = time.monotonic()
    imported_at = None
    status = "not started"
    failure = None
    protected = {}
    original_callables = {}
    captured = []
    validation_calls = []
    saved_store = None
    store_unchanged = False
    protected_unchanged = False
    current_method = None
    integration_seconds = None
    default_callback_preserved = False
    production_record_validated = []
    comparison_passed = False
    driver = None

    def expire(signum, frame):
        raise BudgetExpired

    old_handler = signal.signal(signal.SIGALRM, expire)
    signal.setitimer(signal.ITIMER_REAL, SECONDS)
    try:
        # The single total timer includes imports, validation and both searches.
        from sage.all import QQ, PolynomialRing
        import spectral_deletion_interval as interval_module
        import spectral_deletion_resume as driver

        imported_at = time.monotonic()
        for filename, expected in PINNED.items():
            digest = sha256((directory / filename).read_bytes()).hexdigest()
            assert digest == expected, filename
            protected[filename] = digest
        for filename in (
            "spectral_deletion_resume.py", "spectral_deletion_interval.py",
            "sixty_deck_second.py", "upper_spectrum.py", "spectral_higher_congruence.py",
            "spectral_deletion_resume.json",
        ):
            protected[filename] = sha256((directory / filename).read_bytes()).hexdigest()
        saved_store = store_snapshot(directory)

        source = json.loads((directory / "spectral_general_enum.json").read_bytes())
        archive = json.loads((directory / ARCHIVE).read_bytes())
        audit = json.loads((directory / AUDIT).read_bytes())
        frozen = json.loads((directory / RECORD).read_bytes())
        assert source["polynomial_count"] == len(source["polynomial"]) == 1718
        source_row = source["polynomial"][SOURCE_ID - 1]
        assert source_row["coefficient"] == frozen["F_coefficient"]
        entry = next(row for row in archive["candidate"] if SOURCE_ID in row["source_id"])
        evidence = next(row for row in audit["candidate"] if row["spectrum_key"] == SPECTRUM_KEY)
        assert entry["spectrum_key"] == frozen["spectrum_key"] == SPECTRUM_KEY
        assert evidence["record_sha256"] == PINNED[RECORD]
        assert frozen["complete"] is True and frozen["deck_size"] == entry["deck_size"] == 2872
        assert frozen["configuration"]["status"] == entry["configuration_status"] == evidence["status"]

        callback = inspect.signature(interval_module.enumerate_children_interval).parameters["configuration_solver"]
        assert callback.kind is inspect.Parameter.KEYWORD_ONLY
        assert callback.default is interval_module.phase_one
        default_callback_preserved = True
        assert inspect.signature(driver.enumerate_with_engine).parameters["configuration"].default == "verified"
        ring = PolynomialRing(QQ, "t")
        t = ring.gen()
        coefficient = frozen["F_coefficient"]
        parent = (t + 8) ** 41 * t * ring(list(reversed(coefficient))) / 2
        detail = {
            "spectrum_key": driver.spectrum_key(coefficient),
            "F_coefficient": coefficient,
            "distinct_eigenvalue_count": int(parent.radical().degree()),
            "eleven_multiplicity": int(parent.valuation(t)),
            "source_id": [SOURCE_ID],
            "parent": parent,
        }
        assert detail["distinct_eigenvalue_count"] == entry["distinct_eigenvalue_count"] == 8
        assert detail["eleven_multiplicity"] == source_row["zero_multiplicity"] + 1 == 12
        driver.validate_record(frozen, detail)

        # Temporary in-memory wrappers observe the actual production calls.
        # No enumerator or validator implementation is replaced on disk.
        original_callables = {name: getattr(driver, name) for name in (
            "enumerate_children", "enumerate_children_interval", "validate_configuration")}

        def wrap_enumerator(name, label):
            def wrapped(*args, **kwargs):
                nonlocal current_method
                current_method = label
                begin = time.monotonic()
                if label == "interval_verified":
                    assert kwargs["configuration_solver"] is driver.fast_phase_one
                result = original_callables[name](*args, **kwargs)
                elapsed = time.monotonic() - begin
                if not result["complete"]:
                    raise BudgetExpired
                captured.append({"method": label, "seconds": elapsed,
                                 "result": deepcopy(result)})
                return result
            return wrapped

        def checked_configuration(deck, target, configuration):
            original_callables["validate_configuration"](deck, target, configuration)
            validation_calls.append({
                "configuration_sha256": value_digest(configuration),
                "status": configuration["status"],
                "coefficient_count": len(target), "deck_size": len(deck),
            })

        driver.enumerate_children = wrap_enumerator("enumerate_children", "original_AA_exact")
        driver.enumerate_children_interval = wrap_enumerator("enumerate_children_interval", "interval_verified")
        driver.validate_configuration = checked_configuration
        integration_started = time.monotonic()
        returned = driver.enumerate_with_engine(parent, started, SECONDS,
                                                engine="verify", configuration="verified")
        integration_seconds = time.monotonic() - integration_started
        for name, original in original_callables.items():
            setattr(driver, name, original)
        original_callables = {}
        if not returned["complete"]:
            raise BudgetExpired
        assert [item["method"] for item in captured] == ["interval_verified", "original_AA_exact"]
        assert len(validation_calls) == 2
        fast_result, old_result = [item["result"] for item in captured]
        assert normalized(without_configuration(fast_result)) == normalized(without_configuration(old_result))
        assert normalized(returned) == normalized(fast_result)
        assert fast_result["configuration"]["status"] == old_result["configuration"]["status"] == frozen["configuration"]["status"]
        assert [row["configuration_sha256"] for row in validation_calls] == [
            value_digest(result["configuration"]) for result in (fast_result, old_result)]

        for label, result in (
            ("interval_verified", fast_result), ("original_AA_exact", old_result),
            ("production_returned", returned),
        ):
            for field in NON_CONFIGURATION_FIELDS:
                assert normalized(result[field]) == frozen[field], (label, field)
            record = deepcopy(result)
            record.update({key: detail[key] for key in (
                "spectrum_key", "F_coefficient", "distinct_eigenvalue_count", "eleven_multiplicity")})
            driver.validate_record(record, detail)
            production_record_validated.append(label)
        comparison_passed = True
        for filename, digest in protected.items():
            assert sha256((directory / filename).read_bytes()).hexdigest() == digest, filename
        protected_unchanged = True
        assert store_snapshot(directory) == saved_store
        store_unchanged = True
        current_method = None
        status = "single production verify call passed"
    except BudgetExpired:
        status = "60-second budget exhausted"
    except Exception as error:
        status = "integration comparison failed"
        failure = {"type": type(error).__name__, "message": str(error)}
    finally:
        if driver is not None:
            for name, original in original_callables.items():
                setattr(driver, name, original)
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old_handler)

    complete = status == "single production verify call passed"
    report = {
        "scope": "One source244 production engine=verify/configuration=verified call; one full interval+verified configuration search and one full original AA+exact configuration search",
        "complete": complete, "status": status, "failure": failure,
        "budget_seconds": SECONDS, "elapsed_seconds": time.monotonic() - started,
        "sage_import_seconds": imported_at - started if imported_at is not None else None,
        "integration_seconds": integration_seconds, "interrupted_method": current_method,
        "source_id": SOURCE_ID, "spectrum_key": SPECTRUM_KEY,
        "frozen_record_file": RECORD, "frozen_record_sha256": PINNED[RECORD],
        "archive_file": ARCHIVE, "archive_sha256": PINNED[ARCHIVE],
        "default_interval_configuration_callback_preserved": default_callback_preserved,
        "compared_frozen_non_configuration_fields": list(NON_CONFIGURATION_FIELDS),
        "all_non_configuration_fields_match": comparison_passed,
        "configuration_statuses_match": comparison_passed,
        "certificates_allowed_to_differ": True,
        "driver_internal_fraction_validation": validation_calls,
        "production_validate_record_passed": production_record_validated,
        "completed_enumerator_call_count": len(captured),
        "result": [{
            "method": row["method"], "seconds": row["seconds"],
            "deck_size": row["result"]["deck_size"], "node_count": row["result"]["node_count"],
            "non_configuration_sha256": value_digest(without_configuration(row["result"])),
            "full_result_sha256": value_digest(row["result"]),
            "configuration": row["result"]["configuration"],
        } for row in captured],
        "protected_file_sha256": protected,
        "protected_files_unchanged": protected_unchanged,
        "record_store_file_count": len(saved_store) if saved_store is not None else None,
        "record_store_aggregate_sha256": value_digest(saved_store) if saved_store is not None else None,
        "entire_record_store_unchanged": store_unchanged,
        "environment": {key: os.environ.get(key) for key in (
            "DOT_SAGE", "SAGE_NUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS",
            "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS",
            "PYTHONDONTWRITEBYTECODE")},
    }
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("protected_file_sha256", "result")}, indent=2), flush=True)
    for row in report["result"]:
        print(row["method"], "seconds", row["seconds"],
              "status", row["configuration"]["status"],
              "fast_path", row["configuration"].get("fast_path"), flush=True)
    if not complete:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
