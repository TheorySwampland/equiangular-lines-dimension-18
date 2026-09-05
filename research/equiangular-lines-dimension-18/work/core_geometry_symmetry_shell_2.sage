"""Exact graph automorphisms and bad-projection edge orbits of shell 2.

Run with DOT_SAGE=/private/tmp/core_geometry_symmetry_shell_2_sage
sage -python this-file.sage. Labels are one-based DIMACS labels.
Each orbit is explored in the full graph before intersecting bad edges.
"""

import json
from pathlib import Path
import signal
import time

from sage.all import Graph


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "core_geometry_symmetry_shell_2.json"
started = time.monotonic()
result = {"shell_index": 2, "vertex_count": 2016, "complete": False}


def expire(signum, frame):
    result["elapsed_seconds"] = time.monotonic() - started
    result["timeout_seconds"] = 30
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
    raise TimeoutError("30-second shell 2 symmetry budget exhausted")


signal.signal(signal.SIGALRM, expire)
signal.alarm(30)
edges = []
for line in (ROOT / "core_geometry_graph/shell_2.dimacs").read_text().splitlines():
    if line.startswith("e "):
        _, u, v = line.split()
        edges.append(tuple(sorted((int(u), int(v)))))
graph = Graph([list(range(1, 2017)), edges], format="vertices_and_edges")
result["edge_count"] = graph.size()
print("Graph loaded", graph.order(), graph.size(), flush=True)
group = graph.automorphism_group(algorithm="bliss")
perms = [[int(g(i)) for i in range(1, 2017)] for g in group.gens()]
result.update(group_order=int(group.order()), generator=perms)
print("Group", group.order(), "generators", len(perms), "seconds",
      time.monotonic() - started, flush=True)
signs = [r["sign"] for r in json.loads((ROOT / "extension_36.json").read_text())["feasible_projection"]]
bad = [[sum(x * y for x, y in zip(s, t)) % 12 != 0 for t in signs] for s in signs]
bad_edges = {e for e in edges if bad[(e[0] - 1) // 24][(e[1] - 1) // 24]}
result["bad_edge_count"] = len(bad_edges)
edge_set = set(edges)
incident = [[] for _ in range(2016)]
for u, v in edges:
    incident[u - 1].append((u, v))
    incident[v - 1].append((u, v))
for p in perms:
    assert sorted(p) == list(range(1, 2017))
    affected = {edge for i, image in enumerate(p) if image != i + 1 for edge in incident[i]}
    assert all(tuple(sorted((p[u - 1], p[v - 1]))) in edge_set for u, v in affected)
result["generators_verified"] = True
print("All generators verified as graph automorphisms", flush=True)
remaining = set(bad_edges)
orbits = []
result["bad_edge_orbit"] = orbits
while remaining:
    representative = min(remaining)
    reached = {representative}
    queue = [representative]
    while queue:
        u, v = queue.pop()
        for p in perms:
            a, b = p[u - 1], p[v - 1]
            edge = (a, b) if a < b else (b, a)
            if edge not in reached:
                reached.add(edge)
                queue.append(edge)
    hit = reached & bad_edges
    remaining -= hit
    orbits.append({"representative": representative, "orbit_size": len(reached),
                   "bad_edge_count": len(hit)})
    print("Orbit", orbits[-1], "remaining", len(remaining), flush=True)
signal.alarm(0)
result["complete"] = True
result["elapsed_seconds"] = time.monotonic() - started
OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
