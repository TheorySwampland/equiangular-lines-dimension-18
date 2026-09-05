"""Construct and independently check proper colorings of four edge neighborhoods.

Each <=19-color neighborhood certificate proves that a clique containing the
specified edge has size <=21. Coverage of edge orbits is a separate obligation.
"""

import argparse
import hashlib
import json
from pathlib import Path
import random
import time


ROOT = Path(__file__).resolve().parent


def read_graph(path):
    adjacency = None
    edge_count = 0
    for line in path.read_text().splitlines():
        fields = line.split()
        if not fields or fields[0] == "c":
            continue
        if fields[0] == "p":
            adjacency = [0] * int(fields[2])
            declared_count = int(fields[3])
        else:
            assert fields[0] == "e"
            u, v = (int(x) - 1 for x in fields[1:])
            assert u != v and not (adjacency[u] >> v & 1)
            adjacency[u] |= 1 << v
            adjacency[v] |= 1 << u
            edge_count += 1
    assert edge_count == declared_count
    return adjacency


def vertices(mask):
    while mask:
        bit = mask & -mask
        mask ^= bit
        yield bit.bit_length() - 1


def dsatur(adjacency, subset, rng):
    remaining = list(vertices(subset))
    saturation = {v: set() for v in remaining}
    degree = {v: (adjacency[v] & subset).bit_count() for v in remaining}
    tie = {v: rng.random() for v in remaining}
    colors = {}
    while remaining:
        v = max(remaining, key=lambda v: (len(saturation[v]), degree[v], tie[v]))
        color = next(c for c in range(len(remaining) + len(colors) + 1) if c not in saturation[v])
        colors[v] = color
        remaining.remove(v)
        for u in remaining:
            if adjacency[v] >> u & 1:
                saturation[u].add(color)
    return [[v + 1 for v in sorted(colors) if colors[v] == c] for c in range(max(colors.values(), default=-1) + 1)]


def verify(adjacency, anchors, classes):
    u, v = (x - 1 for x in anchors)
    assert adjacency[u] >> v & 1
    subset = adjacency[u] & adjacency[v]
    verify_subset(adjacency, subset, classes)


def verify_subset(adjacency, subset, classes):
    listed = [x - 1 for group in classes for x in group]
    assert len(set(listed)) == len(listed)
    assert set(listed) == set(vertices(subset))
    for group in classes:
        mask = sum(1 << (v - 1) for v in group)
        assert all(adjacency[v - 1] & mask == 0 for v in group)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true", help="only verify the saved certificate")
    args = parser.parse_args()
    if args.verify:
        result = json.loads((ROOT / "core_geometry_clique_certificate.json").read_text())
        path = ROOT / "core_geometry_graph" / "shell_1.dimacs"
        assert result["graph_sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
        adjacency = read_graph(path)
        for certificate in result["certificate"]:
            verify(adjacency, certificate["anchor"], certificate["classes"])
            assert certificate["color_count"] == len(certificate["classes"])
            assert certificate["anchored_clique_upper_bound"] == certificate["color_count"] + 2
        checked_whole_graph = []
        for certificate in result["whole_graph"]:
            if "classes" not in certificate:
                continue
            path = ROOT / "core_geometry_graph" / f"shell_{certificate['shell']}.dimacs"
            assert certificate["graph_sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
            adjacency = read_graph(path)
            assert certificate["vertex_count"] == len(adjacency)
            assert certificate["color_count"] == len(certificate["classes"])
            verify_subset(adjacency, (1 << len(adjacency)) - 1, certificate["classes"])
            checked_whole_graph.append(certificate["shell"])
        print(json.dumps({"status": "PASS", "edge_neighborhood_count": len(result["certificate"]),
                          "whole_graph_shell": checked_whole_graph}))
        return
    path = ROOT / "core_geometry_graph" / "shell_1.dimacs"
    adjacency = read_graph(path)
    rng = random.Random(20260906)
    result = {"graph_sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "certificate": []}
    for v in [40, 75, 112, 133]:
        anchors = [19, v]
        subset = adjacency[18] & adjacency[v - 1]
        best = None
        for trial in range(100):
            classes = dsatur(adjacency, subset, rng)
            if best is None or len(classes) < len(best):
                best = classes
            if len(best) <= 19:
                break
        verify(adjacency, anchors, best)
        certificate = {"anchor": anchors, "neighborhood_size": subset.bit_count(),
                       "color_count": len(best), "classes": best,
                       "anchored_clique_upper_bound": len(best) + 2, "trials": trial + 1}
        result["certificate"].append(certificate)
        print(json.dumps({k: v for k, v in certificate.items() if k != "classes"}), flush=True)
    result["whole_graph"] = []
    for index in [0, 2, 3]:
        path = ROOT / "core_geometry_graph" / f"shell_{index}.dimacs"
        adjacency = read_graph(path)
        subset = (1 << len(adjacency)) - 1
        best = None
        deadline = time.monotonic() + 10
        trials = 0
        while trials < 100 and time.monotonic() < deadline:
            trials += 1
            classes = dsatur(adjacency, subset, rng)
            if best is None or len(classes) < len(best):
                best = classes
            if len(best) <= 20:
                break
        verify_subset(adjacency, subset, best)
        certificate = {"shell": index, "graph_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                       "vertex_count": len(adjacency), "color_count": len(best), "trials": trials}
        if len(best) <= 22:
            certificate["classes"] = best
        result["whole_graph"].append(certificate)
        print(json.dumps({k: v for k, v in certificate.items() if k != "classes"}), flush=True)
    (ROOT / "core_geometry_clique_certificate.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
