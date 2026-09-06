"""Exact multiplicity and one-anchor root projections for the double-edge core."""

from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json
import time


def inverse(matrix):
    size = len(matrix)
    rows = [[Q(x) for x in row] + [Q(i == j) for j in range(size)]
            for i, row in enumerate(matrix)]
    for column in range(size):
        pivot = next(i for i in range(column, size) if rows[i][column])
        rows[pivot], rows[column] = rows[column], rows[pivot]
        value = rows[column][column]
        rows[column] = [x / value for x in rows[column]]
        for i in range(size):
            if i != column:
                value = rows[i][column]
                rows[i] = [x - value * y for x, y in zip(rows[i], rows[column])]
    return [row[size:] for row in rows]


def matrix_vector(matrix, vector):
    return tuple(sum(a * b for a, b in zip(row, vector)) for row in matrix)


def inner(left, gram, right):
    return sum(a * b for a, b in zip(left, matrix_vector(gram, right)))


def positive_semidefinite(matrix):
    rows = [[Q(x) for x in row] for row in matrix]
    for index in range(len(rows)):
        pivot = rows[index][index]
        if pivot < 0:
            return False
        if not pivot:
            if any(rows[index][j] for j in range(index + 1, len(rows))):
                return False
            continue
        for i in range(index + 1, len(rows)):
            for j in range(i, len(rows)):
                rows[i][j] -= rows[i][index] * rows[index][j] / pivot
                rows[j][i] = rows[i][j]
    return True


def root_closure(gram):
    size = len(gram)
    roots = {tuple(Q(i == j) for i in range(size)) for j in range(size)}
    pending = list(roots)
    while pending:
        vector = pending.pop()
        pairings = matrix_vector(gram, vector)
        for i, value in enumerate(pairings):
            candidate = list(vector)
            candidate[i] -= value
            candidate = tuple(candidate)
            if candidate not in roots:
                assert inner(candidate, gram, candidate) == 2
                roots.add(candidate)
                pending.append(candidate)
    return sorted(roots)


def core_counts(profiles, gram):
    high_ids = (0, 2, 9, 11)
    low_ids = (1, 3, 4, 5, 6, 7, 8, 10)
    projections = [[Q(x) for x in row["projection_basis_coordinates"]] for row in profiles]
    projection_gram = [[2 * inner(a, gram, b) for b in projections] for a in projections]
    rows = []
    for high_bits in product((0, 1), repeat=4):
        for middle in range(3):
            ids = [i for i, bit in zip(high_ids, high_bits) if bit] + [12] * middle
            residual_gram = []
            valid = True
            for i, left in enumerate(ids):
                row = []
                for j, right in enumerate(ids):
                    if i == j:
                        row.append(Q(profiles[left]["residual_squared_norm"]))
                        continue
                    candidates = [Q(sign) - projection_gram[left][right] for sign in (-1, 1)]
                    norm_product = Q(profiles[left]["residual_squared_norm"]) * Q(profiles[right]["residual_squared_norm"])
                    candidates = [x for x in candidates if x * x <= norm_product]
                    if len(candidates) != 1:
                        valid = False
                        break
                    row.append(candidates[0])
                if not valid:
                    break
                residual_gram.append(row)
            if not valid or not positive_semidefinite(residual_gram):
                continue
            h0, h3 = sum(high_bits[:2]), sum(high_bits[2:])
            count_vectors = []
            target_b = 8 + h0 - h3 + middle
            for a in range(13):
                for b in range(10):
                    count = [0] * 14
                    for index, value in zip(high_ids, high_bits):
                        count[index] = value
                    count[12], count[13] = middle, 10 - middle
                    count[1], count[3] = a - count[0], 12 - a - count[2]
                    count[10], count[8] = a - count[11], 12 - a - count[9]
                    count[5], count[7] = b, target_b - b
                    count[4], count[6] = 9 - count[5], 9 - count[7]
                    if any(not 0 <= count[i] <= 8 for i in low_ids):
                        continue
                    assert sum(count) == 52
                    assert [sum(count[i] for i, p in enumerate(profiles) if p["normal_class"] == c)
                            for c in range(5)] == [12, 9, 9, 12, 10]
                    assert [sum(count[i] * p["root_pairings"][r] for i, p in enumerate(profiles))
                            for r in range(8)] == [-12, 9, 9, 12, 0, 0, 8, 10]
                    count_vectors.append(count)
            rows.append({"high_presence": list(high_bits), "middle_count": middle,
                         "high_middle_residual_gram": [[str(x) for x in row] for row in residual_gram],
                         "count_vector_count": len(count_vectors), "count_vectors": count_vectors})
    return {"high_type_order": high_ids, "low_type_order": low_ids,
            "projection_gram": [[str(x) for x in row] for row in projection_gram],
            "regimes": rows, "count_vector_count": sum(row["count_vector_count"] for row in rows)}


