"""Exact 60-to-59 Seidel deletion decks, with a documented time limit.

Run with uv and the installed Sage Python; dependencies are supplied by Sage.
This file leaves the established upper_* outputs untouched.
"""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import time

from sage.all import AA, GF, QQ, PolynomialRing, binomial

from upper_spectrum import phase_one


def coefficients(poly, degree=None):
    if degree is None:
        degree = poly.degree()
    return [int(poly[index]) for index in range(degree, -1, -1)]


def enumerate_deck(parent, started, seconds):
    ring = parent.parent()
    t = ring.gen()
    squarefree = parent.radical()
    forced = parent // squarefree
    degree = squarefree.degree() - 1
    # Resolvent moments at a coordinate: E[t]=-11/2 and E[t^2]=45.
    initial = [2, 2 * squarefree[degree] - 11,
               2 * squarefree[degree - 1] - 11 * squarefree[degree] + 90]
    assert all(value.denominator() == 1 for value in map(QQ, initial))
    initial = list(map(int, initial))
    binary_ring = PolynomialRing(GF(2), "t")
    forced_binary = binary_ring(forced)
    parity = []
    for suffix in product(range(2), repeat=max(0, degree - 2)):
        vector = tuple(value % 2 for value in initial) + suffix
        poly = binary_ring(list(reversed(vector)))
        # 2 Q modulo 2 is the derivative of an odd-order alternating
        # characteristic polynomial, hence a monic square of degree 58.
        transformed = forced_binary * poly
        if transformed.degree() == 58 and transformed.derivative().is_zero():
            parity.append(vector)
    levels = {}
    for level in range(2, degree + 1):
        reference = squarefree.derivative(degree - level)
        roots = sorted(reference.roots(AA, multiplicities=False))
        assert len(roots) == level + 1
        # Multiplying the normalized derivative by binom(degree,level)
        # gives coefficient 1 for the next integer to enumerate.
        rows = []
        for index, root in enumerate(roots):
            row = [AA(binomial(level, j) * binomial(degree, level)
                      / binomial(degree, j)) * root ** (level - j)
                   for j in range(level)]
            rows.append(((-1) ** (level - index), row))
        levels[level] = rows
    counts = Counter()
    deck = []
    rejected_euler = Counter()

    def euler_congruence(vector):
        # In the coordinate z=(lambda+1)/2=t+6, write
        # P(z)=2^-58 chi_B(2z-1)=2 z^59 + sum_i p_i z^(59-i).
        # Every odd-order switching class has an Euler graph representative.
        # Counting its two- and three-edge matchings gives two extra bits.
        poly = (forced * ring(list(reversed(vector))))(t - 6)
        p3, p4, p5, p7 = (int(poly[59 - index]) for index in (3, 4, 5, 7))
        assert p4 % 2 == 0  # Already follows from the mod-2 square condition.
        first = p5 % 2 == (p3 // 2) % 2
        second = p7 % 2 == (p4 // 2 + int(p3 % 4 == 2)) % 2
        if not first:
            rejected_euler["matching_two"] += 1
        elif not second:
            rejected_euler["matching_three"] += 1
        return first and second

    def visit(prefix, parity_choices):
        if time.monotonic() - started > seconds:
            raise TimeoutError
        level = len(prefix)
        counts[level - 1] += 1
        if level > degree:
            if euler_congruence(prefix):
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
            choices = [item for item in parity_choices if item[level] == value % 2]
            if choices:
                visit(prefix + [value], choices)

    # Fixed first three coefficients must already satisfy the degree-two
    # interlacing test.  It is also the entire test when degree is two.
    valid_initial = all(sign * (sum(value * coefficient for value, coefficient
                                    in zip(row, initial[:2])) + initial[2]) >= 0
                        for sign, row in levels[2])
    complete = True
    try:
        if valid_initial and parity:
            visit(initial, parity)
    except TimeoutError:
        complete = False
    target_poly = 2 * (parent.derivative() // forced)
    target = coefficients(target_poly, degree)
    return {"complete": complete, "squarefree": coefficients(squarefree),
            "forced": coefficients(forced), "parity": [list(item) for item in parity],
            "node_count": dict(sorted(counts.items())), "deck_size": len(deck),
            "rejected_euler": dict(rejected_euler), "deck": deck, "target": target}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--label", action="append")
    parser.add_argument("--output", default="sixty_deck_result.json")
    parser.add_argument("--skip-lp", action="store_true")
    args = parser.parse_args()
    directory = Path(__file__).parent
    source = json.loads((directory / "upper_sixty_polynomial.json").read_text())
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    records = []
    started = time.monotonic()
    complete = True
    for entry in source["polynomial"]:
        label = entry["source_label"]
        if args.label and label not in args.label:
            continue
        residual = ring(list(reversed(entry["coefficient"])))
        parent = (t + 8) ** 42 * t ** 6 * residual
        record = enumerate_deck(parent, started, args.seconds)
        record["source_label"] = label
        if record["complete"] and not args.skip_lp:
            record["configuration"] = phase_one(record["deck"], record["target"]) if record["deck"] else {"status": "empty deck"}
        records.append(record)
        print(label, "complete", record["complete"], "deck", record["deck_size"],
              "nodes", record["node_count"],
              record.get("configuration", {}).get("status", "LP skipped"), flush=True)
        if not record["complete"]:
            complete = False
            break
    result = {"complete": complete,
              "scope": "Necessary 60-to-59 deletion decks with 2h integral, mod-2 square, two Euler matching congruences, and exact interlacing; no mod-128 table used",
              "elapsed_seconds": time.monotonic() - started, "candidate": records}
    (directory / args.output).write_text(json.dumps(result, indent=2) + "\n")
    print("Elapsed seconds", result["elapsed_seconds"], flush=True)


if __name__ == "__main__":
    main()
