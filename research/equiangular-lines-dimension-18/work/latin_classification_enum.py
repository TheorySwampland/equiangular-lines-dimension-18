"""Exhaustive reduced Latin-square enumeration and exact paratopy classification.

Only Python's standard library is used. Run from the repository root with:
uv run --no-project research/equiangular-lines-dimension-18/work/latin_classification_enum.py
"""

from collections import defaultdict
from itertools import permutations
from pathlib import Path
from time import monotonic
import hashlib
import json


ORDER = 6
PERMUTATIONS = tuple(permutations(range(ORDER)))
ROLES = tuple(permutations(range(3)))


def reduced_squares(order=ORDER):
    """Backtrack through all cells after fixing the first row and column."""
    square = [-1] * (order * order)
    row_used = [0] * order
    column_used = [0] * order
    for i in range(order):
        square[i] = i
        square[order * i] = i
        row_used[0] |= 1 << i
        column_used[i] |= 1 << i
        if i:
            row_used[i] |= 1 << i
            column_used[0] |= 1 << i
    full = (1 << order) - 1
    cells = [(i, j) for i in range(1, order) for j in range(1, order)]
    answer = []

    def visit(position):
        if position == len(cells):
            answer.append(tuple(square))
            return
        row, column = cells[position]
        available = full & ~(row_used[row] | column_used[column])
        while available:
            bit = available & -available
            available ^= bit
            square[order * row + column] = bit.bit_length() - 1
            row_used[row] |= bit
            column_used[column] |= bit
            visit(position + 1)
            row_used[row] ^= bit
            column_used[column] ^= bit
        square[order * row + column] = -1

    visit(0)
    return answer


def validate_square(square, order=ORDER, reduced=False):
    symbols = set(range(order))
    assert len(square) == order * order
    assert all(set(square[order * i:order * (i + 1)]) == symbols for i in range(order))
    assert all({square[order * i + j] for i in range(order)} == symbols for j in range(order))
    if reduced:
        assert square[:order] == tuple(range(order))
        assert tuple(square[order * i] for i in range(order)) == tuple(range(order))


def reduce_isotope(square, first_row, column_order, order=ORDER):
    """Normalize an arbitrary column order and a chosen first row.

    The first row uniquely determines the symbol permutation. The first column
    then uniquely determines the row permutation.
    """
    symbol = [0] * order
    for j, old_column in enumerate(column_order):
        symbol[square[order * first_row + old_column]] = j
    result = [0] * (order * order)
    for old_row in range(order):
        new_row = symbol[square[order * old_row + column_order[0]]]
        for new_column, old_column in enumerate(column_order):
            result[order * new_row + new_column] = symbol[square[order * old_row + old_column]]
    return tuple(result)


def reduced_isotopy_orbit(square):
    return {reduce_isotope(square, row, columns)
            for row in range(ORDER) for columns in PERMUTATIONS}


def conjugate(square, roles, order=ORDER):
    result = [-1] * (order * order)
    for i in range(order):
        for j in range(order):
            old = (i, j, square[order * i + j])
            row, column, symbol = (old[k] for k in roles)
            assert result[order * row + column] == -1
            result[order * row + column] = symbol
    return tuple(result)


def matrix(square):
    return [list(square[ORDER * i:ORDER * (i + 1)]) for i in range(ORDER)]


def classify(squares):
    universe = set(squares)
    assert len(universe) == len(squares)
    remaining = set(universe)
    isotopy_classes = []
    owner = {}
    while remaining:
        representative = min(remaining)
        orbit = reduced_isotopy_orbit(representative)
        assert orbit <= remaining
        assert representative == min(orbit)
        class_id = len(isotopy_classes)
        for square in orbit:
            owner[square] = class_id
        isotopy_classes.append((representative, orbit))
        remaining -= orbit

    parent = list(range(len(isotopy_classes)))

    def root(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def merge(a, b):
        a, b = root(a), root(b)
        if a != b:
            parent[max(a, b)] = min(a, b)

    transitions = []
    for class_id, (representative, _) in enumerate(isotopy_classes):
        row = []
        for roles in ROLES:
            reduced = reduce_isotope(conjugate(representative, roles), 0, tuple(range(ORDER)))
            target = owner[reduced]
            row.append(target)
            merge(class_id, target)
        transitions.append(row)
    group = defaultdict(list)
    for i in range(len(isotopy_classes)):
        group[root(i)].append(i)
    groups = sorted(group.values(), key=lambda ids: isotopy_classes[min(ids)][0])
    main_owner = {}
    main = []
    for class_id, ids in enumerate(groups):
        for i in ids:
            main_owner[i] = class_id
        representative = min(isotopy_classes[i][0] for i in ids)
        main.append({"id": class_id, "representative": matrix(representative),
                     "reduced_square_count": sum(len(isotopy_classes[i][1]) for i in ids),
                     "isotopy_class_id": ids})
    isotopy = []
    for class_id, (representative, orbit) in enumerate(isotopy_classes):
        isotopy.append({"id": class_id, "representative": matrix(representative),
                        "reduced_square_count": len(orbit),
                        "paratopy_class_id": main_owner[class_id],
                        "role_permutation_target_isotopy_class": transitions[class_id]})
    return isotopy, main, owner, main_owner


def main():
    start = monotonic()
    squares = reduced_squares()
    assert squares == sorted(squares)
    for square in squares:
        validate_square(square, reduced=True)
    isotopy, paratopy, owner, main_owner = classify(squares)
    encoding = ["".join(map(str, square)) for square in squares]
    canonical_input = ("\n".join(encoding) + "\n").encode()
    result = {"order": ORDER, "symbols": list(range(ORDER)),
              "reduced_square_count": len(squares),
              "isotopy_class_count": len(isotopy),
              "paratopy_class_count": len(paratopy),
              "reduced_square_encoding": encoding,
              "reduced_square_sha256": hashlib.sha256(canonical_input).hexdigest(),
              "reduced_square_isotopy_class_id": [owner[square] for square in squares],
              "reduced_square_paratopy_class_id": [main_owner[owner[square]] for square in squares],
              "role_permutation_order": [list(p) for p in ROLES],
              "isotopy_class": isotopy, "paratopy_class": paratopy}
    directory = Path(__file__).parent
    certificate = directory / "latin_classification_certificate.json"
    certificate.write_text(json.dumps(result, indent=2) + "\n")
    representatives = directory / "latin_classification_representative.json"
    representatives.write_text(json.dumps(
        {"order": ORDER, "class_count": len(paratopy), "class": paratopy}, indent=2) + "\n")
    print(json.dumps({"reduced_square_count": len(squares), "isotopy_class_count": len(isotopy),
                      "paratopy_class_count": len(paratopy),
                      "paratopy_reduced_square_count": [c["reduced_square_count"] for c in paratopy],
                      "reduced_square_sha256": result["reduced_square_sha256"],
                      "elapsed_seconds": round(monotonic() - start, 3)}, indent=2))


if __name__ == "__main__":
    main()
