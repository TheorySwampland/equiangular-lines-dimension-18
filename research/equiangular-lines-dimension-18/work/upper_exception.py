"""Exact closure checks for the four nonregular 60-order exception spectra.

Run with uv run --no-project python <this file>. The input deletion decks are
independently generated in sixty_deck_result.json, with H=2h in the variable
t=(x-11)/2. The two needed second-deletion certificates are checked here too.
"""

from fractions import Fraction as F
import json
from math import isqrt
from pathlib import Path


def dot(first, second):
    return sum(a * b for a, b in zip(first, second))


def unique_configuration(deck, target):
    """Solve every coefficient equation over Q, checking uniqueness."""
    width = len(deck)
    rows = [[F(poly[index]) for poly in deck] + [F(value)]
            for index, value in enumerate(target)]
    pivot_row = 0
    pivot_columns = []
    for column in range(width):
        chosen = next((index for index in range(pivot_row, len(rows))
                       if rows[index][column]), None)
        if chosen is None:
            continue
        rows[pivot_row], rows[chosen] = rows[chosen], rows[pivot_row]
        scale = rows[pivot_row][column]
        rows[pivot_row] = [value / scale for value in rows[pivot_row]]
        for index in range(len(rows)):
            if index != pivot_row:
                scale = rows[index][column]
                rows[index] = [value - scale * other
                               for value, other in zip(rows[index], rows[pivot_row])]
        pivot_columns.append(column)
        pivot_row += 1
    assert all(any(row[:-1]) or row[-1] == 0 for row in rows)
    assert pivot_columns == list(range(width))
    answer = [rows[index][-1] for index in range(width)]
    assert all(sum(answer[index] * poly[column] for index, poly in enumerate(deck)) == value
               for column, value in enumerate(target))
    return answer


def rational_square_root(value):
    if value < 0:
        return None
    numerator = isqrt(value.numerator)
    denominator = isqrt(value.denominator)
    if numerator * numerator == value.numerator and denominator * denominator == value.denominator:
        return F(numerator, denominator)
    return None


def compatible(first, second):
    """Simple roots 11+-2sqrt(3); require an even off-diagonal entry.

    At sqrt(3), H=[2,3,-9,a,b] has value (b-9)+(a+9)sqrt(3).
    The square of each simple-eigenvalue contribution is 4H_i H_j / 3.
    The two squared contributions are conjugates in Q(sqrt(3)).
    """
    u, v = first[-1] - 9, first[-2] + 9
    x, y = second[-1] - 9, second[-2] + 9
    real = F(4 * (u * x + 3 * v * y), 3)
    radical = F(4 * (u * y + v * x), 3)
    norm = real * real - 3 * radical * radical
    assert real >= 0 and norm >= 0, "Both conjugate contribution squares must be nonnegative"
    norm_root = rational_square_root(norm)
    if norm_root is None:
        return False
    for square in (2 * real + 2 * norm_root, 2 * real - 2 * norm_root):
        root = rational_square_root(square)
        if root is not None and root.denominator == 1 and root.numerator % 2 == 0:
            return True
    return False


def warranted(deck, target, certificate):
    values = [dot(poly, certificate) for poly in deck]
    negative = [index for index, value in enumerate(values) if value < 0]
    assert len(negative) == 1 and dot(target, certificate) < 0
    return negative[0], values, dot(target, certificate)


def rational_text(value):
    return value.numerator if value.denominator == 1 else str(value)


def main():
    work = Path(__file__).parent
    source = json.loads((work / "sixty_deck_result.json").read_text())
    assert source["complete"]
    cases = {item["source_label"]: item for item in source["candidate"]
             if item["source_label"].startswith("exception_")}
    second_source = json.loads((work / "sixty_deck_second_result.json").read_text())
    assert second_source["complete"]
    second_deletion = {}
    expected_second = {"exception_2": (105, [2, -3, -12, 12]),
                       "exception_3": (208, [2, 1, -10, -2, 6])}
    for item in second_source["candidate"]:
        label = item["source_label"]
        expected_size, expected_parent = expected_second[label]
        assert item["complete"] and len(item["deck"]) == item["deck_size"] == expected_size
        assert item["parent_numerator"] == expected_parent
        certificate = item["configuration"]["certificate"]
        assert all(dot(poly, certificate) >= 0 for poly in item["deck"])
        assert dot(item["target"], certificate) == item["configuration"]["margin"] < 0
        second_deletion[label] = item["configuration"]
    assert set(second_deletion) == set(expected_second)
    first = cases["exception_1"]
    assert first["deck"] == [[2, 5, 0, -3], [2, 5, 0, 0]]
    assert unique_configuration(first["deck"], first["target"]) == [32, 28]
    assert 32 * 31 < 14 * 25 + 6 * 121
    second = cases["exception_2"]
    assert second["deck"] == [[2, -3, -12, 9], [2, -3, -12, 12], [2, -3, -12, 13]]
    # The middle type is excluded by the second-deletion certificate above.
    assert unique_configuration([second["deck"][0], second["deck"][2]], second["target"]) == [27, 33]
    assert 27 * 26 < 9 * 25 + 3 * 169
    third = cases["exception_3"]
    third_certificate = [41321, 0, 0, 81168, 0]
    third_warranty = warranted(third["deck"], third["target"], third_certificate)
    assert third_warranty[0] == 0
    assert third["deck"][0] == [2, 1, -10, -2, 6]
    fourth = cases["exception_4"]
    fourth_certificate = [739697, 0, 0, 163592, -29744]
    fourth_warranty = warranted(fourth["deck"], fourth["target"], fourth_certificate)
    assert fourth_warranty[0] == 0
    allowed = [index for index, poly in enumerate(fourth["deck"])
               if index == 0 or compatible(fourth["deck"][0], poly)]
    assert allowed == [0, 2, 7]
    fourth_configuration = unique_configuration([fourth["deck"][index] for index in allowed],
                                                fourth["target"])
    assert fourth_configuration == [F(207, 4), F(6), F(9, 4)]
    assert any(value.denominator != 1 for value in fourth_configuration)
    output = {
        "exception_1": {"configuration": [32, 28], "trace_square": 992, "forced_trace_square": 1076},
        "exception_2": {"excluded_by_second_deletion": [2, -3, -12, 12],
                        "second_deletion_certificate": second_deletion["exception_2"],
                        "remaining_configuration": [27, 33], "trace_square": 702,
                        "forced_trace_square": 732},
        "exception_3": {"warranty": third_certificate, "warranted_index": 0,
                        "warranty_value": third_warranty[1][0], "target_margin": third_warranty[2],
                        "excluded_by_second_deletion": [2, 1, -10, -2, 6],
                        "second_deletion_certificate": second_deletion["exception_3"]},
        "exception_4": {"warranty": fourth_certificate, "warranted_index": 0,
                        "warranty_value": fourth_warranty[1][0], "target_margin": fourth_warranty[2],
                        "compatible_index": allowed,
                        "unique_configuration": [rational_text(value) for value in fourth_configuration]},
    }
    (work / "upper_exception.json").write_text(json.dumps(output, indent=2) + "\n")
    print("PASS: all four nonregular exception spectra excluded exactly.")
    print("PASS: both second-deletion certificates, both warranties, and simple-root compatibility.")


if __name__ == "__main__":
    main()
