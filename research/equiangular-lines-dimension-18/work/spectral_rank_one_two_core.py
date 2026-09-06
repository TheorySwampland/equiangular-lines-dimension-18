"""Exact certificate for the two-heavy-coordinate analysis.

This verifies the small finite ingredients of the accompanying proof. It does
not search graphs or modify any earlier spectral or deletion record.
Run with uv run --no-project python spectral_rank_one_two_core.py.
"""

from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from time import process_time


def rational(value):
    value = F(value)
    return str(value.numerator) if value.denominator == 1 else str(value)


def horner(coefficient, point):
    result = F(0)
    for value in coefficient:
        result = result * point + value
    return result


def rref(rows):
    rows = [[F(x) for x in row] for row in rows]
    pivot = []
    target_row = 0
    width = len(rows[0]) - 1
    for column in range(width):
        found = next((i for i in range(target_row, len(rows))
                      if rows[i][column]), None)
        if found is None:
            continue
        rows[target_row], rows[found] = rows[found], rows[target_row]
        scale = rows[target_row][column]
        rows[target_row] = [x / scale for x in rows[target_row]]
        for i in range(len(rows)):
            if i == target_row:
                continue
            scale = rows[i][column]
            if scale:
                rows[i] = [x - scale*y
                           for x, y in zip(rows[i], rows[target_row])]
        pivot.append(column)
        target_row += 1
        if target_row == len(rows):
            break
    assert all(any(row[:width]) or not row[-1] for row in rows)
    return rows, pivot


def integer_configurations(deck, target, allowed):
    rows = [[deck[index][j] for index in allowed] + [target[j]]
            for j in range(len(target))]
    reduced, pivot = rref(rows)
    free = [j for j in range(len(allowed)) if j not in pivot]
    result = []
    for values in product(range(60), repeat=len(free)):
        candidate = [F(0)] * len(allowed)
        for j, value in zip(free, values):
            candidate[j] = F(value)
        for i, j in enumerate(pivot):
            candidate[j] = reduced[i][-1] - sum(
                reduced[i][k]*candidate[k] for k in free)
        if any(x.denominator != 1 or x < 0 for x in candidate):
            continue
        candidate = [int(x) for x in candidate]
        assert sum(candidate) == 59
        assert all(sum(candidate[k] * deck[index][j]
                       for k, index in enumerate(allowed)) == target[j]
                   for j in range(len(target)))
        result.append(candidate)
    return result


def scaled_three_norm(coordinate):
    return 2*sum(x*x for x in coordinate) + sum(coordinate)**2


def two_anchor_projection(coordinate):
    x, y = coordinate
    return (4*x*x + 2*x*y + 4*y*y) / 3


def two_anchor_pattern(norm, residue):
    # The largest norm is 14/5, so Cauchy bounds every coordinate by 3/2.
    assert norm <= F(14, 5)
    values = [residue + k for k in range(-3, 4)
              if (residue+k)**2 <= F(4, 5)*norm]
    assert (residue-4)**2 > F(4, 5)*norm
    assert (residue+4)**2 > F(4, 5)*norm
    pairs = [xy for xy in product(values, repeat=2)
             if two_anchor_projection(xy) <= norm]
    return {
        "norm": rational(norm),
        "cross_residue_mod_one": rational(residue),
        "allowed_cross_value": [rational(x) for x in values],
        "allowed_pair": [[rational(x) for x in pair] for pair in pairs],
        "minimum_pair_sum": rational(min(map(sum, pairs))),
    }


