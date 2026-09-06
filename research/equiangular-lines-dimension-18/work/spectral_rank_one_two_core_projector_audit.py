"""Exact finite checks for the rank-three projector of integer spectrum 12.

Only this script's output file is written. No graph realization is searched.
The mathematical implications are proved in spectral_rank_one_two_core_projector_audit.md.
"""

from collections import Counter
from fractions import Fraction
import hashlib
from itertools import product
import json
from pathlib import Path
import time


def norm_numerator(vector):
    return 2 * sum(value * value for value in vector) + sum(vector) ** 2


def run(directory):
    started = time.process_time()
    filename = ["spectral_rank_one.json", "upper_integer_spectrum.json"]
    raw = {name: (directory / name).read_bytes() for name in filename}
    rank = next(item for item in json.loads(raw[filename[0]])["candidate"]
                if item["integer_spectrum_id"] == 12)
    upper = next(item for item in json.loads(raw[filename[1]])["candidate"]
                 if item["id"] == 12)
    assert rank["general_source_id"] == 689
    assert rank["spectrum"] == {"-5": 41, "7": 1, "10": 1, "11": 13, "15": 3}
    assert rank["spectrum"] == upper["spectrum"]
    allowed = [[0, 2, 15], [0, 2, 3, 8, 18], [0, 2, 10, 14]]
    assert [group["allowed_deletion_index"] for group in rank["joint_class"]] == allowed
    deck = upper["deletion_deck"]
    target = upper["derivative_target"]
    eigenvalue = [-5, 7, 10, 11, 15]
    projector_diagonal = {}
    for root in [7, 10]:
        derivative = 1
        for other in eigenvalue:
            if other != root:
                derivative *= root - other
        evaluated = []
        for coefficient in deck:
            value = Fraction(0)
            for term in coefficient:
                value = value * Fraction(root - 11, 2) + term
            evaluated.append(16 * value / derivative)
        projector_diagonal[root] = evaluated
        stored = next(item for item in rank["root"] if item["eigenvalue"] == root)
        assert [value * abs(derivative) for value in evaluated] == stored["diagonal"]
    assert [12 * projector_diagonal[7][index] for index in [0, 2, 3, 8, 10, 14, 15, 18]] == [
        0, 0, Fraction(1, 2), Fraction(1, 2), 1, 1, Fraction(3, 2), 2,
    ]
    configuration = [[{0: 49, 2: 2, 15: 8}], [], []]
    for heavy in range(3):
        for double in range((24 - heavy) // 4 + 1):
            configuration[1].append({
                0: 33 + heavy + 3 * double,
                2: 2 - heavy,
                3: 24 - heavy - 4 * double,
                8: heavy,
                18: double,
            })
        configuration[2].append({
            0: 45 + heavy, 2: 2 - heavy, 10: 12 - heavy, 14: heavy,
        })
    for branch, items in enumerate(configuration):
        for item in items:
            assert set(item) == set(allowed[branch])
            assert all(isinstance(value, int) and value >= 0 for value in item.values())
            assert [sum(count * deck[index][column] for index, count in item.items())
                    for column in range(5)] == target
    assert [len(items) for items in configuration] == [1, 19, 3]
    low_pattern = list(product([-6, -1, 4], repeat=3))
    histogram = Counter(norm_numerator(vector) for vector in low_pattern)
    assert sum(histogram.values()) == 27
    assert 65 not in histogram and 90 not in histogram
    joint_zero_low = [vector for vector in low_pattern if norm_numerator(vector) == 115]
    assert len(joint_zero_low) == 9
    assert sorted(set(sum(vector) for vector in joint_zero_low)) == [-3, 7]
    heavy_pattern = [vector for vector in product([-3, 2], repeat=3)
                     if norm_numerator(vector) == 60]
    assert len(heavy_pattern) == 4
    assert sorted(set(sum(vector) for vector in heavy_pattern)) == [-4, 6]
    lower_bound = 49 * Fraction(2, 5) - 8 * Fraction(3, 5) - 6 * Fraction(4, 5)
    assert lower_bound == 10
    remaining = [item for item in configuration[1] if item[18] <= 1]
    assert len(remaining) == 6
    assert all(33 <= item[0] <= 38 and item[3] >= 18 for item in remaining)
    joint_one_bound = []
    for item in remaining:
        heavy, double = item[8], item[18]
        bound = Fraction(3 * item[0] - 2 * item[3] - 7 * double - 36, 5)
        assert bound == 3 + heavy + 2 * double and bound > 0
        joint_one_bound.append([heavy, double, int(bound)])
    cross_alphabet = []
    for squared_norm, residue in [
        (Fraction(13, 10), 4), (Fraction(14, 5), 4),
        (Fraction(6, 5), 2), (Fraction(17, 10), 2),
    ]:
        values = [a for a in range(-15, 16)
                  if a % 5 == residue and Fraction(a * a, 25) <= Fraction(4, 5) * squared_norm]
        cross_alphabet.append(values)
    assert cross_alphabet == [[-1, 4], [-6, -1, 4], [-3, 2], [-3, 2]]
    double_cross = [pair for pair in product([-6, -1, 4], repeat=2)
                    if Fraction(4 * pair[0] ** 2 + 2 * pair[0] * pair[1] + 4 * pair[1] ** 2, 75)
                    <= Fraction(14, 5)]
    assert min(sum(pair) for pair in double_cross) == -7
    return {
        "scope": "Exact small pattern and full deletion-count check; conditional projector proof, not a graph construction",
        "input_sha256": {name: hashlib.sha256(raw[name]).hexdigest() for name in filename},
        "integer_spectrum_id": 12,
        "general_source_id": 689,
        "joint_class_count": 3,
        "full_integer_configuration_count": [len(items) for items in configuration],
        "low_cross_numerator_alphabet": [-6, -1, 4],
        "low_three_anchor_norm_numerator_histogram": sorted(histogram.items()),
        "absent_norm_numerator": [65, 90],
        "joint_zero_nonzero_low_pattern": joint_zero_low,
        "joint_zero_heavy_pattern": heavy_pattern,
        "joint_zero_positive_dot_lower_bound": 10,
        "independent_projector_diagonal_reconstruction": True,
        "joint_one_cauchy_cross_numerator_alphabet": cross_alphabet,
        "joint_one_two_anchor_double_minimum_dot_numerator": -7,
        "joint_one_intermediate_integer_configuration": remaining,
        "joint_one_positive_dot_lower_bound_by_h_b": joint_one_bound,
        "excluded_joint_class_index": [0, 1, 2],
        "retained_joint_class_index": [],
        "excluded_integer_spectrum_id": [12],
        "excluded_general_source_id": [689],
        "elapsed_cpu_seconds": time.process_time() - started,
        "limitation": "This independently verifies the projector proof for integer spectrum 12 / source 689 only; it makes no claim about another source.",
    }


if __name__ == "__main__":
    directory = Path(__file__).parent
    result = run(directory)
    directory.joinpath("spectral_rank_one_two_core_projector_audit.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
    print(json.dumps({key: value for key, value in result.items()
                      if key not in {"joint_zero_nonzero_low_pattern", "joint_zero_heavy_pattern",
                                     "joint_one_intermediate_integer_configuration"}}, indent=2))
