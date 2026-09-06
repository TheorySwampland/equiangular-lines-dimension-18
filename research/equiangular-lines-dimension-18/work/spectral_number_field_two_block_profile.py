"""Exact two-block pair profile for source 126 and 660 only.

No new square roots, Sage, LP, or graph/count search. The complete process CPU
timer includes interpreter startup, stdlib import, input checks, and output.
"""

import signal
import time


def expire(signum, frame):
    raise TimeoutError("two-block profile exhausted its three-CPU-second limit")


signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(0.000001, 3 - time.process_time()))

from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations_with_replacement, product
import json
from pathlib import Path


EXPECTED = {
    "spectral_number_field_pair_order_profile.json": "4d6b48eaffd3bd76380680e41981a41718587d9470d7f8fc04ee6d69193947db",
    "spectral_number_field_pair_order_audit.json": "a44fdfca7d7c9095b8b929c90974408a0159d842908856246404270ee6525565",
    "spectral_number_field_support.json": "9693b701727b034f61922976763d29bb57a979ef5d57b53e3dd9f247b75c91da",
    "spectral_number_field_support_audit.json": "a65cbbe58861b7998e6babc27233c3838f7fc6302a6a9e353dcf80200cec1ff4",
}
SELECTED = {126: [1, 8, 9, 50], 660: [16, 87, 261, 457, 671, 714]}


def trim(polynomial):
    answer = list(polynomial)
    while len(answer) > 1 and answer[-1] == 0:
        answer.pop()
    return answer


def add(left, right):
    return trim([(left[i] if i < len(left) else 0) + (right[i] if i < len(right) else 0)
                 for i in range(max(len(left), len(right)))])


def multiply(left, right):
    answer = [0] * (len(left) + len(right) - 1)
    for i, x in enumerate(left):
        for j, y in enumerate(right):
            answer[i + j] += x * y
    return trim(answer)


def remainder(polynomial, modulus):
    answer = trim(polynomial)
    assert modulus[-1] == 1
    while len(answer) >= len(modulus):
        offset, coefficient = len(answer) - len(modulus), answer[-1]
        for i, value in enumerate(modulus):
            answer[offset + i] -= coefficient * value
        answer = trim(answer)
    return answer


def evaluate(polynomial, point):
    answer = 0
    for value in reversed(polynomial):
        answer = answer * point + value
    return answer


def original_h(descending):
    # 2^D * p((x-11)/2), with p monic of degree D.
    answer = [descending[0]]
    for i, value in enumerate(descending[1:], 1):
        answer = add(multiply(answer, [-11, 1]), [2 ** i * value])
    return answer


def encoded(values):
    return [str(value) for value in values]


