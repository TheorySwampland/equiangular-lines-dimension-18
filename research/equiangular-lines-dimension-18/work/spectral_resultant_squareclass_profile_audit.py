"""Independent bounded audit of the 577-spectrum resultant-size profile.

All resultants are integer Sylvester determinants evaluated by fraction-free
Bareiss elimination. Sage is used only for irreducibility of higher-degree
supplied factors. Exactly the three authorized example deletion bodies are read.
"""

from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from math import gcd, isqrt
from pathlib import Path
import json
import time

from spectral_low_rank_projection_example_audit import (
    affine, derivative, evaluate, exact_quotient, integers, multiply,
    polynomial_gcd, quotient_remainder, reduced_characteristic, require, trim,
)


def bareiss_determinant(matrix):
    size = len(matrix)
    require(all(len(row) == size and all(type(value) is int for value in row) for row in matrix),
            "integer square determinant matrix")
    if size == 0:
        return 1
    values = [list(row) for row in matrix]
    sign, previous = 1, 1
    for k in range(size - 1):
        pivot_row = next((i for i in range(k, size) if values[i][k] != 0), None)
        if pivot_row is None:
            return 0
        if pivot_row != k:
            values[k], values[pivot_row] = values[pivot_row], values[k]
            sign = -sign
        pivot = values[k][k]
        for i in range(k + 1, size):
            for j in range(k + 1, size):
                numerator = pivot * values[i][j] - values[i][k] * values[k][j]
                require(numerator % previous == 0, "exact Bareiss division")
                values[i][j] = numerator // previous
            values[i][k] = 0
        previous = pivot
    return sign * values[-1][-1]


def integer_resultant(left, right):
    left, right = trim(left), trim(right)
    require(all(type(value) is int for value in left + right), "integer resultant inputs")
    if left == [0] or right == [0]:
        return 0
    left_degree, right_degree = len(left) - 1, len(right) - 1
    if left_degree == 0:
        return left[0] ** right_degree
    if right_degree == 0:
        return right[0] ** left_degree
    size = left_degree + right_degree
    matrix = []
    for shift in range(right_degree):
        matrix.append([0] * shift + left[::-1] + [0] * (size - shift - len(left)))
    for shift in range(left_degree):
        matrix.append([0] * shift + right[::-1] + [0] * (size - shift - len(right)))
    return bareiss_determinant(matrix)


def certify_factors(factors):
    from sage.all import QQ, PolynomialRing

    ring = PolynomialRing(QQ, "z")
    result = []
    for descending in sorted(factors, key=lambda value: (len(value), value)):
        degree = len(descending) - 1
        require(degree >= 1 and descending[0] == 1, "positive-degree monic supplied factor")
        if degree == 1:
            method, extra = "degree one", {}
        elif degree == 2:
            discriminant = descending[1] ** 2 - 4 * descending[2]
            require(discriminant > 0 and isqrt(discriminant) ** 2 != discriminant,
                    "positive nonsquare quadratic discriminant")
            method, extra = "positive nonsquare integer discriminant", {"discriminant": discriminant}
        else:
            require(bool(ring(list(reversed(descending))).is_irreducible()), "irreducible higher-degree factor")
            method, extra = "Sage QQ polynomial is_irreducible", {}
        result.append({"polynomial_descending": list(descending), "degree": degree,
                       "irreducible": True, "method": method, **extra})
    return result


def remove_norm_support(value, norm):
    require(value > 0 and norm > 0, "positive absolute resultant and derivative norm")
    residual, steps = value, 0
    while gcd(residual, norm) != 1:
        residual //= gcd(residual, norm)
        steps += 1
    require(gcd(residual, norm) == 1 and value % residual == 0, "coprime exact norm-supported remainder")
    return residual, steps


def equal_square_class(left, right):
    # For positive integers the product is a square exactly when their quotient
    # is a rational square. This differs from the producer's two reduced tests.
    require(left > 0 and right > 0, "positive square-class representatives")
    value = left * right
    return isqrt(value) ** 2 == value


