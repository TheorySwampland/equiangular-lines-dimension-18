"""Independent row-based enumeration and direct paratopy-orbit certificate audit.

This script does not import latin_classification_enum.py. Its normalization
chooses a first column and arbitrary row order, the dual of that generator's
first-row / column-order normalization.
"""

from itertools import permutations
from pathlib import Path
import hashlib
import json


N = 6
PERMUTATIONS = tuple(permutations(range(N)))


def enumerate_by_row():
    rows = [tuple(range(N))]
    used = [{j} for j in range(N)]
    choices = [[p for p in PERMUTATIONS if p[0] == i] for i in range(N)]
    answer = []

    def extend():
        if len(rows) == N:
            answer.append("".join(str(x) for row in rows for x in row))
            return
        for row in choices[len(rows)]:
            if all(x not in used[j] for j, x in enumerate(row)):
                rows.append(row)
                for j, x in enumerate(row):
                    used[j].add(x)
                extend()
                for j, x in enumerate(row):
                    used[j].remove(x)
                rows.pop()

    extend()
    return answer


def dual_orbit(square):
    answer = set()
    triples = [(i, j, square[i][j]) for i in range(N) for j in range(N)]
    for role in permutations(range(3)):
        conjugate = [[-1] * N for _ in range(N)]
        for triple in triples:
            i, j, k = [triple[p] for p in role]
            assert conjugate[i][j] == -1
            conjugate[i][j] = k
        for first_column in range(N):
            for row_order in PERMUTATIONS:
                symbol = {conjugate[row_order[i]][first_column]: i for i in range(N)}
                column = {j: symbol[conjugate[row_order[0]][j]] for j in range(N)}
                result = [[-1] * N for _ in range(N)]
                for i, old_row in enumerate(row_order):
                    for old_column in range(N):
                        result[i][column[old_column]] = symbol[conjugate[old_row][old_column]]
                assert result[0] == list(range(N))
                assert [row[0] for row in result] == list(range(N))
                answer.add("".join(str(x) for row in result for x in row))
    return answer


def main():
    directory = Path(__file__).parent
    certificate = json.loads((directory / "latin_classification_certificate.json").read_text())
    independently_enumerated = enumerate_by_row()
    assert independently_enumerated == certificate["reduced_square_encoding"]
    digest = hashlib.sha256(("\n".join(independently_enumerated) + "\n").encode()).hexdigest()
    assert digest == certificate["reduced_square_sha256"]
    seen = set()
    counts = []
    for entry in certificate["paratopy_class"]:
        orbit = dual_orbit(entry["representative"])
        expected = {square for square, class_id in zip(
            certificate["reduced_square_encoding"],
            certificate["reduced_square_paratopy_class_id"]) if class_id == entry["id"]}
        assert orbit == expected
        assert seen.isdisjoint(orbit)
        seen |= orbit
        counts.append(len(orbit))
    assert seen == set(independently_enumerated)
    result = {"independent_enumeration": "complete rows rather than individual cells",
              "independent_orbit_check": "all six roles, first column, and arbitrary row order",
              "reduced_square_count": len(independently_enumerated),
              "reduced_square_sha256": digest,
              "paratopy_class_count": len(counts),
              "direct_orbit_count": counts,
              "all_classes_disjoint_and_cover_all_reduced_squares": True}
    (directory / "latin_classification_audit.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
