"""Exact D6+A3 projections for the three high/middle points of the double core."""

from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json
import time


def inverse(matrix):
    n = len(matrix)
    rows = [[Q(x) for x in row] + [Q(i == j) for j in range(n)]
            for i, row in enumerate(matrix)]
    for j in range(n):
        pivot = next(i for i in range(j, n) if rows[i][j])
        rows[j], rows[pivot] = rows[pivot], rows[j]
        value = rows[j][j]
        rows[j] = [x / value for x in rows[j]]
        for i in range(n):
            if i != j:
                value = rows[i][j]
                rows[i] = [x - value * y for x, y in zip(rows[i], rows[j])]
    return [row[n:] for row in rows]


def mul(matrix, vector):
    return tuple(sum(a * b for a, b in zip(row, vector)) for row in matrix)


def inner(left, gram, right):
    return sum(a * b for a, b in zip(left, mul(gram, right)))


def roots(gram):
    size = len(gram)
    result = {tuple(Q(i == j) for i in range(size)) for j in range(size)}
    pending = list(result)
    while pending:
        vector = pending.pop()
        for i, value in enumerate(mul(gram, vector)):
            new = list(vector)
            new[i] -= value
            new = tuple(new)
            if new not in result:
                assert inner(new, gram, new) == 2
                result.add(new)
                pending.append(new)
    return sorted(result)


def class_choices(profiles, class_index, total):
    indices = [i for i, row in enumerate(profiles) if row["normal_class"] == class_index]
    result = []
    for values in product(*(range(profiles[i]["same_type_capacity"] + 1) for i in indices)):
        if sum(values) != total:
            continue
        counts = [0] * len(profiles)
        for i, value in zip(indices, values):
            counts[i] = value
        mean = tuple(sum(value * profiles[i]["root_basis_pairings"][j]
                         for i, value in zip(indices, values)) for j in range(9))
        result.append((counts, mean))
    return result


def multiplicities(profiles, sizes, target):
    choices = [class_choices(profiles, i, size) for i, size in enumerate(sizes)]
    b_lookup = {}
    for left, right in product(choices[1], choices[2]):
        mean = tuple(x + y for x, y in zip(left[1], right[1]))
        counts = tuple(x + y for x, y in zip(left[0], right[0]))
        b_lookup.setdefault(mean, []).append(counts)
    result = []
    for groups in product(choices[0], choices[3], choices[4]):
        needed = tuple(target[j] - sum(group[1][j] for group in groups) for j in range(9))
        for b_counts in b_lookup.get(needed, []):
            counts = [b_counts[i] + sum(group[0][i] for group in groups) for i in range(len(profiles))]
            assert sum(counts) == 49
            assert [sum(counts[i] * row["root_basis_pairings"][j] for i, row in enumerate(profiles))
                    for j in range(9)] == target
            result.append(counts)
    return {"class_choice_counts": [len(rows) for rows in choices],
            "count_vector_count": len(result), "count_vectors": result}


