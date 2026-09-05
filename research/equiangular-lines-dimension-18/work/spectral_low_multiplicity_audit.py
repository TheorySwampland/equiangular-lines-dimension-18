"""Independently audit the three specified 59-order spectra A, B, and C.

Run with the installed Sage Python through uv:
    UV_CACHE_DIR=/tmp/equiangular-uv-cache DOT_SAGE=/tmp/equiangular-sage \
    uv run --no-project /usr/local/bin/sage -python \
        research/equiangular-lines-dimension-18/work/spectral_low_multiplicity_audit.py \
        --seconds 60

Parents are constructed directly from separately derived normalized factors,
without importing the generator.  Deletion decks are independently enumerated
using three-support spectral-measure vertices, coefficient boxes, and the
original-root inequalities from sixty_deck_audit.py.  Every Farkas certificate
is checked directly against that independently recovered deck and target.
Global coverage of multiplicity-three spectra is a separate assertion.
"""

import argparse
import json
from pathlib import Path
import time

from sage.all import QQ, PolynomialRing

from sixty_deck_audit import independent_deck


def descending(poly):
    return [poly[index] for index in range(poly.degree(), -1, -1)]


def rational_text(value):
    return int(value) if value.denominator() == 1 else str(value)


def normalized_parent(ring):
    """The variable is t=(x-11)/2 and each parent is 2^-59 p(2t+11)."""
    t = ring.gen()
    common = (t + 8) ** 41 * t ** 3
    return {
        "A": common * (t + 1) ** 4 * (t - 1) ** 9
        * (t * t + QQ(3) / 2 * t - QQ(1) / 2),
        "B": common * (t + 1) ** 4 * (t + QQ(1) / 2) * (t - 1) ** 6
        * (t * t - t - 1) ** 2,
        "C": common * (t + 1) ** 2 * (t + QQ(1) / 2) * (t - 1) ** 8
        * (t * t + t - 1) ** 2,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=60)
    args = parser.parse_args()
    directory = Path(__file__).parent
    source = json.loads((directory / "spectral_low_multiplicity_result.json").read_text())
    assert source["complete"] is True
    records = {record["label"]: record for record in source["candidate"]}
    assert len(source["candidate"]) == len(records) == 3
    assert set(records) == {"A", "B", "C"}
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    expected_initial = {"A": [1, 4, 3], "B": [1, 2, -3], "C": [1, 4, 3]}
    expected_size = {"A": 4, "B": 1, "C": 4}
    started = time.monotonic()
    report = []
    complete = True
    for label, parent in normalized_parent(ring).items():
        record = records[label]
        assert record["complete"] is True
        characteristic = ring(2 ** 59 * parent((t - 11) / 2))
        assert characteristic.degree() == 59 and characteristic.is_monic()
        assert all(value.denominator() == 1 for value in characteristic)
        assert characteristic[58] == 0
        assert -2 * characteristic[57] == 3422
        assert characteristic.valuation(t - 11) == 3
        assert parent[58] == QQ(649) / 2
        assert parent[58] ** 2 - 2 * parent[57] == QQ(10561) / 4
        assert descending(parent) == list(map(QQ, record["parent"]))
        forced = parent.gcd(parent.derivative())
        squarefree = parent // forced
        assert forced.is_monic()
        assert all(value.denominator() == 1 for value in forced)
        assert descending(forced) == list(map(QQ, record["forced"]))
        assert descending(squarefree) == list(map(QQ, record["squarefree"]))
        target = descending(parent.derivative() // forced)
        assert target == list(map(QQ, record["target"]))
        assert target[0] == 59
        assert record["initial"] == expected_initial[label]
        deck = {tuple(poly) for poly in record["deck"]}
        assert len(deck) == len(record["deck"]) == record["deck_size"] == expected_size[label]
        try:
            independent, statistics = independent_deck(
                parent, started, args.seconds,
                leading=1, second_moment=QQ(179) / 4, even_parent=False,
            )
        except TimeoutError:
            complete = False
            print(f"Time limit reached while auditing {label}", flush=True)
            break
        assert independent == deck, (label, independent ^ deck)
        assert all(poly[:3] == tuple(expected_initial[label]) for poly in independent)
        configuration = record["configuration"]
        assert configuration["status"] == "infeasible"
        certificate = list(map(QQ, configuration["certificate"]))
        assert len(certificate) == len(target)
        values = [sum(a * b for a, b in zip(poly, certificate))
                  for poly in sorted(independent)]
        assert all(value >= 0 for value in values)
        margin = sum(a * b for a, b in zip(target, certificate))
        assert margin == QQ(configuration["margin"]) < 0
        report.append({
            "label": label,
            "degree": 59,
            "trace": 0,
            "trace_square": 3422,
            "multiplicity_at_11": 3,
            "initial": expected_initial[label],
            "deck_size": len(independent),
            **statistics,
            "certificate": [rational_text(value) for value in certificate],
            "certificate_value_on_sorted_deck": [rational_text(value) for value in values],
            "target_margin": rational_text(margin),
            "status": "independently verified infeasible",
        })
        print(f"{label}: PASS; deck={len(independent)}; margin={margin}; "
              f"box={statistics['box_volume']}; nodes={statistics['node_count']}", flush=True)
    result = {
        "complete": complete and len(report) == 3,
        "scope": "The three specified 59-order spectra A/B/C; global multiplicity coverage is separate",
        "method": "Independent normalized factor construction, spectral-measure coefficient boxes, original-root interlacing, and direct Farkas verification",
        "elapsed_seconds": time.monotonic() - started,
        "candidate_count": len(report),
        "candidate": report,
    }
    (directory / "spectral_low_multiplicity_audit.json").write_text(
        json.dumps(result, indent=2) + "\n")
    print(f"Complete={result['complete']}; elapsed={result['elapsed_seconds']:.3f}s")


if __name__ == "__main__":
    main()
