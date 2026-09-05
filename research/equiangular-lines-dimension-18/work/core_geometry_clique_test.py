"""Cross-check the C++ threshold solver against exhaustive subset enumeration."""

import argparse
import itertools
import json
from pathlib import Path
import random
import subprocess
import tempfile


def exact_clique_number(n, edges, anchor=None, anchor2=None):
    adjacency = [0] * n
    for u, v in edges:
        adjacency[u] |= 1 << v
        adjacency[v] |= 1 << u
    clique = bytearray(1 << n)
    clique[0] = 1
    best = 0
    for mask in range(1, 1 << n):
        bit = mask & -mask
        v = bit.bit_length() - 1
        rest = mask ^ bit
        if clique[rest] and rest & ~adjacency[v] == 0:
            clique[mask] = 1
            if (anchor is None or mask & (1 << anchor)) and (anchor2 is None or mask & (1 << anchor2)):
                best = max(best, mask.bit_count())
    return best


def check(binary, path, n, edges, omega, anchor=None, anchor2=None):
    path.write_text(
        f"p edge {n} {len(edges)}\n"
        + "".join(f"e {u + 1} {v + 1}\n" for u, v in sorted(edges))
    )
    checked = 0
    for target in sorted({1, max(1, omega), omega + 1, n + 1}):
        result = json.loads(
            subprocess.check_output(
                [binary, str(path), str(target), "10", str(anchor + 1 if anchor is not None else 0),
                 str(anchor2 + 1 if anchor2 is not None else 0)],
                text=True,
            )
        )
        expected = "WITNESS" if omega >= target else "EXCLUDED"
        assert result["status"] == expected, (n, omega, target, result)
        witness = [v - 1 for v in result["clique"]]
        assert len(set(witness)) == len(witness)
        assert all(tuple(sorted(pair)) in edges for pair in itertools.combinations(witness, 2))
        if expected == "WITNESS":
            assert len(witness) >= target
            if anchor is not None:
                assert anchor in witness
            if anchor2 is not None:
                assert anchor2 in witness
        else:
            assert result["upper_bound"] == target - 1
        checked += 1
    return checked


def check_batch(binary, path, edges, omega):
    edge_path = path.with_suffix(".edges")
    edge_path.write_text("".join(f"{u + 1} {v + 1}\n" for u, v in sorted(edges)))
    checked = 0
    for target in sorted({2, max(2, omega), omega + 1}):
        result = json.loads(subprocess.check_output(
            [binary, str(path), str(target), "10", "--edges", str(edge_path)], text=True))
        expected = "WITNESS" if edges and omega >= target else "EXCLUDED"
        assert result["status"] == expected, (omega, target, result)
        assert result["scope"] == "edge_list"
        if expected == "EXCLUDED":
            assert result["completed_cases"] == len(edges)
        else:
            witness = [v - 1 for v in result["clique"]]
            assert len(witness) >= target
            assert len(set(witness)) == len(witness)
            assert all(tuple(sorted(pair)) in edges for pair in itertools.combinations(witness, 2))
        checked += 1
    return checked


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("binary", nargs="?", default="/tmp/core_geometry_clique")
    args = parser.parse_args()
    rng = random.Random(20260906)
    checked = 0
    graphs = 0
    with tempfile.TemporaryDirectory(prefix="core_geometry_clique_test_") as directory:
        path = Path(directory) / "graph.dimacs"
        for n in range(13):
            for density in [0, 0.15, 0.35, 0.65, 0.85, 1]:
                edges = {pair for pair in itertools.combinations(range(n), 2) if rng.random() < density}
                omega = exact_clique_number(n, edges)
                checked += check(args.binary, path, n, edges, omega)
                if n:
                    checked += check(args.binary, path, n, edges, exact_clique_number(n, edges, 0), 0)
                if n > 1:
                    checked += check(args.binary, path, n, edges, exact_clique_number(n, edges, 0, 1), 0, 1)
                checked += check_batch(args.binary, path, edges, omega)
                graphs += 1
        for n in [23, 65, 129]:
            edges = set(itertools.combinations(range(n), 2))
            checked += check(args.binary, path, n, edges, n)
            graphs += 1
        edges = {(u, v) for u in range(60) for v in range(60, 130)}
        checked += check(args.binary, path, 130, edges, 2)
        graphs += 1
    print(json.dumps({"status": "PASS", "graphs": graphs, "threshold_checks": checked}))


if __name__ == "__main__":
    main()
