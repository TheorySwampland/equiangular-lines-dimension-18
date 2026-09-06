#!/usr/bin/env python3
"""Source 7 only: exact indefinite pair table and a complete support exclusion."""

from fractions import Fraction as F
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from math import isqrt
from pathlib import Path
import json
import time


WORK = Path(__file__).resolve().parent
INPUT_HASH = {
    "spectral_pair_deletion.py": "121b65754b13670cb42b457a6067483e9dffb4c173c172589513f08f3c87a82a",
    "spectral_pair_deletion.json": "39c0a5122e773bf3b347cdbd18673000a44c51b190806ecf754bcbeea7fe8dc3",
    "spectral_pair_deletion.md": "7ecad6b4ba81cb8a199559a0bbfe4a6452f78763da360fd5b597306ac2fd5c5a",
    "spectral_pair_deletion_audit.md": "800813951f0cb6b2216ba590421d0b1f4ddc742d9ba1ec4a61337f356632c260",
    "spectral_pair_projection.py": "edcc4128c78de6a77bccec6c39d78396594ed69b39e215484009cefb18f944cf",
    "spectral_pair_projection.json": "090a8274bb72d48a8039b624c16d91e7c0e00db03d38aee5f1e0c4431690ac6f",
    "spectral_pair_projection.md": "acdd2a4322b593af35c9cc6e91ffff80743894f84c8abaf545286741bf60989b",
    "spectral_pair_projection_audit.md": "581d9af0145a2fc6aceb8c9a740416506b4ada8f0730f8a078e05f41ea6b2985",
    "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    "spectral_deletion_resume.json": "77ad87bd6809693f91f754a3a455770f83249b7af32d629fcb116ba0edb26c08",
    "spectral_deletion_resume_audit.json": "19ca5c36ca395a6cbac05497c84d02b6ddd23a6cc5c32917d831bf60ef654797",
    "spectral_deletion_resume_record/9a798503ff8b8446c05700e8843e5934cc0b34c977d513add9b55847ba7a01d2.json": "fb6c19efdd11aeaf6d19f80acce517948d21f888838cde69ecfbcb331ca9a2d0",
    "spectral_low_rank_projection_screen_record/source-7.json": "98aa40b1d66132b93cbbb29b204f3d72126a93c851a9642d84cc61fa2c94231e",
}


def quadratic_mul(left, right):
    a, b = left
    c, d = right
    return a * c + 17 * b * d, a * d + b * c


def evaluate_quadratic(coefficient):
    value = F(0), F(0)
    for entry in coefficient:
        a, b = quadratic_mul(value, (F(5, 4), F(1, 4)))
        value = a + entry, b
    return value


def rational_sqrt(value):
    if value < 0:
        return None
    a, b = isqrt(value.numerator), isqrt(value.denominator)
    return F(a, b) if a * a == value.numerator and b * b == value.denominator else None


def pair_evidence(left, right):
    a, b = quadratic_mul(left, right)
    u, v = F(1024, 17) * a, F(1024, 17) * b
    norm = u * u - 17 * v * v
    assert u >= 0 and norm >= 0
    root = rational_sqrt(norm)
    allowed = set()
    if root is not None:
        for squared in [2 * u + 2 * root, 2 * u - 2 * root]:
            entry = rational_sqrt(squared)
            if entry is not None and entry.denominator == 1 and entry.numerator % 2:
                allowed.add(int(entry))
    return {"u": u, "v": v, "norm": norm,
            "absolute_odd_integer_entry": sorted(allowed),
            "safe_squared_upper_bound": 4 * u}


def maximal_cliques(adjacency):
    size = len(adjacency)
    neighbor = [sum(1 << j for j in range(size) if i != j and adjacency[i][j]) for i in range(size)]
    result = []

    def visit(chosen, pending, excluded):
        if pending == 0 and excluded == 0:
            result.append([i for i in range(size) if chosen >> i & 1])
            return
        while pending:
            bit = pending & -pending
            vertex = bit.bit_length() - 1
            visit(chosen | bit, pending & neighbor[vertex], excluded & neighbor[vertex])
            pending ^= bit
            excluded |= bit

    visit(0, (1 << size) - 1, 0)
    return sorted(result)


