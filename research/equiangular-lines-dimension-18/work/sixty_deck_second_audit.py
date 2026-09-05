"""Independent spectral-measure audit of two 59-to-58 deletion decks.

Run using uv and the installed Sage Python, with --seconds 60.
The enumeration helper comes from the independent first-deck auditor; neither
deletion generator nor the simplex implementation is imported.  Its coefficient
bounds use three-support measures and only the original-root inequalities.
"""

import argparse
import json
from pathlib import Path
import time

from sage.all import QQ, PolynomialRing

from sixty_deck_audit import independent_deck, vector


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=60)
    args = parser.parse_args()
    directory = Path(__file__).parent
    first = json.loads((directory / "sixty_deck_result.json").read_text())
    second = json.loads((directory / "sixty_deck_second_result.json").read_text())
    assert first["complete"] and second["complete"]
    first_by_label = {record["source_label"]: record for record in first["candidate"]}
    assert {record["source_label"] for record in second["candidate"]} == {"exception_2", "exception_3"}
    assert len(second["candidate"]) == 2
    ring = PolynomialRing(QQ, "t")
    started = time.monotonic()
    reports = []
    complete = True
    for record in second["candidate"]:
        label = record["source_label"]
        ancestor = first_by_label[label]
        numerator = record["parent_numerator"]
        assert numerator in ancestor["deck"]
        first_forced = ring(list(reversed(ancestor["forced"])))
        parent = first_forced * ring(list(reversed(numerator))) / 2
        assert parent.is_monic() and parent.degree() == 59
        assert vector(parent) == [QQ(value) for value in record["parent"]]
        assert parent[58] == QQ(649) / 2
        assert parent[58] ** 2 - 2 * parent[57] == QQ(59 * 179) / 4
        forced = parent.gcd(parent.derivative())
        squarefree = parent // forced
        # A 58-order Seidel child has monic integral normalization.
        # A monic integral forced divisor gives a monic integral quotient.
        assert forced.is_monic() and all(value.denominator() == 1 for value in forced)
        assert vector(forced) == [QQ(value) for value in record["forced"]]
        assert vector(squarefree) == [QQ(value) for value in record["squarefree"]]
        target = vector(parent.derivative() // forced)
        assert target == [QQ(value) for value in record["target"]]
        try:
            deck, stats = independent_deck(parent, started, args.seconds,
                                           leading=1, second_moment=QQ(179) / 4,
                                           even_parent=False)
        except TimeoutError:
            complete = False
            print("Time limit reached while auditing", label, flush=True)
            break
        expected = [tuple(poly) for poly in record["deck"]]
        assert len(expected) == len(set(expected)) == record["deck_size"]
        assert deck == set(expected), (label, deck ^ set(expected))
        assert all(list(poly[:3]) == record["initial"] for poly in deck)
        configuration = record["configuration"]
        assert configuration["status"] == "infeasible"
        certificate = [QQ(value) for value in configuration["certificate"]]
        assert len(certificate) == len(target)
        evaluations = [sum(a * b for a, b in zip(poly, certificate)) for poly in deck]
        assert all(value >= 0 for value in evaluations)
        margin = sum(a * b for a, b in zip(target, certificate))
        assert margin == QQ(configuration["margin"]) < 0
        reports.append({"source_label": label, "deck_size": len(deck), **stats,
                        "minimum_certificate_evaluation": int(min(evaluations)),
                        "certificate_margin": int(margin)})
        print(label, "PASS", len(deck), "box", stats["box_volume"],
              "nodes", stats["node_count"], "margin", margin, flush=True)
    report = {"complete": complete, "method": "Three-support spectral-measure coefficient boxes and original-root interlacing",
              "elapsed_seconds": time.monotonic() - started,
              "candidate_count": len(reports), "deck_count": sum(record["deck_size"] for record in reports),
              "candidate": reports}
    (directory / "sixty_deck_second_audit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "candidate"}, indent=2))


if __name__ == "__main__":
    main()
