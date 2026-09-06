"""Independent exact auditor for the B21 spectral projection frame extension.

This standard-library program consumes the frozen B20 field extension and
its independent audit. It imports no mathematical producer or earlier audit,
performs no linear programming or new square decision, and verifies every
saved frame certificate separately in its original projection leaf.

Fresh producer and output hashes must be supplied on the command line.
Only a completed producer prefix can be certified; every unverified parent
remains pending. Existing audit output is never overwritten.
"""

import os
import signal
import time

CPU_LIMIT = 5.0
WORKING_CPU_LIMIT = 4.5


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


def hard_expire(signum, frame):
    os._exit(124)


OLD_HANDLER = signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(0.001, WORKING_CPU_LIMIT - time.process_time()))

import argparse
from fractions import Fraction
import hashlib
import json
from math import gcd, lcm
from pathlib import Path


FROZEN = {
    "spectral_number_field_squareclass_extension.json": "90bbe2ae55b8857d9165b9a106ff7591ccaf7ce2522876e1bc2e472ab1a0aca8",
    "spectral_number_field_squareclass_extension_audit.json": "ebc340e01316762da2a065ada7d831d737c31ec34927139f2d1066c2e2443ae5",
    "spectral_number_field_squareclass_extension_audit.py": "1188823b4340fa0a1388f5454ad2dfcc13100e7b8a5f60f90a0dcfe29ee3d46d",
}
PRODUCER_NAME = "spectral_number_field_projection_frame_extension.py"
OUTPUT_NAME = "spectral_number_field_projection_frame_extension.json"
FROZEN_SELECTED_SOURCE_ID = [
    65, 66, 89, 93, 120, 146, 164, 180, 184, 200, 206, 209, 211, 235,
    243, 280, 295, 300, 356, 380, 384, 396, 397, 408, 469, 471, 477,
    492, 500, 558, 625, 630, 657, 680, 947, 1046, 1236,
]


def trim(poly):
    result = list(poly)
    while result and result[-1] == 0:
        result.pop()
    return result


def plus(a, b):
    result = [Fraction(0)] * max(len(a), len(b))
    for i, value in enumerate(a):
        result[i] += value
    for i, value in enumerate(b):
        result[i] += value
    return trim(result)


def times(a, b):
    if not a or not b:
        return []
    result = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, left in enumerate(a):
        for j, right in enumerate(b):
            result[i + j] += left * right
    return trim(result)


def scale(poly, value):
    return trim([value * coefficient for coefficient in poly])


def quotient_remainder(a, b):
    assert b and b[-1]
    rest = trim(list(map(Fraction, a)))
    quotient = [Fraction(0)] * max(0, len(rest) - len(b) + 1)
    while rest and len(rest) >= len(b):
        offset = len(rest) - len(b)
        value = rest[-1] / b[-1]
        quotient[offset] += value
        for j, coefficient in enumerate(b):
            rest[offset + j] -= value * coefficient
        rest = trim(rest)
    return trim(quotient), rest


def remainder(a, modulus):
    return quotient_remainder(a, modulus)[1]


def exact_quotient(a, b):
    quotient, rest = quotient_remainder(a, b)
    assert not rest
    return quotient


def inverse(a, modulus):
    previous, current = list(map(Fraction, modulus)), remainder(a, modulus)
    previous_u, current_u = [], [Fraction(1)]
    while current:
        quotient, rest = quotient_remainder(previous, current)
        previous, current = current, rest
        previous_u, current_u = current_u, plus(previous_u, scale(times(quotient, current_u), -1))
    assert len(previous) == 1 and previous[0]
    answer = remainder(scale(previous_u, Fraction(1) / previous[0]), modulus)
    assert remainder(times(a, answer), modulus) == [1]
    return answer


def derivative(poly):
    return trim([i * poly[i] for i in range(1, len(poly))])


def original_horner(descending):
    """Reconstruct 2^degree Q((x-11)/2) by integer Horner steps."""
    assert descending and descending[0] == 1
    assert all(type(value) is int for value in descending)
    poly = [descending[0]]
    for j, coefficient in enumerate(descending[1:], 1):
        step = [0] * (len(poly) + 1)
        for k, value in enumerate(poly):
            step[k] -= 11 * value
            step[k + 1] += value
        step[0] += (2 ** j) * coefficient
        poly = step
    assert all(type(value) is int for value in poly) and poly[-1] == 1
    return poly


