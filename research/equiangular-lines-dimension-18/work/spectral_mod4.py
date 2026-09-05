"""Read-only exact mod-4 certificate and general spectral-polynomial filter.

Without input paths, run finite independent matrix checks. With paths, filter
their polynomial lists; --self-check also runs the finite matrix checks.
"""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import random


def multiply_polynomial(left, right):
    """Multiply ascending coefficient arrays over the integers."""
    result = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return result


def norm_obstruction(ascending, sign=1):
    """Return failed powers for F = sign*h^2 + 2*t*g^2 modulo 4."""
    odd = [k for k in range(1, len(ascending), 2) if ascending[k] % 2]
    h = [ascending[2 * i] % 2 for i in range((len(ascending) + 1) // 2)]
    square = multiply_polynomial(h, h)
    even = [
        k for k in range(0, len(ascending), 2)
        if (ascending[k] - sign * square[k]) % 4
    ]
    return odd, even


def determinant(matrix):
    """Exact integer determinant by fraction-free elimination."""
    if not matrix:
        return 1
    a = [row[:] for row in matrix]
    n = len(a)
    sign = 1
    previous = 1
    for k in range(n - 1):
        if a[k][k] == 0:
            replacement = next((i for i in range(k + 1, n) if a[i][k]), None)
            if replacement is None:
                return 0
            a[k], a[replacement] = a[replacement], a[k]
            sign = -sign
        pivot = a[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                numerator = pivot * a[i][j] - a[i][k] * a[k][j]
                assert numerator % previous == 0
                a[i][j] = numerator // previous
            a[i][k] = 0
        previous = pivot
    return sign * a[-1][-1]


def pfaffian(matrix):
    """Exact Pfaffian by expansion along the first row."""
    n = len(matrix)
    if n == 0:
        return 1
    total = 0
    for j in range(1, n):
        if matrix[0][j] == 0:
            continue
        remaining = [i for i in range(1, n) if i != j]
        minor = [[matrix[i][k] for k in remaining] for i in remaining]
        total += (-1) ** (j + 1) * matrix[0][j] * pfaffian(minor)
    return total


def skew_upper(matrix):
    n = len(matrix)
    return [
        [matrix[i][j] if i < j else -matrix[j][i] if i > j else 0 for j in range(n)]
        for i in range(n)
    ]


def matrix_product(left, right):
    columns = list(zip(*right))
    return [[sum(a * b for a, b in zip(row, column)) for column in columns] for row in left]


def characteristic_and_adjugate_sum(adjacency):
    """Return descending coefficients of det(tI+A) and 1^T adj(tI+A) 1.

    Newton identities use exact matrix traces; the adjugate polynomial uses
    the finite initial segment of the formal resolvent expansion.
    """
    n = len(adjacency)
    power = [[int(i == j) for j in range(n)] for i in range(n)]
    trace = [n]
    for _ in range(n):
        power = matrix_product(power, adjacency)
        trace.append(sum(power[i][i] for i in range(n)))
    coefficient = [1]
    for k in range(1, n + 1):
        numerator = -sum(
            coefficient[k - i] * (-1) ** i * trace[i] for i in range(1, k + 1)
        )
        assert numerator % k == 0
        coefficient.append(numerator // k)
    vector = [1] * n
    walk = []
    for _ in range(n):
        walk.append(sum(vector))
        vector = [sum(a * b for a, b in zip(row, vector)) for row in adjacency]
    adjugate_sum = [
        sum(coefficient[j - k] * (-1) ** k * walk[k] for k in range(j + 1))
        for j in range(n)
    ]
    return coefficient, adjugate_sum


def evaluate(descending, value):
    result = 0
    for coefficient in descending:
        result = result * value + coefficient
    return result


def check_graph(adjacency):
    n = len(adjacency)
    p, r = characteristic_and_adjugate_sum(adjacency)
    q = [2] + [2 * p[i] - r[i - 1] for i in range(1, n + 1)]
    sign = (-1) ** ((n + 1) // 2)
    assert norm_obstruction(q[::-1], sign) == ([], [])
    for t in range(n + 1):
        b = [[adjacency[i][j] + t * int(i == j) for j in range(n)] for i in range(n)]
        k = [
            [b[i][j] - b[i][-1] - b[-1][j] + b[-1][-1] for j in range(n - 1)]
            for i in range(n - 1)
        ]
        assert determinant(b) == evaluate(p, t)
        det_k = determinant(k)
        assert det_k == evaluate(r, t)
        assert all(k[i][i] % 2 == 0 for i in range(n - 1))
        pf = pfaffian(skew_upper(k))
        assert (det_k - (-1) ** ((n - 1) // 2) * pf * pf) % 4 == 0


def graph_from_mask(n, mask):
    adjacency = [[0] * n for _ in range(n)]
    bit = 0
    for i in range(n):
        for j in range(i + 1, n):
            adjacency[i][j] = adjacency[j][i] = (mask >> bit) & 1
            bit += 1
    return adjacency


def verify_certificate():
    graph_count = {}
    for n in (1, 3, 5):
        count = 1 << (n * (n - 1) // 2)
        for mask in range(count):
            check_graph(graph_from_mask(n, mask))
        graph_count[n] = count
    generator = random.Random(590417)
    for _ in range(100):
        check_graph(graph_from_mask(7, generator.getrandbits(21)))
    graph_count[7] = 100
    matrix_count = 0
    for n in (2, 4, 6, 8):
        for _ in range(64):
            k = [[0] * n for _ in range(n)]
            for i in range(n):
                k[i][i] = 2 * generator.randint(-4, 4)
                for j in range(i + 1, n):
                    k[i][j] = k[j][i] = generator.randint(-4, 4)
            skew = skew_upper(k)
            pf = pfaffian(skew)
            assert determinant(skew) == pf * pf
            assert (determinant(k) - (-1) ** (n // 2) * pf * pf) % 4 == 0
            matrix_count += 1
    assert (-1) ** ((59 + 1) // 2) == 1
    unique = [1, 2]
    for _ in range(10):
        unique = multiply_polynomial(unique, [-1, 1])
    for _ in range(6):
        unique = multiply_polynomial(unique, [1, 1])
    assert norm_obstruction(unique) == ([], [])
    failed = [0, -2, 1, 2]
    for _ in range(9):
        failed = multiply_polynomial(failed, [-1, 1])
    for _ in range(5):
        failed = multiply_polynomial(failed, [1, 1])
    assert norm_obstruction(failed) == ([], [2, 6, 10, 14])
    return {
        "certificate": "passed",
        "arithmetic": "exact integer only",
        "graph_checked_by_order": graph_count,
        "order_7_selection": "100 samples from random.Random(590417)",
        "arbitrary_even_diagonal_matrix_checked": matrix_count,
        "nonzero_constant_candidate": "retained",
        "example_rejected_even_power": [2, 6, 10, 14],
    }


def filter_artifact(path, summary_only=False):
    raw = path.read_bytes()
    artifact = json.loads(raw)
    entries = artifact["polynomial"]
    retained = []
    retained_source_id = []
    rejection = Counter()
    for index, entry in enumerate(entries):
        coefficient = entry["coefficient"]
        if (len(coefficient) != 18 or coefficient[:3] != [2, -7, -4]
                or any(type(value) is not int for value in coefficient)):
            raise ValueError(f"Invalid degree-17 F coefficient array at row {index} in {path}")
        odd, even = norm_obstruction(coefficient[::-1])
        if odd or even:
            rejection["odd_coefficient" if odd else "even_coefficient_modulo_4"] += 1
        else:
            retained.append(index)
            if "id" in entry:
                retained_source_id.append({"source_index_0_based": index, "id": entry["id"]})
    result = {
        "source": str(path),
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "source_declares_complete": artifact.get("complete"),
        "polynomial_checked": len(entries),
        "retained_count": len(retained),
        "rejected_count": len(entries) - len(retained),
        "rejection_count_by_reason": dict(rejection),
        "scope_limit": "real-rootedness, realizability, and enumeration completeness not certified",
    }
    if not summary_only:
        result["retained_index_0_based"] = retained
        if retained_source_id:
            result["retained_source_id"] = retained_source_id
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("enumeration_json", nargs="*", type=Path)
    parser.add_argument("--self-check", action="store_true")
    parser.add_argument("--summary-only", action="store_true")
    args = parser.parse_args()
    result = {}
    if args.self_check or not args.enumeration_json:
        result["finite_certificate"] = verify_certificate()
    if args.enumeration_json:
        result["filter"] = [filter_artifact(path, args.summary_only) for path in args.enumeration_json]
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
