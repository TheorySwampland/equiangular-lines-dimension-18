"""Exact necessary integer-spectrum and deletion-deck enumeration.

Run: UV_CACHE_DIR=/tmp/equiangular-uv-cache uv run --no-project python <this file>
Only the Python standard library is required. This covers integral spectra only.
"""

from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import gcd, lcm
from pathlib import Path
import json


def integral_spectra():
    """Enumerate 18 integers k with sum 7, square sum 65, exactly one odd."""
    result = []

    def visit(value, left, total, square, current, odd):
        if value == 10:
            if left == total == square == 0:
                result.append(tuple(sorted(current + (odd,))))
            return
        for count in range(left + 1):
            if count * value * value > square:
                break
            visit(value + 2, left - count, total - count * value,
                  square - count * value * value,
                  current + (value,) * count, odd)

    for odd in range(-7, 8, 2):
        visit(-8, 17, 7 - odd, 65 - odd * odd, (), odd)
    assert len(result) == len(set(result)) == 28
    return [Counter((-5,) * 41 + tuple(k + 11 for k in item)) for item in result]


def normalize(row):
    """Primitive integer inequality a.x >= b; the final entry stores b."""
    scale = lcm(*(value.denominator for value in row))
    integers = tuple(int(value * scale) for value in row)
    divisor = gcd(*integers)
    return tuple(value // divisor for value in integers) if divisor else integers


def eliminate_last(rows):
    positive = [row for row in rows if row[-2] > 0]
    negative = [row for row in rows if row[-2] < 0]
    result = {row[:-2] + (row[-1],) for row in rows if row[-2] == 0}
    for first, second in product(positive, negative):
        combined = tuple(F(a, first[-2]) - F(b, second[-2])
                         for a, b in zip(first, second))
        result.add(normalize(combined[:-2] + (combined[-1],)))
    return sorted(result)


def lattice_points(rows, dimension):
    """Enumerate every integer point of a bounded rational polytope exactly.

    Fourier--Motzkin elimination gives exact real projections. Integer bounds
    for each prefix therefore cannot omit any integer point of the original.
    """
    if dimension == 0:
        return [()] if all(row[-1] <= 0 for row in rows) else []
    projection = {dimension: rows}
    for width in range(dimension, 1, -1):
        projection[width - 1] = eliminate_last(projection[width])
    result = []

    def visit(prefix):
        width = len(prefix) + 1
        lower = upper = None
        for row in projection[width]:
            rhs = row[-1] - sum(a * b for a, b in zip(row, prefix))
            coefficient = row[-2]
            if coefficient > 0:
                bound = -((-rhs) // coefficient)
                lower = bound if lower is None else max(lower, bound)
            elif coefficient < 0:
                bound = rhs // coefficient
                upper = bound if upper is None else min(upper, bound)
            elif rhs > 0:
                return
        assert lower is not None and upper is not None, "Expected bounded polytope"
        for value in range(lower, upper + 1):
            next_prefix = prefix + (value,)
            if width == dimension:
                result.append(next_prefix)
            else:
                visit(next_prefix)

    visit(())
    return result


def multiply_linear(poly, root):
    output = [F(0)] * (len(poly) + 1)
    for index, coefficient in enumerate(poly):
        output[index] += coefficient
        output[index + 1] -= root * coefficient
    return output


def deletion_deck(spectrum):
    """Necessary deletion polynomials q(t)=2^-d h(2t+11).

    Even-order Seidel type-2 divisibility makes q integral. Positivity of all
    residues q(t_i)/prod_{j!=i}(t_i-t_j) is equivalent to weak interlacing.
    """
    roots = [F(value - 11, 2) for value in sorted(spectrum)]
    degree = len(roots) - 1
    total = sum(roots) + F(11, 2)
    square = sum(value * value for value in roots) - F(237, 4)
    initial = [F(1), -total, (total * total - square) / 2]
    if any(value.denominator != 1 for value in initial):
        return [], []
    rows = []
    for index, root in enumerate(roots):
        sign = (-1) ** (degree - index)
        known = sum(value * root ** (degree - power)
                    for power, value in enumerate(initial))
        coefficients = [sign * root ** power for power in range(degree - 3, -1, -1)]
        rows.append(normalize(tuple(coefficients) + (-sign * known,)))
    points = lattice_points(rows, degree - 2)
    deck = [tuple(int(value) for value in initial) + point for point in points]
    target = [F(0)] * (degree + 1)
    for index, value in enumerate(sorted(spectrum)):
        poly = [F(spectrum[value])]
        for other_index, other_root in enumerate(roots):
            if other_index != index:
                poly = multiply_linear(poly, other_root)
        target = [a + b for a, b in zip(target, poly)]
    # Recheck every generated polynomial against original inequalities.
    for point in points:
        assert all(sum(a * b for a, b in zip(row, point)) >= row[-1] for row in rows)
    return deck, target


def rational_text(value):
    return value.numerator if value.denominator == 1 else str(value)


def phase_one(deck, target):
    """Exact Bland-rule phase-I simplex; return a verified dual or primal.

    The first three coefficient equations are proportional, so retain the
    leading coefficient and the free coefficients only. Artificial variables
    provide the initial basis. The objective is minus their sum.
    """
    columns = [0] + list(range(3, len(target)))
    count = len(deck)
    rows_count = len(columns)
    signs = [1 if target[column] >= 0 else -1 for column in columns]
    rows = [[F(sign * poly[column]) for poly in deck]
            + [F(row_index == other) for other in range(rows_count)]
            + [sign * target[column]]
            for row_index, (column, sign) in enumerate(zip(columns, signs))]
    basic = [count + index for index in range(rows_count)]
    reduced = [sum(row[index] for row in rows) for index in range(count)] + [F(0)] * rows_count
    objective = -sum(row[-1] for row in rows)
    iterations = 0
    while any(value > 0 for value in reduced):
        entering = next(index for index, value in enumerate(reduced) if value > 0)
        choices = [(row[-1] / row[entering], basic[index], index)
                   for index, row in enumerate(rows) if row[entering] > 0]
        assert choices, "Phase-I objective cannot be unbounded"
        _, _, leaving = min(choices)
        pivot = rows[leaving][entering]
        rows[leaving] = [value / pivot for value in rows[leaving]]
        for index in range(rows_count):
            if index != leaving:
                scale = rows[index][entering]
                rows[index] = [value - scale * other
                               for value, other in zip(rows[index], rows[leaving])]
        scale = reduced[entering]
        objective += scale * rows[leaving][-1]
        reduced = [value - scale * other
                   for value, other in zip(reduced, rows[leaving])]
        basic[leaving] = entering
        iterations += 1
        assert iterations < 10000
    if objective < 0:
        dual = [F(0)] * len(target)
        for index, (column, sign) in enumerate(zip(columns, signs)):
            dual[column] = sign * (-1 - reduced[count + index])
        scale = lcm(*(value.denominator for value in dual))
        certificate = [int(value * scale) for value in dual]
        divisor = gcd(*certificate)
        certificate = [value // divisor for value in certificate]
        assert all(sum(a * b for a, b in zip(poly, certificate)) >= 0 for poly in deck)
        margin = sum(a * b for a, b in zip(target, certificate))
        assert margin < 0
        return {"status": "infeasible", "certificate": certificate,
                "margin": rational_text(margin), "iteration": iterations}
    assert objective == 0
    primal = [F(0)] * count
    for index, variable in enumerate(basic):
        if variable < count:
            primal[variable] = rows[index][-1]
    assert all(value >= 0 for value in primal)
    assert all(sum(primal[index] * poly[column] for index, poly in enumerate(deck)) == value
               for column, value in enumerate(target))
    return {"status": "rationally feasible", "witness": [
        [index, rational_text(value)] for index, value in enumerate(primal) if value],
        "iteration": iterations}


def main():
    assert F(65, 72) ** 18 < F(1, 4)
    records = []
    for index, spectrum in enumerate(integral_spectra(), 1):
        deck, target = deletion_deck(spectrum)
        failures = []
        for column, value in enumerate(target):
            if value.denominator != 1:
                failures.append({"coefficient": column, "reason": "nonintegral derivative target"})
            elif deck:
                low = min(poly[column] for poly in deck) * 59
                high = max(poly[column] for poly in deck) * 59
                if not low <= value <= high:
                    failures.append({"coefficient": column, "target": int(value),
                                     "sum_lower_bound": low, "sum_upper_bound": high})
        if not deck:
            failures.append({"reason": "empty deletion deck"})
        record = {"id": index, "spectrum": dict(sorted(spectrum.items())),
                  "deletion_deck_size": len(deck), "deletion_deck": deck,
                  "derivative_target": [rational_text(value) for value in target],
                  "coordinate_obstruction": failures,
                  "rational_configuration": phase_one(deck, target) if deck else {"status": "empty deck"}}
        records.append(record)
        print(index, dict(sorted(spectrum.items())), "deck", len(deck),
              record["rational_configuration"]["status"], flush=True)
    output = Path(__file__).with_name("upper_integer_spectrum.json")
    output.write_text(json.dumps({"scope": "Integral Seidel spectra only; deletion necessary conditions only",
                                  "candidate_count": len(records), "candidate": records}, indent=2) + "\n")
    excluded = [record["id"] for record in records if record["coordinate_obstruction"]]
    print("Excluded by coordinate obstruction:", excluded)
    print("Excluded by rational configuration:", [record["id"] for record in records
          if record["rational_configuration"]["status"] != "rationally feasible"])


if __name__ == "__main__":
    main()
