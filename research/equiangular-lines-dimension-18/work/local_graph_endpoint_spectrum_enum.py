"""Complete exact degree-eight spectral enumeration for the m=730,a=4 endpoint.

Run with DOT_SAGE=/private/tmp/lacia-endpoint-sage
uv run --no-project /usr/local/bin/sage -python <this-file> [--seconds 55].
The output's complete flag is essential. All root and coefficient bounds use AA.
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import time

from sage.all import AA, QQ, PolynomialRing, binomial
from spectral_modular_pattern import full_patterns


ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=55)
    args = parser.parse_args()
    started = time.monotonic()
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    order = 8
    patterns = full_patterns()
    count = Counter()
    leaves = []
    multiplier = t ** 4 * (t + 1) ** 3 * (2 * t ** 2 - 5 * t + 1)

    def normalized(coefficient, degree):
        return ring(sum(QQ(value) * binomial(degree, index) / binomial(order, index)
                        * t ** (degree - index) for index, value in enumerate(coefficient)))

    def visit(coefficient):
        if time.monotonic() - started > args.seconds:
            raise TimeoutError
        degree = len(coefficient) - 1
        count[degree] += 1
        current = normalized(coefficient, degree)
        roots = current.roots(AA, multiplicities=True)
        critical = sorted(root for root, multiplicity in roots for _ in range(multiplicity))
        assert len(critical) == degree
        if degree == order:
            assert current.is_monic() and all(c.denominator() == 1 for c in current)
            full = multiplier * current
            full_coefficient = [int(full[index]) for index in range(17, -1, -1)]
            assert full_coefficient[:3] == [2, -7, -4]
            leaves.append({"P_coefficient": coefficient, "P_factor": str(current.factor()),
                           "F_coefficient": full_coefficient, "F_factor": str(full.factor()),
                           "mod4_Euler_pass": tuple(c % 4 for c in full_coefficient) in patterns})
            return
        next_degree = degree + 1
        primitive = normalized(coefficient, next_degree)
        scale = binomial(order, next_degree)
        lower, upper = [], []
        for index, root in enumerate(critical, 1):
            endpoint = -primitive(root) * scale
            (lower if (next_degree - index) % 2 == 0 else upper).append(endpoint)
        first, last = int(max(lower).ceil()), int(min(upper).floor())
        for value in range(first, last + 1):
            visit(coefficient + [value])

    complete = True
    try:
        visit([1, -4, 4])
    except TimeoutError:
        complete = False
    result = {"complete": complete,
              "scope": "Monic totally real degree-eight P with root sum 4 and square sum 8; F=t^4(t+1)^3(2t^2-5t+1)P",
              "node_count": dict(sorted(count.items())), "P_count": len(leaves),
              "mod4_Euler_survivor_count": sum(row["mod4_Euler_pass"] for row in leaves),
              "polynomial": leaves, "elapsed_seconds": time.monotonic() - started}
    target = ROOT / ("local_graph_endpoint_spectrum.json" if complete else "local_graph_endpoint_spectrum.partial.json")
    target.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "polynomial"}, indent=2))
    for row in leaves:
        if row["mod4_Euler_pass"]:
            print(json.dumps(row))


if __name__ == "__main__":
    main()
