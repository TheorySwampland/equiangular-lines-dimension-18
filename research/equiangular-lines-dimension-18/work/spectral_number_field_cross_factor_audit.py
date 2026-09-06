"""Independent exact source120 cross-factor and source146 leaf audit.

One standard-library run, capped at one CPU second including imports and
artifact output. The auditor reconstructs all full count equations and proves
the source120 signed-count solution description algebraically. Source146 is
limited to verifying one supplied row-space integrality certificate.
"""

import signal
import time

CPU_LIMIT = 1.0


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired("The single one-second audit allocation expired")


signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_LIMIT - time.process_time()))

import ast
from fractions import Fraction
import hashlib
import json
from math import gcd, isqrt, lcm, prod
from pathlib import Path
import resource


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "spectral_number_field_cross_factor_audit.json"
EXPECTED_HASH = {
    "spectral_number_field_projection_frame_extension.json":
        "0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7",
    "spectral_number_field_projection_frame_extension_audit.json":
        "e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802",
    "spectral_rank_one_odd.json":
        "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
    "spectral_rank_one_odd_audit.json":
        "3c956ae78b189783dba84ca8109ce67d5e0f3718d0e7308eeaf5f606faa8080a",
    "spectral_deletion_resume_record/"
        "7e18f1ccccea9f589636d2d5aa6e41a643d79bdd366e49c22e4596157a954841.json":
        "35b2983f58dcf54ba7442d52742b9353272c076439fa7bdefc20b919a4af4554",
    "spectral_deletion_resume_record/"
        "dfdc330a87e20dd0d5c8a89d75511282f8afefbf44b4910d351edcb2a2c832bf.json":
        "30e0eb3ac157f205def2aa09e2c6ded8417d8f55ea703076e8d6232cd7bbd326",
    "spectral_number_field_cross_factor.json":
        "d70ed751810d63b4aceed1de5d1a39436235f45dd82b300ee831c0bbaf08072c",
    "spectral_number_field_cross_factor.py":
        "4e0ef95b3ad1b2d884ee97fd57dc768e982e83f786125dcda1fd200dcc067733",
}
HASH = {}


def read_bytes(name, expected=None):
    path = ROOT / name
    assert path.resolve().is_relative_to(ROOT)
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if name in EXPECTED_HASH:
        assert digest == EXPECTED_HASH[name], (name, digest)
    if expected is not None:
        assert digest == expected, (name, digest)
    HASH[name] = digest
    return raw


def read_json(name):
    return json.loads(read_bytes(name))


def candidate(data, source_id):
    matches = [row for row in data["candidate"] if row["source_id"] == source_id]
    assert len(matches) == 1
    return matches[0]


def branch0(data):
    matches = [row for row in data["branch"] if row["norm_joint_class_index"] == 0
               and row["number_field_class_index"] == 0]
    assert len(matches) == 1
    return matches[0]


def horner(descending, value):
    result = Fraction(0)
    for coefficient in descending:
        result = result * value + Fraction(coefficient)
    return result


