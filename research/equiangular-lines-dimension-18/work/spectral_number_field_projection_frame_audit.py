"""Independent exact audit of the frozen B20 spectral projection frame screen.

Only the Python standard library is used. This program never imports a
producer, an earlier audit, Sage, or an LP solver. It rebuilds every field
trace form with polynomial Euclid and Newton sums, then checks the supplied
primal or Farkas certificate against every full ordinary and frame row.
"""

import resource
import signal
import time

CPU_LIMIT = 5.0


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


OLD_HANDLER = signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_LIMIT - time.process_time()))

from fractions import Fraction
import hashlib
import json
from math import gcd, lcm
from pathlib import Path


EXPECTED = {
    "spectral_number_field_projection_frame.json": "fde2b4a773f4af64beb61f9f6a1638db74a005ece88416449ca23e91441f1bff",
    "spectral_number_field_projection_frame.py": "57592327e765149443ecb7db049f5bf63bbe35fb844cad5610bfadad5b19ae73",
    "spectral_number_field_squareclass_screen.json": "d48d591fb9504d5559689b48e733624f40d2d3be566bd6a2c1f45d2f2cdb2ce3",
    "spectral_number_field_squareclass_screen_audit.json": "6a75309beffd73b095daadc218515843e01a31f635f44cfccc838acc9220a311",
    "spectral_number_field_squareclass_screen_audit.py": "43cd567cadef8d14a2951142520b3370dee6e4929e70cb7da3bbfe382346cfee",
}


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
    """Return 2^degree Q((x-11)/2), using only integer Horner steps."""
    assert descending and all(type(value) is int for value in descending)
    poly = [descending[0]]
    for j, coefficient in enumerate(descending[1:], 1):
        step = [0] * (len(poly) + 1)
        for k, value in enumerate(poly):
            step[k] -= 11 * value
            step[k + 1] += value
        step[0] += (2 ** j) * coefficient
        poly = step
    assert all(type(value) is int for value in poly)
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
    assert len(allowed) == len(columns) and allowed == sorted(set(allowed))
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


