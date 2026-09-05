"""Exact stronger Seidel congruence: F=(1+2t)*h^2 modulo four.

All input artifacts are read-only. The output binds both the complete broad
spectral enumeration and the deletion-progress snapshot by SHA-256.
"""

import argparse
import hashlib
import json
from pathlib import Path
import time


def square(ascending):
    result = [0] * (2 * len(ascending) - 1)
    for first, left in enumerate(ascending):
        for second, right in enumerate(ascending):
            result[first + second] += left * right
    return result


def obstruction(coefficient):
    ascending = list(reversed(coefficient))
    h = [ascending[2 * index] % 2 for index in range(9)]
    h_square = square(h)
    predicted = [((h_square[index] if index < len(h_square) else 0)
                  + (2 * h_square[index - 1] if index else 0)) % 4
                 for index in range(18)]
    failures = [index for index in range(18) if ascending[index] % 4 != predicted[index]]
    # An independent equivalent test multiplies F by the inverse 1-2t;
    # the degree-18 term is also checked rather than silently truncated.
    inverse_product = [(ascending[index] if index < len(ascending) else 0)
                       - (2 * ascending[index - 1] if index else 0)
                       for index in range(19)]
    inverse_pass = all((value - (h_square[index] if index < len(h_square) else 0)) % 4 == 0
                       for index, value in enumerate(inverse_product))
    assert inverse_pass == (not failures)
    if not failures:
        return None
    exponent = max(failures)
    return {"binary_root_ascending": h,
            "exponent": exponent,
            "actual_coefficient": ascending[exponent],
            "actual_mod_four": ascending[exponent] % 4,
            "required_mod_four": predicted[exponent]}


def verify_pattern_count():
    patterns = set()
    for bits in range(256):
        h = [(bits >> index) & 1 for index in range(8)] + [1]
        squared = square(h)
        ascending = [((squared[index] if index < len(squared) else 0)
                      + (2 * squared[index - 1] if index else 0)) % 4
                     for index in range(18)]
        descending = tuple(reversed(ascending))
        assert descending[:3] == (2, 1, 0)
        assert descending[5] % 2 == (descending[3] // 2) % 2
        assert descending[7] % 2 == (descending[4] // 2 + int(descending[3] == 2)) % 2
        patterns.add(descending)
    assert len(patterns) == 256
    return len(patterns)


def self_check():
    # These finite graph checks supplement the general proof, not its scope.
    from spectral_mod4 import characteristic_and_adjugate_sum, graph_from_mask
    counts = {}
    for order in (1, 3, 5):
        number = 1 << (order * (order - 1) // 2)
        sign = (-1) ** ((order + 1) // 2)
        for mask in range(number):
            parent, adjugate = characteristic_and_adjugate_sum(graph_from_mask(order, mask))
            polynomial = ([2] + [2 * parent[index] - adjugate[index - 1]
                                  for index in range(1, order + 1)])[::-1]
            h = [polynomial[2 * index] % 2 for index in range((len(polynomial) + 1) // 2)]
            squared = square(h)
            assert all((value - (sign * squared[index] if index < len(squared) else 0)
                        - (2 * squared[index - 1] if index else 0)) % 4 == 0
                       for index, value in enumerate(polynomial))
        counts[order] = number
    return counts


def main():
    directory = Path(__file__).parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=directory / "spectral_general_enum.json")
    parser.add_argument("--deletion", type=Path, default=directory / "spectral_deletion_resume.json")
    parser.add_argument("--output", type=Path, default=directory / "spectral_higher_congruence.json")
    parser.add_argument("--self-check", action="store_true")
    args = parser.parse_args()
    started = time.monotonic()
    source_raw = args.source.read_bytes()
    source = json.loads(source_raw)
    source_hash = hashlib.sha256(source_raw).hexdigest()
    assert source["complete"] and source["polynomial_count"] == len(source["polynomial"]) == 1718
    retained = []
    excluded = []
    for source_id, entry in enumerate(source["polynomial"], 1):
        coefficient = entry["coefficient"]
        assert len(coefficient) == 18 and coefficient[:3] == [2, -7, -4]
        assert all(type(value) is int for value in coefficient)
        failure = obstruction(coefficient)
        if failure is None:
            retained.append(source_id)
        else:
            key = hashlib.sha256(json.dumps(coefficient, separators=(",", ":")).encode()).hexdigest()
            excluded.append({"source_id": source_id, "spectrum_key": key, "obstruction": failure})
    excluded_id = {entry["source_id"] for entry in excluded}
    deletion_raw = args.deletion.read_bytes()
    deletion = json.loads(deletion_raw)
    assert deletion["source_sha256"] == source_hash
    completed = {source_id for entry in deletion["candidate"] if entry["complete"]
                 for source_id in entry["source_id"]}
    old_excluded = set(deletion["excluded_source_id"])
    rational = set(deletion["rationally_feasible_source_id"])
    assert completed == old_excluded | rational
    result = {
        "scope": "Complete stronger-congruence filter of the unchanged broad 1718-spectrum enumeration; F=(1+2t)h^2 mod 4 is necessary for every 59-order Seidel realization",
        "source_file": args.source.name,
        "source_sha256": source_hash,
        "source_enumeration_complete": source["complete"],
        "source_enumeration_scope": source["scope"],
        "source_count": len(source["polynomial"]),
        "filter_complete": True,
        "complete_mod_four_pattern_count": verify_pattern_count(),
        "retained_count": len(retained),
        "excluded_count": len(excluded),
        "retained_source_id": retained,
        "excluded_source_id": sorted(excluded_id),
        "excluded": excluded,
        "deletion_snapshot": {
            "file": args.deletion.name,
            "sha256": hashlib.sha256(deletion_raw).hexdigest(),
            "completed_unique_count": deletion["completed_unique_count"],
            "completed_source_id": sorted(completed),
            "already_excluded_count": len(old_excluded),
            "rationally_feasible_count": len(rational),
            "new_exclusion_in_completed": sorted(excluded_id & completed),
            "new_exclusion_already_excluded": sorted(excluded_id & old_excluded),
            "new_exclusion_rationally_feasible": sorted(excluded_id & rational),
            "new_exclusion_unprocessed_count": len(excluded_id - completed),
        },
        "elapsed_seconds": time.monotonic() - started,
        "limitation": "The remaining 1214 spectra satisfy this congruence but need not admit Seidel matrices",
    }
    if args.self_check:
        result["finite_graph_check_by_odd_order"] = self_check()
    assert len(retained) == 1214 and len(excluded) == 504
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("retained_source_id", "excluded_source_id", "excluded", "deletion_snapshot")}, indent=2))
    print("Deletion intersection:", len(excluded_id & completed), "/", len(completed))


if __name__ == "__main__":
    main()