def middle_extension(profiles, gram):
    # The new integral norm-two root is (f_0-f_3)/2 plus the middle residual / sqrt(2).
    old_part = (Q(1, 2), Q(0), Q(0), Q(-1, 2), Q(0), Q(0), Q(0))
    column = matrix_vector(gram, old_part)
    extended = [list(row) + [value] for row, value in zip(gram, column)]
    extended.append(list(column) + [Q(2)])
    inv = inverse(extended)
    roots = root_closure(extended)
    anchor = tuple(Q(x) for x in profiles[12]["projection_basis_coordinates"])
    rows = []
    for index, profile in enumerate(profiles):
        projection = tuple(Q(x) for x in profile["projection_basis_coordinates"])
        for sign in (-1, 1):
            pairing = inner(old_part, gram, projection) + Q(sign, 2) - inner(anchor, gram, projection)
            coordinates = matrix_vector(inv, matrix_vector(gram, projection) + (pairing,))
            norm = 2 * inner(coordinates, extended, coordinates)
            if norm > 5 or any(inner(coordinates, extended, root).denominator != 1
                               or abs(inner(coordinates, extended, root)) > 1 for root in roots):
                continue
            rows.append({"old_profile": index, "normal_class": profile["normal_class"],
                         "anchor_inner_product": sign, "new_root_pairing": str(pairing),
                         "projection_squared_norm": str(norm), "residual_squared_norm": str(5 - norm),
                         "projection_basis_coordinates": [str(x) for x in coordinates]})
    return {"root_basis_gram": [[str(x) for x in row] for row in extended],
            "root_count": len(roots), "root_rank": len(extended), "profiles": rows,
            "profile_counts_by_normal_class": [sum(row["normal_class"] == c for row in rows) for c in range(5)]}


def high_extension(profiles, gram, anchor_id, old_pairings):
    basis = (0, 1, 2, 3, 4, 6, 7)
    column = [Q(old_pairings[i]) for i in basis]
    extended = [list(row) + [value] for row, value in zip(gram, column)]
    extended.append(column + [Q(2)])
    inv = inverse(extended)
    roots = root_closure(extended)
    rows = []
    for index, profile in enumerate(profiles):
        projection = tuple(Q(x) for x in profile["projection_basis_coordinates"])
        old = profile["root_pairings"]
        shift_pairing = old[6] if anchor_id in (0, 2) else old[1] + old[2] - old[6]
        for sign in (-1, 1):
            pairing = Q(sign - 1, 2) + shift_pairing
            coordinates = matrix_vector(inv, matrix_vector(gram, projection) + (pairing,))
            norm = 2 * inner(coordinates, extended, coordinates)
            if norm > 5 or any(inner(coordinates, extended, root).denominator != 1
                               or abs(inner(coordinates, extended, root)) > 1 for root in roots):
                continue
            rows.append({"old_profile": index, "normal_class": profile["normal_class"],
                         "anchor_inner_product": sign, "new_root_pairing": str(pairing),
                         "projection_squared_norm": str(norm), "residual_squared_norm": str(5 - norm),
                         "projection_basis_coordinates": [str(x) for x in coordinates]})
    return {"anchor_profile": anchor_id,
            "root_basis_gram": [[str(x) for x in row] for row in extended],
            "root_count": len(roots), "root_rank": len(extended), "profiles": rows,
            "profile_counts_by_normal_class": [sum(row["normal_class"] == c for row in rows) for c in range(5)]}


