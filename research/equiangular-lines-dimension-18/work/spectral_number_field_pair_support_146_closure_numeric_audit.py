"""Independent two-second scalar audit of the later source146 closure.

The six B24 artifacts remain immutable. Their full count-space, cubic-frame,
projector, and 212-case arithmetic is inherited without replay. Fresh work is
restricted to the selected three-type kernel, one twelve-column functional,
the new forced count vector, Cauchy scalar margins, and rank/support constants.
No graph, fourteen-by-fourteen matrix, Gram factor, or inverse is constructed.
The final graph and pseudoinverse implications have a separate theory audit.
"""

import os
import resource
import signal
import time

CPU_LIMIT = 2.0
WORK_LIMIT = 1.5
resource.setrlimit(resource.RLIMIT_CPU, (2, 2))


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


def hard_expire(signum, frame):
    os._exit(124)


OLD_HANDLER = signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(0.001, WORK_LIMIT - time.process_time()))

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path


FROZEN = {
    "spectral_number_field_pair_support_146_preflight.py": "83e916180af5e9eca89c683da8cd079f1e8641840d88b33f764e74e53110e7e5",
    "spectral_number_field_pair_support_146_preflight.json": "add454d71456650c192b4935311dda9cee30d5e089ca679132df58a98c552b31",
    "spectral_number_field_pair_support_146_preflight.md": "5f542b5e7c25dfe8b10ca1fea7bf76edf69395aecfce9d67d5d6f9a718f0f296",
    "spectral_number_field_pair_support_146_preflight_audit.md": "27a7ecb09cab91f1955722b053f7fe340eebcbd41f2cfd1299ecfd252af07a83",
    "spectral_number_field_pair_support_146_preflight_numeric_audit.py": "fc14f98c5d25f1c5786e3d62bb5342448eb549bed9d42197d3592e7f57566941",
    "spectral_number_field_pair_support_146_preflight_numeric_audit.json": "231fba96790114e1e48d3326f924f95607b66afee098fe6b64bdef5ef5f07bb0",
    "spectral_number_field_pair_support_146_followon_audit.md": "6ab3b4f95560ad7a8f1c7666cd6634029ea3117c94b9a791a608667640006838",
    "spectral_number_field_pair_support_146_closure_audit.md": "e6efd5a5c9ef4be683869e6819c8bd525205d2831b9702c29a89c9d77dbd0232",
    "spectral_number_field_cross_factor.py": "4e0ef95b3ad1b2d884ee97fd57dc768e982e83f786125dcda1fd200dcc067733",
    "spectral_number_field_cross_factor.json": "d70ed751810d63b4aceed1de5d1a39436235f45dd82b300ee831c0bbaf08072c",
    "spectral_number_field_cross_factor_audit.py": "3d50166cff3aa59e4f1dc6b229afe9ec286426ec0cfdba72bf6b795bd11a6d72",
    "spectral_number_field_cross_factor_audit.json": "1e59e4eecc51ba31e47ddc32dc93126313e3d25fad865eb896018b792612e802",
    "spectral_number_field_projection_frame_extension.py": "8482ff0b887872f3d9273e3b130266b19e06cdfea57dee686ca43772a6e98800",
    "spectral_number_field_projection_frame_extension.json": "0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7",
    "spectral_number_field_projection_frame_extension_audit.py": "18f8e94ea88491db2e26588e929f57567351b7ae01eda05b6792981723c7f228",
    "spectral_number_field_projection_frame_extension_audit.json": "e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802",
}
PRODUCER = "spectral_number_field_pair_support_146_closure.py"
PRODUCTION = "spectral_number_field_pair_support_146_closure.json"
ALLOWED = [0, 2, 3, 10, 12, 16, 25, 29, 44, 101, 110, 132]
IDENTITY = {"inherited_branch_index": 1, "support_case_index": 2, "family": "rank_one",
            "source_file": "spectral_rank_one_odd.json",
            "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
            "projection_joint_class_index": 1}


def matrix(value):
    return [list(map(Fraction, row)) for row in value]


