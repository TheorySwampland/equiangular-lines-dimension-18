"""Bounded exact factor and CRT-projector profile; no configuration solve."""

import time

STARTED_CPU = time.process_time()

from collections import Counter
import hashlib
import json
from pathlib import Path
import signal

from sage.all import QQ, PolynomialRing, lcm


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired


def main():
    work = Path(__file__).parent
    names = ["spectral_deletion_resume.json", "spectral_deletion_resume_audit.json",
             "spectral_general_enum.json"]
    raw = {name: (work / name).read_bytes() for name in names}
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in raw.items()}
    assert [hashes[name] for name in names] == [
        "77ad87bd6809693f91f754a3a455770f83249b7af32d629fcb116ba0edb26c08",
        "19ca5c36ca395a6cbac05497c84d02b6ddd23a6cc5c32917d831bf60ef654797",
        "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"]
    manifest, audit, source = [json.loads(raw[name]) for name in names]
    assert manifest["completed_unique_count"] == 1214 and len(manifest["rationally_feasible_source_id"]) == 642
    assert audit["complete"] and audit["manifest_sha256"] == hashes[names[0]]
    ordinary = {row["source_id"][0]: row for row in manifest["candidate"] if row["complete"]}
    audited = {row["spectrum_key"]: row for row in audit["candidate"]}
    ring = PolynomialRing(QQ, "x")
    x = ring.gen()
    selected = []
    has_simple_integer = []
    completed = []
    interrupted_source_id = None
    stage = "factor classification"
    old_handler = signal.signal(signal.SIGPROF, expire)
    try:
        signal.setitimer(signal.ITIMER_PROF, max(8.0 - (time.process_time() - STARTED_CPU), 0.001))
        for source_id in manifest["rationally_feasible_source_id"]:
            normalized = x * ring(list(reversed(source["polynomial"][source_id - 1]["coefficient"])))
            factors = list(normalized.factor())
            simple = []
            for factor, multiplicity in factors:
                if factor.degree() == 1 and multiplicity == 1:
                    value = 11 - 2 * factor[0] / factor[1]
                    if value.denominator() == 1:
                        simple.append(int(value))
            if simple:
                has_simple_integer.append(source_id)
                continue
            minimal_normalized = (x + 8) * normalized.radical().monic()
            dimension = int(minimal_normalized.degree())
            minimal = 2 ** dimension * minimal_normalized((x - 11) / 2)
            assert minimal.is_monic() and all(value.denominator() == 1 for value in minimal)
            original_factors = []
            for factor, multiplicity in factors:
                degree = int(factor.degree())
                original = 2 ** degree * factor.monic()((x - 11) / 2)
                assert all(value.denominator() == 1 for value in original)
                original_factors.append((original, int(multiplicity)))
            selected.append((source_id, minimal, original_factors))
        assert len(selected) == 353 and len(has_simple_integer) == 289
        stage = "quadratic projector profile"
        for source_id, minimal, factors in selected:
            meta = ordinary[source_id]
            checked = audited[meta["spectrum_key"]]
            assert meta["configuration_status"] == checked["status"] == "rationally feasible"
            assert meta["deck_size"] == checked["deck_size"]
            projections = []
            for factor, multiplicity in factors:
                if factor.degree() != 2:
                    continue
                complement = minimal // factor
                rational_projector = complement * complement.inverse_mod(factor)
                assert (rational_projector % factor) == 1 and (rational_projector * rational_projector - rational_projector) % minimal == 0
                denominator = int(lcm([value.denominator() for value in rational_projector]))
                integer_projector = denominator * rational_projector
                assert all(value.denominator() == 1 for value in integer_projector)
                projections.append({
                    "quadratic_descending": [int(value) for value in factor.list()[::-1]],
                    "factor_multiplicity": multiplicity,
                    "projection_rank": 2 * multiplicity,
                    "denominator_N": denominator,
                    "integer_projector_polynomial_descending": [int(value) for value in integer_projector.list()[::-1]],
                    "projector_polynomial_mod_two_at_zero_one": [int(integer_projector(0)) % 2, int(integer_projector(1)) % 2],
                })
            completed.append({
                "source_id": source_id,
                "distinct_eigenvalue_count": int(minimal.degree()),
                "minimal_polynomial_descending": [int(value) for value in minimal.list()[::-1]],
                "factor": [{"polynomial_descending": [int(value) for value in factor.list()[::-1]],
                            "degree": int(factor.degree()), "multiplicity": multiplicity,
                            "projection_rank": int(factor.degree()) * multiplicity}
                           for factor, multiplicity in factors],
                "deletion_deck_size": meta["deck_size"],
                "ordinary_record_file": meta["record_file"],
                "ordinary_record_sha256": checked["record_sha256"],
                "quadratic_projection": projections,
            })
    except BudgetExpired:
        interrupted_source_id = source_id
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_handler)
    rank_two = [(row, projection) for row in completed for projection in row["quadratic_projection"]
                if projection["projection_rank"] == 2]
    applicable_ids = sorted({row["source_id"] for row, _ in rank_two})
    all_denominators = [projection["denominator_N"] for _, projection in rank_two]
    examples = sorted(rank_two, key=lambda pair: (pair[0]["deletion_deck_size"], pair[1]["denominator_N"], pair[0]["source_id"]))
    result = {
        "scope": "Exact factor and integer CRT-projector profile of all ordinary rational survivors without simple integer roots; no deletion record body read and no LP or realization screen",
        "input_sha256": hashes,
        "classification_complete": len(selected) + len(has_simple_integer) == 642,
        "quadratic_projector_profile_complete": len(completed) == 353,
        "ordinary_rational_count": 642,
        "simple_integer_root_spectrum_count": len(has_simple_integer),
        "no_simple_integer_root_spectrum_count": len(selected),
        "selected_source_id": [item[0] for item in selected],
        "completed_count": len(completed),
        "interrupted_stage": stage if interrupted_source_id is not None else None,
        "interrupted_source_id": interrupted_source_id,
        "rank_two_applicable_source_id": applicable_ids,
        "rank_two_applicable_spectrum_count": len(applicable_ids),
        "rank_two_projection_count": len(rank_two),
        "rank_two_applicable_deletion_deck_total_size": sum(row["deletion_deck_size"] for row in completed if row["source_id"] in applicable_ids),
        "rank_two_projection_weighted_deletion_deck_total_size": sum(row["deletion_deck_size"] for row, _ in rank_two),
        "quadratic_projection_rank_histogram": dict(sorted(Counter(projection["projection_rank"] for row in completed for projection in row["quadratic_projection"]).items())),
        "rank_two_N_histogram": dict(sorted(Counter(all_denominators).items())),
        "rank_two_N_minimum": min(all_denominators, default=None),
        "rank_two_N_maximum": max(all_denominators, default=None),
        "cheapest_rank_two_instance": [
            {"source_id": row["source_id"], "deletion_deck_size": row["deletion_deck_size"],
             "quadratic_descending": projection["quadratic_descending"], "N": projection["denominator_N"]}
            for row, projection in examples[:20]],
        "candidate": completed,
        "elapsed_cpu_seconds_including_import": time.process_time() - STARTED_CPU,
        "timer_cpu_seconds": 8,
        "deletion_record_bodies_read": False,
        "configuration_screens_run": False,
    }
    (work / "spectral_low_rank_projection_profile.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("candidate", "selected_source_id", "rank_two_N_histogram",
                                     "rank_two_applicable_source_id")}, indent=2))


if __name__ == "__main__":
    main()
