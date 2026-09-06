#!/usr/bin/env python3
"""Independent exact audit of source 217; never imports the producer.

One authorized execution only. The working CPU deadline is 0.75 seconds;
the one-second process limit includes imports, verification and output.
"""

import time

_start_checkpoint = time.process_time()
import hashlib
import json
import os
import resource
import signal
import sys
from fractions import Fraction as Q
from pathlib import Path

resource.setrlimit(resource.RLIMIT_CPU, (1, 1))


def timeout(_signum, _frame):
    raise TimeoutError("One-second total CPU deadline")


signal.signal(signal.SIGPROF, timeout)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 1 - time.process_time()))

BASE = Path(__file__).resolve().parent
STEM = "spectral_quadratic_field_pair_support_217_preflight"
ORDINARY = "spectral_deletion_resume_record/b2079bf244c5bbc373b36b2d1fba43f2264ee24f722a50906a3b912e8e0f6a7e.json"
FROZEN = {
    "spectral_quadratic_field_remaining_frame.json": "c3f45fc7b2686c22abe4adb4ab3674fc8bca15706337127192eee3b3e4b406da",
    "spectral_quadratic_field_remaining_profile.json": "4ea8a2ea02deb12f8318ff17571a84e9fcb93616dd6386a66bd35805265e95a8",
    "spectral_quadratic_field_remaining_audit.json": "e7e32ec0b928366ba5371d7d0e63b6ebeb901d0d12932c71e266a825e4602917",
    "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    ORDINARY: "a4e86ca4fa63f9310491db85ba99d5411241004562c8c8aebb99509c587d9194",
}
ALLOWED = [8, 9, 20, 49, 194, 211, 226, 273]
IDENTITY_KEYS = ["inherited_branch_index", "support_case_index", "family", "source_file", "source_sha256", "projection_joint_class_index"]
QFACTOR = [82, -19, 1]


def require(condition, reason):
    if not condition:
        raise AssertionError(reason)


def budget():
    require(time.process_time() < 0.75, "Working CPU deadline reached")


def read_bound(name, digest):
    raw = (BASE / name).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == digest, "Frozen digest: " + name)
    result = json.loads(raw)
    budget()
    return result


def chosen(document):
    rows = [row for row in document["candidate"] if row["source_id"] == 217]
    require(len(rows) == 1, "Unique source-217 record")
    return rows[0]


# Ascending polynomials; all arithmetic is local and exact.
def trim(p):
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p


def add(a, b):
    c = [0] * max(len(a), len(b))
    for i, value in enumerate(a):
        c[i] += value
    for i, value in enumerate(b):
        c[i] += value
    return trim(c)


def scale(a, coefficient):
    return trim([coefficient * value for value in a])


