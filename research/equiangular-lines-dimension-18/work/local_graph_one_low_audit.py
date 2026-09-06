"""Independent exact audit of the one-low-degree scalar and k=3 certificates.

Uses only Python's standard library.  It does not import the producer, enumerate
graphs or spectra, or claim that the surviving scalar pairs are realizable.
"""

import time

START_CPU = time.process_time()

from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import signal


def expire(signum, frame):
    raise TimeoutError("Independent audit exceeded its 1.9 CPU second limit")


def det_by_elimination(matrix):
    a = [[Fraction(x) for x in row] for row in matrix]
    result = Fraction(1)
    for col in range(len(a)):
        pivot = next((i for i in range(col, len(a)) if a[i][col]), None)
        if pivot is None:
            return Fraction(0)
        if pivot != col:
            a[col], a[pivot] = a[pivot], a[col]
            result = -result
        entry = a[col][col]
        result *= entry
        for i in range(col + 1, len(a)):
            ratio = a[i][col] / entry
            for j in range(col + 1, len(a)):
                a[i][j] -= ratio * a[col][j]
            a[i][col] = Fraction(0)
    return result


def solve_by_reduction(matrix, rhs):
    a = [[Fraction(x) for x in row] + [Fraction(value)]
         for row, value in zip(matrix, rhs)]
    for col in range(len(a)):
        pivot = next(i for i in range(col, len(a)) if a[i][col])
        a[col], a[pivot] = a[pivot], a[col]
        scale = a[col][col]
        a[col] = [x / scale for x in a[col]]
        for i in range(len(a)):
            if i != col:
                multiple = a[i][col]
                a[i] = [x - multiple * y for x, y in zip(a[i], a[col])]
    return [row[-1] for row in a]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def multiply(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(len(b)))
             for j in range(len(b[0]))] for i in range(len(a))]


def characteristic_by_newton(matrix):
    n = len(matrix)
    power = [[int(i == j) for j in range(n)] for i in range(n)]
    power_sum = [None]
    coefficient = [Fraction(1)]
    for degree in range(1, n + 1):
        power = multiply(power, matrix)
        power_sum.append(sum(power[i][i] for i in range(n)))
        coefficient.append(-sum(coefficient[degree - j] * power_sum[j]
                                for j in range(1, degree + 1)) / degree)
    return coefficient


def divide_linear(coefficient, root):
    quotient = [coefficient[0]]
    for value in coefficient[1:-1]:
        quotient.append(value + root * quotient[-1])
    assert coefficient[-1] + root * quotient[-1] == 0
    return quotient


