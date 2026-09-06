"""Read-only size profile of the 232 newly rationally feasible spectra.

No deletion deck is enumerated or loaded and no rank-one configuration is
screened. The current 1124-record state is read from saved raw snapshots.
"""

from collections import Counter
import hashlib
import json
from pathlib import Path
import time

from sage.all import QQ, PolynomialRing


def summary(rows):
    by_degree = Counter()
    for row in rows:
        by_degree[row["distinct_eigenvalue_count"]] += row["deletion_deck_size"]
    return {
        "spectrum_count": len(rows),
        "source_id": [row["source_id"] for row in rows],
        "distinct_eigenvalue_histogram": dict(sorted(Counter(row["distinct_eigenvalue_count"] for row in rows).items())),
        "simple_integer_eigenvalue_count_histogram": dict(sorted(Counter(len(row["simple_integer_eigenvalue"]) for row in rows).items())),
        "deletion_deck_total_size": sum(row["deletion_deck_size"] for row in rows),
        "deletion_deck_total_size_by_distinct_eigenvalue_count": dict(sorted(by_degree.items())),
        "maximum_deletion_deck_size": max((row["deletion_deck_size"] for row in rows), default=0),
    }


def main():
    work = Path(__file__).parent
    names = ["spectral_rank_one_extension_manifest.json",
             "spectral_rank_one_extension_source_audit.json",
             "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594.json",
             "spectral_general_enum.json"]
    raw = {name: (work / name).read_bytes() for name in names}
    current = json.loads(raw[names[0]])
    audit = json.loads(raw[names[1]])
    previous = json.loads(raw[names[2]])
    source = json.loads(raw[names[3]])
    assert current["completed_unique_count"] == 1124 and len(current["rationally_feasible_source_id"]) == 631
    assert previous["completed_unique_count"] == 594 and len(previous["rationally_feasible_source_id"]) == 399
    assert audit["complete"] and audit["manifest_sha256"] == hashlib.sha256(raw[names[0]]).hexdigest()
    assert current["source_sha256"] == previous["source_sha256"] == audit["source_sha256"] == hashlib.sha256(raw[names[3]]).hexdigest()
    assert set(previous["rationally_feasible_source_id"]) <= set(current["rationally_feasible_source_id"])
    new = sorted(set(current["rationally_feasible_source_id"]) - set(previous["rationally_feasible_source_id"]))
    assert len(new) == 232
    records = {row["source_id"][0]: row for row in current["candidate"] if row["complete"]}
    audited = {row["spectrum_key"]: row for row in audit["candidate"]}
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    started = time.process_time()
    candidates = []
    for source_id in new:
        polynomial = t * ring(list(reversed(source["polynomial"][source_id - 1]["coefficient"])))
        simple = []
        for factor, multiplicity in polynomial.factor():
            if factor.degree() == 1 and multiplicity == 1:
                eigenvalue = 11 - 2 * factor[0] / factor[1]
                if eigenvalue.denominator() == 1:
                    simple.append(int(eigenvalue))
        simple.sort()
        record = records[source_id]
        record_audit = audited[record["spectrum_key"]]
        assert record["configuration_status"] == record_audit["status"] == "rationally feasible"
        assert record["deck_size"] == record_audit["deck_size"]
        kind = ("simple_even_integer" if any(value % 2 == 0 for value in simple)
                else "simple_odd_integer_only" if simple else "no_simple_integer")
        candidates.append({
            "source_id": source_id,
            "simple_integer_eigenvalue": simple,
            "root_class": kind,
            "distinct_eigenvalue_count": record["distinct_eigenvalue_count"],
            "deletion_deck_size": record["deck_size"],
            "record_file": record["record_file"],
            "expected_record_sha256_from_frozen_audit": record_audit["record_sha256"],
        })
    groups = {"all_new": candidates,
              "applicable": [row for row in candidates if row["simple_integer_eigenvalue"]]}
    for kind in ("simple_even_integer", "simple_odd_integer_only", "no_simple_integer"):
        groups[kind] = [row for row in candidates if row["root_class"] == kind]
    groups["odd_only_eight_distinct"] = [row for row in groups["simple_odd_integer_only"]
                                          if row["distinct_eigenvalue_count"] == 8]
    groups["odd_only_at_least_nine_distinct"] = [row for row in groups["simple_odd_integer_only"]
                                                 if row["distinct_eigenvalue_count"] >= 9]
    result = {
        "scope": "Complete classification and deck-size profile of the 232 new ordinary rational survivors between the saved 594/399 and 1124/631 states; no new rank-one screening",
        "input_sha256": {name: hashlib.sha256(content).hexdigest() for name, content in raw.items()},
        "classification_complete": True,
        "rank_one_screening_started": False,
        "deletion_records_read": False,
        "previous_rational_survivor_count": 399,
        "current_rational_survivor_count": 631,
        "new_rational_survivor_count": 232,
        "subset": {name: summary(rows) for name, rows in groups.items()},
        "candidate": candidates,
        "elapsed_classification_cpu_seconds": time.process_time() - started,
        "limitation": "Degree and deck sizes estimate workload but cannot bound exact LP branch counts or guarantee completion of all selected spectra within sixty CPU seconds",
    }
    (work / "spectral_rank_one_extension_profile.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("candidate", "subset")}, indent=2))
    for name, subset in result["subset"].items():
        print(name, {key: value for key, value in subset.items() if key != "source_id"})


if __name__ == "__main__":
    main()