def affine(poly, shift, multiplier):
    result = []
    for coefficient in reversed(poly):
        result = plus(times(result, [shift, multiplier]), [coefficient])
    return result


def rational_vector(vector, degree):
    assert len(vector) == degree
    assert all(type(numerator) is int and type(denominator) is int and denominator > 0
               and gcd(numerator, denominator) == 1 for numerator, denominator in vector)
    return [Fraction(numerator, denominator) for numerator, denominator in vector]


def newton_sums(q, maximum):
    degree = len(q) - 1
    assert degree >= 1 and q[-1] == 1
    sums = [degree]
    for k in range(1, maximum + 1):
        if k <= degree:
            value = -k * q[degree - k]
            value -= sum(q[degree - j] * sums[k - j] for j in range(1, k))
        else:
            value = -sum(q[j] * sums[k - degree + j] for j in range(degree))
        sums.append(value)
    return sums


def checked_ldl(matrix):
    degree = len(matrix)
    assert all(len(row) == degree for row in matrix)
    assert all(matrix[a][b] == matrix[b][a] for a in range(degree) for b in range(degree))
    lower = [[Fraction(int(a == b)) for b in range(degree)] for a in range(degree)]
    diagonal = []
    for j in range(degree):
        pivot = matrix[j][j] - sum(lower[j][k] ** 2 * diagonal[k] for k in range(j))
        assert pivot > 0
        diagonal.append(pivot)
        for i in range(j + 1, degree):
            lower[i][j] = (matrix[i][j] - sum(lower[i][k] * lower[j][k] * diagonal[k]
                                             for k in range(j))) / pivot
    assert all(sum(lower[a][k] * diagonal[k] * lower[b][k] for k in range(degree)) == matrix[a][b]
               for a in range(degree) for b in range(degree))
    return diagonal


def verify_configuration(configuration, allowed, columns, target):
    assert allowed and len(allowed) == len(columns) and allowed == sorted(set(allowed))
    assert all(len(column) == len(target) for column in columns)
    if configuration["status"] == "infeasible":
        certificate = configuration["certificate"]
        assert len(certificate) == len(target) and all(type(value) is int for value in certificate)
        evaluations = [sum(a * b for a, b in zip(certificate, column)) for column in columns]
        margin = sum(a * b for a, b in zip(certificate, target))
        assert all(value >= 0 for value in evaluations)
        assert margin < 0 and margin == Fraction(configuration["margin"])
        return {"status": "infeasible", "verified_allowed_column_count": len(columns),
                "all_column_evaluation_in_allowed_order": [str(value) for value in evaluations],
                "minimum_column_evaluation": str(min(evaluations)), "target_evaluation": str(margin)}
    assert configuration["status"] == "rationally feasible"
    witness = configuration["witness"]
    indices = [row[0] for row in witness]
    values = [Fraction(row[1]) for row in witness]
    assert len(indices) == len(set(indices)) and all(type(index) is int and index in allowed for index in indices)
    assert all(value > 0 for value in values) and sum(values) == 59
    mapping = dict(zip(allowed, columns))
    actual = [sum(value * mapping[index][j] for index, value in zip(indices, values))
              for j in range(len(target))]
    assert actual == target
    return {"status": "rationally feasible", "verified_target_coefficient_count": len(target),
            "positive_support_size": len(indices), "fractional_witness": any(value.denominator != 1 for value in values),
            "witness": [[index, str(value)] for index, value in zip(indices, values)],
            "full_recomputed_target": [str(value) for value in actual]}


