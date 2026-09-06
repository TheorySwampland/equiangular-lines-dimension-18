"""Independent audit of a partial 55-spectrum rank-one extension block.

This standard-library verifier does not import producer code, Sage, or an LP
solver. It uses rational Euclidean division in the original eigenvalue variable
to reconstruct each minimal polynomial and all deletion derivative targets.
"""

from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
import json
from math import comb, isqrt
from pathlib import Path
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
    result = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return result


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
        for j, coefficient in enumerate(denominator):
            numerator[shift + j] -= scale * coefficient
        numerator = trim(numerator)
    return trim(quotient), numerator


def exact_quotient(numerator, denominator):
    quotient, remainder = quotient_remainder(numerator, denominator)
    require(remainder == [0], "inexact polynomial quotient")
    return quotient


def derivative(polynomial):
    return [i * polynomial[i] for i in range(1, len(polynomial))]


def polynomial_gcd(left, right):
    left, right = trim(left), trim(right)
    while right != [0]:
        _, remainder = quotient_remainder(left, right)
        left, right = right, remainder
        if right != [0]:
            right = [value / right[-1] for value in right]
    return [Q(value) / left[-1] for value in left]


def affine(polynomial, scale, shift):
    result = [0] * len(polynomial)
    for power, value in enumerate(polynomial):
        for j in range(power + 1):
            result[j] += value * comb(power, j) * scale ** j * shift ** (power - j)
    return result


def integer_coefficients(polynomial, message):
    require(all(Q(value).denominator == 1 for value in polynomial), message)
    return [int(value) for value in polynomial]


def evaluate(polynomial, point):
    result = 0
    for coefficient in reversed(polynomial):
        result = result * point + coefficient
    return result


def square_class(value):
    if value == 0:
        return 0
    require(value > 0, "negative rank-one diagonal")
    # Find the largest square divisor; no producer factorization is reused.
    for root in range(isqrt(value), 0, -1):
        if value % (root * root) == 0:
            return value // (root * root)
    raise ValueError("unreachable square-class search")


def arithmetic_discard(delta, trace, is_j):
    if trace % delta:
        return "square class does not divide the rank-one trace"
    if is_j and trace // delta < 59:
        return "59 nonzero odd integer squares exceed the available norm"
    if is_j and trace // delta % 8 != 3:
        return "the norm is not a sum of 59 odd squares modulo eight"
    return None


def reduced_characteristic(coefficient):
    # chi(x)=(x+5)^41 R(x), R(x)=2^17 [t F(t)] at t=(x-11)/2.
    normalized = [0] + list(reversed(coefficient))
    result = integer_coefficients(
        [2 ** 17 * value for value in affine(normalized, Q(1, 2), Q(-11, 2))],
        "integral degree-18 characteristic factor")
    require(len(result) == 19 and result[-1] == 1, "monic degree-18 characteristic factor")
    require(evaluate(result, -5) != 0, "exact multiplicity 41 at minus five")
    return result


def rebuild_profile(source, survivor_ids):
    rebuilt = {}
    for source_id in survivor_ids:
        polynomial = reduced_characteristic(source["polynomial"][source_id - 1]["coefficient"])
        differentiated = derivative(polynomial)
        # Every eigenvalue of a 59-order Seidel matrix lies in [-58,58].
        integer_roots = [root for root in range(-58, 59) if evaluate(polynomial, root) == 0]
        simple = sorted((root for root in integer_roots if evaluate(differentiated, root) != 0),
                        key=lambda root: (root % 2, root))
        repeated = polynomial_gcd(polynomial, differentiated)
        radical = exact_quotient(polynomial, repeated)
        minimal = integer_coefficients(multiply([5, 1], radical), "integral reconstructed minimal polynomial")
        require(minimal[-1] == 1 and len(polynomial_gcd(minimal, derivative(minimal))) == 1,
                "monic squarefree reconstructed minimal polynomial")
        category = ("simple_even_integer" if any(root % 2 == 0 for root in simple)
                    else "simple_odd_integer_only" if simple else "no_simple_integer")
        rebuilt[source_id] = {"small_characteristic": polynomial, "minimal": minimal,
                              "simple": simple, "root_class": category,
                              "distinct_eigenvalue_count": len(minimal) - 1,
                              "entire_spectrum_integral": len(integer_roots) + 1 == len(minimal) - 1}
    return rebuilt

