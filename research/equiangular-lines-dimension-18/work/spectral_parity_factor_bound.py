"""Exact certificate for the parity refinement of the spectral factor bound.

Read a frozen general-enumeration checkpoint, retain its small case/frontier
extract, and certify every block comparison using rational bounds for log(2).
The script does not import, resume, or modify the main enumerator.

Generate a result with:
    uv run python work/spectral_parity_factor_bound.py <snapshot-json> --output <result-json>

Replay the exact bound checks from the retained extract with:
    uv run python work/spectral_parity_factor_bound.py --verify <result-json>

The compact extract permits replay of the arithmetic and frontier statements.
It does not independently reconstruct the enumeration which produced that
frontier. The source SHA-256 identifies the full checkpoint used originally.
"""

import argparse
from collections import Counter
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path


def logarithm_bounds(terms=12):
    lower = 2 * sum(
        (Q(1, (2 * k + 1) * 3 ** (2 * k + 1)) for k in range(terms)), Q()
    )
    upper = lower + Q(9, 4 * (2 * terms + 1) * 3 ** (2 * terms + 1))
    return lower, upper


def multiply(left, right):
    result = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return result


def remaining_zero_three_polynomial():
    coefficient = [2, 1, -4]
    for _ in range(8):
        coefficient = multiply(coefficient, [1, -1])
    for _ in range(4):
        coefficient = multiply(coefficient, [1, 1])
    return coefficient + [0, 0, 0]


def extract_source(path):
    raw = path.read_bytes()
    snapshot = json.loads(raw)
    assert snapshot["complete"] is False
    return {
        "path_at_generation": str(path),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "elapsed_seconds": snapshot["elapsed_seconds"],
        "polynomial_count": snapshot["polynomial_count"],
        "complete": snapshot["complete"],
        "scope": snapshot["scope"],
        "case": snapshot["case"],
        "frontier": snapshot["frontier"],
        "zero_three_polynomial": [
            {"source_index_0_based": index, **entry}
            for index, entry in enumerate(snapshot["polynomial"])
            if entry["zero_multiplicity"] == 3
        ],
    }


