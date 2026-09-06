"""Independent exact audit of the single 258-parent high-degree norm batch.

Every resultant is reconstructed as the determinant of multiplication in the
monic polynomial quotient, using integer reduction and fraction-free Bareiss
elimination. Only frozen independent auditor arithmetic is imported; neither
the producer, Sage, nor an LP solver is imported.
"""

from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import comb, gcd, isqrt
from pathlib import Path
import json
import time

from spectral_low_rank_projection_example_audit import (
    affine, derivative, exact_quotient, integers, multiply, polynomial_gcd,
    reduced_characteristic, require, trim,
)
from spectral_resultant_squareclass_profile_audit import bareiss_determinant


def monic_remainder(polynomial, modulus):
    require(modulus[-1] == 1, "monic integer reduction modulus")
    answer = list(polynomial)
    degree = len(modulus) - 1
    for position in range(len(answer) - 1, degree - 1, -1):
        value = answer[position]
        if value:
            shift = position - degree
            for j in range(degree):
                answer[shift + j] -= value * modulus[j]
    return trim(answer[:degree] or [0])


def norm_determinant(modulus, polynomial):
    """For monic q, det(h acting on Z[x]/q) equals Res(q,h)."""
    degree = len(modulus) - 1
    require(degree >= 1 and modulus[-1] == 1, "positive-degree monic norm modulus")
    residue = monic_remainder(polynomial, modulus)
    if residue == [0]:
        return 0, residue
    column = residue + [0] * (degree - len(residue))
    matrix = [[] for _ in range(degree)]
    for _ in range(degree):
        for i, value in enumerate(column):
            matrix[i].append(value)
        leading = column[-1]
        column = [0] + column[:-1]
        if leading:
            for i in range(degree):
                column[i] -= leading * modulus[i]
    return bareiss_determinant(matrix), residue


@lru_cache(maxsize=None)
def normalization_weights(dimension):
    degree = dimension - 1
    return tuple(tuple(0 if k > power else 2 ** (degree - power) * comb(power, k) * (-11) ** (power - k)
                       for power in range(degree, -1, -1)) for k in range(dimension))


def original_deletion(normalized, dimension):
    require(len(normalized) == dimension and normalized[0] == 1
            and all(type(value) is int for value in normalized), "monic integral normalized deletion type")
    result = [sum(value * weight for value, weight in zip(normalized, row))
              for row in normalization_weights(dimension)]
    require(result[-1] == 1, "monic original-variable h of degree e minus one")
    return result


def same_square_class(left, right):
    require(left > 0 and right > 0, "positive class representatives")
    value = left * right
    return isqrt(value) ** 2 == value


def norm_supported_remainder(value, norm):
    require(value > 0 and norm > 0, "positive absolute norm arguments")
    residual, steps = value, 0
    while True:
        common = gcd(residual, norm)
        if common == 1:
            return residual, steps
        residual //= common
        steps += 1


def rebuild_parent(coefficient, profile):
    small = reduced_characteristic(coefficient)
    radical = exact_quotient(small, polynomial_gcd(small, derivative(small)))
    minimal = integers(multiply([5, 1], radical))
    require(minimal[::-1] == profile["minimal_polynomial_descending"]
            and len(minimal) - 1 == profile["distinct_eigenvalue_count"]
            and len(polynomial_gcd(minimal, derivative(minimal))) == 1,
            "independent original-variable minimal polynomial")
    product_with_multiplicity, radical_product, seen = [1], [5, 1], set()
    for factor in profile["factor"]:
        polynomial = factor["polynomial_descending"][::-1]
        require(tuple(polynomial) not in seen and polynomial[-1] == 1
                and factor["degree"] == len(polynomial) - 1
                and type(factor["multiplicity"]) is int and factor["multiplicity"] > 0
                and factor["simple"] == (factor["multiplicity"] == 1),
                "distinct full characteristic factor multiplicities")
        seen.add(tuple(polynomial))
        radical_product = multiply(radical_product, polynomial)
        for _ in range(factor["multiplicity"]):
            product_with_multiplicity = multiply(product_with_multiplicity, polynomial)
    require(product_with_multiplicity == small and radical_product == minimal,
            "complete factor product reconstructed without factorization")
    minus_five = [1]
    for _ in range(41):
        minus_five = multiply(minus_five, [5, 1])
    full = multiply(minus_five, small)
    require(len(full) == 60 and full[-3:] == [-1711, 0, 1], "59-order full parent leading moments")
    repeated = integers(exact_quotient(full, minimal))
    reduced_target = integers(exact_quotient(derivative(full), repeated))
    degree = len(minimal) - 2
    target = [Q(value, 2 ** degree) for value in reversed(affine(reduced_target, 2, 11))]
    require(target[0] == 59, "full derivative count trace")
    return small, minimal, reduced_target, target


