"""Read-only assessment of the Euler recovery identity modulo eight.

The identity does not itself provide new spectral exclusions. Optional exact
small-graph checks require Sage; the 1214-spectrum assessment uses stdlib only.
"""

import argparse
from collections import Counter
import hashlib
import json
from math import comb
from pathlib import Path
import time


def multiply(left, right, modulus=8):
    result = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] = (result[i + j] + a * b) % modulus
    return result


def shift(coefficient, offset):
    return [sum(value * comb(j, i) * offset ** (j - i)
                for j, value in enumerate(coefficient) if j >= i) % 8
            for i in range(len(coefficient))]


def recovery(parent, order, edge_residue):
    multiplier = [-2 * edge_residue, -order, -2, -4 * order]
    return multiply(parent, multiplier)


def basic_check(parent, order):
    """Recover an edge residue and a formal adjacency polynomial modulo 8."""
    descending = parent[::-1]
    assert descending[:3] == [2, -order % 8, 0]
    edge_residue = (order * descending[3] + 2 * descending[4]
                    + 4 * order * descending[5]) % 8
    recovered = recovery(parent, order, edge_residue)
    assert all(value == 0 for value in recovered[order + 1:])
    coefficient = recovered[:order + 1][::-1]
    assert coefficient[:3] == [1, 0, -edge_residue % 8]
    assert all(coefficient[i] % 2 == 0 for i in range(1, order + 1, 2))
    return edge_residue


def small_graph_check(time_limit):
    from sage.all import matrix, ZZ

    started = time.monotonic()
    answer = []
    for order in (3, 5, 7):
        pairs = [(i, j) for i in range(order - 1)
                 for j in range(i + 1, order - 1)]
        patterns = set()
        checked_identity = 0
        count = 0
        for mask in range(1 << len(pairs)):
            if time.monotonic() - started > time_limit:
                break
            adjacency = matrix(ZZ, order, order)
            parity = [0] * (order - 1)
            for bit, (i, j) in enumerate(pairs):
                if mask >> bit & 1:
                    adjacency[i, j] = adjacency[j, i] = 1
                    parity[i] ^= 1
                    parity[j] ^= 1
            for i, value in enumerate(parity):
                adjacency[i, order - 1] = adjacency[order - 1, i] = value
            seidel = matrix(ZZ, order, order,
                            [int(i != j) - 2 * adjacency[i, j]
                             for i in range(order) for j in range(order)])
            characteristic = list(seidel.charpoly())
            numerator = [sum(int(characteristic[j]) * comb(j, i) * (-1) ** (j - i)
                             for j in range(i, order + 1)) * 2 ** i
                         for i in range(order + 1)]
            assert all(value % 2 ** (order - 1) == 0 for value in numerator)
            parent = [value // 2 ** (order - 1) % 8 for value in numerator]
            patterns.add(tuple(parent))
            if mask < 64:
                edge_count = sum(int(adjacency[i, j]) for i in range(order)
                                 for j in range(i + 1, order))
                exact_adjacency = [int(value) % 8 for value in (-adjacency).charpoly()]
                recovered = recovery(parent, order, edge_count)
                assert recovered[:order + 1] == exact_adjacency
                assert all(value == 0 for value in recovered[order + 1:])
                checked_identity += 1
            count += 1
        base_pattern = Counter(tuple(value % 4 for value in pattern) for pattern in patterns)
        answer.append({
            "order": order,
            "euler_graph_count": count,
            "enumeration_complete": count == 1 << len(pairs),
            "mod_eight_spectral_pattern_count": len(patterns),
            "mod_four_spectral_pattern_count": len(base_pattern),
            "lift_count_distribution": dict(sorted(Counter(base_pattern.values()).items())),
            "exact_recovery_identity_check_count": checked_identity,
        })
    return {"result": answer, "elapsed_seconds": time.monotonic() - started,
            "limitation": "Finite checks supplement the general proof and imply no 59-order classification"}


def main():
    directory = Path(__file__).parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=directory / "spectral_general_enum.json")
    parser.add_argument("--congruence", type=Path, default=directory / "spectral_higher_congruence.json")
    parser.add_argument("--output", type=Path, default=directory / "spectral_mod8.json")
    parser.add_argument("--small-graph-check", action="store_true")
    parser.add_argument("--time-limit", type=float, default=55)
    args = parser.parse_args()
    started = time.monotonic()
    source_raw = args.source.read_bytes()
    congruence_raw = args.congruence.read_bytes()
    source = json.loads(source_raw)
    congruence = json.loads(congruence_raw)
    source_hash = hashlib.sha256(source_raw).hexdigest()
    assert congruence["source_sha256"] == source_hash
    assert source["complete"] and source["polynomial_count"] == 1718
    assert congruence["filter_complete"] and congruence["retained_count"] == 1214
    source_id_by_edge_residue = {residue: [] for residue in range(8)}
    for source_id in congruence["retained_source_id"]:
        coefficient = source["polynomial"][source_id - 1]["coefficient"]
        shifted = shift(coefficient[::-1], -6)
        fixed_factor = [comb(41, i) * 2 ** (41 - i) % 8 for i in range(42)]
        parent = multiply(multiply([-6, 1], fixed_factor), shifted)
        edge_residue = basic_check(parent, 59)
        source_id_by_edge_residue[edge_residue].append(source_id)
    result = {
        "scope": "Complete assessment of basic Euler adjacency conditions under the proved modulo-eight recovery identity, restricted to the frozen 1214 stronger-modulo-four survivors",
        "source_sha256": source_hash,
        "stronger_congruence_sha256": hashlib.sha256(congruence_raw).hexdigest(),
        "source_count": 1718,
        "assessed_count": 1214,
        "assessment_complete": True,
        "additional_exclusion_count": 0,
        "formula": "f(x) = (4*x^3 - 2*x^2 + 5*x - 2*m)*P(x) modulo 8",
        "formal_edge_residue_count": {residue: len(ids) for residue, ids in source_id_by_edge_residue.items()},
        "source_id_by_formal_edge_residue": source_id_by_edge_residue,
        "limitation": "A recovered formal adjacency polynomial is not a graph realization; no new modulo-eight spectral obstruction has been established",
        "elapsed_seconds": time.monotonic() - started,
    }
    if args.small_graph_check:
        result["small_graph_check"] = small_graph_check(args.time_limit)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key != "source_id_by_formal_edge_residue"}, indent=2))


if __name__ == "__main__":
    main()
