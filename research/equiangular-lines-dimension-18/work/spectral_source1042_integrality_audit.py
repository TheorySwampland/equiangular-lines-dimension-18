"""Independent one-shot scalar audit of the source 1042 B27 certificate.

The ordinary-variable substitution uses binomial coefficients; field norms
use the discriminant identity. No producer/helper import, prior certificate
replay, classification, factorization, enumeration, or LP is performed.
"""

import hashlib
import json
import math
import signal
import time
from fractions import Fraction
from pathlib import Path


APPROVED_PRODUCER_SHA256 = "23c36dbe8aea865f638fcc868af5697da4705d3ed3212ef034501514320aed71"
FROZEN_INPUT = {
    "spectral_deletion_resume_record/129e815f4849c1a1ef24b3285ad957ea56bfe5dc993455d912c9522c9afee78d.json":
        "b1882b180524eca9237f59f3f723d86541eb6efd65f80f21bca29259d8b3a1f6",
    "spectral_quadratic_field_last_frame.json":
        "96d93ac8cd3f81095270807144fd2aa2c107ed454d9831b4a9c422659e115cae",
    "spectral_quadratic_field_last_audit.json":
        "0a228e3115e38489cb8cfc0c078f0a1feafbe04d13e384f8829a3ff1721c4daf",
    "spectral_quadratic_field_last_input.json":
        "0ac1128d56211d955a88587310cdd44eebbc94cb0969304b942c5cc2f532f2dd",
}


class BudgetExpired(Exception):
    pass


def expire(signum, frame):
    raise BudgetExpired("whole-process CPU budget exhausted")