def audit_factor(saved, factor, original_deck, minimal, reduced_target, irreducible):
    require(saved["factor"] == factor and factor["simple"] is True and factor["multiplicity"] == 1
            and factor["degree"] >= 3 and tuple(factor["polynomial_descending"]) in irreducible,
            "audited irreducible simple high-degree factor identity")
    polynomial = factor["polynomial_descending"][::-1]
    norm, derivative_residue = norm_determinant(polynomial, derivative(minimal))
    require(norm != 0 and norm == factor["derivative_resultant"]
            and abs(norm).bit_length() == factor["absolute_derivative_resultant_bit_length"],
            "multiplication determinant agrees with independently audited fixed Sylvester resultant")
    target_residue = monic_remainder(reduced_target, polynomial)
    require(target_residue == derivative_residue and target_residue != [0],
            "simple-factor target H is m prime and is nonzero modulo q")
    require(len(saved["diagonal"]) == len(original_deck), "all original-deck resultant rows present")
    expected_rows, groups, zero = [], [], []
    sign_rejects = arithmetic_rejects = combined_rejects = 0
    maximum_bits = 0
    for index, h in enumerate(original_deck):
        value, residue = norm_determinant(polynomial, h)
        require((value == 0) == (residue == [0]), "zero resultant if and only if q divides h")
        maximum_bits = max(maximum_bits, abs(value).bit_length())
        if value == 0:
            sign_ok, compatible, residual, steps, group_index = True, True, 0, 0, None
            zero.append(index)
        else:
            sign_ok = (value > 0) == (norm > 0)
            residual, steps = norm_supported_remainder(abs(value), abs(norm))
            require(gcd(residual, abs(norm)) == 1, "coprime norm-support remainder")
            compatible = isqrt(residual) ** 2 == residual
            group_index = None
            if sign_ok and compatible:
                for j, group in enumerate(groups):
                    if same_square_class(abs(value), group["representative_absolute_resultant"]):
                        group_index = j
                        break
                if group_index is None:
                    group_index = len(groups)
                    groups.append({"representative_absolute_resultant": abs(value), "positive_deletion_index": []})
                groups[group_index]["positive_deletion_index"].append(index)
            sign_rejects += not sign_ok
            arithmetic_rejects += not compatible
            combined_rejects += not (sign_ok and compatible)
        expected_rows.append({"deletion_index": index, "resultant": value,
                              "sign_matches_derivative_resultant": sign_ok,
                              "square_class_divides_derivative_norm": compatible,
                              "coprime_residual": residual, "gcd_removal_step_count": steps,
                              "compatible_group_index": group_index})
    for group in groups:
        group["allowed_deletion_index_with_zero"] = sorted(group["positive_deletion_index"] + zero)
    for i, group in enumerate(groups):
        require(all(not same_square_class(group["representative_absolute_resultant"],
                                           other["representative_absolute_resultant"])
                    for other in groups[i + 1:]), "all compatible classes pairwise distinct")
    locally_compatible = sum(row["sign_matches_derivative_resultant"]
                             and row["square_class_divides_derivative_norm"] for row in expected_rows)
    require(saved["diagonal"] == expected_rows and saved["compatible_class"] == groups
            and saved["zero_deletion_index"] == zero
            and saved["locally_compatible_deletion_count"] == locally_compatible,
            "entire exact resultant/sign/gcd/class/zero factor certificate")
    return {
        "polynomial_descending": polynomial[::-1], "degree": factor["degree"],
        "derivative_resultant": norm, "fixed_norm_cross_check_verified": True,
        "nonzero_target_residue_ascending": target_residue,
        "verified_diagonal_resultant_count": len(original_deck),
        "zero_resultant_count": len(zero), "sign_rejected_diagonal_count": sign_rejects,
        "arithmetic_rejected_diagonal_count": arithmetic_rejects,
        "locally_rejected_diagonal_count": combined_rejects,
        "locally_compatible_deletion_count": locally_compatible,
        "compatible_class_count": len(groups), "maximum_diagonal_resultant_bit_length": maximum_bits,
    }, expected_rows


