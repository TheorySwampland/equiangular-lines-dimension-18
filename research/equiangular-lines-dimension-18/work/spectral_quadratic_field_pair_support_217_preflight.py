"""One bounded exact count-certificate diagnostic for source 217 only."""

import time
import signal


class Deadline(BaseException):
    pass


def stop_work(signum, frame):
    raise Deadline()


signal.signal(signal.SIGPROF, stop_work)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.75 - time.process_time()))

from fractions import Fraction as F
from pathlib import Path
import hashlib
import json
import os


ROOT = Path(__file__).resolve().parent
PREFIX = "spectral_quadratic_field_pair_support_217_preflight"
EXPECTED = {
    "spectral_quadratic_field_remaining_frame.json": "c3f45fc7b2686c22abe4adb4ab3674fc8bca15706337127192eee3b3e4b406da",
    "spectral_quadratic_field_remaining_profile.json": "4ea8a2ea02deb12f8318ff17571a84e9fcb93616dd6386a66bd35805265e95a8",
    "spectral_quadratic_field_remaining_audit.json": "e7e32ec0b928366ba5371d7d0e63b6ebeb901d0d12932c71e266a825e4602917",
    "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    "spectral_rank_one_odd.json": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
    "spectral_rank_one_odd_audit.json": "3c956ae78b189783dba84ca8109ce67d5e0f3718d0e7308eeaf5f606faa8080a",
    "spectral_deletion_resume_record/b2079bf244c5bbc373b36b2d1fba43f2264ee24f722a50906a3b912e8e0f6a7e.json": "a4e86ca4fa63f9310491db85ba99d5411241004562c8c8aebb99509c587d9194",
}


def clean(poly):
    poly = list(poly)
    while poly and not poly[-1]:
        poly.pop()
    return poly


def add(a, b):
    result = [F(0)] * max(len(a), len(b))
    for i, value in enumerate(a):
        result[i] += value
    for i, value in enumerate(b):
        result[i] += value
    return clean(result)


def scale(poly, value):
    return clean([value * a for a in poly])


def multiply(a, b):
    if not a or not b:
        return []
    result = [F(0)] * (len(a) + len(b) - 1)
    for i, left in enumerate(a):
        for j, right in enumerate(b):
            result[i + j] += left * right
    return clean(result)


def divide(a, b):
    rest = clean(list(map(F, a)))
    quotient = [F(0)] * max(0, len(rest) - len(b) + 1)
    while rest and len(rest) >= len(b):
        offset = len(rest) - len(b)
        value = rest[-1] / b[-1]
        quotient[offset] += value
        for i, coefficient in enumerate(b):
            rest[offset + i] -= value * coefficient
        rest = clean(rest)
    return clean(quotient), rest


def exact_quotient(a, b):
    quotient, rest = divide(a, b)
    assert not rest
    return quotient


def derivative(poly):
    return [i * poly[i] for i in range(1, len(poly))]


def substitute(poly, a, b):
    result = []
    for value in reversed(poly):
        result = add(multiply(result, [a, b]), [value])
    return result


def dot(a, b):
    return sum((x * y for x, y in zip(a, b)), F(0))


def strings(matrix):
    return [[str(value) for value in row] for row in matrix]


def reduce_rows(matrix, width):
    work = [list(map(F, row)) for row in matrix]
    transform = [[F(i == j) for j in range(len(work))] for i in range(len(work))]
    pivots = []
    row = 0
    for col in range(width):
        pivot = next((i for i in range(row, len(work)) if work[i][col]), None)
        if pivot is None:
            continue
        work[row], work[pivot] = work[pivot], work[row]
        transform[row], transform[pivot] = transform[pivot], transform[row]
        factor = work[row][col]
        work[row] = [value / factor for value in work[row]]
        transform[row] = [value / factor for value in transform[row]]
        for i in range(len(work)):
            if i != row and work[i][col]:
                factor = work[i][col]
                work[i] = [x - factor * y for x, y in zip(work[i], work[row])]
                transform[i] = [x - factor * y for x, y in zip(transform[i], transform[row])]
        pivots.append(col)
        row += 1
        if row == len(work):
            break
    return work, pivots, transform


result = {
    "source_id": 217,
    "assessment_complete": False,
    "producer_certificate_complete": False,
    "independent_audit_complete": False,
    "source_exclusion_pending_independent_audit": True,
    "working_CPU_limit_seconds_including_import": 0.75,
    "total_CPU_limit_seconds_including_output": 1,
    "mathematical_process_execution_count": 1,
    "new_kernel_or_pair_checks_run": False,
    "linear_programs_run": False,
    "count_vectors_or_sign_assignments_enumerated": False,
    "previous_infeasibility_certificates_rerun": False,
    "verified_input_sha256": {},
}

