"""Audit the ADE enumeration and the explicit rank-nine boundary example.

The primary script's Cartan, inverse, and reflection routines are shared.
The mark enumeration uses Cartesian products, and the component composition
uses unordered multisets without either local or global state pruning.
The E8 coordinate root count and D8 generating determinant are separate checks.
"""

from fractions import Fraction
import importlib.util
from itertools import combinations, product
import json
from pathlib import Path
import sys
import time


def determinant(matrix):
    rows = [list(map(Fraction, row)) for row in matrix]
    result = Fraction(1)
    for column in range(len(rows)):
        pivot_row = next((row for row in range(column, len(rows))
                          if rows[row][column]), None)
        if pivot_row is None:
            return Fraction()
        if pivot_row != column:
            rows[column], rows[pivot_row] = rows[pivot_row], rows[column]
            result = -result
        pivot = rows[column][column]
        result *= pivot
        for row in range(column + 1, len(rows)):
            factor = rows[row][column] / pivot
            rows[row] = [x - factor * y
                         for x, y in zip(rows[row], rows[column])]
    return result


def arm_lengths(matrix):
    adjacency = [[j for j, value in enumerate(row) if value == -1]
                 for row in matrix]
    centers = [i for i, neighbors in enumerate(adjacency) if len(neighbors) == 3]
    assert len(centers) == 1
    center = centers[0]
    lengths = []
    for neighbor in adjacency[center]:
        previous, current, length = center, neighbor, 1
        while len(adjacency[current]) == 2:
            following = next(i for i in adjacency[current] if i != previous)
            previous, current = current, following
            length += 1
        assert len(adjacency[current]) == 1
        lengths.append(length)
    assert 1 + sum(lengths) == len(matrix)
    return sorted(lengths)


def rank_nine_boundary():
    # Coordinates are doubled: every E8 root below has squared length 8.
    integer_roots = set()
    for i, j in combinations(range(8), 2):
        for first, second in product((-2, 2), repeat=2):
            root = [0] * 8
            root[i], root[j] = first, second
            integer_roots.add(tuple(root))
    half_roots = {signs for signs in product((-1, 1), repeat=8)
                  if signs.count(-1) % 2 == 0}
    all_roots = integer_roots | half_roots
    height_one = {root for root in all_roots if root[0] + root[1] == 2}
    assert len(all_roots) == 240
    assert all(sum(x * x for x in root) == 8 for root in all_roots)
    assert len(height_one & integer_roots) == 24
    assert len(height_one & half_roots) == 32

    def pair(i, j, second=1):
        root = [0] * 8
        root[i], root[j] = 1, second
        return root

    generators = ([pair(0, 2), pair(0, 2, -1)]
                  + [pair(0, j) for j in range(3, 8)]
                  + [pair(1, 2)])
    assert len(generators) == 8
    assert all(sum(root) % 2 == 0 for root in generators)
    assert all(tuple(2 * x for x in root) in height_one for root in generators)
    generator_determinant = abs(determinant(generators))
    assert generator_determinant == 2
    assert (1,) * 8 in height_one  # h = (e1 + ... + e8) / 2.
    assert 10 <= 47 <= len(height_one) + 1
    return {"rank": 9, "norm": "5/2", "e8_root_count": len(all_roots),
            "e8_integer_height_one": 24, "e8_half_integer_height_one": 32,
            "total_height_one": len(height_one) + 1,
            "d8_generator": generators,
            "d8_generator_absolute_determinant": int(generator_determinant),
            "generating_subset_size": 10, "can_extend_subset_to_47": True}


def main():
    started = time.process_time()
    sys.dont_write_bytecode = True
    primary_path = Path(__file__).with_name("local_graph_root_height.py")
    specification = importlib.util.spec_from_file_location("height_primary", primary_path)
    primary = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(primary)
    data = json.loads(primary_path.with_suffix(".json").read_text())
    expected_types = (["A" + str(rank) for rank in range(1, 11)]
                      + ["D" + str(rank) for rank in range(4, 11)]
                      + ["E" + str(rank) for rank in range(6, 9)])
    assert [item["type"] for item in data["component_table"]] == expected_types

    raw = []
    exceptional = []
    for component in data["component_table"]:
        kind, rank = component["type"][0], component["rank"]
        matrix = primary.cartan(kind, rank)
        inverse = primary.inverse(matrix)
        roots = primary.roots(matrix)
        assert matrix == component["cartan"]
        assert len(roots) == component["positive_root_count"]
        if kind in ("D", "E"):
            expected_arms = [1, 1, rank - 3] if kind == "D" else [1, 2, rank - 4]
            assert arm_lengths(matrix) == expected_arms
        local = {}
        for marks in product((0, 1), repeat=rank):
            if not any(marks):
                continue
            norm = sum((marks[i] * marks[j] * inverse[i][j]
                        for i in range(rank) for j in range(rank)), Fraction())
            if norm > Fraction(5, 2):
                continue
            count = sum(sum(x * y for x, y in zip(root, marks)) == 1
                        for root in roots)
            raw.append((rank, norm, count))
            local[norm] = max(local.get(norm, 0), count)
        assert local == {Fraction(item["norm"]): item["height_one"]
                         for item in component["options"]}
        if kind == "E":
            det = determinant(matrix)
            assert det == {6: 3, 7: 2, 8: 1}[rank]
            exceptional.append({"type": component["type"],
                                "arm_length": arm_lengths(matrix),
                                "determinant": str(det),
                                "inverse_diagonal": [str(inverse[i][i]) for i in range(rank)],
                                "minimum_inverse_entry": str(min(x for row in inverse for x in row))})

    # Enumerate all unordered multisets of raw mark options, keeping duplicates.
    # Reusing an option is allowed, so every repeated ADE component is covered.
    raw.sort()
    expected = {}
    calls = 0

    def visit(start, rank, norm, count):
        nonlocal calls
        calls += 1
        if rank == 10:
            expected[norm] = max(expected.get(norm, 0), count)
            return
        for index in range(start, len(raw)):
            added_rank, added_norm, added_count = raw[index]
            if rank + added_rank > 10:
                break
            if norm + added_norm <= Fraction(5, 2):
                visit(index, rank + added_rank, norm + added_norm, count + added_count)

    visit(0, 0, Fraction(), 0)
    actual = {Fraction(item["norm"]): item["height_one"]
              for item in data["rank_10_table"]}
    assert expected == actual
    assert expected[Fraction(5, 2)] == data["exact_norm_maximum"] == 45
    assert max(expected.values()) == data["at_most_norm_maximum"] == 45
    boundary = rank_nine_boundary()
    result = {"status": "passed",
              "arithmetic": "exact fractions and integers",
              "shared_primary_routine": ["cartan", "inverse", "roots"],
              "independent_enumeration": "Cartesian-product marks and unpruned unordered-multiset recursion",
              "raw_component_option_count": len(raw), "recursion_call_count": calls,
              "rank_10_state_count": len(expected), "all_rank_10_states_match": True,
              "exact_norm_maximum": expected[Fraction(5, 2)],
              "at_most_norm_maximum": max(expected.values()),
              "exceptional_cartan_check": exceptional,
              "rank_10_table": [{"norm": str(norm), "height_one": count}
                                for norm, count in sorted(expected.items())],
              "rank_nine_boundary": boundary,
              "cpu_seconds": time.process_time() - started}
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in
                      ["status", "raw_component_option_count", "recursion_call_count",
                       "rank_10_state_count", "exact_norm_maximum", "cpu_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
