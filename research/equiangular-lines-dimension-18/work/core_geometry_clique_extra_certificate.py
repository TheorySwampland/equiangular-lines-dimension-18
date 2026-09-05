"""Color representative bad-edge neighborhoods for shell 0 and/or shell 2.

Run with positional shell indices to generate; use --verify to check the saved
color classes without rerunning the coloring heuristic. Automorphism coverage
is certified by core_geometry_symmetry_verify.py, independently of this file.
"""

import argparse
import hashlib
import json
import random

from core_geometry_clique_certificate import ROOT, dsatur, read_graph, verify


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("shell", type=int, choices=[0, 2], nargs="*")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    output = ROOT / "core_geometry_clique_extra_certificate.json"
    result = json.loads(output.read_text()) if output.exists() else {"shell": []}
    if not args.verify:
        for shell in args.shell:
            graph_path = ROOT / "core_geometry_graph" / f"shell_{shell}.dimacs"
            symmetry_path = ROOT / f"core_geometry_symmetry_shell_{shell}.json"
            symmetry = json.loads(symmetry_path.read_text())
            adjacency = read_graph(graph_path)
            rng = random.Random(20260906 + shell)
            record = {"shell": shell, "graph_sha256": hashlib.sha256(graph_path.read_bytes()).hexdigest(),
                      "symmetry_sha256": hashlib.sha256(symmetry_path.read_bytes()).hexdigest(),
                      "certificate": []}
            for orbit in symmetry["bad_edge_orbit"]:
                anchors = orbit["representative"]
                subset = adjacency[anchors[0] - 1] & adjacency[anchors[1] - 1]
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
                record["certificate"].append(certificate)
                print(json.dumps({"shell": shell, **{k: v for k, v in certificate.items() if k != "classes"}}), flush=True)
            result["shell"] = [x for x in result["shell"] if x["shell"] != shell] + [record]
        result["shell"].sort(key=lambda x: x["shell"])
        output.write_text(json.dumps(result, indent=2) + "\n")
    counts = {}
    for record in result["shell"]:
        shell = record["shell"]
        graph_path = ROOT / "core_geometry_graph" / f"shell_{shell}.dimacs"
        symmetry_path = ROOT / f"core_geometry_symmetry_shell_{shell}.json"
        assert record["graph_sha256"] == hashlib.sha256(graph_path.read_bytes()).hexdigest()
        assert record["symmetry_sha256"] == hashlib.sha256(symmetry_path.read_bytes()).hexdigest()
        adjacency = read_graph(graph_path)
        symmetry = json.loads(symmetry_path.read_text())
        assert [c["anchor"] for c in record["certificate"]] == [o["representative"] for o in symmetry["bad_edge_orbit"]]
        for certificate in record["certificate"]:
            verify(adjacency, certificate["anchor"], certificate["classes"])
            assert certificate["color_count"] == len(certificate["classes"])
            assert certificate["anchored_clique_upper_bound"] == certificate["color_count"] + 2
            assert certificate["color_count"] <= 19
        counts[shell] = len(record["certificate"])
    print(json.dumps({"status": "PASS", "edge_neighborhood_count_by_shell": counts}))


if __name__ == "__main__":
    main()