try:
    loaded = {}
    for name, expected in EXPECTED.items():
        raw = (ROOT / name).read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        assert digest == expected, (name, digest, expected)
        result["verified_input_sha256"][name] = digest
        loaded[name] = json.loads(raw)

    def candidate(name):
        selected = [row for row in loaded[name]["candidate"] if row["source_id"] == 217]
        assert len(selected) == 1
        return selected[0]

    frame = candidate("spectral_quadratic_field_remaining_frame.json")
    profile = candidate("spectral_quadratic_field_remaining_profile.json")
    audit = candidate("spectral_quadratic_field_remaining_audit.json")
    metadata = candidate("spectral_resultant_squareclass_profile.json")
    rational = candidate("spectral_rank_one_odd.json")
    rational_audit = candidate("spectral_rank_one_odd_audit.json")
    audit_root = loaded["spectral_quadratic_field_remaining_audit.json"]
    assert all(audit_root[key] for key in ["audit_complete", "profile_audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"])
    assert audit_root["source_sha256"] == EXPECTED["spectral_quadratic_field_remaining_frame.json"]
    assert audit_root["profile_sha256"] == EXPECTED["spectral_quadratic_field_remaining_profile.json"]
    assert loaded["spectral_quadratic_field_remaining_frame.json"]["complete"]
    assert loaded["spectral_quadratic_field_remaining_profile.json"]["complete"]
    assert frame["complete"] and profile["complete"] and not frame["excluded"]
    assert audit["profile_audit"] == audit["frame_audit"] == "pass" and not audit["excluded"]
    assert frame["ordinary_record_file"] == profile["ordinary_record_file"] == metadata["ordinary_record_file"] == rational["record_file"] == rational_audit["record_file"]
    ordinary_path = frame["ordinary_record_file"]
    assert frame["ordinary_record_sha256"] == profile["ordinary_record_sha256"] == metadata["ordinary_record_sha256"] == rational["record_sha256"] == rational_audit["record_sha256"] == EXPECTED[ordinary_path]
    ordinary = loaded[ordinary_path]
    assert ordinary["complete"] and len(ordinary["deck"]) == ordinary["deck_size"] == 274
    assert len(frame["branch"]) == len(profile["branch"]) == len(audit["verified_inherited_branch"]) == 3
    assert profile["support_rejected_branch"] == audit["inherited_support_rejected_branch"]
    old_leaf_identity = []
    feasible = []
    for branch_index, (branch, old, checked) in enumerate(zip(frame["branch"], profile["branch"], audit["verified_inherited_branch"])):
        identity = branch["inherited_projection_identity"]
        assert identity == checked["inherited_projection_identity"]
        assert identity["inherited_branch_index"] == old["inherited_branch_index"] == branch_index
        for key in ["support_case_index", "family", "source_file", "source_sha256"]:
            assert identity[key] == old[key]
        assert identity["projection_joint_class_index"] == old["projection_joint_class_index"]
        assert identity["source_sha256"] == EXPECTED["spectral_rank_one_odd.json"]
        assert branch["before_field_allowed_deletion_index"] == old["allowed_deletion_index"] == checked["before_field_allowed_deletion_index"]
        assert branch["before_field_allowed_deletion_index"] == rational["joint_class"][identity["projection_joint_class_index"]]["allowed_deletion_index"]
        assert branch["omitted_all_zero_joint_class"] == checked["omitted_all_zero_joint_class"] == []
        assert len(branch["leaf"]) == len(old["joint_class"]) == checked["verified_joint_leaf_count"]
        for leaf in branch["leaf"]:
            index = leaf["joint_leaf_index"]
            upstream = old["joint_class"][index]
            assert leaf["field_class_index_by_factor"] == upstream["field_class_index_by_factor"]
            assert leaf["allowed_deletion_index"] == upstream["allowed_deletion_index"]
            status = leaf["configuration"]["status"]
            assert status in ["rationally feasible", "infeasible"]
            description = {"inherited_projection_identity": identity, "joint_leaf_index": index, "field_class_index_by_factor": leaf["field_class_index_by_factor"], "allowed_deletion_index": leaf["allowed_deletion_index"], "configuration_status": status}
            old_leaf_identity.append(description)
            if status == "rationally feasible":
                feasible.append((description, leaf))
        assert branch["excluded"] == checked["excluded"] == all(leaf["configuration"]["status"] == "infeasible" for leaf in branch["leaf"])
    assert old_leaf_identity == audit["verified_leaf_identity"]
    assert len(old_leaf_identity) == audit["verified_joint_leaf_count"] == 179
    assert len(feasible) == 1
    identity, leaf = feasible[0]
    expected_identity = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one", "source_file": "spectral_rank_one_odd.json", "source_sha256": EXPECTED["spectral_rank_one_odd.json"], "projection_joint_class_index": 0}
    assert identity["inherited_projection_identity"] == expected_identity
    assert identity["joint_leaf_index"] == 4 and identity["field_class_index_by_factor"] == [4]
    allowed = leaf["allowed_deletion_index"]
    assert allowed == [8, 9, 20, 49, 194, 211, 226, 273]
    assert allowed == frame["retained_union_deletion_index"] == audit["retained_union_deletion_index"]
    assert rational["simple_integer_eigenvalue"] == [9]
    assert rational["joint_class"][0]["squarefree_class_by_simple_eigenvalue"] == [1]

    q = [F(82), F(-19), F(1)]
    factor_by_poly = {tuple(row["polynomial_descending"]): row["multiplicity"] for row in metadata["factor"]}
    assert factor_by_poly == {(1, -9): 1, (1, -11): 11, (1, -13): 2, (1, -15): 2, (1, -19, 82): 1}
    multiplicity = {-5: 41, 9: 1, 11: 11, 13: 2, 15: 2}
    chi = [F(1)]
    m = [F(1)]
    for root, count in multiplicity.items():
        m = multiply(m, [F(-root), F(1)])
        for unused in range(count):
            chi = multiply(chi, [F(-root), F(1)])
    m = multiply(m, q)
    chi = multiply(chi, q)
    assert len(chi) == 60 and chi[-1] == 1 and chi[-2] == 0 and chi[-3] == -1711
    assert m == list(map(F, reversed(frame["minimal_polynomial_descending"])))
    assert m == list(map(F, reversed(profile["minimal_polynomial_descending"]))) == list(map(F, reversed(metadata["minimal_polynomial_descending"])))
    chi_over_m = exact_quotient(chi, m)
    target_h = exact_quotient(derivative(chi), chi_over_m)
    target_h_from_factors = []
    for root, count in multiplicity.items():
        target_h_from_factors = add(target_h_from_factors, scale(exact_quotient(m, [F(-root), F(1)]), count))
    target_h_from_factors = add(target_h_from_factors, multiply(derivative(q), exact_quotient(m, q)))
    assert target_h == target_h_from_factors
    ordinary_target = list(reversed(scale(substitute(target_h, 11, 2), F(1, 64))))
    assert ordinary_target == list(map(F, ordinary["target"])) == list(map(F, frame["rebuilt_full_ordinary_target_descending"])) == list(map(F, profile["rebuilt_full_target_descending"]))
    ordinary_columns = [list(map(F, ordinary["deck"][t])) for t in allowed]
    h = {t: scale(substitute(list(reversed(column)), F(-11, 2), F(1, 2)), 64) for t, column in zip(allowed, ordinary_columns)}
    assert all(len(poly) == 7 and poly[-1] == 1 and all(value.denominator == 1 for value in poly) for poly in h.values())
    assert len(leaf["factor_frame"]) == 1
    field = leaf["factor_frame"][0]
    assert field["factor_polynomial_descending"] == [1, -19, 82]
    assert field["field_class_index"] == 4 and field["representative_deletion_index"] == 8
    assert field["positive_row_scale"] == 8 and field["target"] == 0
    beta = {t: list(map(F, field["beta_ascending"][str(t)])) for t in allowed}
    assert set(field["beta_ascending"]) == set(map(str, allowed))
    norm = [u * u + 19 * u * v + 82 * v * v for u, v in [beta[t] for t in allowed]]
    assert norm == list(map(F, field["norm_by_allowed_index"]))
    norm_row = [8 * value for value in norm]
    assert norm_row == field["scaled_norm_by_allowed_index"]
    columns = [column + [norm_row[i]] for i, column in enumerate(ordinary_columns)]
    target = ordinary_target + [F(0)]
    assert columns == leaf["full_column_by_allowed_index"] and target == list(map(F, leaf["full_target"]))
    matrix = [[column[i] for column in columns] for i in range(8)]
    augmented = [row + [rhs] for row, rhs in zip(matrix, target)]
    reduced, pivots, transform = reduce_rows(augmented, 8)
    assert len(pivots) == 6 and all(not any(row) for row in reduced[6:])
    assert all(dot(transform[i], [row[j] for row in augmented]) == reduced[i][j] for i in range(8) for j in range(9))
    constants = list(map(F, [F(1, 4), F(35, 4), 39, 1, F(37, 4), 0, F(3, 4), 0]))
    affine = [list(map(F, row)) for row in [[0, 1], [1, 2], [-1, -1], [0, -1], [-1, -2], [1, 0], [0, 0], [0, 1]]]
    assert all(dot(row, constants) == rhs for row, rhs in zip(matrix, target))
    assert all(dot(row, [vector[j] for vector in affine]) == 0 for row in matrix for j in range(2))
    assert [affine[allowed.index(t)] for t in [211, 273]] == [[F(1), F(0)], [F(0), F(1)]]
    witness = {int(t): F(n) for t, n in leaf["configuration"]["witness"]}
    assert len(witness) == 6 and all(dot(row, [witness.get(t, 0) for t in allowed]) == rhs for row, rhs in zip(matrix, target))
    multiplier = list(map(F, [-13, 0, 0, 1, 3, 1, 3]))
    values = [dot(multiplier, column) for column in ordinary_columns]
    assert values == [F(16 if t == 226 else 0) for t in allowed]
    assert dot(multiplier, ordinary_target) == 12
    forced = F(12, 16)
    assert forced == F(3, 4) and forced.denominator != 1
    result.update({
        "complete_inherited_source_scope_verified": True,
        "complete_sole_retained_leaf_verified": True,
        "old_joint_leaf_count": len(old_leaf_identity),
        "old_infeasible_joint_leaf_count": len(old_leaf_identity) - 1,
        "old_joint_leaf_identity_and_status": old_leaf_identity,
        "old_support_rejected_branch": profile["support_rejected_branch"],
        "retained_leaf_identity": identity,
        "allowed_deletion_index": allowed,
        "spectrum_rational_eigenvalue_multiplicity": {str(root): count for root, count in multiplicity.items()},
        "simple_rational_eigenvalue": [9],
        "selected_quadratic_descending": [1, -19, 82],
        "characteristic_polynomial_descending": list(map(int, reversed(chi))),
        "minimal_polynomial_descending": list(map(int, reversed(m))),
        "chi_over_minimal_polynomial_descending": list(map(str, reversed(chi_over_m))),
        "raw_characteristic_derivative_quotient_ascending": list(map(str, target_h)),
        "raw_h_ascending_by_type": {str(t): list(map(str, poly)) for t, poly in h.items()},
        "full_count_matrix": strings(matrix),
        "full_count_target": list(map(str, target)),
        "scaled_norm_row": list(map(str, norm_row)),
        "norm_row_scale": 8,
        "beta_ascending_by_type": {str(t): list(map(str, value)) for t, value in beta.items()},
        "row_rank": 6,
        "augmented_rank": 6,
        "affine_dimension": 2,
        "rref_augmented_matrix": strings(reduced),
        "rref_left_transform": strings(transform),
        "pivot_deletion_index": [allowed[j] for j in pivots],
        "affine_free_type_order": [211, 273],
        "affine_constant_in_allowed_order": list(map(str, constants)),
        "affine_coefficient_in_allowed_order": strings(affine),
        "nonnegative_parameter_region": {"parameter_type": {"f": 211, "h": 273}, "inequality": ["0<=h<=1", "0<=f<=37/4-2h"]},
        "ordinary_count_certificate": {"ordinary_row_multiplier": list(map(str, multiplier)), "full_eight_row_multiplier": list(map(str, multiplier + [F(0)])), "column_evaluation_in_allowed_order": list(map(str, values)), "target_evaluation": "12", "forced_type": 226, "forced_count": "3/4", "forced_count_numerator": 3, "forced_count_denominator": 4, "violates_integer_count_requirement": True},
        "producer_certificate_complete": True,
        "assessment_complete": True,
        "inherited_premise": "The frozen complete B24 profile/frame audit certifies all earlier leaf exclusions and support rejections. This diagnostic verifies the entire retained domain and the new integer-count certificate without rerunning those earlier proofs.",
    })
except Deadline:
    result["assessment_complete"] = False
    result["producer_certificate_complete"] = False
    result["incomplete_reason"] = "0.75 process CPU second working deadline"
except Exception as error:
    result["assessment_complete"] = False
    result["producer_certificate_complete"] = False
    result["incomplete_reason"] = {"type": type(error).__name__, "message": str(error)}
finally:
    signal.setitimer(signal.ITIMER_PROF, 0)
    signal.signal(signal.SIGPROF, lambda signum, frame: os._exit(124))
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 1 - time.process_time()))
    result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result["CPU_seconds_including_import_before_output"] = time.process_time()
    output = ROOT / (PREFIX + ".json")
    temporary = ROOT / (PREFIX + ".json.tmp")
    temporary.write_text(json.dumps(result, indent=2) + "\n")
    temporary.replace(output)
    after_write = time.process_time()
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    after_hash = time.process_time()
    print(json.dumps({"assessment_complete": result["assessment_complete"], "producer_certificate_complete": result["producer_certificate_complete"], "CPU_seconds_including_import_and_JSON_output": after_write, "CPU_seconds_including_output_hash_before_completion_line": after_hash, "output_sha256": digest, "incomplete_reason": result.get("incomplete_reason")}), flush=True)
