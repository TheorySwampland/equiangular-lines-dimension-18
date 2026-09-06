"""Check only the seven frozen halfspin types and their signed 4+3 partition."""

import resource

resource.setrlimit(resource.RLIMIT_CPU, (1, 1))

import itertools
import json
from fractions import Fraction as Q
from pathlib import Path


def main():
    path = Path(__file__)
    source = path.with_name("local_graph_three_double_k3.json")
    frozen = json.loads(source.read_text())
    gram = [[Q(x) for x in row] for row in frozen["root_basis_gram"]]
    coordinates = [
        [Q(x) for x in row["projection_basis_coordinates"]]
        for row in frozen["profiles"]
    ]
    # Coordinates are affine projections p; original projections are sqrt(2)p.
    # Orthogonal coordinate order: a1,...,a6,b1,b2,b3.
    basis = [
        [0, 0, -1, -1, 0, 0, 0, 0, 0],  # f0
        [0, 0, 0, 0, 0, 0, 0, 1, 1],    # f1
        [0, 0, 0, 0, 0, 0, 0, 1, -1],   # f2
        [1, 1, 0, 0, 0, 0, 0, 0, 0],    # f3
        [1, 0, 0, -1, 0, 0, 0, 0, 0],   # c1
        [0, 0, 0, 0, 0, 0, -1, 1, 0],   # c3
        [0, 0, 0, 0, 1, 1, 0, 0, 0],    # q
        [-1, 0, 0, 0, -1, 0, 0, 0, 0],  # delta_H
        [0, -1, -1, 0, 0, 0, 0, 0, 0],  # delta_M
    ]
    assert gram == [
        [sum(x * y for x, y in zip(u, v)) for v in basis] for u in basis
    ]
    points = [
        [sum(row[j] * basis[j][i] for j in range(9)) for i in range(9)]
        for row in coordinates
    ]
    edges = {
        0: (1, 6), 2: (2, 6), 4: (2, 5), 9: (3, 6),
        11: (4, 6), 13: (4, 5), 15: (1, 4),
    }
    for profile, edge in edges.items():
        expected = [Q(1, 2) - int(i in edge) for i in range(1, 7)] + [Q(0)] * 3
        assert points[profile] == expected
    for profile, coordinate in {1: 4, 3: 3, 10: 2, 12: 1, 14: 5, 16: 6}.items():
        assert points[profile] == [Q(i == coordinate - 1) for i in range(9)]
    assert all(points[profile][:6] == [0] * 6 for profile in (5, 6, 7, 8))

    ids = tuple(edges)
    doubled_gram = [
        [2 * sum(x * y for x, y in zip(points[i], points[j])) for j in ids]
        for i in ids
    ]
    for i, row in enumerate(doubled_gram):
        for j, value in enumerate(row):
            assert value == Q(frozen["projection_gram"][ids[i]][ids[j]])
            expected = 3 if i == j else 2 * len(set(edges[ids[i]]) & set(edges[ids[j]])) - 1
            assert value == expected
    integer_gram = [[int(x) for x in row] for row in doubled_gram]
    group_checks = 0
    complement_checks = 0
    admissible_four = []
    partitions = []
    for group in itertools.combinations(range(7), 4):
        complement = tuple(i for i in range(7) if i not in group)
        for tail in itertools.product((1, -1), repeat=3):
            group_checks += 1
            signs = (1,) + tail
            if not all(
                signs[i] * signs[j] * integer_gram[group[i]][group[j]] == -1
                for i, j in itertools.combinations(range(4), 2)
            ):
                continue
            assert all(
                sum(signs[i] * points[ids[group[i]]][j] for i in range(4)) == 0
                for j in range(9)
            )
            admissible_four.append({"ids": [ids[i] for i in group], "signs": signs})
            for complement_tail in itertools.product((1, -1), repeat=2):
                complement_checks += 1
                complement_signs = (1,) + complement_tail
                if all(
                    complement_signs[i] * complement_signs[j]
                    * integer_gram[complement[i]][complement[j]] == -1
                    for i, j in itertools.combinations(range(3), 2)
                ):
                    partitions.append({
                        "four_ids": [ids[i] for i in group],
                        "four_signs": signs,
                        "three_ids": [ids[i] for i in complement],
                        "three_signs": complement_signs,
                    })
    assert group_checks == 280
    assert len(admissible_four) == len(partitions) == 1
    usage = resource.getrusage(resource.RUSAGE_SELF)
    result = {
        "scope": "Frozen seven-type Gram and signed 4+3 partitions only; no graph or B-point search.",
        "source": source.name,
        "cpu_limit_seconds": 1,
        "cpu_seconds_including_imports": usage.ru_utime + usage.ru_stime,
        "profile_ids": ids,
        "edges": {str(i): edge for i, edge in edges.items()},
        "coordinate_identity_verified": True,
        "doubled_affine_gram": integer_gram,
        "four_group_sign_checks": group_checks,
        "complement_sign_checks": complement_checks,
        "axis_orientation_normalization": "First listed sign on each axis is +1.",
        "admissible_four_groups": admissible_four,
        "partitions": partitions,
        "conclusion": "The signed 4+3 type partition exists and is unique up to axis orientations; k=2 survives this check.",
    }
    path.with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