def run(result):
    work = Path(__file__).resolve().parent
    raw = {}

    def verify(name, digest):
        if name not in raw:
            raw[name] = (work / name).read_bytes()
        assert hashlib.sha256(raw[name]).hexdigest() == digest, name
        assert result["verified_input_sha256"].get(name, digest) == digest
        result["verified_input_sha256"][name] = digest
        return raw[name]

    for name, digest in EXPECTED.items():
        verify(name, digest)
    current = json.loads(raw["spectral_number_field_projection_frame.json"])
    field = json.loads(raw["spectral_number_field_squareclass_screen.json"])
    prior_audit = json.loads(raw["spectral_number_field_squareclass_screen_audit.json"])
    assert current["assessment_complete"] and current["active_source_id"] is None and current["pending_source_id"] == []
    assert field["assessment_complete"] and prior_audit["audit_complete"]
    assert field["active_source_id"] is None and prior_audit["active_source_id"] is None
    assert current["producer_sha256"] == EXPECTED["spectral_number_field_projection_frame.py"]
    assert prior_audit["auditor_sha256"] == EXPECTED["spectral_number_field_squareclass_screen_audit.py"]
    for manifest in (current["input_sha256"], field["input_sha256"], prior_audit["verified_input_sha256"]):
        for name, digest in manifest.items():
            verify(name, digest)
    assert current["phase_one_solver_sha256"] == result["verified_input_sha256"]["upper_spectrum.py"]
    metadata = {row["source_id"]: row for row in json.loads(raw["spectral_resultant_squareclass_profile.json"])["candidate"]}
    selected = field["retained_source_id"]
    assert selected == sorted(set(selected)) and len(selected) == 19
    assert prior_audit["retained_source_id"] == current["selected_source_id"] == selected
    prior_rows = {row["source_id"]: row for row in prior_audit["candidate"]}
    parents = [row for row in field["candidate"] if row["source_id"] in selected]
    parent_order = [row["source_id"] for row in parents]
    assert len(parent_order) == len(set(parent_order)) == 19 and sorted(parent_order) == selected
    assert [row["source_id"] for row in current["candidate"]] == current["completed_source_id"] == parent_order
    expected_inputs = {name: EXPECTED[name] for name in
                       ("spectral_number_field_squareclass_screen.json", "spectral_number_field_squareclass_screen_audit.json")}
    totals = {"field_branch_count": 0, "allowed_type_count_with_branch_multiplicity": 0,
              "allowed_type_union_count": 0, "positive_square_certificate_count": 0,
              "trace_form_count": 0, "frame_row_count": 0, "farkas_certificate_count": 0,
              "farkas_allowed_column_count": 0, "rational_witness_count": 0,
              "fractional_rational_witness_count": 0}
    for parent, output in zip(parents, current["candidate"]):
        sid = parent["source_id"]
        result["active_source_id"] = sid
        inherited = prior_rows[sid]
        assert parent["complete"] and output["complete"] and inherited["audit_complete"]
        assert parent["excluded"] is False and inherited["excluded"] is False
        for name_key, digest_key in (("ordinary_record_file", "ordinary_record_sha256"),
                                     ("old_norm_record_file", "old_norm_record_sha256")):
            name, digest = parent[name_key], parent[digest_key]
            expected_inputs[name] = digest
            assert current["input_sha256"][name] == prior_audit["verified_input_sha256"][name] == digest
            verify(name, digest)
        assert output["source_id"] == sid
        assert output["ordinary_record_file"] == parent["ordinary_record_file"]
        assert output["ordinary_record_sha256"] == parent["ordinary_record_sha256"]
        ordinary = json.loads(raw[parent["ordinary_record_file"]])
        wrapper = json.loads(raw[parent["old_norm_record_file"]])
        for name, digest in wrapper["input_sha256"].items():
            verify(name, digest)
        old = wrapper["candidate"]
        meta = metadata[sid]
        assert ordinary["complete"] and wrapper["complete"] and old["complete"]
        assert wrapper["source_id"] == old["source_id"] == sid
        assert old["ordinary_record_file"] == meta["ordinary_record_file"] == parent["ordinary_record_file"]
        assert old["ordinary_record_sha256"] == meta["ordinary_record_sha256"] == parent["ordinary_record_sha256"]
        m = list(reversed(old["minimal_polynomial_descending"]))
        e = len(m) - 1
        assert m[-1] == 1 and all(type(value) is int for value in m)
        assert old["minimal_polynomial_descending"] == output["minimal_polynomial_descending"] == meta["minimal_polynomial_descending"]
        assert e == old["distinct_eigenvalue_count"] == ordinary["distinct_eigenvalue_count"] == meta["distinct_eigenvalue_count"]
        assert len(old["factor_profile"]) == 1
        factor = old["factor_profile"][0]["factor"]
        assert factor["simple"] is True and factor["multiplicity"] == 1 and factor in meta["factor"]
        assert factor["polynomial_descending"] == parent["factor_polynomial_descending"] == output["factor_polynomial_descending"]
        q = list(reversed(factor["polynomial_descending"]))
        d = len(q) - 1
        assert q[-1] == 1 and all(type(value) is int for value in q)
        assert d == factor["degree"] == parent["factor_degree"] == inherited["factor_degree"]
        assert not remainder(m, q)
        m_prime = derivative(m)
        m_prime_inverse = inverse(m_prime, q)
        product = [5, 1]
        weighted_degree = 41
        for component in meta["factor"]:
            poly = component["polynomial_descending"][::-1]
            assert poly[-1] == 1 and len(poly) - 1 == component["degree"]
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
        assert len(parent["branch"]) == len(inherited["branch"])
        expected_branch = []
        for branch, audited_branch in zip(parent["branch"], inherited["branch"]):
            assert branch["old_joint_class_index"] == audited_branch["old_joint_class_index"]
            assert audited_branch["complete_class_coverage_verified"] is True
            assert branch["conservative_whole_branch_fallback"] is audited_branch["conservative_whole_branch_fallback"] is False
            assert branch["number_field_partition_certified"] is True and branch["zero_deletion_index"] == []
            assert len(branch["subbranch"]) == len(audited_branch["subbranch"])
            for sub, audited_sub in zip(branch["subbranch"], audited_branch["subbranch"]):
                assert sub["number_field_class_index"] == audited_sub["number_field_class_index"]
                assert sub["allowed_deletion_index"] == audited_sub["allowed_deletion_index"]
                assert sub["configuration"]["status"] == audited_sub["status"]
                if audited_sub["status"] == "rationally feasible":
                    expected_branch.append((branch, sub))
                else:
                    assert audited_sub["status"] == "infeasible"
        assert expected_branch and len(expected_branch) == len(output["branch"])
        allowed_union = sorted({index for branch, sub in expected_branch for index in sub["allowed_deletion_index"]})
        assert allowed_union == parent["retained_union_deletion_index"] == inherited["retained_union_deletion_index"]
        assert all(type(index) is int and 0 <= index < len(deck) for index in allowed_union)
        h = {index: original_horner(deck[index]) for index in allowed_union}
        h_residue = {index: remainder(poly, q) for index, poly in h.items()}
        assert all(h_residue.values())
        sums = newton_sums(q, 3 * d - 3)
        checked_parent = {"source_id": sid, "audit_complete": True,
                          "minimal_polynomial_descending": list(reversed(m)), "factor_polynomial_descending": list(reversed(q)),
                          "factor_degree": d, "minimal_derivative_inverse_mod_factor_ascending": list(map(str, m_prime_inverse)),
                          "newton_power_sum": sums, "ordinary_target_rebuilt": list(map(str, target)),
                          "complete_feasible_class_coverage_verified": True, "retained_union_deletion_index": allowed_union, "branch": []}
        for (branch, sub), framed in zip(expected_branch, output["branch"]):
            old_index, class_index = branch["old_joint_class_index"], sub["number_field_class_index"]
            allowed = sub["allowed_deletion_index"]
            assert allowed == sorted(set(allowed)) and allowed
            assert framed["old_joint_class_index"] == old_index and framed["number_field_class_index"] == class_index
            assert framed["allowed_deletion_index"] == allowed
            group = branch["permitted_class_block"][class_index]
            representative = group["representative_deletion_index"]
            assert group["positive_deletion_index"] == allowed and representative in allowed
            assert framed["representative_deletion_index"] == representative
            assert set(framed["beta_ascending"]) == {str(index) for index in allowed}
            beta = {}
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
                    totals["positive_square_certificate_count"] += 1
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
            assert scales == framed["frame_row_scale"] and all(type(value) is int and value > 0 for value in scales)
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
            checked_parent["branch"].append({"old_joint_class_index": old_index, "number_field_class_index": class_index,
                "allowed_deletion_index": allowed, "representative_deletion_index": representative,
                "square_root_source_and_square_identity_verified": True,
                "trace_weight_ascending": list(map(str, weight)), "positive_ldl_diagonal": list(map(str, diagonal)),
                "trace_form_and_inverse_verified": True, "full_frame_row_count": len(coordinates),
                "all_frame_outer_products_and_target_verified": True,
                "first_three_ordinary_rows_universal_verified": True, "configuration": checked})
            if sid == 126:
                assert d == 3 and allowed == [1, 8, 9, 50]
                functional = [0, 0, 8, 3, 254, 3259]
                unscaled_columns = [sum(coefficient * beta[index][a] * beta[index][b]
                                        for coefficient, (a, b) in zip(functional, coordinates)) for index in allowed]
                unscaled_target = sum(coefficient * matrix_inverse[a][b]
                                      for coefficient, (a, b) in zip(functional, coordinates))
                cleared_functional = [0, 0, 16, 3, 254, 3259]
                cleared_columns = [sum(coefficient * value for coefficient, value in zip(cleared_functional, column))
                                   for column in frame_columns]
                cleared_target = sum(coefficient * value for coefficient, value in zip(cleared_functional, frame_target))
                assert unscaled_columns == [0] * 4 and unscaled_target == 5
                assert cleared_columns == [0] * 4 and cleared_target == 1280
                checked_parent["branch"][-1]["additional_zero_column_certificate"] = {
                    "unscaled_upper_triangle_coefficient": functional,
                    "all_allowed_column_evaluation": [0] * 4, "unscaled_target_evaluation": 5,
                    "cleared_frame_row_coefficient": cleared_functional, "cleared_target_evaluation": 1280,
                    "consequence": "The frame equality alone implies 0=5, without count sign or integrality assumptions"}
            totals["field_branch_count"] += 1
            totals["trace_form_count"] += 1
            totals["frame_row_count"] += len(coordinates)
            totals["allowed_type_count_with_branch_multiplicity"] += len(allowed)
            if checked["status"] == "infeasible":
                totals["farkas_certificate_count"] += 1
                totals["farkas_allowed_column_count"] += len(allowed)
            else:
                totals["rational_witness_count"] += 1
                totals["fractional_rational_witness_count"] += checked["fractional_witness"]
        excluded = all(branch["configuration"]["status"] == "infeasible" for branch in checked_parent["branch"])
        assert output["excluded"] is excluded
        checked_parent["excluded"] = excluded
        totals["allowed_type_union_count"] += len(allowed_union)
        result["candidate"].append(checked_parent)
    assert current["input_sha256"] == expected_inputs
    excluded = [row["source_id"] for row in result["candidate"] if row["excluded"]]
    retained = [row["source_id"] for row in result["candidate"] if not row["excluded"]]
    assert excluded == current["excluded_source_id"] and len(excluded) == 17
    assert retained == current["retained_source_id"] == [69, 256]
    assert totals["field_branch_count"] == 20 and totals["allowed_type_union_count"] == 226
    assert totals["farkas_certificate_count"] == 17 and totals["rational_witness_count"] == 3
    result.update(totals)
    result.update({"selected_source_id": selected, "completed_source_id": parent_order,
                   "excluded_source_id": excluded, "retained_source_id": retained,
                   "producer_cpu_seconds_including_import": current["elapsed_process_cpu_seconds_before_output"],
                   "active_source_id": None, "audit_complete": True})


