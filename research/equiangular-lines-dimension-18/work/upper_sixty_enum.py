"""Enumerate monic totally real degree-12 integer polynomials with p1=6, p2=12.

Run with the installed Sage Python through uv:
UV_CACHE_DIR=/tmp/equiangular-uv-cache DOT_SAGE=/tmp/equiangular-sage \
uv run --no-project /usr/local/bin/sage -python <this file> [--seconds <seconds>]

Every bound uses Sage's exact real algebraic field AA, never float roots.
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import time

from sage.all import AA, QQ, PolynomialRing, binomial


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=60)
    args = parser.parse_args()
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    order = 12
    counts = Counter()
    completed = []
    started = time.monotonic()

    def normalized(coefficients, degree):
        return ring(sum(QQ(value) * binomial(degree, index) / binomial(order, index)
                        * t ** (degree - index)
                        for index, value in enumerate(coefficients)))

    def visit(coefficients):
        if time.monotonic() - started > args.seconds:
            raise TimeoutError
        degree = len(coefficients) - 1
        counts[degree] += 1
        current = normalized(coefficients, degree)
        roots = sorted(current.roots(AA, multiplicities=True))
        critical = [root for root, multiplicity in roots for _ in range(multiplicity)]
        assert len(critical) == degree
        if degree == order:
            assert current.is_monic() and all(value.denominator() == 1 for value in current)
            completed.append({"coefficient": [int(value) for value in coefficients],
                              "factor": str(current.factor())})
            return
        next_degree = degree + 1
        primitive = normalized(coefficients, next_degree)
        scale = binomial(order, next_degree)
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
        for value in range(lower_bound, upper_bound + 1):
            visit(coefficients + [value])

    complete = True
    try:
        visit([1, -6, 12])
    except TimeoutError:
        complete = False
    result = {"complete": complete,
              "scope": "monic degree-12 integer polynomials with all real roots, sum 6, square sum 12",
              "node_count": dict(sorted(counts.items())),
              "polynomial_count": len(completed), "polynomial": completed}
    if complete:
        # Independently compare the enumerated set with all 39 table entries
        # and the five separately listed candidates in the local input source.
        source = Path(__file__).parents[1] / "input/arxiv-2206.04267v2/source/arXivJV.tex"
        table = re.findall(r"^\s*(\d+)\.\\[^$]*\$([^$]+)\$", source.read_text(), re.MULTILINE)
        assert len(table) == 39
        source_polynomials = {}
        for index, latex in table:
            assert re.fullmatch(r"[x0-9()+\-^{}\s]+", latex)
            expression = re.sub(r"\^\{(\d+)\}", r"^\1", latex)
            expression = re.sub(r"\s+", "", expression)
            expression = expression.replace(")(", ")*(")
            expression = re.sub(r"(\^\d+)\(", r"\1*(", expression)
            expression = re.sub(r"(\d)x", r"\1*x", expression).replace("^", "**")
            full = ring(eval(expression, {"__builtins__": {}}, {"x": t}))
            residual = full // ((t + 5) ** 42 * (t - 11) ** 6)
            transformed = ring(residual(2 * t + 11) / 2 ** 12)
            source_polynomials[tuple(int(value) for value in reversed(transformed.list()))] = "table_" + index
        extras = [
            (t - 9) ** 3 * (t - 13) ** 9,
            (t - 11) ** 8 * (t - 13) ** 3 * (t - 17),
            (t - 9) ** 2 * (t - 11) ** 3 * (t - 13) ** 6 * (t - 15),
            (t - 11) ** 4 * (t - 13) ** 6 * (t * t - 22 * t + 109),
            (t - 11) ** 9 * (t - 15) ** 3,
        ]
        for index, residual in enumerate(extras, 1):
            transformed = ring(residual(2 * t + 11) / 2 ** 12)
            source_polynomials[tuple(int(value) for value in reversed(transformed.list()))] = "exception_" + str(index)
        assert len(source_polynomials) == 44
        assert set(source_polynomials) == {tuple(item["coefficient"]) for item in completed}
        for item in completed:
            item["source_label"] = source_polynomials[tuple(item["coefficient"])]
        result["local_source_match"] = "Exact equality with the 39 table entries and 5 exceptions"
    name = "upper_sixty_polynomial.json" if complete else "upper_sixty_partial.json"
    Path(__file__).with_name(name).write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "polynomial"}, indent=2))
    print("Elapsed seconds:", time.monotonic() - started)


if __name__ == "__main__":
    main()
