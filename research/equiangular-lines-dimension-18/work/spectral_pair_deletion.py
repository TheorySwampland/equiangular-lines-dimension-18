#!/usr/bin/env python3
"""Exact, bounded Jacobi pair compatibility and geometry for source ID 9."""

from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import isqrt
from pathlib import Path
import json
import time


WORK = Path(__file__).resolve().parent
INPUT_HASH = {
    "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    "spectral_deletion_resume.json": "77ad87bd6809693f91f754a3a455770f83249b7af32d629fcb116ba0edb26c08",
    "spectral_deletion_resume_audit.json": "19ca5c36ca395a6cbac05497c84d02b6ddd23a6cc5c32917d831bf60ef654797",
}
RECORD_HASH = "161c300cfd591263af203b8237b7585e541ac4926e9f10f8cf250fedff5ed8bb"


def pack(value):
    if isinstance(value, F):
        return int(value) if value.denominator == 1 else str(value)
    if isinstance(value, (list, tuple)):
        return [pack(entry) for entry in value]
    if isinstance(value, dict):
        return {key: pack(entry) for key, entry in value.items()}
    return value


def read_frozen(name, digest):
    raw = (WORK / name).read_bytes()
    assert sha256(raw).hexdigest() == digest, name
    return json.loads(raw)


def trim(poly):
    while len(poly) > 1 and poly[-1] == 0:
        poly.pop()
    return poly


def add(left, right):
    out = [F(0)] * max(len(left), len(right))
    for poly in [left, right]:
        for index, value in enumerate(poly):
            out[index] += value
    return trim(out)


