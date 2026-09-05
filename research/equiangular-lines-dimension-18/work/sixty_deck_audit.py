"""Independent exact audit of the 60-to-59 deletion decks and certificates.

Run with the installed Sage Python through uv:
UV_CACHE_DIR=/tmp/equiangular-uv-cache DOT_SAGE=/tmp/equiangular-sage \
uv run --no-project /usr/local/bin/sage -python <this file> --seconds 60

This does not import the deck generator or its derivative-interlacing bounds.
It bounds coefficients using vertices of the nonnegative spectral-measure
polytope with its first two moments fixed.  Every vertex has support at most
three.  It then checks the resulting integer boxes using inequalities only
at the roots of the original squarefree polynomial.
"""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
import time

from sage.all import AA, GF, QQ, PolynomialRing


def vector(poly, degree=None):
    degree = poly.degree() if degree is None else degree
    return [poly[index] for index in range(degree, -1, -1)]


def independent_deck(parent, started, seconds, *, leading=2,
                     second_moment=45, even_parent=True):
    squarefree = parent // parent.gcd(parent.derivative())
    forced = parent // squarefree
    roots = sorted(squarefree.roots(AA, multiplicities=False))
    degree = squarefree.degree() - 1
    assert len(roots) == degree + 1
    omitted = []
    for root in roots:
        coefficients = [AA(1)]
        for coefficient in vector(squarefree)[1:-1]:
            coefficients.append(AA(coefficient) + root * coefficients[-1])
        assert squarefree(root) == 0
        omitted.append(coefficients)

    vertices = []
    for support in combinations(range(len(roots)), 3):
        weights = []
        for index in support:
            first, second = [roots[item] for item in support if item != index]
            weight = (second_moment + QQ(11) / 2 * (first + second) + first * second) / (
                (roots[index] - first) * (roots[index] - second)
            )
            weights.append(weight)
        if any(weight < 0 for weight in weights):
            continue
        assert sum(weights) == 1
        assert sum(weight * roots[index] for weight, index in zip(weights, support)) == -QQ(11) / 2
        assert sum(weight * roots[index] ** 2 for weight, index in zip(weights, support)) == second_moment
        vertices.append([
            leading * sum(weight * omitted[index][column]
                          for weight, index in zip(weights, support))
            for column in range(degree + 1)
        ])
    assert vertices
    initial = vertices[0][:3]
    assert all(vertex[:3] == initial for vertex in vertices)
    initial = [int(QQ(value)) for value in initial]
    assert vertices[0][:3] == initial
    bounds = [(int(min(vertex[column] for vertex in vertices).ceil()),
               int(max(vertex[column] for vertex in vertices).floor()))
              for column in range(3, degree + 1)]

    binary = PolynomialRing(GF(2), "t")
    forced_binary = binary(forced)
    parity = []
    for tail in product(range(2), repeat=degree - 2):
        coefficients = [value % 2 for value in initial] + list(tail)
        reduced = forced_binary * binary(list(reversed(coefficients)))
        # In characteristic two, being a monic square of degree 58 means
        # exactly that coefficient 58 is one and all odd powers vanish.
        if not even_parent or (reduced[58] == 1 and reduced.degree() == 58 and all(
                reduced[index] == 0 for index in range(1, 59, 2))):
            parity.append(coefficients)

    # All inequalities are sign_i * h(root_i) >= 0, with no derivatives.
    inequalities = []
    for index, root in enumerate(roots):
        sign = (-1) ** (degree - index)
        row = [sign * root ** (degree - column) for column in range(degree + 1)]
        fixed = sum(row[column] * initial[column] for column in range(3))
        inequalities.append((row[3:], fixed))
    best_tail = []
    for row, _ in inequalities:
        suffix = [AA(0)] * (len(bounds) + 1)
        for index in range(len(bounds) - 1, -1, -1):
            lo, hi = bounds[index]
            suffix[index] = suffix[index + 1] + max(row[index] * lo, row[index] * hi)
        best_tail.append(suffix)
    found = set()
    raw_count = 0
    rejected = Counter()
    nodes = 0

    def visit(tail, choices, current):
        nonlocal nodes, raw_count
        nodes += 1
        if time.monotonic() - started > seconds:
            raise TimeoutError
        depth = len(tail)
        if any(value + maximum[depth] < 0 for value, maximum in zip(current, best_tail)):
            return
        if depth == len(bounds):
            assert all(value >= 0 for value in current)
            raw_count += 1
            coefficients = initial + tail
            if not even_parent:
                found.add(tuple(coefficients))
                return
            full = forced * parent.parent()(list(reversed(coefficients)))
            # Recover P(z)=2 Q(z-6) coefficient-by-coefficient, independently
            # of the generator's polynomial substitution.  Here full=2 Q.
            shifted = {
                index: sum(full[59 - column] * comb(59 - column, index - column)
                           * (-6) ** (index - column)
                           for column in range(index + 1))
                for index in (3, 4, 5, 7)
            }
            assert shifted[4] % 2 == 0
            edge_residue = int(3 * shifted[3]) % 4
            matching_two = edge_residue * (edge_residue - 3) // 2
            if shifted[5] % 2 != matching_two % 2:
                rejected["matching_two"] += 1
                return
            matching_three = shifted[4] // 2 + comb(edge_residue + 1, 3)
            if shifted[7] % 2 != matching_three % 2:
                rejected["matching_three"] += 1
                return
            found.add(tuple(coefficients))
            return
        lo, hi = bounds[depth]
        for value in range(lo, hi + 1):
            next_choices = [choice for choice in choices if choice[depth + 3] == value % 2]
            if next_choices:
                visit(tail + [value], next_choices,
                      [value * row[depth] + fixed
                       for (row, _), fixed in zip(inequalities, current)])

    if parity:
        visit([], parity, [fixed for _, fixed in inequalities])
    volume = 1
    for lo, hi in bounds:
        volume *= max(0, hi - lo + 1)
    return found, {"vertex_count": len(vertices), "coefficient_box": bounds,
                   "box_volume": volume, "node_count": nodes,
                   "before_euler_count": raw_count, "rejected_euler": dict(rejected)}


