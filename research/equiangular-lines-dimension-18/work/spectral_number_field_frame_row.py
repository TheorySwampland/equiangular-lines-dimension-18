"""One bounded exact row-sum screen for the two source-69 frame branches."""

import resource
import signal


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired("Five process CPU seconds including imports")


signal.signal(signal.SIGPROF, expire)
usage = resource.getrusage(resource.RUSAGE_SELF)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 5 - usage.ru_utime - usage.ru_stime))

import hashlib
import json
from fractions import Fraction as F
from itertools import product
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = WORK / "spectral_number_field_frame_row.json"
assert not OUTPUT.exists(), "A production replay requires a fresh output path"
input_hash = {}


def read(name, expected=None):
    raw = (WORK / name).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert expected is None or digest == expected, name
    input_hash[name] = digest
    return json.loads(raw)


def records(matrix):
    return [[str(x) for x in row] for row in matrix]


def rref(matrix, variable_count):
    out = [[F(x) for x in row] for row in matrix]
    pivots = []
    for col in range(variable_count):
        found = next((j for j in range(len(pivots), len(out)) if out[j][col]), None)
        if found is None:
            continue
        row = len(pivots)
        out[row], out[found] = out[found], out[row]
        divisor = out[row][col]
        out[row] = [x / divisor for x in out[row]]
        for j in range(len(out)):
            if j != row and out[j][col]:
                multiplier = out[j][col]
                out[j] = [x - multiplier * y for x, y in zip(out[j], out[row])]
        pivots.append(col)
    return out, pivots


