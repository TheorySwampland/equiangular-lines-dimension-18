#!/usr/bin/env python3
"""Normalize each orthogonality equation by its common power of two.

This fixed continuation consumes the first profile's 261 modularly retained
layers.  It still checks a necessary count-residue relaxation, not sign or
Seidel realization.  Earlier artifacts remain byte-for-byte unchanged.
"""

from time import process_time

START = process_time()

from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from math import isqrt, lcm
from pathlib import Path
import signal

import spectral_rank_one_orthogonality_profile as base


def constraint_rows(candidate, group, layer, ordinary):
    kept = layer["allowed_deletion_index"]
    delta = group["squarefree_class_by_simple_eigenvalue"]
    root = candidate["root"]
    powers = layer["layer"]
    amplitude = [[isqrt(item["diagonal"][index] // delta[j]) >> powers[j]
                  for index in kept] for j, item in enumerate(root)]
    odd = [j for j, item in enumerate(root) if item["eigenvalue"] % 2]
    vertex_amplitude = [[1] * len(kept)] + [amplitude[j] for j in odd]
    edges = tuple(combinations(range(len(odd) + 1), 2))
    product_column, product_power = [], []
    for a, b in edges:
        raw = [x * y for x, y in zip(vertex_amplitude[a], vertex_amplitude[b])]
        positive = [value for value in raw if value]
        power = min(map(base.v2, positive)) if positive else None
        if a == 0:
            assert power == 0
        product_power.append(power)
        product_column.append([value >> power for value in raw] if power is not None else raw)
    coefficient_pattern = {sum((product_column[j][i] % 2) << j for j in range(len(edges)))
                           for i in range(len(kept))}
    stars = {mask & sum(1 << index for index, edge in enumerate(edges) if vertex in edge)
             for mask in coefficient_pattern for vertex in range(1, len(odd) + 1)}
    graphs = [graph for graph in range(1, 1 << len(edges))
              if all(base.dot_mod2(graph, star) == 0 for star in stars)]
    rows, rhs, labels = [], [], []
    deck, target = ordinary["deck"], ordinary["target"]
    for position, wanted in enumerate(target):
        values = [Fraction(deck[index][position]) for index in kept]
        wanted = Fraction(wanted)
        denominator = lcm(wanted.denominator, *(value.denominator for value in values))
        rows.append([int(value * denominator) for value in values])
        rhs.append(int(wanted * denominator))
        labels.append({"kind": "deletion_coefficient", "position": position, "denominator": denominator})
    for j, item in enumerate(root):
        rows.append([value * value for value in amplitude[j]])
        rhs.append(layer["scaled_norm"][j])
        labels.append({"kind": "scaled_norm", "eigenvalue": item["eigenvalue"]})
    for index, (a, b) in enumerate(edges):
        rows.append([4 * value for value in product_column[index]])
        rhs.append(0)
        labels.append({"kind": "normalized_pair_parity", "edge": [a, b], "divided_power_of_two": product_power[index]})
    for graph in graphs:
        rows.append([2 * sum(product_column[j][i] for j in range(len(edges)) if graph >> j & 1)
                     for i in range(len(kept))])
        rhs.append(0)
        labels.append({"kind": "normalized_joint_sign_mod_4",
                       "edge": [edge for j, edge in enumerate(edges) if graph >> j & 1]})
    return rows, rhs, labels, edges, product_power, graphs


def main():
    work = Path(__file__).parent
    source_path = work / "spectral_rank_one_orthogonality_profile.json"
    source_raw = source_path.read_bytes()
    source = json.loads(source_raw)
    assert source["status"] == "complete" and source["new_excluded_source_id"] == []
    assert source["source_sha256"] == sha256(Path(base.__file__).read_bytes()).hexdigest()
    all_candidates, hashes, read = base.load_frozen()
    candidates = {row["source_id"]: row for row in all_candidates}
    output = []
    pending = None
    signal.signal(signal.SIGPROF, base.expire)
    signal.setitimer(signal.ITIMER_PROF, 8.5)
    try:
        for previous in source["candidate"]:
            pending = previous["source_id"]
            candidate = candidates[pending]
            ordinary = read(candidate["record_file"])
            assert hashes[candidate["record_file"]] == candidate["record_sha256"]
            branches = []
            for branch in previous["branch"]:
                group = candidate["joint_class"][branch["joint_class_index"]]
                layers = []
                for index in branch["retained_layer_index"]:
                    old_layer = branch["layer"][index]
                    rows, rhs, labels, edges, powers, graphs = constraint_rows(candidate, group, old_layer, ordinary)
                    kept = old_layer["allowed_deletion_index"]
                    count = dict(old_layer["modular_count_witness"])
                    old_witness_passes = all(sum(row[j] * count.get(kept[j], 0) for j in range(len(kept))) % 8 == target % 8
                                             for row, target in zip(rows, rhs))
                    separator = None if old_witness_passes else base.modular_inconsistency(rows, rhs)
                    result = {"profile_layer_index": index, "layer": old_layer["layer"],
                              "allowed_deletion_index": kept, "edge": edges,
                              "divided_power_of_two": powers, "dual_graph_count": len(graphs),
                              "previous_witness_passes": old_witness_passes}
                    if separator is None:
                        # Failure of an old witness never rejects a branch: a
                        # complete modular solve supplies a new witness.
                        solution = [count.get(i, 0) for i in kept] if old_witness_passes else base.modular_solution(rows, rhs)
                        result["status"] = "modularly_retained"
                        result["modular_count_witness"] = [[kept[j], value] for j, value in enumerate(solution) if value]
                    else:
                        result["status"] = "normalized_orthogonality_mod_8_system"
                        result["row_label"] = labels
                        result["modular_row_certificate"] = separator
                        result["target_residue"] = sum(a * b for a, b in zip(separator, rhs)) % 8
                    layers.append(result)
                branches.append({"joint_class_index": branch["joint_class_index"], "layer": layers,
                                 "excluded": all(layer["status"] != "modularly_retained" for layer in layers)})
            output.append({"source_id": pending, "branch": branches,
                           "excluded": all(branch["excluded"] for branch in branches)})
            pending = None
    except base.Expired:
        pass
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    counts = Counter(layer["status"] for row in output for branch in row["branch"] for layer in branch["layer"])
    result = {
        "status": "complete" if len(output) == len(source["candidate"]) else "partial",
        "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "profile_sha256": sha256(source_raw).hexdigest(),
        "profile_program_sha256": source["source_sha256"],
        "input_sha256": hashes,
        "selected_source_id": source["selected_source_id"],
        "completed_source_id": [row["source_id"] for row in output],
        "interrupted_source_id": pending,
        "layer_status_count": dict(counts),
        "new_excluded_source_id": [row["source_id"] for row in output if row["excluded"]],
        "candidate": output,
        "cpu_seconds": process_time() - START,
        "limitation": "Count residues are necessary only; actual type support can impose additional sign equations, and no integer Seidel realization is asserted.",
    }
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "new_excluded_source_id", "layer_status_count", "cpu_seconds")}), flush=True)


if __name__ == "__main__":
    main()