def source_rows(document):
    rows = document["candidate"]
    if isinstance(rows, list):
        result = {row["source_id"]: row for row in rows}
        assert len(result) == len(rows)
        return result
    assert document["complete"] and document["source_id"] == rows["source_id"]
    return {rows["source_id"]: rows}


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
        return raw[name]

    def document(name):
        if name not in parsed:
            parsed[name] = json.loads(raw[name])
        return parsed[name]

    expected = {**FROZEN, PRODUCER_NAME: arguments.expected_producer_sha256,
                OUTPUT_NAME: arguments.expected_output_sha256}
    for name, digest in expected.items():
        verify(name, digest)
    current = document(OUTPUT_NAME)
    field = document("spectral_number_field_squareclass_extension.json")
    prior = document("spectral_number_field_squareclass_extension_audit.json")
    assert field["assessment_complete"] and prior["audit_complete"]
    assert field["active_source_id"] is None and field["pending_source_id"] == []
    assert prior["active_source_id"] is None
    assert prior["auditor_sha256"] == FROZEN["spectral_number_field_squareclass_extension_audit.py"]
    assert current["producer_sha256"] == arguments.expected_producer_sha256
    for manifest in (current["input_sha256"], field["input_sha256"], prior["verified_input_sha256"]):
        for name, digest in manifest.items():
            verify(name, digest)
    for manifest in (FROZEN, field["input_sha256"], prior["verified_input_sha256"]):
        for name, digest in manifest.items():
            assert current["input_sha256"][name] == digest, name
    assert current["phase_one_solver_sha256"] == digest_cache["upper_spectrum.py"]
    assert field["producer_sha256"] == digest_cache["spectral_number_field_squareclass_extension.py"]
    assert current["new_number_field_square_decisions_run"] is False
    for key in ("uses_parent_union_as_lp_domain", "integer_count_search_run",
                "support_moment_intervals_added_to_lp", "numerical_square_root_used",
                "number_field_factorization_run", "combines_alternative_leaves"):
        if key in current:
            assert current[key] is False

    metadata = source_rows(document("spectral_resultant_squareclass_profile.json"))
    prior_rows = source_rows(prior)
    support = document("spectral_projection_support.json")
    support_rows = source_rows(support)
    assert support["complete"]
    selected = field["retained_source_id"]
    assert selected == sorted(set(selected)) == FROZEN_SELECTED_SOURCE_ID and len(selected) == 37
    assert selected == prior["retained_source_id"] == current["selected_source_id"]
    parents = [row for row in field["candidate"] if row["source_id"] in selected]
    parent_order = [row["source_id"] for row in parents]
    assert len(parent_order) == len(set(parent_order)) == 37 and sorted(parent_order) == selected
    completed = current["completed_source_id"]
    assert completed == parent_order[:len(completed)]
    assert [row["source_id"] for row in current["candidate"]] == completed
    pending = sorted(set(selected) - set(completed))
    assert current["pending_source_id"] == pending
    assert current["assessment_complete"] is (not pending)
    assert current["active_source_id"] is None or current["active_source_id"] in pending
    result.update({"selected_source_id": selected, "selected_input_order_source_id": parent_order,
                   "producer_completed_source_id": completed, "producer_pending_source_id": pending,
                   "audited_assessment_complete": current["assessment_complete"]})

    # Verify the complete frozen incoming scope even when the producer stopped early.
    incoming_branch = incoming_union = incoming_weighted = 0
    for parent in parents:
        sid = parent["source_id"]
        inherited = prior_rows[sid]
        assert parent["complete"] and inherited["audit_complete"]
        assert parent["excluded"] is inherited["excluded"] is False
        assert parent["retained_union_deletion_index"] == inherited["retained_union_deletion_index"]
        assert inherited["support_to_compact_inherited_index_map_verified"] is True
        assert len(parent["branch"]) == len(inherited["branch"])
        union = set()
        for branch, audited_branch in zip(parent["branch"], inherited["branch"]):
            assert branch["norm_joint_class_index"] == audited_branch["norm_joint_class_index"]
            assert branch["inherited_projection_identity"] == audited_branch["inherited_projection_identity"]
            assert audited_branch["full_projection_source_and_support_case_binding_verified"] is True
            assert audited_branch["complete_class_coverage_verified"] is True
            assert branch["conservative_whole_leaf_fallback"] is audited_branch["conservative_whole_leaf_fallback"] is False
            assert branch["number_field_partition_certified"] is True and branch["zero_deletion_index"] == []
            assert len(branch["subbranch"]) == len(audited_branch["subbranch"])
            for sub, audited_sub in zip(branch["subbranch"], audited_branch["subbranch"]):
                assert sub["number_field_class_index"] == audited_sub["number_field_class_index"]
                assert sub["allowed_deletion_index"] == audited_sub["allowed_deletion_index"]
                assert sub["configuration"]["status"] == audited_sub["status"]
                assert audited_sub["status"] in ("rationally feasible", "infeasible")
                if audited_sub["status"] == "rationally feasible":
                    allowed = sub["allowed_deletion_index"]
                    assert allowed and allowed == sorted(set(allowed))
                    incoming_branch += 1
                    incoming_weighted += len(allowed)
                    union.update(allowed)
        assert sorted(union) == parent["retained_union_deletion_index"]
        incoming_union += len(union)
    assert (incoming_branch, incoming_union, incoming_weighted) == (44, 631, 710)
    assert prior["rational_witness_count"] == incoming_branch
    assert prior["retained_union_type_count"] == incoming_union
    assert prior["retained_leaf_weighted_type_count"] == incoming_weighted
    result.update({"frozen_feasible_field_leaf_count": incoming_branch,
                   "frozen_input_union_type_count": incoming_union,
                   "frozen_input_leaf_weighted_type_count": incoming_weighted,
                   "complete_frozen_incoming_scope_verified": True})

    projection_cache = {}
    for parent, output in zip(parents, current["candidate"]):
        sid = parent["source_id"]
        result["active_source_id"] = sid
        inherited = prior_rows[sid]
        assert output["complete"] and output["source_id"] == sid
        for name_key, digest_key in (("ordinary_record_file", "ordinary_record_sha256"),
                                     ("old_norm_record_file", "old_norm_record_sha256")):
            name, digest = parent[name_key], parent[digest_key]
            assert output[name_key] == name and output[digest_key] == digest
            assert current["input_sha256"][name] == prior["verified_input_sha256"][name] == digest
            verify(name, digest)
        ordinary = document(parent["ordinary_record_file"])
        wrapper = document(parent["old_norm_record_file"])
        for name, digest in wrapper["input_sha256"].items():
            verify(name, digest)
        old = wrapper["candidate"]
        meta = metadata[sid]
        assert ordinary["complete"] and wrapper["complete"] and old["complete"] and not old["excluded"]
        assert wrapper["source_id"] == old["source_id"] == sid
        ordinary_identity = (parent["ordinary_record_file"], parent["ordinary_record_sha256"])
        assert (old["ordinary_record_file"], old["ordinary_record_sha256"]) == ordinary_identity
        assert (meta["ordinary_record_file"], meta["ordinary_record_sha256"]) == ordinary_identity
        m = list(reversed(old["minimal_polynomial_descending"]))
        e = len(m) - 1
        assert m[-1] == 1 and all(type(value) is int for value in m)
        assert old["minimal_polynomial_descending"] == output["minimal_polynomial_descending"] == parent["minimal_polynomial_descending"] == meta["minimal_polynomial_descending"]
        assert e == old["distinct_eigenvalue_count"] == ordinary["distinct_eigenvalue_count"] == meta["distinct_eigenvalue_count"]
        assert len(old["factor_profile"]) == 1
        factor = old["factor_profile"][0]["factor"]
        assert factor["simple"] is True and factor["multiplicity"] == 1
        assert [part for part in meta["factor"] if part["simple"] and part["degree"] >= 3] == [factor]
        assert factor["polynomial_descending"] == parent["factor_polynomial_descending"] == output["factor_polynomial_descending"]
        q = list(reversed(factor["polynomial_descending"]))
        d = len(q) - 1
        assert q[-1] == 1 and all(type(value) is int for value in q)
        assert d == factor["degree"] == parent["factor_degree"] == output["factor_degree"] == inherited["factor_degree"]
        assert d in (3, 4, 5) and not remainder(m, q)
        m_prime = derivative(m)
        m_prime_inverse = inverse(m_prime, q)
        product = [5, 1]
        weighted_degree = 41
        for component in meta["factor"]:
            poly = component["polynomial_descending"][::-1]
            assert poly[-1] == 1 and all(type(value) is int for value in poly)
            assert len(poly) - 1 == component["degree"]
            assert type(component["multiplicity"]) is int and component["multiplicity"] > 0
            product = times(product, poly)
            weighted_degree += component["degree"] * component["multiplicity"]
        assert product == m and weighted_degree == 59
        target_original = scale(exact_quotient(m, [5, 1]), 41)
        for component in meta["factor"]:
            poly = component["polynomial_descending"][::-1]
            target_original = plus(target_original, scale(times(derivative(poly), exact_quotient(m, poly)), component["multiplicity"]))
        target = list(reversed(scale(affine(target_original, 11, 2), Fraction(1, 2 ** (e - 1)))))
        assert len(target) == e and target[0] == 59
        assert target == list(map(Fraction, ordinary["target"])) == list(map(Fraction, inherited["rebuilt_full_target_descending"]))
        assert remainder(target_original, q) == remainder(m_prime, q) != []
        deck = ordinary["deck"]
        assert len(deck) == ordinary["deck_size"] == old["deletion_deck_size"]
        assert all(len(column) == e and all(type(value) is int for value in column) for column in deck)
        expected_branch = [(branch, sub) for branch in parent["branch"] for sub in branch["subbranch"]
                           if sub["configuration"]["status"] == "rationally feasible"]
        assert expected_branch and len(expected_branch) == len(output["branch"])
        allowed_union = sorted({index for branch, sub in expected_branch for index in sub["allowed_deletion_index"]})
        assert allowed_union == parent["retained_union_deletion_index"] == output["before_frame_union_deletion_index"]
        assert all(type(index) is int and 0 <= index < len(deck) for index in allowed_union)
        h_residue = {index: remainder(original_horner(deck[index]), q) for index in allowed_union}
        assert all(h_residue.values())
        sums = newton_sums(q, 3 * d - 3)
        checked_parent = {"source_id": sid, "audit_complete": True,
                          "minimal_polynomial_descending": list(reversed(m)),
                          "factor_polynomial_descending": list(reversed(q)), "factor_degree": d,
                          "minimal_derivative_inverse_mod_factor_ascending": list(map(str, m_prime_inverse)),
                          "newton_power_sum": sums, "ordinary_target_rebuilt": list(map(str, target)),
                          "complete_feasible_class_coverage_verified": True,
                          "before_frame_union_deletion_index": allowed_union, "branch": []}
        retained = set()
        support_parent = support_rows[sid]
        assert support_parent["complete"] and not support_parent["parent_excluded"]
        assert (support_parent["ordinary_record_file"], support_parent["ordinary_record_sha256"]) == ordinary_identity
        for (branch, sub), framed in zip(expected_branch, output["branch"]):
            norm_index, class_index = branch["norm_joint_class_index"], sub["number_field_class_index"]
            allowed = sub["allowed_deletion_index"]
            identity = branch["inherited_projection_identity"]
            assert framed["norm_joint_class_index"] == norm_index and framed["number_field_class_index"] == class_index
            assert framed["inherited_projection_identity"] == identity
            assert framed["allowed_deletion_index"] == allowed
            assert type(norm_index) is int and 0 <= norm_index < len(old["joint_class"])
            norm_leaf = old["joint_class"][norm_index]
            compact_index = norm_leaf["inherited_branch_index"]
            assert type(compact_index) is int and 0 <= compact_index < len(old["inherited_branch"])
            projection = old["inherited_branch"][compact_index]
            assert identity == {"inherited_branch_index": compact_index,
                                "support_case_index": projection["support_case_index"],
                                "family": projection["family"], "source_file": projection["source_file"],
                                "source_sha256": projection["source_sha256"],
                                "projection_joint_class_index": projection["joint_class_index"]}
            assert norm_leaf["configuration"]["status"] == "rationally feasible"
            assert branch["old_allowed_deletion_index"] == norm_leaf["allowed_deletion_index"]
            assert set(allowed) <= set(norm_leaf["allowed_deletion_index"]) <= set(projection["allowed_deletion_index"])
            source_name, source_digest = identity["source_file"], identity["source_sha256"]
            assert prior["verified_input_sha256"][source_name] == source_digest
            assert support["input_sha256"][source_name] == source_digest
            verify(source_name, source_digest)
            if source_name not in projection_cache:
                projection_cache[source_name] = source_rows(document(source_name))
            source = projection_cache[source_name][sid]
            assert source["source_id"] == sid and not source["excluded"]
            assert identity["family"] in ("rank_one", "rank_two")
            record_identity = ((source["record_file"], source["record_sha256"])
                               if identity["family"] == "rank_one" else
                               (source["ordinary_record_file"], source["ordinary_record_sha256"]))
            assert record_identity == ordinary_identity
            projection_index = identity["projection_joint_class_index"]
            assert type(projection_index) is int and 0 <= projection_index < len(source["joint_class"])
            original_group = source["joint_class"][projection_index]
            case_index = identity["support_case_index"]
            assert type(case_index) is int and 1 <= case_index < len(support_parent["case"])
            support_case = support_parent["case"][case_index]
            assert support_case["family"] == identity["family"] and support_case["source_file"] == source_name
            assert support_case["joint_class_index"] == projection_index and support_case["excluded"] is False
            assert original_group["configuration"]["status"] == "rationally feasible"
            assert original_group["allowed_deletion_index"] == projection["allowed_deletion_index"] == support_case["allowed_deletion_index"]
            assert projection["ordinary_allowed_columns_checked_equal"] is True
            assert (projection["ordinary_record_file"], projection["ordinary_record_sha256"]) == ordinary_identity
            assert type(class_index) is int and 0 <= class_index < len(branch["permitted_class_block"])
            group = branch["permitted_class_block"][class_index]
            representative = group["representative_deletion_index"]
            assert group["positive_deletion_index"] == allowed and representative in allowed
            assert framed["representative_deletion_index"] == representative
            assert set(framed["beta_ascending"]) == {str(index) for index in allowed}
            beta = {}
            positive_square_count = 0
            for index in allowed:
                if index == representative:
                    value = [Fraction(1)] + [Fraction(0)] * (d - 1)
                else:
                    proofs = [proof for proof in branch["comparison"] if proof["deletion_index"] == index
                              and proof["representative_deletion_index"] == representative and proof["is_square_in_number_field"]]
                    assert len(proofs) == 1 and proofs[0]["independent_certificate_available"] is True
                    value = rational_vector(proofs[0]["square_root_ascending_rational_coefficient"], d)
                    ratio = rational_vector(proofs[0]["ratio_ascending_rational_coefficient"], d)
                    assert remainder(times(value, value), q) == trim(ratio)
                    assert remainder(times(h_residue[representative], ratio), q) == h_residue[index]
                    positive_square_count += 1
                assert len(framed["beta_ascending"][str(index)]) == d
                assert value == list(map(Fraction, framed["beta_ascending"][str(index)]))
                assert remainder(times(h_residue[representative], times(value, value)), q) == h_residue[index]
                beta[index] = value
            weight = remainder(times(h_residue[representative], m_prime_inverse), q)
            assert weight and remainder(times(weight, m_prime), q) == h_residue[representative]
            trace = [[sum(value * sums[j + a + b] for j, value in enumerate(weight))
                      for b in range(d)] for a in range(d)]
            assert trace == [list(map(Fraction, row)) for row in framed["trace_form"]]
            diagonal = checked_ldl(trace)
            matrix_inverse = [list(map(Fraction, row)) for row in framed["trace_form_inverse"]]
            assert len(matrix_inverse) == d and all(len(row) == d for row in matrix_inverse)
            assert all(matrix_inverse[a][b] == matrix_inverse[b][a] for a in range(d) for b in range(d))
            assert all(sum(trace[a][k] * matrix_inverse[k][b] for k in range(d)) == int(a == b)
                       for a in range(d) for b in range(d))
            coordinates = [[a, b] for a in range(d) for b in range(a, d)]
            assert framed["frame_upper_triangle_coordinate"] == coordinates
            scales = [lcm(matrix_inverse[a][b].denominator,
                          *((beta[index][a] * beta[index][b]).denominator for index in allowed))
                      for a, b in coordinates]
            assert scales == framed["frame_row_scale"]
            assert all(type(value) is int and value > 0 for value in framed["frame_row_scale"])
            frame_columns = [[factor * beta[index][a] * beta[index][b]
                              for (a, b), factor in zip(coordinates, scales)] for index in allowed]
            frame_target = [factor * matrix_inverse[a][b] for (a, b), factor in zip(coordinates, scales)]
            assert all(value.denominator == 1 for column in frame_columns for value in column)
            assert all(value.denominator == 1 for value in frame_target)
            assert frame_columns == framed["frame_column_by_allowed_index"] and frame_target == framed["frame_target"]
            assert all(type(value) is int for column in framed["frame_column_by_allowed_index"] for value in column)
            assert all(type(value) is int for value in framed["frame_target"])
            columns = [deck[index] + [int(value) for value in extra] for index, extra in zip(allowed, frame_columns)]
            full_target = target + frame_target
            assert all(full_target[j] == 59 * column[j] for column in columns for j in range(3))
            old_checked = verify_configuration(sub["configuration"], allowed, [deck[index] for index in allowed], target)
            assert old_checked["status"] == "rationally feasible"
            checked = verify_configuration(framed["configuration"], allowed, columns, full_target)
            if checked["status"] == "rationally feasible":
                retained.update(allowed)
            checked_parent["branch"].append({"norm_joint_class_index": norm_index,
                "number_field_class_index": class_index, "inherited_projection_identity": identity,
                "allowed_deletion_index": allowed, "representative_deletion_index": representative,
                "full_projection_source_and_support_case_binding_verified": True,
                "square_root_source_and_square_identity_verified": True,
                "positive_square_certificate_count": positive_square_count,
                "trace_weight_ascending": list(map(str, weight)), "positive_ldl_diagonal": list(map(str, diagonal)),
                "trace_form_and_inverse_verified": True, "full_frame_row_count": len(coordinates),
                "all_frame_outer_products_and_target_verified": True,
                "first_three_ordinary_rows_universal_verified": True, "configuration": checked})
        excluded = all(branch["configuration"]["status"] == "infeasible" for branch in checked_parent["branch"])
        assert output["excluded"] is excluded and excluded is (not retained)
        assert output["retained_union_deletion_index"] == sorted(retained)
        checked_parent.update({"excluded": excluded, "retained_union_deletion_index": sorted(retained)})
        result["candidate"].append(checked_parent)

    excluded = [row["source_id"] for row in result["candidate"] if row["excluded"]]
    retained = [row["source_id"] for row in result["candidate"] if not row["excluded"]]
    assert excluded == current["excluded_source_id"] and retained == current["retained_source_id"]
    assert not set(excluded) & set(pending)
    completed_leaves = sum(len(row["branch"]) for row in result["candidate"])
    completed_union = sum(len(row["before_frame_union_deletion_index"]) for row in result["candidate"])
    completed_weighted = sum(len(branch["allowed_deletion_index"]) for row in result["candidate"] for branch in row["branch"])
    all_branches = [branch for row in result["candidate"] for branch in row["branch"]]
    feasible_branches = [branch for branch in all_branches if branch["configuration"]["status"] == "rationally feasible"]
    assert current["farkas_certificate_count"] == len(all_branches) - len(feasible_branches)
    assert current["rational_witness_count"] == len(feasible_branches)
    assert current["retained_union_type_count"] == sum(len(row["retained_union_deletion_index"]) for row in result["candidate"])
    assert current["retained_leaf_weighted_type_count"] == sum(len(branch["allowed_deletion_index"]) for branch in feasible_branches)
    for key, value in (("completed_frame_leaf_count", completed_leaves),
                       ("completed_input_union_type_count", completed_union),
                       ("completed_input_leaf_weighted_type_count", completed_weighted)):
        if key in current:
            assert current[key] == value
    if not pending:
        assert (completed_leaves, completed_union, completed_weighted) == (44, 631, 710)
    result.update({"producer_cpu_seconds_including_import": current["elapsed_process_cpu_seconds_before_output"],
                   "active_source_id": None, "audit_complete": True})


