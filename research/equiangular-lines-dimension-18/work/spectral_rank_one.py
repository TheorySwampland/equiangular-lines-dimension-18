"""Exact square-class configuration test for 12 integral 59-order spectra.

Inputs and production deletion records are read-only. Every infeasible
configuration is accompanied by a rationally verified integer Farkas vector.
"""

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from math import prod
from pathlib import Path
import time

from upper_spectrum import multiply_linear, phase_one


def squarefree_part(value):
    assert value > 0
    result = 1
    divisor = 2
    while divisor * divisor <= value:
        odd = False
        while value % divisor == 0:
            value //= divisor
            odd = not odd
        if odd:
            result *= divisor
        divisor += 1
    return result * value


def evaluate(coefficient, point):
    value = Fraction(0)
    for item in coefficient:
        value = value * point + item
    return value


def normalized_spectrum(spectrum):
    coefficient = [Fraction(2)]
    for value, multiplicity in sorted(spectrum.items()):
        if value == -5:
            continue
        for _ in range(multiplicity):
            coefficient = multiply_linear(coefficient, Fraction(value - 11, 2))
    assert coefficient[-1] == 0
    assert all(value.denominator == 1 for value in coefficient)
    return tuple(int(value) for value in coefficient[:-1])


def assess(row):
    spectrum = {int(value): multiplicity for value, multiplicity in row["spectrum"].items()}
    roots = sorted(spectrum)
    degree = len(roots) - 1
    simple = sorted((value for value in roots if spectrum[value] == 1),
                    key=lambda value: (value % 2, value))
    assert len([value for value in roots if value % 2 == 0]) == 1
    assert spectrum[simple[0]] == 1 and simple[0] % 2 == 0
    deck = row["deletion_deck"]
    target = [Fraction(value) for value in row["derivative_target"]]
    root_data = []
    groups = [(tuple(range(len(deck))), [])]
    for eigenvalue in simple:
        derivative = prod(eigenvalue - value for value in roots if value != eigenvalue)
        sign = 1 if derivative > 0 else -1
        diagonal = [sign * 2 ** degree * evaluate(poly, Fraction(eigenvalue - 11, 2))
                    for poly in deck]
        assert all(value.denominator == 1 and value >= 0 for value in diagonal)
        diagonal = [int(value) for value in diagonal]
        classes = [squarefree_part(value) if value else 0 for value in diagonal]
        trace = abs(derivative)
        if eigenvalue % 2 == 0:
            assert all(value % 2 == 1 for value in diagonal)
        class_status = []
        admissible = set()
        for square_class in sorted(set(classes) - {0}):
            reason = None
            if trace % square_class:
                reason = "square class does not divide the rank-one trace"
            elif eigenvalue % 2 == 0 and trace // square_class < 59:
                reason = "59 nonzero odd integer squares exceed the available norm"
            elif eigenvalue % 2 == 0 and trace // square_class % 8 != 59 % 8:
                reason = "the norm is not a sum of 59 odd squares modulo eight"
            else:
                admissible.add(square_class)
            class_status.append({"squarefree_class": square_class, "discard_reason": reason})
        root_data.append({
            "eigenvalue": eigenvalue,
            "minimal_polynomial_derivative": derivative,
            "positive_rank_one_trace": trace,
            "diagonal": diagonal,
            "squarefree_class": classes,
            "class_status": class_status,
        })
        following = []
        for indices, signature in groups:
            # A class absent from all positive entries of this subdeck cannot
            # occur: the corresponding rank-one projector has trace one.
            present = {classes[index] for index in indices} & admissible
            for square_class in sorted(present):
                allowed = tuple(index for index in indices if classes[index] in (0, square_class))
                following.append((allowed, signature + [square_class]))
        groups = following
    configuration = []
    for indices, signature in groups:
        result = phase_one([deck[index] for index in indices], target)
        if result["status"] == "rationally feasible":
            result["witness"] = [[indices[index], value] for index, value in result["witness"]]
        configuration.append({"squarefree_class_by_simple_eigenvalue": signature,
                              "allowed_deletion_index": list(indices),
                              "configuration": result})
    feasible = [index for index, entry in enumerate(configuration)
                if entry["configuration"]["status"] == "rationally feasible"]
    return {
        "integer_spectrum_id": row["id"],
        "spectrum": row["spectrum"],
        "deletion_deck_size": len(deck),
        "simple_eigenvalue": simple,
        "root": root_data,
        "joint_class_count": len(configuration),
        "joint_class": configuration,
        "rationally_feasible_joint_class_index": feasible,
        "excluded": not feasible,
    }


def main():
    directory = Path(__file__).parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=directory / "spectral_rank_one.json")
    args = parser.parse_args()
    started = time.process_time()
    deletion_snapshot = "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594.json"
    names = ["upper_integer_spectrum.json", "integer_spectrum_filter.json",
             "spectral_general_enum.json", deletion_snapshot]
    raw = {name: (directory / name).read_bytes() for name in names}
    inputs = {name: json.loads(content) for name, content in raw.items()}
    source = inputs["spectral_general_enum.json"]
    assert source["complete"] and source["polynomial_count"] == 1718
    lookup = {tuple(entry["coefficient"]): index
              for index, entry in enumerate(source["polynomial"], 1)}
    remaining = inputs["integer_spectrum_filter.json"]["remaining_id"]
    assert remaining == [1, 3, 6, 8, 12, 14, 17, 18, 24, 26, 27, 28]
    deletion = inputs[deletion_snapshot]
    assert deletion["completed_unique_count"] == 594
    assert deletion["source_sha256"] == hashlib.sha256(raw["spectral_general_enum.json"]).hexdigest()
    answer = []
    for row in inputs["upper_integer_spectrum.json"]["candidate"]:
        if row["id"] not in remaining:
            continue
        result = assess(row)
        spectrum = {int(value): count for value, count in row["spectrum"].items()}
        result["general_source_id"] = lookup[normalized_spectrum(spectrum)]
        result["already_excluded_by_deletion_snapshot"] = result["general_source_id"] in deletion["excluded_source_id"]
        answer.append(result)
    result = {
        "scope": "Complete rational configuration assessment of every joint simple-eigenvalue square-class branch of the twelve previously retained integral 59-order spectra",
        "input_sha256": {name: hashlib.sha256(content).hexdigest() for name, content in raw.items()},
        "assessed_integer_spectrum_id": remaining,
        "assessment_complete": True,
        "deletion_baseline_completed_count": 594,
        "deletion_baseline_rationally_feasible_count": len(deletion["rationally_feasible_source_id"]),
        "excluded_integer_spectrum_id": [entry["integer_spectrum_id"] for entry in answer if entry["excluded"]],
        "excluded_general_source_id": [entry["general_source_id"] for entry in answer if entry["excluded"]],
        "retained_integer_spectrum_id": [entry["integer_spectrum_id"] for entry in answer if not entry["excluded"]],
        "candidate": answer,
        "elapsed_cpu_seconds": time.process_time() - started,
        "limitation": "Retained class configurations are necessary rational count solutions, not Seidel realizations; no deletion type is assumed realizable",
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "candidate"}, indent=2))
    for entry in answer:
        print(entry["integer_spectrum_id"], "classes", entry["joint_class_count"], "feasible",
              len(entry["rationally_feasible_joint_class_index"]),
              "fractional witnesses", sum(any(Fraction(value).denominator != 1
                                               for _, value in group["configuration"].get("witness", []))
                                            for group in entry["joint_class"]))


if __name__ == "__main__":
    main()