def main():
    destination = Path(__file__).with_suffix(".json")
    assert not destination.exists(), "Frozen audit output cannot be overwritten"
    result = {"audit_complete": False, "active_source_id": None, "candidate": [], "verified_input_sha256": {},
              "scope": "All 19 frozen field survivors, their complete 20 feasible field classes, and 226 retained deletion types",
              "cpu_limit_seconds_including_import": CPU_LIMIT,
              "imports_producer_sage_prior_audit_or_lp_solver": False, "linear_programs_run": False,
              "number_field_factorization_or_square_decision_run": False, "numerical_real_embeddings_used": False,
              "ordinary_h_method": "Integer Horner reconstruction of 2^(deg(m)-1)*Q((x-11)/2)",
              "trace_method": "Fraction extended Euclid for inverse of the full m-prime modulo q; Newton power sums through 3*deg(q)-3",
              "positivity_method": "Exact rational LDL with positive pivots and independently checked reconstruction",
              "coverage_method": "Ordered equality with every strictly feasible class in the frozen field screen and its independent audit",
              "certificate_method": "Every allowed column and every ordinary/frame target coefficient; no LP calls",
              "inherited_assumption": "Prior true spectral multiplicity, factor irreducibility, deletion interlacing and preceding exclusions are inherited through the verified frozen audit hash chain",
              "theory_scope": "This numerical audit verifies the stated frame necessary condition; its projector derivation receives a separate theoretical review",
              "global_exclusion_count_scope": "The 17 exclusions are within this 19-parent field scope; overlap with another exclusion route must be removed separately"}
    try:
        run(result)
    except BudgetExpired:
        result["audit_complete"] = False
        result["interrupted_by_cpu_limit"] = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, OLD_HANDLER)
    result["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    usage = resource.getrusage(resource.RUSAGE_SELF)
    result["elapsed_cpu_seconds_including_import_before_output"] = usage.ru_utime + usage.ru_stime
    destination.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("candidate", "verified_input_sha256")}, indent=2))


if __name__ == "__main__":
    main()
