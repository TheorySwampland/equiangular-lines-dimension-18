"""Independent audit of all 75 completed tail checkpoint certificates.

This standard-library verifier does not import producer code, Sage, or an LP
solver. It uses rational Euclidean division in the original eigenvalue variable
to reconstruct each minimal polynomial and all deletion derivative targets.
"""

from fractions import Fraction as Q
from functools import lru_cache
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


@lru_cache(maxsize=None)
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



def check_metadata(meta, checkpoint, checkpoint_hash):
    c = checkpoint["candidate"]
    expected = {
        "source_id": c["source_id"], "complete": True,
        "record_file": "spectral_rank_one_tail_checkpoint/source-" + str(c["source_id"]) + ".json",
        "record_sha256": checkpoint_hash, "ordinary_record_file": c["record_file"],
        "ordinary_record_sha256": c["record_sha256"],
        "simple_integer_eigenvalue": c["simple_integer_eigenvalue"],
        "distinct_eigenvalue_count": c["distinct_eigenvalue_count"],
        "deletion_deck_size": c["deletion_deck_size"],
        "joint_class_count": len(c["joint_class"]),
        "rationally_feasible_joint_class_count": len(c["rationally_feasible_joint_class_index"]),
        "primitive_parity_excluded_rational_branch_count": sum(b["excluded"] for b in c["primitive_odd_support_branch"]),
        "retained_joint_class_count_after_primitive_parity": len(c["retained_joint_class_index_after_primitive_parity"]),
        "excluded_by_square_class": c["excluded_by_square_class"],
        "excluded_by_primitive_parity": c["excluded_by_primitive_parity"],
        "excluded": c["excluded"], "elapsed_cpu_seconds": c["elapsed_cpu_seconds"],
    }
    require(meta == expected, "complete checkpoint metadata reconstruction")


