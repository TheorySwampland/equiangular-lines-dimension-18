#!/usr/bin/env python3
"""Cheap exact profile of joint primitive-support and mod-four conditions.

Only already audited square-class branches are consumed.  Every 2-adic
minimum is covered; count congruences are necessary relaxations, not sign or
Seidel realizations.  No prior result or checkpoint is modified.
"""

from time import process_time

START = process_time()

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from math import isqrt, lcm
from pathlib import Path
import signal


WORK = Path(__file__).parent


class Expired(Exception):
    pass


def expire(*_):
    raise Expired


def v2(n):
    assert n > 0
    return (n & -n).bit_length() - 1


def dot_mod2(a, b):
    return (a & b).bit_count() & 1


def span(items):
    result = {0}
    for value in items:
        result |= {old ^ value for old in tuple(result)}
    return result


def modular_inconsistency(matrix, target, modulus=8):
    """Return y with y*A=0 and y*b!=0 modulo modulus, or None.

    Unit pivots eliminate variables.  When only even coefficients remain,
    odd right sides give immediate contradictions; otherwise divide by two
    and recurse.  The returned row combination lifts through that recursion.
    """
    rows = len(matrix)
    if not rows:
        return None
    columns = len(matrix[0])
    a = [[x % modulus for x in row] for row in matrix]
    b = [x % modulus for x in target]
    transform = [[int(i == j) for j in range(rows)] for i in range(rows)]
    rank = 0
    remaining_columns = list(range(columns))
    while rank < rows:
        pivot = next(((i, j) for i in range(rank, rows)
                      for j in remaining_columns if a[i][j] % 2), None)
        if pivot is None:
            break
        i, j = pivot
        a[rank], a[i] = a[i], a[rank]
        b[rank], b[i] = b[i], b[rank]
        transform[rank], transform[i] = transform[i], transform[rank]
        inverse = pow(a[rank][j], -1, modulus)
        a[rank] = [(inverse * x) % modulus for x in a[rank]]
        b[rank] = inverse * b[rank] % modulus
        transform[rank] = [(inverse * x) % modulus for x in transform[rank]]
        for i in range(rank + 1, rows):
            factor = a[i][j]
            if factor:
                a[i] = [(x - factor * y) % modulus for x, y in zip(a[i], a[rank])]
                b[i] = (b[i] - factor * b[rank]) % modulus
                transform[i] = [(x - factor * y) % modulus
                                for x, y in zip(transform[i], transform[rank])]
        remaining_columns.remove(j)
        rank += 1
    if rank == rows:
        return None
    for i in range(rank, rows):
        if b[i] % 2:
            result = [(modulus // 2 * x) % modulus for x in transform[i]]
            break
    else:
        if modulus == 2:
            return None
        smaller = [[a[i][j] // 2 for j in remaining_columns] for i in range(rank, rows)]
        coefficient = modular_inconsistency(smaller, [b[i] // 2 for i in range(rank, rows)], modulus // 2)
        if coefficient is None:
            return None
        result = [sum(coefficient[i - rank] * transform[i][j] for i in range(rank, rows)) % modulus
                  for j in range(rows)]
    assert all(sum(result[i] * matrix[i][j] for i in range(rows)) % modulus == 0
               for j in range(columns))
    assert sum(result[i] * target[i] for i in range(rows)) % modulus != 0
    return result


def modular_solution(matrix, target, modulus=8):
    """Return a directly checkable count-residue witness for a feasible system."""
    rows = len(matrix)
    columns = len(matrix[0]) if rows else 0
    a = [[x % modulus for x in row] for row in matrix]
    b = [x % modulus for x in target]
    pivots = []
    remaining = list(range(columns))
    while len(pivots) < rows:
        rank = len(pivots)
        pivot = next(((i, j) for i in range(rank, rows) for j in remaining if a[i][j] % 2), None)
        if pivot is None:
            break
        i, j = pivot
        a[rank], a[i] = a[i], a[rank]
        b[rank], b[i] = b[i], b[rank]
        inverse = pow(a[rank][j], -1, modulus)
        a[rank] = [(inverse * value) % modulus for value in a[rank]]
        b[rank] = inverse * b[rank] % modulus
        for i in range(rank + 1, rows):
            factor = a[i][j]
            a[i] = [(x - factor * y) % modulus for x, y in zip(a[i], a[rank])]
            b[i] = (b[i] - factor * b[rank]) % modulus
        pivots.append(j)
        remaining.remove(j)
    solution = [0] * columns
    rank = len(pivots)
    assert all(b[i] % 2 == 0 for i in range(rank, rows))
    if rank < rows and modulus > 2:
        smaller = modular_solution([[a[i][j] // 2 for j in remaining] for i in range(rank, rows)],
                                   [b[i] // 2 for i in range(rank, rows)], modulus // 2)
        for j, value in zip(remaining, smaller):
            solution[j] = value
    for i in range(rank - 1, -1, -1):
        j = pivots[i]
        solution[j] = (b[i] - sum(a[i][k] * solution[k] for k in range(columns) if k != j)) % modulus
    assert all(sum(row[j] * solution[j] for j in range(columns)) % modulus == value % modulus
               for row, value in zip(matrix, target))
    return solution


def load_frozen():
    hashes = {}

    def read(name):
        raw = (WORK / name).read_bytes()
        hashes[name] = sha256(raw).hexdigest()
        return json.loads(raw)

    candidate = []
    for label in ("general", "odd", "extension", "tail", "last"):
        name = f"spectral_rank_one_{label}.json"
        source = read(name)
        audit = read(f"spectral_rank_one_{label}_audit.json")
        assert audit["audit_complete"]
        assert audit["artifact_sha256"][name] == hashes[name]
        if label == "tail":
            rows = []
            for meta in source["candidate"]:
                saved = read(meta["record_file"])
                assert saved["complete"] and meta["complete"]
                assert hashes[meta["record_file"]] == meta["record_sha256"]
                assert audit["checkpoint_sha256"][meta["record_file"]] == hashes[meta["record_file"]]
                rows.append(saved["candidate"])
        else:
            rows = source["candidate"]
        for row in rows:
            row["consumed_rank_one_source"] = name
        candidate.extend(rows)
    parity_name = "spectral_rank_one_odd_parity.json"
    parity = read(parity_name)
    parity_audit = read("spectral_rank_one_odd_parity_audit.json")
    assert parity_audit["audit_complete"] and parity_audit["producer_sha256"] == hashes[parity_name]
    blocked = {(row["source_id"], row["joint_class_index"]) for row in parity["branch"] if row["excluded"]}
    for row in candidate:
        allowed = row.get("retained_joint_class_index_after_primitive_parity",
                          row["rationally_feasible_joint_class_index"])
        row["baseline_joint_class_index"] = [j for j in allowed if (row["source_id"], j) not in blocked]
    assert len(candidate) == len({row["source_id"] for row in candidate}) == 289
    assert sum(not row["baseline_joint_class_index"] for row in candidate) == 49
    final_manifest = read("spectral_rank_one_last_manifest.json")
    final_audit = read("spectral_rank_one_last_source_audit.json")
    assert final_audit["complete"] and final_audit["manifest_sha256"] == hashes["spectral_rank_one_last_manifest.json"]
    ordinary = set(final_manifest["rationally_feasible_source_id"])
    assert len(ordinary) == 642 and {row["source_id"] for row in candidate} <= ordinary
    return sorted(candidate, key=lambda row: row["source_id"]), hashes, read


def allowed_dual_graphs(patterns, count):
    # Vertex zero is the virtual all-ones column.  Other vertices are odd-root
    # columns.  A graph is in the left kernel exactly when every induced
    # subgraph on {0} union the coordinate's odd support has even degrees.
    edges = tuple(combinations(range(count + 1), 2))
    retained = []
    for graph in range(1, 1 << len(edges)):
        valid = True
        for pattern in patterns:
            active = 1 | (pattern << 1)
            for vertex in range(1, count + 1):
                if not (active >> vertex & 1):
                    continue
                degree = sum((graph >> index & 1) and (active >> a & 1) and (active >> b & 1)
                             for index, (a, b) in enumerate(edges) if vertex in (a, b))
                if degree % 2:
                    valid = False
                    break
            if not valid:
                break
        if valid:
            retained.append(graph)
    return edges, retained


def assess_layer(candidate, branch, layer, amplitudes, deck, target):
    roots = candidate["root"]
    odd_index = [j for j, root in enumerate(roots) if root["eigenvalue"] % 2]
    odd_count = len(odd_index)
    delta = branch["squarefree_class_by_simple_eigenvalue"]
    norm = [root["positive_rank_one_trace"] // (delta[j] * 4 ** layer[j]) for j, root in enumerate(roots)]
    kept = [index for index in branch["allowed_deletion_index"]
            if all(amplitudes[j][index] % (1 << layer[j]) == 0 for j in range(len(roots)))]
    row_amplitude = {index: tuple(amplitudes[j][index] >> layer[j] for j in odd_index) for index in kept}
    masks = {index: sum((a % 2) << j for j, a in enumerate(row_amplitude[index])) for index in kept}
    result = {"layer": layer, "scaled_norm": norm, "initial_allowed_count": len(kept)}
    if any(not any(masks[index] >> j & 1 for index in kept) for j in range(odd_count)):
        result["status"] = "missing_primitive_odd_support"
        return result
    group = sum((roots[index]["eigenvalue"] % 4 == 1) << j for j, index in enumerate(odd_index))
    removed = []
    while True:
        patterns = set(masks[index] for index in kept)
        relations = [relation for relation in range(1, 1 << odd_count)
                     if all(dot_mod2(relation, pattern) == 0 for pattern in patterns)]
        discard = {index for relation in relations for index in kept if dot_mod2(relation & group, masks[index])}
        if not discard:
            break
        removed.extend(sorted(discard))
        kept = [index for index in kept if index not in discard]
    result["removed_by_eigenvalue_relation"] = removed
    result["allowed_deletion_index"] = kept
    if any(not any(masks[index] >> j & 1 for index in kept) for j in range(odd_count)):
        result["status"] = "eigenvalue_relation_forces_empty_support"
        return result
    bad_norm_relation = [relation for relation in relations
                         if sum(norm[odd_index[j]] for j in range(odd_count) if relation >> j & 1) % 8]
    if bad_norm_relation:
        result["status"] = "support_relation_norm_mod_8"
        result["bad_relation"] = bad_norm_relation
        return result
    rows, rhs, label = [], [], []
    for coefficient in range(len(target)):
        values = [Fraction(deck[index][coefficient]) for index in kept]
        wanted = Fraction(target[coefficient])
        denominator = lcm(wanted.denominator, *(value.denominator for value in values))
        rows.append([int(value * denominator) for value in values])
        rhs.append(int(wanted * denominator))
        label.append({"kind": "deletion_coefficient", "position": coefficient, "denominator": denominator})
    for j, root in enumerate(roots):
        rows.append([(amplitudes[j][index] >> layer[j]) ** 2 for index in kept])
        rhs.append(norm[j])
        label.append({"kind": "scaled_norm", "eigenvalue": root["eigenvalue"]})
    base = modular_inconsistency(rows, rhs)
    if base is not None:
        result["status"] = "integer_count_mod_8"
        result["row_label"] = label
        result["modular_row_certificate"] = base
        result["target_residue"] = sum(a * b for a, b in zip(base, rhs)) % 8
        return result
    for j, k in combinations(range(odd_count), 2):
        rows.append([4 * row_amplitude[index][j] * row_amplitude[index][k] for index in kept])
        rhs.append(0)
        label.append({"kind": "pair_orthogonality_mod_2", "odd_root_pair": [j, k]})
    edges, graphs = allowed_dual_graphs(set(masks[index] for index in kept), odd_count)
    for graph in graphs:
        values = []
        for index in kept:
            extended = (1,) + row_amplitude[index]
            values.append(2 * sum(extended[a] * extended[b] for j, (a, b) in enumerate(edges) if graph >> j & 1))
        rows.append(values)
        rhs.append(0)
        label.append({"kind": "joint_sign_mod_4", "graph_edges": [edge for j, edge in enumerate(edges) if graph >> j & 1]})
    joint = modular_inconsistency(rows, rhs)
    result["universal_dual_graph_count"] = len(graphs)
    result["allowed_odd_pattern"] = sorted(set(masks[index] for index in kept))
    if joint is None:
        result["status"] = "modularly_retained"
        witness = modular_solution(rows, rhs)
        result["modular_count_witness"] = [[kept[j], value] for j, value in enumerate(witness) if value]
    else:
        result["status"] = "joint_orthogonality_mod_8_system"
        result["row_label"] = label
        result["modular_row_certificate"] = joint
        result["target_residue"] = sum(a * b for a, b in zip(joint, rhs)) % 8
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu-seconds", type=float, default=9)
    args = parser.parse_args()
    assert 0 < args.cpu_seconds <= 30
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, args.cpu_seconds)
    candidates = []
    hashes = {}
    completed = []
    pending_id = None
    try:
        candidates, hashes, read = load_frozen()
        selected = [row for row in candidates if row["baseline_joint_class_index"]
                    and sum(root["eigenvalue"] % 2 for root in row["root"]) >= 2]
        for candidate in selected:
            pending_id = candidate["source_id"]
            ordinary = read(candidate["record_file"])
            assert hashes[candidate["record_file"]] == candidate["record_sha256"]
            deck, target = ordinary["deck"], ordinary["target"]
            branches = []
            for index in candidate["baseline_joint_class_index"]:
                branch = candidate["joint_class"][index]
                amplitude = []
                possible = []
                for root, delta in zip(candidate["root"], branch["squarefree_class_by_simple_eigenvalue"]):
                    values = {i: isqrt(root["diagonal"][i] // delta) for i in branch["allowed_deletion_index"]}
                    assert all(delta * values[i] ** 2 == root["diagonal"][i] for i in values)
                    amplitude.append(values)
                    if root["eigenvalue"] % 2:
                        maximum = (v2(root["positive_rank_one_trace"] // delta) - 1) // 2
                        possible.append(sorted({v2(a) for a in values.values() if a and v2(a) <= maximum}))
                    else:
                        assert all(a % 2 for a in values.values())
                        possible.append([0])
                layers = [assess_layer(candidate, branch, layer, amplitude, deck, target)
                          for layer in product(*possible)]
                retained = [j for j, layer in enumerate(layers) if layer["status"] == "modularly_retained"]
                branches.append({"joint_class_index": index,
                                 "squarefree_class": branch["squarefree_class_by_simple_eigenvalue"],
                                 "possible_layer": possible, "layer": layers,
                                 "retained_layer_index": retained, "excluded": not retained})
            completed.append({"source_id": candidate["source_id"], "eigenvalue": candidate["simple_integer_eigenvalue"],
                              "branch": branches, "excluded": all(branch["excluded"] for branch in branches)})
            print(json.dumps({"source": candidate["source_id"], "branch": len(branches),
                              "layer": sum(len(branch["layer"]) for branch in branches),
                              "excluded": completed[-1]["excluded"], "cpu": process_time() - START}), flush=True)
            pending_id = None
    except Expired:
        pass
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    selected = [row for row in candidates if row["baseline_joint_class_index"]
                and sum(root["eigenvalue"] % 2 for root in row["root"]) >= 2]
    counts = Counter(layer["status"] for candidate in completed for branch in candidate["branch"] for layer in branch["layer"])
    result = {"status": "complete" if len(completed) == len(selected) else "partial",
              "scope": "All currently retained audited branches with at least two simple odd integer roots",
              "baseline_ordinary_rational_count": 642, "baseline_simple_integer_count": 289,
              "baseline_rank_one_excluded_count": 49,
              "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "input_sha256": hashes,
              "selected_source_id": [row["source_id"] for row in selected],
              "completed_source_id": [row["source_id"] for row in completed],
              "interrupted_source_id": pending_id,
              "new_excluded_source_id": [row["source_id"] for row in completed if row["excluded"]],
              "layer_status_count": dict(sorted(counts.items())), "candidate": completed,
              "cpu_seconds": process_time() - START, "cpu_budget_seconds": args.cpu_seconds,
              "limitation": "Every retained modular branch remains only necessary; integer counts, signs and Seidel realization are not established."}
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "selected_source_id", "completed_source_id", "new_excluded_source_id", "layer_status_count", "cpu_seconds")}), flush=True)


if __name__ == "__main__":
    main()
