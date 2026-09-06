"""Independent bounded B22 certificate audit; standard library only.

No producer, helper, old auditor, square-root search, factorization, or solver
is imported or executed. The profile audit reconstructs its own polynomial
identities and checks saved integer square-root intervals by multiplication.
"""

import resource
import signal
import time

CPU_LIMIT = 3.0
WORK_LIMIT = 2.65
if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CPU, (3, 3))

import argparse
import hashlib
import json
from fractions import Fraction
from itertools import product
from math import comb, gcd
from pathlib import Path


WORK = Path(__file__).resolve().parent
SELECTED = [12, 13, 16, 19, 25, 27, 259, 334, 891, 968, 1105, 1190]
PROFILE_NAME = "spectral_quadratic_field_profile.json"
PROFILE_SHA256 = "8b9d54ec4ce517de4e17906bd9e2e545db8510792d2c68fc6da64ed094743ce4"
PROFILE_PRODUCER_SHA256 = "776cb4c6daa9b6bf7f3a59c773d1fb360b612b8ce210045bb82ea684079a6554"
HELPER_SHA256 = "1d7bc916c8f0a4e2f9ed8a6a0a017e969abe2c02ef9fd144adce9379974a462b"
FRAME_NAME = "spectral_quadratic_field_frame.json"
FRAME_SHA256 = "a4ebd099284b8c711ff8c1a39360dfb738f5ee9f4a5a41b366cd9968469f61c0"
FRAME_PRODUCER_SHA256 = "d6d6d8c717d4277b404b7ea5c76403595bc680f0c5627d16e1e11aa073181d01"
SOLVER_SOURCE_SHA256 = "b8575a3cdfb3ca2dd29057fe928b4c78cfd12265f7c648f57d42c8214dae03c4"
FIXED_INPUT = {
    "spectral_exclusion_summary_frame_extension.json": "76e9e1079373d5d6e14219e0bcc02f9767920d3ceb5fedefa0ce09f64f137c12",
    "spectral_exclusion_summary_frame_extension_audit.json": "5bee537c724d645036be2c9064010d54752a01be45b6222ba2a17217e653c60b",
    "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
    "spectral_resultant_squareclass_profile_audit.json": "6849ac7fd8edaa4ef09ebc785a50592ce1e0fbf09714ca74f8cd53961c8711d9",
    "spectral_projection_support.json": "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
    "spectral_projection_support_audit.json": "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
}
RAW = {}
PARSED = {}
PROFILE_INPUT_HASH = {}
RESULT = {
    "scope": "Independent B22 audit of only the 12 final-B21 rank-two survivors and 13 simple quadratic factors",
    "audit_complete": False,
    "profile_audit_complete": False,
    "frame_audit_complete": False,
    "complete_frozen_incoming_scope_verified": False,
    "all_selected_parents_audited": False,
    "selected_source_id": list(SELECTED),
    "completed_source_id": [],
    "pending_source_id": list(SELECTED),
    "active_source_id": None,
    "active_support_case_index": None,
    "failure": None,
    "budget_whole_process_cpu_seconds": CPU_LIMIT,
    "working_cpu_deadline_seconds_including_import": WORK_LIMIT,
    "new_square_decisions_run": False,
    "saved_square_certificate_verification_only": True,
    "integer_or_polynomial_factorization_run": False,
    "linear_programs_run": False,
    "producer_or_helper_or_old_auditor_imported": False,
    "candidate": [],
    "inherited_assumption": "Factor irreducibility, multiplicity, interlacing and preceding exclusions remain bound to the frozen B21, factor-profile and support audits",
}


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def rational(value):
    require(type(value) in (int, str), "Rational datum must be an integer or a string")
    return Fraction(value)


def pair(value):
    require(type(value) is list and len(value) == 2, "Field vector must have exactly two coefficients")
    return (rational(value[0]), rational(value[1]))


def encoded(value):
    return [str(a) for a in value]


def read_bytes(name, expected=None, profile_input=True):
    path = (WORK / name).resolve()
    require(path.is_relative_to(WORK), "Input path escaped the work directory")
    if name not in RAW:
        RAW[name] = path.read_bytes()
    digest = hashlib.sha256(RAW[name]).hexdigest()
    if expected is not None:
        require(digest == expected, "Input SHA-256 mismatch: " + name)
    if profile_input:
        PROFILE_INPUT_HASH[name] = digest
    return RAW[name], digest


def read_json(name, expected=None, profile_input=True):
    data, digest = read_bytes(name, expected, profile_input)
    if name not in PARSED:
        PARSED[name] = json.loads(data)
    return PARSED[name]


def by_source(rows):
    require(type(rows) is list, "Candidate collection must be a list")
    answer = {}
    for row in rows:
        sid = row["source_id"]
        require(type(sid) is int and sid not in answer, "Duplicate or malformed source identity")
        answer[sid] = row
    return answer


def convolve(left, right):
    result = [0] * (len(left) + len(right) - 1)
    for j, coefficient in enumerate(left):
        for k, other in enumerate(right):
            result[j + k] += coefficient * other
    return result


def polynomial_product(factors):
    result = [1]
    for factor in factors:
        result = convolve(result, factor)
    return result


def field_reduce(ascending, t, p):
    work = [Fraction(c) for c in ascending]
    work.extend([Fraction(0)] * max(0, 2 - len(work)))
    for j in range(len(work) - 1, 1, -1):
        work[j - 1] += t * work[j]
        work[j - 2] -= p * work[j]
    return (work[0], work[1])


def field_product(left, right, t, p):
    a, b = left
    c, d = right
    return (a * c - p * b * d, a * d + b * c + t * b * d)


def field_quotient(numerator, denominator, t, p):
    a, b = numerator
    c, d = denominator
    determinant = c * (c + t * d) + p * d * d
    require(determinant != 0, "Zero field denominator")
    return (((c + t * d) * a + p * d * b) / determinant,
            (c * b - d * a) / determinant)


def field_trace(value, t):
    return 2 * value[0] + t * value[1]


def field_norm(value, t, p):
    a, b = value
    return a * a + t * a * b + p * b * b


