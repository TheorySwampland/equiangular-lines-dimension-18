"""One bounded exact trace-frame pass over all 37 mixed field survivors.

Every one of the 44 feasible field leaves keeps its complete inherited
projection and norm identity. No field square decision is performed.
"""

import resource
import signal
import time

CPU_LIMIT = 10.0
WORK_CPU_LIMIT = 9.2  # Reserve time for the fail-safe checkpoint and shutdown.
resource.setrlimit(resource.RLIMIT_CPU, (10, 10))


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


signal.signal(signal.SIGPROF, expire)

import hashlib
import json
from fractions import Fraction
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = Path(__file__).with_suffix(".json")
assert not OUTPUT.exists(), "Frozen producer output cannot be overwritten"
EXPECTED = {
    "spectral_number_field_squareclass_extension.json": "90bbe2ae55b8857d9165b9a106ff7591ccaf7ce2522876e1bc2e472ab1a0aca8",
    "spectral_number_field_squareclass_extension.py": "e6393d38be2a7eb2dc68cc532c4fe5998efc84f6163593fc4d5676fb13a67cb2",
    "spectral_number_field_squareclass_extension_audit.json": "ebc340e01316762da2a065ada7d831d737c31ec34927139f2d1066c2e2443ae5",
    "spectral_number_field_squareclass_extension_audit.py": "1188823b4340fa0a1388f5454ad2dfcc13100e7b8a5f60f90a0dcfe29ee3d46d",
    "spectral_number_field_projection_frame_audit.json": "3aa5acfb600da8d740b5bf37764c9242260edeb30f564a4ab08cde7e16755e63",
    "spectral_number_field_projection_frame_audit.py": "516643200c74ff435c59fc35139c0e334081be7119aebcfc839b7d4ca54f408f",
    "upper_spectrum.py": "b8575a3cdfb3ca2dd29057fe928b4c78cfd12265f7c648f57d42c8214dae03c4",
}
result = {
    "scope": "All 37 frozen mixed-factor field survivors, all 44 feasible field leaves, 631 union types and 710 leaf-weighted types",
    "assessment_complete": False, "independent_audit_complete": False,
    "selected_source_id": [], "candidate": [], "active_source_id": None,
    "active_leaf_identity": None, "input_sha256": {},
    "budget_whole_process_cpu_seconds": CPU_LIMIT,
    "working_cpu_deadline_seconds_including_import": WORK_CPU_LIMIT,
    "budget_reserve_for_output_and_shutdown_seconds": CPU_LIMIT - WORK_CPU_LIMIT,
    "single_core_thread_environment_required": True,
    "new_number_field_square_decisions_run": False,
    "number_field_factorization_run": False,
    "uses_parent_union_as_lp_domain": False,
    "combines_alternative_leaves": False,
    "support_moment_intervals_added_to_lp": False,
    "necessary_condition": "sum_i n_i beta_i beta_i^T = trace_form_inverse; trace_form[a,b] = Tr(h_r/m-prime(theta)*theta^(a+b))",
    "global_exclusion_count_scope": "Only this 37-parent scope; canonical overlap with other exclusion routes requires separate deduplication",
    "limitation": "Completed producer certificates need the separate independent audit; pending parents are never excluded",
}
raw = {}


def read(name, expected):
    if name not in raw:
        raw[name] = (WORK / name).read_bytes()
    assert hashlib.sha256(raw[name]).hexdigest() == expected, name
    assert result["input_sha256"].get(name, expected) == expected, name
    result["input_sha256"][name] = expected
    return raw[name]


def vector_record(values):
    return [str(value) for value in values]


def matrix_record(matrix):
    return [vector_record(row) for row in matrix.rows()]


def integer_horner(descending):
    """Rebuild 2^(deg(m)-1) Q((x-11)/2), without rational substitution."""
    poly = [descending[0]]
    for j, coefficient in enumerate(descending[1:], 1):
        step = [0] * (len(poly) + 1)
        for k, value in enumerate(poly):
            step[k] -= 11 * value
            step[k + 1] += value
        step[0] += 2 ** j * coefficient
        poly = step
    assert all(type(value) is int for value in poly)
    return poly


def check_primal(configuration, allowed, columns, target):
    witness = [(index, Fraction(value)) for index, value in configuration["witness"]]
    assert len({index for index, value in witness}) == len(witness)
    assert all(index in allowed and value > 0 for index, value in witness)
    mapping = dict(zip(allowed, columns))
    assert all(sum(value * mapping[index][a] for index, value in witness) == v
               for a, v in enumerate(target))


