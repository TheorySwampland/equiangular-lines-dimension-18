"""Independent exact audit of upper_integer_spectrum.json.

This does not import upper_spectrum.py. It independently enumerates spectra
using square partitions, and deletion decks using three-point moment measures.
"""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import ceil, floor
from pathlib import Path
import json


def independent_integer_spectra():
    spectra = set()
    for odd in range(-7, 8, 2):
        budget = (65 - odd * odd) // 4
        for count8 in range(budget // 16 + 1):
            after8 = budget - 16 * count8
            for count6 in range(after8 // 9 + 1):
                after6 = after8 - 9 * count6
                for count4 in range(after6 // 4 + 1):
                    count2 = after6 - 4 * count4
                    counts = (count2, count4, count6, count8)
                    if sum(counts) > 17:
                        continue
                    for positives in product(*(range(count + 1) for count in counts)):
                        signed_sum = sum(
                            value * (2 * positive - count)
                            for value, positive, count in zip((2, 4, 6, 8), positives, counts)
                        )
                        if signed_sum != 7 - odd:
                            continue
                        shifted = [odd] + [0] * (17 - sum(counts))
                        for value, positive, count in zip((2, 4, 6, 8), positives, counts):
                            shifted.extend([value] * positive)
                            shifted.extend([-value] * (count - positive))
                        spectrum = Counter([-5] * 41 + [value + 11 for value in shifted])
                        spectra.add(tuple(sorted(spectrum.items())))
    return spectra


def product_polynomial(roots):
    coefficients = [F(1)]
    for root in roots:
        new = [F(0)] * (len(coefficients) + 1)
        for index, value in enumerate(coefficients):
            new[index] += value
            new[index + 1] -= root * value
        coefficients = new
    return coefficients


def evaluate(poly, point):
    value = F(0)
    for coefficient in poly:
        value = value * point + coefficient
    return value


def independent_deck(spectrum):
    roots = [F(value - 11, 2) for value in sorted(spectrum)]
    degree = len(roots) - 1
    omitted = [
        product_polynomial([root for index, root in enumerate(roots) if index != skip])
        for skip in range(len(roots))
    ]
    vertices = []
    for support in combinations(range(len(roots)), 3):
        weights = []
        for index in support:
            other = [roots[item] for item in support if item != index]
            first, second = other
            weight = (
                F(179, 4) + F(11, 2) * (first + second) + first * second
            ) / ((roots[index] - first) * (roots[index] - second))
            weights.append(weight)
        if any(weight < 0 for weight in weights):
            continue
        assert sum(weights) == 1
        assert sum(weight * roots[index] for weight, index in zip(weights, support)) == -F(11, 2)
        assert sum(weight * roots[index] ** 2 for weight, index in zip(weights, support)) == F(179, 4)
        vertices.append([
            sum(weight * omitted[index][column] for weight, index in zip(weights, support))
            for column in range(degree + 1)
        ])
    assert vertices
    leading = vertices[0][:3]
    assert all(vertex[:3] == leading for vertex in vertices)
    assert all(value.denominator == 1 for value in leading)
    bounds = [
        range(ceil(min(vertex[column] for vertex in vertices)),
              floor(max(vertex[column] for vertex in vertices)) + 1)
        for column in range(3, degree + 1)
    ]
    result = set()
    checked = 0
    for tail in product(*bounds):
        checked += 1
        polynomial = tuple(int(value) for value in leading) + tail
        if all(
            (-1) ** (degree - index) * evaluate(polynomial, root) >= 0
            for index, root in enumerate(roots)
        ):
            result.add(polynomial)
    target = [
        sum(F(spectrum[value]) * omitted[index][column]
            for index, value in enumerate(sorted(spectrum)))
        for column in range(degree + 1)
    ]
    return result, checked, target


def audit():
    records = json.loads(Path(__file__).with_name("upper_integer_spectrum.json").read_text())
    stored_spectra = {
        tuple(sorted((int(value), count) for value, count in record["spectrum"].items()))
        for record in records["candidate"]
    }
    calculated_spectra = independent_integer_spectra()
    assert len(calculated_spectra) == 28
    assert calculated_spectra == stored_spectra
    excluded = []
    total_checked = 0
    total_deck = 0
    for record in records["candidate"]:
        spectrum = {int(value): count for value, count in record["spectrum"].items()}
        deck, checked, target = independent_deck(spectrum)
        total_checked += checked
        total_deck += len(deck)
        stored_deck = [tuple(poly) for poly in record["deletion_deck"]]
        assert len(deck) == len(stored_deck) == record["deletion_deck_size"]
        assert deck == set(stored_deck)
        assert target == [F(value) for value in record["derivative_target"]]
        configuration = record["rational_configuration"]
        if configuration["status"] == "infeasible":
            excluded.append(record["id"])
            certificate = configuration["certificate"]
            assert all(sum(a * b for a, b in zip(poly, certificate)) >= 0 for poly in deck)
            margin = sum(a * b for a, b in zip(target, certificate))
            assert margin == F(configuration["margin"]) < 0
        else:
            assert configuration["status"] == "rationally feasible"
            witness = [(index, F(value)) for index, value in configuration["witness"]]
            assert all(value >= 0 for _, value in witness)
            assert all(
                sum(value * stored_deck[index][column] for index, value in witness) == expected
                for column, expected in enumerate(target)
            )
    assert excluded == [4, 9, 10, 15, 16, 19, 20, 21]
    print("PASS: independent square-partition enumeration gives exactly 28 spectra")
    print(f"PASS: independently tested {total_checked} coefficient tuples; all {total_deck} deck entries agree")
    print("PASS: all 8 infeasibility certificates and all 20 rational witnesses agree")
    print("Scope: integral spectra and first-deletion necessary conditions only")


if __name__ == "__main__":
    audit()
