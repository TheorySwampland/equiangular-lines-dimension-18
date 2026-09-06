"""Independent exact source69 count and bounded-row audit; one capped run.

The count certificate uses integer elimination with gcd normalization. Row
completeness uses bounded plus-edge counts and 3-by-3 Cramer's rule, rather
than the producer's signed-row RREF. No producer or prior audit is imported.
"""

import signal
import time

CPU_LIMIT = 2.0


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired("The single two-second audit allocation expired")


signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_LIMIT - time.process_time()))

from fractions import Fraction
import ast
import hashlib
from itertools import product
import json
from math import gcd, prod
from pathlib import Path
import resource


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "spectral_number_field_frame_row_audit.json"
EXPECTED_HASH = {
    "spectral_number_field_projection_frame.json":
        "fde2b4a773f4af64beb61f9f6a1638db74a005ece88416449ca23e91441f1bff",
    "spectral_number_field_projection_frame_audit.json":
        "3aa5acfb600da8d740b5bf37764c9242260edeb30f564a4ab08cde7e16755e63",
    "spectral_deletion_resume_record/"
        "f1da0109d779414783d0f02835b4af3b5183a4ae31699ac21d3eb814c129937d.json":
        "7c83c7a5409ce30ad3c246f6aa66e2766b1f79ec0e82b5e4544d8a0a145ce868",
}
HASH = {}


def read_json(name):
    raw = (ROOT / name).read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    if name in EXPECTED_HASH:
        assert actual == EXPECTED_HASH[name], (name, actual)
    HASH[name] = actual
    return json.loads(raw)


