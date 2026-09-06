"""Independent ambient-coordinate audit; run once, only after production is ready."""

import resource

resource.setrlimit(resource.RLIMIT_CPU, (2, 2))

from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import time


HERE = Path(__file__).resolve().parent
PREFIX = "local_graph_three_double_k2_initial"
SOURCES = (
    "local_graph_three_double.json",
    "local_graph_three_projection.json",
    "local_graph_three_double.md",
    "local_graph_three_double_geometry.md",
    "local_graph_three_double_frame.md",
    "local_graph_three_projection_lattice.md",
)
LABELS = (
    (2, (12, 12), 35),
    (4, (11, 12), 35),
    (6, (9, 12), 35),
    (7, (9, 11), 25),
    (9, (2, 12), 35),
    (10, (2, 11), 35),
    (12, (2, 9), 42),
    (14, (0, 12), 35),
    (15, (0, 11), 42),
    (16, (0, 9), 35),
    (18, (0, 2), 35),
)
NAMES = ("H1", "L1", "H2", "L2", "B2", "B1", "B3", "B4",
         "L3", "H3", "L4", "H4", "M", "Q")
CLASSES = (0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 3, 3, 4, 4)
REMAINING = (1, 3, 4, 5, 6, 7, 8, 10, 13)
REASON_ORDER = (
    "projection_norm_exceeds_5",
    "anchor_inner_product_mismatch",
    "nonintegral_root_pairing",
    "root_pairing_absolute_value_exceeds_1",
)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def scale(a, k):
    return tuple(k * x for x in a)


def metric_apply(v, metric):
    return tuple(sum(a * b for a, b in zip(row, v)) for row in metric)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def stringify(x):
    if isinstance(x, F):
        return str(x)
    if isinstance(x, (tuple, list)):
        return [stringify(v) for v in x]
    if isinstance(x, dict):
        return {k: stringify(v) for k, v in x.items()}
    return x


def old_coordinate_basis(v):
    """Invert explicit coordinate differences, without matrix inversion."""
    return (-v[1], -v[5], v[6], v[2], v[0] + v[1],
            v[4] + v[5], v[8])


def original_geometry():
    unit = [tuple(int(i == j) for i in range(9)) for j in range(9)]
    e, t, q = unit[:4], unit[4:8], unit[8]
    f0, f3 = add(e[0], scale(e[1], -1)), add(e[2], scale(e[3], -1))
    f1, f2 = add(t[0], scale(t[1], -1)), add(t[2], scale(t[3], -1))
    c1, c2 = add(e[0], scale(e[3], -1)), add(e[2], scale(e[1], -1))
    c3 = add(t[0], scale(t[3], -1))
    roots = (f0, f1, f2, f3, c1, c2, c3, q)
    lam4 = [tuple(4 * int(i == j) - int(i < 4) for i in range(9))
            for j in range(4)]
    mu4 = [tuple(4 * int(i == j + 4) - int(4 <= i < 8) for i in range(9))
           for j in range(4)]
    beta4 = add(mu4[2], mu4[3])
    low = (scale(lam4[0], -1), lam4[1], lam4[2], scale(lam4[3], -1))
    high = tuple(add(a, scale(beta4, s)) for a, s in zip(low, (1, 1, -1, -1)))
    projections4 = (high[0], low[0], high[1], low[1], scale(mu4[1], -1),
                    mu4[0], mu4[2], scale(mu4[3], -1), low[2], high[2],
                    low[3], high[3], add(beta4, scale(q, 2)), scale(q, 2))
    kappas4 = (lam4[3], scale(lam4[2], -1), scale(lam4[1], -1), lam4[0])
    delta_old4 = {i: add(k, scale(q, -2)) for i, k in zip((0, 2, 9, 11), kappas4)}
    delta_old4[12] = scale(add(f0, scale(f3, -1)), 2)
    h04 = scale(add(q, add(add(f0, f3), add(f1, f2))), 2)
    anchors4 = tuple(add(h04, scale(f, -4)) for f in roots[:4])
    anchors4 += tuple(add(add(h04, scale(q, -4)), scale(c, -4)) for c in (c1, c2, c3))
    return roots, projections4, delta_old4, anchors4