def audit_candidate(saved, record, rebuilt):
    label = str(saved["source_id"])
    minimal = rebuilt["minimal"]
    simple = rebuilt["simple"]
    require(saved["minimal_polynomial_descending"] == minimal[::-1], label + ": minimal polynomial")
    require(saved["simple_integer_eigenvalue"] == simple, label + ": all simple integer roots")
    require(saved["entire_spectrum_integral"] == rebuilt["entire_spectrum_integral"],
            label + ": integral-spectrum classification")
    dimension = len(minimal) - 1
    degree = dimension - 1
    normalized_radical = [Q(value, 2 ** dimension) for value in affine(minimal, 2, 11)]
    require(normalized_radical[::-1] == [Q(value) for value in record["squarefree"]],
            label + ": archived monic normalized squarefree polynomial")
    repeated_minus_five = [1]
    for _ in range(41):
        repeated_minus_five = multiply(repeated_minus_five, [5, 1])
    full = multiply(repeated_minus_five, rebuilt["small_characteristic"])
    require(len(full) == 60 and full[-3:] == [-1711, 0, 1], label + ": full parent leading moments")
    repeated = integer_coefficients(exact_quotient(full, minimal), label + ": repeated factor integrality")
    reduced_target = integer_coefficients(exact_quotient(derivative(full), repeated),
                                          label + ": reduced derivative integrality")
    target = [Q(value, 2 ** degree) for value in reversed(affine(reduced_target, 2, 11))]
    require(target == [Q(value) for value in record["target"]] and target[0] == 59,
            label + ": full derivative target")
    deck = record["deck"]
    require(len(deck) == record["deck_size"] == saved["deletion_deck_size"], label + ": deck size")
    h_polynomial = []
    for q in deck:
        require(len(q) == degree + 1 and q[0] == 1, label + ": normalized deletion degree")
        h = [0] * (degree + 1)
        for j, coefficient in enumerate(q):
            power = degree - j
            for k in range(power + 1):
                h[k] += coefficient * 2 ** j * comb(power, k) * (-11) ** (power - k)
        require(all(isinstance(value, int) for value in h), label + ": integral reduced deletion polynomial")
        # Compute the exact leading moments without expanding the repeated tail.
        child_leading = [sum(repeated[-1 - j] * h[-1 - (k - j)] for j in range(k + 1))
                         for k in range(3)]
        require(len(repeated) + len(h) - 2 == 58 and child_leading == [1, 0, -1653],
                label + ": full child leading moments")
        h_polynomial.append(h)

    all_classes = []
    admissible = []
    arithmetic_rejections = 0
    diagonal_count = 0
    require(len(saved["root"]) == len(simple), label + ": root record count")
    for root, entry in zip(simple, saved["root"]):
        projector = integer_coefficients(exact_quotient(minimal, [-root, 1]),
                                         label + ": integer projector polynomial")
        trace_signed = evaluate(projector, root)
        require(trace_signed != 0 and trace_signed == evaluate(derivative(minimal), root),
                label + ": simple-root derivative")
        require(evaluate(reduced_target, root) == trace_signed, label + ": simple-root trace identity")
        sign = 1 if trace_signed > 0 else -1
        trace = abs(trace_signed)
        diagonal = [sign * evaluate(h, root) for h in h_polynomial]
        require(all(isinstance(value, int) and value >= 0 for value in diagonal),
                label + ": positive integral rank-one diagonal")
        parity = [evaluate(projector, 0) % 2, evaluate(projector, 1) % 2]
        require(parity[1] == 0, label + ": rank-one projector mod-two rank")
        is_j = parity == [1, 0]
        require(root % 2 != 0 or is_j, label + ": even-root projector is J modulo two")
        require(all(value % 2 == parity[0] for value in diagonal), label + ": diagonal parity")
        if is_j:
            require(all(value > 0 and value % 2 for value in diagonal), label + ": all 59 coordinates odd")
        require(entry["eigenvalue"] == root and entry["projector_polynomial_descending"] == projector[::-1],
                label + ": recorded projector polynomial")
        require(entry["projector_value_mod_two_at_zero_one"] == parity
                and entry["projector_matrix_mod_two_is_J"] == is_j, label + ": recorded matrix parity")
        require(entry["minimal_polynomial_derivative"] == trace_signed
                and entry["positive_rank_one_trace"] == trace and entry["diagonal"] == diagonal,
                label + ": recorded rank-one diagonals and trace")
        classes = [square_class(value) for value in diagonal]
        require(classes == entry["squarefree_class"], label + ": canonical diagonal square classes")
        statuses = [{"squarefree_class": delta, "discard_reason": arithmetic_discard(delta, trace, is_j)}
                    for delta in sorted(set(classes) - {0})]
        require(statuses == entry["class_status"], label + ": all arithmetic class dispositions")
        arithmetic_rejections += sum(status["discard_reason"] is not None for status in statuses)
        all_classes.append(classes)
        admissible.append([status["squarefree_class"] for status in statuses if status["discard_reason"] is None])
        diagonal_count += len(diagonal)

    expected = {}
    omitted_zero_trace = 0
    for signature in product(*admissible):
        possible_prefix = []
        for j in range(len(simple)):
            indices = [i for i in range(len(deck))
                       if all(all_classes[k][i] in (0, signature[k]) for k in range(j + 1))]
            possible_prefix.append(any(all_classes[j][i] for i in indices))
        if not all(possible_prefix):
            omitted_zero_trace += 1
            continue
        expected[signature] = [i for i in range(len(deck))
                               if all(all_classes[k][i] in (0, signature[k]) for k in range(len(simple)))]
    require(len(expected) == len(saved["joint_class"]), label + ": complete joint branch count")
    seen = set()
    feasible = []
    dual_count = 0
    dual_columns = 0
    fractional_count = 0
    for group_index, group in enumerate(saved["joint_class"]):
        signature = tuple(group["squarefree_class_by_simple_eigenvalue"])
        require(signature in expected and signature not in seen, label + ": joint branch signature")
        seen.add(signature)
        allowed = expected[signature]
        require(group["allowed_deletion_index"] == allowed, label + ": complete zero-compatible allowed deck")
        configuration = group["configuration"]
        if configuration["status"] == "infeasible":
            certificate = [Q(value) for value in configuration["certificate"]]
            require(len(certificate) == len(target), label + ": certificate dimension")
            require(all(sum(a * b for a, b in zip(certificate, deck[index])) >= 0 for index in allowed),
                    label + ": every Farkas column sign")
            margin = sum(a * b for a, b in zip(certificate, target))
            require(margin < 0 and margin == Q(configuration["margin"]), label + ": strict Farkas target sign")
            dual_count += 1
            dual_columns += len(allowed)
        elif configuration["status"] == "rationally feasible":
            witness = configuration["witness"]
            indices = [entry[0] for entry in witness]
            weights = [Q(entry[1]) for entry in witness]
            require(len(set(indices)) == len(indices) and all(index in allowed for index in indices),
                    label + ": witness allowed indices")
            require(all(weight > 0 for weight in weights) and sum(weights) == 59,
                    label + ": positive 59-vertex rational witness")
            for column, wanted in enumerate(target):
                require(sum(weight * deck[index][column] for index, weight in zip(indices, weights)) == wanted,
                        label + ": witness full coefficient equality")
            fractional_count += any(weight.denominator != 1 for weight in weights)
            feasible.append(group_index)
        else:
            raise ValueError(label + ": unknown branch status")
    require(seen == set(expected), label + ": all possible joint branches covered")
    require(saved["rationally_feasible_joint_class_index"] == feasible
            and saved["excluded_by_square_class"] == (not feasible), label + ": base square-class conclusion")
    return {"source_id": saved["source_id"], "entire_spectrum_integral": rebuilt["entire_spectrum_integral"],
            "simple_integer_eigenvalue": simple, "deletion_deck_size": len(deck),
            "reconstructed_diagonal_count": diagonal_count,
            "arithmetic_class_rejection_count": arithmetic_rejections,
            "joint_branch_count": len(expected), "zero_trace_omitted_cartesian_branch_count": omitted_zero_trace,
            "verified_farkas_count": dual_count, "verified_farkas_column_count": dual_columns,
            "verified_rational_witness_count": len(feasible), "fractional_rational_witness_count": fractional_count,
            "excluded_by_square_class": not feasible,
            "record_file": saved["record_file"], "record_sha256": saved["record_sha256"]}



