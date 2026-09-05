"""Exact arithmetic checks accompanying independent-spectral.md.

Run with: UV_CACHE_DIR=/tmp/equiangular-uv-cache uv run --no-project python <file>
"""

from fractions import Fraction as F
from math import ceil, floor


def bilinear(left, matrix, right):
    return sum(
        left[i] * matrix[i][j] * right[j]
        for i in range(len(left))
        for j in range(len(right))
    )


def check_projection(signs, pseudoinverse):
    columns = [[F(value, 3) for value in row] for row in signs]
    products = [
        [bilinear(left, pseudoinverse, right) for right in columns]
        for left in columns
    ]
    expected = [[F(i == j, 3) for j in range(3)] for i in range(3)]
    assert products == expected


check_projection(
    [(-1, 1, 1), (1, -1, 1), (1, 1, -1)],
    [[F(3, 4) * (1 + (i == j)) for j in range(3)] for i in range(3)],
)
check_projection(
    [(1, 1, -1, -1), (1, -1, 1, -1), (1, -1, -1, 1)],
    [[F(3, 4) * ((i == j) - F(1, 4)) for j in range(4)] for i in range(4)],
)

n, dimension = 59, 18
assert F(dimension * (n - 1), n - dimension) == F(1044, 41)
assert [k for k in range(3, 11, 2) if 41 * k * k <= 1044] == [3, 5]
assert max(2 * dimension - 2, 28) == 34

trace_h = 5 * n
trace_h2 = n * (25 + n - 1)
assert (trace_h, trace_h2) == (295, 4897)
assert F(trace_h**2, trace_h2) == F(1475, 83)
assert 17 < F(trace_h**2, trace_h2) < 18
trace_lambda = 5 * 41
trace_lambda2 = n * (n - 1) - 25 * 41
assert (trace_lambda, trace_lambda2) == (205, 2397)
assert (trace_lambda**2 - trace_lambda2) // 2 == 19814
assert trace_lambda - 11 * dimension == 7
assert trace_lambda2 - 22 * trace_lambda + 121 * dimension == 65
variance = F(trace_lambda2) - F(trace_lambda**2, dimension)
assert variance == F(1121, 18)
assert (dimension - 1) * 1121 == 19057
assert 65**18 < 18**18 * 2**34

vertices = 58
trace_c = 12 * vertices
base_trace_c2 = vertices * 12**2 + vertices * (vertices - 1) * 2**2
assert (trace_c, base_trace_c2) == (696, 21576)
lower_edges = ceil((F(trace_c**2, 17) - base_trace_c2) / 10)
upper_edges = floor(F(10 * vertices + 2 * vertices**2, 10))
assert (lower_edges, upper_edges) == (692, 730)

print("PASS: both pillar projection identities (exact rational arithmetic)")
print("PASS: angle, rank, spectral moment, and forced eigenvalue constants")
print("PASS: every normalized 58-vertex graph has 692 <= edges <= 730")