def mul(left, right):
    out = [F(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            out[i + j] += a * b
    return trim(out)


def power(poly, exponent):
    out = [F(1)]
    for _ in range(exponent):
        out = mul(out, poly)
    return out


def divide(poly, divisor):
    remainder = list(poly)
    quotient = [F(0)] * max(1, len(poly) - len(divisor) + 1)
    while len(remainder) >= len(divisor) and any(remainder):
        degree = len(remainder) - len(divisor)
        coefficient = remainder[-1] / divisor[-1]
        quotient[degree] = coefficient
        for index, value in enumerate(divisor):
            remainder[index + degree] -= coefficient * value
        trim(remainder)
    return trim(quotient), trim(remainder)


def quadratic_mul(left, right):
    a, b = left
    c, d = right
    return a * c + 33 * b * d, a * d + b * c


def evaluate_type(coefficient):
    value = F(0), F(0)
    for entry in coefficient:
        a, b = quadratic_mul(value, (F(-3, 4), F(1, 4)))
        value = a + entry, b
    return value


def rational_sqrt(value):
    if value < 0:
        return None
    a, b = isqrt(value.numerator), isqrt(value.denominator)
    if a * a == value.numerator and b * b == value.denominator:
        return F(a, b)
    return None


def pair_evidence(left, right):
    a, b = quadratic_mul(left, right)
    u, v = F(1024, 33) * a, F(1024, 33) * b
    norm = u * u - 33 * v * v
    root = rational_sqrt(norm)
    allowed = set()
    if root is not None:
        for squared in [2 * u + 2 * root, 2 * u - 2 * root]:
            entry = rational_sqrt(squared)
            if entry is not None and entry.denominator == 1 and entry.numerator % 2:
                allowed.add(int(entry))
    return {"u": u, "v": v, "norm": norm,
            "absolute_odd_integer_entry": sorted(allowed)}


def matrix_mul(left, right):
    return [[sum(a * b for a, b in zip(row, column))
             for column in zip(*right)] for row in left]


def transpose(matrix):
    return [list(row) for row in zip(*matrix)]


def determinant_three(matrix):
    a, b, c = matrix[0]
    d, e, f = matrix[1]
    g, h, i = matrix[2]
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)


def main():
    started = time.process_time()
    source = read_frozen("spectral_general_enum.json", INPUT_HASH["spectral_general_enum.json"])
    manifest = read_frozen("spectral_deletion_resume.json", INPUT_HASH["spectral_deletion_resume.json"])
    audit = read_frozen("spectral_deletion_resume_audit.json", INPUT_HASH["spectral_deletion_resume_audit.json"])
    assert source["complete"] and manifest["admissible_deletion_complete"]
    assert len(manifest["rationally_feasible_source_id"]) == 642
    selected = next(row for row in manifest["candidate"] if row["source_id"] == [9])
    assert selected["configuration_status"] == "rationally feasible"
    record_name = selected["record_file"]
    record = read_frozen(record_name, RECORD_HASH)
    audited = next(row for row in audit["candidate"] if row["source_id"] == [9])
    assert audited["record_sha256"] == RECORD_HASH
    matching = [row for row in source["polynomial"]
                if row["coefficient"] == record["F_coefficient"]]
    assert len(matching) == 1

    # Ascending coefficients; construct the defining factorization independently.
    factors = [([F(8), F(1)], 41), ([F(1), F(1)], 3),
               ([F(0), F(1)], 5), ([F(-1), F(1)], 8),
               ([F(-3, 2), F(3, 2), F(1)], 1)]
    source_f = [F(2)]
    for factor, exponent in factors[1:]:
        source_f = mul(source_f, power(factor, exponent - (factor == [F(0), F(1)])))
    assert list(reversed(source_f)) == record["F_coefficient"]
    squarefree = [F(1)]
    for factor, _ in factors:
        squarefree = mul(squarefree, factor)
    assert list(reversed(squarefree)) == [F(entry) for entry in record["squarefree"]]
    target = [F(0)]
    for factor, multiplicity in factors:
        quotient, remainder = divide(squarefree, factor)
        assert not any(remainder)
        derivative = [index * factor[index] for index in range(1, len(factor))]
        target = add(target, [multiplicity * entry for entry in mul(quotient, derivative)])
    assert list(reversed(target)) == record["target"]
    deck = record["deck"]
    assert record["deck_size"] == len(deck) == 12
    old_count = [F(0)] * len(deck)
    for index, amount in record["configuration"]["witness"]:
        old_count[index] = F(amount)
    assert [sum(old_count[i] * deck[i][j] for i in range(12))
            for j in range(6)] == record["target"]

    values = [evaluate_type(coefficient) for coefficient in deck]
    evidence = [[pair_evidence(left, right) for right in values] for left in values]
    adjacency = [[bool(entry["absolute_odd_integer_entry"]) for entry in row] for row in evidence]
    maximal = []
    for mask in range(1, 1 << 12):
        vertices = [i for i in range(12) if mask >> i & 1]
        if not all(adjacency[i][j] for i in vertices for j in vertices if i < j):
            continue
        if any(all(adjacency[i][j] for i in vertices) for j in range(12) if j not in vertices):
            continue
        maximal.append(vertices)
    assert maximal == [[1], [2], [3], [6], [7], [8], [0, 4, 5, 9], [10], [11]]
    old_forbidden = [[i, j] for i in range(12) for j in range(i + 1, 12)
                     if old_count[i] and old_count[j] and not adjacency[i][j]]
    assert old_forbidden == [[4, 8], [8, 9]]
    # Singleton supports fail already at the constant coefficient: 59*h(0) != 60.
    assert all(59 * deck[clique[0]][-1] != 60 for clique in maximal if len(clique) == 1)
    # In {0,4,5,9}, constant and quadratic coefficients give n0+n4=30,2*n0+n4=30.
    forced = [0] * 12
    forced[4], forced[5], forced[9] = 30, 1, 28
    assert [sum(forced[i] * deck[i][j] for i in range(12)) for j in range(6)] == record["target"]
    for amounts in product(range(60), repeat=2):
        n0, n4 = amounts
        if n0 + n4 == 30 and 2 * n0 + n4 == 30:
            assert (n0, n4) == (0, 30)

    # P(x) = (x+5)(x-9)(x-11)(x-13), Q(x)=x^2-19x+82.
    polynomial_p = [F(1)]
    for root in [-5, 9, 11, 13]:
        polynomial_p = mul(polynomial_p, [F(-root), F(1)])
    _, remainder = divide(polynomial_p, [F(82), F(-19), F(1)])
    assert remainder == [-1597, 125]
    assert 819 * 819 > 125 * 125 * 33  # Both eigenvalues of -P(S) are positive.
    diagonal = [64 * value[1] for value in values]
    assert all(entry.denominator == 1 and entry.numerator % 2 for entry in diagonal)
    representatives = [[1, 0], [3, -2], [0, 1]]
    basis_gram = [[17, 11], [11, 9]]
    gram = matrix_mul(matrix_mul(representatives, basis_gram), transpose(representatives))
    assert gram == [[17, 29, 11], [29, 57, 15], [11, 15, 9]]
    assert determinant_three(gram) == 0
    wrong_sign = [row[:] for row in gram]
    wrong_sign[0][1] = wrong_sign[1][0] = -29
    assert determinant_three(wrong_sign) == -19140
    selected_type = [4, 5, 9]
    assert [-diagonal[i] for i in selected_type] == [17, 57, 9]
    for i, first in enumerate(selected_type):
        for j, second in enumerate(selected_type):
            assert evidence[first][second]["absolute_odd_integer_entry"] == [gram[i][j]]
    count = [30, 1, 28]
    covariance = [[sum(count[k] * representatives[k][i] * representatives[k][j]
                       for k in range(3)) for j in range(2)] for i in range(2)]
    assert covariance == [[39, -6], [-6, 32]]
    gc = matrix_mul(basis_gram, covariance)
    action = [[F((1597 if i == j else 0) - gc[i][j], 125) for j in range(2)] for i in range(2)]
    assert action == [[8, -2], [-3, 11]]
    row_options = []
    for type_index, representative in enumerate(representatives):
        required = matrix_mul([representative], action)[0]
        possibilities = []
        ranges = [range(-size + (j == type_index), size - (j == type_index) + 1, 2)
                  for j, size in enumerate(count)]
        for signed_sum in product(*ranges):
            if matrix_mul([signed_sum], representatives)[0] == required:
                possibilities.append(list(signed_sum))
        row_options.append(possibilities)
    assert row_options == [[[5, 1, 0], [11, -1, -4]], [[30, 0, -28]], [[-6, 1, 13], [0, -1, 9]]]
    quotient = [[5, 1, 0], [30, 0, -28], [0, -1, 9]]
    assert matrix_mul(quotient, representatives) == matrix_mul(representatives, action)
    assert all(count[i] * quotient[i][j] == count[j] * quotient[j][i] for i in range(3) for j in range(3))
    inverse_covariance = [[F(32, 1212), F(6, 1212)], [F(6, 1212), F(39, 1212)]]
    plus_five = [[action[i][j] + (5 if i == j else 0) for j in range(2)] for i in range(2)]
    projected_metric = matrix_mul(plus_five, inverse_covariance)
    assert projected_metric == [[F(1, 3), 0], [0, F(1, 2)]]
    projected = matrix_mul(matrix_mul(representatives, projected_metric), transpose(representatives))
    assert [projected[i][i] for i in range(3)] == [F(1, 3), 5, F(1, 2)]
    assert projected[1] == [1, 5, -1]
    assert sum(m * eigenvalue for eigenvalue, m in [(14, 3), (16, 5), (18, 8)]) == 266
    assert 30 * F(14, 3) + 28 * F(9, 2) == 266

    for name, digest in INPUT_HASH.items():
        assert sha256((WORK / name).read_bytes()).hexdigest() == digest
    assert sha256((WORK / record_name).read_bytes()).hexdigest() == RECORD_HASH
    elapsed = time.process_time() - started
    assert elapsed < 10
    result = {
        "complete": True, "scope": "One complete inexpensive pair-type instance, source ID 9 only",
        "source_id": 9, "source_rational_survivor_count": 642,
        "input_sha256": INPUT_HASH, "record_file": record_name, "record_sha256": RECORD_HASH,
        "implementation_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "new_parent_exclusion": [], "deletion_decks_reenumerated": 0, "linear_programs_solved": 0,
        "simple_factor_x": [1, -19, 82], "quadratic_discriminant": 33,
        "repeated_root_multiplicity": [[-5, 41], [9, 3], [11, 5], [13, 8]],
        "P_coefficient_ascending": polynomial_p, "P_remainder_mod_Q": remainder,
        "deck_index_base": 0, "deck": deck, "target": record["target"],
        "evaluation_in_Q_sqrt33": values, "P_diagonal_by_type": diagonal,
        "pair_evidence": evidence, "maximal_compatible_type_clique": maximal,
        "old_integer_count": old_count, "old_count_forbidden_type_pair": old_forbidden,
        "unique_compatible_integer_count": forced,
        "selected_type": selected_type, "selected_count": count,
        "minus_P_representative_gram": gram, "representative_coordinate": representatives,
        "coordinate_metric": basis_gram, "coordinate_covariance": covariance,
        "S_coordinate_action": action, "signed_row_sum_option": row_options,
        "forced_Seidel_quotient": quotient,
        "Q_projection_H_metric": projected_metric, "Q_projection_H_representative_gram": projected,
        "residual_gram_rank": 16, "residual_positive_spectrum": [[14, 3], [16, 5], [18, 8]],
        "residual_zero_type": 5, "residual_type_count": [[4, 30], [9, 28]],
        "residual_squared_norm": [[4, F(14, 3)], [9, F(9, 2)]],
        "negative_graph_block_degree": [[12, 0, 14], [0, 0, 28], [15, 1, 9]],
        "elapsed_cpu_seconds": elapsed,
        "limitation": "Necessary type compatibility and block geometry; no Seidel realization or nonexistence conclusion",
    }
    (WORK / "spectral_pair_deletion.json").write_text(json.dumps(pack(result), ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"complete": True, "source_id": 9, "new_parent_exclusion": [],
                      "unique_count": forced, "forced_Seidel_quotient": quotient,
                      "elapsed_cpu_seconds": elapsed}, indent=2))


if __name__ == "__main__":
    main()
