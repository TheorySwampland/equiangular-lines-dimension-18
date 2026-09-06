"""Independent exact audit of the finite factor/CRT profile, without LPs.

Polynomial reconstruction and CRT checks use rational standard-library
arithmetic. Sage is used only to certify irreducibility of the supplied factors
of degree at least three; no producer module or deletion record is imported.
"""

from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from math import comb, gcd, isqrt
from pathlib import Path
import json
import time


def require(condition, message):
    if not condition:
        raise ValueError(message)


def trim(polynomial):
    polynomial = list(polynomial)
    while len(polynomial) > 1 and polynomial[-1] == 0:
        polynomial.pop()
    return polynomial


def multiply(left, right):
    answer = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            answer[i + j] += a * b
    return trim(answer)


def quotient_remainder(numerator, denominator):
    numerator = trim([Q(value) for value in numerator])
    denominator = trim([Q(value) for value in denominator])
    require(denominator != [0], "division by zero polynomial")
    if len(numerator) < len(denominator):
        return [Q(0)], numerator
    quotient = [Q(0)] * (len(numerator) - len(denominator) + 1)
    while numerator != [0] and len(numerator) >= len(denominator):
        shift = len(numerator) - len(denominator)
        scale = numerator[-1] / denominator[-1]
        quotient[shift] = scale
        for j, value in enumerate(denominator):
            numerator[shift + j] -= scale * value
        numerator = trim(numerator)
    return trim(quotient), numerator


def exact_quotient(numerator, denominator):
    quotient, remainder = quotient_remainder(numerator, denominator)
    require(remainder == [0], "inexact polynomial quotient")
    return quotient


def derivative(polynomial):
    return trim([i * polynomial[i] for i in range(1, len(polynomial))] or [0])


def polynomial_gcd(left, right):
    left, right = trim(left), trim(right)
    while right != [0]:
        _, remainder = quotient_remainder(left, right)
        left, right = right, remainder
        if right != [0]:
            right = [value / right[-1] for value in right]
    return [Q(value) / left[-1] for value in left]


def evaluate(polynomial, point):
    answer = 0
    for value in reversed(polynomial):
        answer = answer * point + value
    return answer


def affine(polynomial, scale, shift):
    answer = [0] * len(polynomial)
    for power, value in enumerate(polynomial):
        for j in range(power + 1):
            answer[j] += value * comb(power, j) * scale ** j * shift ** (power - j)
    return trim(answer)


def integers(polynomial):
    require(all(Q(value).denominator == 1 for value in polynomial), "integral polynomial")
    return [int(value) for value in polynomial]


def reduced_characteristic(coefficient):
    # The source stores descending F, with leading coefficient 2 and degree 17.
    # chi_S=(x+5)^41 R; R=2^17 t F(t), t=(x-11)/2, is monic of degree 18.
    normalized = [0] + list(reversed(coefficient))
    result = integers([2 ** 17 * value for value in affine(normalized, Q(1, 2), Q(-11, 2))])
    require(len(result) == 19 and result[-1] == 1 and evaluate(result, -5) != 0,
            "degree-18 residual characteristic factor and exact minus-five multiplicity")
    return result


def certify_irreducible_factors(factors):
    from sage.all import QQ, PolynomialRing

    ring = PolynomialRing(QQ, "z")
    certified = []
    for descending in sorted(factors, key=lambda value: (len(value), value)):
        degree = len(descending) - 1
        require(descending[0] == 1 and degree >= 1, "monic positive-degree factor")
        if degree == 1:
            method = "degree one"
            extra = {}
        elif degree == 2:
            discriminant = descending[1] ** 2 - 4 * descending[2]
            require(discriminant > 0 and isqrt(discriminant) ** 2 != discriminant,
                    "positive nonsquare quadratic discriminant")
            method = "positive nonsquare integer discriminant"
            extra = {"discriminant": discriminant}
        else:
            require(bool(ring(list(reversed(descending))).is_irreducible()),
                    "irreducible higher-degree rational factor")
            method = "Sage QQ polynomial is_irreducible"
            extra = {}
        certified.append({"polynomial_descending": list(descending), "degree": degree,
                          "irreducible": True, "method": method, **extra})
    return certified


