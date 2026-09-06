"""Exact two-actual-anchor projections for the eleven frozen K=2 labels.

The only candidates are nine remaining old types and four anchor sign pairs.
No multiplicity redistribution, LP, or configuration graph is searched.
"""

import resource

resource.setrlimit(resource.RLIMIT_CPU, (5, 5))

import hashlib
import itertools
import json
from fractions import Fraction as Q
from pathlib import Path


def inverse_and_determinant(matrix):
    size = len(matrix)
    rows = [list(row) + [Q(i == j) for j in range(size)] for i, row in enumerate(matrix)]
    determinant = Q(1)
    for column in range(size):
        pivot = next(i for i in range(column, size) if rows[i][column])
        if pivot != column:
            rows[column], rows[pivot] = rows[pivot], rows[column]
            determinant = -determinant
        value = rows[column][column]
        determinant *= value
        rows[column] = [x / value for x in rows[column]]
        for i in range(size):
            if i != column:
                value = rows[i][column]
                rows[i] = [x - value * y for x, y in zip(rows[i], rows[column])]
    return [row[size:] for row in rows], determinant


def dot(left, right):
    return sum(x * y for x, y in zip(left, right))


def matvec(matrix, vector):
    return [dot(row, vector) for row in matrix]


def root_closure(gram, expected_count):
    assert all(x.denominator == 1 for row in gram for x in row)
    integral = [[int(x) for x in row] for row in gram]
    size = len(gram)
    roots = {tuple(int(i == j) for i in range(size)) for j in range(size)}
    pending = list(roots)
    while pending:
        vector = pending.pop()
        pairings = matvec(integral, vector)
        assert dot(vector, pairings) == 2
        for i, pairing in enumerate(pairings):
            candidate = list(vector)
            candidate[i] -= pairing
            candidate = tuple(candidate)
            if candidate not in roots:
                roots.add(candidate)
                pending.append(candidate)
    assert len(roots) == expected_count
    return sorted(roots)


def strings(values):
    return [str(value) for value in values]


def matrix_strings(matrix):
    return [strings(row) for row in matrix]


