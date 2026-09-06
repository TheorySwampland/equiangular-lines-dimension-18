"""Independent source-129 numerical reconstruction, standard library only.

Only the four columns in the sole retained source-129 leaf are reconstructed.
No producer, helper, previous auditor, solver or square-decision code is imported.
"""

import resource
import signal
import time

if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CPU, (1, 1))

import hashlib
import json
from fractions import Fraction as F
from math import comb
from pathlib import Path


WORK = Path(__file__).resolve().parent
SOURCE_ID = 129
TYPE_INDEX = [2, 7, 41, 60]
DELETION_COLUMN = [[1, -1, -10, 5, 23], [1, -1, -10, 7, 15],
                   [1, -1, -10, 11, 11], [1, -1, -10, 14, 2]]
QUADRATIC = [118, -23, 1]
BETA = [(F(1), F(0)), (F(13), F(-1)), (F(15), F(-1)), (F(17), F(-1))]
CPU_LIMIT = 1.0
WORK_LIMIT = 0.85


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def encoded(value):
    if isinstance(value, F):
        return str(value)
    if isinstance(value, (list, tuple)):
        return [encoded(item) for item in value]
    if isinstance(value, dict):
        return {str(key): encoded(item) for key, item in value.items()}
    return value


def multiply(left, right):
    answer = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            answer[i + j] += a * b
    return answer


def product(factors):
    answer = [1]
    for factor in factors:
        answer = multiply(answer, factor)
    return answer


def evaluate(polynomial, value):
    answer = 0
    for coefficient in reversed(polynomial):
        answer = answer * value + coefficient
    return answer


def deletion_polynomial(column):
    degree = len(column) - 1
    answer = [0] * (degree + 1)
    for j, coefficient in enumerate(column):
        power = degree - j
        for k in range(power + 1):
            answer[k] += coefficient * 2 ** j * comb(power, k) * (-11) ** (power - k)
    return answer


def reduce_field(polynomial):
    values = list(map(F, polynomial)) + [F(0)] * max(0, 2 - len(polynomial))
    for k in range(len(values) - 1, 1, -1):
        values[k - 1] += 23 * values[k]
        values[k - 2] -= 118 * values[k]
    return values[0], values[1]


def field_multiply(left, right):
    a, b = left
    c, d = right
    return a * c - 118 * b * d, a * d + b * c + 23 * b * d


def field_divide(left, right):
    a, b = left
    c, d = right
    norm = c * c + 23 * c * d + 118 * d * d
    require(norm != 0, "Zero quadratic-field denominator")
    return ((c + 23 * d) * a + 118 * d * b) / norm, (c * b - d * a) / norm


def field_trace(value):
    return 2 * value[0] + 23 * value[1]


def field_norm(value):
    a, b = value
    return a * a + 23 * a * b + 118 * b * b


def rref(matrix, right):
    width = len(matrix[0])
    rows = [list(map(F, row)) + [F(value)] for row, value in zip(matrix, right)]
    require(len(rows) == len(right) and all(len(row) == width + 1 for row in rows), "Linear system shape")
    pivots = []
    for column in range(width):
        pivot = next((i for i in range(len(pivots), len(rows)) if rows[i][column]), None)
        if pivot is None:
            continue
        position = len(pivots)
        rows[position], rows[pivot] = rows[pivot], rows[position]
        divisor = rows[position][column]
        rows[position] = [entry / divisor for entry in rows[position]]
        for i, row in enumerate(rows):
            if i != position and row[column]:
                multiplier = row[column]
                rows[i] = [a - multiplier * b for a, b in zip(row, rows[position])]
        pivots.append(column)
    require(all(any(row[:width]) or row[width] == 0 for row in rows), "Inconsistent linear system")
    particular = [F(0)] * width
    for i, column in enumerate(pivots):
        particular[column] = rows[i][width]
    free = [j for j in range(width) if j not in pivots]
    directions = []
    for column in free:
        direction = [F(0)] * width
        direction[column] = 1
        for i, pivot in enumerate(pivots):
            direction[pivot] = -rows[i][column]
        directions.append(direction)
    return particular, directions, pivots, free