def rebuild_polynomial_data(metadata):
    factors = metadata["factor"]
    require(type(factors) is list and factors, "Missing factor metadata")
    polynomials = [[5, 1]]
    multiplicities = [41]
    seen = set()
    for factor in factors:
        descending = factor["polynomial_descending"]
        require(type(descending) is list and all(type(c) is int for c in descending), "Factor coefficient type")
        require(descending[0] == 1 and len(descending) == factor["degree"] + 1, "Monic factor degree")
        require(type(factor["multiplicity"]) is int and factor["multiplicity"] > 0, "Factor multiplicity")
        require(factor["simple"] is (factor["multiplicity"] == 1), "Simple-factor flag disagrees with multiplicity")
        key = tuple(descending)
        require(key not in seen and key != (1, 5), "Repeated metadata factor")
        seen.add(key)
        polynomials.append(descending[::-1])
        multiplicities.append(factor["multiplicity"])
    m = polynomial_product(polynomials)
    degree = len(m) - 1
    require(m[::-1] == metadata["minimal_polynomial_descending"], "Entire minimal polynomial")
    require(degree == metadata["distinct_eigenvalue_count"], "Minimal polynomial degree")
    require(sum(k * (len(f) - 1) for f, k in zip(polynomials, multiplicities)) == 59, "Characteristic multiplicity sum")
    ordinary_x_target = [0] * degree
    for j, (factor, multiplicity) in enumerate(zip(polynomials, multiplicities)):
        derivative = [k * factor[k] for k in range(1, len(factor))]
        cofactor = polynomial_product(polynomials[:j] + polynomials[j + 1:])
        for k, coefficient in enumerate(convolve(derivative, cofactor)):
            ordinary_x_target[k] += multiplicity * coefficient
    target_ascending = [Fraction(0)] * degree
    for power, coefficient in enumerate(ordinary_x_target):
        for k in range(power + 1):
            target_ascending[k] += Fraction(coefficient * comb(power, k) * 11 ** (power - k) * 2 ** k,
                                             2 ** (degree - 1))
    derivative = [j * m[j] for j in range(1, len(m))]
    return m, ordinary_x_target, target_ascending[::-1], derivative


def rebuild_deletion(descending):
    degree = len(descending) - 1
    ascending = [0] * (degree + 1)
    for j, coefficient in enumerate(descending):
        power = degree - j
        for k in range(power + 1):
            ascending[k] += coefficient * 2 ** j * comb(power, k) * (-11) ** (power - k)
    return ascending


def verify_rational_square(certificate, expected):
    require(rational(certificate["value"]) == expected, "Rational-square argument mismatch")
    n, d = expected.numerator, expected.denominator
    lower_n = certificate["numerator_floor_sqrt"]
    lower_d = certificate["denominator_floor_sqrt"]
    require(type(lower_d) is int and lower_d >= 1, "Denominator interval witness type")
    require(lower_d * lower_d <= d < (lower_d + 1) * (lower_d + 1), "Denominator square-root interval")
    if n < 0:
        require(lower_n is None, "Negative rational numerator must have no square-root witness")
        square = False
    else:
        require(type(lower_n) is int and lower_n >= 0, "Numerator interval witness type")
        require(lower_n * lower_n <= n < (lower_n + 1) * (lower_n + 1), "Numerator square-root interval")
        square = lower_n * lower_n == n and lower_d * lower_d == d
    require(certificate["is_square"] is square, "Rational-square verdict disagrees with interval witness")
    if square:
        root = rational(certificate["nonnegative_root"])
        require(root >= 0 and root * root == expected, "Rational-square positive root")
        require(root == Fraction(lower_n, lower_d), "Rational-square root and floor witnesses disagree")
        return root
    require(certificate["nonnegative_root"] is None, "Nonsquare rational unexpectedly has a root")
    return None


def verify_field_decision(certificate, expected, t, p):
    require(pair(certificate["ratio_ascending"]) == expected, "Field comparison ratio")
    discriminant = t * t - 4 * p
    require(discriminant > 0 and certificate["discriminant"] == discriminant, "Field discriminant")
    u, v = expected
    A, B = u + Fraction(t, 2) * v, v / 2
    require((rational(certificate["A"]), rational(certificate["B"])) == (A, B), "Radical-basis conversion")
    constructed = None
    if B == 0:
        require(certificate["case"] == "rational", "Rational field-certificate branch")
        tests = certificate["rational_case_test"]
        require(type(tests) is list and len(tests) == 2, "Both rational-element cases are required")
        first = verify_rational_square(tests[0], A)
        second = verify_rational_square(tests[1], A / discriminant)
        if first is not None:
            constructed = (first, Fraction(0))
        elif second is not None:
            constructed = (-t * second, 2 * second)
    else:
        require(certificate["case"] == "nonrational", "Nonrational field-certificate branch")
        norm = A * A - discriminant * B * B
        require(norm != 0, "Nonzero element in the supplied quadratic field has zero norm")
        eta = verify_rational_square(certificate["norm_square_test"], norm)
        tests = certificate["half_sum_test"]
        require(type(tests) is list, "Signed norm-root tests must be a list")
        if eta is None:
            require(not tests, "Norm obstruction must not claim signed norm-root tests")
        else:
            require(eta > 0 and len(tests) in (1, 2), "Positive norm root and signed test coverage")
            for position, signed in enumerate((eta, -eta)):
                require(position < len(tests), "Missing second signed norm-root failure")
                branch = tests[position]
                require(rational(branch["signed_norm_root"]) == signed, "Signed norm-root order")
                alpha = verify_rational_square(branch["test"], (A + signed) / 2)
                if alpha is not None:
                    require(alpha != 0, "Zero half-sum is impossible when B is nonzero")
                    gamma = B / (2 * alpha)
                    constructed = (alpha - t * gamma, 2 * gamma)
                    require(len(tests) == position + 1, "Comparison transcript must stop at its first positive sign")
                    break
            if constructed is None:
                require(len(tests) == 2, "Negative verdict needs both signed norm-root failures")
    square = constructed is not None
    require(certificate["is_square_in_field"] is square, "Field-square verdict disagrees with exhaustive certificate")
    if square:
        root = pair(certificate["root_ascending"])
        require(root == constructed, "Saved root does not match the certified deterministic construction")
        require(field_product(root, root, t, p) == expected, "Direct field-square identity")
        return root
    require(certificate["root_ascending"] is None, "Negative field verdict unexpectedly has a root")
    return None