def audit():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=60)
    args = parser.parse_args()
    directory = Path(__file__).parent
    source = json.loads((directory / "upper_sixty_polynomial.json").read_text())
    stored = json.loads((directory / "sixty_deck_result.json").read_text())
    assert source["complete"] and stored["complete"]
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    input_by_label = {entry["source_label"]: entry for entry in source["polynomial"]}
    assert len(input_by_label) == len(stored["candidate"]) == 44
    assert set(input_by_label) == {record["source_label"] for record in stored["candidate"]}
    started = time.monotonic()
    reports = []
    statuses = Counter()
    complete = True
    for record in stored["candidate"]:
        label = record["source_label"]
        residual = ring(list(reversed(input_by_label[label]["coefficient"])))
        parent = (t + 8) ** 42 * t ** 6 * residual
        forced = parent.gcd(parent.derivative())
        assert vector(forced) == record["forced"]
        assert vector(parent // forced) == record["squarefree"]
        target = vector(2 * (parent.derivative() // forced))
        assert target == record["target"]
        deck = [tuple(poly) for poly in record["deck"]]
        assert len(deck) == len(set(deck)) == record["deck_size"]
        try:
            independent, stats = independent_deck(parent, started, args.seconds)
        except TimeoutError:
            complete = False
            print("Time limit reached while auditing", label, flush=True)
            break
        assert independent == set(deck), (label, independent ^ set(deck))
        assert stats["rejected_euler"] == record["rejected_euler"]
        configuration = record["configuration"]
        status = configuration["status"]
        statuses[status] += 1
        if status == "infeasible":
            certificate = configuration["certificate"]
            assert all(sum(a * b for a, b in zip(poly, certificate)) >= 0 for poly in deck)
            margin = sum(a * b for a, b in zip(target, certificate))
            assert margin == QQ(configuration["margin"]) < 0
        elif status == "rationally feasible":
            assert status == "rationally feasible"
            witness = [(index, QQ(value)) for index, value in configuration["witness"]]
            assert all(value >= 0 for _, value in witness)
            assert all(sum(value * deck[index][column] for index, value in witness) == expected
                       for column, expected in enumerate(target))
        else:
            assert status == "empty deck" and not deck
        reports.append({"source_label": label, "deck_size": len(deck), **stats,
                        "certificate_status": status})
        print(label, "PASS", len(deck), "box", stats["box_volume"],
              "nodes", stats["node_count"], flush=True)
    report = {"complete": complete, "method": "Three-support spectral-measure coefficient boxes and original-root interlacing",
              "elapsed_seconds": time.monotonic() - started,
              "candidate_count": len(reports), "deck_count": sum(record["deck_size"] for record in reports),
              "certificate_status": dict(statuses), "candidate": reports}
    (directory / "sixty_deck_audit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "candidate"}, indent=2))


if __name__ == "__main__":
    audit()
