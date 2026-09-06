"""Bounded exact trace-form frame test on the 19 B19 field survivors.

The new equations use the whole irreducible spectral projector. They are
stacked with the complete ordinary deletion target, separately for each class.
"""

import resource
import signal
import time


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


signal.signal(signal.SIGPROF, expire)
used = resource.getrusage(resource.RUSAGE_SELF)
signal.setitimer(signal.ITIMER_PROF, max(0.01, 10 - used.ru_utime - used.ru_stime))

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from sage.all import Matrix, NumberField, PolynomialRing, QQ, lcm
from upper_spectrum import phase_one


WORK = Path(__file__).resolve().parent
OUTPUT = WORK / "spectral_number_field_projection_frame.json"
assert not OUTPUT.exists(), "Use a fresh copy for replay"
input_hash = {}


def read(name, expected=None):
    raw = (WORK / name).read_bytes()
    value = hashlib.sha256(raw).hexdigest()
    assert expected is None or value == expected, name
    input_hash[name] = value
    return json.loads(raw)


def vector_record(values):
    return [str(value) for value in values]


def matrix_record(matrix):
    return [vector_record(row) for row in matrix.rows()]


field = read("spectral_number_field_squareclass_screen.json",
             "d48d591fb9504d5559689b48e733624f40d2d3be566bd6a2c1f45d2f2cdb2ce3")
audit = read("spectral_number_field_squareclass_screen_audit.json",
             "6a75309beffd73b095daadc218515843e01a31f635f44cfccc838acc9220a311")
assert field["assessment_complete"] and audit["audit_complete"]
scope = set(field["retained_source_id"])
assert scope == set(audit["retained_source_id"]) and len(scope) == 19
audit_rows = {row["source_id"]: row for row in audit["candidate"]}
ring = PolynomialRing(QQ, "x")
x = ring.gen()
result = {"scope": "All 19 B19 field survivors and their 20 complete feasible field branches",
          "assessment_complete": False, "independent_audit_complete": False,
          "selected_source_id": sorted(scope), "candidate": [], "active_source_id": None,
          "budget_process_cpu_seconds": 10, "new_number_field_square_decisions_run": False,
          "necessary_condition": "sum_i n_i beta_i beta_i^T = trace_form_inverse",
          "limitation": "Producer output needs independent certificate audit before canonical exclusion"}

