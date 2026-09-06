"""Independent standard-library audit of the one completed rank-two batch.

The frozen source-nine auditor supplies only elementary polynomial and Laurent
moment arithmetic. This verifier imports no producer, Sage, or LP solver.
"""

from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from math import gcd, isqrt
from pathlib import Path
import json
import time

from spectral_low_rank_projection_example_audit import (
    affine, derivative, evaluate, exact_quotient, integers, moments, multiply,
    polynomial_gcd, quotient_remainder, reduced_characteristic, require,
)


def factor_positive(value):
    require(type(value) is int and value > 0, "positive integer factorization argument")
    answer, prime = [], 2
    while prime * prime <= value:
        exponent = 0
        while value % prime == 0:
            value //= prime
            exponent += 1
        if exponent:
            answer.append([prime, exponent])
        prime = 3 if prime == 2 else prime + 2
    if value > 1:
        answer.append([value, 1])
    return answer


def rebuild_parent(coefficient):
    small = reduced_characteristic(coefficient)
    differentiated = derivative(small)
    require(not any(evaluate(small, value) == 0 and evaluate(differentiated, value) != 0
                    for value in range(-58, 59)), "parent has no simple integer eigenvalue")
    minimal = integers(multiply([5, 1], exact_quotient(small, polynomial_gcd(small, differentiated))))
    require(len(polynomial_gcd(minimal, derivative(minimal))) == 1, "squarefree minimal polynomial")
    minus_five = [1]
    for _ in range(41):
        minus_five = multiply(minus_five, [5, 1])
    full = multiply(minus_five, small)
    require(len(full) == 60 and full[-3:] == [-1711, 0, 1], "59-order parent leading moments")
    repeated = integers(exact_quotient(full, minimal))
    reduced_target = integers(exact_quotient(derivative(full), repeated))
    degree = len(minimal) - 2
    target = [Q(value, 2 ** degree) for value in reversed(affine(reduced_target, 2, 11))]
    require(target[0] == 59, "parent derivative count trace")
    return small, minimal, target