def audit_factor_partition(saved, position, factor, allowed, deletion_polynomials, m, derivative, x_target, old_projection):
    t, p = factor["t"], factor["p"]
    require(saved["factor_position"] == position, "Factor position")
    require(saved["factor_polynomial_descending"] == factor["polynomial_descending"], "Factor polynomial identity")
    derivative_value = field_reduce(derivative, t, p)
    require(derivative_value != (0, 0), "Minimal derivative vanishes at a selected simple factor")
    require(field_reduce(m, t, p) == (0, 0), "Selected quadratic does not divide the minimal polynomial")
    require(field_reduce(x_target, t, p) == derivative_value, "Full ordinary target residue is not the simple-factor derivative")
    require(pair(saved["minimal_derivative_mod_factor_ascending"]) == derivative_value, "Stored derivative residue")
    values = {i: field_reduce(deletion_polynomials[i], t, p) for i in allowed}
    require(saved["h_mod_factor_ascending"] == {str(i): encoded(values[i]) for i in allowed}, "Deletion residue reconstruction")
    zero = [i for i in allowed if values[i] == (0, 0)]
    positive = [i for i in allowed if values[i] != (0, 0)]
    require(positive, "Inherited branch has no nonzero type for a simple factor")
    require(saved["zero_deletion_index"] == zero and saved["positive_deletion_index"] == positive, "Zero and nonzero type partition")
    N = old_projection["denominator_N"]
    require(type(N) is int and N > 0, "Inherited projector denominator")
    for i in allowed:
        weight = field_quotient(values[i], derivative_value, t, p)
        diagonal = old_projection["diagonal"][i]
        require(diagonal["deletion_index"] == i, "Inherited diagonal index")
        require(N * field_trace(weight, t) == rational(diagonal["A"]), "Rank-two A identity")
        theta_weight = field_product(weight, (Fraction(0), Fraction(1)), t, p)
        require(N * field_trace(theta_weight, t) == rational(diagonal["B"]), "Rank-two B identity")
        require(N * N * factor["discriminant"] * field_norm(weight, t, p) == rational(diagonal["C"]), "Rank-two area norm identity")
        require((i in zero) == (diagonal["A"] == 0), "Zero field value and inherited diagonal disagree")
        if i not in zero:
            require(field_trace(weight, t) > 0 and field_norm(weight, t, p) > 0, "Reference weight is not totally positive")
    expected_groups = []
    comparisons = saved["comparison"]
    cursor = 0
    for i in positive:
        destination = None
        for class_index, group in enumerate(expected_groups):
            reference = group["representative_deletion_index"]
            require(cursor < len(comparisons), "Missing greedy field comparison")
            comparison = comparisons[cursor]
            require(comparison["deletion_index"] == i, "Greedy comparison type order")
            require(comparison["representative_deletion_index"] == reference, "Greedy comparison reference order")
            require(comparison["compared_class_index"] == class_index, "Greedy comparison class order")
            quotient = field_quotient(values[i], values[reference], t, p)
            root = verify_field_decision(comparison, quotient, t, p)
            current = cursor
            cursor += 1
            if root is not None:
                require(field_product(values[reference], field_product(root, root, t, p), t, p) == values[i], "Reference-bound positive identity")
                destination = class_index
                group["beta_ascending"][str(i)] = encoded(root)
                group["positive_comparison_index"][str(i)] = current
                break
        if destination is None:
            destination = len(expected_groups)
            expected_groups.append({
                "class_index": destination,
                "representative_deletion_index": i,
                "positive_deletion_index": [],
                "beta_ascending": {str(i): ["1", "0"]},
                "positive_comparison_index": {},
            })
        expected_groups[destination]["positive_deletion_index"].append(i)
    require(cursor == len(comparisons), "Unused or duplicate greedy comparison")
    for group in expected_groups:
        reference = group["representative_deletion_index"]
        group["allowed_deletion_index"] = sorted(zero + group["positive_deletion_index"])
        group["reference_trace_weight_ascending"] = encoded(field_quotient(values[reference], derivative_value, t, p))
        for i in zero:
            group["beta_ascending"][str(i)] = ["0", "0"]
    require(saved["class"] == expected_groups, "Certified greedy field partition or root binding mismatch")
    return {"factor": factor, "values": values, "derivative": derivative_value,
            "zero": zero, "positive": positive, "groups": expected_groups}