def reconstruct():
    factors = [[5, 1], [-11, 1], [-17, 1], QUADRATIC]
    multiplicities = [41, 15, 1, 1]
    m = product(factors)
    derivative = [k * m[k] for k in range(1, len(m))]
    x_target = [0] * 5
    for j, factor in enumerate(factors):
        contribution = multiply([k * factor[k] for k in range(1, len(factor))],
                                product(factors[:j] + factors[j + 1:]))
        for k, value in enumerate(contribution):
            x_target[k] += multiplicities[j] * value
    ordinary_target = [F(0)] * 5
    for power, coefficient in enumerate(x_target):
        for k in range(power + 1):
            ordinary_target[k] += F(coefficient * comb(power, k) * 11 ** (power - k) * 2 ** k, 16)
    ordinary_target.reverse()
    require(ordinary_target == [59, -59, -590, 332, 1260], "Rebuilt complete ordinary target")
    hs = [deletion_polynomial(column) for column in DELETION_COLUMN]
    derivative_residue = reduce_field(derivative)
    residues = [reduce_field(h) for h in hs]
    require(reduce_field(m) == (0, 0) and reduce_field(x_target) == derivative_residue != (0, 0), "Simple quadratic target identity")
    reference_weight = field_divide(residues[0], derivative_residue)
    require(reference_weight == (F(-284, 34314), F(47, 34314)), "Independent reference projection weight")
    weights = [field_divide(h, derivative_residue) for h in residues]
    for residue, beta, weight in zip(residues, BETA, weights):
        require(field_multiply(residues[0], field_multiply(beta, beta)) == residue, "Saved beta identity")
        require(weight == field_multiply(reference_weight, field_multiply(beta, beta)), "Projection weight identity")
        require(field_trace(weight) > 0 and field_norm(weight) > 0, "Projection weight positivity at both embeddings")
    norm_row = [field_norm(beta) for beta in BETA]
    require(norm_row == [1, -12, -2, 16], "Exact signed norm row")
    ordinary_matrix = [list(row) for row in zip(*DELETION_COLUMN)]
    affine, directions, pivots, free = rref(ordinary_matrix, ordinary_target)
    require(pivots == [0, 1, 2] and free == [3], "Complete ordinary affine rank and free variable")
    direction = directions[0]
    require(affine == [49, F(23, 4), F(17, 4), 0] and direction == [1, F(-3, 4), F(-5, 4), 1], "Rebuilt ordinary affine count family")
    lower = max(-a / b for a, b in zip(affine, direction) if b > 0)
    upper = min(-a / b for a, b in zip(affine, direction) if b < 0)
    require((lower, upper) == (0, F(17, 5)), "Nonnegative ordinary affine interval")
    norm_constant = sum(a * b for a, b in zip(affine, norm_row))
    norm_slope = sum(a * b for a, b in zip(direction, norm_row))
    require((norm_constant, norm_slope) == (F(-57, 2), F(57, 2)), "Signed norm affine equation")
    parameter = -norm_constant / norm_slope
    full_matrix = ordinary_matrix + [norm_row]
    full_target = ordinary_target + [F(0)]
    counts, kernel, full_pivots, full_free = rref(full_matrix, full_target)
    require(full_pivots == [0, 1, 2, 3] and not kernel and not full_free, "Full count system must have a unique solution")
    require(parameter == 1 and counts == [50, 5, 3, 1] and counts == [a + parameter * b for a, b in zip(affine, direction)], "Forced exact counts")
    independent_rows = [0, 3, 4, 5]
    transposed_basis = [[full_matrix[j][i] for j in independent_rows] for i in range(4)]
    count_multipliers = []
    for i in range(4):
        values, nullspace, _, _ = rref(transposed_basis, [int(j == i) for j in range(4)])
        require(not nullspace, "Count functional uniqueness in the selected row basis")
        full = [F(0)] * 6
        for j, value in zip(independent_rows, values):
            full[j] = value
        require([sum(full[j] * full_matrix[j][k] for j in range(6)) for k in range(4)] == [int(k == i) for k in range(4)], "Full-row count left inverse")
        require(sum(a * b for a, b in zip(full, full_target)) == counts[i], "Full-row forced count evaluation")
        count_multipliers.append(full)
    basis = [(F(1), F(0)), (F(0), F(1))]
    weighted_reference = field_multiply((F(5), F(1)), reference_weight)
    gram = [[field_trace(field_multiply(weighted_reference, field_multiply(a, b))) for b in basis] for a in basis]
    raw_gram = [[field_trace(field_multiply(reference_weight, field_multiply(a, b))) for b in basis] for a in basis]
    count_gram = [[sum(n * beta[i] * beta[j] for n, beta in zip(counts, BETA)) for j in range(2)] for i in range(2)]
    require([[sum(raw_gram[i][k] * count_gram[k][j] for k in range(2)) for j in range(2)] for i in range(2)] == [[1, 0], [0, 1]], "Complete quadratic trace-frame inverse identity")
    require(gram == [[F(2, 7), F(29, 7)], [F(29, 7), F(431, 7)]], "Weighted quadratic coordinate Gram")
    require(gram[0][0] > 0 and gram[0][0] * gram[1][1] - gram[0][1] ** 2 == F(3, 7), "Weighted quadratic Gram positive definiteness")
    weighted_kernel = [[field_trace(field_multiply(weighted_reference, field_multiply(a, b))) for b in BETA] for a in BETA]
    raw_kernel = [[field_trace(field_multiply(reference_weight, field_multiply(a, b))) for b in BETA] for a in BETA]
    require(weighted_kernel == [[F(value, 7) for value in row] for row in [[2, -3, 1, 5], [-3, 15, 9, 3], [1, 9, 11, 13], [5, 3, 13, 23]]], "Full weighted quadratic kernel")
    diagonals = {root: [F(evaluate(h, root), evaluate(derivative, root)) for h in hs] for root in (-5, 11, 17)}
    diagonals["quadratic"] = [field_trace(weight) for weight in weights]
    require(diagonals[17] == [F(1, 66), 0, F(4, 66), F(4, 66)], "Independent E17 diagonal")
    require(diagonals[11] == [F(23, 84), F(5, 28), F(11, 84), F(1, 42)], "Independent E11 diagonal")
    amplitudes = [1, 0, 2, 2]
    require([F(a * a, 66) for a in amplitudes] == diagonals[17], "Signed rational E17 amplitude squares")
    require(sum(n * a * a for n, a in zip(counts, amplitudes)) == 66, "E17 rank-one amplitude normalization")
    scaled_diagonal = []
    for i in range(4):
        require(all(0 <= diagonal[i] <= 1 for diagonal in diagonals.values()), "Projection diagonal bounds")
        require(sum(diagonal[i] for diagonal in diagonals.values()) == 1, "Full diagonal projector resolution")
        value = 5 - 22 * diagonals[17][i] - weighted_kernel[i][i]
        require(value == 16 * diagonals[11][i], "Independent spectral decomposition E11 diagonal")
        scaled_diagonal.append(value)
    for root, rank in [(-5, 41), (11, 15), (17, 1), ("quadratic", 2)]:
        require(sum(n * d for n, d in zip(counts, diagonals[root])) == rank, "Exact projection rank trace")
    pair_cases = []
    for i in range(4):
        for j in range(i, 4):
            if i == j and counts[i] == 1:
                continue
            cases = []
            signs = (-1, 1) if amplitudes[i] * amplitudes[j] else (0,)
            for seidel in (-1, 1):
                for sign_product in signs:
                    value = F(seidel) - F(amplitudes[i] * amplitudes[j] * sign_product, 3) - weighted_kernel[i][j]
                    gap = scaled_diagonal[i] * scaled_diagonal[j] - value * value
                    off17 = F(amplitudes[i] * amplitudes[j] * sign_product, 66)
                    off11 = value / 16
                    offminus5 = -raw_kernel[i][j] - off17 - off11
                    gapminus5 = diagonals[-5][i] * diagonals[-5][j] - offminus5 * offminus5
                    cases.append({"seidel_sign": seidel, "amplitude_sign_product": sign_product,
                                  "scaled_E11_off_diagonal": value, "scaled_determinant": gap,
                                  "psd_allowed": gap >= 0,
                                  "rational17_off_diagonal": off17, "eleven_off_diagonal": off11,
                                  "minus5_off_diagonal": offminus5,
                                  "minus5_two_by_two_determinant": gapminus5,
                                  "passes_both_projector_pair_bounds": gap >= 0 and gapminus5 >= 0})
            pair_cases.append({"type_index": [TYPE_INDEX[i], TYPE_INDEX[j]], "case": cases})
    require(len(pair_cases) == 9 and sum(len(pair["case"]) for pair in pair_cases) == 28, "Complete local pair-case coverage")
    require(sum(case["psd_allowed"] for pair in pair_cases for case in pair["case"]) == 21, "Exact local pair-case classification")
    type_position = TYPE_INDEX.index(7)
    require(diagonals[17][type_position] == 0, "Type7 E17 zero-row premise")
    diagonal = scaled_diagonal[type_position]
    upper_off_diagonal = 1 - weighted_kernel[type_position][type_position]
    require((diagonal, upper_off_diagonal) == (F(20, 7), F(-8, 7)), "Type7 complete-block diagonal and off-diagonal bound")
    k = counts[type_position]
    quadratic_upper = k * diagonal + k * (k - 1) * upper_off_diagonal
    require(k == 5 and quadratic_upper == F(-60, 7) < 0, "Type7 full-block positive-semidefinite contradiction")
    require(3 * diagonal + 3 * 2 * upper_off_diagonal >= 0 and 4 * diagonal + 4 * 3 * upper_off_diagonal < 0, "Sharp integer type7 count bound")
    return {"minimal_polynomial_ascending": m, "full_x_target_ascending": x_target,
            "ordinary_target": ordinary_target, "h_ascending": hs,
            "derivative_mod_quadratic": derivative_residue, "h_mod_quadratic": residues,
            "reference_projection_weight": reference_weight, "projection_weight": weights,
            "norm_row": norm_row, "ordinary_affine_particular": affine,
            "ordinary_affine_direction": direction, "ordinary_affine_nonnegative_interval": [lower, upper],
            "norm_affine_constant": norm_constant, "norm_affine_slope": norm_slope,
            "unique_parameter": parameter, "unique_count": counts,
            "full_matrix_by_row": full_matrix, "full_target": full_target,
            "count_multiplier": count_multipliers, "weighted_gram": gram,
            "quadratic_projection_gram": raw_gram, "count_gram_matrix": count_gram,
            "weighted_kernel": weighted_kernel,
            "quadratic_projection_kernel": raw_kernel, "projection_diagonal": diagonals,
            "E17_amplitude_numerator": amplitudes, "E17_amplitude_squared_denominator": 66,
            "scaled_E11_diagonal": scaled_diagonal, "pair": pair_cases,
            "type7_count": k, "type7_count_upper_bound": 3,
            "type7_block_quadratic_upper_bound": quadratic_upper}


