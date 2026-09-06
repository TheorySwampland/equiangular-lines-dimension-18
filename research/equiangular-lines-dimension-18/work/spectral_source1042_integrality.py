"""One-shot scalar certificates for source 1042's frozen sole B26 leaf.

No classifier, LP, enumeration, or earlier mathematical certificate is run.
The one CPU-second budget includes imports and output; work stops at 0.75.
"""

import signal
import time


class BudgetExpired(Exception):
    pass


def expire(signum, frame):
    raise BudgetExpired("whole-process CPU budget exhausted")


def main():
    old_handler = signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 1.0 - time.process_time()))
    import hashlib
    import json
    from fractions import Fraction as F
    from pathlib import Path

    work = Path(__file__).resolve().parent
    output = work / "spectral_source1042_integrality.json"
    assert not output.exists(), "one-shot output already exists"
    inputs = {
        "spectral_deletion_resume_record/129e815f4849c1a1ef24b3285ad957ea56bfe5dc993455d912c9522c9afee78d.json":
            "b1882b180524eca9237f59f3f723d86541eb6efd65f80f21bca29259d8b3a1f6",
        "spectral_quadratic_field_last_frame.json":
            "96d93ac8cd3f81095270807144fd2aa2c107ed454d9831b4a9c422659e115cae",
        "spectral_quadratic_field_last_audit.json":
            "0a228e3115e38489cb8cfc0c078f0a1feafbe04d13e384f8829a3ff1721c4daf",
        "spectral_quadratic_field_last_input.json":
            "0ac1128d56211d955a88587310cdd44eebbc94cb0969304b942c5cc2f532f2dd",
    }
    result = {
        "scope": "Only source 1042's unique B26 rationally feasible leaf; inherited coverage is read, not mathematically replayed",
        "batch": "B27", "source_id": 1042,
        "selected_source_id": [1042], "completed_source_id": [],
        "excluded_source_id": [], "pending_source_id": [1042],
        "budget_whole_process_cpu_seconds": 1,
        "working_cpu_deadline_seconds_including_import": 0.75,
        "complete": False, "excluded": False, "failure": None,
        "new_scalar_checks_only": True, "linear_programs_run": False,
        "enumeration_run": False, "classification_run": False,
        "old_mathematical_certificates_replayed": False,
        "producer_or_helper_imported": False,
        "input_sha256": {}, "completed_stage": [],
    }

    def tick():
        if time.process_time() >= 0.75:
            raise BudgetExpired("work deadline reached; output reserve retained")

    def read(name):
        tick()
        raw = (work / name).read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        assert digest == inputs[name], name
        result["input_sha256"][name] = digest
        value = json.loads(raw)
        tick()
        return value

    def multiply(a, b):
        out = [F(0)] * (len(a) + len(b) - 1)
        for i, x in enumerate(a):
            for j, z in enumerate(b):
                out[i + j] += x * z
        tick()
        return out

    def product(factors):
        out = [F(1)]
        for descending, multiplicity in factors:
            for _ in range(multiplicity):
                out = multiply(out, list(map(F, descending[::-1])))
        return out

    def transformed(descending, scale):
        out = [F(0)]
        for value in descending:
            out = multiply(out, [F(-11, 2), F(1, 2)])
            out[0] += F(value)
        while len(out) > 1 and out[-1] == 0:
            out.pop()
        return [scale * x for x in out]

    def integers(values):
        assert all(F(v).denominator == 1 for v in values)
        return [int(v) for v in values]

    def evaluate(descending, x):
        value = F(0)
        for coefficient in descending:
            value = value * x + F(coefficient)
        return value

    try:
        manifest = read("spectral_quadratic_field_last_input.json")
        assert manifest["manifest_complete"] and manifest["independent_audit_complete"]
        assert manifest["retained_source_id"] == [1042]
        assert manifest["new_excluded_source_id"] == [296, 586, 778]
        for name, digest in inputs.items():
            if name != "spectral_quadratic_field_last_input.json":
                inherited = manifest["frozen_new_artifact_sha256"] | manifest["all_input_sha256"]
                assert inherited[name] == digest
        audit = read("spectral_quadratic_field_last_audit.json")
        assert audit["audit_complete"] and audit["profile_audit_complete"] and audit["frame_audit_complete"]
        assert audit["retained_source_id"] == [1042]
        audited, = [r for r in audit["candidate"] if r["source_id"] == 1042]
        assert audited["frame_audit"] == "pass" and audited["verified_joint_leaf_count"] == 599
        statistic = audited["frame_statistic"]
        assert statistic["rational_witness_count"] == 1 and statistic["farkas_certificate_count"] == 598
        inherited_leaf, = [r for r in audited["verified_leaf_identity"] if r["configuration_status"] == "rationally feasible"]
        assert len(audited["verified_leaf_identity"]) == 599
        assert sum(r["configuration_status"] == "infeasible" for r in audited["verified_leaf_identity"]) == 598
        result["inherited_coverage"] = {
            "frozen_batch": "B26", "verified_leaf_count": 599,
            "previously_excluded_leaf_count": 598, "retained_leaf_count": 1,
            "inherited_leaf": inherited_leaf, "scope_and_complete_flags_verified": True,
            "prior_certificates_mathematically_replayed": False,
        }
        del audit, audited
        frame = read("spectral_quadratic_field_last_frame.json")
        assert frame["complete"] and frame["retained_source_id"] == [1042]
        parent, = [r for r in frame["candidate"] if r["source_id"] == 1042]
        selected = [(b["inherited_projection_identity"], leaf) for b in parent["branch"]
                    for leaf in b["leaf"] if leaf["configuration"]["status"] == "rationally feasible"]
        identity, leaf = selected[0]
        assert len(selected) == 1
        assert identity == inherited_leaf["inherited_projection_identity"]
        assert identity["projection_joint_class_index"] == 0 and identity["inherited_branch_index"] == 0
        assert identity["support_case_index"] == 1 and identity["family"] == "rank_one"
        assert identity["source_file"] == "spectral_rank_one_odd.json"
        assert identity["source_sha256"] == "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e"
        assert leaf["joint_leaf_index"] == inherited_leaf["joint_leaf_index"] == 2
        assert leaf["field_class_index_by_factor"] == inherited_leaf["field_class_index_by_factor"] == [2]
        allowed = [6, 13, 21, 22, 77, 82, 124, 170, 195, 257, 330, 381, 385, 458, 545, 605]
        assert leaf["allowed_deletion_index"] == inherited_leaf["allowed_deletion_index"] == allowed
        ordinary_name = parent["ordinary_record_file"]
        assert parent["ordinary_record_sha256"] == inputs[ordinary_name]
        ordinary = read(ordinary_name)
        assert ordinary["complete"] and ordinary["deck_size"] == len(ordinary["deck"]) == 614
        assert ordinary["eleven_multiplicity"] == 11
        result["completed_stage"].append("frozen sole-leaf scope and original record bound")

        factors = [([1, 5], 41), ([1, -13], 1), ([1, -11], 11),
                   ([1, -23, 114], 1), ([1, -24, 139], 2)]
        chi = product(factors)
        raw_chi = multiply(product([([1, 5], 41)]), transformed(ordinary["F_coefficient"] + [0], 2 ** 17))
        assert chi == raw_chi and len(chi) == 60
        minimal = product([(f, 1) for f, _ in factors])
        assert minimal == transformed(ordinary["squarefree"], 2 ** 7)
        assert integers(minimal[::-1]) == parent["minimal_polynomial_descending"]
        derivative_at_13 = sum(k * minimal[k] * 13 ** (k - 1) for k in range(1, len(minimal)))
        assert derivative_at_13 == 2304
        result["original_spectrum"] = {
            "factor_descending_and_multiplicity": factors,
            "chi_descending": integers(chi[::-1]),
            "minimal_descending": integers(minimal[::-1]),
            "ordinary_F_descending": ordinary["F_coefficient"],
            "ordinary_squarefree_descending": ordinary["squarefree"],
            "normalization": "t=(x-11)/2; chi=(x+5)^41*2^17*t*F(t); m=2^7*squarefree(t)",
            "raw_normalization_verified": True,
        }
        norm_frame, = leaf["factor_frame"]
        assert norm_frame["factor_polynomial_descending"] == [1, -23, 114]
        assert norm_frame["representative_deletion_index"] == 6
        assert norm_frame["positive_row_scale"] == 4 and norm_frame["target"] == 0
        norms, columns, h_by_allowed, diagonal = [], [], [], []
        for i in allowed:
            a, b = map(F, norm_frame["beta_ascending"][str(i)])
            value = a * a + 23 * a * b + 114 * b * b
            norms.append(value)
            columns.append(ordinary["deck"][i] + integers([4 * value]))
            h = transformed(ordinary["deck"][i], 2 ** 6)
            h_by_allowed.append(integers(h[::-1]))
            diagonal.append(evaluate(h[::-1], 13))
        assert list(map(str, norms)) == norm_frame["norm_by_allowed_index"]
        assert columns == leaf["full_column_by_allowed_index"]
        target = ordinary["target"] + [0]
        assert list(map(F, target)) == list(map(F, leaf["full_target"]))
        assert target == [59, 0, -531, 109, 1113, -318, -396, 0]
        result["leaf"] = {
            "inherited_projection_identity": identity, "joint_leaf_index": 2,
            "field_class_index_by_factor": [2], "allowed_deletion_index": allowed,
            "full_column_by_allowed_index": columns, "full_target": target,
            "h_descending_by_allowed_index": h_by_allowed,
            "norm_factor_descending": [1, -23, 114],
            "representative_deletion_index": 6,
            "beta_ascending_by_allowed_index": [norm_frame["beta_ascending"][str(i)] for i in allowed],
            "norm_by_allowed_index": list(map(str, norms)), "positive_norm_row_scale": 4,
            "full_ordinary_rows_and_norm_row_reconstructed": True,
        }
        y = [0, 0, 0, 1, 0, 1, 0, 1]
        products = [sum(a * b for a, b in zip(y, column)) for column in columns]
        rhs = sum(a * b for a, b in zip(y, target))
        assert products == [0, -10, -40, -8, 34, 24, -24, -16, -54, 30, -22, 112, -76, 102, -156, 224]
        assert all(value % 2 == 0 for value in products) and rhs == -209 and rhs % 2 == 1
        result["parity_certificate"] = {
            "modulus": 2, "row_multiplier": y, "column_product": products,
            "target_product": rhs, "column_residue": [v % 2 for v in products],
            "target_residue": rhs % 2, "no_integer_solution": True,
        }
        positive = [i for i, value in zip(allowed, diagonal) if value]
        assert positive == [21, 22, 82, 330, 381]
        assert all(value == (256 if i in positive else 0) for i, value in zip(allowed, diagonal))
        projector = [value / derivative_at_13 for value in diagonal]
        support = derivative_at_13 / 256
        assert support == 9 and 13 > support - 1
        result["support_certificate"] = {
            "eigenvalue": 13, "minimal_derivative_at_eigenvalue": int(derivative_at_13),
            "unnormalized_diagonal_by_allowed_index": integers(diagonal),
            "projector_diagonal_by_allowed_index": list(map(str, projector)),
            "projector_trace": 1, "positive_deletion_index": positive,
            "positive_projector_diagonal": "1/9", "forced_actual_support_count": int(support),
            "principal_seidel_absolute_row_sum_bound": int(support - 1),
            "eigenvalue_exceeds_row_sum_bound": True,
            "applies_only_after_new_leaf_restriction": True,
        }
        result["completed_stage"].append("raw spectrum, 16 norm values, full matrix, parity, and support certificates")
        tick()
        result["complete"] = result["excluded"] = True
        result["completed_source_id"] = result["excluded_source_id"] = [1042]
        result["pending_source_id"] = []
    except BudgetExpired as error:
        result["complete"] = result["excluded"] = False
        result["completed_source_id"] = result["excluded_source_id"] = []
        result["pending_source_id"] = [1042]
        result["failure"] = str(error)
    except Exception as error:
        result["complete"] = result["excluded"] = False
        result["completed_source_id"] = result["excluded_source_id"] = []
        result["pending_source_id"] = [1042]
        result["failure"] = type(error).__name__ + ": " + str(error)
    finally:
        result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        result["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
        with output.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
        print(json.dumps({"complete": result["complete"], "excluded": result["excluded"],
                          "failure": result["failure"], "cpu_seconds_after_output": time.process_time()}))
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_handler)
    if not result["complete"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