def audit(source):
    lower, upper = logarithm_bounds()
    coarse_lower = Q(56, 81)
    assert lower > coarse_lower
    pending = {case_index for case_index, _ in source["frontier"]}
    excluded = []
    retained = []
    detail = []
    for index, case in enumerate(source["case"]):
        degree = case["degree"]
        zero = case["zero"]
        unit = case["plus_one"] + case["minus_one"]
        assert degree + zero + unit == 17
        epsilon, delta = zero % 2, unit % 2
        constant = 4 * zero - 3 + 2 * degree
        logarithm_coefficient = 5 * degree - 10 + 7 * epsilon + 3 * delta
        margin_lower = constant - logarithm_coefficient * (
            upper if logarithm_coefficient >= 0 else lower
        )
        margin_upper = constant - logarithm_coefficient * (
            lower if logarithm_coefficient >= 0 else upper
        )
        assert margin_lower > 0 or margin_upper < 0, (index, case)
        rejected = margin_upper < 0
        rational_slack = (
            324 * zero + 317 - 392 * epsilon - 168 * delta - 118 * degree
        )
        rejected_by_coarse_bound = logarithm_coefficient > 0 and rational_slack <= 0
        assert not rejected_by_coarse_bound or rejected
        # On this fixed 377-case family the short rational bound and the
        # tighter logarithm comparison happen to reject exactly the same set.
        assert rejected_by_coarse_bound == rejected
        (excluded if rejected else retained).append(index)
        detail.append({
            "case_index_0_based": index,
            "degree": degree,
            "zero": zero,
            "unit": unit,
            "epsilon": epsilon,
            "delta": delta,
            "M": constant,
            "N": logarithm_coefficient,
            "M_minus_N_log2_lower": str(margin_lower),
            "M_minus_N_log2_upper": str(margin_upper),
            "rational_slack": rational_slack,
            "excluded": rejected,
            "in_snapshot_frontier": index in pending,
        })

    excluded_set = set(excluded)
    excluded_pair = Counter(
        (source["case"][index]["degree"], source["case"][index]["zero"])
        for index in excluded
    )
    zero_three_case = [
        index for index, case in enumerate(source["case"])
        if case["zero"] == 3
    ]
    zero_three_pending_after_bound = sorted(set(zero_three_case) & pending - excluded_set)
    assert not zero_three_pending_after_bound
    zero_three_rows = source["zero_three_polynomial"]
    assert len(zero_three_rows) == 1
    assert zero_three_rows[0]["coefficient"] == remaining_zero_three_polynomial()
    assert zero_three_rows[0]["residual_coefficient"] == [2, 1, -4]
    zero_three_integer_certificate = []
    for degree in (7, 8, 9, 10):
        delta = (14 - degree) % 2
        constant = 9 + 2 * degree
        logarithm_coefficient = 5 * degree - 3 + 3 * delta
        witness = 81 * constant - 56 * logarithm_coefficient
        assert witness < 0
        zero_three_integer_certificate.append({
            "degree": degree, "M": constant, "N": logarithm_coefficient,
            "81M_minus_56N": witness,
        })

    highest_degree_witness = Q(39) - Q(113, 2) * coarse_lower
    assert highest_degree_witness == Q(-5, 81)
    square_residue_sum = sorted({a + b for a in (0, 1) for b in (0, 1)})
    assert 3 not in square_residue_sum
    return {
        "arithmetic": "exact integer and Fraction only",
        "logarithm_lower": str(lower),
        "logarithm_upper": str(upper),
        "coarse_logarithm_lower": str(coarse_lower),
        "case_count": len(source["case"]),
        "excluded_case_count": len(excluded),
        "retained_case_count": len(retained),
        "frontier_node_count": len(source["frontier"]),
        "unfinished_case_count": len(pending),
        "unfinished_excluded_case_count": len(pending & excluded_set),
        "unfinished_retained_case_count": len(pending - excluded_set),
        "excluded_case_index_0_based": excluded,
        "unfinished_excluded_case_index_0_based": sorted(pending & excluded_set),
        "excluded_group": [
            {"degree": degree, "zero": zero, "case_count": count}
            for (degree, zero), count in sorted(excluded_pair.items())
        ],
        "case_audit": detail,
        "zero_three": {
            "case_index_0_based": zero_three_case,
            "pending_case_after_bound": zero_three_pending_after_bound,
            "integer_certificate": zero_three_integer_certificate,
            "remaining_source_index_0_based": zero_three_rows[0]["source_index_0_based"],
            "remaining_coefficient": zero_three_rows[0]["coefficient"],
            "remaining_factor": "t^3*(t+1)^4*(t-1)^8*(2*t^2+t-4)",
            "coverage": "All other z=3 blocks completed or excluded by the new bound",
            "deletion_certificate": "External to this audit; spectral-general-deletion.md",
        },
        "degree_thirteen_zero_four": {
            "39_minus_113_over_2_times_56_over_81": str(highest_degree_witness),
            "sum_of_two_square_residues_modulo_4": square_residue_sum,
            "required_evaluation": {"R(0)": 1, "R(1)": 1, "R(-1)": 1},
        },
        "status": "passed",
        "scope_limit": "The whole spectral enumeration remains partial; no deletion deck rerun",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", nargs="?", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--verify", type=Path)
    args = parser.parse_args()
    if args.verify:
        if args.snapshot or args.output:
            parser.error("--verify is used without snapshot or --output")
        result = json.loads(args.verify.read_text())
        assert audit(result["source"]) == result["audit"]
    else:
        if not args.snapshot:
            parser.error("snapshot is required unless --verify is used")
        source = extract_source(args.snapshot)
        result = {"source": source, "audit": audit(source)}
        if args.output:
            args.output.write_text(json.dumps(result, indent=2) + "\n")
    summary = {
        key: value for key, value in result["audit"].items()
        if key not in ("case_audit", "excluded_case_index_0_based", "zero_three")
    }
    summary["source_sha256"] = result["source"]["sha256"]
    summary["source_elapsed_seconds"] = result["source"]["elapsed_seconds"]
    summary["source_polynomial_count"] = result["source"]["polynomial_count"]
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