def valuation_two(value):
    require(type(value) is int and value > 0, "positive integer valuation argument")
    exponent = 0
    while value % 2 == 0:
        exponent += 1
        value //= 2
    return exponent


def audit_primitive_support(saved):
    base_feasible = saved["rationally_feasible_joint_class_index"]
    proof = []
    retained = []
    for index in base_feasible:
        allowed = saved["joint_class"][index]["allowed_deletion_index"]
        root_support = []
        for root in saved["root"]:
            if root["eigenvalue"] % 2 == 0:
                continue
            threshold = valuation_two(root["positive_rank_one_trace"])
            # The full allowed deck is required; one LP witness does not suffice.
            low = [i for i in allowed if root["diagonal"][i] > 0
                   and valuation_two(root["diagonal"][i]) < threshold]
            root_support.append({"eigenvalue": root["eigenvalue"],
                                 "trace_valuation_two": threshold,
                                 "low_valuation_deletion_index": low})
        excluded = any(not row["low_valuation_deletion_index"] for row in root_support)
        proof.append({"joint_class_index": index, "root_support": root_support, "excluded": excluded})
        if not excluded:
            retained.append(index)
    require(proof == saved["primitive_odd_support_branch"], "complete separate primitive-support certificates")
    require(retained == saved["retained_joint_class_index_after_primitive_parity"],
            "retained branches after primitive-support test")
    by_square = not base_feasible
    by_parity = bool(base_feasible) and not retained
    require(saved["excluded_by_square_class"] == by_square
            and saved["excluded_by_primitive_parity"] == by_parity
            and saved["excluded"] == (not retained), "separate exclusion conclusions")
    return {"excluded": not retained, "excluded_by_primitive_parity": by_parity,
            "primitive_parity_checked_rational_branch_count": len(proof),
            "primitive_parity_excluded_rational_branch_count": sum(row["excluded"] for row in proof),
            "retained_joint_class_count_after_primitive_parity": len(retained),
            "retained_joint_class_index_after_primitive_parity": retained}


