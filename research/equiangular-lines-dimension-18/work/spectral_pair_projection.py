#!/usr/bin/env python3
"""Exact projector support certificate excluding the single source spectrum 9."""

from fractions import Fraction as F
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import json
import time


WORK = Path(__file__).resolve().parent
PAIR_HASH = {
    "spectral_pair_deletion.py": "121b65754b13670cb42b457a6067483e9dffb4c173c172589513f08f3c87a82a",
    "spectral_pair_deletion.json": "39c0a5122e773bf3b347cdbd18673000a44c51b190806ecf754bcbeea7fe8dc3",
    "spectral_pair_deletion.md": "7ecad6b4ba81cb8a199559a0bbfe4a6452f78763da360fd5b597306ac2fd5c5a",
    "spectral_pair_deletion_audit.md": "800813951f0cb6b2216ba590421d0b1f4ddc742d9ba1ec4a61337f356632c260",
}


def evaluate(poly, value):
    out = F(0)
    for coefficient in reversed(poly):
        out = out * value + coefficient
    return out


def main():
    started = time.process_time()
    for name, digest in PAIR_HASH.items():
        assert sha256((WORK / name).read_bytes()).hexdigest() == digest, name
    pair = json.loads((WORK / "spectral_pair_deletion.json").read_text())
    spec = spec_from_file_location("frozen_pair_arithmetic", WORK / "spectral_pair_deletion.py")
    arithmetic = module_from_spec(spec)
    spec.loader.exec_module(arithmetic)  # Its main routine is not called.
    mul, divide, pack = arithmetic.mul, arithmetic.divide, arithmetic.pack
    input_hash = dict(PAIR_HASH)
    input_hash.update(pair["input_sha256"])
    input_hash[pair["record_file"]] = pair["record_sha256"]
    for name, digest in input_hash.items():
        assert sha256((WORK / name).read_bytes()).hexdigest() == digest, name
    record = json.loads((WORK / pair["record_file"]).read_text())
    assert pair["source_id"] == 9
    count = pair["unique_compatible_integer_count"]
    assert count == [0, 0, 0, 0, 30, 1, 0, 0, 0, 28, 0, 0]
    assert sum(count) == 59
    assert [sum(count[i] * record["deck"][i][j] for i in range(12))
            for j in range(6)] == record["target"]
    assert pair["repeated_root_multiplicity"] == [[-5, 41], [9, 3], [11, 5], [13, 8]]

    m = [F(1)]
    for root in [-5, 9, 11, 13]:
        m = mul(m, [F(-root), F(1)])
    m = mul(m, [F(82), F(-19), F(1)])
    derivative = [index * m[index] for index in range(1, len(m))]
    projector = []
    for root, multiplicity in [[9, 3], [11, 5], [13, 8]]:
        numerator, remainder = divide(m, [F(-root), F(1)])
        assert not any(remainder)
        denominator = evaluate(derivative, root)
        assert denominator == evaluate(numerator, root)
        diagonal = [32 * evaluate([F(value) for value in reversed(row)], F(root - 11, 2))
                    / denominator for row in record["deck"]]
        assert all(value >= 0 for value in diagonal)
        assert sum(count[i] * diagonal[i] for i in range(12)) == multiplicity
        assert evaluate(numerator, F(0)) % 2 == evaluate(numerator, F(1)) % 2 == 0
        projector.append({
            "eigenvalue": root, "rank": multiplicity,
            "isolating_numerator_ascending": numerator, "isolating_denominator": denominator,
            "minimum_integer_coefficient_scale": abs(denominator),
            "matrix_integer_scale_from_Seidel_mod_two": abs(denominator) / 2,
            "diagonal_by_deletion_type": diagonal,
            "used_type_diagonal": [[i, count[i], diagonal[i]] for i in range(12) if count[i]],
            "support_size": sum(count[i] for i in range(12) if diagonal[i]),
        })
    assert projector[0]["isolating_denominator"] == -896
    assert projector[1]["isolating_denominator"] == 384
    assert projector[0]["used_type_diagonal"] == [[4, 30, 0], [5, 1, 0], [9, 28, F(3, 28)]]
    assert projector[1]["used_type_diagonal"] == [[4, 30, F(1, 6)], [5, 1, 0], [9, 28, 0]]

    # The exclusion only needs E_11's support and the original -5 multiplicity.
    support_size = projector[1]["support_size"]
    removed_size = 59 - support_size
    negative_multiplicity = 41 - removed_size
    positive_multiplicity = 5
    exact_squared_trace = support_size * (support_size - 1)
    forced_squared_trace = 25 * negative_multiplicity + 121 * positive_multiplicity
    assert (support_size, removed_size, negative_multiplicity) == (30, 29, 12)
    assert (exact_squared_trace, forced_squared_trace) == (870, 905)
    assert forced_squared_trace - exact_squared_trace == 35

    # Auxiliary 3-dimensional integral Gram scale, independent of the contradiction.
    # After switching the singleton row positive and deleting it, the negative
    # adjacency matrix has quotient [[12,14],[15,9]] on class constants.
    adjacency_q = [F(-102), F(-21), F(1)]
    local_isolator = adjacency_q
    for root in [2, -6, -7]:
        local_isolator = mul(local_isolator, [F(-root), F(1)])
    local_denominator = evaluate(local_isolator, F(-5))
    assert local_denominator == -392
    assert all(evaluate(local_isolator, F(root)) == 0 for root in [2, -6, -7])
    assert 7 * 392 - 3 * 896 == 56
    assert 56 * F(3, 28) == 6
    local_trace = 40 * 2 + 3 * (-5) + 5 * (-6) + 8 * (-7) + 21
    local_square_trace = 40 * 4 + 3 * 25 + 5 * 36 + 8 * 49 + 21**2 + 204
    assert local_trace == 0 and local_square_trace == 1452 == 2 * 726

    for name, digest in input_hash.items():
        assert sha256((WORK / name).read_bytes()).hexdigest() == digest, name
    elapsed = time.process_time() - started
    assert elapsed < 10
    result = {
        "complete": True,
        "scope": "Source 9 only, using the previously audited complete pair-compatible count",
        "source_id": 9, "excluded_source_id": [9], "input_sha256": input_hash,
        "implementation_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "deletion_type_index_base": 0, "unique_deletion_type_count": count,
        "squarefree_x_coefficient_ascending": m, "projector": projector,
        "exclusion": {
            "supported_eigenvalue": 11, "supported_eigenspace_dimension": 5,
            "support_deletion_type": [4], "principal_order": support_size,
            "deleted_coordinates": removed_size,
            "retained_negative_eigenvalue": -5, "retained_negative_multiplicity_lower_bound": negative_multiplicity,
            "exact_Seidel_squared_trace": exact_squared_trace,
            "forced_squared_trace_lower_bound": forced_squared_trace,
            "strict_contradiction_margin": forced_squared_trace - exact_squared_trace,
            "uses_rank_one_assumption": False,
            "uses_pair_quotient_geometry": False,
        },
        "rank_three_auxiliary": {
            "eigenvalue": 9, "rank": 3, "support_type": 9, "support_size": 28,
            "local_adjacency_quotient": [[12, 14], [15, 9]],
            "local_quotient_characteristic_ascending": adjacency_q,
            "local_orthogonal_complement_spectrum": [[2, 40], [-5, 3], [-6, 5], [-7, 8]],
            "local_isolating_polynomial_ascending": local_isolator,
            "local_isolating_denominator": local_denominator,
            "combined_integer_scale": 56, "bezout_coefficient_for_392_896": [7, -3],
            "positive_diagonal": 6, "off_diagonal_integer_values_allowed_by_Cauchy": list(range(-6, 7)),
            "generated_lattice_even": True,
            "necessary_divisor_of_any_integer_scale": 28,
            "scale_28_proved_sufficient": False,
            "distinct_projected_vectors_proved": False,
            "used_for_exclusion": False,
        },
        "elapsed_cpu_seconds": elapsed,
        "graph_enumerations": 0, "deletion_decks_reenumerated": 0, "linear_programs_solved": 0,
        "limitation": "One previously surviving spectrum is excluded; no conclusion for other spectra or the global existence question",
    }
    (WORK / "spectral_pair_projection.json").write_text(json.dumps(pack(result), ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"complete": True, "excluded_source_id": [9],
                      "squared_trace": exact_squared_trace, "lower_bound": forced_squared_trace,
                      "rank_three_integer_scale": 56, "elapsed_cpu_seconds": elapsed}, indent=2))


if __name__ == "__main__":
    main()
