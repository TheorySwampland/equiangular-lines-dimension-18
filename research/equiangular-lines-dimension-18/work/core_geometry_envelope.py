"""Enumerate exact finite envelopes for norm-six vectors in integral rank-three lattices.

Run with UV_CACHE_DIR=/private/tmp/lacia-uv-cache uv run --no-project <this-file>.
Only standard-library integer arithmetic is used.
"""

from collections import Counter
from itertools import combinations_with_replacement, product
import json
from pathlib import Path


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def envelope(a, b, c):
    determinant = 216 - 6 * (a * a + b * b + c * c) + 2 * a * b * c
    if determinant <= 0:
        return None
    adjugate = [[36 - c * c, b * c - 6 * a, a * c - 6 * b],
                [b * c - 6 * a, 36 - b * b, a * b - 6 * c],
                [a * c - 6 * b, a * b - 6 * c, 36 - a * a]]
    pairing = []
    image = []
    for t in product(range(-6, 7), repeat=3):
        # Identify vectors differing by a global sign.
        first = next((x for x in t if x), 0)
        if first <= 0:
            continue
        at = [dot(row, t) for row in adjugate]
        if dot(t, at) == 6 * determinant:
            pairing.append(t)
            image.append(at)
    adjacency = []
    for i, t in enumerate(pairing):
        adjacency.append(sum(1 << j for j, at in enumerate(image)
                             if j != i and dot(t, at) % determinant == 0))
    return {"gram_off_diagonal": [a, b, c], "determinant": determinant,
            "adjugate": adjugate, "pairing": pairing,
            "integral_adjacency": adjacency}


def main():
    result = []
    for a, b, c in combinations_with_replacement(range(6), 3):
        for sign in ((1, -1) if a else (1,)):
            entry = envelope(a, b, sign * c)
            if entry is not None:
                result.append(entry)
    path = Path(__file__).with_name("core_geometry_envelope.json")
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"envelope_count": len(result),
                      "candidate_direction_count": dict(sorted(Counter(len(r["pairing"]) for r in result).items())),
                      "certificate": str(path)}, indent=2))


if __name__ == "__main__":
    main()
