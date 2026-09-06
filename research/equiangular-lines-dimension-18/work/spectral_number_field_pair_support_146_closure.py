"""One scalar certificate for the later whole-source146 closure.

The old 212 pair cases and count-rank calculations are inherited, not replayed.
Only the new same-sign-pair obstruction, forced count, and switched cubic
remainder are evaluated. No unknown graph or M-matrix is constructed.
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


signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(0.001, WORK_LIMIT - time.process_time()))

from fractions import Fraction as F
import hashlib
import json
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = Path(__file__).with_suffix(".json")
assert not OUTPUT.exists(), "The sole scalar result cannot be overwritten"
B24 = {
    "spectral_number_field_pair_support_146_preflight.py": "83e916180af5e9eca89c683da8cd079f1e8641840d88b33f764e74e53110e7e5",
    "spectral_number_field_pair_support_146_preflight.json": "add454d71456650c192b4935311dda9cee30d5e089ca679132df58a98c552b31",
    "spectral_number_field_pair_support_146_preflight.md": "5f542b5e7c25dfe8b10ca1fea7bf76edf69395aecfce9d67d5d6f9a718f0f296",
    "spectral_number_field_pair_support_146_preflight_audit.md": "27a7ecb09cab91f1955722b053f7fe340eebcbd41f2cfd1299ecfd252af07a83",
    "spectral_number_field_pair_support_146_preflight_numeric_audit.py": "fc14f98c5d25f1c5786e3d62bb5342448eb549bed9d42197d3592e7f57566941",
    "spectral_number_field_pair_support_146_preflight_numeric_audit.json": "231fba96790114e1e48d3326f924f95607b66afee098fe6b64bdef5ef5f07bb0",
}
PROOF_INPUT = {
    "spectral_number_field_pair_support_146_followon_audit.md": "6ab3b4f95560ad7a8f1c7666cd6634029ea3117c94b9a791a608667640006838",
    "spectral_number_field_pair_support_146_closure_audit.md": "e6efd5a5c9ef4be683869e6819c8bd525205d2831b9702c29a89c9d77dbd0232",
}
result = {
    "closure_complete": False, "failure": None, "source_id": 146,
    "norm_joint_class_index": 3, "number_field_class_index": 0,
    "source146_norm3_excluded": False, "source146_whole_parent_excluded": False,
    "numerical_launch_count": 1, "single_process_single_core": True,
    "cpu_limit_seconds_including_import_and_output": CPU_LIMIT,
    "working_cpu_limit_seconds_including_import": WORK_LIMIT,
    "old_212_pair_cases_replayed": False, "old_count_rank_replayed": False,
    "unknown_graph_or_M_matrix_constructed": False,
    "linear_programs_run": False, "sign_or_count_assignment_enumerated": False,
    "new_square_decision_or_factorization_run": False,
    "other_parent_arithmetic_run": False, "independent_numeric_audit_complete": False,
    "canonical_exclusion_updated": False, "input_sha256": {},
    "scope": "Later scalar source146 closure, inheriting the complete frozen B24 norm3 audit and the older norm0 exclusion",
}
raw = {}


def read(name, digest):
    assert not Path(name).is_absolute() and ".." not in Path(name).parts
    if name not in raw:
        raw[name] = (WORK / name).read_bytes()
    assert hashlib.sha256(raw[name]).hexdigest() == digest, name
    assert result["input_sha256"].get(name, digest) == digest
    result["input_sha256"][name] = digest
    return raw[name]


def matrix(a):
    return [list(map(F, row)) for row in a]


def record(a):
    return [[str(value) for value in row] for row in a]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def bilinear(a, form, b):
    return sum(a[i] * form[i][j] * b[j] for i in range(len(a)) for j in range(len(b)))


def run():
    for name, digest in {**B24, **PROOF_INPUT}.items():
        read(name, digest)
    old = json.loads(raw["spectral_number_field_pair_support_146_preflight.json"])
    audit = json.loads(raw["spectral_number_field_pair_support_146_preflight_numeric_audit.json"])
    assert old["preflight_complete"] and audit["audit_complete"] and audit["independent_arithmetic_pass"]
    assert old["failure"] is audit["failure"] is None
    assert old["producer_sha256"] == B24["spectral_number_field_pair_support_146_preflight.py"]
    assert audit["auditor_sha256"] == B24["spectral_number_field_pair_support_146_preflight_numeric_audit.py"]
    assert audit["expected_producer_sha256"] == old["producer_sha256"]
    assert audit["expected_output_sha256"] == B24["spectral_number_field_pair_support_146_preflight.json"]
    for source, key in ((old, "input_sha256"), (audit, "verified_input_sha256")):
        for name, digest in source[key].items():
            read(name, digest)
    for key in ("complete_source146_norm3_leaf_coverage_verified", "full_four_parameter_count_space_reverified",
                "full_minimal_derivative_newton_trace_reconstruction_verified",
                "normalized_rational_projector_diagonal_reverified",
                "all_78_potential_type_pairs_and_212_local_cases_verified",
                "all_saved_capacity_and_count_bound_certificates_verified",
                "type101_absence_u_zero_verified", "later_w1_branch_excluded",
                "norm0_exclusion_inherited_without_replaying_arithmetic", "w0_retained"):
        assert audit[key] is True, key
    assert old["source146_excluded"] is audit["producer_source146_excluded"] is audit["source146_whole_parent_excluded"] is False
    rebuilt = audit["reconstruction"]
    allowed = [0, 2, 3, 10, 12, 16, 25, 29, 44, 101, 110, 132]
    identity = {
        "inherited_branch_index": 1, "support_case_index": 2, "family": "rank_one",
        "source_file": "spectral_rank_one_odd.json",
        "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
        "projection_joint_class_index": 1,
    }
    for source in (old, rebuilt):
        assert source["source_id"] == 146 and source["norm_joint_class_index"] == 3 and source["number_field_class_index"] == 0
        assert source["inherited_projection_identity"] == identity and source["allowed_deletion_index"] == allowed
    frame = json.loads(raw["spectral_number_field_projection_frame_extension.json"])
    parent = next(item for item in frame["candidate"] if item["source_id"] == 146)
    assert [(b["norm_joint_class_index"], b["number_field_class_index"], b["configuration"]["status"])
            for b in parent["branch"]] == [(0, 0, "rationally feasible"), (3, 0, "rationally feasible"), (7, 0, "infeasible")]
    cross_audit = json.loads(raw["spectral_number_field_cross_factor_audit.json"])
    norm0 = cross_audit["source146_norm0_integrality"]
    assert cross_audit["audit_complete"] and norm0["source_id"] == 146
    assert norm0["norm_joint_class_index"] == norm0["number_field_class_index"] == 0
    assert norm0["leaf_excluded"] and norm0["integer_count_impossible"] and not norm0["source_excluded"]
    norm0_branch = next(b for b in parent["branch"] if b["norm_joint_class_index"] == 0)
    assert norm0["inherited_projection_identity"] == norm0_branch["inherited_projection_identity"]
    assert norm0["allowed_deletion_index"] == norm0_branch["allowed_deletion_index"]

    beta = matrix(rebuilt["beta_ascending_in_allowed_order"])
    weighted = matrix(rebuilt["weighted_trace_form"])
    amplitude = rebuilt["E7_relative_amplitude_in_allowed_order"]
    count_affine = matrix(rebuilt["count_affine_constant_t_u_v_w"])
    p11 = list(map(F, rebuilt["E11_diagonal_in_allowed_order"]))
    p13 = list(map(F, rebuilt["E13_diagonal_in_allowed_order"]))
    p7 = list(map(F, rebuilt["E7_diagonal_in_allowed_order"]))
    i16, i29, i110 = map(allowed.index, (16, 29, 110))
    selected = [i16, i29, i110]
    c = [[bilinear(beta[i], weighted, beta[j]) for j in selected] for i in selected]
    assert c == matrix([[1, 1, -1], [1, F(15, 7), F(-9, 7)], [-1, F(-9, 7), F(11, 7)]])
    old_kernel = matrix(rebuilt["weighted_cubic_kernel_in_allowed_order"])
    assert c == [[old_kernel[i][j] for j in selected] for i in selected]
    assert [16 * p11[i] for i in selected] == [1, 1, 0]
    assert [18 * p13[i] for i in selected] == [F(8, 3), F(32, 21), F(44, 21)]
    assert [12 * p7[i] for i in selected] == [F(1, 3), F(1, 3), F(4, 3)]
    lookup = {tuple(item["type_pair"]): item for item in rebuilt["pair"]}
    saved_cap = next(item for item in rebuilt["same_type_capacity"] if item["deletion_index"] == 110)
    assert saved_cap["capacity_per_individual_sign"] == 2
    assert audit["type110_occurrence_upper_bound"] == 3
    d16, d110 = 18 * p13[i16], 18 * p13[i110]
    same110 = [item for item in lookup[110, 110]["case"] if item["permitted"] and item["relative_sign_product"] == 1]
    assert len(same110) == 1 and same110[0]["seidel_sign"] == 1
    same_off = F(1) - c[2][2] - F(amplitude[i110] ** 2, 3)
    assert same_off == F(same110[0]["fixed_18E13_entry"]) == F(-40, 21)
    pair_norm = 2 * (d110 + same_off)
    opposite_case = []
    for sign in (-1, 1):
        value = F(sign) - c[0][2] + F(amplitude[i16] * amplitude[i110], 3)
        margin = d16 * d110 - value * value
        inherited = next(item for item in lookup[16, 110]["case"] if item["relative_sign_product"] == -1 and item["seidel_sign"] == sign)
        assert F(inherited["fixed_18E13_entry"]) == value and inherited["permitted"] is (margin >= 0)
        opposite_case.append({"seidel_sign": sign, "relative_sign_product": -1,
                              "18E13_entry": str(value), "Cauchy_margin": str(margin), "permitted": margin >= 0})
    assert [F(item["18E13_entry"]) for item in opposite_case] == [F(2, 3), F(8, 3)]
    assert opposite_case[0]["permitted"] and not opposite_case[1]["permitted"]
    pair_cross = 2 * F(opposite_case[0]["18E13_entry"])
    pair_margin = pair_norm * d16 - pair_cross * pair_cross
    assert pair_norm == F(8, 21) and pair_cross == F(4, 3) and pair_margin == F(-16, 21)

    functional = [F(1, 2), F(4), F(33)]
    coefficients = [a * dot(functional, b) for a, b in zip(amplitude, beta)]
    expected = {16: 1, 25: 1, 101: -1, 110: -1, 132: 1}
    assert coefficients == [expected.get(index, 0) for index in allowed]
    difference = [a - b for a, b in zip(count_affine[i16], count_affine[allowed.index(25)])]
    assert difference == [6, 0, -1, -1, 1]
    excess = [a - b for a, b in zip(difference, [4, 0, 0, -1, 0])]
    assert excess == [2, 0, -1, 0, 1]
    # In the inherited u=w=0 regime, this is the constant capacity violation2.
    assert [excess[i] for i in (0, 1, 3)] == [2, 0, 0]
    parameter = [1, 2, 0, 2, 0]
    counts = [dot(row, parameter) for row in count_affine]
    assert counts == [24, 10, 0, 4, 0, 10, 6, 2, 1, 0, 2, 0]
    assert all(value.denominator == 1 and value >= 0 for value in counts) and sum(counts) == 59
    columns = matrix(rebuilt["full_count_column_by_allowed_index"])
    target = list(map(F, rebuilt["full_count_target"]))
    assert len(columns) == 12 and len(target) == 13
    assert [sum(counts[i] * columns[i][j] for i in range(12)) for j in range(13)] == target

    switch = [1, 1, -1]
    switched = [[switch[i] * switch[j] * c[i][j] for j in range(3)] for i in range(3)]
    remainder = [[value - 1 for value in row] for row in switched]
    a, t, b = list(map(F, [0, 0, 1])), list(map(F, [0, 1, 0])), [F(0), F(1), F(1, 4)]
    decomposed = [[F(8, 7) * b[i] * b[j] + F(1, 2) * a[i] * a[j] for j in range(3)] for i in range(3)]
    assert remainder == decomposed == matrix([[0, 0, 0], [0, F(8, 7), F(2, 7)], [0, F(2, 7), F(4, 7)]])
    assert all(b[i] >= a[i] / 4 >= 0 for i in range(3))
    multiplicity = rebuilt["characteristic_factor_multiplicity"]
    assert multiplicity == {"x+5": 41, "x-7": 1, "x-11": 8, "x-13": 6, "q": 1}
    simplex = rebuilt["type10_simplex_consequence"]
    assert simplex["simplex_span_dimension"] == 3
    assert simplex["balanced_type_scaled_E11_diagonal"] == {"0": "3", "16": "1", "29": "1"}
    assert F(simplex["balanced_pattern_projection_squared_norm"]) == 1
    subset_counts = [int(counts[i]) for i in selected]
    assert subset_counts == [10, 2, 2]
    size, rank_budget, min_singular_size = sum(subset_counts), 6 + 3 + 1 + 2, 4
    lower_nullity = size - rank_budget
    upper_nullity = subset_counts[0] // min_singular_size
    assert size == 14 and rank_budget == 12 and lower_nullity == upper_nullity == 2
    assert p7[i16] > 0 and 3 % 2 == 1
    assert dot(list(map(F, subset_counts)), [value * value for value in a]) == 2
    assert b[0] == 0 and b[1] > 0 and b[2] > 0

    result.update({
        "inherited_projection_identity": identity, "allowed_deletion_index": allowed,
        "inherited_source146_norm3_coverage_verified": True,
        "inherited_source146_norm0_exclusion_verified": True,
        "inherited_frame_leaf_status": [[0, 0, "closed by older count integrality"], [3, 0, "closed here"], [7, 0, "older frame infeasibility"]],
        "old_B24_whole_parent_flags_preserved_false": True,
        "selected_type_order": [16, 29, 110], "selected_weighted_cubic_kernel": record(c),
        "selected_16P11_diagonal": [str(16 * p11[i]) for i in selected],
        "selected_18P13_diagonal": [str(18 * p13[i]) for i in selected],
        "selected_12P7_diagonal": [str(12 * p7[i]) for i in selected],
        "same_sign_110_pair_certificate": {
            "inherited_capacity_per_individual_sign": 2,
            "18P13_same_sign_110_pair_entry": str(same_off),
            "110_pair_sum_squared_norm": str(pair_norm),
            "opposite_sign_16_to_110_case": opposite_case,
            "16_to_110_pair_sum_inner_product": str(pair_cross),
            "negative_pair_sum_Cauchy_margin": str(pair_margin),
            "consequence": "Any same-sign110 pair forces every type16 vertex to have its sign",
            "cross_factor_functional_ascending": list(map(str, functional)),
            "full12_signed_beta_column_evaluation": list(map(str, coefficients)),
            "cross_factor_relation": "z16+z25-z101-z110+z132=0",
            "absent_terms": [101, 132],
            "same_sign_pair_z110_multiple_of_epsilon": "4-v",
            "n16_minus_n25_affine_constant_t_u_v_w": list(map(str, difference)),
            "capacity_excess_affine_constant_t_u_v_w": list(map(str, excess)),
            "capacity_excess_after_u_w_zero": 2,
            "consequence_after_count_bound": "No same-sign110 pair; v=2 with opposite signs and t=2",
        },
        "forced_t_u_v_w": parameter[1:], "forced_count_in_allowed_order": list(map(int, counts)),
        "all13_saved_count_equalities_verified_at_new_count": True,
        "restricted_projector_certificate": {
            "selected_type_order": [16, 29, 110], "selected_type_count": subset_counts,
            "switch_by_type": switch, "switched_cubic_kernel": record(switched),
            "switched_cubic_kernel_minus_J": record(remainder),
            "a_indicator110_by_type": list(map(str, a)), "t_indicator29_by_type": list(map(str, t)),
            "b_equals_t_plus_a_over4_by_type": list(map(str, b)),
            "remainder_rank_one_coefficient": ["8/7", "1/2"],
            "remainder_decomposition_verified": True,
            "Gram_column_budget_by_term": {"18P13": 6, "16P11": 3, "12P7": 1, "cubic_remainder": 2},
            "subset_size": size, "Gram_column_budget": rank_budget,
            "minimum_nullity": lower_nullity,
            "singular_component_support_type": [16],
            "minimum_singular_component_size": min_singular_size,
            "triangle_type16_P7_diagonal": str(p7[i16]), "triangle_sign_sum_is_odd": True,
            "maximum_singular_component_count": upper_nullity,
            "forced_rank": 12, "forced_full_column_rank": True,
            "a_squared_norm": 2, "b_componentwise_at_least_a_over4": True,
            "pseudoinverse_cross_required_by_full_column_rank": "0",
            "pseudoinverse_cross_lower_bound": "(1/4) a^T R^+ a > 0",
            "graph_or_unknown_M_matrix_constructed": False,
            "theory_dependency": "Positive Perron kernels, the odd triangle obstruction, full-column Gram pseudoinverse identity, and nonnegative inverses of finite graph components",
        },
        "source146_norm3_excluded": True, "source146_whole_parent_excluded": True,
        "closure_complete": True,
    })


try:
    run()
except BudgetExpired:
    result["interrupted_by_cpu_limit"] = True
except Exception as error:
    location = error.__traceback__
    while location.tb_next is not None:
        location = location.tb_next
    result["failure"] = {"type": type(error).__name__, "message": str(error), "line": location.tb_lineno}
finally:
    signal.setitimer(signal.ITIMER_PROF, 0)
signal.signal(signal.SIGPROF, hard_expire)
signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_LIMIT - time.process_time()))
result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
result["process_cpu_seconds_including_import_before_output"] = time.process_time()
with OUTPUT.open("x") as destination:
    json.dump(result, destination, indent=2)
    destination.write("\n")
print(json.dumps({"closure_complete": result["closure_complete"],
                  "source146_whole_parent_excluded": result["source146_whole_parent_excluded"],
                  "failure": result["failure"], "process_cpu_seconds_including_import_and_output": time.process_time()}))
assert time.process_time() <= CPU_LIMIT
signal.setitimer(signal.ITIMER_PROF, 0)
