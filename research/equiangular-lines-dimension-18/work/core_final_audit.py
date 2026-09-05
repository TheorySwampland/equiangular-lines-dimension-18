"""Independent certificate audit for the final extension bound.

UV_CACHE_DIR=/private/tmp/lacia-uv-cache uv run --no-project <this-file>

No generator, graph-search, or coloring-construction implementation is imported.
This verifier checks static permutations, forms edge orbits by disjoint-set
union, and verifies every independent set in the neighborhood colorings.
"""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_coloring(adjacency, classes, expected):
    listed = set()
    for group in classes:
        assert group
        vertices = [x - 1 for x in group]
        assert len(vertices) == len(set(vertices))
        assert not listed.intersection(vertices)
        listed.update(vertices)
        assert all(y not in adjacency[x] for x, y in combinations(vertices, 2))
    assert listed == expected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shell", type=int, default=1)
    parser.add_argument("--symmetry", type=Path)
    parser.add_argument("--coloring", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--global-coloring", action="store_true")
    args = parser.parse_args()
    graph_path = ROOT / "core_geometry_graph" / f"shell_{args.shell}.dimacs"
    symmetry_path = args.symmetry or ROOT / "core_geometry_symmetry.json"
    coloring_path = args.coloring or ROOT / "core_geometry_clique_certificate.json"
    output = args.output or ROOT / ("core_final_audit.json" if args.shell == 1 else f"core_final_shell_{args.shell}.json")
    projection_path = ROOT / "extension_36.json"
    edges = set()
    adjacency = None
    for line in graph_path.read_text().splitlines():
        fields = line.split()
        if not fields or fields[0] == "c":
            continue
        if fields[0] == "p":
            assert adjacency is None and fields[1] == "edge"
            n, m = map(int, fields[2:])
            adjacency = [set() for _ in range(n)]
        else:
            assert fields[0] == "e" and adjacency is not None
            u, v = (int(x) - 1 for x in fields[1:])
            assert 0 <= u < v < n and (u, v) not in edges
            edges.add((u, v))
            adjacency[u].add(v)
            adjacency[v].add(u)
    assert len(edges) == m
    previous_audit = json.loads((ROOT / "residual_lattice_audit.json").read_text())
    previous_graph = previous_audit["graph"][args.shell]
    assert (n, m) == (previous_graph["vertex_count"], previous_graph["edge_count"])
    graph_hash = digest(graph_path)
    assert graph_hash == previous_graph["sha256"]
    coloring_data = json.loads(coloring_path.read_text())
    if args.global_coloring:
        matching = [x for x in coloring_data["whole_graph"] if x["shell"] == args.shell]
        assert len(matching) == 1
        certificate = matching[0]
        assert certificate["graph_sha256"] == graph_hash
        assert certificate["vertex_count"] == n
        classes = certificate["classes"]
        assert len(classes) == certificate["color_count"] <= 21
        check_coloring(adjacency, classes, set(range(n)))
        result = {"status": "passed", "shell": args.shell, "graph_sha256": graph_hash,
                  "coloring_sha256": digest(coloring_path), "vertex_count": n,
                  "clique_search_used": False, "global_color_count": len(classes),
                  "clique_upper_bound": len(classes)}
        output.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2))
        return

    projection = json.loads(projection_path.read_text())
    signs = [x["basis_sign"] for x in projection["feasible_projection"]]
    inv = projection["scaled_inverse"]
    denominator = projection["inverse_denominator"]
    nonintegral = set()
    for i, j in combinations(range(len(signs)), 2):
        numerator = sum(a * inv[k][l] * b for k, a in enumerate(signs[i])
                        for l, b in enumerate(signs[j]))
        if numerator % denominator:
            nonintegral.add((i, j))
    assert len(signs) == 84
    assert n % len(signs) == 0
    block_width = n // len(signs)
    gram = json.loads((ROOT / "core_geometry_graph.json").read_text())["representative_gram"][args.shell]
    assert block_width == 2 * len(gram)
    off_diagonal = sorted({gram[i][j] for i in range(len(gram)) for j in range(i)})
    integral_bound = 21
    if 3 not in {abs(x) for x in off_diagonal}:
        # Two distinct orthogonal K5 projection groups need residual product ±3.
        # Thus at most one group is nonempty, and its analytic bound is ten.
        integral_bound = min(integral_bound, 10)
    if 0 not in off_diagonal:
        # Within one K5 group distinct residual directions must be orthogonal.
        # Thus each of the three groups uses at most one direction (<=4 lines).
        integral_bound = min(integral_bound, 12)
    bad_edges = sorted((u, v) for u, v in edges
                       if tuple(sorted((u // block_width, v // block_width))) in nonintegral)
    index = {edge: i for i, edge in enumerate(bad_edges)}
    parent = list(range(len(bad_edges)))
    size = [1] * len(parent)

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def join(i, j):
        i, j = root(i), root(j)
        if i == j:
            return
        if size[i] < size[j]:
            i, j = j, i
        parent[j] = i
        size[i] += size[j]

    symmetry = json.loads(symmetry_path.read_text())
    assert symmetry["vertex_count"] == n and symmetry["edge_count"] == m
    assert len(bad_edges) == symmetry["bad_edge_count"]
    domain = set(range(n))
    for generator in symmetry["generator"]:
        p = [x - 1 for x in generator]
        assert len(p) == n and set(p) == domain
        for u, v in edges:
            a, b = p[u], p[v]
            assert (min(a, b), max(a, b)) in edges
        # This additional property is checked, not assumed. It permits DSU to
        # compute the action on just the nonintegral-projection edge subset.
        for i, (u, v) in enumerate(bad_edges):
            a, b = p[u], p[v]
            image = (min(a, b), max(a, b))
            assert image in index
            join(i, index[image])
    orbit_size = Counter(root(i) for i in range(len(bad_edges)))
    assert len(orbit_size) == len(symmetry["bad_edge_orbit"])
    claimed_roots = []
    for entry in symmetry["bad_edge_orbit"]:
        edge = tuple(sorted(x - 1 for x in entry["representative"]))
        r = root(index[edge])
        claimed_roots.append(r)
        assert orbit_size[r] == entry["orbit_size"] == entry["bad_edge_count"]
    assert len(set(claimed_roots)) == len(claimed_roots) == len(orbit_size)

    if "shell" in coloring_data:
        matching = [x for x in coloring_data["shell"] if x["shell"] == args.shell]
        assert len(matching) == 1
        coloring = matching[0]
        assert coloring["symmetry_sha256"] == digest(symmetry_path)
    else:
        coloring = coloring_data
    assert coloring["graph_sha256"] == graph_hash
    covered = set()
    color_result = []
    for certificate in coloring["certificate"]:
        edge = tuple(sorted(x - 1 for x in certificate["anchor"]))
        assert edge in index
        r = root(index[edge])
        assert r not in covered
        covered.add(r)
        u, v = edge
        neighborhood = adjacency[u] & adjacency[v]
        classes = certificate["classes"]
        assert len(classes) == certificate["color_count"] <= 19
        check_coloring(adjacency, classes, neighborhood)
        assert len(neighborhood) == certificate["neighborhood_size"]
        assert len(classes) + 2 == certificate["anchored_clique_upper_bound"]
        color_result.append({"anchor": [x + 1 for x in edge], "edge_orbit_size": orbit_size[r],
                             "neighborhood_size": len(neighborhood), "color_count": len(classes),
                             "anchored_clique_upper_bound": len(classes) + 2})
    assert covered == set(orbit_size)
    result = {"status": "passed", "shell": args.shell, "graph_sha256": graph_hash,
              "symmetry_sha256": digest(symmetry_path), "coloring_sha256": digest(coloring_path),
              "projection_sha256": digest(projection_path),
              "verified_permutation_count": len(symmetry["generator"]),
              "nonintegral_projection_edge_count": len(bad_edges),
              "subgroup_edge_orbit_count": len(orbit_size), "full_automorphism_group_used": False,
              "clique_search_used": False, "neighborhood_certificate": color_result,
              "residual_gram_off_diagonal": off_diagonal,
              "integral_projection_branch_upper_bound": integral_bound,
              "nonintegral_projection_branch_upper_bound": max(x["anchored_clique_upper_bound"] for x in color_result),
              "clique_upper_bound": max(integral_bound, max(x["anchored_clique_upper_bound"] for x in color_result))}
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