def audit_example(example, profile, rebuilt, ordinary_meta, previous_meta, work):
    source_id = example["source_id"]
    coefficient, minimal = rebuilt
    require(example["complete"] is True and source_id == profile["source_id"]
            and example["joint_classes_or_counts_tested"] is False
            and example["parent_exclusion_decided"] is False, "complete local illustration without parent decision")
    record_name = example["ordinary_record_file"]
    record_raw = (work / record_name).read_bytes()
    record_hash = sha256(record_raw).hexdigest()
    require(record_name == profile["ordinary_record_file"] == ordinary_meta["record_file"]
            and record_hash == example["ordinary_record_sha256"] == profile["ordinary_record_sha256"]
            == previous_meta["record_sha256"], "example record path and four-way byte-hash binding")
    record = json.loads(record_raw)
    key = ordinary_meta["spectrum_key"]
    require(record["complete"] and record["configuration"]["status"] == "rationally feasible"
            and record["F_coefficient"] == coefficient and record["spectrum_key"] == key,
            "complete ordinary example identity")
    dimension = len(minimal) - 1
    require([Q(value, 2 ** dimension) for value in affine(minimal, 2, 11)][::-1]
            == [Q(value) for value in record["squarefree"]], "example normalized squarefree polynomial")
    deck = record["deck"]
    require(len(deck) == record["deck_size"] == example["deletion_deck_size"] == profile["deletion_deck_size"]
            == ordinary_meta["deck_size"] == previous_meta["deck_size"], "complete example deletion deck size")
    original = []
    for normalized in deck:
        require(len(normalized) == dimension and normalized[0] == 1
                and all(type(value) is int for value in normalized), "integral monic normalized deletion type")
        h = integers([2 ** (dimension - 1) * value for value in affine(
            normalized[::-1], Q(1, 2), Q(-11, 2))])
        require(len(h) == dimension and h[-1] == 1, "original-variable integral monic h of degree e minus one")
        original.append(h)
    factors = [row for row in profile["factor"] if row["simple"]]
    require(len(example["factor_profile"]) == len(factors), "all simple factors in the example")
    answer, count = [], 0
    for part, factor in zip(example["factor_profile"], factors):
        require(part["factor"] == factor, "example fixed simple factor binding")
        polynomial = factor["polynomial_descending"][::-1]
        signed_norm = factor["derivative_resultant"]
        require(signed_norm == integer_resultant(polynomial, derivative(minimal)) != 0,
                "example fixed derivative resultant independently verified")
        require(len(part["diagonal"]) == len(original), "all example resultants present")
        expected_diagonal, groups, zero, sign_rejects, local_rejects = [], [], [], 0, 0
        for index, h in enumerate(original):
            value = integer_resultant(polynomial, h)
            if value == 0:
                require(quotient_remainder(h, polynomial)[1] == [0], "zero norm is exactly q divisibility")
                sign_ok, compatible, residual, steps, group_index = True, True, 0, 0, None
                zero.append(index)
            else:
                require(quotient_remainder(h, polynomial)[1] != [0], "nonzero norm is nonzero field element")
                sign_ok = (value > 0) == (signed_norm > 0)
                residual, steps = remove_norm_support(abs(value), abs(signed_norm))
                compatible = isqrt(residual) ** 2 == residual
                group_index = None
                if sign_ok and compatible:
                    for i, group in enumerate(groups):
                        if equal_square_class(abs(value), group["representative_absolute_resultant"]):
                            group_index = i
                            break
                    if group_index is None:
                        group_index = len(groups)
                        groups.append({"representative_absolute_resultant": abs(value), "positive_deletion_index": []})
                    groups[group_index]["positive_deletion_index"].append(index)
                sign_rejects += not sign_ok
                local_rejects += not (sign_ok and compatible)
            expected_diagonal.append({"deletion_index": index, "resultant": value,
                                      "sign_matches_derivative_resultant": sign_ok,
                                      "square_class_divides_derivative_norm": compatible,
                                      "coprime_residual": residual, "gcd_removal_step_count": steps,
                                      "compatible_group_index": group_index})
        for group in groups:
            group["allowed_deletion_index_with_zero"] = sorted(group["positive_deletion_index"] + zero)
        for i, left in enumerate(groups):
            require(all(not equal_square_class(left["representative_absolute_resultant"],
                                               right["representative_absolute_resultant"])
                        for right in groups[i + 1:]), "pairwise distinct compatible rational square classes")
        require(expected_diagonal == part["diagonal"] and groups == part["compatible_class"]
                and zero == part["zero_deletion_index"], "all resultant, sign, gcd, and class partition certificates")
        locally_compatible = sum(row["sign_matches_derivative_resultant"]
                                 and row["square_class_divides_derivative_norm"] for row in expected_diagonal)
        max_bits = max((abs(row["resultant"]).bit_length() for row in expected_diagonal), default=0)
        require(locally_compatible == part["locally_compatible_deletion_count"]
                and max_bits == part["maximum_diagonal_resultant_bit_length"], "example workload and compression counters")
        count += len(original)
        answer.append({"polynomial_descending": polynomial[::-1], "degree": factor["degree"],
                       "derivative_resultant": signed_norm, "verified_diagonal_resultant_count": len(original),
                       "sign_rejected_deletion_count": sign_rejects, "local_rejected_deletion_count": local_rejects,
                       "locally_compatible_deletion_count": locally_compatible,
                       "compatible_class_count": len(groups), "compatible_class": groups,
                       "zero_deletion_index": zero, "maximum_diagonal_resultant_bit_length": max_bits})
    return {"source_id": source_id, "complete": True, "ordinary_record_file": record_name,
            "ordinary_record_sha256": record_hash, "deletion_deck_size": len(deck),
            "original_h_integer_normalization_verified": True, "factor_profile": answer,
            "verified_diagonal_resultant_count": count,
            "joint_classes_or_counts_tested": False, "parent_exclusion_decided": False}


