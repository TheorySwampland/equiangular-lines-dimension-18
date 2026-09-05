"""Independent exact audit of the integral-projection extension bound.

No imports from the generating programs and no clique-solver calls are used.
The finite packet calculation corroborates the elementary argument in the
companion Markdown file; the latter also covers continuous residual directions.
"""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
EDGES = tuple(combinations(range(5), 2))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def edge_gram(i, j):
    if i == j:
        return 3
    return 1 if set(EDGES[i]) & set(EDGES[j]) else -1


def read_json(name):
    return json.loads((HERE / name).read_text())


def audit_projection_completeness():
    data = read_json("extension_36.json")
    source = read_json("lower_certificate.json")
    full = source["Gram"]
    gram = [row[:36] for row in full[:36]]
    assert len(gram) == 36 and all(len(row) == 36 for row in gram)
    assert all(gram[i][j] == gram[j][i] for i in range(36) for j in range(36))
    assert all(gram[i][i] == 5 for i in range(36))
    assert all(abs(gram[i][j]) == 1 for i in range(36) for j in range(i))
    assert all(dot(gram[i], gram[j]) == 12 * gram[i][j]
               for i in range(36) for j in range(36))

    basis = data["basis_index"]
    assert len(basis) == len(set(basis)) == 15 and basis[0] == 0
    assert all(0 <= i < 36 for i in basis)
    inverse = data["scaled_inverse"]
    denominator = data["inverse_denominator"]
    assert len(inverse) == 15 and all(len(row) == 15 for row in inverse)
    assert denominator > 0
    assert all(sum(gram[basis[i]][basis[k]] * inverse[k][j] for k in range(15))
               == (denominator if i == j else 0)
               for i in range(15) for j in range(15))

    extension = [[sum(gram[i][basis[k]] * inverse[k][j] for k in range(15))
                  for j in range(15)] for i in range(36)]
    exhaustive = set()
    for suffix in product((-1, 1), repeat=14):
        pattern = (1,) + suffix
        values = []
        for row in extension:
            value = dot(row, pattern)
            if value not in (-denominator, denominator):
                break
            values.append(value // denominator)
        else:
            exhaustive.add(tuple(values))

    recorded = [tuple(row["sign"]) for row in data["feasible_projection"]]
    assert len(recorded) == len(set(recorded)) == 84
    assert set(recorded) == exhaustive
    assert all(len(s) == 36 and s[0] == 1 and set(s) <= {-1, 1} for s in recorded)
    assert all(dot(row, s) == 12 * s[i] for s in recorded for i, row in enumerate(gram))
    scaled = [[dot(s, t) for t in recorded] for s in recorded]
    return scaled, {"basis_pattern_count": 2**14, "projection_count": len(recorded),
                    "core_rank": 15, "frame_scalar": 12}


def audit_integral_geometry(scaled):
    row = next(x for x in read_json("latin_projection_geometry.json")["class"]
               if x["id"] == "cyclic")
    universal = set(row["universal_index"])
    components = [set(c) for c in row["nonuniversal_component"]]
    assert len(universal) == 12 and len(components) == 4
    assert all(len(c) == 18 for c in components)
    partition = [universal] + components
    assert set.union(*partition) == set(range(84))
    assert sum(map(len, partition)) == 84

    for i in range(84):
        for j in range(84):
            expected = i in universal or j in universal or any(i in c and j in c for c in components)
            assert (scaled[i][j] % 12 == 0) == expected

    decompositions = row["orthogonal_K5_decomposition"]
    assert len(decompositions) == 4
    blocks = []
    for component, decomposition in zip(components, decompositions):
        assert len(decomposition) == 3
        block = universal | component
        index_group = [set(group["projection_index"]) for group in decomposition]
        assert all(len(g) == 10 for g in index_group)
        assert set.union(*index_group) == block
        assert sum(map(len, index_group)) == len(block) == 30
        for group in decomposition:
            indices = group["projection_index"]
            target = group["target_edge_index"]
            signs = group["orientation"]
            assert sorted(target) == list(range(10))
            assert len(signs) == 10 and set(signs) <= {-1, 1}
            for a in range(10):
                for b in range(10):
                    expected = 12 * signs[a] * signs[b] * edge_gram(target[a], target[b])
                    assert scaled[indices[a]][indices[b]] == expected
        for first, second in combinations(index_group, 2):
            assert all(scaled[i][j] == 0 for i in first for j in second)
        blocks.append(sorted(block))
    return {"integral_graph": "K12 join (4 K18)", "universal_count": 12,
            "nonuniversal_component_size": [18] * 4,
            "orthogonal_K5_group_count": 12, "block": blocks}


def audit_direction_packets():
    # A packet contains all lines with one unoriented residual direction.
    # The two signs give two matchings of K5, with all cross pairs meeting.
    matching = []
    for size in range(3):
        for subset in combinations(range(10), size):
            if all(not (set(EDGES[i]) & set(EDGES[j])) for i, j in combinations(subset, 2)):
                matching.append(subset)
    assert len(matching) == 26
    packets = []
    for positive, negative in product(matching, repeat=2):
        if not positive and not negative:
            continue
        if all(set(EDGES[i]) & set(EDGES[j]) for i in positive for j in negative):
            support = set(positive) | set(negative)
            mask = sum(1 << i for i in support)
            packets.append((mask, len(positive) + len(negative), positive, negative))

    assert max(packet[1] for packet in packets) == 4
    for _, size, positive, negative in packets:
        overlap = set(positive) & set(negative)
        if overlap:
            assert size == 2 and positive == negative and len(positive) == 1
        if size == 4:
            support = set(positive) | set(negative)
            degrees = Counter(v for edge in support for v in EDGES[edge])
            assert sorted(degrees.values()) == [2, 2, 2, 2]
    four_cycle = {mask for mask, size, _, _ in packets if size == 4}
    assert len(four_cycle) == 15
    assert all(a & b for a, b in combinations(four_cycle, 2))

    # Distinct orthogonal directions must use disjoint projection supports.
    # A small support-mask dynamic program checks every possible arrangement.
    best = {0: 0}
    maximum = []
    for direction_count in range(1, 4):
        following = dict(best)
        for old_mask, weight in best.items():
            for mask, size, _, _ in packets:
                if not old_mask & mask:
                    combined = old_mask | mask
                    following[combined] = max(following.get(combined, -1), weight + size)
        best = following
        maximum.append(max(best.values()))
    assert maximum == [4, 7, 10]
    return {"matching_count_including_empty": len(matching),
            "oriented_nonempty_packet_count": len(packets),
            "packet_size_distribution": dict(sorted(Counter(p[1] for p in packets).items())),
            "four_cycle_support_count": len(four_cycle),
            "maximum_with_at_most_1_2_3_direction": maximum}


def audit_attainment():
    half = Fraction(1, 2)
    # (a,b,c) denotes the unit vector (a,b,sqrt(2)c).
    directions = [((1, 0, 0), (0, 1, 0)),
                  ((half, half, half), (half, half, -half)),
                  ((half, -half, half), (half, -half, -half))]

    def unit_dot(a, b):
        return a[0] * b[0] + a[1] * b[1] + 2 * a[2] * b[2]

    edge_index = {tuple(v + 1 for v in edge): i for i, edge in enumerate(EDGES)}
    pattern = [[(1, 2), (2, 3), (3, 4), (1, 4)], [(1, 3), (3, 5), (2, 5)]]
    lines = []
    for component in range(3):
        assert all(unit_dot(v, v) == 1 for v in directions[component])
        assert unit_dot(*directions[component]) == 0
        for direction, edges in enumerate(pattern):
            for position, edge in enumerate(edges):
                lines.append((component, edge_index[edge], direction, (-1)**position))
    for a, b in combinations(lines, 2):
        ca, ea, da, sa = a
        cb, eb, db, sb = b
        projected = edge_gram(ea, eb) if ca == cb else 0
        residual = 2 * sa * sb * unit_dot(directions[ca][da], directions[cb][db])
        assert projected + residual in (-1, 1)
    assert len(lines) == 21
    return {"three_component_extension_count": len(lines),
            "pairwise_inner_product_check_count": len(lines) * (len(lines) - 1) // 2,
            "residual_dimension": 3}


def main():
    scaled, projection = audit_projection_completeness()
    result = {"scope": "Cyclic 36-line core; all extension projection products integral",
              "projection_completeness": projection,
              "geometry": audit_integral_geometry(scaled),
              "packet": audit_direction_packets(),
              "attainment": audit_attainment(),
              "proved_extension_upper_bound": 21,
              "input_sha256": {name: sha256((HERE / name).read_bytes()).hexdigest()
                               for name in ("lower_certificate.json", "extension_36.json",
                                            "latin_projection_geometry.json")}}
    (HERE / "core_final_integer_audit.json").write_text(json.dumps(result, indent=2) + "\n")
    print("PASS: independently recovered all 84 projections from 16384 basis sign patterns.")
    print("PASS: integral graph K12 join (4 K18), and 12 exact K5 signed Gram witnesses.")
    print("PASS: one component on at most 1, 2, 3 residual directions allows 4, 7, 10 lines.")
    print("PASS: exact 21-line attainment; analytic dimension argument supplies the upper bound.")


if __name__ == "__main__":
    main()