PRODUCER_NAME = "spectral_quadratic_field_pair_preflight.py"
PRODUCER_SHA256 = "d05f3ec2959a21b304d7a1f4d23f15add24f6bb625be8b7920e5dae9841e0de0"
RECORD_NAME = "spectral_quadratic_field_pair_preflight.json"
RECORD_SHA256 = "c5112601cd3b8f7d3f717d5d84cb0925f4f809027aaed883f9423bb32ae76fe0"
PREFIX = "spectral_quadratic_field_extension"
ORDINARY_NAME = "spectral_deletion_resume_record/e6ebdfce8059b99a601c45a0231f435fea5177de90c1bad5788ee0c44b2b9162.json"
FIXED_INPUT = {
    "spectral_quadratic_field_pair_preflight_theory_audit.md": "1df068e67039d664262e705fff8f9bbe6369f61b7652370f308e333d0aef78df",
    PREFIX + ".py": "f2245c3cfd8801864eebe4537e806db4f0f22851345ad914d30732c28a462388",
    PREFIX + "_profile.py": "81eb8daaeb9faf8e1c1de14659b23976ff5dd1e34a73270e1262132e34ca8d73",
    PREFIX + "_profile.json": "1afc7ca358bcd83ae3dc73374e45a2d21b17003079f6eedb7a376f504c91ee9f",
    PREFIX + "_frame.py": "082623572b51352355cf6e8cc9b07baded96291f69283a9085dd0b7f8348d998",
    PREFIX + "_frame.json": "75a2a64284b1c0cf9ae843a49cadda540d37d9374cd75bfd22ab6a122a589c27",
    PREFIX + "_audit.py": "f082b0b6add1bf69ab42b102ed97c94e053ae8a8ea3b3e096900d7e89b1eea26",
    PREFIX + "_audit.json": "c077025c268a466e7c3a3a049b8bceb14b0b1e63cb0c1490f28caaee7b113747",
    "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    "spectral_rank_one_odd.json": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
    ORDINARY_NAME: "4f4b54c9b510617469296d5f73cb4b2dcd958b92eb182b95b78a38907ccc3afb",
}
RESULT = {
    "scope": "Independent B24 reconstruction of only source129's unique retained four-column leaf and its complete count/projector/capacity certificate",
    "source_id": SOURCE_ID, "audit_complete": False, "audited_assessment_complete": False,
    "complete_incoming_parent_coverage_verified": False,
    "independent_standard_library_verifier": True,
    "producer_or_helper_or_old_auditor_imported": False,
    "new_square_decisions_run": False, "linear_programs_run": False,
    "integer_or_polynomial_factorization_run": False,
    "global_sign_assignment_search_run": False, "other_parent_arithmetic_run": False,
    "old_exclusion_certificates_recomputed": False,
    "budget_whole_process_cpu_seconds": CPU_LIMIT,
    "working_cpu_deadline_seconds_including_import": WORK_LIMIT,
    "completed_stage": [], "failure": None,
    "artifact_sha256": {PRODUCER_NAME: PRODUCER_SHA256, RECORD_NAME: RECORD_SHA256},
    "verified_input_sha256": {},
}