def convolution(left, right):
    out = [Fraction(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            out[i + j] += a * b
    return out


def substitute_affine(descending, constant, linear):
    out = [Fraction(0)]
    for coefficient in descending:
        out = convolution(out, [constant, linear])
        out[0] += Fraction(coefficient)
        while len(out) > 1 and out[-1] == 0:
            out.pop()
    return out


def polynomial_remainder(left, right):
    rest = list(map(Fraction, left))
    while rest and rest[-1] == 0:
        rest.pop()
    while rest and len(rest) >= len(right):
        factor = rest[-1] / right[-1]
        offset = len(rest) - len(right)
        for j, value in enumerate(right):
            rest[offset + j] -= factor * value
        while rest and rest[-1] == 0:
            rest.pop()
    return rest


def check_spectrum(record, candidate):
    """Verify the actual spectral factor and its multiplicity from F."""
    q = candidate["factor_polynomial_descending"]
    assert q == [1, -30, 279, -818]
    q_in_t = substitute_affine(q, 11, 2)
    # F(t)=t^9 (t-1)^5 q(2t+11)/4; parent=(t+8)^41 t F(t)/2.
    reconstructed = [x / 4 for x in q_in_t]
    for _ in range(5):
        reconstructed = convolution(reconstructed, [-1, 1])
    reconstructed = [Fraction(0)] * 9 + reconstructed
    assert reconstructed == list(map(Fraction, reversed(record["F_coefficient"])))
    key = hashlib.sha256(json.dumps(record["F_coefficient"],
                                    separators=(",", ":")).encode()).hexdigest()
    assert key == record["spectrum_key"]
    assert record["eleven_multiplicity"] == 10
    assert record["distinct_eigenvalue_count"] == 6
    qa = list(map(Fraction, reversed(q)))
    for root in (-5, 11, 13):
        assert sum(a * root ** i for i, a in enumerate(qa)) != 0
    left, right = qa, [i * qa[i] for i in range(1, len(qa))]
    while right:
        left, right = right, polynomial_remainder(left, right)
    assert len(left) == 1
    minimal = qa
    for root in (-5, 11, 13):
        minimal = convolution(minimal, [-root, 1])
    assert list(reversed(minimal)) == candidate["minimal_polynomial_descending"]
    squarefree_transformed = substitute_affine(record["squarefree"],
                                              Fraction(-11, 2), Fraction(1, 2))
    assert [x * 64 for x in squarefree_transformed] == minimal
    return {"F_factorization_verified": True, "cubic_squarefree_verified": True,
            "spectral_factor_multiplicity": 1,
            "linear_eigenvalue_multiplicity": [[-5, 41], [11, 10], [13, 5]],
            "degree_and_multiplicity_sum": 59,
            "minimal_polynomial_verified": True,
            "irreducibility": "Inherited from the frozen audited field input"}


def unique_integer_solution(matrix, target):
    """Eliminate all full rows with integer arithmetic, then back-substitute."""
    count = len(matrix[0])
    rows = [list(map(int, row)) + [int(value)]
            for row, value in zip(matrix, target)]
    rank = 0
    pivot_columns = []
    original_row_order = list(range(len(rows)))
    chosen_original_rows = []
    for col in range(count):
        nonzero = next((i for i in range(rank, len(rows)) if rows[i][col]), None)
        if nonzero is None:
            continue
        rows[rank], rows[nonzero] = rows[nonzero], rows[rank]
        original_row_order[rank], original_row_order[nonzero] = (
            original_row_order[nonzero], original_row_order[rank])
        chosen_original_rows.append(original_row_order[rank])
        pivot_columns.append(col)
        for i in range(rank + 1, len(rows)):
            if not rows[i][col]:
                continue
            a, b = rows[rank][col], rows[i][col]
            new = [a * x - b * y for x, y in zip(rows[i], rows[rank])]
            common = 0
            for value in new:
                common = gcd(common, value)
            rows[i] = [x // common for x in new] if common else new
        rank += 1
    inconsistent = any(not any(row[:count]) and row[-1] for row in rows)
    assert not inconsistent
    assert rank == count
    answer = [Fraction(0)] * count
    for row_number in range(rank - 1, -1, -1):
        col = pivot_columns[row_number]
        row = rows[row_number]
        answer[col] = (Fraction(row[-1]) - sum(row[j] * answer[j]
                                              for j in range(col + 1, count))) / row[col]
    assert all(x.denominator == 1 and x >= 0 for x in answer)
    answer = list(map(int, answer))
    assert all(sum(a * x for a, x in zip(row, answer)) == value
               for row, value in zip(matrix, target))
    return answer, {"coefficient_rank": rank, "augmented_rank": rank,
                    "affine_solution_dimension": count - rank,
                    "full_row_count": len(matrix),
                    "independent_original_row_index": chosen_original_rows,
                    "integer_elimination_pivot": [rows[i][j]
                                                   for i, j in enumerate(pivot_columns)]}


def integer_rank(matrix):
    rows = [list(map(int, row)) for row in matrix]
    rank = 0
    for col in range(len(rows[0])):
        pivot = next((i for i in range(rank, len(rows)) if rows[i][col]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        for i in range(rank + 1, len(rows)):
            if rows[i][col]:
                a, b = rows[rank][col], rows[i][col]
                new = [a * x - b * y for x, y in zip(rows[i], rows[rank])]
                common = 0
                for value in new:
                    common = gcd(common, value)
                rows[i] = [x // common for x in new] if common else new
        rank += 1
    return rank


def determinant3(matrix):
    a, b, c = matrix
    return (a[0] * (b[1] * c[2] - b[2] * c[1])
            - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0]))


def all_plus_edge_rows(beta, counts, allowed, pivot_types):
    """Enumerate each finite free-P box and solve pivot P with Cramer's rule."""
    doubled = [[int(2 * x) for x in vector] for vector in beta]
    assert all(Fraction(x, 2) == original
               for vector, original_vector in zip(doubled, beta)
               for x, original in zip(vector, original_vector))
    # D=2B; K=2D=4B; K P=(2 theta beta_i)+D m.
    columns = [[2 * x for x in vector] for vector in doubled]
    pivot = [allowed.index(t) for t in pivot_types]
    free = [j for j in range(len(allowed)) if j not in pivot]
    square = [[columns[j][k] for j in pivot] for k in range(3)]
    denominator = determinant3(square)
    assert denominator
    result = []
    absent = []
    for i, row_type in enumerate(allowed):
        if counts[i] == 0:
            absent.append(row_type)
            continue
        capacity = [n - int(i == j) for j, n in enumerate(counts)]
        a, b, c = doubled[i]
        theta_beta_doubled = [818 * c, a - 279 * c, b + 30 * c]
        target = [theta_beta_doubled[k] + sum(doubled[j][k] * capacity[j]
                                            for j in range(len(allowed)))
                  for k in range(3)]
        patterns = []
        examined = 0
        for values in product(*(range(capacity[j] + 1) for j in free)):
            examined += 1
            remainder = [target[k] - sum(columns[j][k] * value
                                        for j, value in zip(free, values))
                         for k in range(3)]
            plus = [0] * len(allowed)
            for j, value in zip(free, values):
                plus[j] = value
            feasible = True
            for column_number, j in enumerate(pivot):
                replaced = [[remainder[k] if z == column_number else square[k][z]
                             for z in range(3)] for k in range(3)]
                numerator = determinant3(replaced)
                if numerator % denominator or not 0 <= numerator // denominator <= capacity[j]:
                    feasible = False
                    break
                plus[j] = numerator // denominator
            if not feasible:
                continue
            signed = [2 * p - m for p, m in zip(plus, capacity)]
            assert all(abs(r) <= m and (r - m) % 2 == 0
                       for r, m in zip(signed, capacity))
            assert all(sum(doubled[j][k] * signed[j] for j in range(len(allowed)))
                       == theta_beta_doubled[k] for k in range(3))
            patterns.append(signed)
        assert examined == prod(capacity[j] + 1 for j in free)
        assert len({tuple(row) for row in patterns}) == len(patterns)
        result.append({"deletion_index": row_type, "required_vertex_count": counts[i],
                       "capacity_in_allowed_order": capacity,
                       "theta_beta_ascending": [str(Fraction(x, 2))
                                                for x in theta_beta_doubled],
                       "free_plus_edge_tuple_count": examined,
                       "pattern_count": len(patterns),
                       "pattern": sorted(patterns)})
    return {"pivot_deletion_index": pivot_types,
            "free_deletion_index": [allowed[j] for j in free],
            "pivot_determinant_for_4_beta": denominator,
            "absent_type_not_required_as_row": absent,
            "row": result}


def audit_branch(branch, frozen_audit_branch, ordinary):
    allowed = branch["allowed_deletion_index"]
    assert allowed == frozen_audit_branch["allowed_deletion_index"]
    beta = [list(map(Fraction, branch["beta_ascending"][str(i)])) for i in allowed]
    coordinates = [(i, j) for i in range(3) for j in range(i, 3)]
    assert branch["frame_upper_triangle_coordinate"] == list(map(list, coordinates))
    scales = branch["frame_row_scale"]
    trace = [list(map(Fraction, row)) for row in branch["trace_form"]]
    inverse = [list(map(Fraction, row)) for row in branch["trace_form_inverse"]]
    assert all(sum(trace[i][k] * inverse[k][j] for k in range(3)) == int(i == j)
               for i in range(3) for j in range(3))
    frame_columns = [[vector[a] * vector[b] * scale
                      for (a, b), scale in zip(coordinates, scales)] for vector in beta]
    frame_target = [inverse[a][b] * scale
                    for (a, b), scale in zip(coordinates, scales)]
    assert frame_columns == branch["frame_column_by_allowed_index"]
    assert frame_target == branch["frame_target"]
    assert all(x.denominator == 1 for col in frame_columns for x in col)
    assert all(x.denominator == 1 for x in frame_target)
    columns = [ordinary["deck"][j] + list(map(int, frame_columns[k]))
               for k, j in enumerate(allowed)]
    matrix = list(map(list, zip(*columns)))
    target = ordinary["target"] + list(map(int, frame_target))
    counts, rank_certificate = unique_integer_solution(matrix, target)
    witness = dict(branch["configuration"]["witness"])
    audit_witness = dict(frozen_audit_branch["configuration"]["witness"])
    assert counts == [int(witness.get(j, 0)) for j in allowed]
    assert counts == [int(audit_witness.get(j, 0)) for j in allowed]
    branch_index = branch["old_joint_class_index"]
    expected = {0: [30, 16, 5, 0, 2, 5, 1], 1: [33, 11, 3, 5, 6, 1]}[branch_index]
    assert counts == expected
    enumeration = all_plus_edge_rows(beta, counts, allowed,
                                    {0: [0, 15, 49], 1: [1, 7, 121]}[branch_index])
    short_certificates = []
    if branch_index == 1:
        functional = [vector[1] + 21 * vector[2] for vector in beta]
        assert functional == [0, 0, 0, 0, -1, 1]
        for row in enumeration["row"]:
            if row["deletion_index"] not in (121, 246):
                continue
            theta_beta = list(map(Fraction, row["theta_beta_ascending"]))
            value = theta_beta[1] + 21 * theta_beta[2]
            bound = sum(abs(coefficient) * capacity for coefficient, capacity in
                        zip(functional, row["capacity_in_allowed_order"]))
            assert abs(value) > bound
            short_certificates.append({"required_deletion_index": row["deletion_index"],
                                       "coefficient_functional_on_1_theta_theta2": [0, 1, 21],
                                       "signed_row_functional_in_allowed_order": list(map(int, functional)),
                                       "required_value": int(value),
                                       "absolute_capacity_bound": int(bound)})
    return {"old_joint_class_index": branch_index,
            "number_field_class_index": branch["number_field_class_index"],
            "allowed_deletion_index": allowed, "unique_count_in_allowed_order": counts,
            "count_system": rank_certificate,
            "frame_count_rank": integer_rank(list(map(list, zip(*frame_columns)))),
            "trace_inverse_and_all_frame_entries_rebuilt": True,
            "all_ordinary_and_frame_rows_verified": True,
            "row_enumeration": enumeration,
            "independent_short_impossibility_certificate": short_certificates,
            "row_condition_excludes_branch": any(row["pattern_count"] == 0
                                                  for row in enumeration["row"])}


def compare_producer(producer, branch_results):
    assert producer["source_id"] == 69 and producer["assessment_complete"]
    assert producer["input_sha256"] == EXPECTED_HASH
    producer_name = "spectral_number_field_frame_row.py"
    producer_hash = hashlib.sha256((ROOT / producer_name).read_bytes()).hexdigest()
    assert producer_hash == producer["producer_sha256"]
    HASH[producer_name] = producer_hash
    assert len(producer["branch"]) == len(branch_results) == 2
    total_examined = 0
    for supplied, computed in zip(producer["branch"], branch_results):
        for key in ("old_joint_class_index", "number_field_class_index",
                    "allowed_deletion_index", "unique_count_in_allowed_order",
                    "frame_count_rank"):
            assert supplied[key] == computed[key], key
        counts = computed["unique_count_in_allowed_order"]
        count = len(counts)
        count_system = computed["count_system"]
        assert supplied["ordinary_plus_frame_count_rank"] == count_system["coefficient_rank"]
        assert supplied["count_affine_dimension"] == count_system["affine_solution_dimension"] == 0
        expected_rref = [[int(i == j) for j in range(count)] + [counts[i]]
                         for i in range(count)]
        expected_rref += [[0] * (count + 1)
                          for _ in range(count_system["full_row_count"] - count)]
        assert [list(map(Fraction, row)) for row in supplied["count_augmented_rref"]] == expected_rref
        enumeration = computed["row_enumeration"]
        assert supplied["pivot_deletion_index"] == enumeration["pivot_deletion_index"]
        assert supplied["free_deletion_index"] == enumeration["free_deletion_index"]
        assert supplied["row_equation_rank"] == 3
        assert supplied["absent_deletion_index_not_tested_as_rows"] == (
            enumeration["absent_type_not_required_as_row"])
        assert len(supplied["row"]) == len(enumeration["row"])
        for given, found in zip(supplied["row"], enumeration["row"]):
            assert given["deletion_index"] == found["deletion_index"]
            assert given["occurrence_count"] == found["required_vertex_count"]
            assert given["signed_sum_bound_in_allowed_order"] == found["capacity_in_allowed_order"]
            assert list(map(Fraction, given["theta_beta_ascending"])) == (
                list(map(Fraction, found["theta_beta_ascending"])))
            assert given["free_tuple_count_examined"] == found["free_plus_edge_tuple_count"]
            assert given["feasible_pattern_count"] == found["pattern_count"]
            patterns = given["all_feasible_signed_sum_pattern_in_allowed_order"]
            assert len({tuple(row) for row in patterns}) == len(patterns)
            assert sorted(patterns) == found["pattern"]
        examined = sum(row["free_plus_edge_tuple_count"] for row in enumeration["row"])
        assert supplied["free_tuple_count_examined"] == examined
        total_examined += examined
        impossible = [row["deletion_index"] for row in enumeration["row"]
                      if row["pattern_count"] == 0]
        assert supplied["impossible_present_deletion_index"] == impossible
        assert supplied["excluded"] == computed["row_condition_excludes_branch"]
        computed["producer_count_rref_and_all_row_pattern_lists_verified"] = True
    assert producer["free_tuple_count_examined"] == total_examined
    assert producer["source_excluded"] == all(row["row_condition_excludes_branch"]
                                              for row in branch_results)
    assert producer["retained_old_joint_class_index"] == [row["old_joint_class_index"]
                                                         for row in branch_results
                                                         if not row["row_condition_excludes_branch"]]


def main():
    result = {"source_id": 69, "audit_complete": False,
              "cpu_limit_seconds_including_import": CPU_LIMIT,
              "single_core": True, "numerical_launch_count": 1,
              "imports_producer_prior_audit_sage_sympy": False,
              "count_method": "Integer elimination with gcd normalization and exact back substitution",
              "row_method": "P=(R+m)/2; enumerate each free-P box and solve pivot P by integer Cramer's rule",
              "scope": "Source69 only, both full count systems and all required vertex row types",
              "row_scope": "Necessary per-vertex condition; vertices of the same type may use different patterns",
              "follow_on_graph_search_run": False, "branch": []}
    try:
        syntax_tree = ast.parse(Path(__file__).read_text())
        import_names = sorted({alias.name for node in ast.walk(syntax_tree)
                               if isinstance(node, ast.Import) for alias in node.names}
                              | {node.module for node in ast.walk(syntax_tree)
                                 if isinstance(node, ast.ImportFrom)})
        assert import_names == ["ast", "fractions", "hashlib", "itertools", "json", "math",
                                "pathlib", "resource", "signal", "time"]
        result["auditor_import_module_verified_from_ast"] = import_names
        frozen = read_json("spectral_number_field_projection_frame.json")
        prior = read_json("spectral_number_field_projection_frame_audit.json")
        candidate = next(row for row in frozen["candidate"] if row["source_id"] == 69)
        prior_candidate = next(row for row in prior["candidate"] if row["source_id"] == 69)
        assert candidate["complete"] and prior_candidate["audit_complete"]
        assert not candidate["excluded"] and not prior_candidate["excluded"]
        assert prior["verified_input_sha256"]["spectral_number_field_projection_frame.json"] == (
            HASH["spectral_number_field_projection_frame.json"])
        ordinary_name = candidate["ordinary_record_file"]
        ordinary = read_json(ordinary_name)
        assert HASH[ordinary_name] == candidate["ordinary_record_sha256"]
        assert HASH[ordinary_name] == prior["verified_input_sha256"][ordinary_name]
        assert ordinary["origin"]["original_source_id"] == 69 and ordinary["complete"]
        assert ordinary["target"] == list(map(int, prior_candidate["ordinary_target_rebuilt"]))
        result["spectrum"] = check_spectrum(ordinary, candidate)
        assert len(candidate["branch"]) == len(prior_candidate["branch"]) == 2
        for branch, audit in zip(candidate["branch"], prior_candidate["branch"]):
            assert branch["old_joint_class_index"] == audit["old_joint_class_index"]
            assert branch["number_field_class_index"] == audit["number_field_class_index"]
            result["branch"].append(audit_branch(branch, audit, ordinary))
        producer = read_json("spectral_number_field_frame_row.json")
        compare_producer(producer, result["branch"])
        result["producer_all_row_pattern_lists_match"] = True
        result["all_row_patterns_preserved"] = True
        result["row_condition_excludes_source69"] = all(
            branch["row_condition_excludes_branch"] for branch in result["branch"])
        result["audit_complete"] = True
    except BudgetExpired as error:
        result["error"] = str(error)
        result["budget_expired"] = True
    except Exception as error:
        result["error"] = repr(error)
        raise
    finally:
        result["verified_input_sha256"] = HASH
        result["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        result["process_cpu_seconds_including_import_before_output"] = time.process_time()
        usage = resource.getrusage(resource.RUSAGE_SELF)
        result["resource_user_cpu_seconds"] = usage.ru_utime
        result["resource_system_cpu_seconds"] = usage.ru_stime
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
        assert time.process_time() < CPU_LIMIT
        signal.setitimer(signal.ITIMER_PROF, 0)
    print(json.dumps({"audit_complete": result["audit_complete"],
                      "source_id": 69,
                      "row_condition_excludes_source69": result.get("row_condition_excludes_source69"),
                      "process_cpu_seconds_including_import": time.process_time()}))


if __name__ == "__main__":
    main()
