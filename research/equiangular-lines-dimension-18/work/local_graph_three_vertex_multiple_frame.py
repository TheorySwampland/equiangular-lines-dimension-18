"""Exact eight-operator necessary conditions for two distinct bad types.

Only tiny multiplicity and moment lists are enumerated, never graphs.
"""

from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
from math import lcm
from pathlib import Path
import json
import time


BASE = Path(__file__).with_name("local_graph_three_vertex_frame.py")
SPEC = spec_from_file_location("five_frame", BASE)
FIVE = module_from_spec(SPEC)
SPEC.loader.exec_module(FIVE)


def weak_compositions(total, parts):
    if parts == 1:
        yield (total,)
    else:
        for first in range(total + 1):
            for tail in weak_compositions(total - first, parts - 1):
                yield (first,) + tail


def bad_projections(a, b):
    output = []
    for i, count in enumerate(a, 1):
        vector = [0] * 5
        for j in range(1, 4):
            if i != j:
                vector[j] = -1
        vector[4] = -1
        output.extend([vector] * count)
    for i, count in enumerate(b, 1):
        vector = [-1, 0, 0, 0, 1]
        vector[i] = 1
        output.extend([vector] * count)
    return output


def scaled_inverse(n, losses):
    """Return a scaled inverse, or an effective generalized inverse plus null vector."""
    diagonal = [13 * (ni * (24 - ni) - 8 * d) for ni, d in zip(n, losses)]
    f = 1 - sum(Fraction(3 * ni * ni, di) for ni, di in zip(n, diagonal))
    if f < 0:
        raise ValueError("Five-frame block is not positive semidefinite.")
    inverse = [[Fraction(i == j, diagonal[i])
                + (Fraction(3 * n[i] * n[j], diagonal[i] * diagonal[j]) / f if f else 0)
                for j in range(5)] for i in range(5)]
    scale = lcm(*(entry.denominator for row in inverse for entry in row))
    null = [Fraction(ni, di) for ni, di in zip(n, diagonal)] if not f else None
    return [[int(entry * scale) for entry in row] for row in inverse], scale, null


def moment_pool(n, dot, r, coefficients):
    """All diagonal moments and means from admissible single-vector pairings."""
    allowed = [(-1, 1) if d == 0 else (0, -2 * d) for d in dot]
    pairs = [v for v in product(allowed[0], allowed[1])
             if 2 * sum(x * x for x in v) - 2 * r * v[0] * v[1] <= 4 * (4 - r * r)
             and all(c[0] * v[0] + c[1] * v[1] in choices
                     for c, choices in zip(coefficients, allowed))]
    pool = {}
    for counts in weak_compositions(n, len(pairs)):
        means = tuple(sum(count * v[j] for count, v in zip(counts, pairs)) for j in range(2))
        moments = tuple(sum(count * v[j] ** 2 for count, v in zip(counts, pairs)) for j in range(2))
        moments += (sum(count * v[0] * v[1] for count, v in zip(counts, pairs)),)
        pool.setdefault(moments, set()).add(means)
    return pool


def options_for_loss(pool, delta, r):
    answer = []
    for moments, means in pool.items():
        kept = {m for m in means
                if 2 * sum(x * x for x in m) - 2 * r * m[0] * m[1]
                <= 4 * delta * (4 - r * r)}
        if kept:
            answer.append((moments, kept))
    return answer


def quadratic(left, matrix, right):
    return sum(left[i] * matrix[i][j] * right[j] for i in range(5) for j in range(5))


def psd_three(a, b, c, d, e, f):
    if min(a, d, f) < 0:
        return False
    if a * d < b * b or a * f < c * c or d * f < e * e:
        return False
    return a * d * f + 2 * b * c * e - a * e * e - d * c * c - f * b * b >= 0


def has_total_mean(sets, target):
    possible = {(0, 0)}
    for choices in sets:
        possible = {(u[0] + v[0], u[1] + v[1]) for u in possible for v in choices}
    return target in possible


