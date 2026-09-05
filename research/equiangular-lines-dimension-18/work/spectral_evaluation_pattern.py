"""Necessary integer-evaluation bounds on the complete residual mod-4 patterns.

The two auxiliary inequalities are proved independently in
spectral_parity_factor_bound.md and spectral_second_factor_bound.md. This
module only filters complete residue vectors; it never changes case indices
or assumes the existence of real roots from a successful comparison.
"""

import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import time

from spectral_modular_pattern import build_patterns, prefix_sets


@lru_cache(maxsize=None)
def logarithm_interval(value):
    """Strict rational bounds from the positive artanh series."""
    assert value in (2, 3)
    ratio = Fraction(value - 1, value + 1)
    terms = 20
    lower = 2 * sum(
        (ratio ** (2 * index + 1) / (2 * index + 1)
         for index in range(terms)), Fraction()
    )
    remainder = (2 * ratio ** (2 * terms + 1)
                 / ((2 * terms + 1) * (1 - ratio * ratio)))
    return lower, lower + remainder


def least_nonzero_absolute(residue, modulus):
    residue %= modulus
    return min(residue, modulus - residue) if residue else modulus


def evaluation_lower_bound(coefficient):
    """Lower bounds for |R(0)| and |R(1) R(-1)| from descending R mod 4.

Lifting coefficients by multiples of four changes the two unit evaluations
by the same amount modulo eight. Their common shift is zero or four. The
constant-term minimum is independent, which only weakens this necessary
bound if their minimizing lifts are incompatible.
"""
    ascending = tuple(reversed(coefficient))
    plus = sum(ascending)
    minus = sum(value * (-1) ** index
                for index, value in enumerate(ascending))
    constant = least_nonzero_absolute(ascending[0], 4)
    unit_product = min(
        least_nonzero_absolute(plus + shift, 8)
        * least_nonzero_absolute(minus + shift, 8)
        for shift in (0, 4)
    )
    assert constant in (1, 2, 4)
    assert unit_product in (1, 3, 4, 8, 16, 32)
    return constant, unit_product


def linear_logarithm_interval(coefficient_two, coefficient_three):
    lower = Fraction()
    upper = Fraction()
    for coefficient, value in ((coefficient_two, 2), (coefficient_three, 3)):
        low, high = logarithm_interval(value)
        lower += coefficient * (low if coefficient >= 0 else high)
        upper += coefficient * (high if coefficient >= 0 else low)
    return lower, upper


@lru_cache(maxsize=None)
def evaluation_test(degree, zero, constant, unit_product):
    """Return necessary feasibility for the first and second auxiliary bound.

An unresolved rational interval is retained, so finite precision in the
logarithm certificate can only weaken pruning. All comparisons on the
current case family are separated by the fixed twenty-term intervals.
"""
    constant_two = constant.bit_length() - 1
    product_three = int(unit_product == 3)
    product_two = 0 if product_three else unit_product.bit_length() - 1
    assert constant == 2 ** constant_two
    assert unit_product == 3 if product_three else unit_product == 2 ** product_two

    # First: 14 log(A) + 3 log(B) + (10D-20) log(2) <= 8z+4D-6.
    first_lower, _ = linear_logarithm_interval(
        14 * constant_two + 3 * product_two + 10 * degree - 20,
        3 * product_three,
    )
    first = first_lower <= 8 * zero + 4 * degree - 6

    # Second: 900 log(A) + 500 log(B) - 1900 log(2)
    #         < 600z-450-273D; strictness comes from h_2 > 291/200.
    second_lower, _ = linear_logarithm_interval(
        900 * constant_two + 500 * product_two - 1900,
        500 * product_three,
    )
    second = second_lower < 600 * zero - 450 - 273 * degree
    return first, second


def filter_patterns(cases, patterns):
    """Preserve case order, retaining only patterns passing both bounds."""
    assert len(cases) == len(patterns)
    return [
        {coefficient for coefficient in items
         if all(evaluation_test(case["degree"], case["zero"],
                                *evaluation_lower_bound(coefficient)))}
        for case, items in zip(cases, patterns)
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    raw = args.artifact.read_bytes()
    artifact = json.loads(raw)
    cases = artifact["case"]
    started = time.monotonic()
    patterns = build_patterns(cases)
    first = [
        {coefficient for coefficient in items
         if evaluation_test(case["degree"], case["zero"],
                            *evaluation_lower_bound(coefficient))[0]}
        for case, items in zip(cases, patterns)
    ]
    filtered = filter_patterns(cases, patterns)
    original_allowed = [prefix_sets(items, case["degree"])
                        for items, case in zip(patterns, cases)]
    allowed = [prefix_sets(items, case["degree"])
               for items, case in zip(filtered, cases)]
    pending = {index for index, _ in artifact["frontier"]}
    case_lookup = {(case["zero"], case["plus_one"], case["minus_one"]): index
                   for index, case in enumerate(cases)}
    for entry in artifact["polynomial"]:
        index = case_lookup[entry["zero_multiplicity"],
                            entry["plus_one_multiplicity"],
                            entry["minus_one_multiplicity"]]
        assert tuple(value % 4 for value in entry["residual_coefficient"]) in filtered[index]
    frontier_count = Counter()
    frontier_comparison = Counter()
    for index, prefix in artifact["frontier"]:
        residue = tuple(value % 4 for value in prefix)
        new_pass = residue in allowed[index][len(prefix) - 1]
        old_pass = residue in original_allowed[index][len(prefix) - 1]
        assert not new_pass or old_pass
        if not old_pass:
            frontier_comparison["original_pattern_rejected"] += 1
        elif not new_pass:
            frontier_comparison["additional_evaluation_rejected"] += 1
        else:
            frontier_comparison["retained"] += 1
        if new_pass:
            frontier_count["retained"] += 1
        else:
            frontier_count["rejected"] += 1
    result = {
        "scope": "Read-only assessment of two necessary integer-evaluation bounds on complete mod-4 residual patterns",
        "artifact_sha256": hashlib.sha256(raw).hexdigest(),
        "artifact_elapsed_seconds": artifact["elapsed_seconds"],
        "artifact_declares_complete": artifact["complete"],
        "case_count": len(cases),
        "pattern_count_original_first_both": [sum(map(len, items))
                                               for items in (patterns, first, filtered)],
        "pending_pattern_count_original_first_both": [
            sum(len(items[index]) for index in pending)
            for items in (patterns, first, filtered)
        ],
        "pending_nonempty_case_count_original_first_both": [
            sum(bool(items[index]) for index in pending)
            for items in (patterns, first, filtered)
        ],
        "frontier_count": len(artifact["frontier"]),
        "frontier_count_after_both_bounds": dict(frontier_count),
        "frontier_comparison": dict(frontier_comparison),
        "emitted_polynomial_checked": len(artifact["polynomial"]),
        "case_pattern_count": [
            {"case_index": index, "degree": case["degree"], "zero": case["zero"],
             "original": len(patterns[index]), "first_bound": len(first[index]),
             "both_bounds": len(filtered[index]), "unfinished": index in pending}
            for index, case in enumerate(cases)
        ],
        "elapsed_seconds": time.monotonic() - started,
        "limitation": "Retained patterns are necessary residue data, not real-rooted polynomials or Seidel matrices",
    }
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key != "case_pattern_count"}, indent=2))


if __name__ == "__main__":
    main()