def closure(generators4, metric4):
    """Reflect integer ambient coordinates, independently of author basis roots."""
    roots = set(generators4)
    todo = list(roots)
    paired = [(g, metric_apply(g, metric4)) for g in generators4]
    while todo:
        v = todo.pop()
        for g, mg in paired:
            num = dot(v, mg)
            assert num % 64 == 0
            k = num // 64
            if k:
                w = tuple(a - k * b for a, b in zip(v, g))
                if w not in roots:
                    roots.add(w)
                    todo.append(w)
    return roots


def expected_case(ids, profiles4, delta_old4, oldroots):
    first, second = ids
    oldmetric4 = tuple(tuple((8 if i == 8 else 4) * int(i == j)
                             for j in range(9)) for i in range(9))
    def old_k(i, j):
        return F(dot(profiles4[i], metric_apply(profiles4[j], oldmetric4)), 32)
    norms = [5 - old_k(i, i) for i in ids]
    possible = [F(s) - old_k(first, second) for s in (-1, 1)
                if (F(s) - old_k(first, second)) ** 2 <= norms[0] * norms[1]]
    assert len(possible) == 1
    cross = possible[0]
    residual_gram = ((norms[0], cross), (cross, norms[1]))
    determinant = norms[0] * norms[1] - cross * cross
    rank_extra = 2 if determinant else 1
    relation = cross / norms[0]
    size = 9 + rank_extra
    metric4 = [[0] * size for _ in range(size)]
    for i in range(9):
        metric4[i][i] = 8 if i == 8 else 4
    metric4[9][9] = int(2 * norms[0])
    if rank_extra == 2:
        metric4[10][10] = int(2 * norms[1])
        metric4[9][10] = metric4[10][9] = int(2 * cross)
    else:
        assert relation in (-1, 1)
    extension = tuple(tuple(4 * int(i == j) for i in range(rank_extra))
                      for j in range(rank_extra))
    generators4 = [scale(oldroots[i], 4) + (0,) * rank_extra
                   for i in (0, 1, 2, 3, 4, 6, 7)]
    generators4 += [delta_old4[ids[j]] + extension[j] for j in range(rank_extra)]
    rootset4 = closure(generators4, metric4)
    expected_shape = (("D4+A3+A1", 38, 32) if first == 12 else
                      ("A5+A3", 42, 24) if rank_extra == 1 else ("D6+A3", 72, 16))
    schur_determinant = 32 * (determinant / 4 if rank_extra == 2 else norms[0] / 2)
    assert schur_determinant == expected_shape[2]
    assert len(rootset4) == expected_shape[1]
    assert all(dot(r, metric_apply(r, metric4)) == 128 for r in rootset4)
    generators_metric4 = [metric_apply(g, metric4) for g in generators4]
    gram = [[F(dot(g, mg), 64) for mg in generators_metric4] for g in generators4]
    def basis_coordinates(p12):
        extra = tuple(F(x, 12) for x in p12[9:])
        remainder = tuple(F(x, 12) for x in p12[:9])
        for a, selected in zip(extra, ids):
            remainder = add(remainder, scale(delta_old4[selected], -a / 4))
        return old_coordinate_basis(remainder) + extra
    actual4 = [profiles4[first] + extension[0]]
    actual4.append(profiles4[second] + (extension[1] if rank_extra == 2
                                      else scale(extension[0], int(relation))))
    actual_metric4 = [metric_apply(a, metric4) for a in actual4]
    actual_gram = [[F(dot(a, ma), 32) for ma in actual_metric4] for a in actual4]
    remaining_sizes = [12, 9, 9, 12, 10]
    for selected in ids:
        remaining_sizes[CLASSES[selected]] -= 1
    candidates = []
    paired_roots = [(r, metric_apply(r, metric4)) for r in sorted(rootset4)]
    for old_id, signs in product(REMAINING, product((-1, 1), repeat=2)):
        u, v = (F(s) - old_k(old_id, selected) for s, selected in zip(signs, ids))
        if rank_extra == 1:
            alpha = (u / norms[0],)
        else:
            alpha = ((norms[1] * u - cross * v) / determinant,
                     (norms[0] * v - cross * u) / determinant)
        external12 = tuple(a * 12 for a in alpha)
        assert all(a.denominator == 1 for a in external12)
        p12 = scale(profiles4[old_id], 3) + tuple(int(a) for a in external12)
        mp12 = metric_apply(p12, metric4)
        norm = F(dot(p12, mp12), 288)
        actual = tuple(F(dot(p12, ma), 96) for ma in actual_metric4)
        root_pairs = [(r, F(dot(p12, mr), 192)) for r, mr in paired_roots]
        flags = (norm > 5, actual != signs,
                 any(v.denominator != 1 for _, v in root_pairs),
                 any(abs(v) > 1 for _, v in root_pairs))
        reasons = [reason for reason, flag in zip(REASON_ORDER, flags) if flag]
        cap = remaining_sizes[CLASSES[old_id]]
        if norm > 1:
            cap = min(cap, int(F(4) // (norm - 1)))
        candidates.append({
            "old_profile": old_id, "anchor_signs": list(signs),
            "normal_class": CLASSES[old_id],
            "projection_basis_coordinates": basis_coordinates(p12),
            "projection_squared_norm": norm, "residual_squared_norm": 5 - norm,
            "root_basis_pairings": tuple(F(dot(p12, mg), 192) for mg in generators_metric4),
            "actual_anchor_inner_products": actual,
            "accepted": not reasons, "reject_reasons": reasons,
            "same_type_capacity": cap,
            "ambient_projection_coordinates_times_12": p12,
            "bad_root_ambient_pairings": [(r, value) for r, value in root_pairs
                                          if value.denominator != 1 or abs(value) > 1],
        })
    return {
        "residual_anchor_gram": residual_gram, "root_basis_gram": gram,
        "root_rank": 7 + rank_extra, "root_count": len(rootset4),
        "root_lattice": expected_shape[0], "determinant": expected_shape[2],
        "anchor_basis_coordinates": [basis_coordinates(scale(a, 3)) for a in actual4],
        "anchor_gram": actual_gram, "remaining_good_sizes": remaining_sizes,
        "candidates": candidates, "rootset4": rootset4,
        "generators4": generators4, "metric4": metric4,
        "actual_anchors4": actual4,
        "basis_coordinates": basis_coordinates,
    }


def audit_main():
    source_bytes = {name: (HERE / name).read_bytes() for name in SOURCES}
    hashes = {name: sha256(data).hexdigest() for name, data in source_bytes.items()}
    frozen = json.loads(source_bytes["local_graph_three_double.json"])
    primary = next(row for row in json.loads(source_bytes["local_graph_three_projection.json"])["patterns"]
                   if row["alpha"] == [0, 0, 2] and row["beta"] == [0, 0, 1])
    production_bytes = (HERE / (PREFIX + ".json")).read_bytes()
    production = json.loads(production_bytes)
    assert production["source_bindings_sha256"] == hashes
    assert frozen["original_profiles"] == primary["root_compatible_profiles"]
    assert len(frozen["original_profiles"]) == 14
    oldroots, profiles4, delta_old4, original_anchors4 = original_geometry()
    oldmetric4 = tuple(tuple((8 if i == 8 else 4) * int(i == j)
                             for j in range(9)) for i in range(9))
    profile_binding = []
    for index, profile in enumerate(frozen["original_profiles"]):
        p4 = profiles4[index]
        norm = F(dot(p4, metric_apply(p4, oldmetric4)), 32)
        pairing = tuple(F(dot(p4, metric_apply(r, oldmetric4)), 16) for r in oldroots)
        signs = tuple(F(dot(p4, metric_apply(a4, oldmetric4)), 32) for a4 in original_anchors4)
        coordinates = old_coordinate_basis(tuple(F(x, 4) for x in p4))
        assert profile["normal_class"] == CLASSES[index]
        assert list(pairing) == profile["root_pairings"]
        assert list(signs) == profile["signs"]
        assert stringify(coordinates) == profile["projection_basis_coordinates"]
        assert str(norm) == profile["projection_squared_norm"]
        assert str(5 - norm) == profile["residual_squared_norm"]
        profile_binding.append({"old_profile": index, "name": NAMES[index], **profile})
    expected_old_gram = [[F(dot(profiles4[i], metric_apply(profiles4[j], oldmetric4)), 32)
                         for j in range(14)] for i in range(14)]
    assert stringify(expected_old_gram) == frozen["core_counts"]["projection_gram"]
    assert tuple(primary["root_basis_indices"]) == (0, 1, 2, 3, 4, 6, 7)
    expected_old_basis_gram = [[F(dot(oldroots[i], metric_apply(oldroots[j], oldmetric4)), 4)
                                for j in (0, 1, 2, 3, 4, 6, 7)]
                               for i in (0, 1, 2, 3, 4, 6, 7)]
    assert expected_old_basis_gram == primary["root_basis_gram"]
    assert [case["old_regime_index"] for case in production["cases"]] == [x[0] for x in LABELS]
    assert [i for i, row in enumerate(frozen["core_counts"]["regimes"])
            if sum(row["high_presence"]) + row["middle_count"] == 2] == [x[0] for x in LABELS]
    assert production["remaining_old_profile_ids"] == list(REMAINING)
    extensions = {12: frozen["middle_extension"]}
    extensions.update({row["anchor_profile"]: row for row in frozen["high_extensions"]})
    for selected, extension in extensions.items():
        old_pairings = frozen["original_profiles"][selected]["root_pairings"]
        assert [F(x) + old_pairings[j] for x, j in
                zip(extension["remaining_root_pairing_sums"][:7], (0, 1, 2, 3, 4, 6, 7))] == [
                    -12, 9, 9, 12, 0, 8, 10]
    audit_cases = []
    label_binding = []
    total_reasons = Counter({reason: 0 for reason in REASON_ORDER})
    total_accepted = 0
    for (regime_index, ids, old_count), observed in zip(LABELS, production["cases"]):
        regime = frozen["core_counts"]["regimes"][regime_index]
        assert [int(i in ids) for i in (0, 2, 9, 11)] == regime["high_presence"]
        assert ids.count(12) == regime["middle_count"]
        assert regime["count_vector_count"] == len(regime["count_vectors"]) == old_count
        assert observed["chosen_old_profiles"] == list(ids)
        assert observed["inherited_old_count_vector_count"] == old_count
        selected_counts = [ids.count(i) for i in range(14)]
        assert observed["selected_old_profile_counts"] == selected_counts
        expected = expected_case(ids, profiles4, delta_old4, oldroots)
        assert stringify(expected["residual_anchor_gram"]) == regime["high_middle_residual_gram"]
        for key in ("residual_anchor_gram", "root_basis_gram", "root_rank", "root_count",
                    "root_lattice", "anchor_basis_coordinates", "anchor_gram", "remaining_good_sizes"):
            assert stringify(expected[key]) == observed[key], (regime_index, key)
        assert str(expected["determinant"]) == observed["root_lattice_determinant"]
        rank_extra = expected["root_rank"] - 7
        assert observed["residual_anchor_rank"] == rank_extra
        assert observed["root_basis_order"] == ["f0", "f1", "f2", "f3", "c1", "c3", "q"] + [
            "delta_anchor_" + str(i) for i in range(rank_extra)]
        generators4 = expected["generators4"]
        metric4 = expected["metric4"]
        roots4 = [tuple(sum(c * g[i] for c, g in zip(root, generators4))
                        for i in range(len(metric4))) for root in observed["roots"]]
        assert len(roots4) == len(set(roots4)) == expected["root_count"]
        assert set(roots4) == expected["rootset4"]
        if rank_extra == 1:
            relation = int(expected["residual_anchor_gram"][0][1] / expected["residual_anchor_gram"][0][0])
            second_delta4 = delta_old4[ids[1]] + (4 * relation,)
            dependent = expected["basis_coordinates"](scale(second_delta4, 3))
            assert stringify(dependent) == observed["dependent_second_root_basis_coordinates"]
            assert all(x.denominator == 1 for x in dependent)
        else:
            assert observed["dependent_second_root_basis_coordinates"] is None
        anchor_values = [[F(dot(a4, metric_apply(g4, metric4)), 64) for g4 in generators4]
                         for a4 in expected["actual_anchors4"]]
        assert stringify(anchor_values) == observed["anchor_root_pairings"]
        target = [F(x) for x in (-12, 9, 9, 12, 0, 8, 10)]
        full_new_targets = []
        for i in range(rank_extra):
            extension = extensions[ids[i]]
            full_new_targets.append(F(extension["remaining_root_pairing_sums"][-1]) + anchor_values[i][7 + i])
        target += full_new_targets
        remaining_target = [x - a - b for x, a, b in zip(target, anchor_values[0], anchor_values[1])]
        assert stringify(remaining_target) == observed["remaining_root_pairing_sums"]
        virtual4 = None
        virtual_coordinates = None
        if ids in ((0, 9), (2, 11)):
            virtual4 = profiles4[12] + (-4, 4)
            virtual_coordinates = expected["basis_coordinates"](scale(virtual4, 3))
            assert F(dot(virtual4, metric_apply(virtual4, metric4)), 32) == 5
            assert [F(dot(virtual4, metric_apply(a4, metric4)), 32)
                    for a4 in expected["actual_anchors4"]] == [1, -1]
        assert stringify(virtual_coordinates) == observed["virtual_middle_basis_coordinates"]
        assert (virtual4 is not None) == observed["virtual_middle_pairing_is_only_recorded_not_filtered"]
        old_profile_source_sha = hashes["local_graph_three_double.json"]
        label_binding.append({
            "old_regime_index": regime_index, "chosen_old_profiles": list(ids),
            "selected_old_profile_counts": selected_counts,
            "inherited_old_count_vector_count": old_count,
            "high_presence": regime["high_presence"], "middle_count": regime["middle_count"],
            "source_sha256": old_profile_source_sha,
        })
        assert len(expected["candidates"]) == len(observed["candidates"]) == observed["candidate_count"] == 36
        retained_expected = []
        full_candidates = []
        for rebuilt, candidate in zip(expected["candidates"], observed["candidates"]):
            for key in ("old_profile", "normal_class", "anchor_signs", "actual_anchor_inner_products",
                        "projection_basis_coordinates", "root_basis_pairings", "projection_squared_norm",
                        "residual_squared_norm", "accepted", "reject_reasons"):
                assert stringify(rebuilt[key]) == candidate[key], (regime_index, rebuilt["old_profile"], rebuilt["anchor_signs"], key)
            bad_pairs = dict(rebuilt["bad_root_ambient_pairings"])
            invalid = [{"root_index": i, "pairing": str(bad_pairs[r])}
                       for i, r in enumerate(roots4) if r in bad_pairs]
            assert candidate["invalid_root_pairings"] == invalid
            if virtual4 is not None:
                virtual_pairing = F(dot(rebuilt["ambient_projection_coordinates_times_12"],
                                        metric_apply(virtual4, metric4)), 96)
                assert str(virtual_pairing) == candidate["virtual_middle_inner_product"]
                rebuilt["virtual_middle_inner_product"] = virtual_pairing
            else:
                assert "virtual_middle_inner_product" not in candidate
            total_reasons.update(rebuilt["reject_reasons"])
            public = {k: v for k, v in rebuilt.items() if k != "bad_root_ambient_pairings"}
            public["invalid_root_pairings"] = invalid
            full_candidates.append(public)
            if rebuilt["accepted"]:
                retained_expected.append(rebuilt)
        assert len(retained_expected) == len(observed["profiles"]) == observed["profile_count"]
        total_accepted += len(retained_expected)
        for rebuilt, retained in zip(retained_expected, observed["profiles"]):
            assert retained["same_type_capacity"] == rebuilt["same_type_capacity"]
            assert retained == {**observed["candidates"][expected["candidates"].index(rebuilt)],
                                "same_type_capacity": rebuilt["same_type_capacity"]}
        actual_class_counts = [sum(r["normal_class"] == i for r in retained_expected) for i in range(5)]
        assert observed["profile_counts_by_normal_class"] == actual_class_counts
        virtual_support = (sorted({r["virtual_middle_inner_product"] for r in retained_expected})
                           if virtual4 is not None else None)
        assert stringify(virtual_support) == observed["virtual_middle_pairings_on_retained_profiles"]
        type_gram = [[F(dot(a["ambient_projection_coordinates_times_12"],
                            metric_apply(b["ambient_projection_coordinates_times_12"], metric4)), 288)
                      for b in retained_expected] for a in retained_expected]
        assert stringify(type_gram) == observed["projection_gram"]
        reason_counts = {reason: sum(reason in r["reject_reasons"] for r in expected["candidates"])
                         for reason in REASON_ORDER}
        assert observed["reject_reason_counts"] == reason_counts
        audit_cases.append({
            "old_regime_index": regime_index, "chosen_old_profiles": list(ids),
            "root_rank": expected["root_rank"], "root_count": expected["root_count"],
            "root_lattice": expected["root_lattice"], "root_basis_gram": expected["root_basis_gram"],
            "root_set_equality_verified": True, "remaining_good_sizes": expected["remaining_good_sizes"],
            "full_52_new_root_pairing_targets": full_new_targets,
            "remaining_root_pairing_sums": remaining_target,
            "candidate_count": 36, "profile_count": len(retained_expected),
            "profile_counts_by_normal_class": actual_class_counts,
            "reject_reason_counts": reason_counts,
            "virtual_middle_basis_coordinates": virtual_coordinates,
            "virtual_middle_pairings_on_retained_profiles": virtual_support,
            "candidates": full_candidates, "projection_gram": type_gram,
        })
    assert sum(row[2] for row in LABELS) == 389
    assert production["case_count"] == len(audit_cases) == 11
    assert production["candidate_count"] == 396
    output = {
        "status": "PASS",
        "method": "Independent explicit A3+A3+A1 ambient coordinates, integer-scaled reflections, and direct 1x1/2x2 residual projection equations; no production helper imports.",
        "cpu_hard_limit_seconds_including_imports_and_output": 2,
        "mathematical_python_execution_count_in_this_audit": 2,
        "first_failed_execution_cpu_seconds": None,
        "first_failed_execution_cpu_seconds_upper_bound": 2,
        "pre_python_uv_failure_is_separate": True,
        "source_bindings_sha256": hashes,
        "production_py_sha256": sha256((HERE / (PREFIX + ".py")).read_bytes()).hexdigest(),
        "production_json_sha256": sha256(production_bytes).hexdigest(),
        "complete_fourteen_profile_binding": profile_binding,
        "complete_eleven_label_binding": label_binding,
        "case_count": 11, "candidate_count": 396,
        "accepted_candidate_count": total_accepted,
        "reject_reason_counts": dict(total_reasons),
        "inherited_K2_count_vector_count_not_reenumerated": 389,
        "two_actual_anchor_constraints_verified_in_every_case": True,
        "frozen_mean_data_rebased_and_two_actual_points_subtracted_once": True,
        "cpu_seconds_before_output_including_imports": time.process_time(),
        "cases": audit_cases,
    }
    (HERE / (PREFIX + "_audit_projection.json")).write_text(json.dumps(stringify(output), indent=2) + "\n")
    print(json.dumps({"status": "PASS", "case_count": 11, "candidate_count": 396,
                      "accepted_candidate_count": total_accepted,
                      "reject_reason_counts": dict(total_reasons)}), flush=True)
    usage = resource.getrusage(resource.RUSAGE_SELF)
    print(json.dumps({"cpu_seconds_after_json_and_summary_output_including_imports":
                      usage.ru_utime + usage.ru_stime}), flush=True)


if __name__ == "__main__":
    try:
        audit_main()
    except BaseException:
        usage = resource.getrusage(resource.RUSAGE_SELF)
        print(json.dumps({"status": "FAILED", "cpu_seconds_including_imports":
                          usage.ru_utime + usage.ru_stime}), flush=True)
        raise
