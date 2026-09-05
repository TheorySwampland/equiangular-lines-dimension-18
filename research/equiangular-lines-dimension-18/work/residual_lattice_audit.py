"""Independently check the core-geometry envelopes, covers, and extension graphs.

UV_CACHE_DIR=/private/tmp/lacia-uv-cache uv run --no-project <this-file>

The projection Gram matrix is recovered from the supplied rational inverse,
without using the tight-frame shortcut in core_geometry_graph.py.
"""

from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

from residual_lattice_enum import adjugate, analyze_anchor, canonical_anchor, maximal_cliques, signed_isometry


ROOT = Path(__file__).resolve().parent


def main():
    envelopes = json.loads((ROOT / "core_geometry_envelope.json").read_text())
    cover_data = json.loads((ROOT / "core_geometry_graph.json").read_text())
    independent = json.loads((ROOT / "residual_lattice_enum.json").read_text())
    assert len(envelopes) == len(independent["rank_three"]) == 67
    keys = [canonical_anchor([[6, a, b], [a, 6, c], [b, c, 6]])
            for a, b, c in (e["gram_off_diagonal"] for e in envelopes)]
    assert len(set(keys)) == 67
    assert set(keys) == {canonical_anchor(a["anchor"]) for a in independent["rank_three"]}
    all_cliques = set()
    shell_count = Counter()
    for envelope_index, entry in enumerate(envelopes):
        checked = analyze_anchor(entry["gram_off_diagonal"])
        assert checked["anchor_determinant"] == entry["determinant"]
        assert adjugate(checked["anchor"]) == entry["adjugate"]
        assert [list(t) for t in checked["candidate_line"]] == entry["pairing"]
        t, h = entry["pairing"], entry["adjugate"]
        d = entry["determinant"]
        numerator = [[sum(x[i] * h[i][j] * y[j] for i in range(3) for j in range(3))
                      for y in t] for x in t]
        adjacency = [sum(1 << j for j in range(len(t)) if i != j and numerator[i][j] % d == 0)
                     for i in range(len(t))]
        assert adjacency == entry["integral_adjacency"]
        # Compare independent clique output, allowing enumeration order to differ.
        cliques = {tuple(x["line_index"]) for x in checked["maximal_clique"]}
        assert cliques == {tuple(sorted(x)) for x in maximal_cliques(adjacency)}
        for clique in cliques:
            all_cliques.add((envelope_index, clique))
            shell_count[len(clique)] += 1
    supplied = set()
    isometry_count = 0
    for entry in cover_data["cover"]:
        index, indices = entry["envelope_index"], entry["direction_index"]
        key = (index, tuple(sorted(indices)))
        assert key not in supplied
        supplied.add(key)
        if len(indices) <= 5:
            assert entry["extension_upper_bound"] == 4 * len(indices)
            continue
        envelope = envelopes[index]
        t, h, d = envelope["pairing"], envelope["adjugate"], envelope["determinant"]
        g = cover_data["representative_gram"][entry["representative_index"]]
        mapping = entry["signed_isometry"]
        assert len(mapping) == len(g) == len(indices)
        assert sorted(k for k, s in mapping) == list(range(len(g)))
        assert all(s in (-1, 1) for k, s in mapping)
        for i in range(len(indices)):
            for j in range(len(indices)):
                actual = sum(t[indices[i]][a] * h[a][b] * t[indices[j]][b]
                             for a in range(3) for b in range(3))
                ki, si = mapping[i]
                kj, sj = mapping[j]
                assert actual == d * si * sj * g[ki][kj]
        isometry_count += 1
    assert supplied == all_cliques
    assert {str(k): v for k, v in shell_count.items()} == cover_data["maximal_integral_shell_count_by_size"]
    independent_gram = [x["gram"] for x in independent["large_shell_isometry_class"]]
    matching = []
    for gram in cover_data["representative_gram"]:
        match = [i for i, h in enumerate(independent_gram) if signed_isometry(gram, h) is not None]
        assert len(match) == 1
        matching.extend(match)
    assert sorted(matching) == list(range(4))
    data = json.loads((ROOT / "extension_36.json").read_text())
    projection = data["feasible_projection"]
    inv, denominator = data["scaled_inverse"], data["inverse_denominator"]
    p = []
    for left in projection:
        row = []
        for right in projection:
            numerator = 3 * sum(x * inv[i][j] * y
                                for i, x in enumerate(left["basis_sign"])
                                for j, y in enumerate(right["basis_sign"]))
            assert numerator % denominator == 0
            row.append(numerator // denominator)
        p.append(row)
    assert all(p[i][i] == 9 for i in range(len(p)))
    graph_result = []
    for index, g in enumerate(cover_data["representative_gram"]):
        vertices = list(product(range(len(p)), range(len(g)), (1, -1)))
        path = ROOT / "core_geometry_graph" / f"shell_{index}.dimacs"
        actual = set()
        declared = None
        for line in path.read_text().splitlines():
            if line.startswith("p "):
                _, _, n, m = line.split()
                declared = (int(n), int(m))
            elif line.startswith("e "):
                _, i, j = line.split()
                edge = (int(i) - 1, int(j) - 1)
                assert edge[0] < edge[1] and edge not in actual
                actual.add(edge)
        assert declared == (len(vertices), len(actual))
        expected = set()
        for i, j in combinations(range(len(vertices)), 2):
            a, r, s = vertices[i]
            b, t, u = vertices[j]
            if p[a][b] + s*u*g[r][t] in (-3, 3):
                expected.add((i, j))
        assert actual == expected
        graph_result.append({"file": str(path.relative_to(ROOT)), "vertex_count": declared[0],
                             "edge_count": declared[1], "sha256": sha256(path.read_bytes()).hexdigest()})
    result = {"status": "passed", "anchor_count": 67, "maximal_shell_count": len(supplied),
              "shell_size_count": dict(sorted(shell_count.items())), "isometry_count": isometry_count,
              "projection_count": len(p), "graph": graph_result}
    (ROOT / "residual_lattice_audit.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
