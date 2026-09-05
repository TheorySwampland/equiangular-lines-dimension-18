"""Audit the saved local-edge filtering without rerunning any LP or deck search.

Run with the installed Sage Python through uv:
    UV_CACHE_DIR=/tmp/equiangular-uv-cache DOT_SAGE=/tmp/equiangular-sage \
    uv run --no-project /usr/local/bin/sage -python \
        research/equiangular-lines-dimension-18/work/spectral_local_deletion_audit.py \
        --seconds 10

For every saved child, this reconstructs the full degree-58 polynomial R*h,
uses Newton identities to compute its first three spectral moments, changes
variables back from t=(x-11)/2, and recomputes the local edge count.  It does
not import the local filter or its reduced-polynomial formula.  The augmented
columns, slack column, certificates, and primal witnesses are rebuilt and
checked directly.  Earlier deletion-deck completeness is outside this audit.
"""

import argparse
from collections import Counter
import hashlib
import json
from math import comb
from pathlib import Path
import time

from sage.all import QQ, PolynomialRing


EXPECTED_SOURCE_SHA256 = "296bdcbe9678699d2599064d289c87aee9eb9909a013649af825ff5c3f72fff8"


def descending(polynomial):
    return [polynomial[index] for index in range(polynomial.degree(), -1, -1)]


def newton_moment(polynomial):
    assert polynomial.is_monic()
    degree = polynomial.degree()
    first, second, third = (polynomial[degree - offset] for offset in (1, 2, 3))
    return -first, first * first - 2 * second, -first ** 3 + 3 * first * second - 3 * third


def original_trace_cube(moment, order):
    first, second, third = moment
    return 8 * third + 132 * second + 726 * first + 1331 * order