def read_bound(name, digest):
    path = (WORK / name).resolve()
    require(path.is_relative_to(WORK), "Bound input escaped the work directory")
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == digest, "Frozen input hash mismatch: " + name)
    return json.loads(raw) if name.endswith(".json") else raw


def candidate(data):
    require(type(data["candidate"]) is list, "Inherited candidate collection must be a list")
    found = [row for row in data["candidate"] if row["source_id"] == SOURCE_ID]
    require(len(found) == 1, "Unique source129 identity")
    return found[0]


def verify_numeric(saved, expected, label):
    if type(expected) is bool:
        require(saved is expected, label + ": boolean")
    elif isinstance(expected, (F, int)):
        require(type(saved) in (int, str) and F(saved) == expected, label + ": rational value")
    elif isinstance(expected, (tuple, list)):
        require(type(saved) is list and len(saved) == len(expected), label + ": list shape")
        for i, (actual, value) in enumerate(zip(saved, expected)):
            verify_numeric(actual, value, label + "[" + str(i) + "]")
    elif isinstance(expected, dict):
        require(type(saved) is dict and set(saved) == set(expected), label + ": dictionary coverage")
        for key, value in expected.items():
            verify_numeric(saved[key], value, label + "." + key)
    else:
        require(saved == expected, label + ": identity")


