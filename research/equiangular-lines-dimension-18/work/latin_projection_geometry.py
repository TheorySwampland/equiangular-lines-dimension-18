"""Exact signed isometries of the integral 30-projection subsystems."""

from itertools import combinations
import json
from pathlib import Path


def components(vertices, adjacency):
    remaining = set(vertices)
    out = []
    while remaining:
        found = {min(remaining)}
        todo = list(found)
        while todo:
            new = (adjacency[todo.pop()] & remaining) - found
            found |= new
            todo.extend(new)
        out.append(sorted(found))
        remaining -= found
    return out


def signed_k5(g):
    edges = list(combinations(range(5), 2))
    target = [[3 if i == j else (1 if set(a) & set(b) else -1)
               for j, b in enumerate(edges)] for i, a in enumerate(edges)]
    assigned = [0]
    signs = [1]
    def search():
        i = len(assigned)
        if i == 10:
            return True
        for j in range(1, 10):
            if j in assigned:
                continue
            sign = g[0][i] * target[0][j]
            if all(g[k][i] == signs[k] * sign * target[assigned[k]][j] for k in range(i)):
                assigned.append(j)
                signs.append(sign)
                if search():
                    return True
                assigned.pop()
                signs.pop()
        return False
    assert search(), "Not isometric to the standard K5-edge projection system"
    assert all(g[i][j] == signs[i] * signs[j] * target[assigned[i]][assigned[j]]
               for i in range(10) for j in range(10))
    return {"target_edge_index": assigned, "orientation": signs}


def audit(data):
    p = [x["sign"] for x in data["feasible_projection"]]
    scaled = [[sum(a * b for a, b in zip(x, y)) for y in p] for x in p]
    n = len(p)
    integer_adj = [{j for j in range(n) if i != j and scaled[i][j] % 12 == 0} for i in range(n)]
    universal = {i for i in range(n) if len(integer_adj[i]) == n - 1}
    if n == 30:
        blocks = [list(range(n))]
        nonuniversal = []
    else:
        assert n == 84 and len(universal) == 12
        nonuniversal = components(set(range(n)) - universal, integer_adj)
        assert [len(c) for c in nonuniversal] == [18] * 4
        assert all(integer_adj[i] == universal | (set(c) - {i}) for c in nonuniversal for i in c)
        blocks = [sorted(universal | set(c)) for c in nonuniversal]
    witnesses = []
    for block in blocks:
        nonzero = [{j for j in block if i != j and scaled[i][j]} for i in range(n)]
        groups = components(block, nonzero)
        assert [len(c) for c in groups] == [10, 10, 10]
        witness = []
        for group in groups:
            g = [[scaled[i][j] // 12 for j in group] for i in group]
            assert all(scaled[i][j] % 12 == 0 for i in group for j in group)
            witness.append({"projection_index": group, **signed_k5(g)})
        witnesses.append(witness)
    return {"id": data.get("id", "cyclic"), "projection_count": n,
            "universal_index": sorted(universal), "nonuniversal_component": nonuniversal,
            "orthogonal_K5_decomposition": witnesses}


def main():
    here = Path(__file__).parent
    latin = json.loads((here / "latin_projection.json").read_text())["class"]
    cyclic = json.loads((here / "extension_36.json").read_text())
    result = [audit(cyclic)]
    for row in latin:
        result.append(audit(row))
    (here / "latin_projection_geometry.json").write_text(json.dumps({"class": result}, indent=2) + "\n")
    print("Verified orthogonal K5 decomposition for all 30-projection blocks in all 12 Latin classes.")


if __name__ == "__main__":
    main()
