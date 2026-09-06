"""Exact, standard-library checks for the K = 5 pillar component argument.

Run with ``uv run python <this-file>``.  Only the sibling JSON is written.
The proof and the scope of these checks are in pillar_five_component.md.
"""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import gcd, isqrt, lcm
from pathlib import Path
from time import process_time
import json


def psd_rank(matrix):
    """Exact symmetric elimination; return None if the matrix is not PSD."""
    work = [[Fraction(entry) for entry in row] for row in matrix]
    rank = 0
    for pivot in range(len(work)):
        diagonal = work[pivot][pivot]
        if diagonal < 0:
            return None
        if diagonal == 0:
            if any(work[pivot][column] for column in range(pivot + 1, len(work))):
                return None
            continue
        rank += 1
        for row in range(pivot + 1, len(work)):
            for column in range(pivot + 1, len(work)):
                work[row][column] -= work[row][pivot] * work[pivot][column] / diagonal
    return rank


def primitive_kernel(matrix):
    """Return the primitive positive generator when the nullity is one."""
    work = [[Fraction(entry) for entry in row] for row in matrix]
    size = len(work)
    pivots = []
    row = 0
    for column in range(size):
        source = next((index for index in range(row, size) if work[index][column]), None)
        if source is None:
            continue
        work[row], work[source] = work[source], work[row]
        divisor = work[row][column]
        work[row] = [entry / divisor for entry in work[row]]
        for index in range(size):
            if index != row and work[index][column]:
                factor = work[index][column]
                work[index] = [left - factor * right for left, right in zip(work[index], work[row])]
        pivots.append(column)
        row += 1
    free = [index for index in range(size) if index not in pivots]
    assert len(free) == 1
    vector = [Fraction(0)] * size
    vector[free[0]] = Fraction(1)
    for index, pivot in enumerate(pivots):
        vector[pivot] = -work[index][free[0]]
    denominator = lcm(*(entry.denominator for entry in vector))
    integers = [int(entry * denominator) for entry in vector]
    divisor = gcd(*integers)
    integers = [entry // divisor for entry in integers]
    if integers[0] < 0:
        integers = [-entry for entry in integers]
    assert all(entry > 0 for entry in integers)
    assert all(sum(left * right for left, right in zip(row, integers)) == 0 for row in matrix)
    return integers


def cartan(size, edges):
    matrix = [[2 * (row == column) for column in range(size)] for row in range(size)]
    for left, right in edges:
        matrix[left][right] = matrix[right][left] = -1
    return matrix


def prufer_edges(sequence, size):
    degrees = [1] * size
    for vertex in sequence:
        degrees[vertex] += 1
    edges = []
    for vertex in sequence:
        leaf = next(index for index in range(size) if degrees[index] == 1)
        edges.append((leaf, vertex))
        degrees[leaf] -= 1
        degrees[vertex] -= 1
    leaves = [index for index in range(size) if degrees[index] == 1]
    edges.append(tuple(leaves))
    return edges


def low_order_census():
    result = {}
    for size in (4, 5, 6):
        singular = Counter()
        statuses = Counter()
        for sequence in product(range(size), repeat=size - 2):
            edges = prufer_edges(sequence, size)
            matrix = cartan(size, edges)
            rank = psd_rank(matrix)
            if rank is None:
                statuses["not_psd"] += 1
            elif rank == size:
                statuses["positive_definite"] += 1
            else:
                assert rank == size - 1
                statuses["singular_psd"] += 1
                degrees = Counter(vertex for edge in edges for vertex in edge)
                shape = tuple(sorted(degrees.values(), reverse=True))
                height = sum(primitive_kernel(matrix))
                singular[(shape, height)] += 1
        expected = {
            4: Counter(),
            5: Counter({((4, 1, 1, 1, 1), 6): 5}),
            6: Counter({((3, 3, 1, 1, 1, 1), 8): 90}),
        }
        assert singular == expected[size]
        assert sum(statuses.values()) == size ** (size - 2)
        cycle = cartan(size, [(index, (index + 1) % size) for index in range(size)])
        assert psd_rank(cycle) == size - 1
        assert primitive_kernel(cycle) == [1] * size
        result[str(size)] = {
            "labelled_tree_count": size ** (size - 2),
            "status": dict(sorted(statuses.items())),
            "singular_tree": [
                {"degree_sequence": list(shape), "kernel_height": height, "labelled_count": count}
                for (shape, height), count in sorted(singular.items())
            ],
            "cycle_kernel_height": size,
            "cycle_height_divisible_by_three": size % 3 == 0,
        }
    return result


def fraction_histogram(counter):
    return {str(value): count for value, count in sorted(counter.items())}


def projection_table():
    # Leaves of Dtilde4 are 2 e_i, and its centre is -sum e_i.
    signatures = [(1, 1, 1, 1)]
    for selected in combinations(range(4), 2):
        signatures.append(tuple(-2 if index in selected else 1 for index in range(4)))
    d4 = Counter()
    for signature in signatures:
        assert -sum(signature) in (2, -4)
        d4[Fraction(sum(entry * entry for entry in signature), 9)] += 1
    assert d4 == Counter({Fraction(4, 9): 1, Fraction(10, 9): 6})

    # q_i = sqrt(2) (e_i - e_{i+1}); solve a_i - a_{i+1} = t_i.
    cycle = Counter()
    for selected in combinations(range(6), 2):
        values = [-2 if index in selected else 1 for index in range(6)]
        coordinates = [Fraction(0)]
        for value in values[:-1]:
            coordinates.append(coordinates[-1] - value)
        assert coordinates[-1] - coordinates[0] == values[-1]
        mean = sum(coordinates) / 6
        norm = Fraction(2, 9) * sum((entry - mean) ** 2 for entry in coordinates)
        cycle[norm] += 1
    assert cycle == Counter({Fraction(8, 9): 3, Fraction(11, 9): 6, Fraction(20, 9): 6})

    a1 = {Fraction(1, 9), Fraction(4, 9)}
    first = {sum(values) + value for values in product(d4, repeat=3) for value in a1}
    second = {sum(values) + value for values in product(d4, repeat=2) for value in cycle}
    for spectrum in (first, second):
        assert Fraction(4) not in spectrum
        assert Fraction(8, 3) not in spectrum

    remaining = [Fraction(4) - Fraction(12 + 6 * index, 9) for index in range(4)]
    square_compatibility = []
    for left in range(4):
        compatible = []
        for right in range(4):
            value = remaining[left] * remaining[right]
            if isqrt(value.numerator) ** 2 == value.numerator and isqrt(value.denominator) ** 2 == value.denominator:
                compatible.append(right)
        square_compatibility.append(compatible)
    assert square_compatibility == [[0, 3], [1], [2], [0, 3]]
    return {
        "Dtilde4": fraction_histogram(d4),
        "C6": fraction_histogram(cycle),
        "A1_norm_square": [str(value) for value in sorted(a1)],
        "three_Dtilde4_plus_A1_norm_square": [str(value) for value in sorted(first)],
        "two_Dtilde4_plus_C6_norm_square": [str(value) for value in sorted(second)],
        "three_Dtilde4_remaining_norm_square_by_t": [str(value) for value in remaining],
        "three_Dtilde4_rational_product_class": [[0, 3], [1], [2]],
    }


def d_affine_table():
    result = {}
    for size in (4, 7, 10, 13):
        histogram = Counter()
        residue = Counter()
        for values in product((1, -2), repeat=size):
            coordinates = [0] * size
            coordinates[-1] = values[-1] - values[-2]
            for index in range(size - 2, -1, -1):
                coordinates[index] = coordinates[index + 1] + 2 * values[index]
            if -(coordinates[0] + coordinates[1]) not in (2, -4):
                continue
            numerator = sum(entry * entry for entry in coordinates)
            histogram[Fraction(numerator, 18)] += 1
            residue[numerator % 3] += 1
        expected_count = {4: 7, 7: 31, 10: 168, 13: 975}
        assert sum(histogram.values()) == expected_count[size]
        assert set(residue) == {(2 * ((size - 1) // 3)) % 3}
        if size == 13:
            assert histogram[Fraction(4)] == 0
            assert histogram[Fraction(8, 3)] == 0
            assert residue == Counter({2: 975})
        result[str(size)] = {
            "simple_root_sign_pattern_count": 2 ** size,
            "affine_compatible_pattern_count": sum(histogram.values()),
            "projection_norm_square_at_most_four": fraction_histogram(Counter({value: count for value, count in histogram.items() if value <= 4})),
            "projection_norm_square_equal_four_count": histogram[Fraction(4)],
            "coordinate_norm_numerator_modulo_three": {str(value): count for value, count in sorted(residue.items())},
        }
    return result


def main():
    start = process_time()
    result = {
        "scope": "Exact auxiliary checks for 59 vectors of norm square 5, pairwise inner product +/-1, dimension at most 18, maximum switching-negative clique size 5.",
        "low_order_connected_component_census": low_order_census(),
        "projection": projection_table(),
        "D_affine_sign_pattern": d_affine_table(),
        "verification": "passed",
        "limitation": "This certificate checks the component and projection claims proved in the sibling Markdown; it is not a nonexistence certificate for the full 59-point branch.",
    }
    result["single_process_cpu_seconds"] = round(process_time() - start, 6)
    destination = Path(__file__).with_suffix(".json")
    destination.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"verification": result["verification"], "output": str(destination), "single_process_cpu_seconds": result["single_process_cpu_seconds"]}, sort_keys=True))


if __name__ == "__main__":
    main()