def bind_incoming(record):
    loaded = {name: read_bound(name, digest) for name, digest in FIXED_INPUT.items()}
    require(record["input_sha256"] == FIXED_INPUT, "Complete producer input manifest")
    profile, frame, audit = (loaded[PREFIX + suffix] for suffix in ("_profile.json", "_frame.json", "_audit.json"))
    selected = [99, 106, 116, 129, 189, 281, 231, 29, 98]
    for data in (profile, frame):
        require(data["assessment_complete"] is True and data["failure"] is None and data["pending_source_id"] == [], "Frozen B23 producer completion")
        require(data["selected_source_id"] == data["completed_source_id"] == selected, "Frozen B23 producer scope")
    for key in ("audit_complete", "profile_audit_complete", "frame_audit_complete", "all_selected_parents_audited"):
        require(audit[key] is True, "Frozen B23 independent completion: " + key)
    require(audit["failure"] is None and audit["pending_source_id"] == [] and audit["completed_source_id"] == selected, "Frozen B23 independent audit scope")
    require(audit["artifact_sha256"] == {name: FIXED_INPUT[name] for name in (PREFIX + "_profile.json", PREFIX + "_frame.json")}, "Frozen B23 producer/audit binding")
    require(audit["auditor_sha256"] == FIXED_INPUT[PREFIX + "_audit.py"], "Frozen B23 auditor identity")
    require(profile["producer_sha256"] == FIXED_INPUT[PREFIX + "_profile.py"] and frame["producer_sha256"] == FIXED_INPUT[PREFIX + "_frame.py"], "Frozen B23 producer identities")
    require(audit["verified_profile_input_sha256"] == profile["input_sha256"] and audit["verified_frame_input_sha256"] == frame["input_sha256"], "Independently frozen B23 input chains")
    pp, pf, pa = candidate(profile), candidate(frame), candidate(audit)
    require(pp["complete"] is True and pf["complete"] is True and pa["profile_audit"] == pa["frame_audit"] == "pass", "Source129 inherited completion")
    require(pf["excluded"] is False and pa["excluded"] is False, "Source129 was retained")
    require(len(pp["branch"]) == len(pf["branch"]) == len(pa["verified_inherited_branch"]) == 1, "Complete inherited source129 branch coverage")
    require(pp["support_rejected_branch"] == pa["inherited_support_rejected_branch"] == [], "Source129 preceding support coverage")
    identity = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one",
                "source_file": "spectral_rank_one_odd.json", "source_sha256": FIXED_INPUT["spectral_rank_one_odd.json"],
                "projection_joint_class_index": 1}
    pb, branch = pp["branch"][0], pf["branch"][0]
    require(branch["inherited_projection_identity"] == identity and all(pb[key] == value for key, value in identity.items()), "Full inherited R1 branch identity")
    require(len(branch["leaf"]) == len(pb["joint_class"]) == pa["verified_joint_leaf_count"] == 17, "Complete seventeen-leaf incoming coverage")
    all_identities = []
    for index, (leaf, frozen) in enumerate(zip(branch["leaf"], pb["joint_class"])):
        require(leaf["joint_leaf_index"] == index and leaf["field_class_index_by_factor"] == frozen["field_class_index_by_factor"] and leaf["allowed_deletion_index"] == frozen["allowed_deletion_index"], "Inherited leaf index and allowed domain")
        require(leaf["configuration"]["status"] in ("infeasible", "rationally feasible"), "Frozen leaf certificate status")
        all_identities.append({"inherited_projection_identity": identity, "joint_leaf_index": index,
                               "field_class_index_by_factor": leaf["field_class_index_by_factor"],
                               "allowed_deletion_index": leaf["allowed_deletion_index"],
                               "configuration_status": leaf["configuration"]["status"]})
    require(pa["verified_leaf_identity"] == all_identities, "All seventeen frozen independent leaf identities")
    retained = [leaf for leaf in branch["leaf"] if leaf["configuration"]["status"] == "rationally feasible"]
    require(len(retained) == 1, "The new obstruction must close the unique remaining leaf")
    leaf = retained[0]
    require(leaf["joint_leaf_index"] == 1 and leaf["field_class_index_by_factor"] == [1], "Unique retained field-class identity")
    require(leaf["allowed_deletion_index"] == pf["retained_union_deletion_index"] == pa["retained_union_deletion_index"] == TYPE_INDEX, "Unique retained four-column domain")
    require(record["inherited_leaf_identity"] == all_identities[1] and record["complete_incoming_parent_coverage_bound"] is True, "Producer complete incoming parent coverage")
    old = candidate(loaded["spectral_rank_one_odd.json"])
    meta = candidate(loaded["spectral_resultant_squareclass_profile.json"])
    ordinary = loaded[ORDINARY_NAME]
    require(ordinary["complete"] is True and len(ordinary["deck"]) == ordinary["deck_size"] == 67, "Frozen complete ordinary record")
    for owner in (pp, pf, meta):
        require((owner["ordinary_record_file"], owner["ordinary_record_sha256"]) == (ORDINARY_NAME, FIXED_INPUT[ORDINARY_NAME]), "Ordinary record source identity")
    require((old["record_file"], old["record_sha256"]) == (ORDINARY_NAME, FIXED_INPUT[ORDINARY_NAME]), "Old R1 ordinary binding")
    require(profile["input_sha256"][ORDINARY_NAME] == FIXED_INPUT[ORDINARY_NAME], "Frozen profile ordinary hash")
    require(profile["input_sha256"]["spectral_rank_one_odd.json"] == FIXED_INPUT["spectral_rank_one_odd.json"], "Frozen profile R1 source hash")
    require(profile["input_sha256"]["spectral_resultant_squareclass_profile.json"] == FIXED_INPUT["spectral_resultant_squareclass_profile.json"], "Frozen factor metadata hash")
    require(old["joint_class"][1]["allowed_deletion_index"] == pb["allowed_deletion_index"] == branch["before_field_allowed_deletion_index"], "Inherited R1 allowed column order")
    require([ordinary["deck"][i] for i in TYPE_INDEX] == DELETION_COLUMN, "Four original ordinary columns")
    require([(factor["polynomial_descending"], factor["multiplicity"]) for factor in meta["factor"]] == [([1, -17], 1), ([1, -11], 15), ([1, -23, 118], 1)], "Complete source129 characteristic factor multiplicities")
    RESULT["verified_input_sha256"] = dict(FIXED_INPUT)
    RESULT["inherited_leaf_identity"] = all_identities[1]
    RESULT["inherited_total_leaf_count"] = 17
    RESULT["inherited_infeasible_leaf_count"] = 16
    RESULT["complete_incoming_parent_coverage_verified"] = True
    RESULT["completed_stage"].append("frozen input and sole remaining leaf coverage")
    return {"profile": pp, "frame": pf, "part": pb["factor_partition"][0], "leaf": leaf,
            "old_rank_one": old, "metadata": meta, "ordinary": ordinary}