def main():
    started = time.process_time()
    work = Path(__file__).resolve().parent
    profile_name = "spectral_resultant_squareclass_profile.json"
    producer_name = "spectral_resultant_squareclass_profile.py"
    profile_raw = (work / profile_name).read_bytes()
    profile = json.loads(profile_raw)
    fixed = {
        "spectral_exclusion_summary_tail.json": "fd8b6a573b041e18546d1d7cd1de9f413d3dc4ef1b1e3e73c5a14f2dc47b1293",
        "spectral_exclusion_summary_tail_audit.json": "2c588867a3e9b25b74bdbfe3edaea6d4c1210e29002990aab7e761287a6dbb63",
        "spectral_rank_one_two_core.json": "80db19a9cb7884295ecede37c468a1a3073a79cf858390ad16cf4b56793f8499",
        "spectral_rank_one_two_core_projector_audit.json": "1fee8e391b3436ab9fad984c85a8a350b6066c6d0e926e358be9727a7a55865b",
        "spectral_low_rank_projection_screen.json": "e1ff7569e947c67e2f57a6202e1400da91653034b1e46e65876214358cbc217e",
        "spectral_low_rank_projection_screen_audit.json": "d16e24c1602037a4493dad7bed38a218bafab929d3264f14d5384399acb3229c",
        "spectral_deletion_resume.json": "77ad87bd6809693f91f754a3a455770f83249b7af32d629fcb116ba0edb26c08",
        "spectral_deletion_resume_audit.json": "19ca5c36ca395a6cbac05497c84d02b6ddd23a6cc5c32917d831bf60ef654797",
        "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
        "spectral_resultant_squareclass.md": "e5816caeebf6072fd0507c6f42edab1330ff4a1b20a25d840b0cd7802109b21a",
    }
    raw = {name: (work / name).read_bytes() for name in fixed}
    hashes = {name: sha256(value).hexdigest() for name, value in raw.items()}
    require(hashes == fixed == profile["input_sha256"], "all ten fixed prerequisite byte hashes")
    helper_name = "spectral_low_rank_projection_example_audit.py"
    helper_hash = sha256((work / helper_name).read_bytes()).hexdigest()
    require(helper_hash == "fd1cfaf84bef25bef2dd8c9f8b25578040da8e089ce02b99799e1e5f70bee761",
            "frozen independent elementary polynomial helper")
    data = {name: json.loads(value) for name, value in raw.items() if name.endswith(".json")}
    tail = data["spectral_exclusion_summary_tail.json"]
    tail_audit = data["spectral_exclusion_summary_tail_audit.json"]
    two_core = data["spectral_rank_one_two_core.json"]
    two_audit = data["spectral_rank_one_two_core_projector_audit.json"]
    rank_two = data["spectral_low_rank_projection_screen.json"]
    rank_two_audit = data["spectral_low_rank_projection_screen_audit.json"]
    ordinary = data["spectral_deletion_resume.json"]
    previous = data["spectral_deletion_resume_audit.json"]
    source = data["spectral_general_enum.json"]
    require(tail["summary_complete"] and tail_audit["audit_complete"]
            and tail["remaining_count"] == tail_audit["remaining_count"] == 593
            and len(tail["remaining_source_id"]) == len(set(tail["remaining_source_id"])) == 593
            and tail_audit["artifact_sha256"]["spectral_exclusion_summary_tail.json"]
            == hashes["spectral_exclusion_summary_tail.json"]
            and tail["source_sha256"] == tail_audit["source_sha256"] == hashes["spectral_general_enum.json"],
            "complete 593-survivor audited baseline")
    require(two_core["complete"] and two_core["excluded_general_source_id"] == two_audit["excluded_general_source_id"] == [689]
            and two_audit["general_source_id"] == 689 and two_audit["retained_joint_class_index"] == []
            and two_audit["excluded_joint_class_index"] == list(range(two_audit["joint_class_count"])),
            "hash-bound independently proved source-689 exclusion")
    require(rank_two["assessment_complete"] and rank_two_audit["audit_complete"]
            and rank_two_audit["audited_assessment_complete"]
            and rank_two_audit["artifact_sha256"]["spectral_low_rank_projection_screen.json"]
            == hashes["spectral_low_rank_projection_screen.json"]
            and rank_two["excluded_source_id"] == rank_two_audit["excluded_source_id"],
            "complete independently audited rank-two exclusion set")
    rank_removed = rank_two["excluded_source_id"]
    require(len(rank_removed) == len(set(rank_removed)) == 15 and 689 not in rank_removed,
            "15 rank-two exclusions disjoint from source 689")
    removed = {689} | set(rank_removed)
    require(removed <= set(tail["remaining_source_id"]), "all sixteen removals belong to old survivor set")
    selected = sorted(set(tail["remaining_source_id"]) - removed)
    require(selected == profile["selected_source_id"] == [row["source_id"] for row in profile["candidate"]]
            and len(selected) == profile["selected_count"] == profile["completed_factor_profile_count"] == 577
            and profile["previous_remaining_count"] == 593 and profile["removed_two_core_source_id"] == [689]
            and profile["removed_rank_two_source_id"] == rank_removed, "exact final fixed set 593 minus 1 minus 15")
    require(profile["factor_profile_complete"] is True and profile["interrupted_stage"] is None
            and profile["interrupted_source_id"] is None, "complete uninterrupted factor profile")
    require(previous["complete"] and previous["manifest_sha256"] == hashes["spectral_deletion_resume.json"]
            and previous["source_sha256"] == ordinary["source_sha256"] == hashes["spectral_general_enum.json"]
            and ordinary["completed_unique_count"] == previous["complete_record_count"] == 1214
            and len(ordinary["rationally_feasible_source_id"]) == previous["rationally_feasible_count"] == 642
            and set(selected) <= set(ordinary["rationally_feasible_source_id"]),
            "ordinary 1214/642 source and all selected rational survivors")
    require(source["complete"] and source["polynomial_count"] == len(source["polynomial"]) == 1718,
            "complete original 1718-spectrum polynomial source")
    ordinary_rows = {row["source_id"][0]: row for row in ordinary["candidate"] if row["complete"]}
    previous_rows = {row["spectrum_key"]: row for row in previous["candidate"]}
    # Orientation and singularity checks for the determinant implementation.
    require(integer_resultant([-3, 1], [5, 2, 1]) == 20
            and integer_resultant([5, 2, 1], [-3, 1]) == 20
            and integer_resultant([-3, 1], [-5, 1]) == -2
            and integer_resultant([-5, 1], [-3, 1]) == 2
            and integer_resultant([1, 0, 1], [7]) == 49
            and integer_resultant([-3, 1], [-3, 1]) == 0, "known resultant orientation and zero cases")
    factors = {tuple(factor["polynomial_descending"]) for row in profile["candidate"] for factor in row["factor"]}
    irreducibility = certify_factors(factors)
    rebuilt, candidates, simple_entries = {}, [], []
    for row in profile["candidate"]:
        source_id = row["source_id"]
        coefficient = source["polynomial"][source_id - 1]["coefficient"]
        key = sha256(json.dumps(coefficient, separators=(",", ":")).encode()).hexdigest()
        meta, checked = ordinary_rows[source_id], previous_rows[key]
        require(meta["spectrum_key"] == checked["spectrum_key"] == key
                and meta["source_id"] == checked["source_id"] == [source_id]
                and meta["configuration_status"] == checked["status"] == "rationally feasible",
                "ordinary profile row identity and rational status")
        require(row["ordinary_record_file"] == meta["record_file"]
                and row["ordinary_record_sha256"] == checked["record_sha256"]
                and row["deletion_deck_size"] == meta["deck_size"] == checked["deck_size"],
                "577 deletion metadata bindings without reading record bodies")
        small = reduced_characteristic(coefficient)
        minimal = integers(multiply([5, 1], exact_quotient(small, polynomial_gcd(small, derivative(small)))))
        require(minimal[::-1] == row["minimal_polynomial_descending"]
                and len(minimal) - 1 == row["distinct_eigenvalue_count"] == meta["distinct_eigenvalue_count"]
                and len(polynomial_gcd(minimal, derivative(minimal))) == 1, "independently reconstructed minimal polynomial")
        factor_product, radical_product, seen, degrees = [1], [5, 1], set(), []
        verified_factors = []
        for factor in row["factor"]:
            polynomial = factor["polynomial_descending"][::-1]
            degree, multiplicity = len(polynomial) - 1, factor["multiplicity"]
            require(tuple(polynomial) not in seen and factor["degree"] == degree
                    and type(multiplicity) is int and multiplicity > 0
                    and factor["simple"] == (multiplicity == 1), "distinct factors and true characteristic multiplicity")
            seen.add(tuple(polynomial))
            radical_product = multiply(radical_product, polynomial)
            for _ in range(multiplicity):
                factor_product = multiply(factor_product, polynomial)
            verified = {"polynomial_descending": polynomial[::-1], "degree": degree,
                        "multiplicity": multiplicity, "simple": multiplicity == 1}
            if multiplicity == 1:
                value = integer_resultant(polynomial, derivative(minimal))
                require(value != 0 and value == factor["derivative_resultant"]
                        and abs(value).bit_length() == factor["absolute_derivative_resultant_bit_length"],
                        "exact signed Sylvester derivative resultant and bit length")
                degrees.append(degree)
                verified.update({"derivative_resultant": value,
                                 "absolute_derivative_resultant_bit_length": abs(value).bit_length()})
                simple_entries.append((row, verified))
            require(verified == factor, "entire factor profile entry")
            verified_factors.append(verified)
        require(factor_product == small and radical_product == minimal,
                "complete integer factor products and all multiplicities")
        properties = {
            "simple_factor_count": len(degrees), "simple_factor_degree": degrees,
            "has_simple_integer_root": 1 in degrees, "has_simple_quadratic_factor": 2 in degrees,
            "has_simple_factor_of_degree_at_least_three": any(degree >= 3 for degree in degrees),
            "high_degree_only": bool(degrees) and min(degrees) >= 3,
        }
        require(all(row[name] == value for name, value in properties.items()), "all simple-factor classification fields")
        candidates.append({"source_id": source_id, "complete": True,
                           "minimal_polynomial_and_factor_product_verified": True,
                           "distinct_eigenvalue_count": len(minimal) - 1, **properties,
                           "deletion_deck_size": row["deletion_deck_size"],
                           "ordinary_record_file": row["ordinary_record_file"],
                           "ordinary_record_sha256": row["ordinary_record_sha256"], "factor": verified_factors})
        rebuilt[source_id] = coefficient, minimal
    degree_histogram = {str(key): value for key, value in sorted(Counter(factor["degree"] for _, factor in simple_entries).items())}
    count_histogram = {str(key): value for key, value in sorted(Counter(row["simple_factor_count"] for row in candidates).items())}
    by_degree = {}
    for degree in sorted({factor["degree"] for _, factor in simple_entries}):
        entries = [(row, factor) for row, factor in simple_entries if factor["degree"] == degree]
        source_ids = {row["source_id"] for row, _ in entries}
        by_degree[str(degree)] = {
            "factor_count": len(entries), "spectrum_count": len(source_ids),
            "deletion_deck_total_size": sum(row["deletion_deck_size"] for row in candidates if row["source_id"] in source_ids),
            "factor_weighted_deletion_deck_total_size": sum(row["deletion_deck_size"] for row, _ in entries),
            "maximum_derivative_resultant_bit_length": max(factor["absolute_derivative_resultant_bit_length"] for _, factor in entries),
        }
    high_only = sorted((row for row in candidates if row["high_degree_only"]),
                       key=lambda row: (row["deletion_deck_size"], row["source_id"]))
    aggregates = {
        "deletion_deck_total_size": sum(row["deletion_deck_size"] for row in candidates),
        "simple_factor_total_count": len(simple_entries), "simple_factor_degree_histogram": degree_histogram,
        "simple_factor_count_per_spectrum_histogram": count_histogram, "by_simple_factor_degree": by_degree,
        "maximum_derivative_resultant_bit_length": max(factor["absolute_derivative_resultant_bit_length"] for _, factor in simple_entries),
        "simple_factor_weighted_deletion_deck_total_size": sum(row["deletion_deck_size"] for row, _ in simple_entries),
        "spectrum_with_simple_integer_root_count": sum(row["has_simple_integer_root"] for row in candidates),
        "spectrum_with_simple_quadratic_factor_count": sum(row["has_simple_quadratic_factor"] for row in candidates),
        "spectrum_with_simple_high_degree_factor_count": sum(row["has_simple_factor_of_degree_at_least_three"] for row in candidates),
        "spectrum_without_any_simple_factor_source_id": [row["source_id"] for row in candidates if row["simple_factor_count"] == 0],
        "high_degree_only_spectrum_count": len(high_only),
        "high_degree_only_deletion_deck_total_size": sum(row["deletion_deck_size"] for row in high_only),
        "cheapest_high_degree_only_source_id": [row["source_id"] for row in high_only[:20]],
    }
    require(all(profile[name] == value for name, value in aggregates.items()), "all profile workload aggregates")
    require(len(simple_entries) == 958 and degree_histogram ==
            {"1": 287, "2": 137, "3": 133, "4": 193, "5": 160, "6": 39, "7": 8, "8": 1}
            and aggregates["maximum_derivative_resultant_bit_length"] == 127
            and aggregates["high_degree_only_spectrum_count"] == 258,
            "fixed aggregate totals")
    example_ids = [row["source_id"] for row in high_only[:3]]
    require(example_ids == [row["source_id"] for row in profile["illustrative_example"]] == [41, 61, 60]
            and profile["illustrative_example_count"] == 3, "exact three cheapest high-degree-only examples")
    profile_rows = {row["source_id"]: row for row in profile["candidate"]}
    examples = []
    for example in profile["illustrative_example"]:
        source_id = example["source_id"]
        meta = ordinary_rows[source_id]
        examples.append(audit_example(example, profile_rows[source_id], rebuilt[source_id],
                                      meta, previous_rows[meta["spectrum_key"]], work))
    require([row["deletion_deck_size"] for row in examples] == [66, 67, 74]
            and sum(row["verified_diagonal_resultant_count"] for row in examples) == 207
            and [[part["locally_compatible_deletion_count"] for part in row["factor_profile"]] for row in examples]
            == [[11], [15], [8]]
            and [[part["compatible_class_count"] for part in row["factor_profile"]] for row in examples]
            == [[2], [4], [2]], "all three example resultant counts and local partitions")
    require(profile["linear_programs_run"] is False and profile["integer_factorization_used"] is False
            and profile["parent_exclusions_decided"] is False
            and profile["prior_rank_one_and_rank_two_branch_constraints_combined"] is False
            and 0 < profile["elapsed_cpu_seconds_including_import"] < profile["timer_cpu_seconds"] == 8
            and 0 <= profile["factor_and_fixed_resultant_cpu_seconds"] <= profile["elapsed_cpu_seconds_including_import"],
            "bounded profile-only scope and reported producer CPU")
    output = {
        "audit_complete": True, "factor_profile_complete": True,
        "illustrative_example_audit_complete": True,
        "artifact_sha256": {profile_name: sha256(profile_raw).hexdigest(),
                            producer_name: sha256((work / producer_name).read_bytes()).hexdigest(),
                            Path(__file__).name: sha256(Path(__file__).read_bytes()).hexdigest()},
        "input_sha256": hashes, "independent_helper_sha256": {helper_name: helper_hash},
        "resultant_method": "Integer Sylvester determinant with exact fraction-free Bareiss elimination",
        "sage_use": "Irreducibility only for supplied rational factors of degree at least three",
        "imports_producer_or_lp_solver": False, "integer_factorization_used": False,
        "previous_remaining_count": 593, "removed_two_core_source_id": [689],
        "removed_rank_two_source_id": rank_removed, "selected_count": 577,
        "selected_source_id": selected, "completed_factor_profile_count": len(candidates),
        "verified_derivative_resultant_count": len(simple_entries),
        "distinct_irreducible_factor_count": len(irreducibility), "irreducible_factor": irreducibility,
        **aggregates, "candidate": candidates,
        "ordinary_record_bodies_read_count": 3, "ordinary_record_body_source_id": example_ids,
        "illustrative_example_count": 3, "illustrative_example": examples,
        "verified_diagonal_resultant_count": 207, "linear_programs_run": False,
        "joint_classes_or_counts_tested": False, "parent_exclusions_decided": False,
        "prior_rank_one_and_rank_two_branch_constraints_combined": False,
        "elapsed_cpu_seconds_including_sage_import": time.process_time() - started,
        "limitation": "The 577-spectrum factor/resultant workload profile and exactly three local examples are verified. No combined branch feasibility, count solution, or new parent exclusion was tested; the other deletion record bodies were not read.",
    }
    (work / "spectral_resultant_squareclass_profile_audit.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items()
                      if key not in ("candidate", "irreducible_factor", "selected_source_id", "illustrative_example")}, indent=2))


if __name__ == "__main__":
    main()