def summarize(result):
    """Derive all reported exclusions only from atomically completed parents."""
    rows = result["candidate"]
    branches = [branch for row in rows for branch in row["branch"]]
    completed = [row["source_id"] for row in rows]
    pending = sorted(set(result["selected_source_id"]) - set(completed))
    infeasible = [branch for branch in branches if branch["configuration"]["status"] == "infeasible"]
    feasible = [branch for branch in branches if branch["configuration"]["status"] == "rationally feasible"]
    result.update({"completed_source_id": completed, "pending_source_id": pending,
        "excluded_source_id": [row["source_id"] for row in rows if row["excluded"]],
        "retained_source_id": [row["source_id"] for row in rows if not row["excluded"]],
        "completed_parent_count": len(rows), "field_branch_count": len(branches),
        "all_selected_parents_audited": result["audit_complete"] and len(rows) == 37 and not pending,
        "allowed_type_union_count": sum(len(row["before_frame_union_deletion_index"]) for row in rows),
        "allowed_type_count_with_branch_multiplicity": sum(len(branch["allowed_deletion_index"]) for branch in branches),
        "retained_union_type_count": sum(len(row["retained_union_deletion_index"]) for row in rows),
        "retained_leaf_weighted_type_count": sum(len(branch["allowed_deletion_index"]) for branch in feasible),
        "positive_square_certificate_count": sum(branch["positive_square_certificate_count"] for branch in branches),
        "trace_form_count": len(branches), "frame_row_count": sum(branch["full_frame_row_count"] for branch in branches),
        "farkas_certificate_count": len(infeasible),
        "farkas_allowed_column_count": sum(len(branch["allowed_deletion_index"]) for branch in infeasible),
        "rational_witness_count": len(feasible),
        "fractional_rational_witness_count": sum(branch["configuration"]["fractional_witness"] for branch in feasible)})
    assert not set(result["excluded_source_id"]) & set(pending)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-producer-sha256", required=True)
    parser.add_argument("--expected-output-sha256", required=True)
    arguments = parser.parse_args()
    for value in (arguments.expected_producer_sha256, arguments.expected_output_sha256):
        assert len(value) == 64 and all(character in "0123456789abcdef" for character in value)
    destination = Path(__file__).with_suffix(".json")
    assert not destination.exists(), "Frozen audit output cannot be overwritten"
    result = {"audit_complete": False, "active_source_id": None, "candidate": [], "verified_input_sha256": {},
              "selected_source_id": FROZEN_SELECTED_SOURCE_ID[:], "failure": None,
              "expected_producer_sha256": arguments.expected_producer_sha256,
              "expected_output_sha256": arguments.expected_output_sha256,
              "scope": "The 37 frozen field-extension survivors, all 44 feasible field leaves, 631 parent-union types and 710 leaf-weighted types",
              "cpu_limit_seconds_including_import": CPU_LIMIT,
              "working_cpu_limit_seconds_including_import": WORKING_CPU_LIMIT,
              "imports_producer_sage_prior_audit_or_lp_solver": False, "linear_programs_run": False,
              "number_field_factorization_or_square_decision_run": False,
              "numerical_real_embeddings_used": False, "uses_parent_union_as_lp_domain": False,
              "ordinary_h_method": "Integer Horner reconstruction of 2^(deg(m)-1)*Q((x-11)/2)",
              "full_target_method": "All metadata factors with true multiplicities and multiplicity 41 on x+5; the complete ordinary coefficient vector",
              "trace_method": "Fraction extended Euclid for inverse of full m-prime modulo q; Newton sums through 3*deg(q)-3",
              "positivity_method": "Exact rational LDL with positive pivots and independently checked reconstruction",
              "coverage_method": "Exact ordered completed prefix of all incoming feasible field leaves; original projection identity retained separately",
              "certificate_method": "Every allowed column and every ordinary/frame target coefficient; no LP calls",
              "inherited_assumption": "Factor irreducibility, true multiplicity, deletion interlacing and preceding exclusions are inherited through the frozen field-extension audit and its complete SHA chain",
              "partial_result_policy": "Only fully verified parents may be excluded; every other selected parent remains pending",
              "theory_scope": "This arithmetic audit verifies the frame necessary condition; the projector derivation receives separate theoretical review",
              "global_exclusion_count_scope": "Exclusions belong to this 37-parent extension scope; overlap with another route must be removed separately"}
    try:
        run(result, arguments)
    except BudgetExpired:
        result["interrupted_by_cpu_limit"] = True
        result["audit_complete"] = False
    except Exception as error:
        location = error.__traceback__
        while location.tb_next is not None:
            location = location.tb_next
        result["failure"] = {"type": type(error).__name__, "message": str(error),
                             "auditor_line": location.tb_lineno}
        result["audit_complete"] = False
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    signal.signal(signal.SIGPROF, hard_expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_LIMIT - time.process_time()))
    summarize(result)
    result["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
    serialized = json.dumps(result, indent=2) + "\n"
    with destination.open("x") as output:
        output.write(serialized)
    print(json.dumps({key: value for key, value in result.items() if key not in ("candidate", "verified_input_sha256")}, indent=2))
    assert time.process_time() <= CPU_LIMIT
    signal.setitimer(signal.ITIMER_PROF, 0)
    signal.signal(signal.SIGPROF, OLD_HANDLER)


if __name__ == "__main__":
    main()