def main():
    started = process_time()
    directory = Path(__file__).resolve().parent
    source_name = (
        "upper_integer_spectrum.json",
        "spectral_rank_one.json",
        "spectral_rank_one_graph_general.json",
    )
    raw = {name: (directory/name).read_bytes() for name in source_name}
    source = {name: json.loads(value) for name, value in raw.items()}
    parent = next(x for x in source[source_name[0]]["candidate"]
                  if x["id"] == 12)
    rank_one = next(x for x in source[source_name[1]]["candidate"]
                    if x["integer_spectrum_id"] == 12)
    assert parent["spectrum"] == {
        "-5": 41, "7": 1, "10": 1, "11": 13, "15": 3,
    }
    assert rank_one["general_source_id"] == 689
    roots = sorted(map(int, parent["spectrum"]))
    diagonal = {}
    for eigenvalue in (10, 7):
        derivative = 1
        for root in roots:
            if root != eigenvalue:
                derivative *= eigenvalue-root
        sign = 1 if derivative > 0 else -1
        values = [
            sign * 2**(len(roots)-1)
            * horner(row, F(eigenvalue-11, 2))
            for row in parent["deletion_deck"]
        ]
        assert all(x.denominator == 1 and x >= 0 for x in values)
        values = list(map(int, values))
        recorded = next(x for x in rank_one["root"]
                        if x["eigenvalue"] == eigenvalue)
        assert values == recorded["diagonal"]
        assert derivative == recorded["minimal_polynomial_derivative"]
        diagonal[eigenvalue] = values

    expected_class = ([3, 1], [3, 3], [3, 6])
    expected_allowed = ([0, 2, 15], [0, 2, 3, 8, 18], [0, 2, 10, 14])
    joint_result = []
    for joint_index, joint in enumerate(rank_one["joint_class"]):
        assert joint["squarefree_class_by_simple_eigenvalue"] == expected_class[joint_index]
        allowed = joint["allowed_deletion_index"]
        assert allowed == expected_allowed[joint_index]
        configurations = integer_configurations(
            parent["deletion_deck"], parent["derivative_target"], allowed)
        rows = []
        for counts in configurations:
            count = dict(zip(allowed, counts))
            assert sum(count[index] for index in allowed
                       if diagonal[10][index] == 27) == 2
            assert sum(count[index] * diagonal[10][index]
                       for index in allowed) == 225
            assert sum(count[index] * diagonal[7][index]
                       for index in allowed) == 1152
            if joint_index == 0:
                assert counts == [49, 2, 8]
                rows.append({"count": counts,
                             "zero_low_count": 49,
                             "obstruction": "three-anchor weighted sum >= 10"})
            elif joint_index == 1:
                h, b = count[8], count[18]
                assert 0 <= h <= 2
                assert [count[0], count[2], count[3], count[8], count[18]] == [
                    33+h+3*b, 2-h, 24-h-4*b, h, b,
                ]
                if b > 4:
                    assert b > 0 and 14 > 22-2*b
                    obstruction = "eigenvalue 7 row triangle inequality"
                else:
                    assert count[3] >= 6
                    numerator = 3*count[0] - 2*count[3] - 7*b - 36
                    assert numerator == 5*(3+h+2*b) > 0
                    obstruction = (
                        "three anchors: missing norm 65/50; "
                        "two anchors: positive weighted sum"
                    )
                rows.append({
                    "count": counts, "h": h, "b": b,
                    "zero_low_count": count[0],
                    "obstruction": obstruction,
                    "two_anchor_weighted_sum_lower_bound": 3+h+2*b,
                })
            else:
                h = count[14]
                assert 0 <= h <= 2
                assert counts == [45+h, 2-h, 12-h, h]
                assert count[10] >= 10
                rows.append({"count": counts, "h": h,
                             "zero_low_count": count[0],
                             "obstruction": "three anchors: missing norm 90/50"})
        joint_result.append({
            "joint_index": joint_index,
            "squarefree_class": expected_class[joint_index],
            "allowed_deletion_index": allowed,
            "integer_configuration_count": len(configurations),
            "configuration": rows,
            "excluded": True,
        })
    assert [x["integer_configuration_count"] for x in joint_result] == [1, 19, 3]

    pattern = list(product((-6, -1, 4), repeat=3))
    histogram = Counter(map(scaled_three_norm, pattern))
    assert histogram == {15: 1, 40: 3, 115: 9, 140: 6,
                         240: 4, 315: 3, 540: 1}
    assert 65 not in histogram and 90 not in histogram
    special = [x for x in pattern if scaled_three_norm(x) == 115]
    heavy = [x for x in product((-3, 2), repeat=3)
             if scaled_three_norm(x) == 60]
    assert len(special) == 9 and min(map(sum, special)) == -3
    assert len(heavy) == 4 and min(map(sum, heavy)) == -4
    margin = 49*F(2, 5) - 8*F(3, 5) - 6*F(4, 5)
    assert margin == 10
    two_pattern = {
        "low_amplitude_one": two_anchor_pattern(F(13, 10), F(4, 5)),
        "low_amplitude_two": two_anchor_pattern(F(14, 5), F(4, 5)),
        "heavy_amplitude_zero": two_anchor_pattern(F(6, 5), F(2, 5)),
        "heavy_amplitude_one": two_anchor_pattern(F(17, 10), F(2, 5)),
    }
    assert [x["minimum_pair_sum"] for x in two_pattern.values()] == [
        "-2/5", "-7/5", "-6/5", "-6/5",
    ]
    result = {
        "scope": "The three retained joint square classes of integer spectrum 12 only",
        "input_sha256": {name: sha256(value).hexdigest()
                         for name, value in raw.items()},
        "spectrum": parent["spectrum"],
        "general_source_id": 689,
        "simple_eigenvalue_rank_one_diagonal": diagonal,
        "joint": joint_result,
        "three_anchor_norm_numerator_histogram": dict(sorted(histogram.items())),
        "joint_zero_low_nonzero_pattern_scaled_by_five": special,
        "joint_zero_heavy_pattern_scaled_by_five": heavy,
        "joint_zero_weighted_sum_lower_bound": rational(margin),
        "two_anchor_pattern": two_pattern,
        "excluded_integer_spectrum_id": [12],
        "excluded_general_source_id": [689],
        "complete": True,
        "limitation": (
            "The geometric lemmas and coverage of earlier retained square "
            "classes are proved in the accompanying and cited records. "
            "Integer spectrum 8 is not excluded."
        ),
        "elapsed_cpu_seconds": process_time()-started,
    }
    output = directory/"spectral_rank_one_two_core.json"
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        "complete": result["complete"],
        "integer_configuration_count": [
            x["integer_configuration_count"] for x in joint_result],
        "excluded_integer_spectrum_id": [12],
        "elapsed_cpu_seconds": result["elapsed_cpu_seconds"],
        "output_sha256": sha256(output.read_bytes()).hexdigest(),
    }, indent=2))


if __name__ == "__main__":
    main()
