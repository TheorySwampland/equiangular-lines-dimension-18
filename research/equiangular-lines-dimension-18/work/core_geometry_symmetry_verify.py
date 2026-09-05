"""Verify shell-1 symmetry reduction using only Python's standard library.

This verifies a sufficient subgroup from explicit permutations; neither the
claimed full group order nor a graph-automorphism package is trusted.
Run with uv run --no-project core_geometry_symmetry_verify.py.
"""

from hashlib import sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def main():
    certificate_path = ROOT / "core_geometry_symmetry.json"
    graph_path = ROOT / "core_geometry_graph/shell_1.dimacs"
    projection_path = ROOT / "extension_36.json"
    certificate = json.loads(certificate_path.read_text())
    edges = set()
    for line in graph_path.read_text().splitlines():
        if line.startswith("p "):
            _, _, n, m = line.split()
            n, m = int(n), int(m)
        elif line.startswith("e "):
            _, u, v = line.split()
            edges.add(tuple(sorted((int(u), int(v)))))
    assert len(edges) == m
    assert n == certificate["vertex_count"] and m == certificate["edge_count"]
    generators = certificate["generator"]
    domain = set(range(1, n + 1))
    for permutation in generators:
        assert len(permutation) == n and set(permutation) == domain
        for u, v in edges:
            image = tuple(sorted((permutation[u - 1], permutation[v - 1])))
            assert image in edges

    signs = [item["sign"] for item in json.loads(projection_path.read_text())["feasible_projection"]]
    assert len(signs) == 84 and n == 84 * 18
    bad_pair = [[sum(x * y for x, y in zip(s, t)) % 12 != 0 for t in signs] for s in signs]
    bad_edges = {(u, v) for u, v in edges if bad_pair[(u - 1) // 18][(v - 1) // 18]}
    assert len(bad_edges) == certificate["bad_edge_count"]

    covered = set()
    orbit_sizes = []
    for entry in certificate["bad_edge_orbit"]:
        representative = tuple(entry["representative"])
        assert representative in bad_edges
        orbit = {representative}
        queue = [representative]
        while queue:
            u, v = queue.pop()
            for permutation in generators:
                image = tuple(sorted((permutation[u - 1], permutation[v - 1])))
                if image not in orbit:
                    orbit.add(image)
                    queue.append(image)
        assert not (covered & orbit)
        assert len(orbit) == entry["orbit_size"]
        assert len(orbit & bad_edges) == entry["bad_edge_count"]
        covered |= orbit
        orbit_sizes.append(len(orbit))
    assert bad_edges <= covered

    remaining = set(domain)
    vertex_orbits = []
    while remaining:
        representative = min(remaining)
        orbit = {representative}
        queue = [representative]
        while queue:
            u = queue.pop()
            for permutation in generators:
                v = permutation[u - 1]
                if v not in orbit:
                    orbit.add(v)
                    queue.append(v)
        remaining -= orbit
        vertex_orbits.append({"representative": representative, "size": len(orbit)})
    result = {
        "status": "verified",
        "certificate_sha256": sha256(certificate_path.read_bytes()).hexdigest(),
        "graph_sha256": sha256(graph_path.read_bytes()).hexdigest(),
        "projection_sha256": sha256(projection_path.read_bytes()).hexdigest(),
        "verified_generator_count": len(generators),
        "bad_edge_count": len(bad_edges),
        "bad_edge_orbit_size": orbit_sizes,
        "vertex_orbit": vertex_orbits,
        "full_group_order_used": False,
    }
    (ROOT / "core_geometry_symmetry_verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