def rational_tree(value):
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, dict):
        return {key: rational_tree(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [rational_tree(item) for item in value]
    return value


def main():
    here = Path(__file__).parent
    producer_path = here / "local_graph_one_low_verify.json"
    producer = json.loads(producer_path.read_text())
    subset = [indices for size in (1, 2, 3)
              for indices in combinations(range(3), size)]
    scalar_table = []
    allowed = []
    for k in range(12):
        for delta in range(12):
            edges_dd = 11 - delta
            edges_ad = 11 - k
            edges_az = 24 - edges_ad
            edges_dz = 11 * 26 - edges_ad - 2 * edges_dd
            twice_edges_zz = 46 * 25 - edges_az - edges_dz
            assert twice_edges_zz % 2 == 0
            edges_zz = twice_edges_zz // 2
            trace = [Fraction(3), Fraction(11 * 4), 46 * Fraction(19, 4)]
            product = [[Fraction(0) for _ in range(3)] for _ in range(3)]
            product[0][0] = trace[0] ** 2
            product[0][1] = product[1][0] = k * 2 ** 2
            product[0][2] = product[2][0] = (
                edges_az * Fraction(-3, 2) ** 2
                + (46 - edges_az) * Fraction(1, 2) ** 2)
            product[1][1] = 11 * 4 ** 2 + 2 * edges_dd * (-2) ** 2
            product[1][2] = product[2][1] = 11 * 46
            product[2][2] = (46 * Fraction(19, 4) ** 2
                + twice_edges_zz * Fraction(-5, 4) ** 2
                + (46 * 45 - twice_edges_zz) * Fraction(3, 4) ** 2)
            centered = [[product[i][j] - trace[i] * trace[j] / 16
                         for j in range(3)] for i in range(3)]
            minors = [det_by_elimination([[centered[i][j] for j in indices]
                                          for i in indices]) for indices in subset]
            class_sum_gram = [[3, 2 * k], [2 * k, 4 * delta]]
            class_sum_determinant = det_by_elimination(class_sum_gram)
            psd = all(value >= 0 for value in minors)
            class_sum_cs = class_sum_determinant >= 0
            odd_pairing_obstruction = delta >= 1
            passed = psd and class_sum_cs and odd_pairing_obstruction
            if passed:
                allowed.append([k, delta])
            scalar_table.append({
                "k": k, "delta": delta,
                "edge_count_DD_DZ_ZZ": [edges_dd, edges_dz, edges_zz],
                "centered_gram": centered, "principal_minor": minors,
                "class_sum_gram_determinant": class_sum_determinant,
                "centered_psd": psd, "class_sum_CS": class_sum_cs,
                "delta_at_least_one": odd_pairing_obstruction,
                "passes": passed,
            })
    assert len(scalar_table) == 144
    assert allowed == producer["centered_table_and_class_sum_allowed_pair"]
    final_pair = [pair for pair in allowed if pair[0] != 3]
    assert len(allowed) == 13 and len(final_pair) == 11
    assert final_pair == producer["allowed_pair_after_theoretical_k3_exclusion"]
    assert {str(k): [d for a, d in final_pair if a == k] for k in range(3)} == (
        producer["allowed_delta_by_k_after_theoretical_k3_exclusion"])

    # Coordinates are in the five orthonormal directions of alpha, beta,
    # gamma_1, gamma_2, gamma_3.  Construct the five core vectors from the roots.
    base = [-1, -1, 1, 1, 1]
    core = [base, [1, 1, 1, 1, 1]]
    for j in range(3):
        core.append([-1, 1] + [-1 if i == j else 1 for i in range(3)])
    core_gram = [[dot(a, b) for b in core] for a in core]
    assert core_gram == [[4 * int(i == j) + 1 for j in range(5)]
                         for i in range(5)]
    assert det_by_elimination(core_gram) == 2304
    # In the next coordinates every y or root is multiplied by sqrt(2).
    y_hat = [row + [1] for row in core]
    alpha_hat = [2, 0, 0, 0, 0, 0]
    beta_hat = [0, 2, 0, 0, 0, 0]
    r_hat = [0, 0, 0, 0, 0, 2]
    gamma_hat = [[y_hat[1][i] - y_hat[j + 2][i] - alpha_hat[i]
                  for i in range(6)] for j in range(3)]
    root_hat = [alpha_hat, beta_hat] + gamma_hat + [r_hat]
    assert [[Fraction(dot(a, b), 2) for b in root_hat] for a in root_hat] == (
        [[2 * int(i == j) for j in range(6)] for i in range(6)])
    q_hat = [y_hat[0][i] + y_hat[1][i] - r_hat[i] for i in range(6)]
    assert q_hat == [sum(row[i] for row in gamma_hat) for i in range(6)]

    size = [11 - 3, 13 + 3] + [26 - (13 + 3)] * 3
    sign_table = [[1, -1, 1, 1, 1], [1, -1, -1, -1, -1]]
    sign_table += [[1, 1] + [-1 if i == j else 1 for i in range(3)]
                   for j in range(3)]
    projection = [solve_by_reduction(core, signs) for signs in sign_table]
    projection_gram = [[dot(a, b) for b in projection] for a in projection]
    assert projection_gram == [[int(i == j) for j in range(5)] for i in range(5)]
    residual_inner_table = [[[Fraction(sign) - projection_gram[i][j]
                              for sign in (-1, 1)]
                             for j in range(5)] for i in range(5)]
    n = sum(size)
    residual_trace = sum(4 * value for value in size)
    # At zero deficit, each class has exactly n_i internal edges.
    square_trace = sum(16 * value + 2 * value * 4 for value in size)
    square_trace += sum(size[i] * size[j] for i in range(5)
                        for j in range(5) if i != j)
    deficit_bound = Fraction(square_trace * 13 - residual_trace ** 2, 8 * 13)
    assert 0 <= deficit_bound < 1
    feasible_rank = [rank for rank in range(1, 14)
                     if residual_trace ** 2 <= rank * square_trace]
    assert feasible_rank == [13]
    rank = feasible_rank[0]
    moment_1 = Fraction(residual_trace - 16 * rank, 2)
    moment_2 = Fraction(square_trace - 32 * residual_trace + 256 * rank, 4)
    assert (n, residual_trace, square_trace, deficit_bound, moment_1, moment_2) == (
        54, 216, 3592, Fraction(5, 13), Fraction(4), Fraction(2))
    assert all((moment_2 / h) ** h < 1 for h in range(3, rank + 1))
    assert all(moment_1 ** 2 > h * moment_2 for h in (1, 2))

    core_frame = [[sum(row[i] * row[j] for row in core)
                   + sum(size[a] * projection[a][i] * projection[a][j]
                         for a in range(5)) for j in range(5)] for i in range(5)]
    full_factor = characteristic_by_newton(core_frame)
    cubic = divide_linear(divide_linear(full_factor, 14), 14)
    assert cubic == [1, -51, 844, -4528]
    # Horner substitution lambda = 2 t + 16, storing ascending coefficients.
    transformed = [Fraction(0)]
    for coefficient in cubic:
        updated = [Fraction(0)] * (len(transformed) + 1)
        for i, value in enumerate(transformed):
            updated[i] += 16 * value
            updated[i + 1] += 2 * value
        updated[0] += coefficient
        transformed = updated
    while transformed[-1] == 0:
        transformed.pop()
    assert transformed == [16, -40, -12, 8]
    assert core_frame == producer["k3_core_frame"]
    assert cubic == producer["k3_core_factor_descending"]
    assert size == producer["k3_five_class_size"]
    assert residual_trace == producer["k3_residual_trace"]
    assert square_trace == producer["k3_residual_square_trace_at_zero_deficit"]
    assert str(deficit_bound) == producer["k3_total_integer_deficit_upper_bound"]
    assert rank == producer["k3_residual_rank"]
    assert str(moment_1) == producer["k3_normalized_eigenvalue_trace"]
    assert str(moment_2) == producer["k3_normalized_eigenvalue_square_trace"]
    assert producer["k3_excluded"] and not producer["whole_a1_branch_closed"]

    result = {
        "scope": "Independent exact small-matrix audit of conditional 730-edge a=1 branch",
        "complete": True, "independent_algorithm": "Fraction Gaussian elimination and Newton trace identities; producer not imported",
        "input_sha256": {path.name: sha256(path.read_bytes()).hexdigest()
                         for path in [producer_path.with_suffix(".py"), producer_path]},
        "audit_script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "table_pair_count": len(scalar_table),
        "principal_minor_index_order": subset,
        "scalar_table": scalar_table,
        "centered_table_and_class_sum_allowed_pair": allowed,
        "allowed_pair_after_theoretical_k3_exclusion": final_pair,
        "delta_positive_hand_argument": "If delta=0, the D residual sum is zero, but its pairing with any Z residual is a sum of eleven signs and cannot be zero.",
        "k3": {
            "core_vector": core, "core_gram": core_gram,
            "six_root_orthogonality_and_q_sum_checked": True,
            "class_size": size, "class_to_core_sign": sign_table,
            "class_projection": projection, "residual_inner_for_Seidel_minus_plus": residual_inner_table,
            "residual_trace": residual_trace, "residual_square_trace_at_zero_deficit": square_trace,
            "integer_total_deficit_upper_bound": deficit_bound,
            "residual_rank": rank, "normalized_trace": moment_1, "normalized_square_trace": moment_2,
            "core_frame": core_frame, "core_characteristic_descending": full_factor,
            "core_cubic_descending": cubic, "substituted_cubic_ascending": transformed,
            "nonzero_normalized_root_count_at_most": 2,
            "normalized_moment_contradiction_checked": True,
            "integrality_hand_audit": {
                "status": "independently verified by hand; not asserted to be a computational integrality test",
                "argument": [
                    "Zero deficit makes every class residual sum zero.",
                    "B is the integer residual Gram matrix, so im(B) is defined over Q.",
                    "B 1=0 and C B=0, where C is the matrix of core projections.",
                    "The integer adjacency matrix A preserves im(B) and acts there as (4 I-B)/2.",
                    "For its eigenvalue mu, t=(lambda-16)/2=-6-mu is an algebraic integer.",
                    "The characteristic polynomial on this rational invariant space is monic integer, so its nonzero constant factor supports the norm argument.",
                ],
            },
        },
        "k3_excluded": True, "whole_a1_branch_closed": False,
        "elapsed_cpu_seconds": time.process_time() - START_CPU,
        "audit_cpu_limit_seconds": 1.9,
        "limitation": "Necessary scalar pairs only; no graph, spectrum, LP, Sage, or k=2 exception classification enumeration.",
    }
    assert result["elapsed_cpu_seconds"] < 1.9
    output = Path(__file__).with_suffix(".json")
    with output.open("x") as stream:
        json.dump(rational_tree(result), stream, indent=2)
        stream.write("\n")
    print(json.dumps({"complete": True, "pair_count": len(scalar_table),
                      "allowed_before_k3": len(allowed), "allowed_after_k3": len(final_pair),
                      "elapsed_cpu_seconds": result["elapsed_cpu_seconds"]}))


if __name__ == "__main__":
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, 1.9)
    try:
        main()
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