def remaining_mean_data(extension, profiles, gram, anchor_id):
    basis = (0, 1, 2, 3, 4, 6, 7)
    old_target = (-12, 9, 9, 12, 0, 0, 8, 10)
    total = matrix_vector(inverse(gram), [old_target[i] for i in basis])
    column = [Q(row[-1]) for row in extension["root_basis_gram"][:-1]]
    new_sum = sum(a * b for a, b in zip(column, total)) - 1
    assert new_sum.denominator == 1
    selected = profiles[anchor_id]
    sizes = [12, 9, 9, 12, 10]
    sizes[selected["normal_class"]] -= 1
    extension["anchor_profile"] = anchor_id
    extension["remaining_good_sizes"] = sizes
    extension["remaining_root_pairing_sums"] = [
        old_target[i] - selected["root_pairings"][i] for i in basis] + [int(new_sum)]


def main():
    start = time.process_time()
    source = Path(__file__).with_name("local_graph_three_projection.json")
    core = next(row for row in json.loads(source.read_text())["patterns"]
                if row["alpha"] == [0, 0, 2] and row["beta"] == [0, 0, 1])
    profiles = core["root_compatible_profiles"]
    gram = [[Q(x) for x in row] for row in core["root_basis_gram"]]
    result = {"scope": "Exact necessary multiplicity profiles and five single-anchor root extensions; count vectors are not configurations.",
              "source": source.name, "alpha": core["alpha"], "beta": core["beta"],
              "good_sizes": core["good_sizes"], "original_profiles": profiles,
              "core_counts": core_counts(profiles, gram),
              "middle_extension": middle_extension(profiles, gram),
              "high_extensions": [high_extension(profiles, gram, index, values) for index, values in (
                  (0, (0, 0, 0, -1, -1, 0, 0, -1)),
                  (2, (0, 0, 0, -1, 0, -1, 0, -1)),
                  (9, (1, 0, 0, 0, 0, 1, 0, -1)),
                  (11, (1, 0, 0, 0, 1, 0, 0, -1)))]}
    for extension in [result["middle_extension"]] + result["high_extensions"]:
        remaining_mean_data(extension, profiles, gram, extension.get("anchor_profile", 12))
    retained = [row for row in result["core_counts"]["regimes"]
                if sum(row["high_presence"]) + row["middle_count"] in (2, 3)]
    result["frame_filter"] = {
        "proof": "local_graph_three_double_frame.md",
        "retained_high_middle_totals": [2, 3],
        "regime_count": len(retained),
        "count_vector_count": sum(row["count_vector_count"] for row in retained),
        "count_vector_count_by_total": {
            str(k): sum(row["count_vector_count"] for row in retained
                        if sum(row["high_presence"]) + row["middle_count"] == k)
            for k in (2, 3)}}
    result["cpu_seconds"] = time.process_time() - start
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"count_regimes": len(result["core_counts"]["regimes"]),
                      "count_vectors": result["core_counts"]["count_vector_count"],
                      "middle_extension_roots": result["middle_extension"]["root_count"],
                      "middle_extension_profiles": len(result["middle_extension"]["profiles"]),
                      "high_extension_roots": [row["root_count"] for row in result["high_extensions"]],
                      "high_extension_profiles": [len(row["profiles"]) for row in result["high_extensions"]],
                      "cpu_seconds": result["cpu_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
