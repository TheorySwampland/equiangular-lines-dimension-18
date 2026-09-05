"""Independently enumerate all four deletion decks in the complete a3 <= 6 subclass.

Run through the installed Sage Python, for example:
    UV_CACHE_DIR=/tmp/equiangular-uv-cache DOT_SAGE=/tmp/equiangular-sage \
    uv run --no-project sage -python <this file> --seconds 20

The parent polynomials are rebuilt from their four explicit F coefficients.
The helper uses spectral-measure vertices supported on at most three roots,
coefficient boxes, and interlacing signs at the original squarefree roots.
Neither the deletion generator nor a main enumeration checkpoint is imported.
Saved Farkas certificates are tested against the independently enumerated decks.
"""

import argparse
import hashlib
import json
from pathlib import Path
import time

from sage.all import QQ, PolynomialRing

from sixty_deck_audit import independent_deck


EXPECTED = {28: 5, 30: 0, 121: 1, 122: 4}


def descending(polynomial):
    return [polynomial[index] for index in range(polynomial.degree(), -1, -1)]


def rational_text(value):
    value = QQ(value)
    return int(value) if value.denominator() == 1 else str(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=20)
    args = parser.parse_args()
    assert args.seconds > 0
    started = time.monotonic()

    def budget_check():
        if time.monotonic() - started > args.seconds:
            raise TimeoutError("Independent four-deck audit budget exhausted")

    directory = Path(__file__).resolve().parent
    enumeration_raw = (directory / "spectral_dense_base_enum.json").read_bytes()
    deletion_raw = (directory / "spectral_general_deletion_result.json").read_bytes()
    enumeration = json.loads(enumeration_raw)
    deletion = json.loads(deletion_raw)
    assert enumeration["complete"] is True and not enumeration["frontier"]
    assert enumeration["polynomial_count"] == len(enumeration["polynomial"]) == 4
    expected_polynomials = {
        tuple([2, -7, -4, a3] + [0] * 14) for a3 in EXPECTED.values()
    }
    assert {tuple(row["coefficient"]) for row in enumeration["polynomial"]} == expected_polynomials
    records = {row["source_id"]: row for row in deletion["candidate"]}
    assert len(records) == len(deletion["candidate"])
    assert all(identifier in records for identifier in EXPECTED)

    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    report = []
    complete = True
    for identifier, a3 in EXPECTED.items():
        try:
            budget_check()
            record = records[identifier]
            coefficient = [2, -7, -4, a3] + [0] * 14
            assert record["complete"] is True
            assert record["F_coefficient"] == coefficient
            residual = ring(list(reversed(coefficient)))
            parent = (t + 8) ** 41 * t * residual / 2
            assert parent.degree() == 59 and parent.is_monic()
            assert parent.valuation(t + 8) == 41
            assert parent[58] == QQ(649) / 2
            assert parent[58] ** 2 - 2 * parent[57] == QQ(10561) / 4
            characteristic = ring(2 ** 59 * parent((t - 11) / 2))
            assert characteristic.is_monic() and characteristic.degree() == 59
            assert all(value.denominator() == 1 for value in characteristic)
            assert characteristic[58] == 0 and -2 * characteristic[57] == 3422

            forced = parent.gcd(parent.derivative())
            squarefree = parent // forced
            assert forced.is_monic()
            assert all(value.denominator() == 1 for value in forced)
            assert parent == forced * squarefree
            assert squarefree.gcd(squarefree.derivative()) == 1
            assert descending(squarefree) == list(map(QQ, record["squarefree"]))
            distinct = int(squarefree.degree())
            assert distinct == record["distinct_eigenvalue_count"]
            assert parent.valuation(t) == record["eleven_multiplicity"]
            degree = distinct - 1
            initial = [QQ(1), squarefree[degree] - QQ(11) / 2,
                       squarefree[degree - 1] - QQ(11) * squarefree[degree] / 2
                       + QQ(179) / 4]
            assert initial == record["initial"] == [1, -1, -10]
            target_polynomial, remainder = parent.derivative().quo_rem(forced)
            assert remainder == 0
            target = descending(target_polynomial)
            assert target == list(map(QQ, record["target"])) and target[0] == 59

            independent, statistics = independent_deck(
                parent, started, args.seconds,
                leading=1, second_moment=QQ(179) / 4, even_parent=False,
            )
            saved_deck = {tuple(poly) for poly in record["deck"]}
            assert len(saved_deck) == len(record["deck"]) == record["deck_size"]
            assert independent == saved_deck, (identifier, independent ^ saved_deck)
            deck = sorted(independent)
            assert statistics["before_euler_count"] == len(deck)
            assert not statistics["rejected_euler"]
            for polynomial in deck:
                assert len(polynomial) == degree + 1 and list(polynomial[:3]) == initial
                assert all(type(value) is int for value in polynomial)
                child = forced * ring(list(reversed(polynomial)))
                assert child.degree() == 58 and child.is_monic()
                assert all(value.denominator() == 1 for value in child)
                # These are exactly trace 0 and trace-square 58*57 after x=2t+11.
                assert child[57] == 319
                assert child[57] ** 2 - 2 * child[56] == 2581

            configuration = record["configuration"]
            assert configuration["status"] == "infeasible"
            certificate = configuration["certificate"]
            assert len(certificate) == len(target)
            assert all(type(value) is int for value in certificate)
            values = [sum(a * b for a, b in zip(poly, certificate)) for poly in deck]
            assert all(value >= 0 for value in values)
            margin = sum(a * b for a, b in zip(target, certificate))
            assert margin == QQ(configuration["margin"]) < 0
            budget_check()
        except TimeoutError:
            complete = False
            print(f"Time limit reached while auditing id={identifier}", flush=True)
            break

        report.append({
            "source_id": identifier,
            "a3": a3,
            "complete_deck_independently_reenumerated": True,
            "F_coefficient": coefficient,
            "distinct_eigenvalue_count": distinct,
            "forced_degree": int(forced.degree()),
            "squarefree": [rational_text(value) for value in descending(squarefree)],
            "initial": [int(value) for value in initial],
            "target": [rational_text(value) for value in target],
            "deck_size": len(deck),
            "deck": [list(poly) for poly in deck],
            **statistics,
            "certificate": certificate,
            "certificate_value_on_sorted_deck": values,
            "target_margin": rational_text(margin),
            "status": "independently verified infeasible",
        })
        print(f"id={identifier}: PASS; deck={len(deck)}; margin={margin}; "
              f"box={statistics['box_volume']}; nodes={statistics['node_count']}", flush=True)

    result = {
        "complete": complete and len(report) == len(EXPECTED),
        "scope": "All four complete deletion decks for the independently enumerated a3 <= 6 subclass; no global spectral enumeration claim",
        "method": "Explicit normalized parents, support-at-most-three spectral-measure coefficient boxes, original-root interlacing, and direct Farkas verification",
        "enumeration_sha256": hashlib.sha256(enumeration_raw).hexdigest(),
        "deletion_result_sha256": hashlib.sha256(deletion_raw).hexdigest(),
        "audit_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "independent_helper_sha256": hashlib.sha256((directory / "sixty_deck_audit.py").read_bytes()).hexdigest(),
        "expected_source_id": list(EXPECTED),
        "unprocessed_source_id": [identifier for identifier in EXPECTED
                                  if identifier not in {row["source_id"] for row in report}],
        "normalization": {
            "parent": "P(t)=2^-59 p(2t+11)=(t+8)^41*t*F(t)/2",
            "parent_degree": 59, "parent_trace": 0, "parent_trace_square": 3422,
            "child_degree": 58, "child_trace": 0, "child_trace_square": 3306,
            "spectral_measure_moment": [1, "-11/2", "179/4"],
        },
        "elapsed_seconds": time.monotonic() - started,
        "seconds_budget": args.seconds,
        "candidate_count": len(report),
        "deck_count": sum(row["deck_size"] for row in report),
        "node_count": sum(row["node_count"] for row in report),
        "candidate": report,
    }
    (directory / "spectral_dense_base_deck_audit.json").write_text(
        json.dumps(result, indent=2) + "\n")
    print(f"Complete={result['complete']}; candidates={len(report)}; "
          f"deck={result['deck_count']}; elapsed={result['elapsed_seconds']:.3f}s")


if __name__ == "__main__":
    main()