def main():
    started = time.process_time()
    work = Path(__file__).resolve().parent
    profile_name = "spectral_low_rank_projection_profile.json"
    producer_name = "spectral_low_rank_projection_profile.py"
    raw_profile = (work / profile_name).read_bytes()
    profile = json.loads(raw_profile)
    fixed = {
        "spectral_deletion_resume.json": "77ad87bd6809693f91f754a3a455770f83249b7af32d629fcb116ba0edb26c08",
        "spectral_deletion_resume_audit.json": "19ca5c36ca395a6cbac05497c84d02b6ddd23a6cc5c32917d831bf60ef654797",
        "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    }
    raw = {name: (work / name).read_bytes() for name in fixed}
    hashes = {name: sha256(value).hexdigest() for name, value in raw.items()}
    require(hashes == fixed == profile["input_sha256"], "fixed input hashes")
    require(sha256(raw_profile).hexdigest() == "1905126dfad6e37d012d7349149366f788407c2abaaf22a1c104b9fd64549c93",
            "profile fingerprint")
    manifest, previous, source = [json.loads(raw[name]) for name in fixed]
    require(manifest["completed_unique_count"] == previous["complete_record_count"] == 1214
            and len(manifest["rationally_feasible_source_id"]) == previous["rationally_feasible_count"] == 642,
            "final ordinary 1214/642 state")
    require(previous["complete"] and previous["manifest_sha256"] == hashes["spectral_deletion_resume.json"]
            and previous["source_sha256"] == manifest["source_sha256"] == hashes["spectral_general_enum.json"],
            "ordinary audited source binding")
    require(source["complete"] and source["polynomial_count"] == len(source["polynomial"]) == 1718,
            "complete 1718-polynomial source")
    ordinary = {row["source_id"][0]: row for row in manifest["candidate"] if row["complete"]}
    old_audit = {row["spectrum_key"]: row for row in previous["candidate"]}
    rational_ids = manifest["rationally_feasible_source_id"]
    require(len(rational_ids) == len(set(rational_ids))
            and sorted(rational_ids) == sorted(row["source_id"][0] for row in ordinary.values()
                                              if row["configuration_status"] == "rationally feasible"),
            "complete ordinary rational survivor selection")
    selected, simple, rebuilt, classification = [], [], {}, []
    for source_id in rational_ids:
        characteristic = reduced_characteristic(source["polynomial"][source_id - 1]["coefficient"])
        differentiated = derivative(characteristic)
        # The absolute row sum of a 59 by 59 Seidel matrix is 58.
        roots = [value for value in range(-58, 59)
                 if evaluate(characteristic, value) == 0 and evaluate(differentiated, value) != 0]
        classification.append({"source_id": source_id, "simple_integer_eigenvalue": roots})
        if roots:
            simple.append(source_id)
        else:
            selected.append(source_id)
            radical = exact_quotient(characteristic, polynomial_gcd(characteristic, differentiated))
            minimal = integers(multiply([5, 1], radical))
            require(len(polynomial_gcd(minimal, derivative(minimal))) == 1, "squarefree minimal polynomial")
            rebuilt[source_id] = characteristic, minimal
    require(selected == profile["selected_source_id"]
            == [row["source_id"] for row in profile["candidate"]]
            and len(selected) == profile["completed_count"] == profile["no_simple_integer_root_spectrum_count"] == 353,
            "complete independent no-simple-integer selection")
    require(len(simple) == profile["simple_integer_root_spectrum_count"] == 289
            and profile["ordinary_rational_count"] == 642 and profile["classification_complete"]
            and profile["quadratic_projector_profile_complete"] and profile["interrupted_stage"] is None
            and profile["interrupted_source_id"] is None, "profile completion flags")
    factors = {tuple(item["polynomial_descending"]) for row in profile["candidate"] for item in row["factor"]}
    irreducibility = certify_irreducible_factors(factors)
    answer, rank_two, rank_histogram = [], [], Counter()
    for row in profile["candidate"]:
        source_id = row["source_id"]
        characteristic, minimal = rebuilt[source_id]
        coefficient = source["polynomial"][source_id - 1]["coefficient"]
        key = sha256(json.dumps(coefficient, separators=(",", ":")).encode()).hexdigest()
        meta, checked = ordinary[source_id], old_audit[key]
        require(meta["spectrum_key"] == checked["spectrum_key"] == key
                and meta["source_id"] == checked["source_id"] == [source_id]
                and meta["configuration_status"] == checked["status"] == "rationally feasible",
                "ordinary row spectrum identity and status")
        require(row["ordinary_record_file"] == meta["record_file"]
                and row["ordinary_record_sha256"] == checked["record_sha256"]
                and row["deletion_deck_size"] == meta["deck_size"] == checked["deck_size"],
                "deletion metadata bound without reading record body")
        require(row["minimal_polynomial_descending"] == minimal[::-1]
                and row["distinct_eigenvalue_count"] == meta["distinct_eigenvalue_count"] == len(minimal) - 1,
                "independently reconstructed minimal polynomial")
        factor_product, radical_product, quadratics = [1], [5, 1], []
        seen = set()
        for item in row["factor"]:
            factor = list(reversed(item["polynomial_descending"]))
            degree, multiplicity = len(factor) - 1, item["multiplicity"]
            require(tuple(factor) not in seen and isinstance(multiplicity, int) and multiplicity >= 1
                    and item["degree"] == degree and item["projection_rank"] == degree * multiplicity,
                    "distinct factor degrees, multiplicities, and ranks")
            seen.add(tuple(factor))
            radical_product = multiply(radical_product, factor)
            for _ in range(multiplicity):
                factor_product = multiply(factor_product, factor)
            if degree == 2:
                quadratics.append((factor, multiplicity))
        require(factor_product == characteristic and radical_product == minimal,
                "full irreducible factor product and multiplicity reconstruction")
        require(len(quadratics) == len(row["quadratic_projection"]), "all quadratic factors profiled")
        projections = []
        for (quadratic, multiplicity), projection in zip(quadratics, row["quadratic_projection"]):
            require(projection["quadratic_descending"] == quadratic[::-1]
                    and projection["factor_multiplicity"] == multiplicity
                    and projection["projection_rank"] == 2 * multiplicity, "quadratic projector identity")
            polynomial = list(reversed(projection["integer_projector_polynomial_descending"]))
            denominator = projection["denominator_N"]
            require(isinstance(denominator, int) and denominator > 0 and len(polynomial) < len(minimal)
                    and all(isinstance(value, int) for value in polynomial), "reduced integral projector polynomial")
            complement = exact_quotient(minimal, quadratic)
            require(quotient_remainder(polynomial, quadratic)[1] == [denominator]
                    and quotient_remainder(polynomial, complement)[1] == [0], "two CRT residue identities")
            square = multiply(polynomial, polynomial)
            for i, value in enumerate(polynomial):
                square[i] -= denominator * value
            require(quotient_remainder(square, minimal)[1] == [0], "P squared equals N P modulo m")
            common = denominator
            for value in polynomial:
                common = gcd(common, value)
            require(common == 1, "minimal positive coefficient-clearing denominator")
            require(projection["projector_polynomial_mod_two_at_zero_one"]
                    == [evaluate(polynomial, point) % 2 for point in (0, 1)], "projector mod-two evaluations")
            rank_histogram[2 * multiplicity] += 1
            verified = {"quadratic_descending": quadratic[::-1], "factor_multiplicity": multiplicity,
                        "projection_rank": 2 * multiplicity, "denominator_N": denominator,
                        "crt_identity_verified": True, "coefficient_denominator_minimal": True}
            projections.append(verified)
            if multiplicity == 1:
                rank_two.append((row, projection))
        answer.append({"source_id": source_id, "complete": True,
                       "distinct_eigenvalue_count": len(minimal) - 1,
                       "factor_product_and_multiplicity_verified": True,
                       "deletion_deck_size": row["deletion_deck_size"],
                       "ordinary_record_file": row["ordinary_record_file"],
                       "ordinary_record_sha256": row["ordinary_record_sha256"],
                       "quadratic_projection": projections})
    applicable = sorted({row["source_id"] for row, _ in rank_two})
    denominators = [projection["denominator_N"] for _, projection in rank_two]
    histogram = {str(key): value for key, value in sorted(Counter(denominators).items())}
    rank_histogram = {str(key): value for key, value in sorted(rank_histogram.items())}
    deck_total = sum(row["deletion_deck_size"] for row in answer if row["source_id"] in applicable)
    weighted_deck = sum(row["deletion_deck_size"] for row, _ in rank_two)
    examples = sorted(rank_two, key=lambda pair: (pair[0]["deletion_deck_size"], pair[1]["denominator_N"], pair[0]["source_id"]))
    cheapest = [{"source_id": row["source_id"], "deletion_deck_size": row["deletion_deck_size"],
                 "quadratic_descending": projection["quadratic_descending"], "N": projection["denominator_N"]}
                for row, projection in examples[:20]]
    require(applicable == profile["rank_two_applicable_source_id"]
            and len(applicable) == profile["rank_two_applicable_spectrum_count"] == 95
            and len(rank_two) == profile["rank_two_projection_count"] == 99, "rank-two applicability totals")
    require(deck_total == profile["rank_two_applicable_deletion_deck_total_size"] == 55635
            and weighted_deck == profile["rank_two_projection_weighted_deletion_deck_total_size"] == 57129,
            "rank-two deck metadata totals")
    require(rank_histogram == profile["quadratic_projection_rank_histogram"] == {"2": 99, "4": 14}
            and histogram == profile["rank_two_N_histogram"]
            and min(denominators) == profile["rank_two_N_minimum"] == 7040
            and max(denominators) == profile["rank_two_N_maximum"] == 5943808
            and cheapest == profile["cheapest_rank_two_instance"], "all profile aggregate fields")
    require(profile["deletion_record_bodies_read"] is False and profile["configuration_screens_run"] is False
            and 0 < profile["elapsed_cpu_seconds_including_import"] < profile["timer_cpu_seconds"] == 8,
            "bounded profile scope and reported CPU")
    output = {
        "audit_complete": True, "profile_classification_complete": True,
        "quadratic_projector_profile_complete": True,
        "independent_rational_polynomial_arithmetic": True,
        "sage_use": "Irreducibility only for supplied rational factors of degree at least three",
        "imports_producer_or_lp_solver": False, "deletion_record_bodies_read": False,
        "configuration_screens_run": False,
        "artifact_sha256": {profile_name: sha256(raw_profile).hexdigest(),
                            producer_name: sha256((work / producer_name).read_bytes()).hexdigest(),
                            Path(__file__).name: sha256(Path(__file__).read_bytes()).hexdigest()},
        "input_sha256": hashes, "ordinary_rational_count": 642,
        "simple_integer_root_spectrum_count": len(simple), "simple_integer_root_source_id": simple,
        "no_simple_integer_root_spectrum_count": len(selected), "selected_source_id": selected,
        "completed_count": len(answer), "source_classification": classification,
        "distinct_irreducible_factor_count": len(irreducibility),
        "irreducible_factor": irreducibility,
        "rank_two_applicable_source_id": applicable, "rank_two_applicable_spectrum_count": len(applicable),
        "rank_two_projection_count": len(rank_two), "quadratic_projection_rank_histogram": rank_histogram,
        "rank_two_applicable_deletion_deck_total_size": deck_total,
        "rank_two_projection_weighted_deletion_deck_total_size": weighted_deck,
        "rank_two_N_minimum": min(denominators), "rank_two_N_maximum": max(denominators),
        "candidate": answer, "elapsed_cpu_seconds_including_sage_import": time.process_time() - started,
        "limitation": "This verifies the finite algebraic profile and bound deletion metadata only; it does not screen any deletion deck or establish any matrix realization.",
    }
    (work / "spectral_low_rank_projection_profile_audit.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items()
                      if key not in ("candidate", "source_classification", "irreducible_factor",
                                     "selected_source_id", "simple_integer_root_source_id",
                                     "rank_two_applicable_source_id")}, indent=2))


if __name__ == "__main__":
    main()
