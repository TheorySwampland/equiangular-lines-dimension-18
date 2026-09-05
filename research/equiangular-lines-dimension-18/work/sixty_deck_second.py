"""Reconstruct two 59-to-58 deletion decks using exact algebraic interlacing.

Run with uv and the installed Sage Python. The 58-order normalized child
polynomial is monic integral; no sampled congruence-class table is used.
"""

import argparse
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import time

from sage.all import AA, QQ, PolynomialRing, binomial

from upper_spectrum import phase_one, rational_text


def coefficient_vector(poly, degree=None):
    if degree is None:
        degree = poly.degree()
    return [Fraction(str(poly[index])) for index in range(degree, -1, -1)]


def serialize_vector(vector):
    return [rational_text(value) for value in vector]


def enumerate_children(parent, started, seconds):
    ring = parent.parent()
    squarefree = parent.radical()
    forced = parent // squarefree
    assert parent == forced * squarefree
    assert forced.is_monic()
    assert all(value.denominator() == 1 for value in forced)
    degree = squarefree.degree() - 1
    # For (B - 11 I)/2 with B of order 59, each diagonal coordinate has
    # moments -11/2 and (58+121)/4 = 179/4.
    initial = [QQ(1), squarefree[degree] - QQ(11) / 2,
               squarefree[degree - 1] - QQ(11) * squarefree[degree] / 2
               + QQ(179) / 4]
    assert all(value.denominator() == 1 for value in initial)
    initial = list(map(int, initial))
    levels = {}
    for level in range(2, degree + 1):
        reference = squarefree.derivative(degree - level)
        roots = sorted(reference.roots(AA, multiplicities=False))
        assert len(roots) == level + 1
        rows = []
        for index, root in enumerate(roots):
            row = [AA(binomial(level, j) * binomial(degree, level)
                      / binomial(degree, j)) * root ** (level - j)
                   for j in range(level)]
            rows.append(((-1) ** (level - index), row))
        levels[level] = rows
    deck = []
    counts = Counter()

    def visit(prefix):
        if time.monotonic() - started > seconds:
            raise TimeoutError
        level = len(prefix)
        counts[level - 1] += 1
        if level > degree:
            # The final recursion level applies the original interlacing
            # inequalities, including equality at shared roots.
            deck.append(prefix)
            return
        lower = upper = None
        for sign, row in levels[level]:
            bound = -sum(value * coefficient for value, coefficient
                         in zip(row, prefix))
            if sign > 0:
                lower = bound if lower is None else max(lower, bound)
            else:
                upper = bound if upper is None else min(upper, bound)
        lo, hi = int(lower.ceil()), int(upper.floor())
        for value in range(lo, hi + 1):
            visit(prefix + [value])

    valid_initial = all(sign * (sum(value * coefficient for value, coefficient
                                    in zip(row, initial[:2])) + initial[2]) >= 0
                        for sign, row in levels[2])
    complete = True
    try:
        if valid_initial:
            visit(initial)
    except TimeoutError:
        complete = False
    target = coefficient_vector(parent.derivative() // forced, degree)
    result = {"complete": complete,
              "parent": serialize_vector(coefficient_vector(parent)),
              "squarefree": serialize_vector(coefficient_vector(squarefree)),
              "forced": serialize_vector(coefficient_vector(forced)),
              "initial": initial, "node_count": dict(sorted(counts.items())),
              "deck_size": len(deck), "deck": deck,
              "target": serialize_vector(target)}
    if complete:
        result["configuration"] = (phase_one(deck, target) if deck
                                   else {"status": "empty deck"})
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--output", default="sixty_deck_second_result.json")
    args = parser.parse_args()
    directory = Path(__file__).parent
    source = json.loads((directory / "sixty_deck_result.json").read_text())
    assert source["complete"] is True
    selected = {"exception_2": [2, -3, -12, 12],
                "exception_3": [2, 1, -10, -2, 6]}
    ring = PolynomialRing(QQ, "t")
    started = time.monotonic()
    records = []
    for entry in source["candidate"]:
        label = entry["source_label"]
        if label not in selected:
            continue
        numerator = selected[label]
        assert numerator in entry["deck"]
        forced = ring(list(reversed(entry["forced"])))
        parent = forced * ring(list(reversed(numerator))) / 2
        assert parent.degree() == 59 and parent.is_monic()
        record = enumerate_children(parent, started, args.seconds)
        record["source_label"] = label
        record["parent_numerator"] = numerator
        records.append(record)
        print(label, "complete", record["complete"], "deck", record["deck_size"],
              record.get("configuration", {}).get("status", "LP skipped"),
              "nodes", record["node_count"], flush=True)
        if not record["complete"]:
            break
    result = {"complete": len(records) == len(selected)
                          and all(record["complete"] for record in records),
              "scope": "Two necessary 59-to-58 decks: monic integer child normalization, fixed coordinate moments, and exact interlacing",
              "elapsed_seconds": time.monotonic() - started,
              "candidate": records}
    (directory / args.output).write_text(json.dumps(result, indent=2) + "\n")
    print("Elapsed seconds", result["elapsed_seconds"], flush=True)


if __name__ == "__main__":
    main()