def run():
    for name, expected in EXPECTED.items():
        read(name, expected)
    field = json.loads(raw["spectral_number_field_squareclass_extension.json"])
    audit = json.loads(raw["spectral_number_field_squareclass_extension_audit.json"])
    frame_audit = json.loads(raw["spectral_number_field_projection_frame_audit.json"])
    assert field["assessment_complete"] and audit["audit_complete"] and frame_audit["audit_complete"]
    assert field["active_source_id"] is audit["active_source_id"] is None
    assert field["pending_source_id"] == []
    assert field["producer_sha256"] == EXPECTED["spectral_number_field_squareclass_extension.py"]
    assert audit["auditor_sha256"] == EXPECTED["spectral_number_field_squareclass_extension_audit.py"]
    assert frame_audit["auditor_sha256"] == EXPECTED["spectral_number_field_projection_frame_audit.py"]
    for manifest in (field["input_sha256"], audit["verified_input_sha256"]):
        for name, expected in manifest.items():
            read(name, expected)
    selected = field["retained_source_id"]
    assert selected == sorted(set(selected)) == audit["retained_source_id"] and len(selected) == 37
    result["selected_source_id"] = selected
    parents = [parent for parent in field["candidate"] if parent["source_id"] in selected]
    assert sorted(parent["source_id"] for parent in parents) == selected
    old_rows = {row["source_id"]: row for row in audit["candidate"]}
    meta = {row["source_id"]: row for row in json.loads(raw["spectral_resultant_squareclass_profile.json"])["candidate"]}
    all_leaves = [(parent, branch, sub) for parent in parents for branch in parent["branch"]
                  for sub in branch["subbranch"] if sub["configuration"]["status"] == "rationally feasible"]
    assert len(all_leaves) == 44
    assert sum(len(parent["retained_union_deletion_index"]) for parent in parents) == 631
    assert sum(len(sub["allowed_deletion_index"]) for parent, branch, sub in all_leaves) == 710

    # The import is inside the timer and exception handler; startup failure is partial.
    from sage.all import Matrix, NumberField, PolynomialRing, QQ, lcm
    from upper_spectrum import phase_one
    ring = PolynomialRing(QQ, "x")
    for parent in parents:
        sid = parent["source_id"]
        result["active_source_id"] = sid
        inherited_audit = old_rows[sid]
        assert parent["complete"] and inherited_audit["audit_complete"]
        assert parent["excluded"] is inherited_audit["excluded"] is False
        ordinary = json.loads(read(parent["ordinary_record_file"], parent["ordinary_record_sha256"]))
        wrapper = json.loads(read(parent["old_norm_record_file"], parent["old_norm_record_sha256"]))
        old = wrapper["candidate"]
        assert wrapper["complete"] and old["complete"] and ordinary["complete"]
        assert sid == wrapper["source_id"] == old["source_id"]
        assert parent["minimal_polynomial_descending"] == old["minimal_polynomial_descending"] == meta[sid]["minimal_polynomial_descending"]
        assert len(old["factor_profile"]) == 1
        factor = old["factor_profile"][0]["factor"]
        assert factor in meta[sid]["factor"] and factor["simple"] and factor["multiplicity"] == 1
        assert factor["polynomial_descending"] == parent["factor_polynomial_descending"]
        m = ring(old["minimal_polynomial_descending"][::-1])
        q = ring(parent["factor_polynomial_descending"][::-1])
        d, e = int(q.degree()), int(m.degree())
        assert d == parent["factor_degree"] == inherited_audit["factor_degree"] == factor["degree"]
        assert e == old["distinct_eigenvalue_count"] == ordinary["distinct_eigenvalue_count"]
        assert m % q == 0 and m.derivative() % q != 0
        target_ordinary = [Fraction(value) for value in ordinary["target"]]
        assert target_ordinary == list(map(Fraction, inherited_audit["rebuilt_full_target_descending"]))
        assert len(target_ordinary) == e and target_ordinary[0] == 59
        domain = NumberField(q, "theta", check=False)
        theta = domain.gen()
        expected_leaves = []
        assert len(parent["branch"]) == len(inherited_audit["branch"])
        for branch, audited_branch in zip(parent["branch"], inherited_audit["branch"]):
            assert branch["norm_joint_class_index"] == audited_branch["norm_joint_class_index"]
            assert branch["inherited_projection_identity"] == audited_branch["inherited_projection_identity"]
            assert audited_branch["full_projection_source_and_support_case_binding_verified"]
            assert audited_branch["complete_class_coverage_verified"]
            assert not branch["conservative_whole_leaf_fallback"]
            assert not branch["zero_deletion_index"] and branch["number_field_partition_certified"]
            assert len(branch["subbranch"]) == len(audited_branch["subbranch"])
            for sub, audited_sub in zip(branch["subbranch"], audited_branch["subbranch"]):
                assert sub["number_field_class_index"] == audited_sub["number_field_class_index"]
                assert sub["allowed_deletion_index"] == audited_sub["allowed_deletion_index"]
                assert sub["configuration"]["status"] == audited_sub["status"]
                if audited_sub["status"] == "rationally feasible":
                    expected_leaves.append((branch, sub))
                else:
                    assert audited_sub["status"] == "infeasible"
        assert expected_leaves
        union = sorted({i for branch, sub in expected_leaves for i in sub["allowed_deletion_index"]})
        assert union == parent["retained_union_deletion_index"] == inherited_audit["retained_union_deletion_index"]
        deck = ordinary["deck"]
        assert all(len(column) == e and all(type(value) is int for value in column) for column in deck)
        h = {i: ring(integer_horner(deck[i]))(theta) for i in union}
        assert all(h.values())
        output_leaves = []
        for branch, sub in expected_leaves:
            allowed = sub["allowed_deletion_index"]
            k = sub["number_field_class_index"]
            result["active_leaf_identity"] = {"norm_joint_class_index": branch["norm_joint_class_index"],
                                              "number_field_class_index": k,
                                              "inherited_projection_identity": branch["inherited_projection_identity"]}
            assert allowed == sorted(set(allowed)) and allowed
            group = branch["permitted_class_block"][k]
            r = group["representative_deletion_index"]
            assert group["positive_deletion_index"] == allowed and r in allowed
            check_primal(sub["configuration"], allowed, [deck[i] for i in allowed], target_ordinary)
            beta = {r: domain(1)}
            for i in allowed:
                if i == r:
                    continue
                proofs = [c for c in branch["comparison"] if c["deletion_index"] == i
                          and c["representative_deletion_index"] == r and c["is_square_in_number_field"]]
                assert len(proofs) == 1 and proofs[0]["independent_certificate_available"]
                proof = proofs[0]
                coefficients = [QQ(a) / QQ(b) for a, b in proof["square_root_ascending_rational_coefficient"]]
                ratio = domain(ring([QQ(a) / QQ(b) for a, b in proof["ratio_ascending_rational_coefficient"]]))
                assert len(coefficients) == d
                beta[i] = domain(ring(coefficients))
                assert beta[i] ** 2 == ratio and h[r] * ratio == h[i]
            assert all(h[r] * beta[i] ** 2 == h[i] for i in allowed)
            weight = h[r] / m.derivative()(theta)
            moments = [QQ((weight * theta ** j).trace()) for j in range(2 * d - 1)]
            trace_form = Matrix(QQ, d, d, lambda a, b: moments[a + b])
            assert all(trace_form[:j, :j].det() > 0 for j in range(1, d + 1))
            inverse = trace_form.inverse()
            assert trace_form * inverse == Matrix(QQ, d, d, lambda a, b: int(a == b))
            b = {i: [QQ(beta[i][j]) for j in range(d)] for i in allowed}
            coordinates = [(a, c) for a in range(d) for c in range(a, d)]
            scales = [int(lcm([inverse[a, c].denominator()] +
                              [(b[i][a] * b[i][c]).denominator() for i in allowed]))
                      for a, c in coordinates]
            frame_columns = [[int(scale * b[i][a] * b[i][c])
                              for (a, c), scale in zip(coordinates, scales)] for i in allowed]
            frame_target = [int(scale * inverse[a, c]) for (a, c), scale in zip(coordinates, scales)]
            target = target_ordinary + list(map(Fraction, frame_target))
            columns = [list(deck[i]) + extra for i, extra in zip(allowed, frame_columns)]
            assert all(target[j] == 59 * column[j] for column in columns for j in range(3))
            configuration = phase_one(columns, target)
            if configuration["status"] == "rationally feasible":
                configuration["witness"] = [[allowed[j], str(value)] for j, value in configuration["witness"]]
                check_primal(configuration, allowed, columns, target)
            else:
                assert configuration["status"] == "infeasible"
                dual = configuration["certificate"]
                assert len(dual) == len(target) and all(type(value) is int for value in dual)
                assert all(sum(a * b for a, b in zip(dual, column)) >= 0 for column in columns)
                margin = sum(a * b for a, b in zip(dual, target))
                assert margin < 0 and margin == Fraction(configuration["margin"])
            output_leaves.append({"norm_joint_class_index": branch["norm_joint_class_index"],
                "inherited_projection_identity": branch["inherited_projection_identity"],
                "number_field_class_index": k, "allowed_deletion_index": allowed,
                "representative_deletion_index": r, "beta_ascending": {str(i): vector_record(b[i]) for i in allowed},
                "trace_form": matrix_record(trace_form), "trace_form_inverse": matrix_record(inverse),
                "frame_upper_triangle_coordinate": coordinates, "frame_row_scale": scales,
                "frame_column_by_allowed_index": frame_columns, "frame_target": frame_target,
                "configuration": configuration})
        assert len(output_leaves) == len(expected_leaves)
        retained_union = sorted({i for leaf in output_leaves if leaf["configuration"]["status"] == "rationally feasible"
                                 for i in leaf["allowed_deletion_index"]})
        excluded = not retained_union
        result["candidate"].append({"source_id": sid, "complete": True,
            "ordinary_record_file": parent["ordinary_record_file"], "ordinary_record_sha256": parent["ordinary_record_sha256"],
            "old_norm_record_file": parent["old_norm_record_file"], "old_norm_record_sha256": parent["old_norm_record_sha256"],
            "minimal_polynomial_descending": parent["minimal_polynomial_descending"],
            "factor_polynomial_descending": parent["factor_polynomial_descending"], "factor_degree": d,
            "before_frame_union_deletion_index": union, "retained_union_deletion_index": retained_union,
            "branch": output_leaves, "excluded": excluded})
        result["active_leaf_identity"] = None
        print(json.dumps({"source_id": sid, "excluded": excluded, "leaf_count": len(output_leaves)}), flush=True)
    result["assessment_complete"] = True
    result["active_source_id"] = result["active_leaf_identity"] = None


