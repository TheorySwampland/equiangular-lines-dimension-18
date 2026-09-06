"""One exact pair certificate for the sole surviving source-235 frame leaf."""

import resource
import signal


def expire(signum, frame):
    raise RuntimeError("One process CPU second including imports and output")


signal.signal(signal.SIGPROF, expire)
usage = resource.getrusage(resource.RUSAGE_SELF)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 1 - usage.ru_utime - usage.ru_stime))

import hashlib
import json
from fractions import Fraction as F
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = WORK / "spectral_number_field_pair_support_extension.json"
assert not OUTPUT.exists(), "A replay requires a fresh output path"
input_hash = {}


def read(name, expected, parse=True):
    raw = (WORK / name).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == expected, name
    input_hash[name] = digest
    return json.loads(raw) if parse else raw


def mul(a, b):
    result = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            result[i + j] += x * y
    return result


def power(a, exponent):
    result = [F(1)]
    for _ in range(exponent):
        result = mul(result, a)
    return result


def evaluate(a, x):
    result = F(0)
    for coefficient in reversed(a):
        result = result * x + coefficient
    return result


def compose(a, affine):
    result = [F(0)]
    for coefficient in reversed(a):
        result = mul(result, affine)
        result[0] += coefficient
    while len(result) > 1 and not result[-1]:
        result.pop()
    return result


def remainder(a, monic):
    result = list(map(F, a))
    while len(result) >= len(monic):
        scale = result[-1]
        shift = len(result) - len(monic)
        for j, coefficient in enumerate(monic):
            result[shift + j] -= scale * coefficient
        result.pop()
    return result + [F(0)] * (len(monic) - 1 - len(result))


def rref(matrix, width):
    rows = [list(map(F, row)) for row in matrix]
    pivots = []
    for column in range(width):
        found = next((i for i in range(len(pivots), len(rows)) if rows[i][column]), None)
        if found is None:
            continue
        i = len(pivots)
        rows[i], rows[found] = rows[found], rows[i]
        divisor = rows[i][column]
        rows[i] = [value / divisor for value in rows[i]]
        for j in range(len(rows)):
            if j != i and rows[j][column]:
                scale = rows[j][column]
                rows[j] = [a - scale * b for a, b in zip(rows[j], rows[i])]
        pivots.append(column)
    return rows, pivots


frame = read("spectral_number_field_projection_frame_extension.json",
             "0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7")
frame_audit = read("spectral_number_field_projection_frame_extension_audit.json",
                   "e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802")
cross = read("spectral_number_field_cross_factor_extension.json",
             "6b1f6e94272e3e900d26c94d421471714c5be6611753ba3b1ac41be1d8b82e40")
cross_audit = read("spectral_number_field_cross_factor_extension_audit.json",
                   "553f1c3c6a9f93044d81c563d1d00d0fe836ea73bcb40bf97c6f29d2ffafbe99")
read("spectral_number_field_cross_factor_extension.py",
     "e66acd4445764cf8c2d07c6a944381861712740e5e1e338172524c1569fff5c1", False)
read("spectral_number_field_cross_factor_extension.md",
     "dafe18f9179321255f06e7940c347473e2e6bc8f7bb48df6f696bbbf199cd36c", False)
read("spectral_number_field_cross_factor_extension_audit.py",
     "22d9cb7f744be676991d7ef6ac0e5b13fa712270c35e17f3951ef06962a7ba9d", False)
rank_one = read("spectral_rank_one_odd.json",
                "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e")
rank_one_audit = read("spectral_rank_one_odd_audit.json",
                      "3c956ae78b189783dba84ca8109ce67d5e0f3718d0e7308eeaf5f606faa8080a")
for name, digest in (
    ("spectral_number_field_projection_frame_extension.py", "8482ff0b887872f3d9273e3b130266b19e06cdfea57dee686ca43772a6e98800"),
    ("spectral_number_field_projection_frame_extension_audit.py", "18f8e94ea88491db2e26588e929f57567351b7ae01eda05b6792981723c7f228"),
    ("spectral_rank_one_odd.py", "839ef550a6500354edfa53fed791850e9a65d4af45f14c7ef12aa966c2af38fa"),
    ("spectral_rank_one_odd_audit.py", "16d3154986c03bd5f469d9a8b61b3eacb966dd9cd782fa03fb9643647e257a6c"),
):
    read(name, digest, False)
