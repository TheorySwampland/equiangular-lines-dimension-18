"""Finite exact index and determinant data for the complete spectral list.

No Seidel matrix or lattice is constructed. The output records necessary
consequences proved in spectral-lattice-index.md. Only the Python standard
library is used, and the input artifact is never modified.
"""

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import time


def evaluate(coefficient, value):
    result = 0
    for item in coefficient:
        result = result * value + item
    return result


def valuation_two(value):
    assert value > 0
    return (value & -value).bit_length() - 1


def audit(path):
    started = time.monotonic()
    raw = path.read_bytes()
    artifact = json.loads(raw)
    assert artifact["complete"]
    assert artifact["polynomial_count"] == len(artifact["polynomial"]) == 1718
    assert not artifact.get("frontier")
    count = Counter()
    unit_index = []
    record = []
    for index, entry in enumerate(artifact["polynomial"]):
        assert time.monotonic() - started < 60, "Initial computation budget exceeded"
        coefficient = entry["coefficient"]
        assert coefficient[:3] == [2, -7, -4] and len(coefficient) == 18
        q_twelve = 1 + sum(
            value * 2 ** (position - 1)
            for position, value in enumerate(coefficient) if position
        )
        # Independent rational Horner evaluation of the defining transform.
        assert q_twelve == 2 ** 16 * evaluate(coefficient, Fraction(1, 2))
        assert q_twelve % 4 == 2
        index_na = abs(q_twelve) // 2
        assert index_na > 0 and index_na % 2 == 1
        q_minus_five = -2 ** 20 * evaluate(coefficient, -8)
        determinant_product = q_minus_five // 2 ** 16
        assert q_minus_five > 0 and q_minus_five % 2 ** 16 == 0
        assert determinant_product == -16 * evaluate(coefficient, -8)
        # These weak divisibilities are already implied by the F transform;
        # they are recorded rather than reported as a new exclusion filter.
        assert determinant_product % 16 == 0
        count[index_na] += 1
        if index_na == 1:
            unit_index.append(index)
        record.append({
            "source_index": index,
            "q_at_twelve": q_twelve,
            "index_N_over_A": index_na,
            "determinant_N_times_determinant_K": determinant_product,
            "valuation_two_q_at_minus_five": valuation_two(q_minus_five),
        })
    return {
        "scope": "Exact necessary lattice-index data for the complete 1718-polynomial input; no lattice realization or new spectral exclusion",
        "artifact": path.name,
        "artifact_sha256": hashlib.sha256(raw).hexdigest(),
        "input_declares_complete": artifact["complete"],
        "polynomial_count": len(record),
        "finite_scan_complete": True,
        "new_exclusion_count": 0,
        "index_formula": "[N:A]=abs(q(12))/2, necessarily odd",
        "determinant_formula": "det(N)*det(K)=q(-5)/2^16=-16*F(-8)",
        "index_minimum": min(count),
        "index_maximum": max(count),
        "index_histogram": [[value, count[value]] for value in sorted(count)],
        "index_one_count": len(unit_index),
        "index_one_source_index": unit_index,
        "valuation_two_q_at_minus_five_range": [
            min(item["valuation_two_q_at_minus_five"] for item in record),
            max(item["valuation_two_q_at_minus_five"] for item in record),
        ],
        "record": record,
        "elapsed_seconds": time.monotonic() - started,
        "limitation": "The individual determinants of N and K remain unknown; the listed index and product do not prove any spectrum realizable",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "artifact", nargs="?", type=Path,
        default=Path(__file__).with_name("spectral_general_enum.json"),
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = audit(args.artifact)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("record", "index_histogram", "index_one_source_index")}, indent=2))


if __name__ == "__main__":
    main()
