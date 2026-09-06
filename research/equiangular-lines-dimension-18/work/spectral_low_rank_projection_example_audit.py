"""Standalone exact audit of source 9 using Laurent resolvent moments only."""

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



def moments(numerator, denominator, maximum):
    degree = len(denominator) - 1
    require(denominator[-1] == 1 and len(numerator) <= degree, "proper monic resolvent")
    answer = []
    for k in range(maximum + 1):
        position = degree - 1 - k
        value = numerator[position] if 0 <= position < len(numerator) else 0
        for j in range(1, min(k, degree) + 1):
            value -= denominator[degree - j] * answer[k - j]
        answer.append(value)
    return answer


def squarefree_part(value):
    require(isinstance(value, int) and value >= 0, "nonnegative integer area square")
    if value == 0:
        return 0
    # Trial division is cheap for the twelve explicitly authorized values.
    remaining, result, prime = value, 1, 2
    while prime * prime <= remaining:
        parity = 0
        while remaining % prime == 0:
            remaining //= prime
            parity ^= 1
        if parity:
            result *= prime
        prime = 3 if prime == 2 else prime + 2
    if remaining > 1:
        result *= remaining
    return result


def main():
    started = time.process_time()
    work = Path(__file__).resolve().parent
    example_name = "spectral_low_rank_projection_example.json"
    profile_name = "spectral_low_rank_projection_profile.json"
    raw_example = (work / example_name).read_bytes()
    raw_profile = (work / profile_name).read_bytes()
    example, profile = json.loads(raw_example), json.loads(raw_profile)
    require(example["assessment_complete"] and example["source_id"] == 9
            and example["projection_rank"] == 2 and example["deletion_deck_size"] == 12,
            "exact one-instance audit scope")
    require(example["profile_file"] == profile_name
            and example["profile_sha256"] == sha256(raw_profile).hexdigest()
            == "1905126dfad6e37d012d7349149366f788407c2abaaf22a1c104b9fd64549c93",
            "fixed profile binding")
    fixed = {
        "spectral_deletion_resume.json": "77ad87bd6809693f91f754a3a455770f83249b7af32d629fcb116ba0edb26c08",
        "spectral_deletion_resume_audit.json": "19ca5c36ca395a6cbac05497c84d02b6ddd23a6cc5c32917d831bf60ef654797",
        "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    }
    raw = {name: (work / name).read_bytes() for name in fixed}
    hashes = {name: sha256(value).hexdigest() for name, value in raw.items()}
    require(hashes == fixed == profile["input_sha256"], "all fixed source hashes")
    manifest, previous, source = [json.loads(raw[name]) for name in fixed]
    require(previous["complete"] and previous["manifest_sha256"] == hashes["spectral_deletion_resume.json"]
            and previous["source_sha256"] == manifest["source_sha256"] == hashes["spectral_general_enum.json"],
            "ordinary source/audit binding")
    coefficient = source["polynomial"][8]["coefficient"]
    key = sha256(json.dumps(coefficient, separators=(",", ":")).encode()).hexdigest()
    meta = next(row for row in manifest["candidate"] if row["source_id"] == [9])
    checked = next(row for row in previous["candidate"] if row["source_id"] == [9])
    profile_row = next(row for row in profile["candidate"] if row["source_id"] == 9)
    require(meta["spectrum_key"] == checked["spectrum_key"] == key and meta["complete"]
            and meta["configuration_status"] == checked["status"] == "rationally feasible",
            "ordinary source-9 identity and completion")
    record_name = example["ordinary_record_file"]
    record_raw = (work / record_name).read_bytes()
    record_hash = sha256(record_raw).hexdigest()
    require(record_name == meta["record_file"] == profile_row["ordinary_record_file"]
            and record_hash == example["ordinary_record_sha256"] == profile_row["ordinary_record_sha256"]
            == checked["record_sha256"], "record path and four-way byte-hash binding")
    record = json.loads(record_raw)
    require(record["complete"] and record["configuration"]["status"] == "rationally feasible"
            and record["F_coefficient"] == coefficient and record["spectrum_key"] == key
            and record["deck_size"] == meta["deck_size"] == checked["deck_size"]
            == profile_row["deletion_deck_size"] == len(record["deck"]) == 12,
            "complete source-9 twelve-type deletion record")
    characteristic = reduced_characteristic(coefficient)
    minimal = integers(multiply([5, 1], exact_quotient(
        characteristic, polynomial_gcd(characteristic, derivative(characteristic)))))
    require(minimal[::-1] == profile_row["minimal_polynomial_descending"], "independent minimal polynomial")
    projection = next(row for row in profile_row["quadratic_projection"] if row["projection_rank"] == 2)
    quadratic = list(reversed(example["quadratic_descending"]))
    require(example["quadratic_descending"] == projection["quadratic_descending"] == [1, -19, 82],
            "exact quadratic")
    discriminant = quadratic[1] ** 2 - 4 * quadratic[0]
    require(discriminant == 33 and isqrt(discriminant) ** 2 != discriminant, "irreducible real quadratic")
    divided = exact_quotient(characteristic, quadratic)
    require(quotient_remainder(divided, quadratic)[1] != [0], "quadratic multiplicity exactly one")
    denominator = example["denominator_N"]
    polynomial = list(reversed(example["integer_projector_polynomial_descending"]))
    require(denominator == projection["denominator_N"] == 38784
            and polynomial[::-1] == projection["integer_projector_polynomial_descending"]
            and len(polynomial) < len(minimal), "reduced integer CRT polynomial")
    require(quotient_remainder(polynomial, quadratic)[1] == [denominator]
            and quotient_remainder(polynomial, exact_quotient(minimal, quadratic))[1] == [0],
            "both CRT residues")
    square = multiply(polynomial, polynomial)
    for i, value in enumerate(polynomial):
        square[i] -= denominator * value
    require(quotient_remainder(square, minimal)[1] == [0], "P squared equals N P modulo m")
    common = denominator
    for value in polynomial:
        common = gcd(common, value)
    require(common == 1, "minimal positive coefficient-clearing denominator")
    dimension = len(minimal) - 1
    degree = dimension - 1
    require([Q(value, 2 ** dimension) for value in affine(minimal, 2, 11)][::-1]
            == [Q(value) for value in record["squarefree"]], "record normalized squarefree polynomial")
    repeated_minus_five = [1]
    for _ in range(41):
        repeated_minus_five = multiply(repeated_minus_five, [5, 1])
    full = multiply(repeated_minus_five, characteristic)
    repeated = integers(exact_quotient(full, minimal))
    reduced_target = integers(exact_quotient(derivative(full), repeated))
    target = [Q(value, 2 ** degree) for value in reversed(affine(reduced_target, 2, 11))]
    require(target == [Q(value) for value in record["target"]] and target[0] == 59,
            "independent full derivative target")
    def diagonal_functionals(h):
        sequence = moments(h, minimal, len(polynomial))
        a = sum(value * sequence[i] for i, value in enumerate(polynomial))
        b = sum(value * sequence[i + 1] for i, value in enumerate(polynomial))
        return a, b, sequence
    a_weights, b_weights = [], []
    for power in range(degree, -1, -1):
        h = [2 ** degree * value for value in affine([0] * power + [1], Q(1, 2), Q(-11, 2))]
        a, b, _ = diagonal_functionals(h)
        a_weights.append(a)
        b_weights.append(b)
    require(a_weights == [Q(value) for value in example["A_coefficient_functional_descending"]]
            and b_weights == [Q(value) for value in example["B_coefficient_functional_descending"]],
            "both full coefficient functionals independently reconstructed by moments")
    diagonal = []
    for index, normalized in enumerate(record["deck"]):
        require(len(normalized) == dimension and normalized[0] == 1, "normalized deletion degree")
        h = integers([2 ** degree * value for value in affine(
            list(reversed(normalized)), Q(1, 2), Q(-11, 2))])
        a, b, sequence = diagonal_functionals(h)
        require(sequence[:3] == [1, 0, 58], "first three Seidel diagonal moments")
        require(Q(a).denominator == Q(b).denominator == 1, "integer projector diagonals")
        a, b = int(a), int(b)
        c = -quadratic[1] * a * b - b * b - quadratic[0] * a * a
        require(0 <= a <= denominator and c >= 0 and (a == 0) == (c == 0)
                and (a != 0 or b == 0), "rank-two positivity and zero conditions")
        diagonal.append({"deletion_index": index, "A": a, "B": b, "C": c,
                         "squarefree_class": squarefree_part(c)})
    require(diagonal == example["diagonal"], "all twelve A/B/C and square-class rows")
    classes = sorted({row["squarefree_class"] for row in diagonal} - {0})
    zero = [row["deletion_index"] for row in diagonal if row["A"] == 0]
    require(classes == example["positive_squarefree_class"]
            and zero == example["zero_projection_deletion_index"] == []
            and classes == [303, 2222, 3131, 3434, 3737, 9393, 9797, 17574, 20301],
            "all nine positive classes and no zero types")
    require([row["squarefree_class"] for row in example["branch"]] == classes, "complete class branch coverage")
    branches, surviving = [], []
    for branch in example["branch"]:
        delta = branch["squarefree_class"]
        allowed = [row["deletion_index"] for row in diagonal if row["squarefree_class"] in (0, delta)]
        reject = denominator % delta != 0
        require(branch["allowed_deletion_index"] == allowed
                and branch["excluded_by_trace_divisibility"] == reject, "class support and divisibility")
        if reject:
            require(branch["configuration"] is None and branch["excluded"] is True,
                    "arithmetic branch rejection without LP")
            branches.append({"squarefree_class": delta, "allowed_deletion_index": allowed,
                             "excluded": True, "certificate": "square class does not divide N"})
            continue
        require(delta == 303 and allowed == [0, 4, 5, 9]
                and branch["configuration"]["status"] == "rationally feasible" and not branch["excluded"],
                "unique surviving square-class branch")
        witness = branch["configuration"]["witness"]
        require(witness == [[4, 30], [5, 1], [9, 28]], "saved exact integer witness")
        coefficients = [Q(0)] * dimension
        counts = {}
        for index, value in witness:
            value = Q(value)
            require(index in allowed and index not in counts and value >= 0 and value.denominator == 1,
                    "nonnegative integer count on allowed support")
            counts[index] = value
            for j, coefficient_value in enumerate(record["deck"][index]):
                coefficients[j] += value * coefficient_value
        require(coefficients == target and sum(counts.values()) == 59,
                "full deletion derivative identity, all coefficients")
        require(sum(count * diagonal[index]["A"] for index, count in counts.items()) == 2 * denominator
                and sum(count * diagonal[index]["B"] for index, count in counts.items()) == 19 * denominator,
                "projector trace identities for the saved witness")
        surviving.append(delta)
        branches.append({"squarefree_class": delta, "allowed_deletion_index": allowed,
                         "excluded": False, "certificate": "exact nonnegative integer deletion-count witness",
                         "witness": witness, "verified_coefficient_count": dimension})
    require(surviving == [303] and example["excluded"] is False
            and example["uses_signed_partition_condition"] is False, "retained example conclusion")
    artifact_names = [example_name, "spectral_low_rank_projection_example.py",
                      profile_name, "spectral_low_rank_projection_profile.py", Path(__file__).name]
    output = {
        "audit_complete": True, "audited_assessment_complete": True, "source_id": 9,
        "independent_standard_library_verifier": True, "imports_producer_sage_or_lp_solver": False,
        "configuration_screens_run": False, "deletion_decks_reenumerated": False,
        "artifact_sha256": {name: sha256((work / name).read_bytes()).hexdigest() for name in artifact_names},
        "input_sha256": hashes, "ordinary_record_file": record_name, "ordinary_record_sha256": record_hash,
        "projection_rank": 2, "quadratic_descending": [1, -19, 82], "quadratic_discriminant": 33,
        "denominator_N": denominator, "coefficient_denominator_minimal": True,
        "crt_identity_verified": True, "diagonal_reconstruction_method": "Laurent series of h_i/m at infinity",
        "deletion_deck_size": 12, "reconstructed_diagonal_count": 12,
        "A_and_B_full_coefficient_functionals_verified": True, "diagonal": diagonal,
        "positive_squarefree_class": classes, "zero_projection_deletion_index": zero,
        "arithmetic_class_rejection_count": 8, "verified_integer_witness_count": 1,
        "verified_full_target_coefficient_count": dimension, "branch": branches,
        "retained_squarefree_class": surviving, "excluded": False,
        "uses_signed_partition_condition": False, "elapsed_cpu_seconds": time.process_time() - started,
        "limitation": "This independently verifies only source 9 and its necessary-condition witness; retained counts do not establish a Seidel realization.",
    }
    (work / "spectral_low_rank_projection_example_audit.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items() if key not in ("diagonal", "branch")}, indent=2))


if __name__ == "__main__":
    main()