assert frame["assessment_complete"] and frame_audit["audit_complete"]
assert frame_audit["all_selected_parents_audited"]
assert frame_audit["expected_output_sha256"] == input_hash["spectral_number_field_projection_frame_extension.json"]
assert cross["assessment_complete"] and cross_audit["audit_complete"]
assert cross["complete_inherited_surviving_leaf_coverage_verified"]
assert cross_audit["complete_inherited_surviving_leaf_coverage_verified"]
assert cross_audit["all_producer_count_magnitude_and_orthogonality_claims_verified"]
assert not cross["excluded"] and not cross_audit["source235_excluded"]
assert rank_one["assessment_complete"] and rank_one_audit["audit_complete"]
assert rank_one_audit["artifact_sha256"]["spectral_rank_one_odd.json"] == input_hash["spectral_rank_one_odd.json"]
for name, digest in cross["input_sha256"].items():
    if name in input_hash:
        assert input_hash[name] == digest
for name, digest in cross_audit["verified_input_sha256"].items():
    if name in input_hash:
        assert input_hash[name] == digest
assert cross["producer_sha256"] == input_hash["spectral_number_field_cross_factor_extension.py"]
assert cross_audit["auditor_sha256"] == input_hash["spectral_number_field_cross_factor_extension_audit.py"]

parent = next(p for p in frame["candidate"] if p["source_id"] == 235)
audited_parent = next(p for p in frame_audit["candidate"] if p["source_id"] == 235)
assert parent["complete"] and audited_parent["audit_complete"]
assert audited_parent["complete_feasible_class_coverage_verified"]
assert not parent["excluded"] and not audited_parent["excluded"]
assert len(parent["branch"]) == len(audited_parent["branch"]) == 1
leaf, audited_leaf = parent["branch"][0], audited_parent["branch"][0]
assert leaf["norm_joint_class_index"] == audited_leaf["norm_joint_class_index"] == cross["norm_joint_class_index"] == 9
assert leaf["number_field_class_index"] == audited_leaf["number_field_class_index"] == cross["number_field_class_index"] == 0
assert leaf["configuration"]["status"] == audited_leaf["configuration"]["status"] == "rationally feasible"
binding = leaf["inherited_projection_identity"]
assert binding == audited_leaf["inherited_projection_identity"] == cross["inherited_projection_identity"] == cross_audit["inherited_projection_identity"]
assert audited_leaf["full_projection_source_and_support_case_binding_verified"]
assert audited_leaf["square_root_source_and_square_identity_verified"]
assert audited_leaf["trace_form_and_inverse_verified"]
assert audited_leaf["all_frame_outer_products_and_target_verified"]
allowed = leaf["allowed_deletion_index"]
assert allowed == audited_leaf["allowed_deletion_index"] == cross["allowed_deletion_index"] == cross_audit["allowed_deletion_index"]
assert allowed == parent["retained_union_deletion_index"] == audited_parent["retained_union_deletion_index"]
assert allowed == [1, 9, 10, 33, 82, 169, 261, 338, 360, 434, 519]
position = {value: i for i, value in enumerate(allowed)}
ordinary = read(parent["ordinary_record_file"], parent["ordinary_record_sha256"])
assert ordinary["complete"] and ordinary["origin"]["original_source_id"] == 235
assert cross["input_sha256"][parent["ordinary_record_file"]] == input_hash[parent["ordinary_record_file"]]
columns = [ordinary["deck"][i] + extra for i, extra in zip(allowed, leaf["frame_column_by_allowed_index"])]
target = ordinary["target"] + leaf["frame_target"]
assert columns == cross["count"]["full_ordinary_plus_frame_column_by_allowed_index"]
assert target == cross["count"]["full_ordinary_plus_frame_target"]
assert columns == cross_audit["count"]["full_original_column_in_allowed_order"]
assert target == cross_audit["count"]["full_original_target"]
width, height = len(allowed), len(target)
assert (width, height) == (11, 13)
identity = cross["count"]["four_original_row_identity"]
specification = [({169: 1, 360: 1}, 0), ({82: 1, 519: 2}, 2),
                 ({33: 1, 360: -1, 434: 1}, 2), ({261: 1, 360: 1, 434: -1, 519: -1}, -3)]
