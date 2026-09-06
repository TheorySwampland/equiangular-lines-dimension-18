"""Exact low-rank square-class screen of one twelve-type example only."""

import time

STARTED_CPU = time.process_time()

from fractions import Fraction
import hashlib
import json
from pathlib import Path

from sage.all import QQ, PolynomialRing, factor

from upper_spectrum import phase_one


def quadratic_diagonal_data(minimal, quadratic, denominator, deck, variable):
    degree = int(minimal.degree()) - 1
    trace_parameter = -quadratic[1]
    determinant_parameter = quadratic[0]
    inverse_derivative = minimal.derivative().inverse_mod(quadratic)

    def field_trace(poly):
        reduced = poly % quadratic
        return 2 * reduced[0] + trace_parameter * reduced[1]

    weights_a = []
    weights_b = []
    for power in range(degree, -1, -1):
        basis = 2 ** degree * ((variable - 11) / 2) ** power
        weights_a.append(denominator * field_trace(basis * inverse_derivative))
        weights_b.append(denominator * field_trace(variable * basis * inverse_derivative))
    rows = []
    for index, poly in enumerate(deck):
        a = sum(QQ(value) * weight for value, weight in zip(poly, weights_a))
        b = sum(QQ(value) * weight for value, weight in zip(poly, weights_b))
        assert a.denominator() == b.denominator() == 1
        a, b = int(a), int(b)
        c = int(trace_parameter) * a * b - b * b - int(determinant_parameter) * a * a
        assert 0 <= a <= denominator and c >= 0
        assert (a == 0) == (c == 0)
        if a == 0:
            assert b == 0
        square_class = 1
        if c:
            for prime, exponent in factor(c):
                if exponent % 2:
                    square_class *= int(prime)
        else:
            square_class = 0
        rows.append({"deletion_index": index, "A": a, "B": b,
                     "C": c, "squarefree_class": square_class})
    return {
        "A_coefficient_functional_descending": [str(value) for value in weights_a],
        "B_coefficient_functional_descending": [str(value) for value in weights_b],
        "diagonal": rows,
    }


def main():
    work = Path(__file__).parent
    profile_name = "spectral_low_rank_projection_profile.json"
    profile_raw = (work / profile_name).read_bytes()
    profile = json.loads(profile_raw)
    assert profile["classification_complete"] and profile["quadratic_projector_profile_complete"]
    row = next(candidate for candidate in profile["candidate"] if candidate["source_id"] == 9)
    assert row["deletion_deck_size"] == 12
    projection = next(item for item in row["quadratic_projection"] if item["projection_rank"] == 2)
    record_raw = (work / row["ordinary_record_file"]).read_bytes()
    record_hash = hashlib.sha256(record_raw).hexdigest()
    assert record_hash == row["ordinary_record_sha256"]
    record = json.loads(record_raw)
    assert record["complete"] and record["configuration"]["status"] == "rationally feasible"
    ring = PolynomialRing(QQ, "x")
    x = ring.gen()
    minimal = ring(list(reversed(row["minimal_polynomial_descending"])))
    quadratic = ring(list(reversed(projection["quadratic_descending"])))
    denominator = projection["denominator_N"]
    polynomial = ring(list(reversed(projection["integer_projector_polynomial_descending"])))
    assert polynomial % quadratic == denominator
    assert polynomial % (minimal // quadratic) == 0
    assert (polynomial * polynomial - denominator * polynomial) % minimal == 0
    diagonal_data = quadratic_diagonal_data(minimal, quadratic, denominator, record["deck"], x)
    classes = sorted({entry["squarefree_class"] for entry in diagonal_data["diagonal"]} - {0})
    zero = [entry["deletion_index"] for entry in diagonal_data["diagonal"] if entry["A"] == 0]
    branch = []
    for square_class in classes:
        indices = [entry["deletion_index"] for entry in diagonal_data["diagonal"]
                   if entry["squarefree_class"] in (0, square_class)]
        if denominator % square_class:
            branch.append({"squarefree_class": square_class,
                           "allowed_deletion_index": indices,
                           "excluded_by_trace_divisibility": True,
                           "configuration": None, "excluded": True})
            continue
        configuration = phase_one([record["deck"][i] for i in indices],
                                  [Fraction(value) for value in record["target"]])
        if configuration["status"] == "rationally feasible":
            configuration["witness"] = [[indices[i], value] for i, value in configuration["witness"]]
        branch.append({"squarefree_class": square_class,
                       "allowed_deletion_index": indices,
                       "excluded_by_trace_divisibility": False,
                       "configuration": configuration,
                       "excluded": configuration["status"] != "rationally feasible"})
    result = {
        "scope": "One cheap instance of the necessary rank-two Gram-area square-class condition; no other parent is screened",
        "source_id": 9,
        "assessment_complete": True,
        "profile_file": profile_name,
        "profile_sha256": hashlib.sha256(profile_raw).hexdigest(),
        "ordinary_record_file": row["ordinary_record_file"],
        "ordinary_record_sha256": record_hash,
        "quadratic_descending": projection["quadratic_descending"],
        "denominator_N": denominator,
        "integer_projector_polynomial_descending": projection["integer_projector_polynomial_descending"],
        "projection_rank": 2,
        "deletion_deck_size": len(record["deck"]),
        **diagonal_data,
        "positive_squarefree_class": classes,
        "zero_projection_deletion_index": zero,
        "branch": branch,
        "excluded": all(item["excluded"] for item in branch),
        "elapsed_cpu_seconds_including_import": time.process_time() - STARTED_CPU,
        "uses_signed_partition_condition": False,
        "limitation": "Only this one spectrum is tested. A surviving branch would not establish integer counts, compatible off-diagonal entries, or a Seidel matrix.",
    }
    (work / "spectral_low_rank_projection_example.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