try:
    for parent in field["candidate"]:
        sid = parent["source_id"]
        if sid not in scope:
            continue
        result["active_source_id"] = sid
        ordinary = read(parent["ordinary_record_file"], parent["ordinary_record_sha256"])
        old = read(parent["old_norm_record_file"], parent["old_norm_record_sha256"])["candidate"]
        m = ring(list(reversed(old["minimal_polynomial_descending"])))
        q = ring(list(reversed(parent["factor_polynomial_descending"])))
        d, e = int(q.degree()), int(m.degree())
        assert m % q == 0 and m.derivative() % q != 0
        domain = NumberField(q, "theta", check=False)
        theta = domain.gen()
        h = {i: 2 ** (e - 1) * ring(list(reversed(ordinary["deck"][i])))((x - 11) / 2)
             for i in parent["retained_union_deletion_index"]}
        assert all(all(c.denominator() == 1 for c in p) for p in h.values())
        output_branches = []
        for branch in parent["branch"]:
            for sub in branch["subbranch"]:
                if sub["configuration"]["status"] != "rationally feasible":
                    continue
                allowed = sub["allowed_deletion_index"]
                k = sub["number_field_class_index"]
                group = branch["permitted_class_block"][k]
                r = group["representative_deletion_index"]
                assert not branch["conservative_whole_branch_fallback"]
                assert not branch["zero_deletion_index"]
                assert sorted(group["positive_deletion_index"]) == allowed and r in allowed
                beta = {r: domain(1)}
                for i in allowed:
                    if i == r:
                        continue
                    proofs = [c for c in branch["comparison"] if c["deletion_index"] == i
                              and c["representative_deletion_index"] == r and c["is_square_in_number_field"]]
                    assert len(proofs) == 1
                    coefficients = [QQ(a) / QQ(b) for a, b in proofs[0]["square_root_ascending_rational_coefficient"]]
                    beta[i] = domain(ring(coefficients))
                hr = h[r](theta)
                assert hr and all(hr * beta[i] ** 2 == h[i](theta) for i in allowed)
                weight = hr / m.derivative()(theta)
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
                target = [Fraction(value) for value in ordinary["target"]] + list(map(Fraction, frame_target))
                columns = [list(ordinary["deck"][i]) + extra for i, extra in zip(allowed, frame_columns)]
                # The inherited solver omits only the two universal redundant moments.
                assert all(target[j] == 59 * column[j] for column in columns for j in range(3))
                configuration = phase_one(columns, target)
                if configuration["status"] == "rationally feasible":
                    witness = [(j, Fraction(value)) for j, value in configuration["witness"]]
                    assert all(value > 0 for j, value in witness)
                    assert all(sum(value * columns[j][a] for j, value in witness) == v for a, v in enumerate(target))
                    configuration["witness"] = [[allowed[j], str(value)] for j, value in witness]
                else:
                    dual = configuration["certificate"]
                    assert all(sum(a * b for a, b in zip(dual, column)) >= 0 for column in columns)
                    assert sum(a * b for a, b in zip(dual, target)) < 0
                output_branches.append({"old_joint_class_index": branch["old_joint_class_index"],
                    "number_field_class_index": k, "allowed_deletion_index": allowed,
                    "representative_deletion_index": r, "beta_ascending": {str(i): vector_record(b[i]) for i in allowed},
                    "trace_form": matrix_record(trace_form), "trace_form_inverse": matrix_record(inverse),
                    "frame_upper_triangle_coordinate": coordinates, "frame_row_scale": scales,
                    "frame_column_by_allowed_index": frame_columns, "frame_target": frame_target,
                    "configuration": configuration})
        expected = [(b["old_joint_class_index"], s["number_field_class_index"], s["allowed_deletion_index"])
                    for b in audit_rows[sid]["branch"] for s in b["subbranch"] if s["status"] == "rationally feasible"]
        assert expected == [(b["old_joint_class_index"], b["number_field_class_index"], b["allowed_deletion_index"])
                            for b in output_branches]
        excluded = all(b["configuration"]["status"] == "infeasible" for b in output_branches)
        result["candidate"].append({"source_id": sid, "complete": True,
            "ordinary_record_file": parent["ordinary_record_file"], "ordinary_record_sha256": parent["ordinary_record_sha256"],
            "minimal_polynomial_descending": list(map(int, reversed(m.list()))),
            "factor_polynomial_descending": parent["factor_polynomial_descending"],
            "branch": output_branches, "excluded": excluded})
        print(json.dumps({"source_id": sid, "excluded": excluded, "branch_count": len(output_branches)}), flush=True)
    result["assessment_complete"] = True
    result["active_source_id"] = None
except BudgetExpired:
    result["interrupted_reason"] = "Ten process CPU seconds, including imports"

signal.setitimer(signal.ITIMER_PROF, 0)
result["completed_source_id"] = [row["source_id"] for row in result["candidate"]]
result["pending_source_id"] = sorted(scope - set(result["completed_source_id"]))
result["excluded_source_id"] = [row["source_id"] for row in result["candidate"] if row["excluded"]]
result["retained_source_id"] = [row["source_id"] for row in result["candidate"] if not row["excluded"]]
result["input_sha256"] = input_hash
result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
result["phase_one_solver_sha256"] = hashlib.sha256((WORK / "upper_spectrum.py").read_bytes()).hexdigest()
usage = resource.getrusage(resource.RUSAGE_SELF)
result["elapsed_process_cpu_seconds_before_output"] = usage.ru_utime + usage.ru_stime
OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({"assessment_complete": result["assessment_complete"], "excluded": result["excluded_source_id"],
                  "pending": result["pending_source_id"], "cpu_seconds": result["elapsed_process_cpu_seconds_before_output"]}))