assert len(identity) == 4
for item, (sparse, rhs) in zip(identity, specification):
    multiplier = list(map(F, item["original_row_multiplier"]))
    assert len(multiplier) == height
    coefficient = [sum(a * b for a, b in zip(multiplier, column)) for column in columns]
    assert coefficient == item["coefficient_in_allowed_order"] == [sparse.get(i, 0) for i in allowed]
    assert sum(a * b for a, b in zip(multiplier, target)) == item["target"] == rhs
zero_multiplier = [F(identity[1]["original_row_multiplier"][a]) / 2
                   + F(identity[2]["original_row_multiplier"][a])
                   + F(identity[3]["original_row_multiplier"][a]) for a in range(height)]
zero_coefficient = [sum(a * b for a, b in zip(zero_multiplier, column)) for column in columns]
assert zero_coefficient == [F(1) if i in (33, 261) else F(1, 2) if i == 82 else F(0) for i in allowed]
assert sum(a * b for a, b in zip(zero_multiplier, target)) == 0
forced_zero = [33, 82, 169, 261, 360]
count_rows = [[column[a] for column in columns] + [target[a]] for a in range(height)]
unique_rows, unique_pivots = rref(count_rows + [[int(i == z) for i in allowed] + [0] for z in forced_zero], width)
assert unique_pivots == list(range(width))
assert all(not any(row) for row in unique_rows[width:])
counts = [row[-1] for row in unique_rows[:width]]
assert counts == cross["count"]["unique_nonnegative_count_in_allowed_order"]
assert counts == cross_audit["count"]["unique_nonnegative_count_in_allowed_order"]
assert counts == [10, 33, 12, 0, 0, 0, 0, 1, 0, 2, 1]
assert all(sum(n * column[a] for n, column in zip(counts, columns)) == target[a] for a in range(height))

q = [F(value) for value in reversed(parent["factor_polynomial_descending"])]
assert q == [-838, 283, -30, 1]
m = q
for root in (-5, 11, 13, 15):
    m = mul(m, [-root, 1])
assert list(reversed(m)) == parent["minimal_polynomial_descending"] == audited_parent["minimal_polynomial_descending"]
normalized_m = [value / 128 for value in compose(m, [11, 2])]
assert list(reversed(normalized_m)) == list(map(F, ordinary["squarefree"]))
normalized_q = [value / 8 for value in compose(q, [11, 2])]
expected_f = mul(mul(mul([F(2)], power([0, 1], 10)), power([-1, 1], 3)), [-2, 1])
expected_f = mul(expected_f, normalized_q)
assert list(reversed(expected_f)) == list(map(F, ordinary["F_coefficient"]))
assert ordinary["eleven_multiplicity"] == 11 and ordinary["distinct_eigenvalue_count"] == 7
derivative = [i * m[i] for i in range(1, len(m))]
derivative_values = {root: evaluate(derivative, root) for root in (11, 13, 15)}
assert derivative_values == {11: -3072, 13: 2304, 15: 5120}
q_values = {root: evaluate(q, root) for root in (11, 13, 15)}
assert q_values == {11: -24, 13: -32, 15: 32}
q_mod5 = [int(value) % 5 for value in q]
assert all(evaluate(q_mod5, x) % 5 for x in range(5))
q_discriminant = 18 * q[2] * q[1] * q[0] - 4 * q[2] ** 3 * q[0] + q[2] ** 2 * q[1] ** 2 - 4 * q[1] ** 3 - 27 * q[0] ** 2
assert q_discriminant > 0

