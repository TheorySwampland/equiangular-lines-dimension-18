"""Verify the short rational code-bound witness using the standard library.

This does not run an LP solver or construct the binary code. The original
1718-polynomial artifact and all earlier research files remain untouched.
"""

from fractions import Fraction
import hashlib
import json
from math import comb
from pathlib import Path
import time


def krawtchouk(length, degree, weight):
    return sum(
        (-1) ** overlap
        * comb(weight, overlap)
        * comb(length - weight, degree - overlap)
        for overlap in range(
            max(0, degree - (length - weight)),
            min(degree, weight) + 1,
        )
    )


def verify(path):
    started = time.process_time()
    raw = path.read_bytes()
    certificate = json.loads(raw)
    binary = certificate["binary"]
    length = binary["length"]
    dimension = binary["dimension"]
    assert (length, dimension) == (59, 41)
    assert binary["minimum_distance_lower_bound"] == 8 and binary["even"]
    dual = [Fraction(0) for _ in range(length + 1)]
    dual[0] = dual[length] = Fraction(binary["dual_endpoint_weight"])
    assert dual[0] == 1
    for weight, numerator in binary["dual_half_nonzero_numerator"]:
        assert 0 < weight < length / 2 and dual[weight] == 0
        value = Fraction(numerator, binary["dual_common_denominator"])
        assert value > 0
        dual[weight] = dual[length - weight] = value
    assert sum(dual) == 2 ** (length - dimension)
    table = [
        [krawtchouk(length, degree, weight)
         for weight in range(length + 1)]
        for degree in range(length + 1)
    ]
    primal = [
        sum(value * coefficient for value, coefficient in zip(dual, row))
        / 2 ** (length - dimension)
        for row in table
    ]
    assert primal[0] == 1
    assert all(value >= 0 for value in primal)
    assert all(primal[weight] == 0 for weight in range(1, 8))
    assert all(primal[weight] == 0 for weight in range(1, length + 1, 2))
    assert sum(primal) == 2 ** dimension
    assert primal[8] == Fraction(*binary["exact_primal_weight_eight"])
    round_trip = [
        sum(value * coefficient for value, coefficient in zip(primal, row))
        / 2 ** dimension
        for row in table
    ]
    assert round_trip == dual
    assert any(value.denominator != 1 for value in primal)
    ternary = certificate["ternary"]
    assert (ternary["length"], ternary["dimension"],
            ternary["minimum_distance_lower_bound"]) == (59, 41, 7)
    forbidden = sum(comb(58, weight) * 2 ** weight for weight in range(6))
    assert forbidden == ternary["last_step_forbidden_upper_bound"]
    assert 3 ** 18 == ternary["ambient_vector_count"]
    assert forbidden < 3 ** 18
    return {
        "witness_sha256": hashlib.sha256(raw).hexdigest(),
        "binary_exact_macwilliams_lp_feasible": True,
        "binary_true_code_constructed": False,
        "binary_primal_support": [i for i, value in enumerate(primal) if value],
        "binary_primal_weight_eight": [primal[8].numerator, primal[8].denominator],
        "macwilliams_round_trip_exact": True,
        "ternary_greedy_count_verified": True,
        "ternary_forbidden_upper_bound": forbidden,
        "ternary_ambient_count": 3 ** 18,
        "new_exclusion_count": 0,
        "cpu_seconds": time.process_time() - started,
    }


if __name__ == "__main__":
    print(json.dumps(verify(Path(__file__).with_suffix(".json")), indent=2))