def strings(value):
    return [[str(item) for item in row] for row in value]


def dot(left, right):
    assert len(left) == len(right)
    return sum(a * b for a, b in zip(left, right))


def candidate(document):
    matches = [item for item in document["candidate"] if item["source_id"] == 146]
    assert len(matches) == 1
    return matches[0]


def inherit(previous, audited, frame, frame_audit, cross, cross_audit):
    assert previous["preflight_complete"] is True and previous["failure"] is None
    assert audited["audit_complete"] is True and audited["independent_arithmetic_pass"] is True and audited["failure"] is None
    assert previous["source146_excluded"] is False and audited["source146_whole_parent_excluded"] is False
    assert audited["producer_source146_excluded"] is False and audited["w0_retained"] is True
    for item in (previous, audited):
        assert item["source_id"] == 146 and item["norm_joint_class_index"] == 3 and item["number_field_class_index"] == 0
    for key in ("complete_source146_norm3_leaf_coverage_verified", "full_four_parameter_count_space_reverified",
                "full_minimal_derivative_newton_trace_reconstruction_verified", "normalized_rational_projector_diagonal_reverified",
                "all_78_potential_type_pairs_and_212_local_cases_verified", "all_saved_capacity_and_count_bound_certificates_verified",
                "type101_absence_u_zero_verified", "later_w1_branch_excluded", "norm0_exclusion_inherited_without_replaying_arithmetic"):
        assert audited[key] is True, key
    assert audited["type110_occurrence_upper_bound"] == 3 and audited["type132_occurrence_upper_bound"] == 1
    old = audited["reconstruction"]
    assert old["inherited_projection_identity"] == previous["inherited_projection_identity"] == IDENTITY
    assert old["allowed_deletion_index"] == previous["allowed_deletion_index"] == ALLOWED
    assert old["count_parameter_deletion_index"] == [29, 101, 110, 132]
    assert old["count_rank_certificate"]["coefficient_rank"] == old["count_rank_certificate"]["augmented_rank"] == 8
    assert old["count_rank_certificate"]["affine_dimension"] == 4
    assert previous["count_affine_constant_t_u_v_w"] == old["count_affine_constant_t_u_v_w"]
    assert previous["full_count_column_by_allowed_index"] == old["full_count_column_by_allowed_index"]
    assert list(map(Fraction, previous["full_count_target"])) == old["full_count_target"]
    bounds = old["count_cap_necessary_condition"]
    assert bounds == previous["count_cap_necessary_condition"]
    assert bounds["parameter_domain"] == "t,u,v,w are nonnegative integer vertex occurrence counts"
    assert (bounds["u"], bounds["v_lower"], bounds["v_upper"], bounds["w_upper"]) == (0, 1, 3, 1)
    assert (bounds["t_plus_w_lower"], bounds["t_plus_w_upper"], bounds["t_plus_v_plus_2w_lower"]) == (1, 2, 4)
    cap110 = next(item for item in old["same_type_capacity"] if item["deletion_index"] == 110)
    assert cap110["capacity_per_individual_sign"] == 2
    simplex = old["type10_simplex_consequence"]
    assert simplex == previous["type10_simplex_consequence"]
    assert simplex["simplex_span_dimension"] == 3 and simplex["kernel_vector"] == [1, 1, 1, 1]
    assert simplex["two_positive_two_negative_cross_type"] == [0, 16, 29]
    assert simplex["balanced_pattern_projection_squared_norm"] == "1"
    assert simplex["balanced_type_scaled_E11_diagonal"] == {"0": "3", "16": "1", "29": "1"}
    assert old["characteristic_factor_multiplicity"] == {"x+5": 41, "x-7": 1, "x-11": 8, "x-13": 6, "q": 1}
    assert frame["assessment_complete"] and frame_audit["audit_complete"] and frame_audit["all_selected_parents_audited"]
    parent, checked = candidate(frame), candidate(frame_audit)
    assert parent["complete"] and checked["audit_complete"] and checked["complete_feasible_class_coverage_verified"]
    assert parent["excluded"] is checked["excluded"] is False
    expected_branches = [(0, 0, "rationally feasible"), (3, 0, "rationally feasible"), (7, 0, "infeasible")]
    for item in (parent, checked):
        assert [(branch["norm_joint_class_index"], branch["number_field_class_index"], branch["configuration"]["status"])
                for branch in item["branch"]] == expected_branches
    norm3, norm0_branch = parent["branch"][1], parent["branch"][0]
    assert norm3["inherited_projection_identity"] == IDENTITY and norm3["allowed_deletion_index"] == ALLOWED
    assert cross["assessment_complete"] and cross_audit["audit_complete"]
    norm0 = cross_audit["source146_norm0_integrality"]
    for record in (norm0, cross["count_integrality_certificate"]):
        assert record["source_id"] == 146 and record["norm_joint_class_index"] == record["number_field_class_index"] == 0
        assert record["leaf_excluded"] is True and record["source_excluded"] is False
        assert record["inherited_projection_identity"] == norm0_branch["inherited_projection_identity"]
        assert record["allowed_deletion_index"] == norm0_branch["allowed_deletion_index"]
    assert norm0["integer_count_impossible"] is True
    return old, {"source_id": 146, "inherited_projection_identity": IDENTITY,
        "complete_parent_branch_status": [[a, b, c] for a, b, c in expected_branches],
        "norm0_exclusion_inherited": True, "norm7_infeasibility_inherited": True,
        "norm3_complete_original_leaf_inherited": True, "u_zero_and_w_zero_inherited": True,
        "old_78_pair_212_case_arithmetic_replayed": False, "old_full_count_rank_recomputed": False,
        "historical_preflight_whole_parent_exclusion_flag": False}