def main():
    started = time.process_time()
    for name, digest in INPUT_HASH.items():
        assert sha256((WORK / name).read_bytes()).hexdigest() == digest, name
    spec = spec_from_file_location("frozen_pair_arithmetic", WORK / "spectral_pair_deletion.py")
    arithmetic = module_from_spec(spec)
    spec.loader.exec_module(arithmetic)  # Only pure arithmetic functions; no main routine.
    mul, power, divide, add, pack = arithmetic.mul, arithmetic.power, arithmetic.divide, arithmetic.add, arithmetic.pack
    manifest = json.loads((WORK / "spectral_deletion_resume.json").read_text())
    selected = next(row for row in manifest["candidate"] if row["source_id"] == [7])
    assert selected["configuration_status"] == "rationally feasible"
    record_name = selected["record_file"]
    record = json.loads((WORK / record_name).read_text())
    audit = json.loads((WORK / "spectral_deletion_resume_audit.json").read_text())
    audited = next(row for row in audit["candidate"] if row["source_id"] == [7])
    assert audited["record_sha256"] == INPUT_HASH[record_name]
    source = json.loads((WORK / "spectral_general_enum.json").read_text())
    assert source["complete"]
    assert len([row for row in source["polynomial"] if row["coefficient"] == record["F_coefficient"]]) == 1
    factors = [([F(8), F(1)], 41), ([F(1), F(1)], 5),
               ([F(0), F(1)], 5), ([F(-1), F(1)], 6),
               ([F(1, 2), F(-5, 2), F(1)], 1)]
    source_f = [F(2)]
    for factor, multiplicity in factors[1:]:
        source_f = mul(source_f, power(factor, multiplicity - (factor == [F(0), F(1)])))
    assert list(reversed(source_f)) == record["F_coefficient"]
    squarefree = [F(1)]
    for factor, _ in factors:
        squarefree = mul(squarefree, factor)
    assert list(reversed(squarefree)) == [F(x) for x in record["squarefree"]]
    target = [F(0)]
    for factor, multiplicity in factors:
        quotient, remainder = divide(squarefree, factor)
        assert not any(remainder)
        derivative = [i * factor[i] for i in range(1, len(factor))]
        target = add(target, [multiplicity * x for x in mul(quotient, derivative)])
    assert list(reversed(target)) == record["target"]
    deck = record["deck"]
    assert record["complete"] and record["deck_size"] == len(deck) == 16

    p = [F(1)]
    for root in [-5, 9, 11, 13]:
        p = mul(p, [F(-root), F(1)])
    _, p_remainder = divide(p, [F(178), F(-27), F(1)])
    assert p_remainder == [-4477, 389]
    assert (1549**2 - 17 * 389**2) // 4 == -43264
    assert all(int(p[i]) % 2 == x for i, x in enumerate([1, 0, 0, 0, 1]))
    values = [evaluate_quadratic(row) for row in deck]
    evidence = [[pair_evidence(left, right) for right in values] for left in values]
    adjacency = [[bool(entry["absolute_odd_integer_entry"]) for entry in row] for row in evidence]
    cliques = maximal_cliques(adjacency)
    expected_cliques = [[0, 1, 4, 5, 9, 10, 15], [2], [3], [6], [7], [8], [11], [12], [13], [14]]
    assert cliques == expected_cliques
    p_diagonal = [64 * value[1] for value in values]
    assert all(x.denominator == 1 and x.numerator % 2 for x in p_diagonal)
    assert all(abs(p_diagonal[i]) in evidence[i][i]["absolute_odd_integer_entry"] for i in range(16))
    assert any(p_diagonal[i] * p_diagonal[j] < 0 and adjacency[i][j]
               for i in range(16) for j in range(16))  # No PSD bound was imposed on P.

    prior = json.loads((WORK / "spectral_low_rank_projection_screen_record/source-7.json").read_text())["candidate"]
    assert not prior["excluded"]
    assert prior["deletion_index_after_feasible_joint_class_union"] == cliques[0]
    # All actual configurations require n4=20 already before the pair restriction.
    constant = [row[-1] for row in deck]
    assert constant == [0, 0, 0, 0, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    assert record["target"][-1] == -20
    assert all(4 not in clique for clique in cliques[1:])

    def affine_count(a, b, c):
        out = [0] * 16
        out[0], out[1], out[15] = a, b, c
        out[4] = 20
        out[5] = 31 - 3 * a - 2 * b + 3 * c
        out[9] = 7 + 7 * a + 3 * b - 5 * c
        out[10] = 1 - 5 * a - 2 * b + c
        return out

    for parameters in [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)]:
        count = affine_count(*parameters)
        assert [sum(count[i] * deck[i][j] for i in range(16)) for j in range(6)] == record["target"]
    # n10>=0 and n9>=0 imply 18*a+7*b<=12. For integer nonnegative
    # parameters this forces a=0,b=0 or1; total count gives 0<=c<=39.
    integer_counts = []
    parameters = []
    for b in range(2):
        for c in range(40):
            count = affine_count(0, b, c)
            if all(x >= 0 for x in count):
                integer_counts.append(count)
                parameters.append([0, b, c])
    assert parameters == [[0, 0, 0], [0, 0, 1], [0, 1, 1], [0, 1, 2]]
    assert all(sum(count) == 59 for count in integer_counts)
    for count in integer_counts:
        assert [sum(count[i] * deck[i][j] for i in range(16)) for j in range(6)] == record["target"]

    # Projector support exclusion: this does not depend on the pair table or counts.
    g_prime_zero = squarefree[1]
    assert g_prime_zero == -4
    e11 = [F(row[-1], g_prime_zero) for row in deck]
    assert e11[4] == F(1, 4) and all(x == 0 for i, x in enumerate(e11) if i != 4)
    support = 20
    root_multiplicity = 5
    assert support * e11[4] == root_multiplicity
    negative_multiplicity = 41 - (59 - support)
    exact_trace = support * (support - 1)
    lower_trace = negative_multiplicity * 25 + root_multiplicity * 121
    assert (negative_multiplicity, exact_trace, lower_trace) == (2, 380, 655)

    for name, digest in INPUT_HASH.items():
        assert sha256((WORK / name).read_bytes()).hexdigest() == digest, name
    elapsed = time.process_time() - started
    assert elapsed < 10
    result = {
        "complete": True, "assessment_complete": True, "scope": "Source ID 7 only, full parent coverage",
        "selected_source_id": [7], "completed_source_id": [7], "pending_source_id": [],
        "excluded_source_id": [7], "whole_parent_exclusion": True,
        "input_sha256": INPUT_HASH, "implementation_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "source_id": 7, "spectrum_key": record["spectrum_key"], "ordinary_record_file": record_name,
        "F_coefficient_descending": record["F_coefficient"], "repeated_root_multiplicity": [[-5, 41], [9, 5], [11, 5], [13, 6]],
        "simple_quadratic_descending": [1, -27, 178], "discriminant": 17,
        "P_coefficient_ascending": p, "P_remainder_mod_Q_ascending": p_remainder,
        "P_simple_eigenvalue_product": -43264, "P_signature": [1, 1], "P_is_positive_or_negative_semidefinite": False,
        "P_mod_two": "J", "used_P_diagonal_product_as_Cauchy_bound": False,
        "deletion_index_base": 0, "deck": deck, "target": record["target"],
        "quadratic_type_evaluation": values, "P_diagonal_by_type": p_diagonal,
        "pair_evidence": evidence, "pair_table_complete": True, "ordered_type_pair_count": 256,
        "maximal_compatible_type_clique": cliques, "maximal_clique_count": len(cliques),
        "configuration_support_union": cliques[0], "same_support_as_prior_rank_two_screen": True,
        "linear_count_parameter_type": [0, 1, 15],
        "linear_count_base": affine_count(0, 0, 0),
        "linear_count_direction": [[x - y for x, y in zip(affine_count(*p), affine_count(0, 0, 0))]
                                   for p in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]],
        "integer_parameter_bound": "a,b,c>=0; n10,n9>=0 imply 18*a+7*b<=12; c<=39",
        "integer_parameter": parameters, "integer_count": integer_counts, "integer_count_complete": True,
        "exclusion": {
            "uses_pair_compatibility": False, "uses_specific_integer_configuration": False,
            "uses_rank_one_assumption": False, "constant_coefficient_by_type": constant,
            "target_constant_coefficient": -20, "forced_nonzero_projection_type": 4,
            "forced_support_size": support, "supported_eigenvalue": 11, "projector_rank": root_multiplicity,
            "squarefree_t_derivative_at_zero": g_prime_zero, "squarefree_x_derivative_at_eleven": 32 * g_prime_zero,
            "projector_diagonal_by_type": e11, "retained_minus_five_multiplicity": negative_multiplicity,
            "exact_Seidel_squared_trace": exact_trace, "forced_squared_trace_lower_bound": lower_trace,
            "strict_contradiction_margin": lower_trace - exact_trace,
        },
        "elapsed_cpu_seconds": elapsed, "large_graph_enumerations": 0,
        "deletion_decks_reenumerated": 0, "linear_programs_solved": 0,
        "limitation": "Only source 7 is assessed; no claim about source 13, 334, or the global existence question",
    }
    (WORK / "spectral_pair_next.json").write_text(json.dumps(pack(result), ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"complete": True, "excluded_source_id": [7], "ordered_pair_count": 256,
                      "maximal_clique_count": len(cliques), "integer_count": len(integer_counts),
                      "squared_trace": exact_trace, "forced_lower_bound": lower_trace,
                      "elapsed_cpu_seconds": elapsed}, indent=2))


if __name__ == "__main__":
    main()
