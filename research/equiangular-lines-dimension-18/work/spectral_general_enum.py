"""Exact general 59-line necessary-polynomial enumeration.

This includes nonintegral Seidel eigenvalues. A finished search enumerates every
degree-17 polynomial F in Z[t] with leading coefficients [2, -7, -4], all roots
real, and F modulo 2 a square. These are necessary, not sufficient, conditions.

Use the installed Sage Python through uv. A timed-out run writes a resumable
partial file and never writes the completed-result path.
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import time

from sage.all import AA, QQ, PolynomialRing, binomial


ORDER = 17
PREFIX = [2, -7, -4]
SCOPE = (
    "All degree-17 integer polynomials F with leading coefficients [2,-7,-4], "
    "all roots real, and F modulo 2 a square; necessary general 59-line spectra"
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--resume", type=Path)
    args = parser.parse_args()
    ring = PolynomialRing(QQ, "t")
    ratios = {
        degree: [QQ(binomial(degree, index)) / binomial(ORDER, index)
                 for index in range(degree + 1)]
        for degree in range(2, ORDER + 1)
    }
    counts = Counter()
    completed = []
    frontier = [PREFIX]
    previous_seconds = 0.0
    if args.resume:
        saved = json.loads(args.resume.read_text())
        assert saved["scope"] == SCOPE and not saved["complete"]
        counts.update({int(key): value for key, value in saved["node_count"].items()})
        completed = saved["polynomial"]
        frontier = saved["frontier"]
        previous_seconds = saved["elapsed_seconds"]
    started = time.monotonic()
    reported = started

    while frontier and time.monotonic() - started < args.seconds:
        coefficients = frontier.pop()
        degree = len(coefficients) - 1
        counts[degree] += 1
        current = ring(list(reversed([
            QQ(value) * ratios[degree][index]
            for index, value in enumerate(coefficients)
        ])))
        roots = current.roots(AA, multiplicities=True)
        critical = sorted(root for root, multiplicity in roots for _ in range(multiplicity))
        assert len(critical) == degree
        if degree == ORDER:
            assert all(value.denominator() == 1 for value in current)
            assert all(coefficients[index] % 2 == 0 for index in range(0, ORDER + 1, 2))
            completed.append({
                "coefficient": coefficients,
                "factor": str(current.factor()),
            })
        else:
            next_degree = degree + 1
            primitive = current.integral() * next_degree
            scale = binomial(ORDER, next_degree)
            lower = []
            upper = []
            for index, root in enumerate(critical, 1):
                endpoint = -primitive(root) * scale
                if (next_degree - index) % 2 == 0:
                    lower.append(endpoint)
                else:
                    upper.append(endpoint)
            lower_bound = int(max(lower).ceil())
            upper_bound = int(min(upper).floor())
            # The coefficient of t^(17-index) is even when that power is odd.
            step = 2 if next_degree % 2 == 0 else 1
            if step == 2:
                lower_bound += lower_bound % 2
            values = range(lower_bound, upper_bound + 1, step)
            frontier.extend(coefficients + [value] for value in reversed(values))
        now = time.monotonic()
        if now - reported >= 10:
            print(json.dumps({
                "elapsed_seconds": round(previous_seconds + now - started, 3),
                "node_count": dict(sorted(counts.items())),
                "polynomial_count": len(completed),
                "frontier_count": len(frontier),
            }), flush=True)
            reported = now

    complete = not frontier
    elapsed = previous_seconds + time.monotonic() - started
    result = {
        "complete": complete,
        "scope": SCOPE,
        "arithmetic": "Sage AA exact algebraic real roots and exact integer bounds",
        "node_count": dict(sorted(counts.items())),
        "polynomial_count": len(completed),
        "elapsed_seconds": elapsed,
        "polynomial": completed,
    }
    if not complete:
        result["frontier"] = frontier
    path = Path(__file__).with_name(
        "spectral_general_enum.json" if complete else "spectral_general_enum.partial.json"
    )
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        key: value for key, value in result.items() if key not in ("polynomial", "frontier")
    }, indent=2), flush=True)
    print("Result:", path.name, flush=True)


if __name__ == "__main__":
    main()
