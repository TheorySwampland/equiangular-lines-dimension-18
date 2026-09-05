"""Exact rational certificate for the second spectral factor bound.

Uses only the standard library. An optional enumeration JSON is read only;
the certificate and audit result are printed to standard output.
"""

import argparse
from collections import Counter
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path


LOG_TWO_LOWER = Q(56, 81)
LOG_TWO_UPPER = Q(347, 500)
MINIMUM = Q(291, 200)


def log_interval(value):
    """Strict rational bounds from three terms of the atanh series."""
    assert value > 1
    ratio = (value - 1) / (value + 1)
    lower = 2 * sum(
        (ratio ** (2 * index + 1) / (2 * index + 1) for index in range(3)),
        Q(0),
    )
    upper = lower + 2 * ratio**7 / (7 * (1 - ratio**2))
    return lower, upper


def second_margin(zero, degree):
    """Positive margin is required by the rational second bound."""
    epsilon = zero % 2
    delta = (17 - zero - degree) % 2
    logarithm_coefficient = Q(19, 6) - Q(3, 2) * epsilon - Q(5, 3) * delta
    assert logarithm_coefficient >= 0
    return (
        zero - Q(3, 4) + logarithm_coefficient * LOG_TWO_UPPER
        - Q(91, 200) * degree
    )


def old_parity_survives(zero, degree):
    """Conservative rational test of M - N log(2) >= 0."""
    epsilon = zero % 2
    delta = (17 - zero - degree) % 2
    first = 4 * zero - 3 + 2 * degree
    second = 5 * degree - 10 + 7 * epsilon + 3 * delta
    if not second:
        return first >= 0
    endpoint = LOG_TWO_LOWER if second > 0 else LOG_TWO_UPPER
    # The actual margin is strictly below this rational upper bound.
    return first - second * endpoint > 0


def certificate():
    # y(y-1) h_2'(y) = (y-1/3)(y-9/4).
    assert Q(1, 3) + Q(9, 4) == 1 + Q(3, 4) + Q(5, 6)
    assert Q(1, 3) * Q(9, 4) == Q(3, 4)
    lower_three, _ = log_interval(Q(3))
    lower_three_halves, upper_three_halves = log_interval(Q(3, 2))
    _, upper_five_fourths = log_interval(Q(5, 4))
    lower_two, upper_two = log_interval(Q(2))
    inner_gap = Q(1, 3) + Q(3, 4) * lower_three + Q(5, 6) * lower_three_halves - MINIMUM
    outer_gap = Q(9, 4) - Q(3, 2) * upper_three_halves - Q(5, 6) * upper_five_fourths - MINIMUM
    upper_gap = LOG_TWO_UPPER - upper_two
    assert inner_gap == Q(68567, 1800000) > 0
    assert outer_gap == Q(263297263, 310007250000) > 0
    assert upper_gap == Q(361, 425250) > 0
    assert lower_two > LOG_TWO_LOWER

    parameter = [
        (zero, degree)
        for zero in range(17)
        for degree in range(1, 18 - zero)
        if 118 * degree <= 324 * zero + 317
    ]
    retained = [(zero, degree) for zero, degree in parameter if second_margin(zero, degree) > 0]
    assert max(degree for _, degree in parameter) == 13
    assert max(degree for _, degree in retained) == 11
    assert second_margin(5, 11) < 0
    excluded_gap = {
        "z4_d13": -second_margin(4, 13),
        "z4_d12": -second_margin(4, 12),
        "z5_d12": -second_margin(5, 12),
        "z5_d11": -second_margin(5, 11),
    }
    assert list(excluded_gap.values()) == [Q(701, 1500), Q(1169, 1000), Q(4, 75), Q(151, 200)]
    return {
        "arithmetic": "Python standard-library exact integers and Fraction",
        "logarithm_series_terms": 3,
        "inner_minimum_gap_lower_bound": str(inner_gap),
        "outer_minimum_gap_lower_bound": str(outer_gap),
        "log_two_upper_gap_lower_bound": str(upper_gap),
        "log_two_lower": str(LOG_TWO_LOWER),
        "log_two_upper": str(LOG_TWO_UPPER),
        "original_degree_maximum": 13,
        "second_degree_maximum": 11,
        "rational_exclusion_gap": {key: str(value) for key, value in excluded_gap.items()},
    }


