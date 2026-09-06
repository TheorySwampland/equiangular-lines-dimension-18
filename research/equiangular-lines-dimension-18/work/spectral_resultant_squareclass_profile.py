"""Bounded resultant-size profile of 577 survivors; no LP or parent screen.

Three smallest eligible high-degree-only examples illustrate integer resultants
and gcd/square grouping without prime factorization or count feasibility tests.
"""

import time

STARTED_CPU = time.process_time()

from collections import Counter
from math import gcd, isqrt
import hashlib
import json
from pathlib import Path
import signal

from sage.all import QQ, PolynomialRing


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired


def same_square_class(a, b):
    common = gcd(a, b)
    a, b = a // common, b // common
    return isqrt(a) ** 2 == a and isqrt(b) ** 2 == b


def compatible_square_class(a, norm):
    residual = a
    steps = 0
    while True:
        common = gcd(residual, norm)
        if common == 1:
            break
        residual //= common
        steps += 1
    return isqrt(residual) ** 2 == residual, residual, steps


def main():
    work = Path(__file__).parent
    names = [
        "spectral_exclusion_summary_tail.json", "spectral_exclusion_summary_tail_audit.json",
        "spectral_rank_one_two_core.json", "spectral_rank_one_two_core_projector_audit.json",
        "spectral_low_rank_projection_screen.json", "spectral_low_rank_projection_screen_audit.json",
        "spectral_deletion_resume.json", "spectral_deletion_resume_audit.json",
        "spectral_general_enum.json", "spectral_resultant_squareclass.md",
    ]
    raw = {name: (work / name).read_bytes() for name in names}
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in raw.items()}
    expected = [
        "fd8b6a573b041e18546d1d7cd1de9f413d3dc4ef1b1e3e73c5a14f2dc47b1293",
        "2c588867a3e9b25b74bdbfe3edaea6d4c1210e29002990aab7e761287a6dbb63",
        "80db19a9cb7884295ecede37c468a1a3073a79cf858390ad16cf4b56793f8499",
        "1fee8e391b3436ab9fad984c85a8a350b6066c6d0e926e358be9727a7a55865b",
        "e1ff7569e947c67e2f57a6202e1400da91653034b1e46e65876214358cbc217e",
        "d16e24c1602037a4493dad7bed38a218bafab929d3264f14d5384399acb3229c",
        "77ad87bd6809693f91f754a3a455770f83249b7af32d629fcb116ba0edb26c08",
        "19ca5c36ca395a6cbac05497c84d02b6ddd23a6cc5c32917d831bf60ef654797",
        "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
        "e5816caeebf6072fd0507c6f42edab1330ff4a1b20a25d840b0cd7802109b21a",
    ]
    assert [hashes[name] for name in names] == expected
    tail, tail_audit, two_core, two_audit, rank_two, rank_two_audit, ordinary, ordinary_audit, source = [
        json.loads(raw[name]) for name in names[:-1]]
    assert tail["summary_complete"] and tail_audit["audit_complete"] and tail["remaining_count"] == 593
    assert tail_audit["artifact_sha256"][names[0]] == hashes[names[0]]
    assert two_core["complete"] and two_core["excluded_general_source_id"] == two_audit["excluded_general_source_id"] == [689]
    assert two_audit["retained_joint_class_index"] == []
    assert rank_two["assessment_complete"] and rank_two_audit["audit_complete"] and rank_two_audit["audited_assessment_complete"]
    assert rank_two_audit["artifact_sha256"][names[4]] == hashes[names[4]]
    removed = set(two_core["excluded_general_source_id"]) | set(rank_two["excluded_source_id"])
    assert len(removed) == 16 and removed <= set(tail["remaining_source_id"])
    selected = sorted(set(tail["remaining_source_id"]) - removed)
    assert len(selected) == 577
    assert ordinary["completed_unique_count"] == 1214 and len(ordinary["rationally_feasible_source_id"]) == 642
    assert ordinary_audit["complete"] and ordinary_audit["manifest_sha256"] == hashes[names[6]]
    assert set(selected) <= set(ordinary["rationally_feasible_source_id"])
    records = {row["source_id"][0]: row for row in ordinary["candidate"] if row["complete"]}
    audited = {row["spectrum_key"]: row for row in ordinary_audit["candidate"]}
    ring = PolynomialRing(QQ, "x")
    x = ring.gen()
    candidates = []
    examples = []
    interrupted_source_id = None
    stage = "factor and derivative resultant"
    factor_started = time.process_time()
    factor_cpu = None
    old_handler = signal.signal(signal.SIGPROF, expire)
    try:
        signal.setitimer(signal.ITIMER_PROF, max(8 - (time.process_time() - STARTED_CPU), 0.001))
        for source_id in selected:
            polynomial = x * ring(list(reversed(source["polynomial"][source_id - 1]["coefficient"])))
            normalized_factors = list(polynomial.factor())
            minimal_normalized = (x + 8) * polynomial.radical().monic()
            e = int(minimal_normalized.degree())
            minimal = 2 ** e * minimal_normalized((x - 11) / 2)
            assert minimal.is_monic() and all(value.denominator() == 1 for value in minimal)
            factors = []
            for normalized, multiplicity in normalized_factors:
                degree = int(normalized.degree())
                q = 2 ** degree * normalized.monic()((x - 11) / 2)
                assert q.is_monic() and all(value.denominator() == 1 for value in q)
                entry = {"polynomial_descending": [int(value) for value in q.list()[::-1]],
                         "degree": degree, "multiplicity": int(multiplicity),
                         "simple": multiplicity == 1}
                if multiplicity == 1:
                    value = q.resultant(minimal.derivative())
                    assert value.denominator() == 1 and value != 0
                    value = int(value)
                    entry["derivative_resultant"] = value
                    entry["absolute_derivative_resultant_bit_length"] = abs(value).bit_length()
                factors.append(entry)
            meta = records[source_id]
            audit_meta = audited[meta["spectrum_key"]]
            assert meta["configuration_status"] == audit_meta["status"] == "rationally feasible"
            assert meta["deck_size"] == audit_meta["deck_size"]
            simple_degrees = [factor["degree"] for factor in factors if factor["simple"]]
            candidates.append({
                "source_id": source_id,
                "distinct_eigenvalue_count": e,
                "minimal_polynomial_descending": [int(value) for value in minimal.list()[::-1]],
                "factor": factors,
                "simple_factor_count": len(simple_degrees),
                "simple_factor_degree": simple_degrees,
                "has_simple_integer_root": 1 in simple_degrees,
                "has_simple_quadratic_factor": 2 in simple_degrees,
                "has_simple_factor_of_degree_at_least_three": any(degree >= 3 for degree in simple_degrees),
                "high_degree_only": bool(simple_degrees) and min(simple_degrees) >= 3,
                "deletion_deck_size": meta["deck_size"],
                "ordinary_record_file": meta["record_file"],
                "ordinary_record_sha256": audit_meta["record_sha256"],
            })
        factor_cpu = time.process_time() - factor_started
        stage = "three cheap high-degree-only examples"
        focus = sorted((row for row in candidates if row["high_degree_only"]),
                       key=lambda row: (row["deletion_deck_size"], row["source_id"]))[:3]
        for row in focus:
            source_id = row["source_id"]
            example_started = time.process_time()
            record_raw = (work / row["ordinary_record_file"]).read_bytes()
            assert hashlib.sha256(record_raw).hexdigest() == row["ordinary_record_sha256"]
            record = json.loads(record_raw)
            assert record["complete"] and len(record["deck"]) == row["deletion_deck_size"]
            degree = row["distinct_eigenvalue_count"] - 1
            original_deck = [2 ** degree * ring(list(reversed(poly)))((x - 11) / 2)
                             for poly in record["deck"]]
            assert all(h.is_monic() and all(value.denominator() == 1 for value in h) for h in original_deck)
            local = []
            for factor in row["factor"]:
                if not factor["simple"]:
                    continue
                q = ring(list(reversed(factor["polynomial_descending"])))
                trace_norm = factor["derivative_resultant"]
                absolute = abs(trace_norm)
                diagonal = []
                groups = []
                for index, h in enumerate(original_deck):
                    resultant = q.resultant(h)
                    assert resultant.denominator() == 1
                    resultant = int(resultant)
                    if not resultant:
                        sign_ok, compatible, residual, steps, group = True, True, 0, 0, None
                    else:
                        sign_ok = resultant * trace_norm > 0
                        compatible, residual, steps = compatible_square_class(abs(resultant), absolute)
                        group = None
                        if sign_ok and compatible:
                            group = next((i for i, entry in enumerate(groups)
                                          if same_square_class(abs(resultant), entry["representative_absolute_resultant"])), None)
                            if group is None:
                                group = len(groups)
                                groups.append({"representative_absolute_resultant": abs(resultant),
                                               "positive_deletion_index": []})
                            groups[group]["positive_deletion_index"].append(index)
                    diagonal.append({"deletion_index": index, "resultant": resultant,
                                     "sign_matches_derivative_resultant": sign_ok,
                                     "square_class_divides_derivative_norm": compatible,
                                     "coprime_residual": residual, "gcd_removal_step_count": steps,
                                     "compatible_group_index": group})
                zero = [entry["deletion_index"] for entry in diagonal if entry["resultant"] == 0]
                for group in groups:
                    group["allowed_deletion_index_with_zero"] = sorted(group["positive_deletion_index"] + zero)
                local.append({"factor": factor, "diagonal": diagonal, "compatible_class": groups,
                              "zero_deletion_index": zero,
                              "locally_compatible_deletion_count": sum(entry["sign_matches_derivative_resultant"] and entry["square_class_divides_derivative_norm"] for entry in diagonal),
                              "maximum_diagonal_resultant_bit_length": max((abs(entry["resultant"]).bit_length() for entry in diagonal), default=0)})
            examples.append({"source_id": source_id, "complete": True,
                             "deletion_deck_size": row["deletion_deck_size"],
                             "ordinary_record_file": row["ordinary_record_file"],
                             "ordinary_record_sha256": row["ordinary_record_sha256"],
                             "factor_profile": local,
                             "elapsed_cpu_seconds": time.process_time() - example_started,
                             "joint_classes_or_counts_tested": False,
                             "parent_exclusion_decided": False})
    except BudgetExpired:
        interrupted_source_id = source_id
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_handler)
    simple = [(row, factor) for row in candidates for factor in row["factor"] if factor["simple"]]
    by_degree = {}
    for degree in sorted({factor["degree"] for _, factor in simple}):
        entries = [(row, factor) for row, factor in simple if factor["degree"] == degree]
        ids = {row["source_id"] for row, _ in entries}
        by_degree[degree] = {
            "factor_count": len(entries), "spectrum_count": len(ids),
            "deletion_deck_total_size": sum(row["deletion_deck_size"] for row in candidates if row["source_id"] in ids),
            "factor_weighted_deletion_deck_total_size": sum(row["deletion_deck_size"] for row, _ in entries),
            "maximum_derivative_resultant_bit_length": max(factor["absolute_derivative_resultant_bit_length"] for _, factor in entries),
        }
    high_only = sorted((row for row in candidates if row["high_degree_only"]),
                       key=lambda row: (row["deletion_deck_size"], row["source_id"]))
    result = {
        "scope": "Exact simple-factor/resultant-size profile of the 577 remaining spectra, plus only three cheap high-degree-only diagonal illustrations; no LP, joint class feasibility, parent exclusion or integer factorization",
        "input_sha256": hashes,
        "previous_remaining_count": 593,
        "removed_two_core_source_id": [689],
        "removed_rank_two_source_id": rank_two["excluded_source_id"],
        "selected_source_id": selected,
        "selected_count": 577,
        "completed_factor_profile_count": len(candidates),
        "factor_profile_complete": len(candidates) == 577,
        "interrupted_stage": stage if interrupted_source_id is not None else None,
        "interrupted_source_id": interrupted_source_id,
        "deletion_deck_total_size": sum(row["deletion_deck_size"] for row in candidates),
        "simple_factor_total_count": len(simple),
        "simple_factor_degree_histogram": dict(sorted(Counter(factor["degree"] for _, factor in simple).items())),
        "simple_factor_count_per_spectrum_histogram": dict(sorted(Counter(row["simple_factor_count"] for row in candidates).items())),
        "by_simple_factor_degree": by_degree,
        "maximum_derivative_resultant_bit_length": max((factor["absolute_derivative_resultant_bit_length"] for _, factor in simple), default=0),
        "simple_factor_weighted_deletion_deck_total_size": sum(row["deletion_deck_size"] for row, _ in simple),
        "spectrum_with_simple_integer_root_count": sum(row["has_simple_integer_root"] for row in candidates),
        "spectrum_with_simple_quadratic_factor_count": sum(row["has_simple_quadratic_factor"] for row in candidates),
        "spectrum_with_simple_high_degree_factor_count": sum(row["has_simple_factor_of_degree_at_least_three"] for row in candidates),
        "spectrum_without_any_simple_factor_source_id": [row["source_id"] for row in candidates if row["simple_factor_count"] == 0],
        "high_degree_only_spectrum_count": len(high_only),
        "high_degree_only_deletion_deck_total_size": sum(row["deletion_deck_size"] for row in high_only),
        "cheapest_high_degree_only_source_id": [row["source_id"] for row in high_only[:20]],
        "candidate": candidates,
        "illustrative_example": examples,
        "illustrative_example_count": len(examples),
        "factor_and_fixed_resultant_cpu_seconds": factor_cpu,
        "elapsed_cpu_seconds_including_import": time.process_time() - STARTED_CPU,
        "timer_cpu_seconds": 8,
        "linear_programs_run": False,
        "integer_factorization_used": False,
        "parent_exclusions_decided": False,
        "prior_rank_one_and_rank_two_branch_constraints_combined": False,
        "limitation": "The illustrated local classes do not establish feasible count configurations. Any later screen must intersect these classes with previously audited rank-one and rank-two branch restrictions before making combined exclusion claims.",
    }
    (work / "spectral_resultant_squareclass_profile.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("candidate", "illustrative_example", "selected_source_id", "input_sha256")}, indent=2))
    for example in examples:
        print("example", example["source_id"], "deck", example["deletion_deck_size"],
              [(part["factor"]["degree"], len(part["compatible_class"]),
                part["locally_compatible_deletion_count"], part["maximum_diagonal_resultant_bit_length"])
               for part in example["factor_profile"]], "CPU", example["elapsed_cpu_seconds"])


if __name__ == "__main__":
    main()
