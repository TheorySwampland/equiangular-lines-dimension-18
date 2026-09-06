"""One bounded exact scalar count diagnostic for source 968 only."""

import time
import signal
import resource


class Deadline(BaseException):
    pass


def stop_work(signum, frame):
    raise Deadline()


resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
signal.signal(signal.SIGPROF, stop_work)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.75 - time.process_time()))

from fractions import Fraction as F
from pathlib import Path
import hashlib
import json
import math
import os


ROOT = Path(__file__).resolve().parent
PREFIX = "spectral_quadratic_field_no_integer_source968_preflight"
ORDINARY = "spectral_deletion_resume_record/2189805234164641a8a94b203602a6ae765294bf5e35f10e890343d1616768f3.json"
LOW_RANK = "spectral_low_rank_projection_screen_record/source-968.json"
EXPECTED = {
    "spectral_quadratic_field_frame.json": "a4ebd099284b8c711ff8c1a39360dfb738f5ee9f4a5a41b366cd9968469f61c0",
    "spectral_quadratic_field_profile.json": "8b9d54ec4ce517de4e17906bd9e2e545db8510792d2c68fc6da64ed094743ce4",
    "spectral_quadratic_field_audit.json": "9f4465bbdd6f21a3b14cc1ca485846180f8d5aebbb49e8ecd79f6cf6d2ef4158",
    "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    LOW_RANK: "538f97fcef49e1ff1e32783498408ba80c7a46a9a2bad1473183e1619c2ffac8",
    ORDINARY: "31c9be06c23114be685b1db2e27390c14bc500e828d8b99f750eddc8b9cbaecc",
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


def power(poly, exponent):
    result = [F(1)]
    for unused in range(exponent):
        result = multiply(result, poly)
    return result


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
    assert len(a) == len(b)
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


if (ROOT / (PREFIX + ".json")).exists():
    raise SystemExit("Existing output is frozen; no overwrite or rerun authorized")


result = {
    "source_id": 968,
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
    "new_square_classification_or_factorization_run": False,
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
        selected = [row for row in loaded[name]["candidate"] if row["source_id"] == 968]
        assert len(selected) == 1
        return selected[0]

    frame = candidate("spectral_quadratic_field_frame.json")
    profile = candidate("spectral_quadratic_field_profile.json")
    checked = candidate("spectral_quadratic_field_audit.json")
    metadata = candidate("spectral_resultant_squareclass_profile.json")
    audit_root = loaded["spectral_quadratic_field_audit.json"]
    low_rank = loaded[LOW_RANK]["candidate"]
    ordinary = loaded[ORDINARY]
    assert loaded[LOW_RANK]["complete"] and low_rank["complete"] and low_rank["source_id"] == 968
    assert all(audit_root[key] for key in ["audit_complete", "profile_audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"])
    for name in ["spectral_quadratic_field_frame.json", "spectral_quadratic_field_profile.json"]:
        assert audit_root["artifact_sha256"][name] == EXPECTED[name]
        assert loaded[name]["assessment_complete"]
    for name in [ORDINARY, LOW_RANK, "spectral_resultant_squareclass_profile.json"]:
        assert audit_root["verified_frame_input_sha256"][name] == EXPECTED[name]
    assert frame["complete"] and profile["complete"] and not frame["excluded"]
    assert checked["profile_audit"] == checked["frame_audit"] == "pass" and not checked["excluded"]
    for evidence in [frame, profile, metadata, low_rank]:
        assert evidence["ordinary_record_file"] == ORDINARY
        assert evidence["ordinary_record_sha256"] == EXPECTED[ORDINARY]
    assert ordinary["complete"] and len(ordinary["deck"]) == ordinary["deck_size"] == 103
    assert hashlib.sha256(json.dumps(ordinary["F_coefficient"], separators=(",", ":")).encode()).hexdigest() == ordinary["spectrum_key"]
    assert len(frame["branch"]) == len(profile["branch"]) == len(checked["verified_inherited_branch"]) == checked["inherited_branch_count"] == 1
    assert profile["support_rejected_branch"] == checked["inherited_support_rejected_branch"] == []
    assert checked["support_rejected_branch_count"] == 0
    branch, upstream, verified_branch = frame["branch"][0], profile["branch"][0], checked["verified_inherited_branch"][0]
    expected_identity = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_two", "source_file": LOW_RANK, "source_sha256": EXPECTED[LOW_RANK], "projection_joint_class_index": 3}
    assert branch["inherited_projection_identity"] == verified_branch["inherited_projection_identity"] == expected_identity
    assert {key: upstream[key] for key in expected_identity} == expected_identity
    before = [1, 2, 3, 5, 13, 14, 25, 59, 75]
    assert branch["before_field_allowed_deletion_index"] == upstream["allowed_deletion_index"] == verified_branch["before_field_allowed_deletion_index"] == before
    assert low_rank["rationally_feasible_joint_class_index"] == [3]
    assert low_rank["joint_class"][3]["allowed_deletion_index"] == before
    assert [row["configuration"]["status"] for row in low_rank["joint_class"]] == ["infeasible", "infeasible", "infeasible", "rationally feasible"]
    assert branch["omitted_all_zero_joint_class"] == verified_branch["omitted_all_zero_joint_class"] == []
    assert len(branch["leaf"]) == len(upstream["joint_class"]) == verified_branch["verified_joint_leaf_count"] == checked["verified_joint_leaf_count"] == checked["joint_leaf_count_before_lp"] == 2
    old_leaf_identity = []
    for leaf_index, (old_leaf, old_class) in enumerate(zip(branch["leaf"], upstream["joint_class"])):
        assert old_leaf["joint_leaf_index"] == leaf_index
        assert old_leaf["field_class_index_by_factor"] == old_class["field_class_index_by_factor"] == [leaf_index]
        assert old_leaf["allowed_deletion_index"] == old_class["allowed_deletion_index"]
        assert len(old_leaf["full_column_by_allowed_index"]) == len(old_leaf["allowed_deletion_index"])
        assert list(map(F, old_leaf["full_target"])) == list(map(F, ordinary["target"])) + [F(0)]
        for deletion_type, full_column in zip(old_leaf["allowed_deletion_index"], old_leaf["full_column_by_allowed_index"]):
            assert full_column[:7] == ordinary["deck"][deletion_type]
        old_leaf_identity.append({"inherited_projection_identity": expected_identity, "joint_leaf_index": leaf_index, "field_class_index_by_factor": [leaf_index], "allowed_deletion_index": old_leaf["allowed_deletion_index"], "configuration_status": old_leaf["configuration"]["status"]})
    assert old_leaf_identity == checked["verified_leaf_identity"]
    assert [row["configuration_status"] for row in old_leaf_identity] == ["rationally feasible", "infeasible"]
    assert old_leaf_identity[1]["allowed_deletion_index"] == [2]
    leaf = branch["leaf"][0]
    allowed = [1, 3, 5, 13, 14, 25, 59, 75]
    assert leaf["allowed_deletion_index"] == frame["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == allowed

    q, r = list(map(F, [94, -21, 1])), list(map(F, [139, -24, 1]))
    factor_by_poly = {tuple(row["polynomial_descending"]): row["multiplicity"] for row in metadata["factor"]}
    assert factor_by_poly == {(1, -11): 10, (1, -13): 2, (1, -21, 94): 1, (1, -24, 139): 2}
    factors = [([F(5), F(1)], 41), ([F(-11), F(1)], 10), ([F(-13), F(1)], 2), (q, 1), (r, 2)]
    chi, m, common = [F(1)], [F(1)], [F(1)]
    for polynomial, multiplicity in factors:
        chi = multiply(chi, power(polynomial, multiplicity))
        m = multiply(m, polynomial)
        common = multiply(common, power(polynomial, multiplicity - 1))
    assert len(chi) == 60 and chi[-1] == 1 and chi[-2] == 0 and chi[-3] == -1711
    assert multiply(m, common) == chi
    for evidence in [frame, profile, metadata, low_rank]:
        assert m == list(map(F, reversed(evidence["minimal_polynomial_descending"])))
    assert ordinary["eleven_multiplicity"] == 10
    y_parent = scale(multiply(multiply(power([F(8), F(1)], 41), [F(0), F(1)]), list(map(F, reversed(ordinary["F_coefficient"])))), F(1, 2))
    assert substitute(chi, 11, 2) == scale(y_parent, 2 ** 59)
    assert scale(substitute(m, 11, 2), F(1, 128)) == list(map(F, reversed(ordinary["squarefree"])))
    target_h = exact_quotient(derivative(chi), common)
    target_h_from_factors = []
    for polynomial, multiplicity in factors:
        target_h_from_factors = add(target_h_from_factors, scale(multiply(derivative(polynomial), exact_quotient(m, polynomial)), multiplicity))
    assert target_h == target_h_from_factors
    target_y = scale(substitute(target_h, 11, 2), F(1, 64))
    ordinary_target = list(reversed(target_y))
    assert ordinary_target == list(map(F, ordinary["target"])) == list(map(F, frame["rebuilt_full_ordinary_target_descending"])) == list(map(F, profile["rebuilt_full_target_descending"]))
    assert multiply(scale(substitute(common, 11, 2), F(1, 2 ** 52)), target_y) == derivative(y_parent)
    ordinary_columns = [list(map(F, ordinary["deck"][t])) for t in allowed]
    h = {t: scale(substitute(list(reversed(column)), F(-11, 2), F(1, 2)), 64) for t, column in zip(allowed, ordinary_columns)}
    assert all(len(poly) == 7 and poly[-1] == 1 and all(value.denominator == 1 for value in poly) for poly in h.values())
    assert len(leaf["factor_frame"]) == len(upstream["factor_partition"]) == 1
    field, partition = leaf["factor_frame"][0], upstream["factor_partition"][0]
    assert field["factor_polynomial_descending"] == partition["factor_polynomial_descending"] == [1, -21, 94]
    assert field["field_class_index"] == 0 and field["representative_deletion_index"] == 1
    assert field["positive_row_scale"] == 2 and field["target"] == 0
    beta = {t: list(map(F, field["beta_ascending"][str(t)])) for t in allowed}
    assert set(field["beta_ascending"]) == set(map(str, allowed))
    h_mod_q = {t: divide(poly, q)[1] for t, poly in h.items()}
    assert h_mod_q[1] == [F(-595), F(41)]
    for t in allowed:
        assert h_mod_q[t] == list(map(F, partition["h_mod_factor_ascending"][str(t)]))
        assert not divide(add(multiply(multiply(beta[t], beta[t]), h[1]), scale(h[t], -1)), q)[1]
    norm = [u * u + 21 * u * v + 94 * v * v for u, v in [beta[t] for t in allowed]]
    assert norm == list(map(F, field["norm_by_allowed_index"]))
    norm_row = [2 * value for value in norm]
    assert norm_row == field["scaled_norm_by_allowed_index"]
    columns = [column + [norm_row[i]] for i, column in enumerate(ordinary_columns)]
    target = ordinary_target + [F(0)]
    assert columns == leaf["full_column_by_allowed_index"] and target == list(map(F, leaf["full_target"]))
    matrix = [[column[i] for column in columns] for i in range(8)]

    multiplier_data = [
        ("divisibility", [-1496, 0, 0, 248, 152, 94, 53, -1], [0, 0, 0, 78, 0, 0, 0, -104], 0, 26),
        ("lower_bound", [-3374, 0, 0, 774, 349, 164, 59, 6], [-130, 0, 0, 0, 0, -65, 0, 1105], 3510, 65),
        ("upper_bound", [-1948, 0, 0, 388, 203, 98, 63, 2], [0, 0, 0, 0, 130, 65, 0, 455], 1950, 65),
    ]
    certificates = []
    for label, multiplier, expected_products, expected_rhs, normalization in multiplier_data:
        products = [dot(multiplier, column) for column in columns]
        rhs = dot(multiplier, target)
        assert products == expected_products and rhs == expected_rhs
        certificates.append({"name": label, "full_eight_row_integer_multiplier": multiplier, "column_evaluation_in_allowed_order": list(map(str, products)), "target_evaluation": str(rhs), "normalization_divisor": normalization, "normalized_column_evaluation": [str(value / normalization) for value in products], "normalized_target_evaluation": str(rhs / normalization)})
    assert math.gcd(3, 4) == 1
    lower, upper = F(54, 17), F(30, 7)
    assert 3 < lower <= upper < 6 and 6 - 3 == 3
    # These two exact certificates use only n1,n14,n25 >= 0; there is no
    # count or sign enumeration in obtaining the consecutive-multiple gap.
    augmented = [row + [rhs] for row, rhs in zip(matrix, target)]
    reduced, pivots, transform = reduce_rows(augmented, 8)
    assert len(pivots) == 6 and all(not any(row) for row in reduced[6:])
    assert all(dot(transform[i], [row[j] for row in augmented]) == reduced[i][j] for i in range(8) for j in range(9))
    constants = list(map(F, [-27, 48, 23, 0, 15, 0, 0, 0]))
    affine = [[F(8), F(17)], [F(-4), F(-8)], [F(-10, 3), F(-23, 3)], [F(4, 3), F(8, 3)], [F(-4), F(-7)], [F(1), F(0)], [F(0), F(1)], [F(1), F(2)]]
    assert all(dot(row, constants) == rhs for row, rhs in zip(matrix, target))
    assert all(dot(row, [vector[j] for vector in affine]) == 0 for row in matrix for j in range(2))
    assert [affine[allowed.index(t)] for t in [25, 59]] == [[F(1), F(0)], [F(0), F(1)]]
    witness = {int(t): F(n) for t, n in leaf["configuration"]["witness"]}
    assert len(witness) == 6 and all(dot(row, [witness.get(t, 0) for t in allowed]) == rhs for row, rhs in zip(matrix, target))
    result.update({
        "complete_inherited_source_scope_verified": True,
        "complete_sole_retained_leaf_verified": True,
        "old_joint_leaf_count": 2,
        "old_infeasible_joint_leaf_count": 1,
        "old_joint_leaf_identity_and_status": old_leaf_identity,
        "old_support_rejected_branch": [],
        "retained_leaf_identity": old_leaf_identity[0],
        "allowed_deletion_index": allowed,
        "spectrum_factor_with_multiplicity": [{"polynomial_descending": list(map(int, reversed(polynomial))), "multiplicity": multiplicity} for polynomial, multiplicity in factors],
        "characteristic_polynomial_descending": list(map(int, reversed(chi))),
        "minimal_polynomial_descending": list(map(int, reversed(m))),
        "chi_over_minimal_polynomial_descending": list(map(str, reversed(common))),
        "raw_y_parent_descending": list(map(str, reversed(y_parent))),
        "raw_characteristic_derivative_quotient_ascending": list(map(str, target_h)),
        "raw_h_ascending_by_type": {str(t): list(map(str, poly)) for t, poly in h.items()},
        "raw_h_mod_q_ascending_by_type": {str(t): list(map(str, poly)) for t, poly in h_mod_q.items()},
        "full_count_matrix": strings(matrix),
        "full_count_target": list(map(str, target)),
        "scaled_norm_row": list(map(str, norm_row)),
        "norm_row_scale": 2,
        "beta_ascending_by_type": {str(t): list(map(str, value)) for t, value in beta.items()},
        "three_integer_row_certificate": certificates,
        "normalized_count_identity": ["3*n13-4*n75=0", "17*n75-2*n1-n25=54", "7*n75+2*n14+n25=30"],
        "integer_count_contradiction": {"parameter_deletion_type": 75, "divisibility_modulus": 3, "coprime_coefficients": [3, 4], "lower_bound": str(lower), "upper_bound": str(upper), "strict_enclosing_consecutive_multiples": [3, 6], "nonnegative_count_types_used": [1, 14, 25], "contains_no_multiple_of_three": True},
        "row_rank": 6,
        "augmented_rank": 6,
        "affine_dimension": 2,
        "rref_augmented_matrix": strings(reduced),
        "rref_left_transform": strings(transform),
        "pivot_deletion_index": [allowed[j] for j in pivots],
        "affine_free_type_order": [25, 59],
        "affine_constant_in_allowed_order": list(map(str, constants)),
        "affine_coefficient_in_allowed_order": strings(affine),
        "producer_certificate_complete": True,
        "assessment_complete": True,
        "inherited_premise": "The frozen complete B22 profile/frame audit certifies earlier leaf exclusions and inherited projection/deletion coverage. This diagnostic verifies the full retained domain and new integer-count certificates without rerunning prior proofs.",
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

raise SystemExit(0 if result["assessment_complete"] else 1)
