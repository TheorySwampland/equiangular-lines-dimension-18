"""Exhaust all extension projections for each classified order-six Latin core."""

from collections import Counter
from fractions import Fraction
import json
from pathlib import Path

from extension_check import enumerate_projection


def gram(square):
    assert len(square) == 6 and all(len(row) == 6 for row in square)
    assert all(sorted(row) == list(range(6)) for row in square)
    assert all(sorted(square[i][j] for i in range(6)) == list(range(6)) for j in range(6))
    points = [(i, j, square[i][j]) for i in range(6) for j in range(6)]
    g = [[2 * sum(x == y for x, y in zip(a, b)) - 1 for b in points] for a in points]
    assert all(sum(g[i][k] * g[k][j] for k in range(36)) == 12 * g[i][j]
               for i in range(36) for j in range(36))
    return g


def main():
    here = Path(__file__).parent
    reps = json.loads((here / "latin_classification_representative.json").read_text())
    result = []
    for row in reps["class"]:
        square = row["representative"]
        data = enumerate_projection(gram(square))
        assert data["rank"] == 15
        assert set(data["compatible_projection_norm_count"]) == {"3"}
        signs = [p["sign"] for p in data["feasible_projection"]]
        # A standard projection uses one A5 component only: choose three of its six indices.
        standard = set()
        from itertools import combinations
        for component in range(3):
            for triple in combinations(range(6), 3):
                p = tuple(1 if (i, j, square[i][j])[component] in triple else -1
                          for i in range(6) for j in range(6))
                standard.add(p if p[0] == 1 else tuple(-x for x in p))
        assert len(standard) == 30 and standard <= set(map(tuple, signs))
        inner = Counter(str(Fraction(sum(a * b for a, b in zip(s, t)), 12))
                        for i, s in enumerate(signs) for t in signs[i + 1:])
        data.update({"id": row["id"], "latin_square": square,
                     "projection_count": len(signs), "standard_projection_count": len(standard),
                     "pair_inner_product_count": dict(sorted(inner.items()))})
        result.append(data)
        print(f'class {row["id"]}: {len(signs)} projections, 30 standard', flush=True)
    (here / "latin_projection.json").write_text(json.dumps({"class": result}, indent=2) + "\n")


if __name__ == "__main__":
    main()