def convolution(left, right):
    result = [Fraction(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return result


def q_shifted(descending):
    result = [Fraction(0)]
    for value in descending:
        result = convolution(result, [11, 2])
        result[0] += value
        while len(result) > 1 and result[-1] == 0:
            result.pop()
    return result


def count_system(source, audited, ordinary):
    branch, checked = branch0(source), branch0(audited)
    for key in ("norm_joint_class_index", "number_field_class_index",
                "inherited_projection_identity", "allowed_deletion_index",
                "representative_deletion_index"):
        assert branch[key] == checked[key]
    assert checked["full_projection_source_and_support_case_binding_verified"]
    assert checked["square_root_source_and_square_identity_verified"]
    assert checked["all_frame_outer_products_and_target_verified"]
    assert branch["configuration"]["status"] == checked["configuration"]["status"] == "rationally feasible"
    assert ordinary["target"] == list(map(int, audited["ordinary_target_rebuilt"]))
    allowed = branch["allowed_deletion_index"]
    beta = [list(map(Fraction, branch["beta_ascending"][str(index)])) for index in allowed]
    trace = [list(map(Fraction, row)) for row in branch["trace_form"]]
    inverse = [list(map(Fraction, row)) for row in branch["trace_form_inverse"]]
    assert all(sum(trace[i][k] * inverse[k][j] for k in range(3)) == int(i == j)
               for i in range(3) for j in range(3))
    coordinates = [(i, j) for i in range(3) for j in range(i, 3)]
    assert list(map(list, coordinates)) == branch["frame_upper_triangle_coordinate"]
    scales = branch["frame_row_scale"]
    frame = [[vector[i] * vector[j] * scale
              for (i, j), scale in zip(coordinates, scales)] for vector in beta]
    target = [inverse[i][j] * scale for (i, j), scale in zip(coordinates, scales)]
    assert frame == branch["frame_column_by_allowed_index"]
    assert target == branch["frame_target"]
    assert all(value.denominator == 1 for row in frame for value in row)
    assert all(value.denominator == 1 for value in target)
    columns = [ordinary["deck"][index] + list(map(int, frame[j]))
               for j, index in enumerate(allowed)]
    full_target = ordinary["target"] + list(map(int, target))
    assert full_target == list(map(int, checked["configuration"]["full_recomputed_target"]))
    return branch, beta, columns, full_target


def unique_count(columns, target):
    """Independent gcd-normalized integer elimination of every full row."""
    width = len(columns)
    rows = [list(row) + [value] for row, value in zip(zip(*columns), target)]
    rank, pivot_columns = 0, []
    for column in range(width):
        pivot = next((i for i in range(rank, len(rows)) if rows[i][column]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        for i in range(rank + 1, len(rows)):
            if rows[i][column]:
                a, b = rows[rank][column], rows[i][column]
                new = [a * x - b * y for x, y in zip(rows[i], rows[rank])]
                common = 0
                for value in new:
                    common = gcd(common, value)
                rows[i] = [value // common for value in new] if common else new
        pivot_columns.append(column)
        rank += 1
    assert not any(not any(row[:width]) and row[-1] for row in rows)
    assert rank == width
    answer = [Fraction(0)] * width
    for i in range(rank - 1, -1, -1):
        column = pivot_columns[i]
        answer[column] = (Fraction(rows[i][-1]) - sum(rows[i][j] * answer[j]
                                                    for j in range(column + 1, width))) / rows[i][column]
    assert all(value.denominator == 1 and value >= 0 for value in answer)
    answer = list(map(int, answer))
    assert all(sum(columns[j][i] * answer[j] for j in range(width)) == value
               for i, value in enumerate(target))
    return answer, {"coefficient_rank": rank, "augmented_rank": rank,
                    "affine_solution_dimension": width - rank,
                    "all_original_equation_count": len(target)}


def source120_reconstruction(source, checked, ordinary, rank_one):
    branch, beta, columns, target = count_system(source, checked, ordinary)
    allowed = branch["allowed_deletion_index"]
    assert allowed == [0, 11, 26, 71, 215, 295]
    counts, rank_certificate = unique_count(columns, target)
    assert counts == [14, 29, 9, 4, 3, 0]
    witness = {index: Fraction(value) for index, value in branch["configuration"]["witness"]}
    assert counts == [witness.get(index, 0) for index in allowed]
    r1 = candidate(rank_one, 120)
    assert r1["record_file"] == source["ordinary_record_file"]
    assert r1["record_sha256"] == source["ordinary_record_sha256"]
    assert r1["minimal_polynomial_descending"] == source["minimal_polynomial_descending"]
    identity = branch["inherited_projection_identity"]
    assert identity["family"] == "rank_one"
    assert identity["source_file"] == "spectral_rank_one_odd.json"
    assert identity["source_sha256"] == HASH[identity["source_file"]]
    assert identity["projection_joint_class_index"] == 0
    joint = r1["joint_class"][identity["projection_joint_class_index"]]
    assert set(allowed) <= set(joint["allowed_deletion_index"])
    assert r1["simple_integer_eigenvalue"] == [13]
    assert len(r1["root"]) == 1 and r1["root"][0]["eigenvalue"] == 13
    root = r1["root"][0]
    delta = joint["squarefree_class_by_simple_eigenvalue"][0]
    assert delta == 1
    diagonal = [root["diagonal"][index] for index in allowed]
    assert diagonal == [64, 0, 0, 64, 0, 0]
    assert all(root["squarefree_class"][index] in (0, delta) for index in allowed)
    # At lambda=13, t=(lambda-11)/2=1 and deg(m)-1=5.
    assert diagonal == [32 * horner(ordinary["deck"][index], 1) for index in allowed]
    magnitudes = []
    for value in diagonal:
        assert value >= 0 and value % delta == 0
        magnitude = isqrt(value // delta)
        assert delta * magnitude * magnitude == value
        magnitudes.append(magnitude)
    common = 0
    for value in magnitudes:
        common = gcd(common, value)
    assert common == 8
    normalized = [value // common for value in magnitudes]
    assert normalized == [1, 0, 0, 1, 0, 0]
    minimal = source["minimal_polynomial_descending"]
    derivative = [(len(minimal) - i - 1) * value for i, value in enumerate(minimal[:-1])]
    assert horner(minimal, 13) == 0
    assert horner(derivative, 13) == root["minimal_polynomial_derivative"] == 1152
    assert sum(n * d for n, d in zip(counts, diagonal)) == root["positive_rank_one_trace"] == 1152
    q = source["factor_polynomial_descending"]
    assert q == [1, -38, 455, -1658] and horner(q, 13) != 0
    # F(t)=t^13(t-1)q(2t+11)/4 certifies the actual simple eigenvalue 13.
    residual = [Fraction(0)] * 13 + convolution([-1, 1], [x / 4 for x in q_shifted(q)])
    assert residual == list(map(Fraction, reversed(ordinary["F_coefficient"])))
    assert ordinary["eleven_multiplicity"] == 14
    products = [[a * coefficient for coefficient in vector]
                for a, vector in zip(normalized, beta)]
    scale = lcm(*(value.denominator for vector in products for value in vector))
    cross_columns = [[int(scale * coefficient) for coefficient in vector] for vector in products]
    assert scale == 2
    cross_rows = list(map(list, zip(*cross_columns)))
    assert cross_rows == [[2, 0, 0, 120, 0, 0], [0, 0, 0, -23, 0, 0], [0, 0, 0, 1, 0, 0]]
    parity_target = [sum(coefficient * n for coefficient, n in zip(row, counts)) % 2
                     for row in cross_rows]
    assert parity_target == [0, 0, 0]
    active = [j for j, column in enumerate(cross_columns) if any(column)]
    free = [j for j, column in enumerate(cross_columns) if not any(column)]
    assert active == [0, 3] and free == [1, 2, 4, 5]
    # Coordinates 0 and 2 give a nonsingular 2x2 minor, hence z0=z71=0.
    determinant = (cross_columns[0][0] * cross_columns[3][2]
                   - cross_columns[3][0] * cross_columns[0][2])
    assert determinant == 2
    assert all(counts[j] % 2 == 0 for j in active)
    box = [{"deletion_index": allowed[j], "minimum": -counts[j],
            "maximum": counts[j], "step": 2, "value_count": counts[j] + 1}
           for j in free]
    count = prod(counts[j] + 1 for j in free)
    assert count == 1200 and count <= 10000
    return {"source_id": 120, "norm_joint_class_index": 0, "number_field_class_index": 0,
            "inherited_projection_identity": identity, "allowed_deletion_index": allowed,
            "unique_count_in_allowed_order": counts, "full_count_system": rank_certificate,
            "full_count_column_in_allowed_order": columns, "full_count_target": target,
            "rank_one_eigenvalue": 13, "rank_one_squarefree_class": delta,
            "factor_polynomial_descending": q,
            "diagonal_in_allowed_order": diagonal,
            "unnormalized_magnitude_in_allowed_order": magnitudes,
            "magnitude_common_divisor": common,
            "normalized_magnitude_in_allowed_order": normalized,
            "simple_rank_one_factor_identity_verified": True,
            "beta_in_allowed_order": [list(map(str, vector)) for vector in beta],
            "coefficient_denominator_scale": scale,
            "cross_coefficient_column_in_allowed_order": cross_columns,
            "cross_coefficient_matrix": cross_rows,
            "mod2_necessary_target": parity_target, "mod2_obstruction": False,
            "forced_zero_deletion_index": [allowed[j] for j in active],
            "independent_active_minor_coordinate": [0, 2],
            "independent_active_minor_determinant": determinant,
            "complete_free_parity_box": box, "complete_signed_count_solution_count": count,
            "complete_solution_description_verified_without_enumeration": True,
            "source_excluded_by_this_test": False}


def verify_signed_witness(witness, rebuilt):
    assert len(witness) == len(rebuilt["allowed_deletion_index"])
    assert all(type(value) is int for value in witness)
    counts = rebuilt["unique_count_in_allowed_order"]
    assert all(abs(value) <= n and (value - n) % 2 == 0 for value, n in zip(witness, counts))
    assert all(sum(a * b for a, b in zip(row, witness)) == 0
               for row in rebuilt["cross_coefficient_matrix"])


def verify_source146_certificate(supplied, source, checked, ordinary):
    branch, beta, columns, target = count_system(source, checked, ordinary)
    assert len(target) == 13
    assert branch["allowed_deletion_index"] == [0, 3, 10, 11, 12, 44, 56, 58, 121]
    assert supplied["source_id"] == 146
    assert supplied["norm_joint_class_index"] == supplied["number_field_class_index"] == 0
    assert supplied["inherited_projection_identity"] == branch["inherited_projection_identity"]
    assert supplied["allowed_deletion_index"] == branch["allowed_deletion_index"]
    assert supplied["full_ordinary_plus_frame_column_by_allowed_index"] == columns
    assert supplied["full_ordinary_plus_frame_target"] == target
    multiplier = list(map(Fraction, supplied["rational_original_row_multiplier"]))
    assert len(multiplier) == len(target) == 13
    evaluation = [sum(a * b for a, b in zip(multiplier, column)) for column in columns]
    target_evaluation = sum(a * b for a, b in zip(multiplier, target))
    selector = [int(index == 121) for index in branch["allowed_deletion_index"]]
    assert evaluation == selector
    assert target_evaluation == Fraction(1, 2)
    assert list(map(Fraction, supplied["all_allowed_column_evaluation"])) == evaluation
    assert Fraction(supplied["target_evaluation"]) == target_evaluation
    assert supplied["forced_deletion_index"] == 121
    assert Fraction(supplied["forced_count"]) == target_evaluation
    assert supplied["integer_count_impossible"] and supplied["leaf_excluded"]
    assert supplied["source_excluded"] is False
    other = [row["norm_joint_class_index"] for row in source["branch"]
             if row["norm_joint_class_index"] != 0
             and row["configuration"]["status"] == "rationally feasible"]
    other_checked = [row["norm_joint_class_index"] for row in checked["branch"]
                     if row["norm_joint_class_index"] != 0
                     and row["configuration"]["status"] == "rationally feasible"]
    assert other == other_checked == supplied["other_frozen_feasible_norm_joint_class_index"] == [3]
    return {"source_id": 146, "norm_joint_class_index": 0, "number_field_class_index": 0,
            "inherited_projection_identity": branch["inherited_projection_identity"],
            "allowed_deletion_index": branch["allowed_deletion_index"],
            "full_original_column_by_allowed_index": columns, "full_original_target": target,
            "rational_original_row_multiplier": list(map(str, multiplier)),
            "all_allowed_column_evaluation": list(map(str, evaluation)),
            "target_evaluation": str(target_evaluation),
            "all_original_equation_coordinates_verified": 13,
            "all_allowed_columns_verified": len(columns),
            "forced_deletion_index": 121, "forced_count": "1/2",
            "integer_count_impossible": True, "leaf_excluded": True,
            "source_excluded": False,
            "other_frozen_feasible_norm_joint_class_index": other,
            "rank_or_free_parameter_claim_not_needed_for_this_certificate": True}


def compare_source120(supplied, rebuilt):
    for key in ("source_id", "norm_joint_class_index", "number_field_class_index",
                "inherited_projection_identity", "allowed_deletion_index",
                "unique_count_in_allowed_order", "factor_polynomial_descending"):
        assert supplied[key] == rebuilt[key]
    counts = rebuilt["unique_count_in_allowed_order"]
    assert supplied["count_coefficient_rank"] == rebuilt["full_count_system"]["coefficient_rank"] == 6
    assert supplied["count_affine_dimension"] == rebuilt["full_count_system"]["affine_solution_dimension"] == 0
    assert supplied["full_ordinary_plus_frame_column_by_allowed_index"] == (
        rebuilt["full_count_column_in_allowed_order"])
    assert supplied["full_ordinary_plus_frame_target"] == rebuilt["full_count_target"]
    expected_rref = [[int(i == j) for j in range(6)] + [counts[i]] for i in range(6)]
    expected_rref += [[0] * 7 for _ in range(6)]
    assert [list(map(Fraction, row)) for row in supplied["complete_count_augmented_rref"]] == expected_rref
    assert supplied["rational_eigenvalue"] == rebuilt["rank_one_eigenvalue"]
    assert supplied["selected_squarefree_class"] == rebuilt["rank_one_squarefree_class"]
    assert supplied["rational_projector_diagonal_in_allowed_order"] == rebuilt["diagonal_in_allowed_order"]
    assert supplied["certified_integer_magnitude_in_allowed_order"] == (
        rebuilt["unnormalized_magnitude_in_allowed_order"])
    assert supplied["magnitude_reference_deletion_index"] == 0
    assert list(map(Fraction, supplied["normalized_rational_magnitude_in_allowed_order"])) == (
        rebuilt["normalized_magnitude_in_allowed_order"])
    assert [list(map(Fraction, vector)) for vector in supplied["beta_ascending_in_allowed_order"]] == (
        [list(map(Fraction, vector)) for vector in rebuilt["beta_in_allowed_order"]])
    assert supplied["common_denominator_scale"] == rebuilt["coefficient_denominator_scale"] == 2
    assert supplied["integer_coefficient_column_in_allowed_order"] == (
        rebuilt["cross_coefficient_column_in_allowed_order"])
    assert [list(map(Fraction, vector)) for vector in supplied["cross_factor_coefficient_column_in_allowed_order"]] == (
        [[Fraction(value, 2) for value in vector] for vector in rebuilt["cross_coefficient_column_in_allowed_order"]])
    weighted = [sum(value * n for value, n in zip(row, counts))
                for row in rebuilt["cross_coefficient_matrix"]]
    assert supplied["count_weighted_integer_coefficient_sum"] == weighted
    assert supplied["count_weighted_mod2_remainder"] == rebuilt["mod2_necessary_target"]
    assert supplied["mod2_obstruction"] is False
    assert supplied["homogeneous_coefficient_rank"] == 2
    expected_homogeneous = [[1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0], [0] * 7]
    assert [list(map(Fraction, row)) for row in supplied["homogeneous_augmented_rref"]] == expected_homogeneous
    assert supplied["fixed_zero_signed_sum_deletion_index"] == rebuilt["forced_zero_deletion_index"]
    assert supplied["free_signed_sum_deletion_index"] == [box["deletion_index"]
                                                         for box in rebuilt["complete_free_parity_box"]]
    assert supplied["free_signed_sum_range"] == rebuilt["complete_free_parity_box"]
    assert supplied["all_free_coefficient_columns_zero"]
    assert supplied["prospective_free_value_product"] == rebuilt["complete_signed_count_solution_count"]
    assert supplied["complete_bounded_solution_count"] == rebuilt["complete_signed_count_solution_count"] == 1200
    assert supplied["maximum_authorized_free_value_product"] == 10000
    assert supplied["complete_bounded_solution_description_verified"]
    verify_signed_witness(supplied["integer_signed_sum_witness_in_allowed_order"], rebuilt)
    assert supplied["excluded"] is False
    rebuilt["verified_signed_count_witness_in_allowed_order"] = supplied["integer_signed_sum_witness_in_allowed_order"]
    rebuilt["count_weighted_integer_coefficient_sum"] = weighted
    rebuilt["producer_all_count_and_cross_factor_claims_verified"] = True


def main():
    result = {"audit_complete": False, "cpu_limit_seconds_including_import_and_output": CPU_LIMIT,
              "single_process_single_core": True, "numerical_launch_count": 1,
              "scope": "Source120 cross-factor signed counts; source146 norm0 integrality certificate only",
              "linear_programs_run": False, "integer_or_graph_search_run": False,
              "new_number_field_square_decision_or_factorization_run": False,
              "signed_sum_vectors_enumerated": 0,
              "source146_parent_exclusion_claimed": False}
    try:
        syntax_tree = ast.parse(Path(__file__).read_text())
        imports = sorted({alias.name for node in ast.walk(syntax_tree)
                          if isinstance(node, ast.Import) for alias in node.names}
                         | {node.module for node in ast.walk(syntax_tree)
                            if isinstance(node, ast.ImportFrom)})
        assert imports == ["ast", "fractions", "hashlib", "json", "math", "pathlib",
                           "resource", "signal", "time"]
        result["auditor_import_module_verified_from_ast"] = imports
        frame = read_json("spectral_number_field_projection_frame_extension.json")
        prior = read_json("spectral_number_field_projection_frame_extension_audit.json")
        rank_one = read_json("spectral_rank_one_odd.json")
        rank_one_audit = read_json("spectral_rank_one_odd_audit.json")
        assert rank_one_audit["audit_complete"]
        assert rank_one_audit["artifact_sha256"]["spectral_rank_one_odd.json"] == HASH["spectral_rank_one_odd.json"]
        for name, expected in rank_one_audit["artifact_sha256"].items():
            read_bytes(name, expected)
        assert frame["assessment_complete"] and prior["audit_complete"]
        assert prior["expected_output_sha256"] == HASH["spectral_number_field_projection_frame_extension.json"]
        read_bytes("spectral_number_field_projection_frame_extension.py", prior["expected_producer_sha256"])
        read_bytes("spectral_number_field_projection_frame_extension_audit.py", prior["auditor_sha256"])
        assert prior["verified_input_sha256"]["spectral_rank_one_odd.json"] == HASH["spectral_rank_one_odd.json"]
        sources, checked_sources, records = {}, {}, {}
        for source_id in (120, 146):
            sources[source_id], checked_sources[source_id] = candidate(frame, source_id), candidate(prior, source_id)
            assert sources[source_id]["complete"] and checked_sources[source_id]["audit_complete"]
            ordinary_name = sources[source_id]["ordinary_record_file"]
            records[source_id] = read_json(ordinary_name)
            assert records[source_id]["complete"]
            assert records[source_id]["origin"]["original_source_id"] == source_id
            assert HASH[ordinary_name] == sources[source_id]["ordinary_record_sha256"]
            assert HASH[ordinary_name] == prior["verified_input_sha256"][ordinary_name]
        r1_checked = candidate(rank_one_audit, 120)
        assert r1_checked["simple_integer_eigenvalue"] == [13]
        assert r1_checked["record_sha256"] == sources[120]["ordinary_record_sha256"]
        rebuilt = source120_reconstruction(sources[120], checked_sources[120], records[120], rank_one)
        result["source120"] = rebuilt
        producer = read_json("spectral_number_field_cross_factor.json")
        assert producer["assessment_complete"]
        expected_producer_input = {name: value for name, value in EXPECTED_HASH.items()
                                   if "cross_factor" not in name}
        assert producer["input_sha256"] == expected_producer_input
        for name, expected in producer["input_sha256"].items():
            read_bytes(name, expected)
        read_bytes("spectral_number_field_cross_factor.py", producer["producer_sha256"])
        compare_source120(producer["orthogonality"], rebuilt)
        result["source146_norm0_integrality"] = verify_source146_certificate(
            producer["count_integrality_certificate"], sources[146], checked_sources[146], records[146])
        assert producer["source120_retained"] is True
        assert producer["new_excluded_parent_source_id"] == []
        assert producer["new_excluded_leaf"] == [{"source_id": 146, "norm_joint_class_index": 0,
                                                  "number_field_class_index": 0}]
        assert producer["signed_sum_vectors_enumerated"] == 0
        result["new_excluded_leaf"] = producer["new_excluded_leaf"]
        result["new_excluded_parent_source_id"] = []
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
                      "process_cpu_seconds_including_import_and_full_output": time.process_time()}))


if __name__ == "__main__":
    main()