def rank_two_data(row):
    projections = bad_projections(row["A"], row["B"])
    types = [0] * sum(row["A"]) + [1] * sum(row["B"])
    count = len(types)
    gram = [[2 if i == j else
             (1 if types[i] == types[j] else -1)
             - sum(x * y for x, y in zip(projections[i], projections[j]))
             for j in range(count)] for i in range(count)]
    basis = next(((i, j) for i, j in combinations(range(count), 2)
                  if abs(gram[i][j]) < 2), None)
    if basis is None:
        return None
    first, second = basis
    r = gram[first][second]
    coefficients = [(Fraction(2 * gram[i][first] - r * gram[i][second], 4 - r * r),
                     Fraction(2 * gram[i][second] - r * gram[i][first], 4 - r * r))
                    for i in range(count)]
    if any(2 * c[0] ** 2 + 2 * r * c[0] * c[1] + 2 * c[1] ** 2 != 2
           for c in coefficients):
        return None
    order = [first, second] + [i for i in range(count) if i not in basis]
    return ([projections[i] for i in order], r, [coefficients[i] for i in order],
            (-sum(gram[first]), -sum(gram[second])))


def check_pattern(row, deadline):
    n = row["good_sizes"]
    a, b = row["A"], row["B"]
    projections, r, coefficients, total_mean = rank_two_data(row)
    good_dot = [[(-1 if i < 4 else 1) * p[i] for p in projections] for i in range(5)]
    pools = [moment_pool(ni, dot, r, coefficients) for ni, dot in zip(n, good_dot)]
    report = {"A": a, "B": b, "good_sizes": n, "bad_residual_inner_product": r,
              "loss_count": 0, "moment_cases": 0, "seven_psd_cases": 0, "psd_cases": 0,
              "psd_and_total_mean_cases": 0, "surviving_losses": [],
              "first_witness": None, "complete": True}
    for losses in FIVE.frame_losses(n):
        options = [options_for_loss(pool, d, r) for pool, d in zip(pools, losses)]
        report["loss_count"] += 1
        inverse, scale, null = scaled_inverse(n, losses)
        survived = False
        for chosen in product(*options):
            report["moment_cases"] += 1
            if report["moment_cases"] % 1000 == 0 and time.process_time() > deadline:
                report["complete"] = False
                return report
            cross = [[13 * chosen[i][0][j] - 8 * n[i] for i in range(5)] for j in range(2)]
            if null and any(sum(x * y for x, y in zip(null, column)) for column in cross):
                continue
            s00 = 48 * scale - quadratic(cross[0], inverse, cross[0])
            if s00 < 0:
                continue
            s11 = 48 * scale - quadratic(cross[1], inverse, cross[1])
            if s11 < 0:
                continue
            s01 = (13 * r * r - 4) * scale - quadratic(cross[0], inverse, cross[1])
            if s00 * s11 < s01 * s01:
                continue
            report["seven_psd_cases"] += 1
            mixed = [26 * chosen[i][0][2] - 8 * n[i] * r for i in range(5)]
            if null and sum(x * y for x, y in zip(null, mixed)):
                continue
            s02 = 48 * r * scale - quadratic(cross[0], inverse, mixed)
            s12 = 48 * r * scale - quadratic(cross[1], inverse, mixed)
            s22 = (104 + 22 * r * r) * scale - quadratic(mixed, inverse, mixed)
            if not psd_three(s00, s01, s02, s11, s12, s22):
                continue
            report["psd_cases"] += 1
            if not has_total_mean([entry[1] for entry in chosen], total_mean):
                continue
            report["psd_and_total_mean_cases"] += 1
            survived = True
            if report["first_witness"] is None:
                report["first_witness"] = {"losses": losses,
                                           "bad_frame_cross": [entry[0] for entry in chosen]}
        if survived:
            report["surviving_losses"].append(losses)
    return report


def main():
    start = time.process_time()
    rows = json.loads(BASE.with_suffix(".json").read_text())["patterns"]
    selected = [row for row in rows if row["excluded_by"] is None
                and rank_two_data(row) is not None]
    report = {"scope": "Necessary eight-centered-operator and class-mean conditions.",
              "cpu_limit_seconds": 60, "patterns": []}
    for row in selected:
        result = check_pattern(row, start + 60)
        report["patterns"].append(result)
        print(json.dumps({key: value for key, value in result.items()
                          if key not in ("surviving_losses", "first_witness")}), flush=True)
        if not result["complete"]:
            break
    report["cpu_seconds"] = time.process_time() - start
    report["complete"] = len(report["patterns"]) == len(selected) and all(
        row["complete"] for row in report["patterns"])
    Path(__file__).with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