def rational_text(value):
    return int(value) if value.denominator() == 1 else str(value)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=10)
    args = parser.parse_args()
    started = time.monotonic()

    def budget_check():
        if time.monotonic() - started > args.seconds:
            raise TimeoutError("Static local-edge audit budget exhausted")

    directory = Path(__file__).parent
    source_raw = (directory / "spectral_general_deletion_result.json").read_bytes()
    source_hash = hashlib.sha256(source_raw).hexdigest()
    assert source_hash == EXPECTED_SOURCE_SHA256
    source = json.loads(source_raw)
    local_raw = (directory / "spectral_local_deletion.json").read_bytes()
    local = json.loads(local_raw)
    assert local["source_sha256"] == source_hash
    assert local["source_snapshot_commit"] == source["source_commit"] == "a33a4a8"
    assert local["source_snapshot_sha256"] == source["source_sha256"]
    assert local["completed_count"] == len(local["candidate"]) == 235
    assert source["completed_count"] == len(source["candidate"]) == 235
    assert local["input_complete_deck_count"] == 235
    assert local["all_input_decks_processed"] is True
    assert local["interrupted_id"] is None and local["unprocessed_input_id"] == []
    assert local["global_spectrum_coverage"] is False
    assert local["prior_unprocessed_snapshot_id"] == source["unprocessed_id"]
    assert len(local["prior_unprocessed_snapshot_id"]) == 1404
    assert [row["source_id"] for row in local["candidate"]] == [
        row["source_id"] for row in source["candidate"]]
    assert len({row["source_id"] for row in local["candidate"]}) == 235

    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    status_count = Counter()
    edge_histogram = Counter()
    removal_count = Counter()
    excluded = []
    feasible = []
    low_multiplicity = []
    report = []
    for original, checked in zip(source["candidate"], local["candidate"]):
        budget_check()
        identifier = original["source_id"]
        residual = ring(list(reversed(original["F_coefficient"])))
        parent = (t + 8) ** 41 * t * residual / 2
        assert parent.degree() == 59 and parent.is_monic()
        forced = parent.gcd(parent.derivative())
        assert all(value.denominator() == 1 for value in forced)
        target_polynomial, remainder = parent.derivative().quo_rem(forced)
        assert remainder == 0
        target = descending(target_polynomial)
        assert target == list(map(QQ, original["target"]))
        parent_moment = newton_moment(parent)
        assert parent_moment[:2] == (-QQ(649) / 2, QQ(10561) / 4)
        trace_cube = original_trace_cube(parent_moment, 59)
        assert trace_cube == checked["parent_trace_cube"]
        total_edge = (6 * comb(59, 3) - trace_cube) / 4
        assert total_edge.denominator() == 1
        assert total_edge == checked["sum_edge_count"]
        parity = int(total_edge) % 2
        assert parity == checked["required_parity"]
        edges = []
        deck = original["deck"]
        for index, coefficient in enumerate(deck):
            if index % 256 == 0:
                budget_check()
            child = forced * ring(list(reversed(coefficient)))
            assert child.degree() == 58 and child.is_monic()
            child_moment = newton_moment(child)
            assert child_moment[:2] == (-319, 2581)
            child_trace_cube = original_trace_cube(child_moment, 58)
            edge = (6 * comb(58, 2) - trace_cube + child_trace_cube) / 12
            edges.append(edge)
        assert edges == list(map(QQ, checked["edge_count"]))
        assert len(edges) == original["deck_size"] == checked["source_deck_size"]
        removed = {
            "nonintegral": [index for index, edge in enumerate(edges)
                            if edge.denominator() != 1],
            "outside_edge_interval": [index for index, edge in enumerate(edges)
                                      if not 692 <= edge <= 730],
            "wrong_common_parity": [index for index, edge in enumerate(edges)
                                    if edge.denominator() == 1 and int(edge) % 2 != parity],
        }
        assert removed == checked["removed_index"]
        forbidden = set().union(*(set(indices) for indices in removed.values()))
        kept = [index for index in range(len(deck)) if index not in forbidden]
        assert kept == checked["retained_source_index"]
        assert len(kept) == checked["retained_deck_size"]
        assert sum(edges[index] >= 725 for index in kept) == checked["high_edge_child_count"]
        augmented = [deck[index] + [int(edges[index] >= 725)] for index in kept]
        augmented.append([0] * len(target) + [-1])
        augmented_target = target + [QQ(1)]
        configuration = checked["configuration"]
        status = configuration["status"]
        assert checked["source_configuration_status"] == original["configuration"]["status"]
        assert checked["eleven_multiplicity"] == original["eleven_multiplicity"]
        row = {"source_id": identifier, "child_count": len(edges),
               "edge_minimum": rational_text(min(edges)),
               "edge_maximum": rational_text(max(edges)),
               "sum_edge_count": int(total_edge), "required_parity": parity,
               "status": status}
        if status == "infeasible":
            certificate = configuration["certificate"]
            assert len(certificate) == len(augmented_target)
            assert all(type(value) is int for value in certificate)
            values = [sum(a * b for a, b in zip(child, certificate)) for child in augmented]
            assert all(value >= 0 for value in values)
            assert certificate[-1] <= 0  # The slack column has last coordinate -1.
            margin = sum(a * b for a, b in zip(augmented_target, certificate))
            assert margin == QQ(configuration["margin"]) < 0
            assert checked["witness_high_edge_mass"] is None
            row["target_margin"] = rational_text(margin)
            excluded.append(identifier)
        else:
            assert status == "rationally feasible"
            witness = [(index, QQ(value)) for index, value in configuration["witness"]]
            assert len({index for index, _ in witness}) == len(witness)
            assert all(0 <= index < len(augmented) and value >= 0 for index, value in witness)
            assert all(sum(value * augmented[index][column] for index, value in witness) == expected
                       for column, expected in enumerate(augmented_target))
            weights = dict(witness)
            high_mass = sum(weights.get(index, 0) * augmented[index][-1]
                            for index in range(len(kept)))
            slack = weights.get(len(kept), QQ(0))
            assert high_mass >= 1 and high_mass - slack == 1
            assert high_mass == QQ(checked["witness_high_edge_mass"])
            assert sum(weights.get(index, 0) for index in range(len(kept))) == 59
            assert sum(weights.get(index, 0) * edges[original_index]
                       for index, original_index in enumerate(kept)) == total_edge
            row["high_edge_mass"] = rational_text(high_mass)
            row["slack"] = rational_text(slack)
            feasible.append(identifier)
        if checked["eleven_multiplicity"] < 5:
            low_multiplicity.append(identifier)
        for reason, indices in removed.items():
            removal_count[reason] += len(indices)
        edge_histogram.update(rational_text(edge) for edge in edges)
        status_count[status] += 1
        report.append(row)

    budget_check()
    source_excluded = set(source["excluded_id"])
    assert sorted(excluded) == local["local_excluded_id"]
    assert sorted(set(excluded) - source_excluded) == local["new_local_excluded_id"] == []
    assert sorted(set(excluded) & source_excluded) == local["overlap_with_source_excluded_id"]
    assert sorted(low_multiplicity) == local["eleven_multiplicity_below_five_id"]
    assert sorted(set(excluded) | set(low_multiplicity)) == local["combined_excluded_id"]
    assert sorted((set(excluded) | set(low_multiplicity)) - source_excluded) == local[
        "new_combined_excluded_id"] == []
    assert [identifier for identifier in feasible if identifier not in low_multiplicity] == local[
        "rationally_feasible_id"]
    assert dict(removal_count) == local["child_removal_count"]
    assert {str(edge): count for edge, count in sorted(edge_histogram.items())} == local[
        "edge_count_histogram"]
    child_count = sum(edge_histogram.values())
    assert child_count == local["child_count"] == 50725
    assert status_count == {"infeasible": 74, "rationally feasible": 161}
    result = {
        "complete": True,
        "source_sha256": source_hash,
        "local_result_sha256": hashlib.sha256(local_raw).hexdigest(),
        "scope": "All 235 saved local checks and 50725 saved children; full parent/child Newton reconstruction and direct augmented certificate/witness verification",
        "global_spectrum_coverage": False,
        "decks_reenumerated": False,
        "linear_programs_rerun": False,
        "audited_count": len(report),
        "child_count": child_count,
        "prior_unprocessed_snapshot_count": 1404,
        "configuration_status": dict(status_count),
        "new_excluded_count": 0,
        "child_removal_count": dict(removal_count),
        "edge_count_range": [min(edge_histogram), max(edge_histogram)],
        "elapsed_seconds": time.monotonic() - started,
        "candidate": report,
    }
    (directory / "spectral_local_deletion_audit.json").write_text(
        json.dumps(result, indent=2) + "\n")
    print(f"PASS: full Newton reconstruction for {child_count} saved children.")
    print("PASS: retained indices, parity, high-edge/slack columns, 74 dual certificates, and 161 primal witnesses.")
    print(f"Complete=True; prior unprocessed=1404; new exclusions=0; elapsed={result['elapsed_seconds']:.3f}s")


if __name__ == "__main__":
    main()