def main():
    work = Path(__file__).resolve().parent
    output = work / "spectral_source1042_integrality_audit.json"
    assert not output.exists(), "one-shot audit output already exists"
    result = {
        "scope": "Independent scalar audit of source 1042's sole B26 leaf and B27 certificate",
        "batch": "B27", "source_id": 1042,
        "selected_source_id": [1042], "completed_source_id": [],
        "excluded_source_id": [], "pending_source_id": [1042],
        "budget_whole_process_cpu_seconds": 1,
        "working_cpu_deadline_seconds_including_import": 0.75,
        "complete": False, "audit": "not completed", "excluded": False,
        "failure": None, "input_sha256": {}, "completed_stage": [],
        "producer_or_helper_imported": False,
        "old_mathematical_certificates_replayed": False,
        "classification_run": False, "enumeration_run": False,
        "linear_programs_run": False, "factorization_run": False,
        "independent_binomial_normalization_used": False,
        "independent_discriminant_norm_formula_used": False,
    }
    old_handler = signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 1.0 - time.process_time()))

    def tick():
        if time.process_time() >= 0.75:
            raise BudgetExpired("work deadline reached; output reserve retained")

    def raw_input(name, required_digest=None):
        tick()
        content = (work / name).read_bytes()
        digest = hashlib.sha256(content).hexdigest()
        if required_digest is not None:
            assert digest == required_digest, name
        result["input_sha256"][name] = digest
        tick()
        return content

    def document(name):
        content = raw_input(name, FROZEN_INPUT.get(name))
        parsed = json.loads(content)
        tick()
        return parsed

    def polynomial_product(left, right):
        # Coefficients in ascending order; ordinary exact integer convolution.
        answer = [0] * (len(left) + len(right) - 1)
        for power in range(len(answer)):
            answer[power] = sum(
                left[j] * right[power - j]
                for j in range(max(0, power - len(right) + 1), min(power, len(left) - 1) + 1)
            )
        tick()
        return answer

    def linear_power(constant, exponent):
        return [math.comb(exponent, j) * constant ** (exponent - j)
                for j in range(exponent + 1)]

    def normalize(descending, factor):
        # Direct expansion of factor * q((x - 11) / 2), independent of Horner.
        original = [Fraction(value) for value in reversed(descending)]
        normalized = [
            factor * sum((original[k] * math.comb(k, j) * (-11) ** (k - j)
                          / 2 ** k for k in range(j, len(original))), Fraction(0))
            for j in range(len(original))
        ]
        tick()
        return normalized

    def integer_list(values):
        rational = [Fraction(value) for value in values]
        assert all(value.denominator == 1 for value in rational)
        return [value.numerator for value in rational]

    def at(ascending, value):
        return sum(coefficient * value ** power for power, coefficient in enumerate(ascending))

    try:
        tick()
        producer_source = raw_input("spectral_source1042_integrality.py", APPROVED_PRODUCER_SHA256)
        certificate = document("spectral_source1042_integrality.json")
        assert certificate["producer_sha256"] == hashlib.sha256(producer_source).hexdigest()
        assert certificate["input_sha256"] == FROZEN_INPUT
        assert certificate["complete"] is True and certificate["excluded"] is True
        assert certificate["failure"] is None
        assert isinstance(certificate["elapsed_cpu_seconds_including_import_before_output"], (int, float))
        assert 0 <= certificate["elapsed_cpu_seconds_including_import_before_output"] < 1

        frozen_manifest = document("spectral_quadratic_field_last_input.json")
        assert frozen_manifest["manifest_complete"] is True
        assert frozen_manifest["independent_audit_complete"] is True
        assert frozen_manifest["retained_source_id"] == [1042]
        assert frozen_manifest["new_excluded_source_id"] == [296, 586, 778]
        for name, digest in FROZEN_INPUT.items():
            if name != "spectral_quadratic_field_last_input.json":
                copies = [mapping[name] for mapping in
                          (frozen_manifest["frozen_new_artifact_sha256"], frozen_manifest["all_input_sha256"])
                          if name in mapping]
                assert copies and all(item == digest for item in copies)

        old_audit = document("spectral_quadratic_field_last_audit.json")
        assert old_audit["audit"] == "pass"
        assert all(old_audit[key] is True for key in
                   ("audit_complete", "profile_audit_complete", "frame_audit_complete"))
        assert old_audit["retained_source_id"] == [1042]
        old_parent, = [item for item in old_audit["candidate"] if item["source_id"] == 1042]
        assert old_parent["profile_audit"] == old_parent["frame_audit"] == "pass"
        assert old_parent["verified_joint_leaf_count"] == 599
        records = old_parent["verified_leaf_identity"]
        assert len(records) == 599
        inherited_leaf, = [item for item in records if item["configuration_status"] == "rationally feasible"]
        assert all(item["configuration_status"] == "infeasible"
                   for item in records if item is not inherited_leaf)
        assert old_parent["frame_statistic"]["rational_witness_count"] == 1
        assert old_parent["frame_statistic"]["farkas_certificate_count"] == 598
        coverage = {
            "frozen_batch": "B26", "verified_leaf_count": 599,
            "previously_excluded_leaf_count": 598, "retained_leaf_count": 1,
            "inherited_leaf": inherited_leaf, "scope_and_complete_flags_verified": True,
            "prior_certificates_mathematically_replayed": False,
        }
        del old_audit, old_parent, records

        old_frame = document("spectral_quadratic_field_last_frame.json")
        assert old_frame["complete"] is True and old_frame["retained_source_id"] == [1042]
        frame_parent, = [item for item in old_frame["candidate"] if item["source_id"] == 1042]
        branch_and_leaf = [(branch, leaf) for branch in frame_parent["branch"]
                           for leaf in branch["leaf"]
                           if leaf["configuration"]["status"] == "rationally feasible"]
        selected_branch, selected_leaf = branch_and_leaf[0]
        assert len(branch_and_leaf) == 1
        identity = {
            "inherited_branch_index": 0, "support_case_index": 1,
            "family": "rank_one", "source_file": "spectral_rank_one_odd.json",
            "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
            "projection_joint_class_index": 0,
        }
        allowed = [6, 13, 21, 22, 77, 82, 124, 170, 195, 257, 330, 381, 385, 458, 545, 605]
        assert selected_branch["inherited_projection_identity"] == identity
        assert inherited_leaf["inherited_projection_identity"] == identity
        for leaf_record in (selected_leaf, inherited_leaf):
            assert leaf_record["joint_leaf_index"] == 2
            assert leaf_record["field_class_index_by_factor"] == [2]
            assert leaf_record["allowed_deletion_index"] == allowed
        manifest_leaf, = frozen_manifest["retained_leaf_domain"]
        assert manifest_leaf["source_id"] == 1042
        assert manifest_leaf["inherited_projection_identity"] == identity
        assert manifest_leaf["joint_leaf_index"] == 2
        assert manifest_leaf["field_class_index_by_factor"] == [2]
        assert manifest_leaf["allowed_deletion_index"] == allowed
        assert manifest_leaf["full_row_count"] == 8 and manifest_leaf["allowed_column_count"] == 16
        ordinary_name = frame_parent["ordinary_record_file"]
        assert ordinary_name == next(iter(FROZEN_INPUT))
        assert frame_parent["ordinary_record_sha256"] == FROZEN_INPUT[ordinary_name]
        ordinary = document(ordinary_name)
        assert ordinary["complete"] is True
        assert ordinary["deck_size"] == len(ordinary["deck"]) == 614
        assert ordinary["eleven_multiplicity"] == 11
        result["completed_stage"].append("frozen bytes and exact sole-leaf identity independently bound")

        factors = [[[1, 5], 41], [[1, -13], 1], [[1, -11], 11],
                   [[1, -23, 114], 1], [[1, -24, 139], 2]]
        independent_chi = linear_power(5, 41)
        for factor in ([-13, 1], linear_power(-11, 11), [114, -23, 1],
                       [139, -24, 1], [139, -24, 1]):
            independent_chi = polynomial_product(independent_chi, factor)
        raw_chi = polynomial_product(linear_power(5, 41), normalize(ordinary["F_coefficient"] + [0], 2 ** 17))
        assert raw_chi == independent_chi and len(raw_chi) == 60
        minimal = [1]
        for factor in ([5, 1], [-13, 1], [-11, 1], [114, -23, 1], [139, -24, 1]):
            minimal = polynomial_product(minimal, factor)
        assert normalize(ordinary["squarefree"], 2 ** 7) == minimal
        assert list(reversed(minimal)) == frame_parent["minimal_polynomial_descending"]
        derivative = at([power * minimal[power] for power in range(1, len(minimal))], 13)
        assert derivative == (13 + 5) * (13 - 11) * (13 ** 2 - 23 * 13 + 114) * (13 ** 2 - 24 * 13 + 139) == 2304
        spectrum = {
            "factor_descending_and_multiplicity": factors,
            "chi_descending": integer_list(reversed(independent_chi)),
            "minimal_descending": list(reversed(minimal)),
            "ordinary_F_descending": ordinary["F_coefficient"],
            "ordinary_squarefree_descending": ordinary["squarefree"],
            "normalization": "t=(x-11)/2; chi=(x+5)^41*2^17*t*F(t); m=2^7*squarefree(t)",
            "raw_normalization_verified": True,
        }
        result["independent_binomial_normalization_used"] = True
        saved_norm, = selected_leaf["factor_frame"]
        assert saved_norm["factor_polynomial_descending"] == [1, -23, 114]
        assert saved_norm["factor_position"] == 0 and saved_norm["field_class_index"] == 2
        assert saved_norm["factor_index_in_metadata"] == 2
        assert saved_norm["representative_deletion_index"] == 6
        assert saved_norm["positive_row_scale"] == 4 and saved_norm["target"] == 0
        beta = [saved_norm["beta_ascending"][str(index)] for index in allowed]
        norms, columns, h_values, diagonals = [], [], [], []
        for index, pair in zip(allowed, beta):
            a, b = map(Fraction, pair)
            norm = ((2 * a + 23 * b) ** 2 - 73 * b ** 2) / 4
            norms.append(norm)
            columns.append(ordinary["deck"][index] + integer_list([4 * norm]))
            h = integer_list(normalize(ordinary["deck"][index], 64))
            h_values.append(list(reversed(h)))
            diagonal = at(h, 13)
            assert diagonal == 64 * sum(ordinary["deck"][index])
            diagonals.append(diagonal)
        assert columns == selected_leaf["full_column_by_allowed_index"]
        assert [column[-1] for column in columns] == saved_norm["scaled_norm_by_allowed_index"]
        assert list(map(str, norms)) == saved_norm["norm_by_allowed_index"]
        result["independent_discriminant_norm_formula_used"] = True
        target = ordinary["target"] + [0]
        assert target == [59, 0, -531, 109, 1113, -318, -396, 0]
        assert list(map(Fraction, selected_leaf["full_target"])) == target
        rebuilt_leaf = {
            "inherited_projection_identity": identity, "joint_leaf_index": 2,
            "field_class_index_by_factor": [2], "allowed_deletion_index": allowed,
            "full_column_by_allowed_index": columns, "full_target": target,
            "h_descending_by_allowed_index": h_values,
            "norm_factor_descending": [1, -23, 114],
            "representative_deletion_index": 6,
            "beta_ascending_by_allowed_index": beta,
            "norm_by_allowed_index": list(map(str, norms)), "positive_norm_row_scale": 4,
            "full_ordinary_rows_and_norm_row_reconstructed": True,
        }
        multiplier = [0, 0, 0, 1, 0, 1, 0, 1]
        column_sum = [column[3] + column[5] + column[7] for column in columns]
        target_sum = target[3] + target[5] + target[7]
        assert column_sum == [0, -10, -40, -8, 34, 24, -24, -16, -54, 30, -22, 112, -76, 102, -156, 224]
        assert all(value % 2 == 0 for value in column_sum)
        assert target_sum == -209 and target_sum % 2 == 1
        parity = {
            "modulus": 2, "row_multiplier": multiplier, "column_product": column_sum,
            "target_product": target_sum, "column_residue": [value % 2 for value in column_sum],
            "target_residue": target_sum % 2, "no_integer_solution": True,
        }
        positive = [index for index, value in zip(allowed, diagonals) if value > 0]
        assert positive == [21, 22, 82, 330, 381]
        assert diagonals == [0, 0, 256, 256, 0, 256, 0, 0, 0, 0, 256, 256, 0, 0, 0, 0]
        support_size = Fraction(derivative, 256)
        assert support_size == 9 and 13 > support_size - 1
        support = {
            "eigenvalue": 13, "minimal_derivative_at_eigenvalue": derivative,
            "unnormalized_diagonal_by_allowed_index": diagonals,
            "projector_diagonal_by_allowed_index": [str(Fraction(value, derivative)) for value in diagonals],
            "projector_trace": 1, "positive_deletion_index": positive,
            "positive_projector_diagonal": "1/9", "forced_actual_support_count": int(support_size),
            "principal_seidel_absolute_row_sum_bound": int(support_size - 1),
            "eigenvalue_exceeds_row_sum_bound": True,
            "applies_only_after_new_leaf_restriction": True,
        }
        expected = {
            "scope": "Only source 1042's unique B26 rationally feasible leaf; inherited coverage is read, not mathematically replayed",
            "batch": "B27", "source_id": 1042,
            "selected_source_id": [1042], "completed_source_id": [1042],
            "excluded_source_id": [1042], "pending_source_id": [],
            "budget_whole_process_cpu_seconds": 1,
            "working_cpu_deadline_seconds_including_import": 0.75,
            "complete": True, "excluded": True, "failure": None,
            "new_scalar_checks_only": True, "linear_programs_run": False,
            "enumeration_run": False, "classification_run": False,
            "old_mathematical_certificates_replayed": False,
            "producer_or_helper_imported": False,
            "input_sha256": FROZEN_INPUT,
            "completed_stage": [
                "frozen sole-leaf scope and original record bound",
                "raw spectrum, 16 norm values, full matrix, parity, and support certificates",
            ],
            "inherited_coverage": coverage, "original_spectrum": spectrum,
            "leaf": rebuilt_leaf, "parity_certificate": parity, "support_certificate": support,
            "producer_sha256": APPROVED_PRODUCER_SHA256,
            "elapsed_cpu_seconds_including_import_before_output": certificate["elapsed_cpu_seconds_including_import_before_output"],
        }
        assert certificate == expected, "producer output differs from complete independent reconstruction"
        result["inherited_coverage"] = coverage
        result["leaf_identity"] = {
            "inherited_projection_identity": identity, "joint_leaf_index": 2,
            "field_class_index_by_factor": [2], "allowed_deletion_index": allowed,
        }
        result["full_matrix_entry_count_checked"] = 128
        result["norm_value_count_checked"] = 16
        result["raw_h_polynomial_count_checked"] = 16
        result["projector_diagonal_count_checked"] = 16
        result["all_producer_output_fields_checked"] = True
        result["parity_certificate"] = parity
        result["support_certificate"] = support
        result["completed_stage"].append("all emitted fields independently rebuilt from ordinary data and frozen leaf")
        tick()
        result["complete"] = result["excluded"] = True
        result["completed_source_id"] = result["excluded_source_id"] = [1042]
        result["pending_source_id"] = []
        result["audit"] = "pass"
    except Exception as error:
        result["complete"] = result["excluded"] = False
        result["completed_source_id"] = result["excluded_source_id"] = []
        result["pending_source_id"] = [1042]
        result["audit"] = "fail"
        result["failure"] = type(error).__name__ + ": " + str(error)
    finally:
        result["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        result["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
        with output.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
        print(json.dumps({"complete": result["complete"], "audit": result["audit"],
                          "failure": result["failure"], "cpu_seconds_after_output": time.process_time()}))
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_handler)
    if not result["complete"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
