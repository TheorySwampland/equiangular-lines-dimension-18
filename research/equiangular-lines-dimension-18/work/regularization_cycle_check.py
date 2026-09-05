"""Exact local certificates for regularization-cycle.md.

The main nonexistence proof is mathematical. This script verifies its C4
coordinates and exhausts the final two-support obstruction on five coordinates.
"""

from fractions import Fraction as F
from itertools import combinations
import json


def dot(left, right):
    return sum(a * b for a, b in zip(left, right))


def covered_vertex_mask(family, edges):
    covered = 0
    for index, edge in enumerate(edges):
        if family & (1 << index):
            covered |= edge
    return covered


def check_support_obstruction(n):
    edges = [(1 << i) | (1 << j) for i, j in combinations(range(n), 2)]
    full = (1 << n) - 1
    covering_count = 0
    compatible_covering_first_family_count = 0
    for family in range(1 << len(edges)):
        if covered_vertex_mask(family, edges) != full:
            continue
        covering_count += 1
        allowed_second_family = 0
        for index, candidate in enumerate(edges):
            if all(
                (candidate & edge).bit_count() % 2 == 0
                for first_index, edge in enumerate(edges)
                if family & (1 << first_index)
            ):
                allowed_second_family |= 1 << index
        # A second covering family exists exactly when the union of all
        # individually allowed second edges covers every coordinate.
        if covered_vertex_mask(allowed_second_family, edges) == full:
            compatible_covering_first_family_count += 1
    return covering_count, compatible_covering_first_family_count


def main():
    roots = [(1, 1, 0), (-1, 0, 1), (1, -1, 0), (-1, 0, -1)]
    cycle_gram = [[dot(left, right) for right in roots] for left in roots]
    assert cycle_gram == [[2, -1, 0, -1], [-1, 2, -1, 0], [0, -1, 2, -1], [-1, 0, -1, 2]]
    alternating = [F(roots[0][i] - roots[1][i] + roots[2][i] - roots[3][i], 4) for i in range(3)]
    first_axis = [F(roots[0][i] - roots[2][i], 2) for i in range(3)]
    second_axis = [F(roots[1][i] - roots[3][i], 2) for i in range(3)]
    assert [alternating, first_axis, second_axis] == [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    frame = [[sum(root[i] * root[j] for root in roots) for j in range(3)] for i in range(3)]
    assert frame == [[4, 0, 0], [0, 2, 0], [0, 0, 2]]

    coordinate_values = []
    for positive_positions in combinations(range(4), 2):
        cross_inner = [F(1 if i in positive_positions else -1, 2) for i in range(4)]
        assert sum(cross_inner) == 0
        coordinate_values.append(sum(sign * value for sign, value in zip([1, -1, 1, -1], cross_inner)) / 4)
    assert sorted(coordinate_values) == [F(-1, 2), 0, 0, 0, 0, F(1, 2)]
    projection_square = F(5 - 2 * 2, 2)
    assert projection_square == F(1, 2)
    assert projection_square / F(1, 4) == 2

    # Check the -6 spectral projector separately in all four eigenspaces.
    eigenspace_data = [(22, 60, 20, 0), (-8, 0, 20, 0), (2, 0, 0, 0), (-6, 0, 0, 1)]
    for adjacency_eigenvalue, j_value, q_value, expected in eigenspace_data:
        assert F(4 - 2 * adjacency_eigenvalue + j_value - q_value, 16) == expected

    five_cover_count, five_survivors = check_support_obstruction(5)
    four_cover_count, four_survivors = check_support_obstruction(4)
    assert (five_cover_count, five_survivors) == (768, 0)
    assert (four_cover_count, four_survivors) == (41, 3)

    print(json.dumps({
        "scope": "local exact checks; the full argument is in regularization-cycle.md",
        "c4_orthonormal_coordinate_check": "passed",
        "c4_frame_diagonal": [4, 2, 2],
        "balanced_cross_sign_patterns": len(coordinate_values),
        "outer_projection_square": str(projection_square),
        "nonzero_coordinates_per_outer_group": 2,
        "five_coordinate_covering_support_families": five_cover_count,
        "five_coordinate_compatible_covering_pair_exists": bool(five_survivors),
        "four_coordinate_covering_support_families": four_cover_count,
        "four_coordinate_surviving_matching_families": four_survivors,
    }, indent=2))


if __name__ == "__main__":
    main()