def audit_parent(saved, profile, ordinary, rebuilt, irreducible):
    _, minimal, reduced_target, target = rebuilt
    dimension = len(minimal) - 1
    require(saved["complete"] is True and saved["source_id"] == profile["source_id"]
            and saved["distinct_eigenvalue_count"] == dimension
            and saved["minimal_polynomial_descending"] == minimal[::-1], "complete parent identity and polynomial")
    deck = ordinary["deck"]
    require(len(deck) == ordinary["deck_size"] == saved["deletion_deck_size"] == profile["deletion_deck_size"]
            and target == [Q(value) for value in ordinary["target"]], "complete deletion deck and full exact target")
    require([Q(value, 2 ** dimension) for value in affine(minimal, 2, 11)][::-1]
            == [Q(value) for value in ordinary["squarefree"]], "ordinary normalized squarefree polynomial")
    original = [original_deletion(poly, dimension) for poly in deck]
    simple = [factor for factor in profile["factor"] if factor["simple"]]
    require(simple and all(factor["degree"] >= 3 for factor in simple)
            and len(simple) == profile["simple_factor_count"] == len(saved["factor_profile"]),
            "all and only simple high-degree factors jointly used")
    factors, diagonal = [], []
    for part, factor in zip(saved["factor_profile"], simple):
        verified, rows = audit_factor(part, factor, original, minimal, reduced_target, irreducible)
        factors.append(verified)
        diagonal.append(rows)
    expected = {}
    omitted_cartesian = []
    # Complete Cartesian verification is separate from the producer's recursive
    # branch construction. The exact q-residue identity proves every omission.
    for signature in product(*(range(factor["compatible_class_count"]) for factor in factors)):
        omitted_at = None
        for j in range(len(factors)):
            indices = [i for i in range(len(deck))
                       if all(diagonal[k][i]["resultant"] == 0
                              or diagonal[k][i]["compatible_group_index"] == signature[k]
                              for k in range(j + 1))]
            if not any(diagonal[j][i]["resultant"] != 0 for i in indices):
                require(all(monic_remainder(original[i], simple[j]["polynomial_descending"][::-1]) == [0]
                            for i in indices), "all omitted-prefix columns divisible by q")
                omitted_at = j
                break
        if omitted_at is None:
            expected[signature] = [i for i in range(len(deck))
                                   if all(diagonal[k][i]["resultant"] == 0
                                          or diagonal[k][i]["compatible_group_index"] == signature[k]
                                          for k in range(len(factors)))]
        else:
            omitted_cartesian.append({"compatible_class_index_by_factor": list(signature),
                                      "zero_target_factor_index": omitted_at})
    # The saved omitted-prefix list records only a prefix with no admissible
    # nonzero choice at all, rather than every missing Cartesian class choice.
    prefixes = {(): list(range(len(deck)))}
    omitted_prefix = []
    for position, factor in enumerate(factors):
        following = {}
        for signature, indices in prefixes.items():
            choices = sorted({diagonal[position][i]["compatible_group_index"] for i in indices} - {None})
            if not choices:
                allowed_zero = [i for i in indices if diagonal[position][i]["resultant"] == 0]
                require(all(monic_remainder(original[i], simple[position]["polynomial_descending"][::-1]) == [0]
                            for i in allowed_zero), "recorded empty-positive prefix has only q-divisible valid types")
                omitted_prefix.append({"factor_index": position, "prefix_class_index": list(signature),
                                       "reason": "No locally admissible nonzero class remains; zero types alone cannot attain the simple-factor target"})
            for choice in choices:
                following[signature + (choice,)] = [i for i in indices
                                                    if diagonal[position][i]["resultant"] == 0
                                                    or diagonal[position][i]["compatible_group_index"] == choice]
        prefixes = following
    require(prefixes == expected and omitted_prefix == saved["omitted_zero_target_prefix"],
            "exact recursive prefix records agree with independent Cartesian proof coverage")
    require(len(saved["joint_class"]) == len(expected), "complete joint branch count")
    seen, feasible, verified_groups = set(), [], []
    farkas_count = farkas_columns = fractional_count = 0
    for index, group in enumerate(saved["joint_class"]):
        signature = tuple(group["compatible_class_index_by_factor"])
        require(signature in expected and signature not in seen, "unique permitted full joint class signature")
        seen.add(signature)
        allowed = expected[signature]
        require(group["allowed_deletion_index"] == allowed, "entire zero-compatible allowed joint deck")
        configuration = group["configuration"]
        if configuration["status"] == "infeasible":
            certificate = [Q(value) for value in configuration["certificate"]]
            require(len(certificate) == dimension, "Farkas certificate dimension")
            require(all(sum(a * b for a, b in zip(certificate, deck[i])) >= 0 for i in allowed),
                    "all Farkas allowed-column signs")
            margin = sum(a * b for a, b in zip(certificate, target))
            require(margin < 0 and margin == Q(configuration["margin"]), "strict exact Farkas target sign")
            farkas_count += 1
            farkas_columns += len(allowed)
            verified_groups.append({"joint_class_index": index, "status": "infeasible",
                                    "verified_column_count": len(allowed), "margin": str(margin)})
        elif configuration["status"] == "rationally feasible":
            witness = configuration["witness"]
            indices = [row[0] for row in witness]
            counts = [Q(row[1]) for row in witness]
            require(len(indices) == len(set(indices)) and all(i in allowed for i in indices)
                    and all(value > 0 for value in counts) and sum(counts) == 59,
                    "positive rational count witness on allowed support")
            for j, wanted in enumerate(target):
                require(sum(value * deck[i][j] for i, value in zip(indices, counts)) == wanted,
                        "all full deletion-target coefficient equalities")
            fractional = any(value.denominator != 1 for value in counts)
            fractional_count += fractional
            feasible.append(index)
            verified_groups.append({"joint_class_index": index, "status": "rationally feasible",
                                    "verified_coefficient_count": dimension, "fractional_witness": fractional})
        else:
            raise ValueError("unknown joint configuration status")
    require(seen == set(expected) and saved["rationally_feasible_joint_class_index"] == feasible
            and saved["excluded"] == (not feasible), "all branches covered and complete parent conclusion")
    local = [i for i in range(len(deck)) if all(part[i]["sign_matches_derivative_resultant"]
                                              and part[i]["square_class_divides_derivative_norm"] for part in diagonal)]
    union = sorted({i for j in feasible for i in expected[tuple(saved["joint_class"][j]["compatible_class_index_by_factor"])]})
    require(local == saved["deletion_index_after_local_divisibility"]
            and union == saved["deletion_index_after_feasible_joint_class_union"]
            and set(union).issubset(local), "separate local and feasible-joint-union compression")
    require(saved["original_integer_normalization_used"] is True and saved["uses_prime_factorization"] is False,
            "original normalization and factorization-free scope flags")
    return {
        "source_id": saved["source_id"], "complete": True,
        "factor_certificate_coverage_complete": True, "joint_certificate_coverage_complete": True,
        "distinct_eigenvalue_count": dimension, "simple_factor_count": len(factors),
        "deletion_deck_size": len(deck), "factor_profile": factors,
        "verified_diagonal_resultant_count": sum(row["verified_diagonal_resultant_count"] for row in factors),
        "zero_resultant_count": sum(row["zero_resultant_count"] for row in factors),
        "sign_rejected_diagonal_count": sum(row["sign_rejected_diagonal_count"] for row in factors),
        "arithmetic_rejected_diagonal_count": sum(row["arithmetic_rejected_diagonal_count"] for row in factors),
        "locally_rejected_diagonal_count": sum(row["locally_rejected_diagonal_count"] for row in factors),
        "maximum_diagonal_resultant_bit_length": max(row["maximum_diagonal_resultant_bit_length"] for row in factors),
        "joint_class_count": len(expected), "omitted_zero_target_prefix_count": len(omitted_prefix),
        "omitted_cartesian_zero_target_class_count": len(omitted_cartesian),
        "omitted_cartesian_zero_target_class": omitted_cartesian,
        "verified_farkas_count": farkas_count, "verified_farkas_column_count": farkas_columns,
        "verified_rational_witness_count": len(feasible), "fractional_rational_witness_count": fractional_count,
        "verified_joint_class": verified_groups,
        "deletion_type_count_after_local_divisibility": len(local),
        "deletion_type_count_after_feasible_joint_class_union": len(union), "excluded": not feasible,
    }