def assess(source_id, pair_parent, support_parent, ordinary):
    allowed = SELECTED[source_id]
    q = list(reversed(pair_parent["factor_polynomial_descending"]))
    m = list(reversed(pair_parent["minimal_polynomial_descending"]))
    degree = len(q) - 1
    assert degree == {126: 3, 660: 5}[source_id]
    assert multiply(q, [-55, -6, 1]) == m
    derivative = [i * value for i, value in enumerate(m)][1:]
    mprime = {value: evaluate(derivative, value) for value in (-5, 11)}
    assert all(mprime.values()) and evaluate(q, -5) and evaluate(q, 11)
    h = {i: original_h(ordinary["deck"][i]) for i in allowed}
    assert all(len(poly) == degree + 2 and poly[-1] == 1 and poly[-2] == m[-2]
               and poly[-3] == m[-3] + 58 for poly in h.values())
    diagonal = {i: {value: Q(evaluate(h[i], value), mprime[value]) for value in (-5, 11)}
                for i in allowed}
    assert all(0 <= entry <= 1 for row in diagonal.values() for entry in row.values())
    factor11 = next(f for f in support_parent["projection_factor"] if f["factor_x_descending"] == [1, -11])
    assert factor11["multiplicity"] == factor11["rank"] == {126: 15, 660: 13}[source_id]
    assert len(pair_parent["branch"]) == len(support_parent["branch"]) == 1
    pair_branch, support_branch = pair_parent["branch"][0], support_parent["branch"][0]
    assert pair_branch["old_joint_class_index"] == pair_branch["number_field_class_index"] == 0
    assert support_branch["old_joint_class_index"] == support_branch["number_field_class_index"] == 0
    assert pair_branch["allowed_deletion_index"] == support_branch["allowed_deletion_index"] == allowed
    assert not pair_branch["zero_deletion_index"] and not support_branch["excluded"]
    factor11_index = support_parent["projection_factor"].index(factor11)
    support11 = next(f for f in support_branch["factor_support"] if f["factor_index"] == factor11_index)
    assert [diagonal[i][11] for i in allowed] == [Q(numerator, factor11["projection_diagonal_denominator"])
        for numerator in support11["diagonal_numerator_in_allowed_index_order"]]
    pair_keys = list(combinations_with_replacement(allowed, 2))
    gamma = {}
    for saved in pair_branch["pair"]:
        key = (saved["left_deletion_index"], saved["right_deletion_index"])
        assert key not in gamma
        root = trim([Q(*value) for value in saved["product_square_root_ascending_rational_coefficient"]])
        assert len(root) <= degree and all(value.denominator == 1 for value in root)
        gamma[key] = [int(value) for value in root]
        assert remainder(multiply(root, root), q) == remainder(multiply(h[key[0]], h[key[1]]), q)
    assert list(gamma) == pair_keys

    def root(i, j):
        return gamma[tuple(sorted((i, j)))]

    # This fresh check is essential: the old order audit certified squares,
    # not the cross-pair sign convention needed for one simultaneous switch.
    for i in allowed:
        assert root(i, i) == remainder(h[i], q) and root(i, i) != [0]
        assert add(multiply([-6, 1], q), root(i, i)) == h[i]
    triangle_count = 0
    for i, j, k in product(allowed, repeat=3):
        assert remainder(multiply(root(i, j), root(j, k)), q) == remainder(multiply(h[j], root(i, k)), q)
        triangle_count += 1

    records = []
    for i, j in pair_keys:
        gamma_ij = root(i, j)
        padded = gamma_ij + [0] * (degree + 1 - len(gamma_ij))
        sign_records = []
        for s, eta in product((-1, 1), repeat=2):
            b = [s * q[k] + eta * padded[k] for k in range(degree + 1)]
            assert b[-1] == s
            sq_entry = b[-2] - m[-2] * s
            assert sq_entry == 6 * s + eta * padded[degree - 1]
            square_sum_condition = isinstance(sq_entry, int) and sq_entry % 2 == 1 and abs(sq_entry) <= 57
            blocks = []
            for value in (-5, 11):
                off_diagonal = Q(evaluate(b, value), mprime[value])
                determinant = diagonal[i][value] * diagonal[j][value] - off_diagonal ** 2
                blocks.append({"eigenvalue": value, "left_diagonal": str(diagonal[i][value]),
                               "right_diagonal": str(diagonal[j][value]), "off_diagonal": str(off_diagonal),
                               "two_by_two_determinant": str(determinant), "positive_semidefinite": determinant >= 0})
            parity = all((b[k] - pair_parent["off_diagonal_parity_polynomial_ascending"][k]) % 2 == 0
                         for k in range(degree + 1))
            compatible = square_sum_condition and parity and all(block["positive_semidefinite"] for block in blocks)
            sign_records.append({"seidel_entry_s": s, "number_field_root_sign_eta": eta,
                                 "switched_seidel_entry_s_times_eta": s * eta,
                                 "off_diagonal_B_polynomial_ascending": b,
                                 "S_squared_entry": sq_entry, "odd_integer_within_57": square_sum_condition,
                                 "full_polynomial_mod_two_compatible": parity,
                                 "projection_block": blocks, "compatible": compatible})
        surviving = [[r["seidel_entry_s"], r["number_field_root_sign_eta"]]
                     for r in sign_records if r["compatible"]]
        normalized_signs = sorted(set(r["switched_seidel_entry_s_times_eta"]
                                      for r in sign_records if r["compatible"]))
        assert len(surviving) == 2 * len(normalized_signs)
        records.append({"left_deletion_index": i, "right_deletion_index": j,
                        "same_type_at_two_distinct_coordinates": i == j,
                        "gamma_polynomial_ascending": gamma_ij, "sign_assignment": sign_records,
                        "surviving_s_eta": surviving, "surviving_switched_seidel_entry": normalized_signs,
                        "forbidden_pair": not surviving,
                        "same_type_capacity_at_most_one": i == j and not surviving})
    return {
        "source_id": source_id, "complete": True,
        "old_joint_class_index": 0, "number_field_class_index": 0,
        "allowed_deletion_index": allowed, "q_polynomial_ascending": q,
        "minimal_polynomial_ascending": m,
        "m_prime_at_minus_five_and_eleven": [mprime[-5], mprime[11]],
        "multiplicity_minus_five": 41, "multiplicity_eleven": factor11["rank"],
        "simple_factor_degree": degree,
        "ordinary_record_file": pair_parent["ordinary_record_file"],
        "ordinary_record_sha256": pair_parent["ordinary_record_sha256"],
        "type": [{"deletion_index": i, "h_polynomial_ascending": h[i],
                  "minus_five_projection_diagonal": str(diagonal[i][-5]),
                  "eleven_projection_diagonal": str(diagonal[i][11])} for i in allowed],
        "nonzero_type_count": len(allowed), "signed_gamma_triangle_identity_count": triangle_count,
        "all_signed_gamma_triangle_identities_verified": True,
        "all_signed_gamma_self_identities_verified": True,
        "unordered_pair_count_including_same_type": len(records),
        "sign_assignment_count": 4 * len(records),
        "compatible_sign_assignment_count": sum(len(r["surviving_s_eta"]) for r in records),
        "forbidden_pair": [[r["left_deletion_index"], r["right_deletion_index"]] for r in records if r["forbidden_pair"]],
        "same_type_capacity_at_most_one_deletion_index": [r["left_deletion_index"] for r in records
                                                          if r["same_type_capacity_at_most_one"]],
        "pair": records, "parent_exclusion_decided": False,
    }