def verify_record(record, model, context):
    counts = model["unique_count"]
    leaf, part = context["leaf"], context["part"]
    require(len(context["profile"]["quadratic_factor"]) == len(leaf["factor_frame"]) == 1, "Single inherited quadratic factor")
    factor = context["profile"]["quadratic_factor"][0]
    require(factor["polynomial_descending"] == [1, -23, 118] and factor["factor_index_in_metadata"] == 2 and factor["multiplicity"] == 1, "Inherited simple quadratic factor")
    require(part["factor_position"] == 0 and part["class"][1]["representative_deletion_index"] == 2 and part["class"][1]["allowed_deletion_index"] == TYPE_INDEX, "Inherited complete quadratic class")
    for owner in (context["metadata"], context["profile"], context["frame"]):
        verify_numeric(owner["minimal_polynomial_descending"], model["minimal_polynomial_ascending"][::-1], "Independent full minimal polynomial")
    verify_numeric(context["ordinary"]["target"], model["ordinary_target"], "Independent original target")
    full_columns = [list(column) + [norm] for column, norm in zip(DELETION_COLUMN, model["norm_row"])]
    verify_numeric(leaf["full_column_by_allowed_index"], full_columns, "Inherited full six-row columns")
    verify_numeric(leaf["full_target"], model["full_target"], "Inherited full six-row target")
    verify_numeric(leaf["configuration"]["witness"], [[i, n] for i, n in zip(TYPE_INDEX, counts)], "Frozen witness versus independently forced counts")
    verify_numeric(part["minimal_derivative_mod_factor_ascending"], model["derivative_mod_quadratic"], "Inherited minimal derivative residue")
    for position, index in enumerate(TYPE_INDEX):
        verify_numeric(part["h_mod_factor_ascending"][str(index)], model["h_mod_quadratic"][position], "Inherited deletion residue")
        verify_numeric(part["projection_weight_ascending"][str(index)], model["projection_weight"][position], "Inherited quadratic projection weight")
        verify_numeric(leaf["factor_frame"][0]["beta_ascending"][str(index)], BETA[position], "Inherited certified beta")
    expected_counts = {
        "allowed_deletion_index": TYPE_INDEX, "full_column_by_allowed_index": full_columns,
        "full_target": model["full_target"], "ordinary_rank": 3, "coefficient_rank": 4, "augmented_rank": 4,
        "ordinary_affine_base": model["ordinary_affine_particular"],
        "ordinary_affine_direction": model["ordinary_affine_direction"], "parameter": "n60",
        "norm_row_affine_constant": model["norm_affine_constant"], "norm_row_affine_slope": model["norm_affine_slope"],
        "unique_count": counts, "row_multiplier_by_type": model["count_multiplier"],
        "type7_count_row_multiplier": model["count_multiplier"][1], "type7_forced_count": counts[1],
    }
    verify_numeric(record["count_system"], expected_counts, "All count ranks, affine equations and full row multipliers")
    RESULT["full_count_equation_count"] = 6
    RESULT["verified_count_multiplier_count"] = 4
    RESULT["ordinary_rank"] = 3
    RESULT["coefficient_rank"] = RESULT["augmented_rank"] = 4
    RESULT["unique_count"] = encoded(counts)
    RESULT["completed_stage"].append("independent affine and unique full count reconstruction")
    m = model["minimal_polynomial_ascending"]
    derivative = [j * m[j] for j in range(1, len(m))]
    normalization = evaluate(derivative, 17)
    numerators = [evaluate(h, 17) for h in model["h_ascending"]]
    old = context["old_rank_one"]
    require(old["simple_integer_eigenvalue"] == [17] and len(old["root"]) == 1, "Inherited simple rational root coverage")
    root = old["root"][0]
    require(root["eigenvalue"] == 17 and root["minimal_polynomial_derivative"] == root["positive_rank_one_trace"] == normalization == 2112, "Independent rational projector normalization")
    verify_numeric([root["diagonal"][i] for i in TYPE_INDEX], numerators, "Independent rational projector diagonal numerators")
    expected_projector = {
        "full_minimal_polynomial_descending": m[::-1],
        "characteristic_factor": [{"polynomial_descending": f, "multiplicity": n} for f, n in [([1, 5], 41), ([1, -17], 1), ([1, -11], 15), ([1, -23, 118], 1)]],
        "h_polynomial_ascending_by_type": model["h_ascending"], "quadratic_factor_descending": QUADRATIC[::-1],
        "beta_ascending_by_type": BETA, "reference_weight_ascending": model["reference_projection_weight"],
        "trace_matrix": model["quadratic_projection_gram"], "count_gram_matrix": model["count_gram_matrix"],
        "weighted_trace_matrix": model["weighted_gram"], "quadratic_projector_type_kernel": model["quadratic_projection_kernel"],
        "weighted_quadratic_type_kernel": model["weighted_kernel"], "rational17_unnormalized_diagonal": numerators,
        "rational17_normalization": normalization, "rational17_amplitude_numerator": model["E17_amplitude_numerator"],
        "rational17_amplitude_squared_denominator": model["E17_amplitude_squared_denominator"],
        "rational17_diagonal": model["projection_diagonal"][17], "eleven_diagonal": model["projection_diagonal"][11],
        "minus5_diagonal": model["projection_diagonal"][-5],
        "common_quadratic_coordinate_switch": "One rational sign per coordinate, shared at both embeddings; beta is then fixed by type",
        "rational17_coordinate_sign": "Independent sigma_v for every nonzero coordinate, including coordinates of the same type",
        "rational17_zero_row_type": [7],
    }
    verify_numeric(record["projector"], expected_projector, "All projector polynomials, kernels, diagonal traces and independent signs")
    RESULT["projector_type_diagonal_count"] = 16
    RESULT["quadratic_kernel_entry_count"] = 16
    RESULT["weighted_quadratic_kernel_entry_count"] = 16
    RESULT["all_projector_trace_and_diagonal_identities_verified"] = True
    RESULT["independent_coordinate_signs_preserved"] = True
    RESULT["completed_stage"].append("independent quadratic and rational projector reconstruction")
    expected_pairs = []
    for pair in model["pair"]:
        cases = []
        for case in pair["case"]:
            cases.append({"seidel_entry": case["seidel_sign"],
                          "rational_sign_product": case["amplitude_sign_product"] or None,
                          "rational17_off_diagonal": case["rational17_off_diagonal"],
                          "eleven_off_diagonal": case["eleven_off_diagonal"],
                          "minus5_off_diagonal": case["minus5_off_diagonal"],
                          "eleven_two_by_two_determinant": case["scaled_determinant"] / 256,
                          "minus5_two_by_two_determinant": case["minus5_two_by_two_determinant"],
                          "passes_both_projector_pair_bounds": case["passes_both_projector_pair_bounds"]})
        expected_pairs.append({"type_pair": pair["type_index"], "case": cases})
    verify_numeric(record["local_pair"], expected_pairs, "All nine occurring pairs and twenty-eight local sign cases")
    require(record["local_pair_count"] == len(expected_pairs) == 9 and record["local_sign_case_count"] == 28, "Complete local pair totals")
    passes = sum(case["passes_both_projector_pair_bounds"] for pair in expected_pairs for case in pair["case"])
    require(passes == 21, "Exact combined pair PSD outcomes")
    require([case["seidel_entry"] for pair in expected_pairs if pair["type_pair"] == [7, 7] for case in pair["case"] if case["passes_both_projector_pair_bounds"]] == [1], "Type7 pair signs forced to positive")
    RESULT["local_pair_count"] = 9
    RESULT["local_sign_case_count"] = 28
    RESULT["two_by_two_determinant_count"] = 56
    RESULT["local_psd_allowed_case_count"] = passes
    RESULT["local_psd_rejected_case_count"] = 28 - passes
    RESULT["local_pair_cases_are_only_necessary_conditions"] = True
    RESULT["completed_stage"].append("complete local pair determinant reconstruction")
    expected_capacity = {"type_index": 7, "forced_count": counts[1],
                         "rational17_zero_diagonal_and_row": True,
                         "weighted_quadratic_diagonal": model["weighted_kernel"][1][1],
                         "scaled_eleven_diagonal": model["scaled_E11_diagonal"][1],
                         "scaled_eleven_off_diagonal_upper_bound": 1 - model["weighted_kernel"][1][1],
                         "integer_capacity": 3, "forced_count_exceeds_capacity": True,
                         "all_ones_scaled_quadratic_form_upper_bound": model["type7_block_quadratic_upper_bound"],
                         "all_ones_unscaled_quadratic_form_upper_bound": model["type7_block_quadratic_upper_bound"] / 16,
                         "bound_formula": "4*n7*(7-2*n7)/7 for 16*P11; positivity requires n7<=7/2"}
    verify_numeric(record["capacity_certificate"], expected_capacity, "Complete type7 capacity contradiction")
    require(record["retained_leaf_contradiction_verified"] is True and record["parent_exclusion_follows_conditional_on_independent_audit"] is True, "Producer final scope flags")
    RESULT["capacity_certificate"] = encoded(expected_capacity)
    RESULT["completed_stage"].append("sole retained leaf and whole-source contradiction")
    RESULT["independent_reconstruction"] = encoded(model)
    RESULT["excluded_source_id"] = [SOURCE_ID]
    RESULT["parent_excluded"] = True