def fresh_scalars(old, previous):
    beta = matrix(old["beta_ascending_in_allowed_order"])
    gamma = matrix(old["weighted_trace_form"])
    amplitude = old["E7_relative_amplitude_in_allowed_order"]
    assert beta == matrix(previous["beta_ascending_in_allowed_order"]) and len(beta) == 12
    assert gamma == matrix(previous["weighted_trace_form"]) and len(gamma) == 3
    assert all(len(row) == 3 for row in beta + gamma)
    assert amplitude == previous["E7_relative_amplitude_in_allowed_order"] == [0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 2, 2]
    selected = [16, 29, 110]
    indices = [ALLOWED.index(index) for index in selected]
    # Direct nine scalar bilinear evaluations, without constructing the old12-type kernel.
    selected_c = [[sum(beta[i][r] * gamma[r][s] * beta[j][s] for r in range(3) for s in range(3))
                   for j in indices] for i in indices]
    assert selected_c == matrix([[1, 1, -1], [1, "15/7", "-9/7"], [-1, "-9/7", "11/7"]])
    frozen_c = old["weighted_cubic_kernel_in_allowed_order"]
    assert selected_c == [[Fraction(frozen_c[i][j]) for j in indices] for i in indices]
    p11 = [Fraction(old["E11_diagonal_in_allowed_order"][index]) for index in indices]
    p13 = [Fraction(old["E13_diagonal_in_allowed_order"][index]) for index in indices]
    p7 = [Fraction(old["E7_diagonal_in_allowed_order"][index]) for index in indices]
    scaled11, scaled13 = [16 * value for value in p11], [18 * value for value in p13]
    assert scaled11 == [1, 1, 0] and scaled13 == [Fraction(8, 3), Fraction(32, 21), Fraction(44, 21)]
    assert [12 * value for value in p7] == [Fraction(1, 3), Fraction(1, 3), Fraction(4, 3)]
    d16, d110 = scaled13[0], scaled13[2]
    saved_pair110 = next(item for item in old["pair"] if item["type_pair"] == [110, 110])
    saved_same = [item for item in saved_pair110["case"] if item["permitted"] and item["relative_sign_product"] == 1]
    assert len(saved_same) == 1 and saved_same[0]["seidel_sign"] == 1
    same110 = Fraction(1) - selected_c[2][2] - Fraction(amplitude[indices[2]] ** 2, 3)
    assert same110 == Fraction(saved_same[0]["fixed_18E13_entry"]) == Fraction(-40, 21)
    pair_norm = 2 * (d110 + same110)
    assert pair_norm == Fraction(8, 21)
    opposite16 = [Fraction(sign) - selected_c[0][2] + Fraction(amplitude[indices[0]] * amplitude[indices[2]], 3)
                  for sign in (-1, 1)]
    opposite16_margin = [d16 * d110 - value ** 2 for value in opposite16]
    assert opposite16 == [Fraction(2, 3), Fraction(8, 3)]
    assert opposite16_margin[0] >= 0 > opposite16_margin[1] == Fraction(-32, 21)
    pair_cross = 2 * opposite16[0]
    pair_margin = pair_norm * d16 - pair_cross ** 2
    assert pair_cross == Fraction(4, 3) and pair_margin == Fraction(-16, 21)
    functional = list(map(Fraction, ("1/2", "4", "33")))
    evaluations = [a * dot(functional, row) for a, row in zip(amplitude, beta)]
    assert evaluations == [0, 0, 0, 0, 0, 1, 1, 0, 0, -1, -1, 1]
    affine = matrix(old["count_affine_constant_t_u_v_w"])
    full_difference = [left - right for left, right in zip(affine[indices[0]], affine[ALLOWED.index(25)])]
    full_excess = [left - right for left, right in zip(full_difference, [4, 0, 0, -1, 0])]
    assert full_difference == [6, 0, -1, -1, 1] and full_excess == [2, 0, -1, 0, 1]
    reduced = {index: [row[0], row[1], row[3]] for index, row in zip(ALLOWED, affine)}
    assert reduced[3] == [2, -1, 0] and reduced[12] == [-4, 1, 1]
    assert [a + b for a, b in zip(reduced[3], reduced[12])] == [-2, 0, 1]
    difference = [a - b for a, b in zip(reduced[16], reduced[25])]
    assert difference == [6, 0, -1]
    excess = [a - b for a, b in zip(difference, [4, 0, -1])]
    assert excess == [2, 0, 0]
    parameter = [1, 2, 0, 2, 0]
    counts = [dot(row, parameter) for row in affine]
    assert counts == [24, 10, 0, 4, 0, 10, 6, 2, 1, 0, 2, 0]
    assert all(value.denominator == 1 and value >= 0 for value in counts) and sum(counts) == 59
    columns = old["full_count_column_by_allowed_index"]
    target = old["full_count_target"]
    assert len(columns) == 12 and len(target) == 13 and all(len(column) == 13 for column in columns)
    evaluated_target = [sum(count * column[j] for count, column in zip(counts, columns)) for j in range(13)]
    assert evaluated_target == target
    switch = [1, 1, -1]
    switched_minus_j = [[switch[i] * switch[j] * selected_c[i][j] - 1 for j in range(3)] for i in range(3)]
    a, t, b = [Fraction(0), Fraction(0), Fraction(1)], [Fraction(0), Fraction(1), Fraction(0)], list(map(Fraction, ("0", "1", "1/4")))
    assert b == [left + right / 4 for left, right in zip(t, a)]
    correction = [[Fraction(8, 7) * b[i] * b[j] + Fraction(1, 2) * a[i] * a[j] for j in range(3)] for i in range(3)]
    assert correction == switched_minus_j
    assert all(value >= 0 for value in b) and [selected[i] for i, value in enumerate(b) if value == 0] == [16]
    assert all(left >= right / 4 for left, right in zip(b, a))
    selected_count = [int(counts[index]) for index in indices]
    assert selected_count == [10, 2, 2]
    assert dot(selected_count, a) == 2 and dot(selected_count, [value ** 2 for value in a]) == 2
    rank_parts = [6, 3, 1, 1, 1]
    assert rank_parts[0] == old["characteristic_factor_multiplicity"]["x-13"]
    assert rank_parts[1] == old["type10_simplex_consequence"]["simplex_span_dimension"]
    assert rank_parts[2] == old["characteristic_factor_multiplicity"]["x-7"]
    selected_order, rank_upper = sum(selected_count), sum(rank_parts)
    nullity_lower = selected_order - rank_upper
    minimum_singular_size = 4
    assert 3 % 2 == 1 and p7[0] > 0
    singular_component_upper = selected_count[0] // minimum_singular_size
    assert (selected_order, rank_upper, nullity_lower, singular_component_upper) == (14, 12, 2, 2)
    assert selected_order - singular_component_upper == rank_upper
    return {"selected_type_order": selected, "selected_beta_ascending": strings([beta[index] for index in indices]),
        "selected_weighted_cubic_kernel": strings(selected_c), "scaled_E11_diagonal": list(map(str, scaled11)),
        "scaled_E13_diagonal": list(map(str, scaled13)), "scaled_E7_diagonal": [str(12 * value) for value in p7],
        "same_sign_110_inner_product": str(same110),
        "same_sign_110_pair_sum_squared_norm": str(pair_norm),
        "opposite_sign_16_to_110_inner_product": list(map(str, opposite16)),
        "opposite_sign_16_to_110_Cauchy_margin": list(map(str, opposite16_margin)),
        "pair_sum_to_opposite16_inner_product": str(pair_cross), "pair_sum_Cauchy_margin": str(pair_margin),
        "full12_functional_ascending": list(map(str, functional)), "full12_functional_evaluation": list(map(int, evaluations)),
        "count_difference_constant_t_u_v_w": list(map(str, full_difference)),
        "signed_sum_capacity_excess_constant_t_u_v_w": list(map(str, full_excess)),
        "count_difference_constant_t_v": list(map(str, difference)), "signed_sum_capacity_excess_constant_t_v": list(map(str, excess)),
        "forced_parameter_t_u_v_w": parameter[1:], "forced_count_in_allowed_order": list(map(int, counts)),
        "new_count_vector_full13_target_evaluation": list(map(str, evaluated_target)),
        "type_switch": switch, "switched_weighted_kernel_minus_J": strings(switched_minus_j),
        "rank_two_coefficient": ["8/7", "1/2"], "type_a": list(map(str, a)), "type_t": list(map(str, t)), "type_b": list(map(str, b)),
        "selected_count": selected_count, "rank_budget_part": rank_parts, "selected_order": selected_order,
        "rank_upper": rank_upper, "nullity_lower": nullity_lower, "minimum_singular_component_order": minimum_singular_size,
        "maximum_singular_component_count": singular_component_upper, "forced_rank": selected_order - singular_component_upper,
        "singular_component_allowed_type": [16], "a_nonzero_occurrence_count": 2, "entrywise_b_ge_a_over4": True,
        "pseudoinverse_contradiction_theory_dependency": "Full column rank forces zero; b>=a/4 and a nonzero on finite components force strict positivity"}