def main():
    work = Path(__file__).resolve().parent
    actual = {}

    def read_bound(name, fingerprint):
        raw = (work / name).read_bytes()
        actual[name] = sha256(raw).hexdigest()
        assert actual[name] == fingerprint
        return json.loads(raw)

    data = {name: read_bound(name, fingerprint) for name, fingerprint in EXPECTED.items()}
    pair = data["spectral_number_field_pair_order_profile.json"]
    pair_audit = data["spectral_number_field_pair_order_audit.json"]
    support = data["spectral_number_field_support.json"]
    support_audit = data["spectral_number_field_support_audit.json"]
    assert pair["assessment_complete"] and pair_audit["audit_complete"]
    assert support["assessment_complete"] and support_audit["audit_complete"]
    assert pair_audit["verified_input_sha256"]["spectral_number_field_pair_order_profile.json"] == EXPECTED["spectral_number_field_pair_order_profile.json"]
    assert support_audit["verified_input_sha256"]["spectral_number_field_support.json"] == EXPECTED["spectral_number_field_support.json"]
    records = []
    for source_id in SELECTED:
        pp = next(r for r in pair["candidate"] if r["source_id"] == source_id)
        pa = next(r for r in pair_audit["candidate"] if r["source_id"] == source_id)
        sp = next(r for r in support["candidate"] if r["source_id"] == source_id)
        sa = next(r for r in support_audit["candidate"] if r["source_id"] == source_id)
        assert pp["complete"] and pa["audit_complete"] and sp["complete"] and not sp["excluded"]
        assert source_id in support["retained_source_id"] and source_id in support_audit["retained_source_id"]
        assert len(pa["branch"]) == 1 and pa["branch"][0]["complete_pair_coverage_verified"]
        name = pp["ordinary_record_file"]
        fingerprint = pp["ordinary_record_sha256"]
        assert name == sp["ordinary_record_file"] and fingerprint == sp["ordinary_record_sha256"]
        assert fingerprint == pair_audit["verified_input_sha256"][name] == support_audit["verified_input_sha256"][name]
        ordinary = read_bound(name, fingerprint)
        assert ordinary["complete"] and ordinary["F_coefficient"] == sp["F_coefficient_descending"]
        assert ordinary["spectrum_key"] == sha256(json.dumps(ordinary["F_coefficient"], separators=(",", ":")).encode()).hexdigest()
        assert len(ordinary["deck"]) == ordinary["deck_size"] == sp["ordinary_deletion_deck_size"]
        records.append(assess(source_id, pp, sp, ordinary))
    assert sum(r["unordered_pair_count_including_same_type"] for r in records) == 31
    assert sum(r["sign_assignment_count"] for r in records) == 124
    assert all(sha256((work / name).read_bytes()).hexdigest() == fingerprint for name, fingerprint in actual.items())
    result = {
        "scope": "Only the complete frozen number-field/support retained branches of source 126 and 660; 4 and 6 original deletion types",
        "assessment_complete": True, "profile_only": True, "selected_source_id": list(SELECTED),
        "selected_parent_count": 2, "selected_branch_count": 2, "selected_type_count": 10,
        "unordered_pair_count_including_same_type": 31, "sign_assignment_count": 124,
        "compatible_sign_assignment_count": sum(r["compatible_sign_assignment_count"] for r in records),
        "forbidden_pair_count": sum(len(r["forbidden_pair"]) for r in records),
        "same_type_capacity_at_most_one_type_count": sum(len(r["same_type_capacity_at_most_one_deletion_index"]) for r in records),
        "signed_gamma_triangle_identity_count": sum(r["signed_gamma_triangle_identity_count"] for r in records),
        "input_sha256": actual, "producer_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "candidate": records, "parent_exclusion_source_id": [], "parent_exclusions_decided": False,
        "new_number_field_square_root_decisions": False, "sage_or_external_algebra_used": False,
        "linear_programs_run": False, "integer_count_search_run": False, "graph_search_run": False,
        "process_cpu_limit_seconds_including_startup_and_output": 3,
        "process_cpu_seconds_through_verification": time.process_time(),
        "limitation": "Only pairwise two-block PSD, exact Seidel square-entry parity/bounds, full polynomial parity, and coherent-sign certificate checks are performed. Forbidden pairs and self-type capacities require complete downstream count/coverage arguments before any parent can be excluded.",
    }
    destination = Path(__file__).with_suffix(".json")
    with destination.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    measured = time.process_time()
    assert measured < 3
    print(json.dumps({key: value for key, value in result.items() if key not in ("candidate", "input_sha256")}, indent=2))
    print(json.dumps({"process_cpu_seconds_through_output": measured,
                      "candidate_summary": [{"source_id": r["source_id"], "forbidden_pair": r["forbidden_pair"],
                                              "capacity_one_type": r["same_type_capacity_at_most_one_deletion_index"]}
                                             for r in records]}, indent=2))


if __name__ == "__main__":
    try:
        main()
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