def main():
    path = Path(__file__)
    source_names = (
        "local_graph_three_double.json",
        "local_graph_three_projection.json",
        "local_graph_three_double.md",
        "local_graph_three_double_geometry.md",
        "local_graph_three_double_frame.md",
        "local_graph_three_projection_lattice.md",
    )
    source_bytes = {name: path.with_name(name).read_bytes() for name in source_names}
    source_bindings = {
        name: hashlib.sha256(data).hexdigest() for name, data in source_bytes.items()
    }
    frozen = json.loads(source_bytes["local_graph_three_double.json"])
    primary = next(
        row for row in json.loads(source_bytes["local_graph_three_projection.json"])["patterns"]
        if row["alpha"] == [0, 0, 2] and row["beta"] == [0, 0, 1]
    )
    profiles = frozen["original_profiles"]
    assert profiles == primary["root_compatible_profiles"]
    old_basis_indices = (0, 1, 2, 3, 4, 6, 7)
    assert tuple(primary["root_basis_indices"]) == old_basis_indices
    old_basis_names = ["f0", "f1", "f2", "f3", "c1", "c3", "q"]
    old_gram = [[Q(x) for x in row] for row in primary["root_basis_gram"]]
    old_inverse, old_determinant = inverse_and_determinant(old_gram)
    assert old_determinant == 32
    old_coordinates = [[Q(x) for x in row["projection_basis_coordinates"]] for row in profiles]
    old_values = [
        [Q(row["root_pairings"][i]) for i in old_basis_indices] for row in profiles
    ]
    assert [matvec(old_gram, row) for row in old_coordinates] == old_values
    projection_gram = [
        [2 * dot(left, right_values) for right_values in old_values]
        for left in old_coordinates
    ]
    assert matrix_strings(projection_gram) == frozen["core_counts"]["projection_gram"]

    extensions = {12: frozen["middle_extension"]}
    extensions.update({row["anchor_profile"]: row for row in frozen["high_extensions"]})
    expected_columns = {
        12: (1, 0, 0, -1, 0, 0, 0),
        0: (0, 0, 0, -1, -1, 0, -1),
        2: (0, 0, 0, -1, 0, 0, -1),
        9: (1, 0, 0, 0, 0, 0, -1),
        11: (1, 0, 0, 0, 1, 0, -1),
    }
    columns = {}
    for anchor, extension in extensions.items():
        extension_gram = [[Q(x) for x in row] for row in extension["root_basis_gram"]]
        assert [row[:7] for row in extension_gram[:7]] == old_gram
        columns[anchor] = [row[-1] for row in extension_gram[:7]]
        assert columns[anchor] == list(expected_columns[anchor])
    old_target = [Q(x) for x in (-12, 9, 9, 12, 0, 8, 10)]
    for anchor, extension in extensions.items():
        assert [
            Q(value) + old_values[anchor][i]
            for i, value in enumerate(extension["remaining_root_pairing_sums"][:7])
        ] == old_target

    high_ids = tuple(frozen["core_counts"]["high_type_order"])
    remaining_ids = tuple(frozen["core_counts"]["low_type_order"]) + (13,)
    assert remaining_ids == (1, 3, 4, 5, 6, 7, 8, 10, 13)
    cases = []
    total_candidates = 0
    for regime_index, regime in enumerate(frozen["core_counts"]["regimes"]):
        if sum(regime["high_presence"]) + regime["middle_count"] != 2:
            continue
        chosen = [i for i, present in zip(high_ids, regime["high_presence"]) if present]
        chosen += [12] * regime["middle_count"]
        assert len(chosen) == 2
        residual_gram = [[Q(x) for x in row] for row in regime["high_middle_residual_gram"]]
        residual_determinant = residual_gram[0][0] * residual_gram[1][1] - residual_gram[0][1] ** 2
        assert residual_determinant in (0, 2)
        independent = residual_determinant > 0
        selected_roots = (0, 1) if independent else (0,)
        new_columns = [columns[anchor] for anchor in chosen]
        root_pair_gram = [
            [dot(new_columns[i], matvec(old_inverse, new_columns[j])) + residual_gram[i][j] / 2
             for j in range(2)]
            for i in range(2)
        ]
        assert root_pair_gram[0][0] == root_pair_gram[1][1] == 2
        gram = [
            list(row) + [new_columns[j][i] for j in selected_roots]
            for i, row in enumerate(old_gram)
        ]
        gram += [
            list(new_columns[i]) + [root_pair_gram[i][j] for j in selected_roots]
            for i in selected_roots
        ]
        inv, determinant = inverse_and_determinant(gram)
        if independent:
            root_lattice, expected_count, expected_determinant = "D6+A3", 72, 16
        elif chosen[0] == 12:
            root_lattice, expected_count, expected_determinant = "D4+A3+A1", 38, 32
        else:
            root_lattice, expected_count, expected_determinant = "A5+A3", 42, 24
        assert determinant == expected_determinant
        root_list = root_closure(gram, expected_count)
        dependent_root_coordinates = None
        if not independent:
            second_values = list(new_columns[1]) + [root_pair_gram[1][0]]
            dependent_root_coordinates = matvec(inv, second_values)
            assert all(x.denominator == 1 for x in dependent_root_coordinates)
            assert dot(dependent_root_coordinates, second_values) == 2

        anchor_root_pairings = [
            [dot(old_coordinates[chosen[i]], new_columns[j]) + residual_gram[i][j] / 2
             for j in range(2)]
            for i in range(2)
        ]
        anchor_values = [
            old_values[chosen[i]] + [anchor_root_pairings[i][j] for j in selected_roots]
            for i in range(2)
        ]
        assert all(x.denominator == 1 for row in anchor_values for x in row)
        anchors = [matvec(inv, row) for row in anchor_values]
        anchor_gram = [[2 * dot(anchors[i], anchor_values[j]) for j in range(2)] for i in range(2)]
        assert anchor_gram == [
            [projection_gram[chosen[i]][chosen[j]] + residual_gram[i][j] for j in range(2)]
            for i in range(2)
        ]
        assert anchor_gram[0][0] == anchor_gram[1][1] == 5
        assert abs(anchor_gram[0][1]) == 1

        virtual_middle = None
        virtual_middle_values = None
        if tuple(chosen) in ((0, 9), (2, 11)):
            old_correction = [
                old_coordinates[12][i] - old_coordinates[chosen[1]][i] + old_coordinates[chosen[0]][i]
                for i in range(7)
            ] + [Q(0)] * len(selected_roots)
            virtual_middle = [
                anchors[1][i] - anchors[0][i] + old_correction[i] for i in range(len(gram))
            ]
            virtual_middle_values = matvec(gram, virtual_middle)
            assert 2 * dot(virtual_middle, virtual_middle_values) == 5
            assert [2 * dot(virtual_middle, row) for row in anchor_values] == [1, -1]

        sizes = list(frozen["good_sizes"])
        selected_counts = [0] * 14
        for anchor in chosen:
            sizes[profiles[anchor]["normal_class"]] -= 1
            selected_counts[anchor] += 1
        assert sum(sizes) == 50 and sum(selected_counts) == 2
        new_total_targets = [
            Q(extensions[chosen[j]]["remaining_root_pairing_sums"][-1]) + anchor_root_pairings[j][j]
            for j in selected_roots
        ]
        target = [old_target[i] - anchor_values[0][i] - anchor_values[1][i] for i in range(7)]
        target += [
            total - anchor_root_pairings[0][j] - anchor_root_pairings[1][j]
            for total, j in zip(new_total_targets, selected_roots)
        ]
        assert all(x.denominator == 1 for x in target)

        candidates = []
        retained = []
        for profile_id in remaining_ids:
            for signs in itertools.product((-1, 1), repeat=2):
                total_candidates += 1
                values = old_values[profile_id] + [
                    dot(old_coordinates[profile_id], new_columns[j])
                    + (Q(signs[j]) - projection_gram[profile_id][chosen[j]]) / 2
                    for j in selected_roots
                ]
                coordinates = matvec(inv, values)
                norm = 2 * dot(coordinates, values)
                assert norm >= 0
                actual_signs = [2 * dot(coordinates, row) for row in anchor_values]
                root_pairings = [dot(values, root) for root in root_list]
                invalid = [
                    {"root_index": i, "pairing": str(value)}
                    for i, value in enumerate(root_pairings)
                    if value.denominator != 1 or abs(value) > 1
                ]
                reasons = []
                if norm > 5:
                    reasons.append("projection_norm_exceeds_5")
                if actual_signs != list(signs):
                    reasons.append("anchor_inner_product_mismatch")
                if any(value.denominator != 1 for value in root_pairings):
                    reasons.append("nonintegral_root_pairing")
                if any(abs(value) > 1 for value in root_pairings):
                    reasons.append("root_pairing_absolute_value_exceeds_1")
                row = {
                    "old_profile": profile_id,
                    "normal_class": profiles[profile_id]["normal_class"],
                    "anchor_signs": list(signs),
                    "actual_anchor_inner_products": strings(actual_signs),
                    "projection_basis_coordinates": strings(coordinates),
                    "root_basis_pairings": strings(values),
                    "projection_squared_norm": str(norm),
                    "residual_squared_norm": str(5 - norm),
                    "accepted": not reasons,
                    "reject_reasons": reasons,
                    "invalid_root_pairings": invalid,
                }
                if virtual_middle_values is not None:
                    row["virtual_middle_inner_product"] = str(2 * dot(coordinates, virtual_middle_values))
                candidates.append(row)
                if not reasons:
                    capacity = sizes[row["normal_class"]]
                    if norm > 1:
                        capacity = min(capacity, int(Q(4) // (norm - 1)))
                    retained.append({**row, "same_type_capacity": capacity})
        assert len(candidates) == 36
        assert len({(row["old_profile"], tuple(row["projection_basis_coordinates"])) for row in retained}) == len(retained)
        retained_coordinates = [[Q(x) for x in row["projection_basis_coordinates"]] for row in retained]
        retained_values = [[Q(x) for x in row["root_basis_pairings"]] for row in retained]
        type_gram = [[2 * dot(left, right) for right in retained_values] for left in retained_coordinates]
        reason_counts = {
            reason: sum(reason in row["reject_reasons"] for row in candidates)
            for reason in (
                "projection_norm_exceeds_5", "anchor_inner_product_mismatch",
                "nonintegral_root_pairing", "root_pairing_absolute_value_exceeds_1",
            )
        }
        cases.append({
            "old_regime_index": regime_index,
            "chosen_old_profiles": chosen,
            "selected_old_profile_counts": selected_counts,
            "inherited_old_count_vector_count": regime["count_vector_count"],
            "residual_anchor_gram": matrix_strings(residual_gram),
            "residual_anchor_rank": len(selected_roots),
            "root_basis_order": old_basis_names + [f"delta_anchor_{j}" for j in selected_roots],
            "root_basis_gram": matrix_strings(gram),
            "root_lattice": root_lattice,
            "root_rank": len(gram),
            "root_count": len(root_list),
            "root_lattice_determinant": str(determinant),
            "roots": root_list,
            "dependent_second_root_basis_coordinates": None if dependent_root_coordinates is None else strings(dependent_root_coordinates),
            "anchor_basis_coordinates": matrix_strings(anchors),
            "anchor_root_pairings": matrix_strings(anchor_values),
            "anchor_gram": matrix_strings(anchor_gram),
            "virtual_middle_basis_coordinates": None if virtual_middle is None else strings(virtual_middle),
            "virtual_middle_pairing_is_only_recorded_not_filtered": virtual_middle is not None,
            "virtual_middle_pairings_on_retained_profiles": None if virtual_middle is None else sorted({row["virtual_middle_inner_product"] for row in retained}, key=Q),
            "remaining_good_sizes": sizes,
            "remaining_root_pairing_sums": strings(target),
            "candidate_count": len(candidates),
            "profile_count": len(retained),
            "profile_counts_by_normal_class": [sum(row["normal_class"] == i for row in retained) for i in range(5)],
            "reject_reason_counts": reason_counts,
            "candidates": candidates,
            "profiles": retained,
            "projection_gram": matrix_strings(type_gram),
        })
    assert len(cases) == 11 and total_candidates == 396
    result = {
        "scope": "Two actual anchors for every frozen K=2 label; 396 single-point candidates only. No multiplicity redistribution, LP, or graph search.",
        "cpu_hard_limit_seconds_including_imports_and_output": 5,
        "source_bindings_sha256": source_bindings,
        "old_profile_and_gram_binding_verified": True,
        "remaining_old_profile_ids": remaining_ids,
        "capacity_proof": "For n points of one original-scale projection norm d, residual squared norm is 5-d and pairings are at most 1-d; therefore 0 <= n(4-n(d-1)). For d>1 use floor(4/(d-1)), also bounded by the remaining normal-class size.",
        "reject_reason_semantics": "Every candidate is checked against every criterion; all applicable reasons and all violating root pairings are retained. Reason counts may overlap.",
        "inherited_counts_not_reenumerated": {"all_old_count_vectors": 684, "K2_old_count_vectors": 389},
        "case_count": len(cases),
        "candidate_count": total_candidates,
        "cases": cases,
    }
    output = json.dumps(result, indent=2) + "\n"
    path.with_suffix(".json").write_text(output)
    print(json.dumps({
        "case_count": len(cases), "candidate_count": total_candidates,
        "case_summary": [
            {key: row[key] for key in ("old_regime_index", "chosen_old_profiles", "root_lattice", "profile_count", "profile_counts_by_normal_class", "reject_reason_counts")}
            for row in cases
        ],
    }, indent=2), flush=True)
    usage = resource.getrusage(resource.RUSAGE_SELF)
    print(json.dumps({"cpu_seconds_after_json_and_summary_output_including_imports": usage.ru_utime + usage.ru_stime}), flush=True)


if __name__ == "__main__":
    main()