r1_parent = next(p for p in rank_one["candidate"] if p["source_id"] == 235)
assert r1_parent["record_file"] == parent["ordinary_record_file"]
assert r1_parent["record_sha256"] == parent["ordinary_record_sha256"]
assert r1_parent["minimal_polynomial_descending"] == parent["minimal_polynomial_descending"]
assert binding["family"] == "rank_one" and binding["source_file"] == "spectral_rank_one_odd.json"
assert binding["source_sha256"] == input_hash[binding["source_file"]]
assert binding["projection_joint_class_index"] == 1
assert set(allowed) <= set(r1_parent["joint_class"][1]["allowed_deletion_index"])
assert r1_parent["simple_integer_eigenvalue"] == [15]
r1_root = next(item for item in r1_parent["root"] if item["eigenvalue"] == 15)
assert r1_root["diagonal"][1] == cross["rational_root"]["projector_diagonal_in_allowed_order"][position[1]] == 0
assert F(cross["rational_root"]["normalized_rational_magnitude_in_allowed_order"][position[1]]) == 0

pair_types = [338, 1]
q_deletion = {i: list(map(F, reversed(ordinary["deck"][i]))) for i in pair_types}
h = {i: [64 * value for value in compose(q_deletion[i], [F(-11, 2), F(1, 2)])] for i in pair_types}
beta = {i: list(map(F, leaf["beta_ascending"][str(i)])) for i in pair_types}
assert beta[1] == [1, 0, 0] and beta[338] == [F(55, 6), F(-19, 12), F(1, 12)]
assert leaf["representative_deletion_index"] == audited_leaf["representative_deletion_index"] == 1
for i in pair_types:
    assert remainder(mul(h[1], mul(beta[i], beta[i])), q) == remainder(h[i], q)
assert any(remainder(h[1], q))
assert any(remainder(h[338], q))
projector_zero_specification = [(338, 11), (338, 13), (1, 15)]
projector_zero = []
for i, root in projector_zero_specification:
    q_value = evaluate(q_deletion[i], F(root - 11, 2))
    h_value = evaluate(h[i], root)
    diagonal = h_value / derivative_values[root]
    assert q_value == h_value == diagonal == 0
    projector_zero.append({"deletion_index": i, "eigenvalue": root,
                           "Q_at_normalized_eigenvalue": str(q_value),
                           "h_at_eigenvalue": str(h_value),
                           "minimal_derivative_at_eigenvalue": str(derivative_values[root]),
                           "orthogonal_projector_diagonal": str(diagonal)})
trace_form = [list(map(F, row)) for row in leaf["trace_form"]]
moment = [trace_form[0][0], trace_form[0][1], trace_form[0][2], trace_form[1][2]]
assert moment == [F(value, 782) for value in (53, 517, 5235, 55153)]
weighted_product = mul([5, 1], beta[338])
assert weighted_product == [F(550, 12), F(15, 12), F(-14, 12), F(1, 12)]
c = sum(a * b for a, b in zip(weighted_product, moment))
assert c == 2 and c not in (-1, 1)
assert counts[position[338]] == 1 and counts[position[1]] == 10

