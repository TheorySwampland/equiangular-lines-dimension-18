"""Reduce the residual envelopes to four finite exact extension graphs.

Input: extension_36.json and core_geometry_envelope.json in this directory.
Run with uv run --no-project <this-file>; standard library only.
"""

from collections import Counter
from itertools import combinations, permutations, product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def determinant(g):
    a, b, c = g[0]
    d, e, f = g[1]
    h, i, j = g[2]
    return a * (e * j - f * i) - b * (d * j - f * h) + c * (d * i - e * h)


def maximal_clique(adjacency):
    result = []

    def visit(r, p, x):
        if not (p or x):
            result.append([i for i in range(len(adjacency)) if r >> i & 1])
            return
        u = max((i for i in range(len(adjacency)) if (p | x) >> i & 1),
                key=lambda i: (p & adjacency[i]).bit_count())
        q = p & ~adjacency[u]
        while q:
            bit = q & -q
            q ^= bit
            i = bit.bit_length() - 1
            visit(r | bit, p & adjacency[i], x & adjacency[i])
            p ^= bit
            x |= bit

    visit(0, (1 << len(adjacency)) - 1, 0)
    return result


def isometry(g, h):
    """Return an explicit signed permutation carrying Gram g to Gram h."""
    n = len(g)
    if n != len(h):
        return None
    source = next(t for t in combinations(range(n), 3)
                  if determinant([[g[i][j] for j in t] for i in t]))
    for target in permutations(range(n), 3):
        for sign in product((1, -1), repeat=2):
            sign = (1,) + sign  # A global sign never changes a line shell.
            if any(g[source[i]][source[j]] != sign[i] * sign[j] * h[target[i]][target[j]]
                   for i in range(3) for j in range(i)):
                continue
            pairing = {tuple(s * sign[j] * h[k][target[j]] for j in range(3)): (k, s)
                       for k in range(n) for s in (1, -1)}
            mapping = [pairing.get(tuple(g[i][j] for j in source)) for i in range(n)]
            if all(x is not None for x in mapping):
                assert len({x[0] for x in mapping}) == n
                assert all(g[i][j] == mapping[i][1] * mapping[j][1] * h[mapping[i][0]][mapping[j][0]]
                           for i in range(n) for j in range(n))
                return mapping
    return None


def main():
    envelopes = json.loads((ROOT / "core_geometry_envelope.json").read_text())
    representatives = []
    cover = []
    count = Counter()
    for index, envelope in enumerate(envelopes):
        t, adj, d = envelope["pairing"], envelope["adjugate"], envelope["determinant"]
        numerator = [[sum(x * adj[i][j] * y for i, x in enumerate(v) for j, y in enumerate(w))
                      for w in t] for v in t]
        for indices in maximal_clique(envelope["integral_adjacency"]):
            count[len(indices)] += 1
            entry = {"envelope_index": index, "direction_index": indices}
            if len(indices) <= 5:
                entry["extension_upper_bound"] = 4 * len(indices)
            else:
                assert all(numerator[i][j] % d == 0 for i in indices for j in indices)
                g = [[numerator[i][j] // d for j in indices] for i in indices]
                for r, h in enumerate(representatives):
                    mapping = isometry(g, h)
                    if mapping is not None:
                        break
                else:
                    r = len(representatives)
                    representatives.append(g)
                    mapping = [(i, 1) for i in range(len(g))]
                entry.update(representative_index=r, signed_isometry=mapping)
            cover.append(entry)
    assert len(representatives) == 4
    result = {"maximal_integral_shell_count_by_size": dict(sorted(count.items())),
              "representative_gram": representatives, "cover": cover}
    (ROOT / "core_geometry_graph.json").write_text(json.dumps(result, indent=2) + "\n")
    data = json.loads((ROOT / "extension_36.json").read_text())
    signs = [x["sign"] for x in data["feasible_projection"]]
    projection = [[sum(x * y for x, y in zip(s, t)) // 4 for t in signs] for s in signs]
    assert all(sum(x * y for x, y in zip(s, t)) % 4 == 0 for s in signs for t in signs)
    graph_dir = ROOT / "core_geometry_graph"
    graph_dir.mkdir(exist_ok=True)
    graphs = []
    for index, gram in enumerate(representatives):
        vertices = list(product(range(len(signs)), range(len(gram)), (1, -1)))
        edges = []
        for i, (p, r, s) in enumerate(vertices):
            for j in range(i):
                q, t, u = vertices[j]
                if projection[p][q] + s * u * gram[r][t] in (-3, 3):
                    edges.append((j + 1, i + 1))
        path = graph_dir / f"shell_{index}.dimacs"
        with path.open("w") as stream:
            stream.write(f"c Exact 36-core extension graph; shell {index}.\n")
            stream.write(f"p edge {len(vertices)} {len(edges)}\n")
            for i, j in edges:
                stream.write(f"e {i} {j}\n")
        graphs.append({"representative": index, "direction_count": len(gram),
                       "vertex_count": len(vertices), "edge_count": len(edges), "file": str(path)})
    print(json.dumps({"maximal_integral_shell_count_by_size": result["maximal_integral_shell_count_by_size"],
                      "graphs": graphs}, indent=2))


if __name__ == "__main__":
    main()