def main():
    started = time.process_time()
    work = Path(__file__).resolve().parent
    artifact_name = "spectral_rank_one_extension.json"
    artifact_raw = (work / artifact_name).read_bytes()
    artifact = json.loads(artifact_raw)
    manifest_name = "spectral_rank_one_extension_manifest.json"
    frozen_audit_name = "spectral_rank_one_extension_source_audit.json"
    profile_name = "spectral_rank_one_extension_profile.json"
    previous_manifest_name = "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594.json"
    required_names = {manifest_name, frozen_audit_name, profile_name, "spectral_general_enum.json",
                      "spectral_rank_one_general.py", "spectral_rank_one.py", "upper_spectrum.py",
                      "spectral_rank_one_odd_parity.py"}
    require(set(artifact["input_sha256"]) == required_names, "exact permanent input paths")
    raw = {name: (work / name).read_bytes() for name in sorted(required_names)}
    hashes = {name: sha256(content).hexdigest() for name, content in raw.items()}
    require(hashes == artifact["input_sha256"], "all frozen producer input hashes")
    expected = {
        manifest_name: "fcf968daf8f76d3ed58d91ebeba0ce1a1a561c146557f7ed39fdbf3a7e7c49a9",
        frozen_audit_name: "36a7f4f2749f9a6d8e8c18dbc6c42d368135a6596e50f5756d002f146cf235fe",
        profile_name: "88b94476f54ee7d9b52f823739405c52d101acc885093d7c98d024b78b296bbd",
        "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    }
    require(all(hashes[name] == digest for name, digest in expected.items()), "fixed extension input fingerprints")
    data = {name: json.loads(content) for name, content in raw.items() if name.endswith(".json")}
    manifest = data[manifest_name]
    frozen_audit = data[frozen_audit_name]
    source = data["spectral_general_enum.json"]
    profile = data[profile_name]
    require(source["complete"] and source["polynomial_count"] == len(source["polynomial"]) == 1718,
            "complete 1718-spectrum source")
    require(manifest["completed_unique_count"] == frozen_audit["complete_record_count"] == 1124
            and len(manifest["rationally_feasible_source_id"]) == frozen_audit["rationally_feasible_count"] == 631,
            "1124 completed records and 631 rational survivors")
    require(frozen_audit["complete"] and frozen_audit["manifest_sha256"] == hashes[manifest_name]
            and frozen_audit["source_sha256"] == manifest["source_sha256"] == hashes["spectral_general_enum.json"],
            "frozen audit, manifest, and source linkage")
    require(profile["classification_complete"] and profile["rank_one_screening_started"] is False,
            "frozen classification profile")
    for name in (manifest_name, frozen_audit_name, "spectral_general_enum.json"):
        require(profile["input_sha256"][name] == hashes[name], "profile input binding")
    previous_raw = (work / previous_manifest_name).read_bytes()
    previous_hash = sha256(previous_raw).hexdigest()
    require(previous_hash == profile["input_sha256"][previous_manifest_name]
            == "7bf1918d53c7860ef5cfe9a6e1347caf1b7b155cbb2948201b54516ec7bbfae6",
            "independent previous-survivor selection input")
    previous = json.loads(previous_raw)
    previous_ids = set(previous["rationally_feasible_source_id"])
    current_ids = set(manifest["rationally_feasible_source_id"])
    require(len(previous_ids) == 399 and len(current_ids) == 631 and previous_ids <= current_ids,
            "old rational survivors preserved")
    new_ids = sorted(current_ids - previous_ids)
    require(len(new_ids) == profile["new_rational_survivor_count"] == 232, "232 new rational survivors")
    rebuilt = rebuild_profile(source, new_ids)
    metadata = {entry["source_id"][0]: entry for entry in manifest["candidate"] if entry["complete"]}
    audit_record = {entry["spectrum_key"]: entry for entry in frozen_audit["candidate"]}
    require([row["source_id"] for row in profile["candidate"]] == new_ids, "complete profile source order")
    profile_by_id = {}
    for row in profile["candidate"]:
        source_id = row["source_id"]
        independent = rebuilt[source_id]
        meta = metadata[source_id]
        coefficient = source["polynomial"][source_id - 1]["coefficient"]
        key = sha256(json.dumps(coefficient, separators=(",", ":")).encode()).hexdigest()
        require(meta["source_id"] == [source_id] and meta["spectrum_key"] == key
                and meta["configuration_status"] == "rationally feasible", "profile source identity")
        require(sorted(independent["simple"]) == row["simple_integer_eigenvalue"]
                and independent["root_class"] == row["root_class"]
                and independent["distinct_eigenvalue_count"] == row["distinct_eigenvalue_count"],
                "independent profile root and degree classification")
        require(not independent["entire_spectrum_integral"], "new spectra are nonintegral")
        audit = audit_record[key]
        require(row["record_file"] == meta["record_file"]
                and row["deletion_deck_size"] == meta["deck_size"] == audit["deck_size"]
                and row["expected_record_sha256_from_frozen_audit"] == audit["record_sha256"]
                and audit["source_id"] == [source_id] and audit["status"] == "rationally feasible",
                "profile record identity, size, and frozen hash")
        profile_by_id[source_id] = row
    even = [source_id for source_id in new_ids if rebuilt[source_id]["root_class"] == "simple_even_integer"]
    odd = [source_id for source_id in new_ids if rebuilt[source_id]["root_class"] == "simple_odd_integer_only"
           and rebuilt[source_id]["distinct_eigenvalue_count"] == 8]
    deferred = [source_id for source_id in new_ids if rebuilt[source_id]["root_class"] == "simple_odd_integer_only"
                and rebuilt[source_id]["distinct_eigenvalue_count"] >= 9]
    require(len(even) == 10 and len(odd) == 45 and len(deferred) == 59, "10 even, 45 odd-e8, 59 deferred")
    require(even == artifact["selected_even_source_id"] == profile["subset"]["simple_even_integer"]["source_id"],
            "complete even-root selection")
    require(odd == artifact["selected_odd_only_eight_distinct_source_id"]
            == profile["subset"]["odd_only_eight_distinct"]["source_id"], "complete odd-e8 selection")
    require(deferred == artifact["deferred_odd_only_at_least_nine_distinct_source_id"]
            == profile["subset"]["odd_only_at_least_nine_distinct"]["source_id"], "all 59 deferred odd spectra")
    selected = even + odd
    require(selected == artifact["selected_source_id"] and len(selected) == artifact["selected_count"] == 55,
            "exact ordered 55-spectrum block")
    require(sum(profile_by_id[source_id]["deletion_deck_size"] for source_id in selected) ==
            artifact["selected_deletion_deck_total_size"] == 66532, "selected deck size")
    completed_ids = [row["source_id"] for row in artifact["candidate"]]
    completed_count = len(completed_ids)
    require(completed_count == artifact["completed_count"] == 39 and completed_ids == selected[:completed_count],
            "exact 39-spectrum completed prefix")
    unprocessed = selected[completed_count:]
    require(artifact["assessment_complete"] is False and len(unprocessed) == 16
            and artifact["unprocessed_source_id"] == unprocessed
            and artifact["interrupted_source_id"] == unprocessed[0] == 593,
            "partial completion and interrupted candidate remain explicit")
    require(artifact["interrupted_candidate_cpu_seconds"] > 0 and 0 < artifact["budget_cpu_seconds"] <= 58,
            "recorded interruption and bounded producer budget")
    require(artifact["uses_even_eigenvalue_odd_square_norm_condition"] is True
            and artifact["uses_additional_primitive_eigenvector_parity_condition"] is True,
            "both specified mechanisms recorded")
    used_hash = {}
    answer = []
    for saved in artifact["candidate"]:
        source_id = saved["source_id"]
        meta = metadata[source_id]
        row = profile_by_id[source_id]
        key = meta["spectrum_key"]
        require(saved["root_class"] == row["root_class"]
                and saved["distinct_eigenvalue_count"] == row["distinct_eigenvalue_count"],
                "completed candidate class and degree")
        require(saved["record_file"] == row["record_file"], "completed record path")
        record_raw = (work / meta["record_file"]).read_bytes()
        digest = sha256(record_raw).hexdigest()
        require(digest == saved["record_sha256"] == artifact["input_record_sha256"][meta["record_file"]]
                == audit_record[key]["record_sha256"] == row["expected_record_sha256_from_frozen_audit"],
                "completed record five-way hash binding")
        record = json.loads(record_raw)
        require(record["complete"] and record["configuration"]["status"] == "rationally feasible"
                and record["F_coefficient"] == source["polynomial"][source_id - 1]["coefficient"]
                and record["spectrum_key"] == key, "completed deletion record identity")
        used_hash[meta["record_file"]] = digest
        audited = audit_candidate(saved, record, rebuilt[source_id])
        audited.update(audit_primitive_support(saved))
        audited["complete"] = True
        audited["base_certificate_coverage_complete"] = True
        audited["primitive_support_certificate_coverage_complete"] = True
        audited["root_class"] = row["root_class"]
        audited["distinct_eigenvalue_count"] = row["distinct_eigenvalue_count"]
        answer.append(audited)
    require(used_hash == artifact["input_record_sha256"], "exact completed certificate input record set")
    square_excluded = sorted(row["source_id"] for row in answer if row["excluded_by_square_class"])
    parity_excluded = sorted(row["source_id"] for row in answer if row["excluded_by_primitive_parity"])
    excluded = sorted(row["source_id"] for row in answer if row["excluded"])
    retained = sorted(row["source_id"] for row in answer if not row["excluded"])
    require(square_excluded == artifact["excluded_by_square_class_source_id"]
            == [378, 515, 530, 546, 836, 920, 1126, 1165], "eight base square-class exclusions")
    require(parity_excluded == artifact["new_excluded_by_primitive_parity_source_id"] == [1406],
            "one additional primitive-support exclusion")
    require(set(square_excluded).isdisjoint(parity_excluded)
            and excluded == sorted(square_excluded + parity_excluded)
            == artifact["excluded_source_id"] == artifact["new_excluded_source_id"], "nine disjoint final exclusions")
    require(retained == artifact["retained_source_id"] and len(retained) == 30, "thirty completed retained spectra")
    counters = ["reconstructed_diagonal_count", "arithmetic_class_rejection_count", "joint_branch_count",
                "zero_trace_omitted_cartesian_branch_count", "verified_farkas_count", "verified_farkas_column_count",
                "verified_rational_witness_count", "fractional_rational_witness_count",
                "primitive_parity_checked_rational_branch_count", "primitive_parity_excluded_rational_branch_count",
                "retained_joint_class_count_after_primitive_parity"]
    summary = {key: sum(row[key] for row in answer) for key in counters}
    deck_count = sum(row["deletion_deck_size"] for row in answer)
    require(deck_count == artifact["completed_deletion_deck_total_size"] == 53407, "completed deck total")
    require(summary["joint_branch_count"] == artifact["joint_class_count"] == 198
            and summary["verified_farkas_count"] == 96
            and summary["verified_rational_witness_count"] == artifact["rationally_feasible_joint_class_count"] == 102,
            "separate base Farkas and witness totals")
    require(summary["primitive_parity_checked_rational_branch_count"] == 102
            and summary["primitive_parity_excluded_rational_branch_count"] ==
            artifact["primitive_parity_excluded_rational_branch_count"] == 22
            and summary["retained_joint_class_count_after_primitive_parity"] ==
            artifact["retained_joint_class_count_after_primitive_parity"] == 80, "separate primitive-support totals")
    output = {"audit_complete": True, "audited_assessment_complete": False,
              "independent_standard_library_verifier": True, "imports_producer_sage_or_lp_solver": False,
              "selection_method": "Independent exact root and degree classification of the 232 new survivors; the ordered block consists of all ten even-root spectra followed by all 45 odd-only spectra of degree eight",
              "artifact_sha256": {artifact_name: sha256(artifact_raw).hexdigest(),
                                  "spectral_rank_one_extension.py": sha256((work / "spectral_rank_one_extension.py").read_bytes()).hexdigest(),
                                  Path(__file__).name: sha256(Path(__file__).read_bytes()).hexdigest()},
              "input_sha256": hashes,
              "independent_selection_input_sha256": {previous_manifest_name: previous_hash},
              "input_record_sha256": used_hash, "baseline_completed_count": 1124,
              "baseline_rational_survivor_count": 631, "new_survivor_profile_count": 232,
              "selected_count": 55, "selected_source_id": selected, "selected_deletion_deck_total_size": 66532,
              "completed_count": 39, "completed_source_id": completed_ids,
              "completed_deletion_deck_total_size": deck_count, "unprocessed_source_id": unprocessed,
              "interrupted_source_id": 593, "deferred_odd_only_at_least_nine_distinct_source_id": deferred,
              "simple_integer_root_count": sum(len(row["simple_integer_eigenvalue"]) for row in answer),
              **summary, "excluded_by_square_class_source_id": square_excluded,
              "new_excluded_by_primitive_parity_source_id": parity_excluded,
              "excluded_source_id": excluded, "retained_source_id": retained, "candidate": answer,
              "elapsed_cpu_seconds": time.process_time() - started,
              "limitation": "The certificates of the 39 completed spectra are fully audited. Sixteen selected spectra are unprocessed, including interrupted source 593; another 59 applicable odd-only spectra were deferred. Retained rational configurations do not establish Seidel realizations."}
    (work / "spectral_rank_one_extension_audit.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items()
                      if key not in ("candidate", "input_record_sha256", "selected_source_id", "completed_source_id",
                                     "deferred_odd_only_at_least_nine_distinct_source_id")}, indent=2))


if __name__ == "__main__":
    main()