signal.setitimer(signal.ITIMER_PROF, max(0.001, WORK_CPU_LIMIT - time.process_time()))
try:
    run()
except BudgetExpired:
    result["interrupted_reason"] = "Working CPU deadline reached; remaining whole-process budget reserved for checkpoint and shutdown"
except Exception as error:
    result["failure"] = {"type": type(error).__name__, "message": str(error)}
finally:
    signal.setitimer(signal.ITIMER_PROF, 0)

result["completed_source_id"] = [row["source_id"] for row in result["candidate"]]
result["pending_source_id"] = sorted(set(result["selected_source_id"]) - set(result["completed_source_id"]))
result["excluded_source_id"] = [row["source_id"] for row in result["candidate"] if row["excluded"]]
result["retained_source_id"] = [row["source_id"] for row in result["candidate"] if not row["excluded"]]
result["completed_frame_leaf_count"] = sum(len(row["branch"]) for row in result["candidate"])
result["completed_input_union_type_count"] = sum(len(row["before_frame_union_deletion_index"]) for row in result["candidate"])
result["completed_input_leaf_weighted_type_count"] = sum(len(leaf["allowed_deletion_index"]) for row in result["candidate"] for leaf in row["branch"])
result["farkas_certificate_count"] = sum(leaf["configuration"]["status"] == "infeasible" for row in result["candidate"] for leaf in row["branch"])
result["rational_witness_count"] = sum(leaf["configuration"]["status"] == "rationally feasible" for row in result["candidate"] for leaf in row["branch"])
result["retained_union_type_count"] = sum(len(row["retained_union_deletion_index"]) for row in result["candidate"])
result["retained_leaf_weighted_type_count"] = sum(len(leaf["allowed_deletion_index"]) for row in result["candidate"] for leaf in row["branch"] if leaf["configuration"]["status"] == "rationally feasible")
result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
result["phase_one_solver_sha256"] = hashlib.sha256((WORK / "upper_spectrum.py").read_bytes()).hexdigest()
result["elapsed_process_cpu_seconds_before_output"] = time.process_time()
OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({"assessment_complete": result["assessment_complete"], "excluded": result["excluded_source_id"],
                  "retained": result["retained_source_id"], "pending": result["pending_source_id"],
                  "cpu_seconds_before_output": result["elapsed_process_cpu_seconds_before_output"],
                  "failure": result.get("failure")}))