def verify_metadata(meta, candidate, filename, digest):
    expected = {
        "source_id": candidate["source_id"], "complete": True,
        "record_file": filename, "record_sha256": digest,
        "ordinary_record_file": candidate["ordinary_record_file"],
        "ordinary_record_sha256": candidate["ordinary_record_sha256"],
        "simple_factor_count": len(candidate["factor_profile"]),
        "deletion_deck_size": candidate["deletion_deck_size"],
        "deletion_type_count_after_local_divisibility": len(candidate["deletion_index_after_local_divisibility"]),
        "deletion_type_count_after_feasible_joint_class_union": len(candidate["deletion_index_after_feasible_joint_class_union"]),
        "joint_class_count": len(candidate["joint_class"]),
        "rationally_feasible_joint_class_count": len(candidate["rationally_feasible_joint_class_index"]),
        "omitted_zero_target_prefix_count": len(candidate["omitted_zero_target_prefix"]),
        "excluded": candidate["excluded"], "elapsed_cpu_seconds": candidate["elapsed_cpu_seconds"],
    }
    require(meta == expected, "entire completed-parent metadata reconstruction")


def main():
    started = time.process_time()
    work = Path(__file__).resolve().parent
    manifest_name = "spectral_resultant_squareclass_screen.json"
    manifest_raw = (work / manifest_name).read_bytes()
    manifest = json.loads(manifest_raw)
    required = {
        "spectral_resultant_squareclass_profile.json", "spectral_resultant_squareclass_profile_audit.json",
        "spectral_resultant_squareclass_profile.py", "spectral_resultant_squareclass_profile_audit.py",
        "spectral_resultant_squareclass.md", "spectral_deletion_resume.json",
        "spectral_deletion_resume_audit.json", "spectral_general_enum.json", "upper_spectrum.py",
        "spectral_resultant_squareclass_screen.py",
    }
    require(set(manifest["input_sha256"]) == required, "exact ten-file screening input set")
    raw = {name: (work / name).read_bytes() for name in sorted(required)}
    hashes = {name: sha256(value).hexdigest() for name, value in raw.items()}
    require(hashes == manifest["input_sha256"], "all screening input byte hashes")
    fixed = {
        "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
        "spectral_resultant_squareclass_profile_audit.json": "6849ac7fd8edaa4ef09ebc785a50592ce1e0fbf09714ca74f8cd53961c8711d9",
        "spectral_resultant_squareclass_profile.py": "71cba36b28709ecf1a891c3e07ba2ae45faea346c62fb99cd8f25dcc64372703",
        "spectral_resultant_squareclass_profile_audit.py": "fbb95b370340380479148ae62b27b65762adf4e787edb9da943d3a16e97976c4",
        "spectral_resultant_squareclass.md": "e5816caeebf6072fd0507c6f42edab1330ff4a1b20a25d840b0cd7802109b21a",
        "spectral_deletion_resume.json": "77ad87bd6809693f91f754a3a455770f83249b7af32d629fcb116ba0edb26c08",
        "spectral_deletion_resume_audit.json": "19ca5c36ca395a6cbac05497c84d02b6ddd23a6cc5c32917d831bf60ef654797",
        "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    }
    require(all(hashes[name] == digest for name, digest in fixed.items()), "permanent profile and ordinary fingerprints")
    data = {name: json.loads(value) for name, value in raw.items() if name.endswith(".json")}
    profile = data["spectral_resultant_squareclass_profile.json"]
    profile_audit = data["spectral_resultant_squareclass_profile_audit.json"]
    require(profile_audit["audit_complete"] and profile_audit["factor_profile_complete"]
            and profile["factor_profile_complete"] and profile["completed_factor_profile_count"] == 577
            and profile_audit["selected_source_id"] == profile["selected_source_id"],
            "complete independently audited 577-spectrum fixed profile")
    require(all(hashes[name] == value for name, value in profile_audit["artifact_sha256"].items()),
            "independent profile audit artifact linkage")
    helper_names = profile_audit["independent_helper_sha256"]
    helper_hashes = {name: sha256((work / name).read_bytes()).hexdigest() for name in helper_names}
    require(helper_hashes == helper_names, "frozen elementary polynomial auditor helper")
    precedent_hashes = {name: sha256((work / name).read_bytes()).hexdigest()
                        for name in profile_audit["input_sha256"]}
    require(precedent_hashes == profile_audit["input_sha256"] == profile["input_sha256"],
            "all fixed-set precedent fingerprints preserved without replaying their mathematics")
    profile_rows = {row["source_id"]: row for row in profile["candidate"]}
    audited_profile_rows = {row["source_id"]: row for row in profile_audit["candidate"]}
    irreducible = {tuple(row["polynomial_descending"]) for row in profile_audit["irreducible_factor"]
                   if row["irreducible"] is True}
    selected = sorted((row["source_id"] for row in profile["candidate"]
                       if any(factor["simple"] for factor in row["factor"])
                       and all(factor["degree"] >= 3 for factor in row["factor"] if factor["simple"])),
                      key=lambda value: (profile_rows[value]["deletion_deck_size"], value))
    require(selected == sorted((row["source_id"] for row in profile["candidate"] if row["high_degree_only"]),
                               key=lambda value: (profile_rows[value]["deletion_deck_size"], value))
            == manifest["selected_source_id"] and len(selected) == manifest["selected_count"] == 258
            and sum(profile_rows[i]["simple_factor_count"] for i in selected)
            == manifest["selected_simple_factor_count"] == 271, "exact 258-parent high-degree-only selected scope")
    for source_id in selected:
        row, audited = profile_rows[source_id], audited_profile_rows[source_id]
        require(audited["complete"] and audited["high_degree_only"] and row["factor"] == audited["factor"]
                and all(tuple(factor["polynomial_descending"]) in irreducible for factor in row["factor"]),
                "selected factor irreducibility and multiplicity provenance")
    require(manifest["fragment_complete"] is True and manifest["assessment_complete"] is True
            and manifest["completed_count"] == 258 and manifest["completed_source_id"] == selected
            and [row["source_id"] for row in manifest["candidate"]] == selected
            and manifest["pending_source_id"] == [] and manifest["interrupted_source_id"] is None
            and manifest["interrupted_candidate_cpu_seconds"] is None,
            "all 258 complete parents in the single finished fragment")
    ordinary = data["spectral_deletion_resume.json"]
    previous = data["spectral_deletion_resume_audit.json"]
    source = data["spectral_general_enum.json"]
    require(previous["complete"] and previous["manifest_sha256"] == hashes["spectral_deletion_resume.json"]
            and previous["source_sha256"] == ordinary["source_sha256"] == hashes["spectral_general_enum.json"]
            and ordinary["completed_unique_count"] == previous["complete_record_count"] == 1214
            and len(ordinary["rationally_feasible_source_id"]) == previous["rationally_feasible_count"] == 642
            and set(selected) <= set(ordinary["rationally_feasible_source_id"]), "ordinary audited source linkage")
    ordinary_rows = {row["source_id"][0]: row for row in ordinary["candidate"] if row["complete"]}
    previous_rows = {row["spectrum_key"]: row for row in previous["candidate"]}
    require(norm_determinant([-3, 1], [5, 2, 1])[0] == 20
            and norm_determinant([1, 0, 1], [0, 1])[0] == 1
            and norm_determinant([1, 0, 1], [2, 1])[0] == 5,
            "multiplication determinant orientation and small norm checks")
    answer, checkpoint_hashes, ordinary_hashes = [], {}, {}
    for meta in manifest["candidate"]:
        source_id = meta["source_id"]
        filename = "spectral_resultant_squareclass_screen_record/source-" + str(source_id) + ".json"
        require(meta["complete"] is True and meta["record_file"] == filename, "complete parent checkpoint path")
        checkpoint_raw = (work / filename).read_bytes()
        checkpoint_hash = sha256(checkpoint_raw).hexdigest()
        require(checkpoint_hash == meta["record_sha256"], "complete checkpoint byte hash")
        checkpoint = json.loads(checkpoint_raw)
        require(checkpoint["format"] == 1 and checkpoint["complete"] is True
                and checkpoint["source_id"] == source_id and checkpoint["input_sha256"] == hashes,
                "checkpoint completion, identity, and frozen input binding")
        candidate = checkpoint["candidate"]
        require(candidate["source_id"] == source_id, "inner parent identity")
        verify_metadata(meta, candidate, filename, checkpoint_hash)
        row, old = profile_rows[source_id], ordinary_rows[source_id]
        coefficient = source["polynomial"][source_id - 1]["coefficient"]
        key = sha256(json.dumps(coefficient, separators=(",", ":")).encode()).hexdigest()
        checked = previous_rows[key]
        require(old["spectrum_key"] == key and old["source_id"] == checked["source_id"] == [source_id]
                and old["configuration_status"] == checked["status"] == "rationally feasible",
                "ordinary source identity and rational status")
        ordinary_name = candidate["ordinary_record_file"]
        ordinary_raw = (work / ordinary_name).read_bytes()
        ordinary_hash = sha256(ordinary_raw).hexdigest()
        require(ordinary_name == meta["ordinary_record_file"] == row["ordinary_record_file"] == old["record_file"]
                and ordinary_hash == candidate["ordinary_record_sha256"] == meta["ordinary_record_sha256"]
                == row["ordinary_record_sha256"] == checked["record_sha256"], "ordinary path and five-way byte-hash binding")
        record = json.loads(ordinary_raw)
        require(record["complete"] and record["configuration"]["status"] == "rationally feasible"
                and record["F_coefficient"] == coefficient and record["spectrum_key"] == key
                and record["deck_size"] == old["deck_size"] == checked["deck_size"], "complete ordinary source record")
        rebuilt = rebuild_parent(coefficient, row)
        verified = audit_parent(candidate, row, record, rebuilt, irreducible)
        verified.update({"record_file": filename, "record_sha256": checkpoint_hash,
                         "ordinary_record_file": ordinary_name, "ordinary_record_sha256": ordinary_hash})
        answer.append(verified)
        checkpoint_hashes[filename] = checkpoint_hash
        ordinary_hashes[ordinary_name] = ordinary_hash
    directory = work / "spectral_resultant_squareclass_screen_record"
    require({str(path.relative_to(work)) for path in directory.glob("*.json")} == set(checkpoint_hashes),
            "all 258 complete checkpoint files exactly represented")
    temporaries = sorted(str(path.relative_to(work)) for path in directory.glob("*.tmp"))
    require(temporaries == [], "no incomplete checkpoint temporary remains")
    excluded = sorted(row["source_id"] for row in answer if row["excluded"])
    retained = sorted(row["source_id"] for row in answer if not row["excluded"])
    require(excluded == manifest["excluded_source_id"] and len(excluded) == 236
            and retained == manifest["retained_source_id"] ==
            [41, 60, 69, 82, 94, 103, 111, 126, 168, 174, 181, 230, 237, 256, 258, 266, 324, 447, 510, 660, 1191, 1519],
            "236 complete parent exclusions and 22 retained parents")
    counters = ["simple_factor_count", "verified_diagonal_resultant_count", "zero_resultant_count",
                "sign_rejected_diagonal_count", "arithmetic_rejected_diagonal_count",
                "locally_rejected_diagonal_count", "joint_class_count", "omitted_zero_target_prefix_count",
                "omitted_cartesian_zero_target_class_count", "verified_farkas_count", "verified_farkas_column_count",
                "verified_rational_witness_count", "fractional_rational_witness_count",
                "deletion_type_count_after_local_divisibility", "deletion_type_count_after_feasible_joint_class_union"]
    summary = {key: sum(row[key] for row in answer) for key in counters}
    deck_total = sum(row["deletion_deck_size"] for row in answer)
    require(summary["simple_factor_count"] == manifest["completed_simple_factor_count"] == 271
            and deck_total == manifest["completed_deletion_deck_total_size"] == 213306
            and summary["verified_diagonal_resultant_count"] == manifest["completed_diagonal_resultant_count"] == 224695,
            "complete parent/factor/deck/norm coverage totals")
    require(summary["joint_class_count"] == manifest["joint_class_count"] == 1867
            and summary["verified_farkas_count"] == 1843
            and summary["verified_rational_witness_count"] == manifest["rationally_feasible_joint_class_count"] == 24
            and summary["omitted_zero_target_prefix_count"] == manifest["omitted_zero_target_prefix_count"] == 0,
            "all saved joint certificates and omitted-prefix counters")
    require(summary["deletion_type_count_after_local_divisibility"]
            == manifest["deletion_type_count_after_local_divisibility"] == 6375
            and summary["deletion_type_count_after_feasible_joint_class_union"]
            == manifest["deletion_type_count_after_feasible_joint_class_union"] == 329,
            "both exact compression stages")
    require(manifest["uses_prime_factorization"] is False and 0 < manifest["budget_cpu_seconds"] <= 58
            and 0 < manifest["elapsed_cpu_seconds_including_import"] < 60
            and sum(row["elapsed_cpu_seconds"] for row in manifest["candidate"])
            == manifest["complete_candidate_cpu_seconds"] <= manifest["elapsed_cpu_seconds_including_import"],
            "single authorized fragment and reported total CPU accounting")
    output = {
        "audit_complete": True, "audited_assessment_complete": True,
        "independent_standard_library_verifier": True, "imports_producer_sage_or_lp_solver": False,
        "linear_programs_run": False, "deletion_decks_reenumerated": False, "uses_prime_factorization": False,
        "resultant_method": "Determinant of multiplication on the monic integer polynomial quotient, with exact Bareiss elimination",
        "artifact_sha256": {manifest_name: sha256(manifest_raw).hexdigest(),
                            Path(__file__).name: sha256(Path(__file__).read_bytes()).hexdigest()},
        "input_sha256": hashes, "independent_helper_sha256": helper_hashes,
        "profile_precedent_sha256": precedent_hashes,
        "checkpoint_sha256": checkpoint_hashes, "ordinary_record_sha256": ordinary_hashes,
        "selected_count": 258, "selected_source_id": selected,
        "completed_count": 258, "completed_source_id": selected,
        "pending_source_id": [], "interrupted_source_id": None,
        "ordinary_record_bodies_read_count": 258,
        "complete_checkpoint_discovery_matches_manifest": True, "checkpoint_file_count": 258,
        "ignored_temporary_file": temporaries, "verified_fragment_count": 1,
        "fragment_reported_total_cpu_seconds": manifest["elapsed_cpu_seconds_including_import"],
        "completed_deletion_deck_total_size": deck_total, **summary,
        "maximum_diagonal_resultant_bit_length": max(row["maximum_diagonal_resultant_bit_length"] for row in answer),
        "excluded_count": len(excluded), "excluded_source_id": excluded,
        "retained_count": len(retained), "retained_source_id": retained,
        "candidate": answer, "elapsed_cpu_seconds": time.process_time() - started,
        "limitation": "All 258 authorized high-degree-only parents and their 271 simple factors are audited. The 236 exclusions have complete exact certificates; the 22 retained parents have only necessary rational count witnesses. The other 319 profile spectra were not screened or read as deletion bodies.",
    }
    (work / "spectral_resultant_squareclass_screen_audit.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items()
                      if key not in ("candidate", "checkpoint_sha256", "ordinary_record_sha256",
                                     "selected_source_id", "completed_source_id", "excluded_source_id")}, indent=2))


if __name__ == "__main__":
    main()