def compare_producer(current, fresh):
    assert current["closure_complete"] is True and current["failure"] is None
    assert current["source_id"] == 146 and current["norm_joint_class_index"] == 3 and current["number_field_class_index"] == 0
    assert current["inherited_projection_identity"] == IDENTITY and current["allowed_deletion_index"] == ALLOWED
    assert current["inherited_source146_norm3_coverage_verified"] is True
    assert current["inherited_source146_norm0_exclusion_verified"] is True
    assert current["inherited_frame_leaf_status"] == [[0, 0, "closed by older count integrality"], [3, 0, "closed here"], [7, 0, "older frame infeasibility"]]
    assert current["old_B24_whole_parent_flags_preserved_false"] is True
    for key in ("old_212_pair_cases_replayed", "old_count_rank_replayed", "unknown_graph_or_M_matrix_constructed",
                "linear_programs_run", "sign_or_count_assignment_enumerated", "new_square_decision_or_factorization_run",
                "other_parent_arithmetic_run", "independent_numeric_audit_complete", "canonical_exclusion_updated"):
        assert current[key] is False, key
    assert current["source146_norm3_excluded"] is current["source146_whole_parent_excluded"] is True
    assert current["numerical_launch_count"] == 1 and current["single_process_single_core"] is True
    assert current["cpu_limit_seconds_including_import_and_output"] == CPU_LIMIT
    assert current["working_cpu_limit_seconds_including_import"] == WORK_LIMIT
    assert current["selected_type_order"] == fresh["selected_type_order"]
    assert current["selected_weighted_cubic_kernel"] == fresh["selected_weighted_cubic_kernel"]
    for source_key, rebuilt_key in (("selected_16P11_diagonal", "scaled_E11_diagonal"),
                                    ("selected_18P13_diagonal", "scaled_E13_diagonal"),
                                    ("selected_12P7_diagonal", "scaled_E7_diagonal")):
        assert current[source_key] == fresh[rebuilt_key], source_key
    pair = current["same_sign_110_pair_certificate"]
    assert pair["inherited_capacity_per_individual_sign"] == 2
    assert pair["18P13_same_sign_110_pair_entry"] == fresh["same_sign_110_inner_product"]
    assert pair["110_pair_sum_squared_norm"] == fresh["same_sign_110_pair_sum_squared_norm"]
    expected_cases = [{"seidel_sign": sign, "relative_sign_product": -1,
                       "18E13_entry": fresh["opposite_sign_16_to_110_inner_product"][j],
                       "Cauchy_margin": fresh["opposite_sign_16_to_110_Cauchy_margin"][j],
                       "permitted": Fraction(fresh["opposite_sign_16_to_110_Cauchy_margin"][j]) >= 0}
                      for j, sign in enumerate((-1, 1))]
    assert pair["opposite_sign_16_to_110_case"] == expected_cases
    assert pair["16_to_110_pair_sum_inner_product"] == fresh["pair_sum_to_opposite16_inner_product"]
    assert pair["negative_pair_sum_Cauchy_margin"] == fresh["pair_sum_Cauchy_margin"]
    assert pair["cross_factor_functional_ascending"] == fresh["full12_functional_ascending"]
    assert list(map(Fraction, pair["full12_signed_beta_column_evaluation"])) == fresh["full12_functional_evaluation"]
    assert pair["cross_factor_relation"] == "z16+z25-z101-z110+z132=0"
    assert pair["absent_terms"] == [101, 132] and pair["same_sign_pair_z110_multiple_of_epsilon"] == "4-v"
    assert pair["n16_minus_n25_affine_constant_t_u_v_w"] == fresh["count_difference_constant_t_u_v_w"]
    assert pair["capacity_excess_affine_constant_t_u_v_w"] == fresh["signed_sum_capacity_excess_constant_t_u_v_w"]
    assert pair["capacity_excess_after_u_w_zero"] == 2
    assert pair["consequence_after_count_bound"] == "No same-sign110 pair; v=2 with opposite signs and t=2"
    assert current["forced_t_u_v_w"] == fresh["forced_parameter_t_u_v_w"]
    assert current["forced_count_in_allowed_order"] == fresh["forced_count_in_allowed_order"]
    assert current["all13_saved_count_equalities_verified_at_new_count"] is True
    restricted = current["restricted_projector_certificate"]
    assert restricted["selected_type_order"] == fresh["selected_type_order"]
    assert restricted["selected_type_count"] == fresh["selected_count"]
    assert restricted["switch_by_type"] == fresh["type_switch"]
    assert restricted["switched_cubic_kernel_minus_J"] == fresh["switched_weighted_kernel_minus_J"]
    assert matrix(restricted["switched_cubic_kernel"]) == [[value + 1 for value in row] for row in matrix(fresh["switched_weighted_kernel_minus_J"])]
    assert restricted["a_indicator110_by_type"] == fresh["type_a"]
    assert restricted["t_indicator29_by_type"] == fresh["type_t"]
    assert restricted["b_equals_t_plus_a_over4_by_type"] == fresh["type_b"]
    assert restricted["remainder_rank_one_coefficient"] == fresh["rank_two_coefficient"]
    assert restricted["remainder_decomposition_verified"] is True
    assert restricted["Gram_column_budget_by_term"] == {"18P13": 6, "16P11": 3, "12P7": 1, "cubic_remainder": 2}
    for source_key, rebuilt_key in (("subset_size", "selected_order"), ("Gram_column_budget", "rank_upper"),
        ("minimum_nullity", "nullity_lower"), ("minimum_singular_component_size", "minimum_singular_component_order"),
        ("maximum_singular_component_count", "maximum_singular_component_count"), ("forced_rank", "forced_rank")):
        assert restricted[source_key] == fresh[rebuilt_key], source_key
    assert restricted["singular_component_support_type"] == fresh["singular_component_allowed_type"]
    assert 12 * Fraction(restricted["triangle_type16_P7_diagonal"]) == Fraction(fresh["scaled_E7_diagonal"][0])
    assert restricted["triangle_sign_sum_is_odd"] is True and restricted["forced_full_column_rank"] is True
    assert restricted["a_squared_norm"] == fresh["a_nonzero_occurrence_count"] == 2
    assert restricted["b_componentwise_at_least_a_over4"] is True
    assert restricted["pseudoinverse_cross_required_by_full_column_rank"] == "0"
    assert restricted["pseudoinverse_cross_lower_bound"] == "(1/4) a^T R^+ a > 0"
    assert restricted["graph_or_unknown_M_matrix_constructed"] is False


