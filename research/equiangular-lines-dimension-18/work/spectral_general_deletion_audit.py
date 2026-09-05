"""Audit the completed deletion checks from the fixed a33a4a8 snapshot.

Run with the installed Sage Python through uv:
    UV_CACHE_DIR=/tmp/equiangular-uv-cache DOT_SAGE=/tmp/equiangular-sage \
    uv run --no-project /usr/local/bin/sage -python \
        research/equiangular-lines-dimension-18/work/spectral_general_deletion_audit.py \
        --seconds 10

This checks snapshot membership, normalization, all saved rational witnesses
and Farkas certificates, and independently re-enumerates four small decks
(one each with 4, 5, and 6 distinct eigenvalues, plus snapshot id 6).  It does not resume
screening or claim independent enumeration of every saved deck.
"""

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import time

from sage.all import QQ, PolynomialRing

from sixty_deck_audit import independent_deck


SNAPSHOT = Path("/private/tmp/spectral_general_deletion_a33a4a8.json")


def descending(polynomial):
    return [polynomial[index] for index in range(polynomial.degree(), -1, -1)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=10)
    args = parser.parse_args()
    started = time.monotonic()

    def budget_check():
        if time.monotonic() - started > args.seconds:
            raise TimeoutError("Independent audit budget exhausted")

    directory = Path(__file__).parent
    raw = SNAPSHOT.read_bytes()
    snapshot = json.loads(raw)
    stored_raw = (directory / "spectral_general_deletion_result.json").read_bytes()
    stored = json.loads(stored_raw)
    digest = hashlib.sha256(raw).hexdigest()
    assert stored["source_commit"] == "a33a4a8"
    assert digest == stored["source_sha256"]
    assert snapshot["complete"] is False
    assert stored["source_snapshot_complete"] is False
    assert stored["global_spectrum_coverage"] is False
    assert snapshot["polynomial_count"] == len(snapshot["polynomial"]) == 1639
    assert stored["input_candidate_count"] == 1639
    records = stored["candidate"]
    assert stored["completed_count"] == len(records) == 235
    identifiers = [record["source_id"] for record in records]
    assert len(set(identifiers)) == len(identifiers)
    remaining = stored["unprocessed_id"]
    assert len(remaining) == len(set(remaining)) == 1404
    assert set(identifiers).isdisjoint(remaining)
    assert set(identifiers) | set(remaining) == set(range(1, 1640))
    assert stored["interrupted_id"] == remaining[0] == 250

    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    statuses = Counter()
    eigenvalue_count = Counter()
    parents = {}
    excluded = []
    feasible = []
    audited = []
    for record in records:
        budget_check()
        identifier = record["source_id"]
        source = snapshot["polynomial"][identifier - 1]
        assert record["complete"] is True
        assert record["F_coefficient"] == source["coefficient"]
        residual = ring(list(reversed(source["coefficient"])))
        assert residual.degree() == 17
        assert [residual[17], residual[16], residual[15]] == [2, -7, -4]
        parent = (t + 8) ** 41 * t * residual / 2
        parents[identifier] = parent
        assert parent.degree() == 59 and parent.is_monic()
        assert parent[58] == QQ(649) / 2
        assert parent[58] ** 2 - 2 * parent[57] == QQ(10561) / 4
        forced = parent.gcd(parent.derivative())
        assert forced.is_monic()
        assert all(value.denominator() == 1 for value in forced)
        squarefree = parent // forced
        assert parent == forced * squarefree
        assert descending(squarefree) == list(map(QQ, record["squarefree"]))
        distinct = int(squarefree.degree())
        assert record["distinct_eigenvalue_count"] == distinct
        assert record["eleven_multiplicity"] == parent.valuation(t)
        assert record["eleven_multiplicity"] == source["zero_multiplicity"] + 1
        degree = distinct - 1
        initial = [QQ(1), squarefree[degree] - QQ(11) / 2,
                   squarefree[degree - 1] - QQ(11) * squarefree[degree] / 2
                   + QQ(179) / 4]
        assert initial == record["initial"]
        target_polynomial, remainder = parent.derivative().quo_rem(forced)
        assert remainder == 0
        assert descending(target_polynomial) == list(map(QQ, record["target"]))
        target = list(map(Fraction, record["target"]))
        assert target[0] == 59
        deck = record["deck"]
        assert len(deck) == len({tuple(poly) for poly in deck}) == record["deck_size"]
        assert all(len(poly) == degree + 1 and poly[:3] == record["initial"]
                   and all(type(value) is int for value in poly) for poly in deck)
        configuration = record["configuration"]
        status = configuration["status"]
        detail = {"source_id": identifier, "distinct_eigenvalue_count": distinct,
                  "deck_size": len(deck), "status": status}
        if status == "infeasible":
            certificate = configuration["certificate"]
            assert len(certificate) == len(target)
            assert all(type(value) is int for value in certificate)
            values = [sum(a * b for a, b in zip(poly, certificate)) for poly in deck]
            assert all(value >= 0 for value in values)
            margin = sum(a * b for a, b in zip(target, certificate))
            assert margin == Fraction(configuration["margin"]) < 0
            detail["minimum_deck_dot"] = min(values) if values else None
            detail["target_margin"] = str(margin)
            excluded.append(identifier)
        elif status == "rationally feasible":
            witness = [(index, Fraction(value)) for index, value in configuration["witness"]]
            assert len({index for index, _ in witness}) == len(witness)
            assert all(0 <= index < len(deck) and value >= 0 for index, value in witness)
            assert all(sum(value * deck[index][column] for index, value in witness) == expected
                       for column, expected in enumerate(target))
            assert sum(value for _, value in witness) == 59
            detail["witness_support"] = len(witness)
            feasible.append(identifier)
        else:
            assert status == "empty deck" and not deck
            excluded.append(identifier)
        statuses[status] += 1
        eigenvalue_count[distinct] += 1
        audited.append(detail)
    assert excluded == stored["excluded_id"] and len(excluded) == 74
    assert feasible == stored["rationally_feasible_id"] and len(feasible) == 161
    assert {str(key): value for key, value in eigenvalue_count.items()} == stored[
        "completed_distinct_eigenvalue_histogram"]
    print("PASS: all 235 snapshot memberships, normalizations, targets, and saved configurations.", flush=True)

    samples = []
    selected = []
    for distinct in (4, 5, 6):
        sample = min((record for record in records
                      if record["distinct_eigenvalue_count"] == distinct and record["deck_size"]),
                     key=lambda record: (record["deck_size"], record["source_id"]))
        selected.append(sample)
    extra = next(record for record in records if record["source_id"] == 6)
    assert extra["deck_size"] == 9
    selected.append(extra)
    assert len({sample["source_id"] for sample in selected}) == 4
    for sample in selected:
        budget_check()
        identifier = sample["source_id"]
        distinct = sample["distinct_eigenvalue_count"]
        independent, statistics = independent_deck(
            parents[identifier], started, args.seconds,
            leading=1, second_moment=QQ(179) / 4, even_parent=False,
        )
        assert independent == {tuple(poly) for poly in sample["deck"]}
        samples.append({"source_id": identifier, "distinct_eigenvalue_count": distinct,
                        "deck_size": len(independent), **statistics})
        print(f"PASS: independent small-deck enumeration for id={identifier}, "
              f"e={distinct}, deck={len(independent)}.", flush=True)
    budget_check()
    result = {
        "complete": True,
        "source_commit": "a33a4a8",
        "source_sha256": digest,
        "screening_result_sha256": hashlib.sha256(stored_raw).hexdigest(),
        "scope": "All 235 completed records: provenance, algebra, and saved certificates/witnesses; four small decks independently re-enumerated (ids 30, 1, 5, 6)",
        "global_spectrum_coverage": False,
        "all_decks_independently_reenumerated": False,
        "screening_resumed": False,
        "audited_count": len(audited),
        "excluded_count": len(excluded),
        "rationally_feasible_count": len(feasible),
        "unprocessed_count": len(remaining),
        "certificate_status": dict(statuses),
        "completed_distinct_eigenvalue_histogram": dict(sorted(eigenvalue_count.items())),
        "elapsed_seconds": time.monotonic() - started,
        "independent_deck_sample": samples,
        "candidate": audited,
    }
    (directory / "spectral_general_deletion_audit.json").write_text(
        json.dumps(result, indent=2) + "\n")
    print(f"Complete=True; excluded=74; rationally feasible=161; "
          f"unprocessed=1404; elapsed={result['elapsed_seconds']:.3f}s")


if __name__ == "__main__":
    main()