def multiply(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return trim(c)


def power(a, exponent):
    p = [1]
    for _ in range(exponent):
        p = multiply(p, a)
    return p


def divide(a, b):
    r = list(map(Q, trim(a)))
    b = trim(b)
    q = [Q(0)] * max(1, len(r) - len(b) + 1)
    while len(r) >= len(b) and any(r):
        degree = len(r) - len(b)
        coefficient = r[-1] / b[-1]
        q[degree] = coefficient
        for j, value in enumerate(b):
            r[j + degree] -= coefficient * value
        r = trim(r)
    return trim(q), trim(r)


def quotient(a, b):
    q, r = divide(a, b)
    require(r == [0], "Exact polynomial division")
    return q


def derivative(p):
    return trim([i * p[i] for i in range(1, len(p))])


def compose(p, linear):
    result = [0]
    for coefficient in reversed(p):
        result = add(multiply(result, linear), [coefficient])
    return result


def dot(a, b):
    require(len(a) == len(b), "Dot-product dimension")
    return sum(x * y for x, y in zip(a, b))


def rational_list(values):
    return list(map(Q, values))


def strings(values):
    return [str(x) for x in values]


def reduced(matrix):
    work = [rational_list(row) for row in matrix]
    rank = 0
    pivots = []
    for column in range(len(work[0]) - 1):
        pivot = next((i for i in range(rank, len(work)) if work[i][column]), None)
        if pivot is None:
            continue
        work[rank], work[pivot] = work[pivot], work[rank]
        divisor = work[rank][column]
        work[rank] = [x / divisor for x in work[rank]]
        for i in range(len(work)):
            if i != rank and work[i][column]:
                coefficient = work[i][column]
                work[i] = [x - coefficient * y for x, y in zip(work[i], work[rank])]
        pivots.append(column)
        rank += 1
    return work, pivots


def audit(producer_hash):
    documents = {name: read_bound(name, digest) for name, digest in FROZEN.items()}
    frame_document = documents["spectral_quadratic_field_remaining_frame.json"]
    profile_document = documents["spectral_quadratic_field_remaining_profile.json"]
    old_audit = documents["spectral_quadratic_field_remaining_audit.json"]
    factor = chosen(documents["spectral_resultant_squareclass_profile.json"])
    frame, profile, old = map(chosen, (frame_document, profile_document, old_audit))
    raw = documents[ORDINARY]
    producer = read_bound(STEM + ".json", producer_hash)

    for key in ("audit_complete", "frame_audit_complete", "profile_audit_complete"):
        require(old_audit[key] is True, "Frozen old audit complete: " + key)
    for name in ("spectral_quadratic_field_remaining_frame.json", "spectral_quadratic_field_remaining_profile.json"):
        require(old_audit["artifact_sha256"][name] == FROZEN[name], "Old audit artifact binding")
    for name in (ORDINARY, "spectral_resultant_squareclass_profile.json"):
        require(old_audit["verified_frame_input_sha256"][name] == FROZEN[name], "Old audit raw-input binding")
    require(old["frame_audit"] == old["profile_audit"] == "pass", "Old source-217 audit PASS")
    require(old["verified_joint_leaf_count"] == old["joint_leaf_count_before_lp"] == 179, "All old leaf alternatives")
    require(old["inherited_branch_count"] == 3 and old["support_rejected_branch_count"] == 3, "Original branch coverage")
    require(len(profile["support_rejected_branch"]) == 3, "Three rejected support alternatives")
    require(profile["support_rejected_branch"] == old["inherited_support_rejected_branch"], "Every original support rejection matches audited scope")
    for evidence in (frame, profile, factor):
        require(evidence["ordinary_record_file"] == ORDINARY, "Ordinary source path")
        require(evidence["ordinary_record_sha256"] == FROZEN[ORDINARY], "Ordinary source SHA")
    require(raw["complete"] is True and frame["complete"] is True and profile["complete"] is True, "Frozen source records complete")
    require(raw["deck_size"] == len(raw["deck"]) == 274, "Complete ordinary type deck")
    require(hashlib.sha256(json.dumps(raw["F_coefficient"], separators=(",", ":")).encode()).hexdigest() == raw["spectrum_key"], "Raw spectrum-key binding")

    # Derive the characteristic polynomial directly from the raw F record.
    yparent = scale(multiply(multiply(power([8, 1], 41), [0, 1]), list(reversed(raw["F_coefficient"]))), Q(1, 2))
    spectrum = [([5, 1], 41), ([-9, 1], 1), ([-11, 1], 11), ([-13, 1], 2), ([-15, 1], 2), (QFACTOR, 1)]
    chi, minimal, common = [1], [1], [1]
    for polynomial, multiplicity in spectrum:
        chi = multiply(chi, power(polynomial, multiplicity))
        minimal = multiply(minimal, polynomial)
        common = multiply(common, power(polynomial, multiplicity - 1))
    require(len(chi) == 60 and chi[-1] == 1, "Monic degree-59 characteristic polynomial")
    require(compose(chi, [11, 2]) == scale(yparent, 2 ** 59), "Raw F reconstructs full characteristic polynomial")
    require(multiply(common, minimal) == chi, "Full characteristic/minimal quotient")
    for evidence in (frame, profile, factor):
        require(list(reversed(minimal)) == evidence["minimal_polynomial_descending"], "Full minimal-polynomial coefficients")
    require(scale(compose(minimal, [11, 2]), Q(1, 128)) == list(reversed(rational_list(raw["squarefree"]))), "Raw squarefree y-polynomial")
    require(raw["eleven_multiplicity"] == 11, "Eleven-eigenspace multiplicity")
    expected_factors = sorted((tuple(reversed(p)), n) for p, n in spectrum[1:])
    actual_factors = sorted((tuple(row["polynomial_descending"]), row["multiplicity"]) for row in factor["factor"])
    require(actual_factors == expected_factors, "All residual factor multiplicities")
    target_x = quotient(derivative(chi), common)
    target_y = scale(compose(target_x, [11, 2]), Q(1, 64))
    ordinary_target = list(reversed(target_y))
    require(ordinary_target == raw["target"], "All seven raw ordinary target rows")
    require(ordinary_target == rational_list(frame["rebuilt_full_ordinary_target_descending"]), "Frame target reconstruction")
    require(ordinary_target == rational_list(profile["rebuilt_full_target_descending"]), "Profile target reconstruction")
    ycommon = scale(compose(common, [11, 2]), Q(1, 2 ** 52))
    require(multiply(ycommon, target_y) == derivative(yparent), "Independent y-parent derivative identity")
    budget()

    # Compare every leaf and all inherited branch identities with both frozen
    # profile and independently audited metadata. Prior infeasibility proofs
    # remain frozen premises and are not recalculated.
    require(len(frame["branch"]) == len(profile["branch"]) == len(old["verified_inherited_branch"]) == 3, "Three complete inherited branches")
    identities = []
    retained = []
    dual_count = 0
    branch_sizes = []
    for branch_number, (fb, pb, ab) in enumerate(zip(frame["branch"], profile["branch"], old["verified_inherited_branch"])):
        identity = fb["inherited_projection_identity"]
        require(identity == ab["inherited_projection_identity"], "Audited inherited branch identity")
        require(identity == {key: pb[key] for key in IDENTITY_KEYS}, "Profile inherited branch identity")
        require(identity["inherited_branch_index"] == branch_number, "Ordered inherited branches")
        require(identity["support_case_index"] == 2 * branch_number + 1 and identity["projection_joint_class_index"] == 2 * branch_number, "All three original surviving support cases")
        require(identity["family"] == "rank_one" and identity["source_file"] == "spectral_rank_one_odd.json" and identity["source_sha256"] == "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e", "Original rank-one binding")
        require(fb["before_field_allowed_deletion_index"] == pb["allowed_deletion_index"] == ab["before_field_allowed_deletion_index"], "Complete branch domain")
        require(fb["omitted_all_zero_joint_class"] == ab["omitted_all_zero_joint_class"] == [], "No omitted all-zero classes")
        require(len(fb["leaf"]) == len(pb["joint_class"]) == ab["verified_joint_leaf_count"], "Full branch leaf count")
        branch_sizes.append(len(fb["leaf"]))
        for leaf_number, (leaf, joint) in enumerate(zip(fb["leaf"], pb["joint_class"])):
            allowed = leaf["allowed_deletion_index"]
            require(leaf["joint_leaf_index"] == leaf_number, "Leaf ordering")
            require(allowed == joint["allowed_deletion_index"], "Every complete allowed leaf domain")
            require(leaf["field_class_index_by_factor"] == joint["field_class_index_by_factor"], "Every field-class signature")
            status = leaf["configuration"]["status"]
            identity_row = {"inherited_projection_identity": identity, "joint_leaf_index": leaf_number, "field_class_index_by_factor": leaf["field_class_index_by_factor"], "allowed_deletion_index": allowed, "configuration_status": status}
            identities.append(identity_row)
            columns = leaf["full_column_by_allowed_index"]
            require(len(columns) == len(allowed), "Full leaf columns retained")
            require(all(column[:7] == raw["deck"][index] for index, column in zip(allowed, columns)), "Every old leaf ordinary column")
            target = rational_list(leaf["full_target"])
            require(target[:7] == ordinary_target and target[7:] == [0], "Every old leaf full target")
            if status == "infeasible":
                dual_count += 1
            else:
                require(status == "rationally feasible", "Known old configuration status")
                retained.append((identity_row, leaf))
        budget()
    require(branch_sizes == [72, 59, 48], "Exact inherited branch sizes")
    require(identities == old["verified_leaf_identity"], "All 179 independently audited leaf identities")
    require(dual_count == 178 and len(retained) == 1, "Sole retained leaf after 178 old exclusions")
    identity, leaf = retained[0]
    require(identity["inherited_projection_identity"]["inherited_branch_index"] == 0 and identity["joint_leaf_index"] == 4 and identity["field_class_index_by_factor"] == [4], "Exact retained leaf identity")
    require(leaf["allowed_deletion_index"] == frame["retained_union_deletion_index"] == old["retained_union_deletion_index"] == ALLOWED, "All eight retained columns")

    h = [scale(compose(list(reversed(raw["deck"][index])), [Q(-11, 2), Q(1, 2)]), 64) for index in ALLOWED]
    require(all(len(p) == 7 and p[-1] == 1 for p in h), "All eight original monic h polynomials")
    require(divide(h[0], QFACTOR)[1] != [0], "Nonzero field representative")
    require(all(scale(compose(p, [11, 2]), Q(1, 64)) == list(reversed(raw["deck"][index])) for index, p in zip(ALLOWED, h)), "Both directions of original h/Q conversion")
    field = leaf["factor_frame"]
    require(len(field) == 1, "Exactly one field norm row")
    field = field[0]
    require(field["factor_polynomial_descending"] == [1, -19, 82] and field["field_class_index"] == 4 and field["representative_deletion_index"] == 8, "Retained field identity")
    norms, columns, beta = [], [], []
    for index, polynomial in zip(ALLOWED, h):
        u, v = rational_list(field["beta_ascending"][str(index)])
        beta.append([u, v])
        require(divide(add(multiply([u, v], multiply([u, v], h[0])), scale(polynomial, -1)), QFACTOR)[1] == [0], "Raw h field-square identity")
        norm = u * u + 19 * u * v + 82 * v * v
        norms.append(norm)
        columns.append(raw["deck"][index] + [8 * norm])
    require(norms == rational_list(field["norm_by_allowed_index"]), "All field norms recomputed")
    require(field["positive_row_scale"] == 8 and field["target"] == 0, "Complete norm row normalization")
    require([8 * n for n in norms] == field["scaled_norm_by_allowed_index"], "All eight scaled norms")
    require(columns == leaf["full_column_by_allowed_index"], "All 64 full count-matrix entries")
    target = ordinary_target + [Q(0)]
    require(target == rational_list(leaf["full_target"]), "All eight full target entries")
    rows = [list(row) for row in zip(*columns)]
    multiplier = [-13, 0, 0, 1, 3, 1, 3]
    products = [dot(multiplier, column[:7]) for column in columns]
    rhs = dot(multiplier, ordinary_target)
    require(products == [0, 0, 0, 0, 0, 0, 16, 0] and rhs == 12, "Original seven-row integer extraction certificate")
    forced = Q(rhs, products[6])
    require(forced == Q(3, 4) and forced.denominator > 1, "Forced nonintegral occurrence count")

    # Independent Gauss-Jordan reduction establishes completeness of the
    # affine parametrization, beyond merely checking its two directions.
    rref, pivots = reduced([row + [value] for row, value in zip(rows, target)])
    require(pivots == [0, 1, 2, 3, 4, 6], "Rank six with free columns n211,n273")
    require(all(row == [0] * 9 for row in rref[6:]), "No augmented-rank inconsistency")
    constant = [Q(1, 4), Q(35, 4), Q(39), Q(1), Q(37, 4), Q(0), Q(3, 4), Q(0)]
    direction_f = [0, 1, -1, 0, -1, 1, 0, 0]
    direction_h = [1, 2, -1, -1, -2, 0, 0, 1]
    require([dot(row, constant) for row in rows] == target, "Affine constant satisfies all eight rows")
    require(all(dot(row, direction_f) == dot(row, direction_h) == 0 for row in rows), "Both affine directions satisfy all eight homogeneous rows")
    require(constant[5] == constant[7] == 0 and direction_f[5] == direction_h[7] == 1 and direction_f[7] == direction_h[5] == 0, "Free coordinates parameterize every rational solution")
    witness = {index: Q(value) for index, value in leaf["configuration"]["witness"]}
    require([witness.get(index, Q(0)) for index in ALLOWED] == constant, "Old rational witness is the affine origin, not a restricted domain")
    # Necessity of the region follows from coordinates n273,n49,n211,n194.
    # Its four vertices prove sufficiency of every other affine inequality.
    vertices = [(Q(0), Q(0)), (Q(37, 4), Q(0)), (Q(0), Q(1)), (Q(29, 4), Q(1))]
    require(all(all(c + f * df + hvalue * dh >= 0 for c, df, dh in zip(constant, direction_f, direction_h)) for f, hvalue in vertices), "Exact complete nonnegative affine region")
    budget()

    result = {
        "source_id": 217,
        "input_sha256": FROZEN,
        "producer_json_sha256": producer_hash,
        "audit_program_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "verified_leaf_identity": identity,
        "verified_all_prior_leaf_identity": identities,
        "verified_inherited_branch_leaf_count": branch_sizes,
        "inherited_audited_infeasible_leaf_count": dual_count,
        "previous_infeasibility_certificates_recalculated": False,
        "inherited_audited_support_rejected_branch": old["inherited_support_rejected_branch"],
        "characteristic_polynomial_descending": strings(reversed(chi)),
        "minimal_polynomial_descending": strings(reversed(minimal)),
        "characteristic_over_minimal_descending": strings(reversed(common)),
        "raw_parent_y_descending": strings(reversed(yparent)),
        "ordinary_target": strings(ordinary_target),
        "raw_characteristic_derivative_quotient_ascending": strings(target_x),
        "h_descending_by_allowed_index": [strings(reversed(p)) for p in h],
        "beta_ascending_by_type": {str(index): strings(value) for index, value in zip(ALLOWED, beta)},
        "full_column_by_allowed_index": [strings(column) for column in columns],
        "full_target": strings(target),
        "ordinary_multiplier": multiplier,
        "ordinary_multiplier_column_product": strings(products),
        "ordinary_multiplier_target": str(rhs),
        "forced_count": {"deletion_index": 226, "numerator": forced.numerator, "denominator": forced.denominator},
        "full_count_rank": len(pivots),
        "full_augmented_rref": [strings(row) for row in rref],
        "affine_constant": strings(constant),
        "affine_direction_n211": direction_f,
        "affine_direction_n273": direction_h,
        "nonnegative_region": {"n273_min": "0", "n273_max": "1", "n211_min": "0", "n211_max": "37/4-2*n273"},
        "independent_raw_F_characteristic_reconstruction": True,
        "independent_full_ordinary_certificate_reconstruction": True,
        "complete_surviving_domain_verified": True,
        "producer_implementation_read_imported_or_replayed": False,
        "new_kernel_or_pair_calculation": False,
        "linear_programs_run_count": 0,
        "count_or_sign_enumeration_run": False,
    }
    compare_producer(producer, result)
    return result


def compare_producer(producer, result):
    """Compare only frozen output data after independent reconstruction."""
    require(producer["source_id"] == 217, "Producer source binding")
    for key in ("assessment_complete", "producer_certificate_complete", "complete_inherited_source_scope_verified", "complete_sole_retained_leaf_verified", "source_exclusion_pending_independent_audit"):
        require(producer[key] is True, "Producer completion field: " + key)
    for key in ("independent_audit_complete", "new_kernel_or_pair_checks_run", "linear_programs_run", "count_vectors_or_sign_assignments_enumerated", "previous_infeasibility_certificates_rerun"):
        require(producer[key] is False, "Producer scope field: " + key)
    require(producer["producer_sha256"] == "efc6bf1b3870c5555a394a9efbffb7568a3697c7dbaa4fe4236bb0e86cd7d2cc", "Frozen producer program digest recorded by output")
    for name, digest in FROZEN.items():
        require(producer["verified_input_sha256"][name] == digest, "Producer verified raw-input digest")
    require(producer["old_joint_leaf_count"] == 179 and producer["old_infeasible_joint_leaf_count"] == 178, "Producer complete prior scope counts")
    require(producer["old_joint_leaf_identity_and_status"] == result["verified_all_prior_leaf_identity"], "Producer all prior leaf identities/statuses")
    require(producer["retained_leaf_identity"] == result["verified_leaf_identity"] and producer["allowed_deletion_index"] == ALLOWED, "Producer entire retained domain")
    require(producer["old_support_rejected_branch"] == result["inherited_audited_support_rejected_branch"], "Producer all old support rejections")
    for pkey, akey in (("characteristic_polynomial_descending", "characteristic_polynomial_descending"), ("minimal_polynomial_descending", "minimal_polynomial_descending"), ("chi_over_minimal_polynomial_descending", "characteristic_over_minimal_descending"), ("raw_characteristic_derivative_quotient_ascending", "raw_characteristic_derivative_quotient_ascending"), ("full_count_target", "full_target"), ("affine_constant_in_allowed_order", "affine_constant")):
        require(rational_list(producer[pkey]) == rational_list(result[akey]), "Producer exact vector: " + pkey)
    for index, descending in zip(ALLOWED, result["h_descending_by_allowed_index"]):
        require(rational_list(producer["raw_h_ascending_by_type"][str(index)]) == list(reversed(rational_list(descending))), "Producer raw h polynomial")
        require(rational_list(producer["beta_ascending_by_type"][str(index)]) == rational_list(result["beta_ascending_by_type"][str(index)]), "Producer beta coefficients")
    matrix = [rational_list(row) for row in producer["full_count_matrix"]]
    own_columns = [rational_list(column) for column in result["full_column_by_allowed_index"]]
    require(matrix == [list(row) for row in zip(*own_columns)], "Producer every complete matrix entry")
    require(rational_list(producer["scaled_norm_row"]) == matrix[7] and producer["norm_row_scale"] == 8, "Producer full norm row")
    require(producer["row_rank"] == producer["augmented_rank"] == 6 and producer["affine_dimension"] == 2 and producer["affine_free_type_order"] == [211, 273], "Producer full affine rank and free coordinates")
    require(producer["pivot_deletion_index"] == [8, 9, 20, 49, 194, 226], "Producer pivot type order")
    require([rational_list(row) for row in producer["rref_augmented_matrix"]] == [rational_list(row) for row in result["full_augmented_rref"]], "Independently recomputed unique RREF")
    require([rational_list(row) for row in producer["affine_coefficient_in_allowed_order"]] == [list(row) for row in zip(result["affine_direction_n211"], result["affine_direction_n273"])], "Producer both affine directions")
    augmented = [row + [Q(value)] for row, value in zip(matrix, result["full_target"])]
    left = [rational_list(row) for row in producer["rref_left_transform"]]
    require(len(left) == 8 and all(len(row) == 8 for row in left), "Producer left-transform dimensions")
    require([[dot(row, column) for column in zip(*augmented)] for row in left] == [rational_list(row) for row in result["full_augmented_rref"]], "Producer left-transform direct certificate")
    certificate = producer["ordinary_count_certificate"]
    require(rational_list(certificate["ordinary_row_multiplier"]) == result["ordinary_multiplier"], "Producer original seven-row multiplier")
    require(rational_list(certificate["full_eight_row_multiplier"]) == result["ordinary_multiplier"] + [0], "Producer zero multiplier on norm row")
    require(rational_list(certificate["column_evaluation_in_allowed_order"]) == rational_list(result["ordinary_multiplier_column_product"]) and Q(certificate["target_evaluation"]) == 12, "Producer every extraction-certificate product")
    require(certificate["forced_type"] == 226 and Q(certificate["forced_count"]) == Q(3, 4) and certificate["forced_count_numerator"] == 3 and certificate["forced_count_denominator"] == 4 and certificate["violates_integer_count_requirement"] is True, "Producer nonintegrality conclusion")
    require(producer["nonnegative_parameter_region"] == {"parameter_type": {"f": 211, "h": 273}, "inequality": ["0<=h<=1", "0<=f<=37/4-2h"]}, "Producer exact nonnegative parameter region")
    budget()


def main():
    output = BASE / (STEM + "_audit.json")
    require(not output.exists(), "Audit output already exists; no rerun authorized")
    report = {
        "source_id": 217,
        "audit_complete": False,
        "assessment_complete": False,
        "parent_excluded": False,
        "status": "incomplete",
        "budget_whole_process_cpu_seconds": 1,
        "working_cpu_deadline_seconds_including_import": 0.75,
        "imports_start_cpu_checkpoint": _start_checkpoint,
    }
    try:
        require(len(sys.argv) == 2 and len(sys.argv[1]) == 64, "Expected frozen producer JSON SHA-256 argument")
        report.update(audit(sys.argv[1]))
        budget()
        report.update(audit_complete=True, assessment_complete=True, parent_excluded=True, status="pass")
    except BaseException as error:
        report.update(audit_complete=False, assessment_complete=False, parent_excluded=False, status="incomplete", failure=type(error).__name__ + ": " + str(error))
    report["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
    temporary = output.with_suffix(".json.tmp")
    try:
        payload = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()
        temporary.write_bytes(payload)
        os.replace(temporary, output)
        digest = hashlib.sha256(payload).hexdigest()
        print(json.dumps({"status": report["status"], "audit_complete": report["audit_complete"], "audit_json_sha256": digest, "elapsed_cpu_seconds_including_import_and_output": time.process_time()}, sort_keys=True), flush=True)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    return 0 if report["audit_complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