def main():
    started = time.process_time()
    work = Path(__file__).resolve().parent
    manifest_name = "spectral_rank_one_tail.json"
    manifest_raw = (work / manifest_name).read_bytes()
    tail = json.loads(manifest_raw)
    ordinary_manifest_name = "spectral_rank_one_extension_manifest.json"
    ordinary_audit_name = "spectral_rank_one_extension_source_audit.json"
    profile_name = "spectral_rank_one_extension_profile.json"
    baseline_name = "spectral_rank_one_extension.json"
    baseline_audit_name = "spectral_rank_one_extension_audit.json"
    required_names = {
        ordinary_manifest_name, ordinary_audit_name, profile_name, baseline_name, baseline_audit_name,
        "spectral_general_enum.json", "spectral_rank_one_general.py", "spectral_rank_one.py",
        "upper_spectrum.py", "spectral_rank_one_extension.py", "spectral_rank_one_extension_audit.py",
        "spectral_rank_one_tail.py",
    }
    require(set(tail["input_sha256"]) == required_names, "exact frozen input set")
    raw = {name: (work / name).read_bytes() for name in sorted(required_names)}
    hashes = {name: sha256(value).hexdigest() for name, value in raw.items()}
    require(hashes == tail["input_sha256"], "all frozen input hashes")
    fixed = {
        ordinary_manifest_name: "fcf968daf8f76d3ed58d91ebeba0ce1a1a561c146557f7ed39fdbf3a7e7c49a9",
        ordinary_audit_name: "36a7f4f2749f9a6d8e8c18dbc6c42d368135a6596e50f5756d002f146cf235fe",
        profile_name: "88b94476f54ee7d9b52f823739405c52d101acc885093d7c98d024b78b296bbd",
        baseline_name: "76234afc24ca2964319626a9c9321ebf59a5d2fce1a7a16776b8a75f187ea62f",
        baseline_audit_name: "47863b1584b45c14b706a74891dffd49fde18789c0868b7db78b77070bdb660d",
        "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    }
    require(all(hashes[name] == digest for name, digest in fixed.items()), "fixed snapshot fingerprints")
    data = {name: json.loads(value) for name, value in raw.items() if name.endswith(".json")}
    source = data["spectral_general_enum.json"]
    ordinary_manifest, ordinary_audit = data[ordinary_manifest_name], data[ordinary_audit_name]
    profile, baseline, baseline_audit = data[profile_name], data[baseline_name], data[baseline_audit_name]
    require(source["complete"] and source["polynomial_count"] == len(source["polynomial"]) == 1718,
            "complete general source")
    require(ordinary_manifest["completed_unique_count"] == ordinary_audit["complete_record_count"] == 1124
            and len(ordinary_manifest["rationally_feasible_source_id"]) == ordinary_audit["rationally_feasible_count"] == 631,
            "frozen 1124/631 state")
    require(ordinary_audit["complete"] and ordinary_audit["manifest_sha256"] == hashes[ordinary_manifest_name]
            and ordinary_audit["source_sha256"] == ordinary_manifest["source_sha256"] == hashes["spectral_general_enum.json"],
            "ordinary source and audit linkage")
    require(baseline_audit["audit_complete"] and baseline_audit["audited_assessment_complete"] is False,
            "previous partial block independently audited")
    require(all(hashes[name] == digest for name, digest in baseline_audit["artifact_sha256"].items()),
            "old 39-candidate evidence artifact binding")
    old_ids = baseline_audit["completed_source_id"]
    require(old_ids == [row["source_id"] for row in baseline["candidate"]]
            == tail["baseline_completed_source_id"] and len(old_ids) == tail["baseline_completed_count"] == 39,
            "old 39 used only as an audited baseline")
    require(all(row["complete"] and row["base_certificate_coverage_complete"]
                and row["primitive_support_certificate_coverage_complete"] for row in baseline_audit["candidate"]),
            "old baseline certificate coverage flags")
    require(baseline_audit["excluded_source_id"] == baseline["excluded_source_id"] == tail["baseline_excluded_source_id"],
            "old baseline conclusions bound")
    first = baseline_audit["unprocessed_source_id"]
    deferred = baseline_audit["deferred_odd_only_at_least_nine_distinct_source_id"]
    selected = first + deferred
    require(first == baseline["unprocessed_source_id"] == tail["initial_sixteen_pending_source_id"] and len(first) == 16,
            "original sixteen unprocessed spectra")
    require(deferred == baseline["deferred_odd_only_at_least_nine_distinct_source_id"]
            == tail["previous_fifty_nine_deferred_source_id"] and len(deferred) == 59, "original 59 deferred spectra")
    require(selected == tail["selected_source_id"] and len(selected) == len(set(selected)) == tail["selected_count"] == 75
            and set(selected).isdisjoint(old_ids), "75 exact disjoint tail selection")
    require(profile["classification_complete"] and not profile["rank_one_screening_started"]
            and set(selected) | set(old_ids) == set(profile["subset"]["applicable"]["source_id"]),
            "complete 114-spectrum combined applicable coverage")
    require(tail["format"] == 1 and tail["assessment_complete"] is True and tail["last_fragment_complete"] is True
            and tail["completed_source_id"] == selected and tail["completed_count"] == 75
            and [row["source_id"] for row in tail["candidate"]] == selected,
            "all 75 checkpoint metadata rows complete in selection order")
    require(tail["pending_source_id"] == tail["unprocessed_source_id"] == []
            and tail["interrupted_source_id"] is None, "no pending or interrupted tail candidate")
    profile_rows = {row["source_id"]: row for row in profile["candidate"]}
    ordinary_rows = {row["source_id"][0]: row for row in ordinary_manifest["candidate"] if row["complete"]}
    audit_rows = {row["spectrum_key"]: row for row in ordinary_audit["candidate"]}
    # Only the new 75 spectra are mathematically rebuilt; the old 39 are not recomputed.
    rebuilt = rebuild_profile(source, selected)
    for source_id in selected:
        b, p = rebuilt[source_id], profile_rows[source_id]
        require(b["root_class"] == p["root_class"] == "simple_odd_integer_only"
                and sorted(b["simple"]) == p["simple_integer_eigenvalue"] and b["simple"]
                and all(root % 2 for root in b["simple"]) and not b["entire_spectrum_integral"]
                and b["distinct_eigenvalue_count"] == p["distinct_eigenvalue_count"],
                "independent tail root and degree classification")
    require(all(rebuilt[source_id]["distinct_eigenvalue_count"] == 8 for source_id in first)
            and all(rebuilt[source_id]["distinct_eigenvalue_count"] >= 9 for source_id in deferred),
            "e8 first block and e9/e10 deferred block")
    checkpoint_hashes, ordinary_hashes, answer = {}, {}, []
    for meta in tail["candidate"]:
        source_id = meta["source_id"]
        filename = "spectral_rank_one_tail_checkpoint/source-" + str(source_id) + ".json"
        require(meta["record_file"] == filename and meta["complete"] is True, "completed checkpoint path")
        content = (work / filename).read_bytes()
        checkpoint_hash = sha256(content).hexdigest()
        require(checkpoint_hash == meta["record_sha256"], "checkpoint byte hash")
        checkpoint = json.loads(content)
        require(checkpoint["format"] == 1 and checkpoint["complete"] is True
                and checkpoint["source_id"] == source_id and checkpoint["input_sha256"] == hashes,
                "checkpoint completion, identity, and input provenance")
        candidate = checkpoint["candidate"]
        require(candidate["source_id"] == source_id, "checkpoint candidate identity")
        check_metadata(meta, checkpoint, checkpoint_hash)
        p, ordinary = profile_rows[source_id], ordinary_rows[source_id]
        coefficient = source["polynomial"][source_id - 1]["coefficient"]
        key = sha256(json.dumps(coefficient, separators=(",", ":")).encode()).hexdigest()
        require(ordinary["source_id"] == [source_id] and ordinary["spectrum_key"] == key
                and ordinary["configuration_status"] == "rationally feasible", "ordinary source identity")
        old_audit = audit_rows[key]
        require(old_audit["source_id"] == [source_id] and old_audit["status"] == "rationally feasible",
                "ordinary frozen audit identity")
        ordinary_file = ordinary["record_file"]
        ordinary_raw = (work / ordinary_file).read_bytes()
        ordinary_hash = sha256(ordinary_raw).hexdigest()
        require(candidate["record_file"] == meta["ordinary_record_file"] == p["record_file"] == ordinary_file
                and ordinary_hash == candidate["record_sha256"] == meta["ordinary_record_sha256"]
                == p["expected_record_sha256_from_frozen_audit"] == old_audit["record_sha256"],
                "ordinary record path and five-way hash binding")
        record = json.loads(ordinary_raw)
        require(record["complete"] and record["configuration"]["status"] == "rationally feasible"
                and record["F_coefficient"] == coefficient and record["spectrum_key"] == key,
                "complete ordinary deletion record")
        require(candidate["deletion_deck_size"] == p["deletion_deck_size"] == ordinary["deck_size"] == old_audit["deck_size"]
                and candidate["root_class"] == p["root_class"]
                and candidate["distinct_eigenvalue_count"] == p["distinct_eigenvalue_count"],
                "candidate degree, class, and deck binding")
        audited = audit_candidate(candidate, record, rebuilt[source_id])
        require(all(root["projector_value_mod_two_at_zero_one"] == [0, 0]
                    and not root["projector_matrix_mod_two_is_J"] for root in candidate["root"]),
                "odd-only projector parity; no even-root odd-square norm")
        audited.update(audit_primitive_support(candidate))
        audited["ordinary_record_file"] = audited.pop("record_file")
        audited["ordinary_record_sha256"] = audited.pop("record_sha256")
        audited.update({"record_file": filename, "record_sha256": checkpoint_hash, "complete": True,
                        "base_certificate_coverage_complete": True,
                        "primitive_support_certificate_coverage_complete": True,
                        "root_class": p["root_class"], "distinct_eigenvalue_count": p["distinct_eigenvalue_count"]})
        answer.append(audited)
        checkpoint_hashes[filename] = checkpoint_hash
        ordinary_hashes[ordinary_file] = ordinary_hash
    actual_files = {str(path.relative_to(work)) for path in (work / "spectral_rank_one_tail_checkpoint").glob("*.json")}
    require(actual_files == set(checkpoint_hashes), "all committed checkpoint files exactly represented")
    ignored_temporaries = sorted(str(path.relative_to(work))
                                 for path in (work / "spectral_rank_one_tail_checkpoint").glob("*.tmp"))
    require(len(tail["fragment"]) == 1, "one authorized screening fragment")
    fragment = tail["fragment"][0]
    require(fragment["fragment_index"] == 1 and fragment["complete"] is True
            and fragment["stop_reason"] == "all selected spectra complete", "fragment final status")
    require(fragment["reused_complete_source_id"] == []
            and fragment["recovered_complete_record_not_in_previous_manifest_source_id"] == []
            and fragment["new_completed_source_id"] == selected and fragment["new_completed_count"] == 75,
            "first invocation completed all 75 without reuse or continuation")
    require(fragment["pending_source_id"] == [] and fragment["interrupted_source_id"] is None
            and fragment["interrupted_candidate_cpu_seconds"] is None, "fragment pending and interruption state")
    require(0 < fragment["budget_cpu_seconds"] <= 298
            and 0 <= fragment["preparation_cpu_seconds"] <= fragment["elapsed_cpu_seconds"] < 300,
            "reported total CPU remains within the authorized fragment")
    candidate_cpu = sum(row["elapsed_cpu_seconds"] for row in tail["candidate"])
    require(candidate_cpu == tail["cumulative_complete_candidate_cpu_seconds"]
            == fragment["new_complete_candidate_cpu_seconds"], "completed candidate CPU accounting")
    square = sorted(row["source_id"] for row in answer if row["excluded_by_square_class"])
    parity = sorted(row["source_id"] for row in answer if row["excluded_by_primitive_parity"])
    excluded = sorted(row["source_id"] for row in answer if row["excluded"])
    retained = sorted(row["source_id"] for row in answer if not row["excluded"])
    require(square == tail["excluded_by_square_class_source_id"] == [751, 992, 1275, 1547, 1587, 1602, 1603],
            "seven base exclusions")
    require(parity == tail["new_excluded_by_primitive_parity_source_id"] == [1050], "one new primitive-support exclusion")
    require(set(square).isdisjoint(parity) and excluded == sorted(square + parity)
            == tail["excluded_source_id"] == tail["new_excluded_source_id"]
            and set(excluded).isdisjoint(tail["baseline_excluded_source_id"]), "eight disjoint new exclusions")
    require(retained == tail["retained_source_id"] and len(retained) == 67, "67 retained tail spectra")
    counters = ["reconstructed_diagonal_count", "arithmetic_class_rejection_count", "joint_branch_count",
                "zero_trace_omitted_cartesian_branch_count", "verified_farkas_count", "verified_farkas_column_count",
                "verified_rational_witness_count", "fractional_rational_witness_count",
                "primitive_parity_checked_rational_branch_count", "primitive_parity_excluded_rational_branch_count",
                "retained_joint_class_count_after_primitive_parity"]
    summary = {key: sum(row[key] for row in answer) for key in counters}
    deck_count = sum(row["deletion_deck_size"] for row in answer)
    require(deck_count == tail["selected_deletion_deck_total_size"] == tail["completed_deletion_deck_total_size"] == 86290,
            "all 86290 tail deletion types covered")
    require(summary["joint_branch_count"] == tail["joint_class_count"] == 622 and summary["verified_farkas_count"] == 433
            and summary["verified_rational_witness_count"] == tail["rationally_feasible_joint_class_count"] == 189,
            "all base certificates and witnesses counted separately")
    require(summary["primitive_parity_checked_rational_branch_count"] == 189
            and summary["primitive_parity_excluded_rational_branch_count"] ==
            tail["primitive_parity_excluded_rational_branch_count"] == 40
            and summary["retained_joint_class_count_after_primitive_parity"] ==
            tail["retained_joint_class_count_after_primitive_parity"] == 149, "primitive-support proof totals")
    output = {
        "audit_complete": True, "audited_assessment_complete": True,
        "independent_standard_library_verifier": True, "imports_producer_sage_or_lp_solver": False,
        "artifact_sha256": {manifest_name: sha256(manifest_raw).hexdigest(),
                            Path(__file__).name: sha256(Path(__file__).read_bytes()).hexdigest()},
        "input_sha256": hashes, "checkpoint_sha256": checkpoint_hashes,
        "ordinary_record_sha256": ordinary_hashes,
        "baseline_completed_count": 39, "baseline_completed_source_id": old_ids,
        "baseline_certificates_recomputed": False, "baseline_ordinary_records_read": False,
        "selected_count": 75, "selected_source_id": selected, "completed_count": 75,
        "completed_source_id": selected, "unprocessed_source_id": [], "interrupted_source_id": None,
        "checkpoint_file_count": 75, "ignored_temporary_file": ignored_temporaries,
        "complete_checkpoint_discovery_matches_manifest": True, "verified_fragment_count": 1,
        "fragment_record_reuse_count": 0, "fragment_reported_total_cpu_seconds": fragment["elapsed_cpu_seconds"],
        "combined_applicable_coverage_complete": True, "combined_completed_count": 114,
        "combined_completed_source_id": sorted(old_ids + selected), "completed_deletion_deck_total_size": deck_count,
        "simple_integer_root_count": sum(len(row["simple_integer_eigenvalue"]) for row in answer), **summary,
        "excluded_by_square_class_source_id": square, "new_excluded_by_primitive_parity_source_id": parity,
        "excluded_source_id": excluded, "retained_source_id": retained, "candidate": answer,
        "elapsed_cpu_seconds": time.process_time() - started,
        "limitation": "All 75 new checkpoint certificates are independently verified. The earlier 39 are only a disjoint hash-bound audited baseline; their certificates were not recomputed. Retained rational count solutions do not establish Seidel realizations.",
    }
    (work / "spectral_rank_one_tail_audit.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items()
                      if key not in ("candidate", "checkpoint_sha256", "ordinary_record_sha256",
                                     "selected_source_id", "completed_source_id", "combined_completed_source_id",
                                     "retained_source_id", "baseline_completed_source_id")}, indent=2))


if __name__ == "__main__":
    main()

