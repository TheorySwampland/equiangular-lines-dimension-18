"""Exact finite ADE height-one bound; standard-library arithmetic only.

Run with UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project
python research/equiangular-lines-dimension-18/work/local_graph_root_height.py

The mathematical reduction is in local_graph_root_height.md.  This program
uses neither a root-system library nor floating point.  The ADE classification
is a mathematical input, not a conclusion of the enumeration.
"""

from collections import deque
from fractions import Fraction
import json
from pathlib import Path
import time


def cartan(kind, rank):
    matrix = [[2 * (i == j) for j in range(rank)] for i in range(rank)]
    if kind == "A":
        edges = [(i, i + 1) for i in range(rank - 1)]
    else:
        arms = [1, 1, rank - 3] if kind == "D" else [1, 2, rank - 4]
        edges = []
        following = 1
        for length in arms:
            previous = 0
            for _ in range(length):
                edges.append((previous, following))
                previous = following
                following += 1
        assert following == rank
    for i, j in edges:
        matrix[i][j] = matrix[j][i] = -1
    return matrix


def inverse(matrix):
    n = len(matrix)
    augmented = [list(map(Fraction, row)) + [Fraction(i == j) for j in range(n)]
                 for i, row in enumerate(matrix)]
    for i in range(n):
        pivot = next(j for j in range(i, n) if augmented[j][i])
        augmented[i], augmented[pivot] = augmented[pivot], augmented[i]
        value = augmented[i][i]
        augmented[i] = [x / value for x in augmented[i]]
        for j in range(n):
            if j != i and augmented[j][i]:
                value = augmented[j][i]
                augmented[j] = [x - value * y for x, y in zip(augmented[j], augmented[i])]
    return [row[n:] for row in augmented]


def roots(matrix):
    """Close the simple roots under their exact integral reflections."""
    n = len(matrix)
    found = {tuple(int(i == j) for j in range(n)) for i in range(n)}
    queue = deque(found)
    while queue:
        root = queue.popleft()
        for i in range(n):
            pairing = sum(matrix[i][j] * root[j] for j in range(n))
            reflected = list(root)
            reflected[i] -= pairing
            reflected = tuple(reflected)
            if reflected not in found:
                found.add(reflected)
                queue.append(reflected)
    for root in found:
        assert sum(root[i] * matrix[i][j] * root[j]
                   for i in range(n) for j in range(n)) == 2
        assert all(x >= 0 for x in root) or all(x <= 0 for x in root)
    return sorted(root for root in found if all(x >= 0 for x in root))


def component_options(kind, rank):
    matrix = cartan(kind, rank)
    inv = inverse(matrix)
    positive = roots(matrix)
    expected = {"A": rank * (rank + 1) // 2,
                "D": rank * (rank - 1), "E": {6: 36, 7: 63, 8: 120}.get(rank)}[kind]
    assert len(positive) == expected
    # Inverse positivity also independently verifies monotonicity under adding
    # nonnegative simple pairings, although the enumeration does not use it.
    assert all(x > 0 for row in inv for x in row)
    best = {}
    for mask in range(1, 1 << rank):
        support = [i for i in range(rank) if mask >> i & 1]
        norm = sum((inv[i][j] for i in support for j in support), Fraction())
        if norm <= Fraction(5, 2):
            height_one = sum(sum(root[i] for i in support) == 1 for root in positive)
            candidate = {"type": kind + str(rank), "mark": support,
                         "norm": str(norm), "height_one": height_one}
            if norm not in best or height_one > best[norm]["height_one"]:
                best[norm] = candidate
    return [(rank, norm, item) for norm, item in sorted(best.items())], {
        "type": kind + str(rank), "rank": rank,
        "positive_root_count": len(positive), "cartan": matrix,
        "options": [item for _, item in sorted(best.items())]}


def main():
    started = time.process_time()
    options = []
    components = []
    for kind, ranks in [("A", range(1, 11)), ("D", range(4, 11)), ("E", range(6, 9))]:
        for rank in ranks:
            new_options, record = component_options(kind, rank)
            options.extend(new_options)
            components.append(record)
    # Ordered component decompositions are allowed.  Repetition causes only
    # harmless duplicates; every unordered ADE decomposition is included.
    best = {(0, Fraction()): (0, [])}
    for total_rank in range(11):
        current = [(norm, value) for (rank, norm), value in best.items() if rank == total_rank]
        for norm, (count, witness) in current:
            for rank, added_norm, item in options:
                key = (total_rank + rank, norm + added_norm)
                if key[0] > 10 or key[1] > Fraction(5, 2):
                    continue
                candidate = (count + item["height_one"], witness + [item])
                if key not in best or candidate[0] > best[key][0]:
                    best[key] = candidate
    final = [{"norm": str(norm), "height_one": count, "witness": witness}
             for (rank, norm), (count, witness) in sorted(best.items()) if rank == 10]
    exact = best[(10, Fraction(5, 2))]
    up_to = max((count, norm, witness) for (rank, norm), (count, witness) in best.items()
                if rank == 10)
    assert exact[0] == 45
    assert up_to[0] == 45
    result = {"arithmetic": "exact fractions and integers", "rank": 10,
              "norm_budget": "5/2", "exact_norm_maximum": exact[0],
              "at_most_norm_maximum": up_to[0], "maximizer": exact[1],
              "component_table": components, "rank_10_table": final,
              "cpu_seconds": time.process_time() - started}
    output = Path(__file__).with_suffix(".json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in
                      ["exact_norm_maximum", "at_most_norm_maximum", "maximizer", "cpu_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