def audit(path):
    raw = path.read_bytes()
    data = json.loads(raw)
    cases = data["case"]
    assert len(cases) == data["case_count"]
    old_keep = set()
    new_keep = set()
    for index, case in enumerate(cases):
        zero, degree = case["zero"], case["degree"]
        plus, minus = case["plus_one"], case["minus_one"]
        assert all(isinstance(value, int) and value >= 0 for value in (zero, degree, plus, minus))
        assert degree >= 1 and zero + degree + plus + minus == 17
        assert 118 * degree <= 324 * zero + 317
        trace = Q(7, 2) - plus + minus
        square = Q(65, 4) - plus - minus
        assert degree * square >= trace**2
        expected = [2, int(-2 * trace)]
        if degree > 1:
            assert (trace**2 - square).denominator == 1
            expected.append(int(trace**2 - square))
        else:
            assert trace**2 == square
        assert case["prefix"] == expected
        if old_parity_survives(zero, degree):
            old_keep.add(index)
        if second_margin(zero, degree) > 0:
            new_keep.add(index)

    added = sorted(old_keep - new_keep)
    grouped = Counter((cases[index]["zero"], cases[index]["degree"]) for index in added)
    frontier = data["frontier"]
    assert all(0 <= index < len(cases) for index, _ in frontier)
    frontier_case = {index for index, _ in frontier}
    polynomial_old_rejected = []
    polynomial_new_rejected = []
    for index, entry in enumerate(data["polynomial"]):
        zero = entry["zero_multiplicity"]
        degree = len(entry["residual_coefficient"]) - 1
        assert zero + degree + entry["plus_one_multiplicity"] + entry["minus_one_multiplicity"] == 17
        if not old_parity_survives(zero, degree):
            polynomial_old_rejected.append(index)
        if second_margin(zero, degree) <= 0:
            polynomial_new_rejected.append(index)
    assert len(data["polynomial"]) == data["polynomial_count"]
    return {
        "source_name": path.name,
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "source_complete": data.get("complete"),
        "source_elapsed_seconds": data.get("elapsed_seconds"),
        "case_count": len(cases),
        "old_parity_retained": len(old_keep),
        "second_bound_retained": len(new_keep),
        "intersection_retained": len(old_keep & new_keep),
        "second_bound_additional_exclusion_count": len(added),
        "second_bound_additional_exclusion_case_index": added,
        "second_bound_additional_exclusion_group": [
            {"zero": zero, "degree": degree, "count": count}
            for (zero, degree), count in sorted(grouped.items())
        ],
        "second_bound_retained_case_index": sorted(new_keep),
        "frontier_entry_count": len(frontier),
        "frontier_case_count": len(frontier_case),
        "frontier_old_parity_retained_case_count": len(frontier_case & old_keep),
        "frontier_second_bound_retained_case_count": len(frontier_case & new_keep),
        "frontier_additional_excluded_case_index": sorted(frontier_case & (old_keep - new_keep)),
        "frontier_old_parity_retained_entry_count": sum(index in old_keep for index, _ in frontier),
        "frontier_second_bound_retained_entry_count": sum(index in new_keep for index, _ in frontier),
        "polynomial_count": len(data["polynomial"]),
        "polynomial_old_parity_rejected_index": polynomial_old_rejected,
        "polynomial_second_bound_rejected_index": polynomial_new_rejected,
        "scope": "Necessary parameter-bound audit only; no real-root or enumeration-completeness certificate",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path)
    arguments = parser.parse_args()
    result = {"certificate": certificate()}
    if arguments.input is not None:
        result["audit"] = audit(arguments.input)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