def audit_projection(saved, profiled, small, minimal, deck, target):
    for key, value in profiled.items():
        require(saved[key] == value, "projection profile data binding")
    require(profiled["projection_rank"] == 2 and profiled["factor_multiplicity"] == 1,
            "simple quadratic projection has rank two")
    quadratic = list(reversed(profiled["quadratic_descending"]))
    require(len(quadratic) == 3 and quadratic[-1] == 1, "monic quadratic")
    s, p = -quadratic[1], quadratic[0]
    discriminant = s * s - 4 * p
    require(discriminant > 0 and isqrt(discriminant) ** 2 != discriminant,
            "irreducible real quadratic")
    require(quotient_remainder(exact_quotient(small, quadratic), quadratic)[1] != [0],
            "quadratic characteristic multiplicity exactly one")
    polynomial = list(reversed(profiled["integer_projector_polynomial_descending"]))
    denominator = profiled["denominator_N"]
    require(type(denominator) is int and denominator > 0 and len(polynomial) < len(minimal)
            and all(type(value) is int for value in polynomial), "reduced integer projector polynomial")
    require(quotient_remainder(polynomial, quadratic)[1] == [denominator]
            and quotient_remainder(polynomial, exact_quotient(minimal, quadratic))[1] == [0],
            "both CRT residue identities")
    square = multiply(polynomial, polynomial)
    for i, value in enumerate(polynomial):
        square[i] -= denominator * value
    require(quotient_remainder(square, minimal)[1] == [0], "P squared equals N P modulo m")
    common = denominator
    for value in polynomial:
        common = gcd(common, value)
    require(common == 1, "minimal coefficient-clearing denominator")
    degree = len(minimal) - 2
    weights_a, weights_b = [], []
    for power in range(degree, -1, -1):
        h = [2 ** degree * value for value in affine([0] * power + [1], Q(1, 2), Q(-11, 2))]
        sequence = moments(h, minimal, len(polynomial))
        weights_a.append(sum(value * sequence[i] for i, value in enumerate(polynomial)))
        weights_b.append(sum(value * sequence[i + 1] for i, value in enumerate(polynomial)))
    weights_a, weights_b = integers(weights_a), integers(weights_b)
    require(saved["A_coefficient_functional_descending"] == weights_a
            and saved["B_coefficient_functional_descending"] == weights_b,
            "full A and B functionals rebuilt by Laurent moments")
    require(sum(a * b for a, b in zip(weights_a, target)) == 2 * denominator
            and sum(a * b for a, b in zip(weights_b, target)) == s * denominator,
            "full target implies positive projector trace and spectral first trace")
    prime_factorization = factor_positive(denominator)
    require(saved["N_prime_factorization"] == prime_factorization, "complete independent prime factorization of N")
    require(len(saved["diagonal"]) == len(deck), "all deletion diagonals present")
    classes, a_values, invalid_count, zero_count = [], [], 0, 0
    for index, (normalized, row) in enumerate(zip(deck, saved["diagonal"])):
        a = sum(value * weight for value, weight in zip(normalized, weights_a))
        b = sum(value * weight for value, weight in zip(normalized, weights_b))
        c = s * a * b - b * b - p * a * a
        require(0 <= a <= denominator and c >= 0 and (a == 0) == (c == 0)
                and (a != 0 or b == 0), "integer diagonal positivity and zero conditions")
        if a == 0:
            cofactor, square_class, compatible = 0, 0, True
            zero_count += 1
        else:
            cofactor, delta = c, 1
            for prime, _ in prime_factorization:
                parity = 0
                while cofactor % prime == 0:
                    cofactor //= prime
                    parity ^= 1
                if parity:
                    delta *= prime
            compatible = isqrt(cofactor) ** 2 == cofactor
            square_class = delta if compatible else None
            if compatible:
                require(denominator % delta == 0 and c % delta == 0
                        and isqrt(c // delta) ** 2 == c // delta,
                        "positive square class divides N and reconstructs an integer square")
            else:
                invalid_count += 1
        expected = {"deletion_index": index, "A": a, "B": b, "C": c,
                    "cofactor_after_removing_N_primes": cofactor,
                    "squarefree_class_if_dividing_N": square_class,
                    "compatible_with_trace_divisibility": compatible}
        require(row == expected, "complete diagonal and cofactor certificate reconstruction")
        classes.append(square_class)
        a_values.append(a)
    positive = sorted({value for value in classes if value is not None and value != 0})
    require(saved["possible_positive_squarefree_class"] == positive, "complete positive class set")
    return {
        "quadratic_descending": quadratic[::-1], "denominator_N": denominator,
        "N_prime_factorization": prime_factorization, "crt_identity_verified": True,
        "coefficient_denominator_minimal": True, "full_A_and_B_functionals_verified": True,
        "positive_trace_identity_verified": True, "reconstructed_diagonal_count": len(deck),
        "local_divisibility_rejected_diagonal_count": invalid_count,
        "zero_projection_diagonal_count": zero_count,
        "possible_positive_squarefree_class": positive,
    }, classes, a_values


def audit_candidate(saved, profile, record, small, minimal, target):
    require(saved["complete"] is True and saved["source_id"] == profile["source_id"]
            and saved["distinct_eigenvalue_count"] == profile["distinct_eigenvalue_count"] == len(minimal) - 1
            and saved["minimal_polynomial_descending"] == profile["minimal_polynomial_descending"] == minimal[::-1],
            "complete parent identity and independently reconstructed minimal polynomial")
    dimension = len(minimal) - 1
    require(target == [Q(value) for value in record["target"]], "full deletion derivative target")
    normalized_minimal = [Q(value, 2 ** dimension) for value in affine(minimal, 2, 11)]
    require(normalized_minimal[::-1] == [Q(value) for value in record["squarefree"]],
            "record normalized minimal polynomial")
    deck = record["deck"]
    require(len(deck) == record["deck_size"] == saved["deletion_deck_size"] == profile["deletion_deck_size"]
            and all(len(poly) == dimension and poly[0] == 1 and all(type(value) is int for value in poly)
                    for poly in deck), "complete integral normalized deletion deck")
    profiled = [row for row in profile["quadratic_projection"] if row["projection_rank"] == 2]
    require(profiled and len(saved["rank_two_projection"]) == len(profiled), "all rank-two quadratic factors screened")
    projections, classes, diagonals_a = [], [], []
    for row, original in zip(saved["rank_two_projection"], profiled):
        verified, square_classes, a_values = audit_projection(row, original, small, minimal, deck, target)
        projections.append(verified)
        classes.append(square_classes)
        diagonals_a.append(a_values)
    # Independently enumerate the complete Cartesian class product. Any tuple
    # omitted by the producer has a prefix whose surviving columns have zero A
    # for the current factor; its positive target trace 2N proves infeasibility.
    expected, omitted = {}, []
    positive_sets = [row["possible_positive_squarefree_class"] for row in projections]
    for signature in product(*positive_sets):
        omitted_at = None
        for j in range(len(projections)):
            indices = [i for i in range(len(deck))
                       if all(classes[k][i] in (0, signature[k]) for k in range(j + 1))]
            if not any(classes[j][i] == signature[j] for i in indices):
                require(all(diagonals_a[j][i] == 0 for i in indices), "omitted prefix has zero projector trace")
                omitted_at = j
                break
        if omitted_at is not None:
            omitted.append({"squarefree_class_by_quadratic_factor": list(signature),
                            "zero_trace_projection_index": omitted_at})
        else:
            expected[signature] = [i for i in range(len(deck))
                                   if all(classes[k][i] in (0, signature[k]) for k in range(len(projections)))]
    empty_positive = [i for i, values in enumerate(positive_sets) if not values]
    for j in empty_positive:
        require(all(classes[j][i] is None or diagonals_a[j][i] == 0 for i in range(len(deck))),
                "no admissible positive class leaves only invalid or zero-trace types")
    require(len(saved["joint_class"]) == len(expected), "complete joint class count")
    seen, feasible, farkas_count, farkas_columns, fractional_count = set(), [], 0, 0, 0
    verified_groups = []
    for index, group in enumerate(saved["joint_class"]):
        signature = tuple(group["squarefree_class_by_quadratic_factor"])
        require(signature in expected and signature not in seen, "unique joint class signature")
        seen.add(signature)
        allowed = expected[signature]
        require(group["allowed_deletion_index"] == allowed, "entire zero-compatible joint allowed deck")
        configuration = group["configuration"]
        if configuration["status"] == "infeasible":
            certificate = [Q(value) for value in configuration["certificate"]]
            require(len(certificate) == len(target), "Farkas certificate dimension")
            require(all(sum(a * b for a, b in zip(certificate, deck[i])) >= 0 for i in allowed),
                    "every Farkas allowed-column sign")
            margin = sum(a * b for a, b in zip(certificate, target))
            require(margin < 0 and margin == Q(configuration["margin"]), "strict Farkas target sign")
            farkas_count += 1
            farkas_columns += len(allowed)
            verified_groups.append({"joint_class_index": index, "status": "infeasible",
                                    "verified_column_count": len(allowed), "margin": str(margin)})
        elif configuration["status"] == "rationally feasible":
            witness = configuration["witness"]
            indices = [entry[0] for entry in witness]
            weights = [Q(entry[1]) for entry in witness]
            require(len(set(indices)) == len(indices) and all(i in allowed for i in indices)
                    and all(weight > 0 for weight in weights) and sum(weights) == 59,
                    "positive rational 59-vertex witness on allowed support")
            for j, wanted in enumerate(target):
                require(sum(weight * deck[i][j] for i, weight in zip(indices, weights)) == wanted,
                        "witness equality for every full target coefficient")
            fractional = any(weight.denominator != 1 for weight in weights)
            fractional_count += fractional
            feasible.append(index)
            verified_groups.append({"joint_class_index": index, "status": "rationally feasible",
                                    "verified_coefficient_count": len(target), "fractional_witness": fractional})
        else:
            raise ValueError("unknown configuration status")
    require(seen == set(expected) and saved["rationally_feasible_joint_class_index"] == feasible
            and saved["excluded"] == (not feasible), "all joint branches certified and parent conclusion")
    local = [i for i in range(len(deck)) if all(values[i] is not None for values in classes)]
    union = sorted({i for index in feasible for i in expected[tuple(
        saved["joint_class"][index]["squarefree_class_by_quadratic_factor"]) ]})
    require(local == saved["deletion_index_after_local_divisibility"]
            and union == saved["deletion_index_after_feasible_joint_class_union"]
            and set(union).issubset(local), "separate local-divisibility and feasible-joint-union compression")
    require(saved["uses_signed_partition_condition"] is False, "only common-square-class condition used")
    return {
        "source_id": saved["source_id"], "complete": True,
        "projection_certificate_coverage_complete": True, "joint_certificate_coverage_complete": True,
        "distinct_eigenvalue_count": dimension, "deletion_deck_size": len(deck),
        "rank_two_projection_count": len(projections), "rank_two_projection": projections,
        "reconstructed_diagonal_count": sum(row["reconstructed_diagonal_count"] for row in projections),
        "local_divisibility_rejected_diagonal_count": sum(row["local_divisibility_rejected_diagonal_count"] for row in projections),
        "zero_projection_diagonal_count": sum(row["zero_projection_diagonal_count"] for row in projections),
        "joint_class_count": len(expected), "zero_trace_omitted_cartesian_branch_count": len(omitted),
        "zero_trace_omitted_cartesian_branch": omitted,
        "projection_with_no_admissible_positive_class": empty_positive,
        "verified_farkas_count": farkas_count, "verified_farkas_column_count": farkas_columns,
        "verified_rational_witness_count": len(feasible), "fractional_rational_witness_count": fractional_count,
        "verified_joint_class": verified_groups,
        "deletion_type_count_after_local_divisibility": len(local),
        "deletion_type_count_after_feasible_joint_class_union": len(union),
        "excluded": not feasible,
    }


def verify_metadata(meta, candidate, filename, digest):
    expected = {
        "source_id": candidate["source_id"], "complete": True,
        "record_file": filename, "record_sha256": digest,
        "ordinary_record_file": candidate["ordinary_record_file"],
        "ordinary_record_sha256": candidate["ordinary_record_sha256"],
        "rank_two_projection_count": len(candidate["rank_two_projection"]),
        "deletion_deck_size": candidate["deletion_deck_size"],
        "deletion_type_count_after_local_divisibility": len(candidate["deletion_index_after_local_divisibility"]),
        "deletion_type_count_after_feasible_joint_class_union": len(candidate["deletion_index_after_feasible_joint_class_union"]),
        "joint_class_count": len(candidate["joint_class"]),
        "rationally_feasible_joint_class_count": len(candidate["rationally_feasible_joint_class_index"]),
        "excluded": candidate["excluded"], "elapsed_cpu_seconds": candidate["elapsed_cpu_seconds"],
    }
    require(meta == expected, "entire completed-parent metadata row")


def main():
    started = time.process_time()
    work = Path(__file__).resolve().parent
    manifest_name = "spectral_low_rank_projection_screen.json"
    manifest_raw = (work / manifest_name).read_bytes()
    manifest = json.loads(manifest_raw)
    input_names = {
        "spectral_low_rank_projection_profile.json", "spectral_low_rank_projection_example_audit.json",
        "spectral_low_rank_projection_example.json", "spectral_low_rank_projection_example.py",
        "spectral_low_rank_projection_profile.py", "spectral_deletion_resume.json",
        "spectral_deletion_resume_audit.json", "spectral_general_enum.json", "upper_spectrum.py",
        "spectral_low_rank_projection_screen.py",
    }
    require(set(manifest["input_sha256"]) == input_names, "exact screening input set")
    raw = {name: (work / name).read_bytes() for name in sorted(input_names)}
    hashes = {name: sha256(value).hexdigest() for name, value in raw.items()}
    require(hashes == manifest["input_sha256"], "all frozen screening input byte hashes")
    fixed = {
        "spectral_low_rank_projection_profile.json": "1905126dfad6e37d012d7349149366f788407c2abaaf22a1c104b9fd64549c93",
        "spectral_low_rank_projection_example_audit.json": "b38fdea41072e68f7fd234b1102ddf1e09b33aa0f5bcc92c37af774728f3246b",
        "spectral_low_rank_projection_example.json": "cdddf00e44c7db9ba400a9e85b8488654d12bde97dd36b5e3b96c8fd664e60bc",
        "spectral_low_rank_projection_example.py": "8f7db4d750c366ddbca5a4556d7bd451d48ca9587ad9aa1466f43c1388f88479",
        "spectral_low_rank_projection_profile.py": "2e05722eb693cb854661d70e36609eaf399d04454445f91bc74700cb198faa10",
        "spectral_deletion_resume.json": "77ad87bd6809693f91f754a3a455770f83249b7af32d629fcb116ba0edb26c08",
        "spectral_deletion_resume_audit.json": "19ca5c36ca395a6cbac05497c84d02b6ddd23a6cc5c32917d831bf60ef654797",
        "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    }
    require(all(hashes[name] == value for name, value in fixed.items()), "permanently frozen prior fingerprints")
    independent_names = {
        "spectral_low_rank_projection_example_audit.py": "fd1cfaf84bef25bef2dd8c9f8b25578040da8e089ce02b99799e1e5f70bee761",
        "spectral_low_rank_projection_profile_audit.json": "39f797e16fdb1fd11fc4a47575385ca63a94ffcd633f6d17e5cf231b57f038ba",
        "spectral_low_rank_projection_profile_audit.py": "31d367de76ea62f6f37edc53b98ad232074acb9194ad7f8dfd26e1094d0441c4",
    }
    additional_raw = {name: (work / name).read_bytes() for name in independent_names}
    additional_hash = {name: sha256(value).hexdigest() for name, value in additional_raw.items()}
    require(additional_hash == independent_names, "frozen independent profile audit and Laurent helper")
    data = {name: json.loads(value) for name, value in raw.items() if name.endswith(".json")}
    profile = data["spectral_low_rank_projection_profile.json"]
    example_audit = data["spectral_low_rank_projection_example_audit.json"]
    profile_audit = json.loads(additional_raw["spectral_low_rank_projection_profile_audit.json"])
    require(example_audit["audit_complete"] and example_audit["audited_assessment_complete"]
            and example_audit["source_id"] == 9 and example_audit["excluded"] is False,
            "source-nine independent prerequisite audit")
    all_hashes = {**hashes, **additional_hash}
    require(all(all_hashes[name] == value for name, value in example_audit["artifact_sha256"].items())
            and all(all_hashes[name] == value for name, value in example_audit["input_sha256"].items()),
            "all source-nine prerequisite artifact bindings")
    require(profile_audit["audit_complete"] and profile_audit["profile_classification_complete"]
            and profile_audit["quadratic_projector_profile_complete"]
            and all(all_hashes[name] == value for name, value in profile_audit["artifact_sha256"].items())
            and all(all_hashes[name] == value for name, value in profile_audit["input_sha256"].items()),
            "complete independently audited factor/CRT profile bound")
    source, ordinary, old_audit = [data[name] for name in
                                  ("spectral_general_enum.json", "spectral_deletion_resume.json",
                                   "spectral_deletion_resume_audit.json")]
    require(old_audit["complete"] and old_audit["manifest_sha256"] == hashes["spectral_deletion_resume.json"]
            and old_audit["source_sha256"] == ordinary["source_sha256"] == hashes["spectral_general_enum.json"]
            and ordinary["completed_unique_count"] == old_audit["complete_record_count"] == 1214
            and len(ordinary["rationally_feasible_source_id"]) == old_audit["rationally_feasible_count"] == 642,
            "frozen final ordinary 1214/642 audited source")
    profile_rows = {row["source_id"]: row for row in profile["candidate"]}
    applicable = sorted(row["source_id"] for row in profile["candidate"]
                        if any(p["projection_rank"] == 2 for p in row["quadratic_projection"]))
    require(applicable == profile["rank_two_applicable_source_id"] == profile_audit["rank_two_applicable_source_id"]
            and len(applicable) == 95, "all and only 95 eligible spectra")
    selected = sorted(applicable, key=lambda value: (profile_rows[value]["deletion_deck_size"], value))
    require(selected == manifest["selected_source_id"] and manifest["selected_count"] == 95
            and sum(sum(p["projection_rank"] == 2 for p in profile_rows[i]["quadratic_projection"])
                    for i in selected) == manifest["selected_rank_two_projection_count"] == 99,
            "exact selected order and complete 99-projector scope")
    require(manifest["assessment_complete"] is True and manifest["fragment_complete"] is True
            and manifest["completed_count"] == 95 and manifest["completed_source_id"] == selected
            and [row["source_id"] for row in manifest["candidate"]] == selected
            and manifest["pending_source_id"] == [] and manifest["interrupted_source_id"] is None
            and manifest["interrupted_candidate_cpu_seconds"] is None,
            "all 95 full parent records complete in the single finished fragment")
    ordinary_rows = {row["source_id"][0]: row for row in ordinary["candidate"] if row["complete"]}
    previous_rows = {row["spectrum_key"]: row for row in old_audit["candidate"]}
    answer, checkpoint_hashes, ordinary_hashes = [], {}, {}
    for meta in manifest["candidate"]:
        source_id = meta["source_id"]
        filename = "spectral_low_rank_projection_screen_record/source-" + str(source_id) + ".json"
        require(meta["complete"] is True and meta["record_file"] == filename, "complete checkpoint path")
        checkpoint_raw = (work / filename).read_bytes()
        checkpoint_hash = sha256(checkpoint_raw).hexdigest()
        require(checkpoint_hash == meta["record_sha256"], "full checkpoint byte hash")
        checkpoint = json.loads(checkpoint_raw)
        require(checkpoint["format"] == 1 and checkpoint["complete"] is True
                and checkpoint["source_id"] == source_id and checkpoint["input_sha256"] == hashes,
                "complete checkpoint identity and frozen inputs")
        candidate = checkpoint["candidate"]
        require(candidate["source_id"] == source_id, "checkpoint candidate identity")
        verify_metadata(meta, candidate, filename, checkpoint_hash)
        profile_row, old = profile_rows[source_id], ordinary_rows[source_id]
        coefficient = source["polynomial"][source_id - 1]["coefficient"]
        key = sha256(json.dumps(coefficient, separators=(",", ":")).encode()).hexdigest()
        previous = previous_rows[key]
        require(old["spectrum_key"] == key and old["source_id"] == previous["source_id"] == [source_id]
                and old["configuration_status"] == previous["status"] == "rationally feasible",
                "ordinary source identity and rational status")
        record_name = candidate["ordinary_record_file"]
        record_raw = (work / record_name).read_bytes()
        record_hash = sha256(record_raw).hexdigest()
        require(record_name == meta["ordinary_record_file"] == profile_row["ordinary_record_file"] == old["record_file"]
                and record_hash == candidate["ordinary_record_sha256"] == meta["ordinary_record_sha256"]
                == profile_row["ordinary_record_sha256"] == previous["record_sha256"],
                "ordinary record path and five-way byte-hash binding")
        record = json.loads(record_raw)
        require(record["complete"] and record["configuration"]["status"] == "rationally feasible"
                and record["F_coefficient"] == coefficient and record["spectrum_key"] == key
                and record["deck_size"] == old["deck_size"] == previous["deck_size"],
                "complete ordinary deletion record")
        small, minimal, target = rebuild_parent(coefficient)
        verified = audit_candidate(candidate, profile_row, record, small, minimal, target)
        verified.update({"record_file": filename, "record_sha256": checkpoint_hash,
                         "ordinary_record_file": record_name, "ordinary_record_sha256": record_hash})
        answer.append(verified)
        checkpoint_hashes[filename] = checkpoint_hash
        ordinary_hashes[record_name] = record_hash
    checkpoint_directory = work / "spectral_low_rank_projection_screen_record"
    found = {str(path.relative_to(work)) for path in checkpoint_directory.glob("*.json")}
    require(found == set(checkpoint_hashes), "all and only 95 complete checkpoint files represented")
    temporaries = sorted(str(path.relative_to(work)) for path in checkpoint_directory.glob("*.tmp"))
    require(temporaries == [], "no incomplete checkpoint temporary remains")
    excluded = sorted(row["source_id"] for row in answer if row["excluded"])
    retained = sorted(row["source_id"] for row in answer if not row["excluded"])
    require(excluded == manifest["excluded_source_id"] ==
            [14, 22, 272, 370, 457, 512, 514, 666, 701, 731, 816, 844, 1090, 1663, 1667]
            and retained == manifest["retained_source_id"] and len(retained) == 80,
            "15 excluded and 80 retained complete parent conclusions")
    counters = ["rank_two_projection_count", "reconstructed_diagonal_count",
                "local_divisibility_rejected_diagonal_count", "zero_projection_diagonal_count",
                "joint_class_count", "zero_trace_omitted_cartesian_branch_count",
                "verified_farkas_count", "verified_farkas_column_count",
                "verified_rational_witness_count", "fractional_rational_witness_count",
                "deletion_type_count_after_local_divisibility",
                "deletion_type_count_after_feasible_joint_class_union"]
    summary = {key: sum(row[key] for row in answer) for key in counters}
    deck_total = sum(row["deletion_deck_size"] for row in answer)
    require(summary["rank_two_projection_count"] == manifest["completed_rank_two_projection_count"] == 99
            and deck_total == manifest["completed_deletion_deck_total_size"] == 55635
            and summary["reconstructed_diagonal_count"] == 57129, "all completed deck and projection totals")
    require(summary["joint_class_count"] == manifest["joint_class_count"] == 367
            and summary["verified_farkas_count"] == 251
            and summary["verified_rational_witness_count"] == manifest["rationally_feasible_joint_class_count"] == 116,
            "all 367 joint certificates counted separately")
    require(summary["deletion_type_count_after_local_divisibility"]
            == manifest["deletion_type_count_after_local_divisibility"] == 35530
            and summary["deletion_type_count_after_feasible_joint_class_union"]
            == manifest["deletion_type_count_after_feasible_joint_class_union"] == 29632,
            "both compression stages separately reconstructed")
    require(manifest["uses_signed_partition_condition"] is False
            and 0 < manifest["budget_cpu_seconds"] <= 28
            and 0 < manifest["elapsed_cpu_seconds_including_import"] < 30
            and sum(row["elapsed_cpu_seconds"] for row in manifest["candidate"])
            == manifest["complete_candidate_cpu_seconds"] <= manifest["elapsed_cpu_seconds_including_import"],
            "one bounded fragment, reported CPU accounting, and exact condition scope")
    source_nine = next(row for row in answer if row["source_id"] == 9)
    require(not source_nine["excluded"] and source_nine["deletion_deck_size"] == 12
            and source_nine["rank_two_projection_count"] == 1
            and source_nine["rank_two_projection"][0]["possible_positive_squarefree_class"] == [303],
            "source-nine batch conclusion agrees with frozen prerequisite audit")
    output = {
        "audit_complete": True, "audited_assessment_complete": True,
        "independent_standard_library_verifier": True, "imports_producer_sage_or_lp_solver": False,
        "configuration_screens_run": False, "deletion_decks_reenumerated": False,
        "artifact_sha256": {manifest_name: sha256(manifest_raw).hexdigest(),
                            Path(__file__).name: sha256(Path(__file__).read_bytes()).hexdigest()},
        "input_sha256": hashes, "independent_prerequisite_sha256": additional_hash,
        "checkpoint_sha256": checkpoint_hashes, "ordinary_record_sha256": ordinary_hashes,
        "selected_count": 95, "selected_source_id": selected,
        "completed_count": 95, "completed_source_id": selected,
        "pending_source_id": [], "interrupted_source_id": None,
        "complete_checkpoint_discovery_matches_manifest": True, "checkpoint_file_count": 95,
        "ignored_temporary_file": temporaries, "verified_fragment_count": 1,
        "fragment_reported_total_cpu_seconds": manifest["elapsed_cpu_seconds_including_import"],
        "completed_deletion_deck_total_size": deck_total, **summary,
        "excluded_source_id": excluded, "retained_source_id": retained,
        "uses_signed_partition_condition": False, "uses_extra_local_norm_conditions": False,
        "candidate": answer, "elapsed_cpu_seconds": time.process_time() - started,
        "limitation": "All 95 complete parents and all 99 rank-two projectors are audited. Rational witnesses and their allowed-deletion unions remain necessary relaxations; they do not establish integer counts, compatible off-diagonal entries, or Seidel realizations.",
    }
    (work / "spectral_low_rank_projection_screen_audit.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items()
                      if key not in ("candidate", "checkpoint_sha256", "ordinary_record_sha256",
                                     "selected_source_id", "completed_source_id", "retained_source_id")}, indent=2))


if __name__ == "__main__":
    main()
