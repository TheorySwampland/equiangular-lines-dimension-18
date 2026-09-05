"""Read-only exact moment-matrix assessment of a saved spectral frontier.

No enumeration, mutation of a checkpoint, dependency download, or floating
point arithmetic is performed.
"""

import argparse
import ast
from collections import Counter
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path


def multiply(left, right):
    answer = [0] * (len(left) + len(right) - 1)
    for i, first in enumerate(left):
        for j, second in enumerate(right):
            answer[i + j] += first * second
    return answer


def power_sum(prefix, degree):
    coefficient = [1] + [
        value * 2 ** (index - 1) for index, value in enumerate(prefix) if index
    ]
    result = [degree]
    for order in range(1, len(coefficient)):
        result.append(
            -order * coefficient[order]
            - sum(coefficient[index] * result[order - index] for index in range(1, order))
        )
    return result


def positive_semidefinite(matrix):
    matrix = [[Q(value) for value in row] for row in matrix]
    for index in range(len(matrix)):
        if matrix[index][index] < 0:
            return False
        if not matrix[index][index]:
            if any(matrix[index][other] for other in range(index + 1, len(matrix))):
                return False
        else:
            for row in range(index + 1, len(matrix)):
                for column in range(index + 1, len(matrix)):
                    matrix[row][column] -= (
                        matrix[row][index] * matrix[index][column] / matrix[index][index]
                    )
    return True


def moment_test(prefix, degree):
    moment = power_sum(prefix, degree)
    length = len(prefix) - 1
    size = length // 2 + 1
    hankel = [[moment[i + j] for j in range(size)] for i in range(size)]
    hankel_result = positive_semidefinite(hankel)
    if length < 2:
        return hankel_result, True
    bound_constant = (degree - 1) * moment[2] - moment[1] ** 2
    localized = [
        [
            bound_constant * moment[i + j]
            + 2 * moment[1] * moment[i + j + 1]
            - degree * moment[i + j + 2]
            for j in range(size - 1)
        ]
        for i in range(size - 1)
    ]
    return hankel_result, positive_semidefinite(localized)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "artifact", nargs="?", type=Path,
        default=Path(__file__).with_name("spectral_general_strong.partial.json"),
    )
    args = parser.parse_args()
    raw = args.artifact.read_bytes()
    artifact = json.loads(raw)
    # Extract only the already audited pure-Python modular predicate. This
    # neither imports Sage nor starts the enumerator.
    source = ast.parse(Path(__file__).with_name("spectral_general_factor_enum.py").read_text())
    function = next(
        item for item in source.body
        if isinstance(item, ast.FunctionDef) and item.name == "modular_prefix"
    )
    namespace = {}
    exec(compile(ast.Module(body=[function], type_ignores=[]), "<modular-prefix>", "exec"), namespace)
    modular = namespace["modular_prefix"]
    count = Counter()
    by_degree = {}
    examples = []
    for case_index, prefix in artifact["frontier"]:
        case = artifact["case"][case_index]
        degree = case["degree"]
        length = len(prefix) - 1
        multiplier = [1]
        for _ in range(case["plus_one"]):
            multiplier = multiply(multiplier, [1, -1])
        for _ in range(case["minus_one"]):
            multiplier = multiply(multiplier, [1, 1])
        multiplier += [0] * case["zero"]
        known = {
            index: sum(
                prefix[item] * multiplier[index - item]
                for item in range(min(index, length) + 1)
                if index - item < len(multiplier)
            )
            for index in range(18 if length == degree else length + 1)
        }
        known.update({index: 0 for index in range(18 - case["zero"], 18)})
        old_result = modular(known)
        hankel, localized = moment_test(prefix, degree)
        if not old_result:
            label = "old_modular_reject"
        elif not hankel:
            label = "new_H_reject"
        elif not localized:
            label = "new_G_reject"
        else:
            label = "survives"
        count[label] += 1
        by_degree.setdefault(length, Counter())[label] += 1
        if old_result and not (hankel and localized) and len(examples) < 3:
            examples.append({
                "case": case_index, "prefix": prefix, "D": degree,
                "H": hankel, "G": localized, "u": power_sum(prefix, degree),
            })
    for entry in artifact["polynomial"]:
        prefix = entry["residual_coefficient"]
        assert moment_test(prefix, len(prefix) - 1) == (True, True)
    print(json.dumps({
        "artifact_sha256": hashlib.sha256(raw).hexdigest(),
        "artifact_declares_complete": artifact["complete"],
        "frontier_count": len(artifact["frontier"]),
        "count": dict(count),
        "by_prefix_degree": {key: dict(value) for key, value in sorted(by_degree.items())},
        "new_rejection_example": examples,
        "all_emitted_H_G_pass": len(artifact["polynomial"]),
        "scope": "read-only prefix assessment; no search nodes expanded",
    }, indent=2))


if __name__ == "__main__":
    main()