def run(result, arguments):
    work = Path(__file__).resolve().parent
    raw, digest_cache, parsed = {}, {}, {}

    def verify(name, digest):
        assert isinstance(name, str) and isinstance(digest, str) and len(digest) == 64
        assert not Path(name).is_absolute() and ".." not in Path(name).parts
        if name not in raw:
            raw[name] = (work / name).read_bytes()
            digest_cache[name] = hashlib.sha256(raw[name]).hexdigest()
        assert digest_cache[name] == digest, name
        assert result["verified_input_sha256"].get(name, digest) == digest
        result["verified_input_sha256"][name] = digest

    def document(name):
        if name not in parsed:
            parsed[name] = json.loads(raw[name])
        return parsed[name]

    for name, digest in {**FROZEN, PRODUCER: arguments.expected_producer_sha256, PRODUCTION: arguments.expected_output_sha256}.items():
        verify(name, digest)
    current = document(PRODUCTION)
    previous = document("spectral_number_field_pair_support_146_preflight.json")
    audited = document("spectral_number_field_pair_support_146_preflight_numeric_audit.json")
    assert current["producer_sha256"] == arguments.expected_producer_sha256
    assert previous["producer_sha256"] == FROZEN["spectral_number_field_pair_support_146_preflight.py"]
    assert audited["auditor_sha256"] == FROZEN["spectral_number_field_pair_support_146_preflight_numeric_audit.py"]
    assert audited["expected_producer_sha256"] == previous["producer_sha256"]
    assert audited["expected_output_sha256"] == FROZEN["spectral_number_field_pair_support_146_preflight.json"]
    for item, key in ((previous, "input_sha256"), (audited, "verified_input_sha256"), (current, "input_sha256")):
        for name, digest in item[key].items():
            verify(name, digest)
            assert current["input_sha256"][name] == digest
    for name, digest in FROZEN.items():
        assert current["input_sha256"][name] == digest
    frame = document("spectral_number_field_projection_frame_extension.json")
    frame_audit = document("spectral_number_field_projection_frame_extension_audit.json")
    cross = document("spectral_number_field_cross_factor.json")
    cross_audit = document("spectral_number_field_cross_factor_audit.json")
    for item, key, name in ((frame, "producer_sha256", "spectral_number_field_projection_frame_extension.py"),
        (frame_audit, "auditor_sha256", "spectral_number_field_projection_frame_extension_audit.py"),
        (cross, "producer_sha256", "spectral_number_field_cross_factor.py"),
        (cross_audit, "auditor_sha256", "spectral_number_field_cross_factor_audit.py")):
        assert item[key] == FROZEN[name]
    old, coverage = inherit(previous, audited, frame, frame_audit, cross, cross_audit)
    fresh = fresh_scalars(old, previous)
    compare_producer(current, fresh)
    result.update({"audit_complete": True, "independent_scalar_arithmetic_pass": True,
        "inherited_coverage": coverage, "fresh_scalar_certificate": fresh,
        "all_new_scalar_certificates_verified": True,
        "inherited_full_count_and_212_case_audit_verified_without_replay": True,
        "full12_new_cross_factor_functional_verified": True,
        "same_sign110_pair_contradiction_verified": True,
        "new_unique_count_vector_verified": True,
        "new_vector_satisfies_all13_inherited_count_equations": True,
        "selected_cubic_rank_two_decomposition_verified": True,
        "rank_nullity_and_positive_support_scalar_constants_verified": True,
        "source146_norm3_excluded": True, "source146_whole_parent_excluded": True,
        "whole_parent_claim_is_later_than_frozen_B24": True,
        "all_B24_six_sha256_preserved": True,
        "producer_input_sha256_count": len(current["input_sha256"])})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-producer-sha256", required=True)
    parser.add_argument("--expected-output-sha256", required=True)
    arguments = parser.parse_args()
    for value in (arguments.expected_producer_sha256, arguments.expected_output_sha256):
        assert len(value) == 64 and all(character in "0123456789abcdef" for character in value)
    destination = Path(__file__).with_suffix(".json")
    assert not destination.exists(), "The sole independent scalar-audit output cannot be overwritten"
    result = {"audit_complete": False, "independent_scalar_arithmetic_pass": False, "failure": None,
        "source_id": 146, "norm_joint_class_index": 3, "number_field_class_index": 0,
        "source146_norm3_excluded": False, "source146_whole_parent_excluded": False,
        "verified_input_sha256": {}, "expected_producer_sha256": arguments.expected_producer_sha256,
        "expected_output_sha256": arguments.expected_output_sha256,
        "cpu_limit_seconds_including_import_and_output": CPU_LIMIT, "working_cpu_limit_seconds_including_import": WORK_LIMIT,
        "numerical_launch_count": 1, "single_process_single_core": True,
        "old_212_pair_cases_replayed": False, "old_count_rank_replayed": False,
        "unknown_graph_or_M_matrix_constructed": False, "Gram_factor_or_pseudoinverse_constructed": False,
        "linear_programs_run": False, "sign_or_count_assignment_enumerated": False,
        "new_square_decision_or_factorization_run": False, "other_parent_arithmetic_run": False,
        "imports_producer_prior_audit_sage_or_solver": False, "canonical_exclusion_updated": False,
        "scope": "Later source146 closure: frozen B24 inherited; new selected scalar/count/rank constants audited",
        "theory_dependency": "Frozen follow-on and closure hand audits establish the projector, Perron, odd-triangle, full-column-rank pseudoinverse and finite-component inverse implications",
        "theory_input_sha256": {name: digest for name, digest in FROZEN.items()
                               if name.endswith(("146_followon_audit.md", "146_closure_audit.md"))}}
    try:
        run(result, arguments)
    except BudgetExpired:
        result["interrupted_by_cpu_limit"] = True
        result["audit_complete"] = False
    except Exception as error:
        location = error.__traceback__
        while location.tb_next is not None:
            location = location.tb_next
        result["failure"] = {"type": type(error).__name__, "message": str(error), "auditor_line": location.tb_lineno}
        result["audit_complete"] = False
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    signal.signal(signal.SIGPROF, hard_expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_LIMIT - time.process_time()))
    if not result["audit_complete"]:
        result["independent_scalar_arithmetic_pass"] = False
        result["source146_norm3_excluded"] = False
        result["source146_whole_parent_excluded"] = False
    result["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result["process_cpu_seconds_including_import_before_output"] = time.process_time()
    with destination.open("x") as output:
        output.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("fresh_scalar_certificate", "verified_input_sha256")}, indent=2))
    assert time.process_time() <= CPU_LIMIT
    signal.setitimer(signal.ITIMER_PROF, 0)
    signal.signal(signal.SIGPROF, OLD_HANDLER)


if __name__ == "__main__":
    main()
