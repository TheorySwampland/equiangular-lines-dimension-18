"""Independent bounded enumeration of strong spectral polynomials with a3 <= 6.

All 377 factor cases are reconstructed from their moment and parity conditions.
No main enumeration checkpoint or frontier is read. A third-moment product bound
removes high-degree cases before an independent exact AA derivative recursion.
The output includes the honest remaining frontier if the time limit is reached.
"""

import argparse
from collections import Counter
from fractions import Fraction as Q
import json
from math import comb, isqrt
from pathlib import Path
import time

from sage.all import AA, QQ, PolynomialRing

from spectral_evaluation_pattern import filter_patterns
from spectral_modular_pattern import build_patterns, multiply, prefix_sets


def square_pattern(degree, zero, unit):
    a, b = zero % 2, unit % 2
    remaining = degree - 1 - a - b
    if remaining < 0 or remaining % 2:
        return []
    half_degree = remaining // 2
    answer = []
    for tail in range(1 << half_degree):
        half = (1 << half_degree) + tail
        value = sum(((half >> k) & 1) << (2 * k) for k in range(half_degree + 1)) << a
        if b:
            value ^= value << 1
        answer.append(value)
    return answer


def factor_cases():
    answer = []
    for zero in range(17):
        maximum = min(17 - zero, (324 * zero + 317) // 118)
        for degree in range(1, maximum + 1):
            unit = 17 - zero - degree
            for plus in range(unit + 1):
                minus = unit - plus
                first = Q(7, 2) - plus + minus
                second = Q(65, 4) - unit
                if degree * second < first * first:
                    continue
                if degree == 1:
                    if first * first != second:
                        continue
                    prefix = [2, int(-2 * first)]
                else:
                    value = first * first - second
                    assert value.denominator == 1
                    prefix = [2, int(-2 * first), int(value)]
                bits = 0
                for value in prefix:
                    bits = 2 * bits + value % 2
                if not any(
                    pattern >> (degree - len(prefix) + 1) == bits
                    for pattern in square_pattern(degree, zero, unit)
                ):
                    continue
                answer.append({
                    "zero": zero, "plus_one": plus, "minus_one": minus,
                    "degree": degree, "prefix": prefix,
                })
    return sorted(answer, key=lambda c: (c["degree"], c["zero"], c["plus_one"], c["minus_one"]))


def cubic_integer_interval(degree, b, c):
    a = (degree - 1) * b * b - 4 * degree * c
    assert a >= 0
    center = (degree - 2) * b * (6 * degree * c - (degree - 1) * b * b)
    radius = isqrt(((degree - 2) ** 2 * a ** 3) // (degree - 1))
    denominator = 12 * degree * degree
    return -((-(center - radius)) // denominator), (center + radius) // denominator


def product_square_upper(degree, second, third):
    """Exact upper bound for |R(0)|^2, or a negative moment impossibility.

    R has leading coefficient 2 and D real nonzero roots. Equality with a
    minimum required integer constant is retained by the caller.
    """
    second, third = Q(second), Q(third)
    if second <= 0:
        return Q(-1)
    if degree == 1:
        return 4 * second if third * third == second ** 3 else Q(-1)
    lower_extreme_square = (third / second) ** 2
    if lower_extreme_square >= second:
        return Q(0)
    if lower_extreme_square >= second / degree:
        return (4 * lower_extreme_square
                * ((second - lower_extreme_square) / (degree - 1)) ** (degree - 1))
    return 4 * (second / degree) ** degree


def multiplier(case):
    answer = [1]
    for _ in range(case["plus_one"]):
        answer = multiply(answer, [1, -1])
    for _ in range(case["minus_one"]):
        answer = multiply(answer, [1, 1])
    return answer + [0] * case["zero"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=45)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    started = time.monotonic()
    cases = factor_cases()
    assert len(cases) == 377
    patterns = filter_patterns(cases, build_patterns(cases))
    allowed = [prefix_sets(p, c["degree"]) for p, c in zip(patterns, cases)]
    multipliers = [multiplier(case) for case in cases]
    assert cubic_integer_interval(17, -7, -4) == (-1, 73)
    frontier = []
    seed_audit = []
    for index, case in enumerate(cases):
        degree = case["degree"]
        prefix = case["prefix"]
        multiple = multipliers[index]
        if degree < 3:
            full = multiply(multiple, prefix)
            targets = [(full[3], prefix)] if full[3] <= 6 else []
        else:
            lower, upper = cubic_integer_interval(degree, prefix[1], prefix[2])
            offset = sum(
                prefix[k] * multiple[3 - k]
                for k in range(3) if 0 <= 3 - k < len(multiple)
            )
            targets = [
                (target, prefix + [target - offset]) for target in range(-1, 7)
                if lower <= target - offset <= upper
            ]
        for target, seed in targets:
            if tuple(value % 4 for value in seed) not in allowed[index][len(seed) - 1]:
                continue
            second = Q(65, 4) - case["plus_one"] - case["minus_one"]
            third = Q(511 - 12 * target, 8) - case["plus_one"] + case["minus_one"]
            product_bound = product_square_upper(degree, second, third)
            rejected = product_bound < 1
            seed_audit.append({
                "case_index": index, "degree": degree, "a3": target,
                "prefix": seed, "S2": str(second), "S3": str(third),
                "constant_square_upper": str(product_bound), "excluded": rejected,
            })
            if not rejected:
                frontier.append([index, seed])
    frontier.reverse()
    seed_count = len(frontier)
    assert max(cases[index]["degree"] for index, _ in frontier) <= 8
    ring = PolynomialRing(QQ, "t")
    normalized_ratio = {
        (degree, length): [QQ(comb(length, k)) / comb(degree, k) for k in range(length + 1)]
        for degree in range(2, 9) for length in range(2, degree + 1)
    }
    completed = []
    seen = set()
    node_count = Counter()
    while frontier and time.monotonic() - started < args.seconds:
        index, coefficient = frontier.pop()
        case = cases[index]
        order = case["degree"]
        degree = len(coefficient) - 1
        node_count[degree] += 1
        if tuple(value % 4 for value in coefficient) not in allowed[index][degree]:
            continue
        if degree == 1:
            current = ring(list(reversed(coefficient)))
        else:
            current = ring(list(reversed([
                QQ(value) * normalized_ratio[order, degree][k]
                for k, value in enumerate(coefficient)
            ])))
        roots = current.roots(AA, multiplicities=True)
        critical = sorted(root for root, multiplicity in roots for _ in range(multiplicity))
        assert len(critical) == degree
        if degree == order:
            if current(0) and current(1) and current(-1):
                full = multiply(multipliers[index], coefficient)
                assert full[:3] == [2, -7, -4] and -1 <= full[3] <= 6
                key = tuple(full)
                assert key not in seen
                seen.add(key)
                completed.append({
                    "coefficient": full, "case_index": index, "a3": full[3],
                    "zero_multiplicity": case["zero"],
                    "plus_one_multiplicity": case["plus_one"],
                    "minus_one_multiplicity": case["minus_one"],
                    "residual_coefficient": coefficient,
                    "residual_factor": str(current.factor()),
                })
        else:
            next_degree = degree + 1
            primitive = current.integral() * next_degree
            scale = comb(order, next_degree)
            lower, upper = [], []
            for root_index, root in enumerate(critical, 1):
                endpoint = -primitive(root) * scale
                (lower if (next_degree - root_index) % 2 == 0 else upper).append(endpoint)
            first, last = int(max(lower).ceil()), int(min(upper).floor())
            for value in reversed(range(first, last + 1)):
                child = coefficient + [value]
                if tuple(a % 4 for a in child) in allowed[index][next_degree]:
                    frontier.append([index, child])
    result = {
        "scope": "All strong necessary degree-17 F with descending prefix [2,-7,-4] and a3 <= 6",
        "complete": not frontier,
        "elapsed_seconds": time.monotonic() - started,
        "case": cases,
        "case_count": len(cases),
        "full_a3_interval": [-1, 73],
        "target_a3_interval": [-1, 6],
        "cubic_pattern_seed_count": len(seed_audit),
        "product_bound_excluded_seed_count": sum(row["excluded"] for row in seed_audit),
        "seed_count": seed_count,
        "seed_audit": seed_audit,
        "node_count": dict(sorted(node_count.items())),
        "polynomial_count": len(completed),
        "polynomial": completed,
        "frontier": frontier,
        "arithmetic": "integer/Fraction preprocessing; exact Sage AA derivative interlacing",
        "scope_limit": "Real-rooted necessary spectral polynomials only; no Seidel realization or deletion test",
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        key: value for key, value in result.items()
        if key not in ("case", "seed_audit", "polynomial", "frontier")
    }, indent=2))


if __name__ == "__main__":
    main()