def audit_profile(profile):
    require(profile["assessment_complete"] is True and profile["failure"] is None, "Producer profile is incomplete")
    require(profile["active_source_id"] is None and profile["pending_source_id"] == [], "Producer has pending work")
    require(profile["selected_source_id"] == SELECTED and profile["completed_source_id"] == SELECTED, "Pilot source coverage")
    require(profile["independent_audit_complete"] is False, "Producer incorrectly claims independent audit")
    for key in ("integer_or_polynomial_factorization_run", "linear_programs_run", "parent_exclusions_decided",
                "uses_parent_union_as_feasibility_domain", "combines_alternative_branches"):
        require(profile[key] is False, "Unexpected producer scope flag: " + key)
    require(profile["new_square_decisions_run"] is True, "Expected certificate-producing classification pilot")
    require(profile["budget_whole_process_cpu_seconds"] == 2.0, "Pilot whole-process CPU budget")
    require(profile["working_cpu_deadline_seconds_including_import"] == 1.75, "Pilot working deadline")
    require(0 <= profile["elapsed_cpu_seconds_including_import_before_output"] < 2.0, "Pilot elapsed CPU record")
    for name, digest in FIXED_INPUT.items():
        read_json(name, digest)
    baseline = PARSED["spectral_exclusion_summary_frame_extension.json"]
    baseline_audit = PARSED["spectral_exclusion_summary_frame_extension_audit.json"]
    factor_profile = PARSED["spectral_resultant_squareclass_profile.json"]
    factor_audit = PARSED["spectral_resultant_squareclass_profile_audit.json"]
    support = PARSED["spectral_projection_support.json"]
    support_audit = PARSED["spectral_projection_support_audit.json"]
    require(baseline["summary_complete"] is True and baseline["frozen_batch"] == "B21", "Final B21 baseline status")
    require(baseline["remaining_count"] == 54 and len(baseline["remaining_source_id"]) == 54, "Final B21 remainder count")
    require(len(set(baseline["remaining_source_id"])) == 54, "Duplicate B21 remaining source")
    require(baseline_audit["audit_complete"] is True and baseline_audit["freeze_recommended"] is True, "Final B21 audit status")
    require(baseline_audit["artifact_sha256"]["spectral_exclusion_summary_frame_extension.json"] == FIXED_INPUT["spectral_exclusion_summary_frame_extension.json"], "B21 producer/audit binding")
    require(baseline_audit["remaining_source_id"] == baseline["remaining_source_id"], "B21 audited remainder")
    require(baseline_audit["input_sha256"] == baseline["input_sha256"], "B21 audited input chain")
    require(factor_profile["factor_profile_complete"] is True and factor_audit["audit_complete"] is True, "Factor profile and audit status")
    require(factor_audit["artifact_sha256"]["spectral_resultant_squareclass_profile.json"] == FIXED_INPUT["spectral_resultant_squareclass_profile.json"], "Factor profile producer/audit binding")
    require(support["complete"] is True and support_audit["audit_complete"] is True and support_audit["failure"] is None, "Support completion and audit status")
    require(support_audit["source_sha256"] == FIXED_INPUT["spectral_projection_support.json"], "Support producer/audit binding")
    require(support_audit["verified_input_sha256"] == support["input_sha256"], "Support audited input chain")
    require(support_audit["branch_source_coverage_and_ordinary_index_binding_checked"] is True, "Inherited support coverage certification")
    for name, digest in FIXED_INPUT.items():
        if name not in ("spectral_exclusion_summary_frame_extension.json", "spectral_exclusion_summary_frame_extension_audit.json"):
            require(baseline["input_sha256"][name] == digest, "B21 fixed-input binding: " + name)
    metadata = by_source(factor_profile["candidate"])
    supported = by_source(support["candidate"])
    supported_audit = by_source(support_audit["candidate"])
    baseline_rows = by_source(baseline["candidate"])
    derived = []
    for sid in baseline["remaining_source_id"]:
        factors = metadata[sid]["factor"]
        simple_degrees = [f["degree"] for f in factors if f["multiplicity"] == 1]
        has_integer = 1 in simple_degrees
        has_quadratic = 2 in simple_degrees
        has_high = any(d >= 3 for d in simple_degrees)
        require(metadata[sid]["has_simple_integer_root"] is has_integer, "Derived simple integer flag")
        require(metadata[sid]["has_simple_quadratic_factor"] is has_quadratic, "Derived simple quadratic flag")
        require(metadata[sid]["has_simple_factor_of_degree_at_least_three"] is has_high, "Derived high-degree flag")
        if has_quadratic and not has_integer:
            require(not has_high, "Selected family unexpectedly includes a high simple factor")
            derived.append(sid)
    require(derived == SELECTED, "Independent final-B21 rank-two source selection")
    require(profile["helper_sha256"] == HELPER_SHA256, "Profile helper binding")
    read_bytes("spectral_quadratic_field.py", HELPER_SHA256)
    require(profile["producer_sha256"] == PROFILE_PRODUCER_SHA256, "Profile producer identity")
    read_bytes("spectral_quadratic_field_profile.py", PROFILE_PRODUCER_SHA256, False)
    saved_rows = profile["candidate"]
    require([r["source_id"] for r in saved_rows] == SELECTED, "Ordered candidate coverage")
    contexts = {}
    for row in saved_rows:
        sid = row["source_id"]
        RESULT["active_source_id"] = sid
        meta, sup = metadata[sid], supported[sid]
        require(row["complete"] is True and sup["complete"] is True, "Candidate completion")
        require(sup["parent_excluded"] is False and sup["ordinary_support_excluded"] is False, "Selected support parent already excluded")
        require(supported_audit[sid]["audit"] == "pass", "Selected support parent audit")
        ordinary_name, ordinary_digest = meta["ordinary_record_file"], meta["ordinary_record_sha256"]
        for owner in (row, sup, baseline_rows[sid]):
            require((owner["ordinary_record_file"], owner["ordinary_record_sha256"]) == (ordinary_name, ordinary_digest), "Ordinary record identity")
        require(baseline["input_sha256"][ordinary_name] == support["input_sha256"][ordinary_name] == ordinary_digest, "Ordinary record inherited hash chain")
        ordinary = read_json(ordinary_name, ordinary_digest)
        require(ordinary["complete"] is True, "Ordinary record completion")
        deck = ordinary["deck"]
        require(len(deck) == ordinary["deck_size"] == meta["deletion_deck_size"] == row["ordinary_deck_size"], "Complete ordinary deck size")
        m, x_target, target, derivative = rebuild_polynomial_data(meta)
        require(row["minimal_polynomial_descending"] == m[::-1], "Saved full minimal polynomial")
        require([rational(c) for c in ordinary["target"]] == target, "Rebuilt full ordinary target")
        require(row["rebuilt_full_target_descending"] == encoded(target), "Saved full ordinary target")
        degree = len(m) - 1
        require(ordinary["distinct_eigenvalue_count"] == degree, "Ordinary distinct-eigenvalue count")
        require(deck and degree >= 3, "Ordinary deck dimension")
        require(all(type(column) is list and len(column) == degree and all(type(c) is int for c in column) for column in deck), "Ordinary column length or coefficient type")
        require(all(column[:3] == deck[0][:3] for column in deck) and deck[0][0] == 1, "Universal ordinary rows")
        require(target[:3] == [59 * c for c in deck[0][:3]], "Universal ordinary target rows")
        require(row["first_three_ordinary_rows_universal_verified"] is True, "Universal-row flag")
        expected_factors = []
        for index, factor in enumerate(meta["factor"]):
            if factor["multiplicity"] == 1 and factor["degree"] == 2:
                t, p = -factor["polynomial_descending"][1], factor["polynomial_descending"][2]
                require(t * t - 4 * p > 0, "Selected quadratic is not real")
                expected_factors.append({"factor_index_in_metadata": index, **factor,
                                         "t": t, "p": p, "discriminant": t * t - 4 * p})
        require(row["quadratic_factor"] == expected_factors and expected_factors, "All selected quadratic factor identities")
        require(sup["case"][0]["family"] == "ordinary", "Support ordinary case position")
        require(sup["case"][0]["allowed_deletion_index"] == list(range(len(deck))), "Support ordinary full-deck domain")
        require(len(sup["case"]) - 1 == sup["projection_branch_count"], "Support projection case coverage")
        require(supported_audit[sid]["projection_branch_count"] == sup["projection_branch_count"], "Audited support branch count")
        rejected, branch_context = [], []
        for case_index, case in enumerate(sup["case"][1:], 1):
            RESULT["active_support_case_index"] = case_index
            require(case["family"] == "rank_two", "Unexpected projection family")
            identity = {"support_case_index": case_index, "family": case["family"],
                        "source_file": case["source_file"],
                        "projection_joint_class_index": case["joint_class_index"]}
            if case["excluded"]:
                rejected.append(identity)
                continue
            compact_index = len(branch_context)
            require(compact_index < len(row["branch"]), "Missing retained support branch")
            saved = row["branch"][compact_index]
            require(saved["inherited_branch_index"] == compact_index, "Compact inherited branch index")
            for key, value in identity.items():
                require(saved[key] == value, "Original support branch identity: " + key)
            source_name = case["source_file"]
            source_digest = support["input_sha256"][source_name]
            require(baseline["input_sha256"][source_name] == source_digest == saved["source_sha256"], "Projection source inherited hash chain")
            wrapper = read_json(source_name, source_digest)
            old = wrapper["candidate"]
            require(wrapper["format"] == 1 and wrapper["complete"] is True and wrapper["source_id"] == sid, "Projection wrapper identity")
            require(old["complete"] is True and old["excluded"] is False and old["source_id"] == sid, "Projection candidate identity")
            require(old["minimal_polynomial_descending"] == m[::-1], "Inherited projection full minimal polynomial")
            require((old["ordinary_record_file"], old["ordinary_record_sha256"]) == (ordinary_name, ordinary_digest), "Projection ordinary binding")
            original_index = case["joint_class_index"]
            require(type(original_index) is int and 0 <= original_index < len(old["joint_class"]), "Original projection joint index")
            old_joint = old["joint_class"][original_index]
            allowed = case["allowed_deletion_index"]
            require(allowed and allowed == sorted(set(allowed)) and all(type(i) is int and 0 <= i < len(deck) for i in allowed), "Inherited allowed indices")
            require(saved["allowed_deletion_index"] == allowed == old_joint["allowed_deletion_index"], "Projection/support/pilot branch domain")
            require(old_joint["configuration"]["status"] == "rationally feasible", "Inherited projection feasibility status")
            require(saved["inherited_configuration"] == old_joint["configuration"], "Inherited configuration identity")
            require(saved["old_area_class_by_quadratic_factor"] == old_joint["squarefree_class_by_quadratic_factor"], "Inherited area class identity")
            require(len(saved["factor_partition"]) == len(expected_factors), "All factors must be partitioned in every branch")
            deletion_polynomials = {i: rebuild_deletion(deck[i]) for i in allowed}
            parts = []
            for position, factor in enumerate(expected_factors):
                matches = [(index, projection) for index, projection in enumerate(old["rank_two_projection"])
                           if projection["quadratic_descending"] == factor["polynomial_descending"]]
                require(len(matches) == 1, "Quadratic factor to inherited projector mapping")
                projection_index, projection = matches[0]
                part = saved["factor_partition"][position]
                require(projection["projection_rank"] == 2, "Inherited quadratic projector rank")
                require(part["old_rank_two_projection_index"] == projection_index, "Stored inherited quadratic projector index")
                require(part["old_area_squarefree_class"] == old_joint["squarefree_class_by_quadratic_factor"][projection_index], "Stored inherited quadratic area class")
                parts.append(audit_factor_partition(saved["factor_partition"][position], position, factor,
                                                     allowed, deletion_polynomials, m, derivative, x_target, projection))
            retained_joint, omitted_joint = [], []
            for signature in product(*(range(len(part["groups"])) for part in parts)):
                subset = set(allowed)
                for part, choice in zip(parts, signature):
                    subset.intersection_update(part["groups"][choice]["allowed_deletion_index"])
                allowed_joint = sorted(subset)
                missing = [j for j, part in enumerate(parts) if not subset.intersection(part["positive"])]
                leaf = {"field_class_index_by_factor": list(signature), "allowed_deletion_index": allowed_joint}
                if missing:
                    leaf["all_zero_factor_position"] = missing
                    leaf["reason"] = "The full ordinary target reduces to nonzero m-prime modulo each selected simple factor"
                    omitted_joint.append(leaf)
                else:
                    retained_joint.append(leaf)
            require(saved["joint_class"] == retained_joint, "Complete ordered Cartesian intersections")
            require(saved["omitted_joint_class"] == omitted_joint, "Complete all-zero Cartesian omission certificate")
            branch_context.append({"saved": saved, "parts": parts})
        require(len(branch_context) == len(row["branch"]) and branch_context, "Retained branch coverage")
        require(row["support_rejected_branch"] == rejected, "Inherited rejected support branch coverage")
        require(len(branch_context) + len(rejected) == sup["projection_branch_count"], "Every original projection case is covered")
        union = sorted({i for branch in row["branch"] for i in branch["allowed_deletion_index"]})
        require(row["inherited_union_deletion_index"] == union, "Diagnostic parent union")
        contexts[sid] = {"row": row, "ordinary": ordinary, "metadata": meta, "m": m,
                         "target": target, "derivative": derivative, "branches": branch_context}
        RESULT["candidate"].append({"source_id": sid, "profile_audit": "pass",
                                    "quadratic_factor_count": len(expected_factors),
                                    "inherited_branch_count": len(branch_context),
                                    "support_rejected_branch_count": len(rejected),
                                    "joint_leaf_count_before_lp": sum(len(branch["saved"]["joint_class"]) for branch in branch_context)})
    branches = [branch for row in saved_rows for branch in row["branch"]]
    parts = [part for branch in branches for part in branch["factor_partition"]]
    comparisons = [comparison for part in parts for comparison in part["comparison"]]
    statistics = {
        "completed_parent_count": len(saved_rows),
        "completed_quadratic_factor_count": sum(len(row["quadratic_factor"]) for row in saved_rows),
        "inherited_branch_count": len(branches),
        "inherited_union_type_count": sum(len(row["inherited_union_deletion_index"]) for row in saved_rows),
        "inherited_branch_weighted_type_count": sum(len(branch["allowed_deletion_index"]) for branch in branches),
        "factor_and_branch_weighted_type_count": sum(len(part["zero_deletion_index"]) + len(part["positive_deletion_index"]) for part in parts),
        "field_class_count": sum(len(part["class"]) for part in parts),
        "joint_leaf_count_before_lp": sum(len(branch["joint_class"]) for branch in branches),
        "omitted_all_zero_joint_leaf_count": sum(len(branch["omitted_joint_class"]) for branch in branches),
        "joint_leaf_weighted_type_count_before_lp": sum(len(leaf["allowed_deletion_index"]) for branch in branches for leaf in branch["joint_class"]),
        "square_comparison_count": len(comparisons),
        "positive_square_certificate_count": sum(comparison["is_square_in_field"] for comparison in comparisons),
        "negative_square_certificate_count": sum(not comparison["is_square_in_field"] for comparison in comparisons),
        "zero_factor_type_count": sum(len(part["zero_deletion_index"]) for part in parts),
    }
    require(statistics["completed_parent_count"] == 12 and statistics["completed_quadratic_factor_count"] == 13, "Authorized 12-parent/13-factor coverage")
    for key, expected in statistics.items():
        require(profile[key] == expected, "Profile total mismatch: " + key)
    require(profile["input_sha256"] == PROFILE_INPUT_HASH, "Complete consumed-input hash coverage")
    RESULT["verified_profile_input_sha256"] = dict(PROFILE_INPUT_HASH)
    RESULT["profile_statistic"] = statistics
    RESULT["profile_audit_complete"] = True
    RESULT["active_source_id"] = None
    RESULT["active_support_case_index"] = None
    return contexts