def multiply(left, right):
    result = [F(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return result


def theta_times(beta, q_descending):
    degree = len(beta)
    answer = [F(0)] + list(beta[:-1])
    for j, coefficient in enumerate(reversed(q_descending[1:])):
        answer[j] -= beta[-1] * coefficient
    assert len(answer) == degree
    return answer


frame = read("spectral_number_field_projection_frame.json",
             "fde2b4a773f4af64beb61f9f6a1638db74a005ece88416449ca23e91441f1bff")
audit = read("spectral_number_field_projection_frame_audit.json",
             "3aa5acfb600da8d740b5bf37764c9242260edeb30f564a4ab08cde7e16755e63")
assert frame["assessment_complete"] and audit["audit_complete"]
parent = next(p for p in frame["candidate"] if p["source_id"] == 69)
prior_audit = next(p for p in audit["candidate"] if p["source_id"] == 69)
assert parent["complete"] and prior_audit["audit_complete"]
ordinary = read(parent["ordinary_record_file"], parent["ordinary_record_sha256"])
q = parent["factor_polynomial_descending"]
assert q == [1, -30, 279, -818]
minimal = list(map(F, reversed(q)))
for linear in ([5, 1], [-11, 1], [-13, 1]):
    minimal = multiply(minimal, linear)
assert minimal == list(reversed(parent["minimal_polynomial_descending"]))
# t=(x-11)/2; the frozen residual F has degree 17.
residual = [F(0)] * 9 + [F(-12), F(-9), F(3), F(2)]
for _ in range(5):
    residual = multiply(residual, [-1, 1])
assert residual == list(reversed(ordinary["F_coefficient"]))
assert ordinary["eleven_multiplicity"] == 10
result = {
    "assessment_complete": False,
    "independent_audit_complete": False,
    "source_id": 69,
    "scope": "Both complete source-69 field/frame branches only",
    "budget_process_cpu_seconds_including_import": 5,
    "single_process_single_core": True,
    "graph_search_run": False,
    "new_square_decision_or_factorization_run": False,
    "minimal_polynomial_identity_verified": True,
    "residual_factorization_identity_verified": True,
    "characteristic_factor_multiplicity": {"x+5": 41, "x-11": 10, "x-13": 5, "q": 1},
    "factor_polynomial_descending": q,
    "branch": [],
}

for branch_index, (branch, checked) in enumerate(zip(parent["branch"], prior_audit["branch"])):
    allowed = branch["allowed_deletion_index"]
    assert allowed == checked["allowed_deletion_index"]
    beta = [list(map(F, branch["beta_ascending"][str(i)])) for i in allowed]
    k, d = len(allowed), len(beta[0])
    columns = [ordinary["deck"][i] + extra for i, extra in
               zip(allowed, branch["frame_column_by_allowed_index"])]
    target = ordinary["target"] + branch["frame_target"]
    equations = [[column[j] for column in columns] + [target[j]] for j in range(len(target))]
    reduced, pivots = rref(equations, k)
    assert pivots == list(range(k))
    assert all(all(x == 0 for x in row) for row in reduced[k:])
    rational_counts = [reduced[j][-1] for j in range(k)]
    assert all(x.denominator == 1 and x >= 0 for x in rational_counts)
    counts = [int(x) for x in rational_counts]
    assert sum(counts) == 59
    assert all(sum(counts[i] * columns[i][j] for i in range(k)) == target[j]
               for j in range(len(target)))
    frame_matrix = [[column[j] for column in branch["frame_column_by_allowed_index"]]
                    for j in range(len(branch["frame_target"]))]
    _, frame_pivots = rref(frame_matrix, k)
    pivot_type = ([0, 15, 49], [1, 7, 121])[branch_index]
    pivot_index = [allowed.index(i) for i in pivot_type]
    free_index = [j for j in range(k) if j not in pivot_index]
    square = [[beta[j][a] for j in pivot_index] + [F(a == b) for b in range(d)]
              for a in range(d)]
    inverse_rows, field_pivots = rref(square, d)
    assert field_pivots == list(range(d))
    inverse = [row[d:] for row in inverse_rows]
    normalized = [[sum(inverse[a][b] * beta[j][b] for b in range(d))
                   for j in range(k)] for a in range(d)]
    assert [[normalized[a][j] for j in pivot_index] for a in range(d)] == [
        [F(a == b) for b in range(d)] for a in range(d)]
    output = {
        "old_joint_class_index": branch["old_joint_class_index"],
        "number_field_class_index": branch["number_field_class_index"],
        "allowed_deletion_index": allowed,
        "frame_count_rank": len(frame_pivots),
        "ordinary_plus_frame_count_rank": len(pivots),
        "count_affine_dimension": k - len(pivots),
        "count_augmented_rref": records(reduced),
        "unique_count_in_allowed_order": counts,
        "all_ordinary_and_frame_equations_verified": True,
        "row_equation_rank": d,
        "pivot_deletion_index": pivot_type,
        "free_deletion_index": [allowed[i] for i in free_index],
        "normalized_beta_matrix": records(normalized),
        "row": [],
        "absent_deletion_index_not_tested_as_rows": [allowed[j] for j in range(k) if counts[j] == 0],
    }
    for i in range(k):
        if counts[i] == 0:
            continue
        bounds = [n - int(i == j) for j, n in enumerate(counts)]
        field_target = theta_times(beta[i], q)
        normalized_target = [sum(inverse[a][b] * field_target[b] for b in range(d)) for a in range(d)]
        patterns = []
        examined = 0
        for free_value in product(*(range(-bounds[j], bounds[j] + 1, 2) for j in free_index)):
            examined += 1
            row = [F(0)] * k
            for j, value in zip(free_index, free_value):
                row[j] = F(value)
            for a, j in enumerate(pivot_index):
                row[j] = normalized_target[a] - sum(normalized[a][t] * row[t] for t in free_index)
            if any(x.denominator != 1 or abs(x) > bounds[j] or (int(x) - bounds[j]) % 2
                   for j, x in enumerate(row)):
                continue
            integer_row = [int(x) for x in row]
            assert all(sum(integer_row[j] * beta[j][a] for j in range(k)) == field_target[a]
                       for a in range(d))
            patterns.append(integer_row)
        patterns.sort()
        assert len({tuple(row) for row in patterns}) == len(patterns)
        output["row"].append({
            "deletion_index": allowed[i],
            "occurrence_count": counts[i],
            "signed_sum_bound_in_allowed_order": bounds,
            "theta_beta_ascending": [str(x) for x in field_target],
            "normalized_target": [str(x) for x in normalized_target],
            "free_tuple_count_examined": examined,
            "feasible_pattern_count": len(patterns),
            "all_feasible_signed_sum_pattern_in_allowed_order": patterns,
        })
    output["excluded"] = any(not row["feasible_pattern_count"] for row in output["row"])
    output["impossible_present_deletion_index"] = [row["deletion_index"] for row in output["row"]
                                                   if not row["feasible_pattern_count"]]
    output["free_tuple_count_examined"] = sum(row["free_tuple_count_examined"] for row in output["row"])
    result["branch"].append(output)

assert len(result["branch"]) == len(parent["branch"]) == len(prior_audit["branch"]) == 2
result["assessment_complete"] = True
result["source_excluded"] = all(branch["excluded"] for branch in result["branch"])
result["retained_old_joint_class_index"] = [branch["old_joint_class_index"] for branch in result["branch"]
                                          if not branch["excluded"]]
result["free_tuple_count_examined"] = sum(branch["free_tuple_count_examined"] for branch in result["branch"])
assert result["free_tuple_count_examined"] <= 504
result["input_sha256"] = input_hash
result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
usage = resource.getrusage(resource.RUSAGE_SELF)
result["elapsed_process_cpu_seconds_before_output"] = usage.ru_utime + usage.ru_stime
OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
usage = resource.getrusage(resource.RUSAGE_SELF)
assert usage.ru_utime + usage.ru_stime < 5
print(json.dumps({"assessment_complete": result["assessment_complete"],
                  "source_excluded": result["source_excluded"],
                  "branch_pattern_counts": [[row["feasible_pattern_count"] for row in branch["row"]]
                                            for branch in result["branch"]],
                  "free_tuple_count_examined": result["free_tuple_count_examined"],
                  "process_cpu_seconds_after_output": usage.ru_utime + usage.ru_stime}))