def main():
    output = WORK / "spectral_quadratic_field_pair_preflight_numeric_audit.json"
    require(not output.exists(), "Exactly one new bounded arithmetic audit is authorized")
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, WORK_LIMIT - time.process_time()))
    status = 1
    try:
        read_bound(PRODUCER_NAME, PRODUCER_SHA256)
        record = read_bound(RECORD_NAME, RECORD_SHA256)
        require(record["source_id"] == SOURCE_ID and record["assessment_complete"] is True and record["failure"] is None, "Complete source129 producer")
        require(record["independent_audit_complete"] is False and record["producer_sha256"] == PRODUCER_SHA256, "Producer independent-audit and identity fields")
        require(record["budget_whole_process_cpu_seconds"] == 1 and record["working_cpu_deadline_seconds_including_import"] == 0.75 and 0 <= record["elapsed_cpu_seconds_including_import_before_output"] < 1, "Producer authorized CPU bound")
        for key in ("new_square_decisions_run", "linear_programs_run", "integer_or_polynomial_factorization_run", "sign_assignment_search_run", "other_parent_arithmetic_run"):
            require(record[key] is False, "Producer scope flag: " + key)
        context = bind_incoming(record)
        model = reconstruct()
        verify_record(record, model, context)
        RESULT["audit_complete"] = RESULT["audited_assessment_complete"] = True
        RESULT["audit"] = "pass"
        status = 0
    except BudgetExpired:
        RESULT["failure"] = "Whole-process working CPU deadline expired; independent audit incomplete"
        RESULT["audit"] = "incomplete"
    except Exception as exc:
        RESULT["failure"] = type(exc).__name__ + ": " + str(exc)
        RESULT["audit"] = "fail"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        RESULT["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        RESULT["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
        with output.open("x") as stream:
            stream.write(json.dumps(RESULT, indent=2) + "\n")
        print(json.dumps({key: value for key, value in RESULT.items() if key not in ("independent_reconstruction", "verified_input_sha256")}, indent=2))
        print("Whole-process CPU seconds after audit output: %.6f" % time.process_time())
    return status


if __name__ == "__main__":
    raise SystemExit(main())