def verify_configuration(configuration, allowed, columns, target):
    require(len(allowed) == len(columns), "Configuration column domain length")
    require(all(len(column) == len(target) for column in columns), "Full configuration row dimension")
    if configuration["status"] == "rationally feasible":
        witness = configuration["witness"]
        require(type(witness) is list and witness, "Missing rational witness")
        counts = {}
        for entry in witness:
            require(type(entry) is list and len(entry) == 2, "Rational witness entry shape")
            index, count_record = entry
            require(type(index) is int and index in allowed and index not in counts, "Witness original deletion index")
            count = rational(count_record)
            require(count > 0, "Listed witness counts must be positive")
            counts[index] = count
        require(sum(counts.values(), Fraction(0)) == 59, "Rational witness total count")
        lookup = dict(zip(allowed, columns))
        for j, expected in enumerate(target):
            value = sum((count * lookup[index][j] for index, count in counts.items()), Fraction(0))
            require(value == expected, "Rational witness full ordinary/frame equation")
        return {"feasible": True, "fractional": any(value.denominator != 1 for value in counts.values()),
                "counts": counts}
    require(configuration["status"] == "infeasible", "Unknown configuration status")
    certificate = configuration["certificate"]
    require(type(certificate) is list and len(certificate) == len(target), "Full Farkas certificate dimension")
    dual = [rational(coefficient) for coefficient in certificate]
    evaluations = [sum((coefficient * value for coefficient, value in zip(dual, column)), Fraction(0))
                   for column in columns]
    require(all(value >= 0 for value in evaluations), "Farkas certificate has a negative permitted-column value")
    margin = sum((coefficient * value for coefficient, value in zip(dual, target)), Fraction(0))
    require(margin < 0 and margin == rational(configuration["margin"]), "Farkas target margin")
    return {"feasible": False, "fractional": False, "counts": None}


