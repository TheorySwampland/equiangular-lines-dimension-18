"""Independent exact audit of the two distinct D-type exceptional points.

Reconstructs every formula from the supplied mathematical conditions; imports no
research code.  Only the Python standard library is needed.  Run with uv run.
"""

from fractions import Fraction
from itertools import product
import json
from pathlib import Path
from time import process_time


def weak_composition(total, length):
    if length == 1:
        yield (total,)
        return
    for first in range(total + 1):
        for tail in weak_composition(total - first, length - 1):
            yield (first,) + tail


def quadratic(pair):
    first, second = pair
    return 2 * first * first + 2 * first * second + 2 * second * second


def positive_semidefinite(matrix):
    """Exact symmetric fraction-free elimination, with zero-row handling."""
    matrix = [row[:] for row in matrix]
    denominator = 1
    for index in range(len(matrix)):
        pivot = matrix[index][index]
        if pivot < 0:
            return False
        if pivot == 0:
            if any(matrix[index][j] for j in range(index + 1, len(matrix))):
                return False
            continue
        for row in range(index + 1, len(matrix)):
            for column in range(row, len(matrix)):
                value = (
                    pivot * matrix[row][column]
                    - matrix[row][index] * matrix[index][column]
                )
                assert value % denominator == 0
                matrix[row][column] = matrix[column][row] = value // denominator
        denominator = pivot
    return True


def main():
    started = process_time()
    size = (11, 12, 12, 11, 7)
    projection_pair = ((1, 1), (-1, 0), (0, -1), (0, 0), (1, 1))
    delta_list = []

    def enumerate_delta(index, partial, selected):
        if index == len(size):
            delta_list.append(tuple(selected))
            return
        lower = sum(
            (
                Fraction(size[j] ** 2, size[j] * (24 - size[j]) - 8 * (size[j] % 2))
                for j in range(index + 1, len(size))
            ),
            Fraction(0),
        )
        for delta in range(size[index] % 2, size[index] + 1):
            denominator = size[index] * (24 - size[index]) - 8 * delta
            if denominator <= 0:
                break
            value = partial + Fraction(size[index] ** 2, denominator)
            if value + lower > Fraction(13, 3):
                break
            enumerate_delta(index + 1, value, selected + [delta])

    enumerate_delta(0, Fraction(0), [])
    cache = {}
    weak_count = {}
    for index, count in enumerate(size):
        pair = projection_pair[index]
        allowed = [
            (first - pair[0], second - pair[1])
            for first, second in product((-1, 1), repeat=2)
            if quadratic((first - pair[0], second - pair[1])) <= 12
        ]
        entries = []
        for multiplicity in weak_composition(count, len(allowed)):
            mean = tuple(
                sum(c * value[j] for c, value in zip(multiplicity, allowed))
                for j in range(2)
            )
            moment = (
                sum(c * x * x for c, (x, y) in zip(multiplicity, allowed)),
                sum(c * y * y for c, (x, y) in zip(multiplicity, allowed)),
                sum(c * x * y for c, (x, y) in zip(multiplicity, allowed)),
            )
            entries.append((mean, moment))
        for delta in {row[index] for row in delta_list}:
            grouped = {}
            weak_count[index, delta] = 0
            for mean, moment in entries:
                if quadratic(mean) <= 12 * delta:
                    grouped.setdefault(moment, set()).add(mean)
                    weak_count[index, delta] += 1
            cache[index, delta] = grouped

    number_weak = number_moment = pass_seven = pass_eight = pass_mean = 0
    mean_summary = {}
    ledger = []
    for delta in delta_list:
        class_option = [cache[i, delta[i]] for i in range(len(size))]
        raw = 1
        for i in range(len(size)):
            raw *= weak_count[i, delta[i]]
        number_weak += raw
        local = [0, 0, 0, 0]
        for moment in product(*class_option):
            if process_time() - started > 7.8:
                raise RuntimeError("Independent audit exceeded its eight-second CPU budget")
            number_moment += 1
            local[0] += 1
            matrix = [
                [
                    312 * size[i] - 104 * delta[i] - 16 * size[i] ** 2
                    if i == j
                    else -3 * size[i] * size[j]
                    for j in range(len(size))
                ]
                for i in range(len(size))
            ]
            for i, (xx, yy, xy) in enumerate(moment):
                matrix[i] += [13 * xx - 8 * size[i], 13 * yy - 8 * size[i], 26 * xy + 8 * size[i]]
            bad_block = ((48, 9, -48), (9, 48, -48), (-48, -48, 126))
            matrix += [
                [matrix[i][j + 5] for i in range(5)] + list(bad_block[j])
                for j in range(3)
            ]
            if not positive_semidefinite([row[:7] for row in matrix[:7]]):
                continue
            pass_seven += 1
            local[1] += 1
            if positive_semidefinite(matrix):
                pass_eight += 1
                local[2] += 1
            compatible_mean = any(
                tuple(sum(row[j] for row in mean) for j in range(2)) == (-1, -1)
                for mean in product(*(class_option[i][moment[i]] for i in range(5)))
            )
            if compatible_mean:
                pass_mean += 1
                local[3] += 1
                key = (delta, tuple(row[0] for row in moment), tuple(row[1] for row in moment))
                mean_summary.setdefault(key, []).append(tuple(row[2] for row in moment))
        ledger.append({"delta": delta, "raw_weak_composition_case": raw, "moment_case": local[0], "seven_gram_pass": local[1], "eight_gram_pass": local[2], "seven_gram_and_total_mean_pass": local[3]})

    result = {
        "case": "two distinct D types",
        "size": size,
        "complete_delta_list": delta_list,
        "raw_weak_composition_case": number_weak,
        "distinct_second_moment_case": number_moment,
        "seven_gram_pass": pass_seven,
        "eight_gram_pass": pass_eight,
        "seven_gram_and_total_mean_pass": pass_mean,
        "total_mean": [-1, -1],
        "seven_gram_and_total_mean_summary": [
            {"delta": key[0], "sum_xz_squared": key[1], "sum_yz_squared": key[2], "mixed_moment_choice": sorted(value)}
            for key, value in sorted(mean_summary.items())
        ],
        "ledger": ledger,
        "cpu_seconds": process_time() - started,
    }
    output = Path(__file__).with_suffix(".json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "ledger"}, indent=2))


if __name__ == "__main__":
    main()
