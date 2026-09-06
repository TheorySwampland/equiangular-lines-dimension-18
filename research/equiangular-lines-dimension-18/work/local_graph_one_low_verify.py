"""Exact small tables for the conditional 730-edge, one-low-degree branch."""

import time

STARTED_CPU = time.process_time()

from fractions import Fraction as Q
from itertools import combinations
import json
from pathlib import Path
import signal


def expire(signum, frame):
    raise TimeoutError("Eight-second small-table CPU limit reached")


def determinant(matrix):
    if len(matrix) == 1:
        return matrix[0][0]
    return sum((-1) ** j * matrix[0][j] * determinant([
        row[:j] + row[j + 1:] for row in matrix[1:]])
        for j in range(len(matrix)))


def all_principal_minors(matrix):
    return [determinant([[matrix[i][j] for j in index] for i in index])
            for size in range(1, len(matrix) + 1)
            for index in combinations(range(len(matrix)), size)]


def centered_gram(k, delta):
    # Order: u u^T, D frame, Z frame; all act in a 16-dimensional space.
    m_d = 11 - delta
    m_dz = 11 * 26 - (11 - k) - 2 * m_d
    m_z = (46 * 25 - (13 + k) - m_dz) // 2
    assert m_dz == 253 + k + 2 * delta and m_z == 442 - k - delta
    trace = [Q(3), Q(44), Q(437, 2)]
    product = [
        [Q(9), Q(4 * k), Q(33 - k, 4) + Q(9 * (13 + k), 4)],
        [Q(4 * k), Q(11 * 16 + 8 * m_d), Q(11 * 46)],
        [Q(33 - k, 4) + Q(9 * (13 + k), 4), Q(11 * 46),
         46 * Q(19, 4) ** 2 + 2 * m_z * Q(5, 4) ** 2
         + (46 * 45 - 2 * m_z) * Q(3, 4) ** 2],
    ]
    result = [[product[i][j] - trace[i] * trace[j] / 16
               for j in range(3)] for i in range(3)]
    expected = [
        [Q(135, 16), 4 * k - Q(33, 4), 2 * k - Q(111, 32)],
        [4 * k - Q(33, 4), 143 - 8 * delta, -Q(759, 8)],
        [2 * k - Q(111, 32), -Q(759, 8), Q(6551, 64) - 2 * k - 2 * delta],
    ]
    assert result == expected
    return result


def main():
    pre_k3 = []
    final = []
    checked = 0
    for k in range(12):
        for delta in range(12):
            gram = centered_gram(k, delta)
            checked += 1
            valid = all(value >= 0 for value in all_principal_minors(gram))
            valid = valid and k * k <= 3 * delta
            # The 11-point D residual graph cannot have zero class sum:
            # its pairings with any Z residual are eleven signs.
            valid = valid and delta >= 1
            if valid:
                pre_k3.append([k, delta])
                if k <= 2:
                    final.append([k, delta])
    by_k = {str(k): [delta for value, delta in final if value == k] for k in range(3)}
    size = [8, 16, 10, 10, 10]
    count = sum(size)
    trace = 4 * count
    square_at_zero_deficit = 24 * count + count ** 2 - sum(n * n for n in size)
    deficit_bound = (square_at_zero_deficit - Q(trace * trace, 13)) / 8
    assert count == 54 and trace == 216 and square_at_zero_deficit == 3592
    assert deficit_bound == Q(5, 13)
    assert 12 * square_at_zero_deficit < trace * trace <= 13 * square_at_zero_deficit
    normalized_trace = Q(trace - 16 * 13, 2)
    normalized_square = Q(square_at_zero_deficit - 32 * trace + 256 * 13, 4)
    assert normalized_trace == 4 and normalized_square == 2
    assert normalized_trace ** 2 > normalized_square ** 2
    core = [
        [-1, -1, 1, 1, 1],
        [1, 1, 1, 1, 1],
        [-1, 1, -1, 1, 1],
        [-1, 1, 1, -1, 1],
        [-1, 1, 1, 1, -1],
    ]
    assert [[sum(a * b for a, b in zip(v, w)) for w in core] for v in core] == [
        [5 if i == j else 1 for j in range(5)] for i in range(5)]
    kernel = [[sum(v[i] * v[j] for v in core) + (size[i] if i == j else 0)
               for j in range(5)] for i in range(5)]
    sign = [-1, 1, 1, 1, 1]
    assert kernel == [[sign[i] * sign[j] + ([12, 20, 14, 14, 14][i] if i == j else 0)
                       for j in range(5)] for i in range(5)]
    reduced = [[13, -1, -3], [-1, 21, 3], [-1, 1, 17]]
    trace_reduced = sum(reduced[i][i] for i in range(3))
    minor_sum = sum(determinant([[reduced[i][j] for j in index] for i in index])
                    for index in combinations(range(3), 2))
    assert [trace_reduced, minor_sum, determinant(reduced)] == [51, 844, 4528]
    result = {
        "scope": "Conditional 730-edge local graph with exactly one degree-24 vertex; small scalar and projection tables only",
        "complete": True, "table_pair_count": checked,
        "parameter_k_definition": "Number of degree-26 vertices not adjacent to the unique degree-24 vertex",
        "parameter_delta_definition": "Eleven minus the edge count of the degree-26 induced graph",
        "centered_table_and_class_sum_allowed_pair": pre_k3,
        "allowed_pair_after_theoretical_k3_exclusion": final,
        "allowed_delta_by_k_after_theoretical_k3_exclusion": by_k,
        "k3_five_class_size": size,
        "k3_residual_trace": trace, "k3_residual_square_trace_at_zero_deficit": square_at_zero_deficit,
        "k3_total_integer_deficit_upper_bound": str(deficit_bound),
        "k3_residual_rank": 13,
        "k3_normalized_eigenvalue_trace": str(normalized_trace),
        "k3_normalized_eigenvalue_square_trace": str(normalized_square),
        "k3_core_frame": kernel,
        "k3_core_factor_descending": [1, -51, 844, -4528],
        "proof_obligation_checked_in_note": "The normalized residual eigenvalues are a complete conjugacy-stable set of real algebraic integers because the integer adjacency matrix preserves im(B) over Q; integrality is not inferred merely by dividing the frame spectrum by two",
        "k3_excluded": True, "whole_a1_branch_closed": False,
        "elapsed_cpu_seconds": time.process_time() - STARTED_CPU,
        "budget_cpu_seconds": 10,
        "limitation": "The scalar table is necessary only. It does not construct a graph, exhaust graph realizations, exclude k=0,1,2, or force a 730-edge base.",
    }
    with Path(__file__).with_suffix(".json").open("x") as stream:
        stream.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, 8)
    try:
        main()
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