def full_frame_target(group, factor):
    weight = pair(group["reference_trace_weight_ascending"])
    t, p = factor["t"], factor["p"]
    tau0 = field_trace(weight, t)
    tau1 = field_trace(field_product(weight, (Fraction(0), Fraction(1)), t, p), t)
    tau2 = t * tau1 - p * tau0
    determinant = tau0 * tau2 - tau1 * tau1
    require(tau0 > 0 and determinant > 0, "Trace-frame positive definiteness")
    require(determinant == factor["discriminant"] * field_norm(weight, t, p), "Trace-frame determinant identity")
    return (tau2 / determinant, -tau1 / determinant, tau0 / determinant)


def audit_frame(frame, contexts):
    require(frame["assessment_complete"] is True and frame["failure"] is None, "Frame producer is incomplete")
    require(frame["active_source_id"] is None and frame["active_leaf_identity"] is None, "Frame producer has active work")
    require(frame["pending_source_id"] == [] and frame["completed_source_id"] == SELECTED, "Completed frame source coverage")
    require(frame["selected_source_id"] == SELECTED, "Frame selected source coverage")
    require(frame["independent_audit_complete"] is False, "Frame producer incorrectly claims independent audit")
    for key in ("new_square_decisions_run", "integer_or_polynomial_factorization_run",
                "uses_parent_union_as_feasibility_domain", "combines_alternative_branches"):
        require(frame[key] is False, "Unexpected frame scope flag: " + key)
    require(frame["ordinary_rows_omitted_by_solver_only_after_redundancy_verification"] == [1, 2], "Solver omitted-row declaration")
    require(frame["full_certificate_verification_includes_omitted_rows"] is True, "Full certificate row declaration")
    require(frame["budget_whole_process_cpu_seconds"] == 5.0 and frame["working_cpu_deadline_seconds_including_import"] == 4.5, "Frame producer CPU budget")
    require(0 <= frame["elapsed_cpu_seconds_including_import_before_output"] < 5.0, "Frame producer elapsed CPU record")
    require(frame["producer_sha256"] == FRAME_PRODUCER_SHA256, "Frame producer identity")
    read_bytes("spectral_quadratic_field_frame.py", FRAME_PRODUCER_SHA256, False)
    expected_input = dict(PROFILE_INPUT_HASH)
    expected_input.update({PROFILE_NAME: PROFILE_SHA256,
                           "spectral_quadratic_field_profile.py": PROFILE_PRODUCER_SHA256,
                           "spectral_quadratic_field.py": HELPER_SHA256,
                           "upper_spectrum.py": SOLVER_SOURCE_SHA256})
    require(frame["input_sha256"] == expected_input, "Frame complete consumed-input manifest")
    for name, digest in expected_input.items():
        read_bytes(name, digest, False)
    RESULT["verified_frame_input_sha256"] = expected_input
    require([row["source_id"] for row in frame["candidate"]] == SELECTED, "Ordered frame candidate coverage")
    completed_leaves = 0
    allowed_column_count = 0
    norm_row_count = 0
    rational_witness_count = 0
    fractional_witness_count = 0
    farkas_count = 0
    retained_leaf_type_count = 0
    full_matrix_witness_check_count = 0
    excluded_sources, retained_sources = [], []
    retained_union_type_count = 0
    for position, parent in enumerate(frame["candidate"]):
        sid = parent["source_id"]
        RESULT["active_source_id"] = sid
        context = contexts[sid]
        profile_row = context["row"]
        ordinary_target = context["target"]
        deck = context["ordinary"]["deck"]
        require(parent["complete"] is True, "Frame parent completion")
        for key in ("ordinary_record_file", "ordinary_record_sha256", "minimal_polynomial_descending",
                    "quadratic_factor", "inherited_union_deletion_index"):
            require(parent[key] == profile_row[key], "Frame parent bound identity: " + key)
        require(parent["rebuilt_full_ordinary_target_descending"] == encoded(ordinary_target), "Frame ordinary target reconstruction")
        require(parent["first_three_ordinary_rows_universal_verified"] is True, "Frame universal ordinary-row flag")
        require(len(parent["branch"]) == len(context["branches"]) and parent["branch"], "Frame inherited branch coverage")
        parent_excluded = True
        retained_union = set()
        parent_leaf_count = 0
        verified_leaf_identity = []
        verified_inherited_branch = []
        for branch, branch_context in zip(parent["branch"], context["branches"]):
            inherited = branch_context["saved"]
            parts = branch_context["parts"]
            RESULT["active_support_case_index"] = inherited["support_case_index"]
            identity = {key: inherited[key] for key in ("inherited_branch_index", "support_case_index", "family",
                                                        "source_file", "source_sha256", "projection_joint_class_index")}
            require(branch["inherited_projection_identity"] == identity, "Frame full inherited projection identity")
            require(branch["before_field_allowed_deletion_index"] == inherited["allowed_deletion_index"], "Frame inherited allowed domain")
            require(branch["omitted_all_zero_joint_class"] == inherited["omitted_joint_class"], "Frame inherited all-zero omission coverage")
            require(len(branch["leaf"]) == len(inherited["joint_class"]), "Frame Cartesian leaf coverage")
            require(branch["leaf"] or branch["omitted_all_zero_joint_class"], "Empty unaccounted inherited branch")
            branch_excluded = True
            for leaf_index, (leaf, frozen_leaf) in enumerate(zip(branch["leaf"], inherited["joint_class"])):
                require(leaf["joint_leaf_index"] == leaf_index, "Frame joint-leaf order")
                signature = frozen_leaf["field_class_index_by_factor"]
                allowed = frozen_leaf["allowed_deletion_index"]
                require(leaf["field_class_index_by_factor"] == signature, "Frame joint field-class identity")
                require(leaf["allowed_deletion_index"] == allowed and allowed, "Frame exact joint allowed domain")
                require(len(leaf["factor_frame"]) == len(parts) == len(signature), "Frame factor coverage")
                reconstructed_frames = []
                for factor_position, (part, class_index) in enumerate(zip(parts, signature)):
                    factor = part["factor"]
                    group = part["groups"][class_index]
                    reference = group["representative_deletion_index"]
                    require(reference in group["positive_deletion_index"], "Frame reference is not in its factor class")
                    require(set(allowed) <= set(group["allowed_deletion_index"]), "Joint domain is outside the certified factor class")
                    require(set(allowed).intersection(part["positive"]), "Joint leaf is all zero for a selected factor")
                    t, p = factor["t"], factor["p"]
                    roots, norms = {}, []
                    for index in allowed:
                        root = pair(group["beta_ascending"][str(index)])
                        require(field_product(part["values"][reference], field_product(root, root, t, p), t, p) == part["values"][index], "Joint leaf reference-bound root identity")
                        roots[str(index)] = encoded(root)
                        norms.append(field_norm(root, t, p))
                    scale = 1
                    for value in norms:
                        scale = scale // gcd(scale, value.denominator) * value.denominator
                    require(scale > 0, "Positive norm-row scale")
                    scaled = []
                    for value in norms:
                        integer = value * scale
                        require(integer.denominator == 1, "Norm row denominator clearing")
                        scaled.append(integer.numerator)
                    expected_frame = {"factor_position": factor_position,
                                      "factor_index_in_metadata": factor["factor_index_in_metadata"],
                                      "factor_polynomial_descending": factor["polynomial_descending"],
                                      "field_class_index": class_index,
                                      "representative_deletion_index": reference,
                                      "beta_ascending": roots,
                                      "norm_by_allowed_index": encoded(norms),
                                      "positive_row_scale": scale,
                                      "scaled_norm_by_allowed_index": scaled,
                                      "target": 0}
                    require(leaf["factor_frame"][factor_position] == expected_frame, "Rebuilt signed norm frame row")
                    full_frame_target(group, factor)
                    reconstructed_frames.append(expected_frame)
                columns = [list(deck[index]) + [factor_frame["scaled_norm_by_allowed_index"][j]
                                                for factor_frame in reconstructed_frames]
                           for j, index in enumerate(allowed)]
                target = ordinary_target + [Fraction(0)] * len(reconstructed_frames)
                require(leaf["full_column_by_allowed_index"] == columns, "Full ordinary plus norm columns")
                require(all(all(type(value) is int for value in column) for column in leaf["full_column_by_allowed_index"]), "Full column integer coefficient type")
                require(leaf["full_target"] == encoded(target), "Full ordinary plus norm target")
                checked = verify_configuration(leaf["configuration"], allowed, columns, target)
                verified_leaf_identity.append({"inherited_projection_identity": dict(identity),
                                               "joint_leaf_index": leaf_index,
                                               "field_class_index_by_factor": list(signature),
                                               "allowed_deletion_index": list(allowed),
                                               "configuration_status": leaf["configuration"]["status"]})
                if checked["feasible"]:
                    rational_witness_count += 1
                    fractional_witness_count += int(checked["fractional"])
                    retained_leaf_type_count += len(allowed)
                    retained_union.update(allowed)
                    branch_excluded = False
                    counts = checked["counts"]
                    for part, class_index in zip(parts, signature):
                        group = part["groups"][class_index]
                        matrix = [Fraction(0), Fraction(0), Fraction(0)]
                        for index, count in counts.items():
                            a, b = pair(group["beta_ascending"][str(index)])
                            matrix[0] += count * a * a
                            matrix[1] += count * a * b
                            matrix[2] += count * b * b
                        require(tuple(matrix) == full_frame_target(group, part["factor"]), "Rational witness full two-by-two trace-frame identity")
                        full_matrix_witness_check_count += 1
                else:
                    farkas_count += 1
                completed_leaves += 1
                parent_leaf_count += 1
                allowed_column_count += len(allowed)
                norm_row_count += len(reconstructed_frames)
            require(branch["excluded"] is branch_excluded, "Branch exclusion does not cover exactly all its alternatives")
            verified_inherited_branch.append({"inherited_projection_identity": dict(identity),
                                              "before_field_allowed_deletion_index": list(inherited["allowed_deletion_index"]),
                                              "omitted_all_zero_joint_class": inherited["omitted_joint_class"],
                                              "verified_joint_leaf_count": len(branch["leaf"]),
                                              "excluded": branch_excluded})
            parent_excluded = parent_excluded and branch_excluded
        require(parent["excluded"] is parent_excluded, "Parent exclusion does not cover every inherited branch")
        require(parent["retained_union_deletion_index"] == sorted(retained_union), "Frame diagnostic retained union")
        retained_union_type_count += len(retained_union)
        (excluded_sources if parent_excluded else retained_sources).append(sid)
        RESULT["candidate"][position].update({"frame_audit": "pass", "excluded": parent_excluded,
                                             "verified_joint_leaf_count": parent_leaf_count,
                                             "retained_union_deletion_index": sorted(retained_union),
                                             "verified_leaf_identity": verified_leaf_identity,
                                             "verified_inherited_branch": verified_inherited_branch,
                                             "inherited_support_rejected_branch": profile_row["support_rejected_branch"]})
        RESULT["completed_source_id"].append(sid)
        RESULT["pending_source_id"] = [source for source in SELECTED if source not in RESULT["completed_source_id"]]
    statistics = {"completed_parent_count": len(frame["candidate"]),
                  "completed_joint_leaf_count": completed_leaves,
                  "completed_allowed_column_count": allowed_column_count,
                  "completed_norm_frame_row_count": norm_row_count,
                  "rational_witness_count": rational_witness_count,
                  "farkas_certificate_count": farkas_count,
                  "retained_union_type_count": retained_union_type_count,
                  "retained_leaf_weighted_type_count": retained_leaf_type_count}
    require((statistics["completed_parent_count"], completed_leaves, allowed_column_count, norm_row_count) == (12, 25, 122, 29), "Complete authorized frame coverage")
    for key, expected in statistics.items():
        require(frame[key] == expected, "Frame total mismatch: " + key)
    require(frame["excluded_source_id"] == excluded_sources, "Derived excluded source list")
    require(frame["retained_source_id"] == retained_sources, "Derived retained source list")
    source27 = next(parent for parent in frame["candidate"] if parent["source_id"] == 27)
    require(len(source27["branch"]) == 1 and len(source27["branch"][0]["leaf"]) == 1, "Source-27 hand certificate branch coverage")
    leaf27 = source27["branch"][0]["leaf"][0]
    require(leaf27["allowed_deletion_index"] == [2, 8, 33, 89], "Source-27 hand certificate original indices")
    hand_dual = [82, 0, 0, 6, -6, 5]
    require(len(leaf27["full_target"]) == len(hand_dual), "Source-27 hand certificate row dimension")
    hand_values = [sum(a * b for a, b in zip(hand_dual, column)) for column in leaf27["full_column_by_allowed_index"]]
    hand_margin = sum(a * rational(b) for a, b in zip(hand_dual, leaf27["full_target"]))
    require(hand_values == [21, 0, 0, 259] and hand_margin == -742, "Source-27 hand Farkas identity")
    RESULT["source_27_hand_farkas_check"] = {"verified": True, "allowed_deletion_index": [2, 8, 33, 89],
                                           "full_certificate": hand_dual, "column_evaluation": hand_values,
                                           "margin": str(hand_margin), "contradiction": "21*n_2 + 259*n_89 = -742"}
    RESULT.update(statistics)
    RESULT["fractional_rational_witness_count"] = fractional_witness_count
    RESULT["rational_witness_full_two_by_two_frame_identity_count"] = full_matrix_witness_check_count
    RESULT["excluded_source_id"] = excluded_sources
    RESULT["retained_source_id"] = retained_sources
    RESULT["frame_audit_complete"] = True
    RESULT["full_ordinary_rows_and_signed_norm_rows_checked"] = True
    RESULT["full_two_by_two_frame_reconstruction_checked"] = True
    RESULT["active_source_id"] = None
    RESULT["active_support_case_index"] = None
    require(RESULT["completed_source_id"] == SELECTED and not RESULT["pending_source_id"], "Final independent audit source coverage")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", default=PROFILE_NAME)
    parser.add_argument("--frame", default=FRAME_NAME)
    parser.add_argument("--profile-only", action="store_true")
    parser.add_argument("--output", default="spectral_quadratic_field_audit.json")
    args = parser.parse_args()
    RESULT["mode"] = "profile_only" if args.profile_only else "profile_and_frame"
    output = (WORK / args.output).resolve()
    require(output.parent == WORK and output.name.startswith("spectral_quadratic_field"), "Audit output is outside the authorized new-file prefix")
    require(not output.exists(), "Audit output exists; one new bounded audit only")
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, WORK_LIMIT - time.process_time()))
    status = 1
    try:
        profile = read_json(args.profile, PROFILE_SHA256, False)
        RESULT["profile_file"] = args.profile
        RESULT["profile_sha256"] = PROFILE_SHA256
        contexts = audit_profile(profile)
        if not args.profile_only:
            frame = read_json(args.frame, FRAME_SHA256, False)
            RESULT["frame_file"] = args.frame
            RESULT["source_sha256"] = FRAME_SHA256
            RESULT["artifact_sha256"] = {PROFILE_NAME: PROFILE_SHA256, FRAME_NAME: FRAME_SHA256}
            audit_frame(frame, contexts)
        else:
            RESULT["completed_source_id"] = list(SELECTED)
            RESULT["pending_source_id"] = []
        RESULT["complete_frozen_incoming_scope_verified"] = True
        RESULT["all_selected_parents_audited"] = True
        RESULT["audit_complete"] = True
        RESULT["audit"] = "pass"
        status = 0
    except BudgetExpired:
        RESULT["failure"] = "Whole-process working CPU budget expired; audit incomplete"
        RESULT["audit"] = "incomplete"
    except Exception as exc:
        RESULT["failure"] = type(exc).__name__ + ": " + str(exc)
        RESULT["audit"] = "fail"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        RESULT["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        RESULT["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
        output.write_text(json.dumps(RESULT, indent=2) + "\n")
        print(json.dumps({key: value for key, value in RESULT.items()
                          if key not in ("candidate", "verified_profile_input_sha256", "verified_frame_input_sha256")}, indent=2))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