def main():
    start = time.process_time()
    source = Path(__file__).with_name("local_graph_three_projection.json")
    old = next(row for row in json.loads(source.read_text())["patterns"]
               if row["alpha"] == [0, 0, 2] and row["beta"] == [0, 0, 1])
    profiles = old["root_compatible_profiles"]
    old_gram = [[Q(x) for x in row] for row in old["root_basis_gram"]]
    h_column = tuple(map(Q, (0, 0, 0, -1, -1, 0, -1)))
    m_column = tuple(map(Q, (1, 0, 0, -1, 0, 0, 0)))
    gram = [list(row) + [h, m] for row, h, m in zip(old_gram, h_column, m_column)]
    gram += [list(h_column) + [Q(2), Q(0)], list(m_column) + [Q(0), Q(2)]]
    inv = inverse(gram)
    root_list = roots(gram)
    assert len(root_list) == 72
    basis = old["root_basis_indices"]
    chosen = (0, 9, 12)
    new_pairings = ((1, -1), (0, 0), (-1, 1))
    anchors = [mul(inv, tuple(Q(profiles[i]["root_pairings"][j]) for j in basis) + extra)
               for i, extra in zip(chosen, new_pairings)]
    anchor_gram = [[2 * inner(x, gram, y) for y in anchors] for x in anchors]
    assert anchor_gram == [[5, -1, 1], [-1, 5, -1], [1, -1, 5]]
    remaining_sizes = [11, 9, 9, 11, 9]
    rows = []
    for index, profile in enumerate(profiles):
        old_values = tuple(Q(profile["root_pairings"][i]) for i in basis)
        for h_sign, m_sign in product((-1, 1), repeat=2):
            values = old_values + (Q(h_sign - 1, 2) + profile["root_pairings"][6],
                                  Q(m_sign - 1, 2) + profile["root_pairings"][6])
            coordinates = mul(inv, values)
            norm = 2 * inner(coordinates, gram, coordinates)
            if norm > 5:
                continue
            root_values = [inner(coordinates, gram, root) for root in root_list]
            if any(x.denominator != 1 or abs(x) > 1 for x in root_values):
                continue
            signs = [2 * inner(coordinates, gram, anchor) for anchor in anchors]
            if any(abs(sign) != 1 for sign in signs):
                continue
            assert signs[0] == h_sign and signs[2] == m_sign
            cap = remaining_sizes[profile["normal_class"]]
            if norm > 1:
                cap = min(cap, int(Q(4) // (norm - 1)))
            rows.append({"old_profile": index, "normal_class": profile["normal_class"],
                         "anchor_inner_products": [int(x) for x in signs],
                         "root_basis_pairings": [int(x) for x in values],
                         "projection_basis_coordinates": [str(x) for x in coordinates],
                         "projection_squared_norm": str(norm), "residual_squared_norm": str(5 - norm),
                         "same_type_capacity": cap})
    old_target = (-12, 9, 9, 12, 0, 0, 8, 10)
    total_old_coordinates = mul(inverse(old_gram), [old_target[i] for i in basis])
    total_pairings = [Q(old_target[i]) for i in basis]
    total_pairings += [sum(a * b for a, b in zip(column, total_old_coordinates))
                       for column in (h_column, m_column)]
    target_values = [value - sum(mul(gram, anchor)[i] for anchor in anchors)
                     for i, value in enumerate(total_pairings)]
    assert all(value.denominator == 1 for value in target_values)
    target = [int(value) for value in target_values]
    result = {"scope": "All root-compatible single-point projections for K=3 and its exact class/mean constraints; no full configuration search.",
              "chosen_old_profiles": chosen, "symmetric_choice": (2, 11, 12),
              "root_system": "D6+A3", "root_rank": 9, "root_count": len(root_list),
              "root_basis_order": ["f0", "f1", "f2", "f3", "c1", "c3", "q", "delta_H", "delta_M"],
              "root_basis_gram": [[str(x) for x in row] for row in gram],
              "chosen_anchor_basis_coordinates": [[str(x) for x in row] for row in anchors],
              "chosen_anchor_gram": [[int(x) for x in row] for row in anchor_gram],
              "remaining_good_sizes": remaining_sizes, "remaining_root_pairing_sums": target,
              "profiles": rows,
              "profile_counts_by_normal_class": [sum(row["normal_class"] == c for row in rows) for c in range(5)],
              "projection_norm_counts": {str(q): sum(Q(row["projection_squared_norm"]) == q for row in rows)
                                         for q in sorted({Q(row["projection_squared_norm"]) for row in rows})},
              "projection_gram": [[str(2 * inner([Q(x) for x in row["projection_basis_coordinates"]], gram,
                                                  [Q(x) for x in other["projection_basis_coordinates"]]))
                                   for other in rows] for row in rows]}
    result["multiplicities"] = multiplicities(rows, remaining_sizes, target)
    special_q = next(i for i, row in enumerate(rows)
                     if row["normal_class"] == 4 and row["projection_squared_norm"] == "3")
    retained_indices = [i for i, counts in enumerate(result["multiplicities"]["count_vectors"])
                        if counts[special_q] == 1]
    spinor_ids = [i for i, row in enumerate(rows) if row["projection_squared_norm"] == "3"]
    retained_spinor_counts = [sum(result["multiplicities"]["count_vectors"][i][j] for j in spinor_ids)
                              for i in retained_indices]
    result["frame_filter"] = {
        "proof": "local_graph_three_double_k3_frame.md",
        "q_spinor_profile": special_q, "required_multiplicity": 1,
        "retained_count_vector_indices": retained_indices,
        "retained_count_vector_count": len(retained_indices),
        "spinor_count_distribution": {
            str(count): retained_spinor_counts.count(count) for count in sorted(set(retained_spinor_counts))}}
    result["cpu_seconds"] = time.process_time() - start
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"root_count": len(root_list), "profile_count": len(rows),
                      "profile_counts_by_normal_class": result["profile_counts_by_normal_class"],
                      "projection_norm_counts": result["projection_norm_counts"],
                      "class_choice_counts": result["multiplicities"]["class_choice_counts"],
                      "count_vector_count": result["multiplicities"]["count_vector_count"],
                      "retained_count_vector_count": result["frame_filter"]["retained_count_vector_count"],
                      "remaining_root_pairing_sums": target, "cpu_seconds": result["cpu_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