result = {
    "assessment_complete": True,
    "independent_audit_complete": False,
    "source_id": 235,
    "scope": "Only the prescribed pair (338,1) in source235's sole surviving leaf (235,9,0)",
    "norm_joint_class_index": 9,
    "number_field_class_index": 0,
    "inherited_projection_identity": binding,
    "incoming_feasible_frame_leaf_identity": [[235, 9, 0]],
    "complete_inherited_surviving_leaf_coverage_verified": True,
    "inherited_frame_audit_covers_all_parent_alternatives": True,
    "inherited_projection_source_and_support_case_binding_verified": True,
    "allowed_deletion_index": allowed,
    "process_cpu_budget_seconds_including_import_and_output": 1,
    "numerical_production_launch_count": 1,
    "single_core": True,
    "linear_programs_run": 0,
    "integer_count_search_run": False,
    "signed_sum_vectors_enumerated": 0,
    "pair_count_evaluated": 1,
    "all_pair_search_run": False,
    "graph_search_run": False,
    "new_square_class_decision_or_factorization_run": False,
    "count": {
        "full_ordinary_plus_frame_column_by_allowed_index": columns,
        "full_ordinary_plus_frame_target": target,
        "four_original_row_identity": identity,
        "all_four_original_row_multiplier_identities_verified": True,
        "additional_nonnegative_zero_sum_original_row_multiplier": list(map(str, zero_multiplier)),
        "additional_nonnegative_zero_sum_coefficient_in_allowed_order": list(map(str, zero_coefficient)),
        "additional_nonnegative_zero_sum_target": 0,
        "forced_zero_count_deletion_index": forced_zero,
        "rank_after_forced_zero_rows": len(unique_pivots),
        "unique_nonnegative_count_in_allowed_order": list(map(int, counts)),
        "all_original_count_equations_verified": True,
        "required_pair_type_count": {"338": 1, "1": 10},
    },
    "spectrum": {
        "characteristic_polynomial_factorization": "(x+5)^41 (x-11)^11 (x-13)^3 (x-15) (x^3-30x^2+283x-838)",
        "ordinary_F_factorization": "2 t^10 (t-1)^3 (t-2) (t^3+3t^2/2-7t/2-3)",
        "ordinary_F_factorization_verified": True,
        "ordinary_squarefree_and_minimal_polynomial_identity_verified": True,
        "minimal_polynomial_descending": list(map(int, reversed(m))),
        "factor_polynomial_descending": list(map(int, reversed(q))),
        "q_irreducible_by_no_root_mod5": True,
        "q_discriminant": str(q_discriminant),
        "q_has_three_distinct_real_roots": True,
        "rational_eigenvalue_multiplicity": {"-5": 41, "11": 11, "13": 3, "15": 1},
        "cubic_root_multiplicity": 1,
        "minimal_derivative_at_rational_eigenvalue": {str(k): str(v) for k, v in derivative_values.items()},
    },
    "switching": {
        "common_rational_coordinate_switch_valid_for_all_allowed_types": True,
        "same_coordinate_switch_sign_at_all_cubic_embeddings": True,
        "frozen_full_beta_square_certificate_verified_by_bound_frame_audit": True,
        "prescribed_pair_beta_square_identity_rechecked": True,
        "reference_deletion_index": 1,
        "reference_h_nonzero_mod_cubic": True,
        "reason": "In K=Q(theta), a simple-root eigenvector normalized at a present type1 coordinate has coordinate ratio whose square is beta_type^2. Hence each ratio is one rational sign times beta_type. The rational diagonal switch uses this same sign in every embedding and makes every coordinate equal its type beta.",
        "rational_eigenvalue_sign_alignment_used": False,
        "rational_eigenvector_magnitude_normalization_used": False,
    },
    "pair": {
        "deletion_index": pair_types,
        "distinct_coordinates_forced_by_different_positive_count_types": True,
        "Q_descending_by_deletion_index": {str(i): list(map(int, reversed(q_deletion[i]))) for i in pair_types},
        "h_ascending_by_deletion_index": {str(i): list(map(str, h[i])) for i in pair_types},
        "beta_ascending_by_deletion_index": {str(i): list(map(str, beta[i])) for i in pair_types},
        "zero_orthogonal_projector_diagonal": projector_zero,
        "E11_and_E13_entire_row_zero_at_type338": True,
        "E15_entire_column_zero_at_type1": True,
        "weighted_cubic_projector_definition": "C=(Sprime+5I)Eq; Cij=Tr_K((h1(theta)/mprime(theta))*(theta+5)*beta_i*beta_j)",
        "trace_weight_moment_degree_0_through_3": list(map(str, moment)),
        "weighted_beta_product_ascending": list(map(str, weighted_product)),
        "weighted_cubic_projector_entry": str(c),
        "forced_seidel_off_diagonal_entry": str(c),
        "contradiction_to_off_diagonal_in_minus_one_plus_one": True,
    },
    "excluded": True,
    "new_excluded_parent_source_id": [235],
    "limitation": "Only source235 is assessed; no baseline, other parent, additional pair, or graph is searched. Parent exclusion inherits complete audited frame coverage.",
    "input_sha256": input_hash,
    "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
}
usage = resource.getrusage(resource.RUSAGE_SELF)
result["process_cpu_seconds_including_import_before_output"] = usage.ru_utime + usage.ru_stime
OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
usage = resource.getrusage(resource.RUSAGE_SELF)
assert usage.ru_utime + usage.ru_stime < 1
print(json.dumps({"assessment_complete": True, "new_excluded_parent_source_id": [235],
                  "pair": pair_types, "forced_entry": str(c),
                  "process_cpu_seconds_including_import_and_output": usage.ru_utime + usage.ru_stime,
                  "output": OUTPUT.name}), flush=True)
