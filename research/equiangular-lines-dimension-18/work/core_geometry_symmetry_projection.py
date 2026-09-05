"""Compute exact isometries of the 84 projection lines using SageMath.

Run: DOT_SAGE=/private/tmp/core_geometry_symmetry_projection_sage sage -python <file>
The signed vertex 2*i+b denotes (-1)^b times projection i. Edge colors
are three times the projection inner products, hence exact integers.
"""

from collections import Counter, deque
from itertools import combinations
import json
from pathlib import Path
import time

from sage.all import Graph


ROOT = Path(__file__).resolve().parent


def pair_orbits(pairs, generators):
    remaining = set(pairs)
    result = []
    while remaining:
        seed = min(remaining)
        remaining.remove(seed)
        orbit = [seed]
        queue = deque([seed])
        while queue:
            a, b = queue.popleft()
            for generator in generators:
                pair = tuple(sorted((generator[a], generator[b])))
                if pair in remaining:
                    remaining.remove(pair)
                    queue.append(pair)
                    orbit.append(pair)
        result.append(sorted(orbit))
    return result


def main():
    start = time.monotonic()
    data = json.loads((ROOT / "extension_36.json").read_text())
    signs = [x["sign"] for x in data["feasible_projection"]]
    n = len(signs)
    numerators = [[sum(a * b for a, b in zip(s, t)) for t in signs] for s in signs]
    assert all(x % 4 == 0 for row in numerators for x in row)
    gram = [[x // 4 for x in row] for row in numerators]
    signed_gram = [[(-1) ** (i % 2 + j % 2) * gram[i // 2][j // 2]
                    for j in range(2 * n)] for i in range(2 * n)]
    graph = Graph()
    graph.add_vertices(range(2 * n))
    graph.add_edges((i, j, signed_gram[i][j]) for i, j in combinations(range(2 * n), 2))
    group = graph.automorphism_group(edge_labels=True)
    generators = [[int(g(i)) for i in range(2 * n)] for g in group.gens()]
    assert all(signed_gram[i][j] == signed_gram[g[i]][g[j]]
               for g in generators for i in range(2 * n) for j in range(2 * n))
    assert all(g[2 * i] // 2 == g[2 * i + 1] // 2
               for g in generators for i in range(n))
    line_generators = [[g[2 * i] // 2 for i in range(n)] for g in generators]
    unsigned_nonintegral = [(i, j) for i, j in combinations(range(n), 2) if gram[i][j] % 3]
    unsigned_orbits = pair_orbits(unsigned_nonintegral, line_generators)
    signed_nonintegral = [(i, j) for i, j in combinations(range(2 * n), 2)
                          if signed_gram[i][j] % 3]
    signed_orbits = pair_orbits(signed_nonintegral, generators)
    result = {
        "signed_vertex_encoding": "2 * projection_index + sign_bit; sign = (-1)^sign_bit",
        "gram_scale": 3,
        "group_order": int(group.order()),
        "signed_vertex_orbits": [sorted(map(int, o)) for o in group.orbits()],
        "signed_generators": generators,
        "line_generators": line_generators,
        "unsigned_nonintegral_pair_orbits": [
            {"size": len(o), "representative": o[0],
             "absolute_scaled_inner_product": abs(gram[o[0][0]][o[0][1]]), "pairs": o}
            for o in unsigned_orbits],
        "signed_nonintegral_pair_orbits": [
            {"size": len(o), "representative": o[0],
             "scaled_inner_product": signed_gram[o[0][0]][o[0][1]], "pairs": o}
            for o in signed_orbits],
        "elapsed_seconds": time.monotonic() - start,
    }
    (ROOT / "core_geometry_symmetry_projection.json").write_text(json.dumps(result, indent=2) + "\n")
    summary = {key: value for key, value in result.items()
               if key not in {"signed_generators", "line_generators", "signed_vertex_orbits",
                              "unsigned_nonintegral_pair_orbits", "signed_nonintegral_pair_orbits"}}
    summary["signed_vertex_orbit_sizes"] = [len(o) for o in result["signed_vertex_orbits"]]
    summary["unsigned_nonintegral_pair_orbits"] = [
        {k: v for k, v in o.items() if k != "pairs"} for o in result["unsigned_nonintegral_pair_orbits"]]
    summary["signed_nonintegral_pair_orbits"] = [
        {k: v for k, v in o.items() if k != "pairs"} for o in result["signed_nonintegral_pair_orbits"]]
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
