"""Independent exact evaluation lower bounds for a residual coefficient pattern.

All coefficient arrays in this file are in ascending order. No main enumeration
module is imported, and no files are written. Run directly for finite checks.
"""

from fractions import Fraction
from functools import lru_cache
from itertools import product
import json


def minimum_nonzero_absolute(residue, modulus):
    residue %= modulus
    return min(residue, modulus - residue) if residue else modulus


def evaluation_lower_bounds(ascending):
    representative = [coefficient % 4 for coefficient in ascending]
    plus = sum(representative) % 8
    minus = sum((-1) ** index * value for index, value in enumerate(representative)) % 8
    pair = ((plus, minus), ((plus + 4) % 8, (minus + 4) % 8))
    constant = minimum_nonzero_absolute(representative[0], 4)
    evaluation_product = min(
        minimum_nonzero_absolute(a, 8) * minimum_nonzero_absolute(b, 8)
        for a, b in pair
    )
    return constant, evaluation_product, pair


@lru_cache(maxsize=None)
def logarithm_interval(integer, terms=32):
    x = Fraction(integer - 1, integer + 1)
    lower = 2 * sum(
        (x ** (2 * k + 1) / (2 * k + 1) for k in range(terms)), Fraction()
    )
    upper = lower + 2 * x ** (2 * terms + 1) / ((2 * terms + 1) * (1 - x * x))
    return lower, upper


@lru_cache(maxsize=None)
def first_bound_interval(degree, zero, constant_minimum, product_minimum):
    assert constant_minimum in (1, 2, 4)
    assert product_minimum in (1, 3, 4, 8, 16, 32)
    a = {1: 0, 2: 1, 4: 2}[constant_minimum]
    remaining = product_minimum
    b = 0
    while remaining % 2 == 0:
        remaining //= 2
        b += 1
    c = int(remaining == 3)
    assert remaining in (1, 3)
    constant = 8 * zero + 4 * degree - 6
    log2_coefficient = 10 * degree - 20 + 14 * a + 3 * b
    log3_coefficient = 3 * c
    lower = upper = Fraction(constant)
    for multiplier, integer in ((log2_coefficient, 2), (log3_coefficient, 3)):
        log_lower, log_upper = logarithm_interval(integer)
        lower -= multiplier * (log_upper if multiplier >= 0 else log_lower)
        upper -= multiplier * (log_lower if multiplier >= 0 else log_upper)
    return lower, upper


def first_bound_allows(degree, zero, ascending):
    constant, evaluation_product, _ = evaluation_lower_bounds(ascending)
    _, upper = first_bound_interval(degree, zero, constant, evaluation_product)
    return upper >= 0


def multiply(left, right):
    result = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return result


def verify():
    pair_count = 0
    possible_minimum = set()
    for plus, minus in product(range(8), repeat=2):
        if (plus - minus) % 2:
            continue
        pair = {(plus, minus), ((plus + 4) % 8, (minus + 4) % 8)}
        predicted = min(
            minimum_nonzero_absolute(a, 8) * minimum_nonzero_absolute(b, 8)
            for a, b in pair
        )
        explicit = min(
            abs(a * b)
            for a in range(-16, 17) if a
            for b in range(-16, 17) if b and (a % 8, b % 8) in pair
        )
        assert predicted == explicit
        possible_minimum.add(predicted)
        pair_count += 1
    assert possible_minimum == {1, 3, 4, 8, 16, 32}

    lift_count = nonzero_lift_count = 0
    for residue in product(range(4), repeat=5):
        constant_minimum, product_minimum, pair = evaluation_lower_bounds(residue)
        for extra in product(range(2), repeat=5):
            coefficient = [a + 4 * b for a, b in zip(residue, extra)]
            plus = sum(coefficient)
            minus = sum((-1) ** i * a for i, a in enumerate(coefficient))
            assert (plus % 8, minus % 8) in pair
            assert evaluation_lower_bounds(coefficient) == evaluation_lower_bounds(residue)
            if coefficient[0] and plus and minus:
                assert abs(coefficient[0]) >= constant_minimum
                assert abs(plus * minus) >= product_minimum
                nonzero_lift_count += 1
            lift_count += 1

    degree_thirteen_pattern = degree_thirteen_retained = 0
    for h_tail, g_tail in product(range(64), repeat=2):
        h = [(h_tail >> bit) & 1 for bit in range(6)] + [1]
        g = [(g_tail >> bit) & 1 for bit in range(6)] + [1]
        h_square = multiply(h, h)
        g_square = [0] + [2 * value for value in multiply(g, g)]
        residue = [
            ((h_square[i] if i < len(h_square) else 0) + g_square[i]) % 4
            for i in range(14)
        ]
        if residue[-3:] != [0, 1, 2]:
            continue
        degree_thirteen_pattern += 1
        if first_bound_allows(13, 4, residue):
            constant, evaluation_product, pair = evaluation_lower_bounds(residue)
            assert constant == 1 and evaluation_product == 1 and residue[0] == 1
            unit_pair = {
                (a, b) for a, b in pair
                if minimum_nonzero_absolute(a, 8) == minimum_nonzero_absolute(b, 8) == 1
            }
            assert unit_pair == {(1, 1)}
            degree_thirteen_retained += 1
    return {
        "same_parity_residue_pair_checked": pair_count,
        "possible_product_minimum": sorted(possible_minimum),
        "coefficient_lift_checked": lift_count,
        "nonzero_evaluation_lift_checked": nonzero_lift_count,
        "degree_thirteen_norm_prefix_pattern_checked": degree_thirteen_pattern,
        "degree_thirteen_pattern_retained_by_first_bound": degree_thirteen_retained,
        "degree_thirteen_retained_unit_pair": [1, 1],
        "status": "passed",
        "arithmetic": "exact integer and Fraction only",
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
