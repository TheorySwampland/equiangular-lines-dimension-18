"""Independent exact audit of the frozen 137 odd-simple-root spectra.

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
    require(not is_j, "odd-root audit must not apply the odd-square norm condition")
    if trace % delta:
        return "square class does not divide the rank-one trace"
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


def rebuild_selection(source, survivor_ids):
    selected = {}
    for source_id in survivor_ids:
        polynomial = reduced_characteristic(source["polynomial"][source_id - 1]["coefficient"])
        differentiated = derivative(polynomial)
        # Every eigenvalue of a 59-order Seidel matrix lies in [-58,58].
        integer_roots = [root for root in range(-58, 59) if evaluate(polynomial, root) == 0]
        simple = sorted(root for root in integer_roots if evaluate(differentiated, root) != 0)
        if not simple or any(root % 2 == 0 for root in simple):
            continue
        repeated = polynomial_gcd(polynomial, differentiated)
        radical = exact_quotient(polynomial, repeated)
        minimal = integer_coefficients(multiply([5, 1], radical), "integral reconstructed minimal polynomial")
        require(minimal[-1] == 1 and len(polynomial_gcd(minimal, derivative(minimal))) == 1,
                "monic squarefree reconstructed minimal polynomial")
        selected[source_id] = {"small_characteristic": polynomial, "minimal": minimal,
                               "simple": simple, "integer_root": [-5] + integer_roots,
                               "entire_spectrum_integral": len(integer_roots) + 1 == len(minimal) - 1}
    return selected


def audit_candidate(saved, record, rebuilt):
    label = str(saved["source_id"])
    minimal = rebuilt["minimal"]
    simple = rebuilt["simple"]
    require(simple and all(root % 2 for root in simple), label + ": odd simple roots only")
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
        child = multiply(repeated, h)
        require(len(child) == 59 and child[-3:] == [-1653, 0, 1], label + ": full child leading moments")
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
        require(parity == [0, 0], label + ": odd-root projector is zero modulo two")
        is_j = False
        require(all(value % 2 == 0 for value in diagonal), label + ": even diagonal parity")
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
            and saved["excluded"] == (not feasible), label + ": assessed conclusion")
    return {"source_id": saved["source_id"], "entire_spectrum_integral": rebuilt["entire_spectrum_integral"],
            "simple_integer_eigenvalue": simple, "deletion_deck_size": len(deck),
            "reconstructed_diagonal_count": diagonal_count,
            "arithmetic_class_rejection_count": arithmetic_rejections,
            "joint_branch_count": len(expected), "zero_trace_omitted_cartesian_branch_count": omitted_zero_trace,
            "verified_farkas_count": dual_count, "verified_farkas_column_count": dual_columns,
            "verified_rational_witness_count": len(feasible), "fractional_rational_witness_count": fractional_count,
            "excluded": not feasible, "record_file": saved["record_file"], "record_sha256": saved["record_sha256"]}



def main():
    started = time.process_time()
    work = Path(__file__).resolve().parent
    artifact_name = "spectral_rank_one_odd.json"
    artifact_raw = (work / artifact_name).read_bytes()
    artifact = json.loads(artifact_raw)
    manifest_name = "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594.json"
    frozen_audit_name = "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594-audit.json"
    required_names = {manifest_name, frozen_audit_name, "spectral_general_enum.json",
                      "spectral_rank_one_general.json", "spectral_rank_one_general.py"}
    require(set(artifact["input_sha256"]) == required_names, "exact permanent input paths")
    raw = {name: (work / name).read_bytes() for name in sorted(required_names)}
    hashes = {name: sha256(content).hexdigest() for name, content in raw.items()}
    require(hashes == artifact["input_sha256"], "all frozen input hashes")
    data = {name: json.loads(content) for name, content in raw.items() if name.endswith(".json")}
    manifest = data[manifest_name]
    frozen_audit = data[frozen_audit_name]
    source = data["spectral_general_enum.json"]
    previous = data["spectral_rank_one_general.json"]
    require(source["complete"] and source["polynomial_count"] == len(source["polynomial"]) == 1718,
            "complete 1718-source spectrum")
    require(manifest["completed_unique_count"] == frozen_audit["complete_record_count"] == 594,
            "594 completed record baseline")
    survivor_ids = manifest["rationally_feasible_source_id"]
    require(len(survivor_ids) == len(set(survivor_ids)) == frozen_audit["rationally_feasible_count"] == 399,
            "399 distinct rational deletion survivors")
    require(frozen_audit["complete"] and frozen_audit["manifest_sha256"] == hashes[manifest_name],
            "frozen audit bound to permanent manifest")
    require(frozen_audit["source_sha256"] == manifest["source_sha256"] == hashes["spectral_general_enum.json"],
            "all frozen source links")
    require(previous["assessment_complete"] and previous["completed_count"] == 33
            and previous["input_sha256"]["spectral_general_enum.json"] == hashes["spectral_general_enum.json"],
            "previous frozen even-root assessment")
    selected = rebuild_selection(source, survivor_ids)
    selected_ids = sorted(selected)
    require(selected_ids == artifact["selected_source_id"] and len(selected_ids) == artifact["selected_count"] == 137,
            "independent complete 399-to-137 odd-only selection")
    require(all(not row["entire_spectrum_integral"] for row in selected.values()),
            "all 137 selected spectra contain noninteger eigenvalues")
    require(set(selected_ids).isdisjoint(previous["selected_source_id"]), "disjoint even-root and odd-only subclasses")
    require(artifact["assessment_complete"] and artifact["interrupted_source_id"] is None
            and artifact["unprocessed_source_id"] == [] and artifact["completed_count"] == 137,
            "complete budgeted odd-root assessment")
    require(artifact["uses_even_eigenvalue_odd_square_norm_condition"] is False
            and artifact["uses_additional_primitive_eigenvector_parity_condition"] is False,
            "no additional norm or primitive-vector parity condition")
    require([row["source_id"] for row in artifact["candidate"]] == selected_ids,
            "all selected spectra assessed exactly once")
    metadata = {entry["source_id"][0]: entry for entry in manifest["candidate"] if entry["complete"]}
    audit_record = {entry["spectrum_key"]: entry for entry in frozen_audit["candidate"]}
    used_hash = {}
    answer = []
    for saved in artifact["candidate"]:
        source_id = saved["source_id"]
        meta = metadata[source_id]
        coefficient = source["polynomial"][source_id - 1]["coefficient"]
        key = sha256(json.dumps(coefficient, separators=(",", ":")).encode()).hexdigest()
        require(meta["source_id"] == [source_id] and meta["spectrum_key"] == key
                and meta["configuration_status"] == "rationally feasible", "record manifest identity")
        require(saved["record_file"] == meta["record_file"], "record path bound to manifest")
        record_raw = (work / meta["record_file"]).read_bytes()
        digest = sha256(record_raw).hexdigest()
        require(digest == saved["record_sha256"] == artifact["input_record_sha256"][meta["record_file"]]
                == audit_record[key]["record_sha256"], "record four-way hash binding")
        require(audit_record[key]["source_id"] == [source_id] and audit_record[key]["status"] == "rationally feasible",
                "frozen record audit identity and status")
        record = json.loads(record_raw)
        require(record["complete"] and record["configuration"]["status"] == "rationally feasible",
                "complete rational deletion record")
        require(record["F_coefficient"] == coefficient and record["spectrum_key"] == key,
                "deletion record source coefficient identity")
        used_hash[meta["record_file"]] = digest
        answer.append(audit_candidate(saved, record, selected[source_id]))
    require(used_hash == artifact["input_record_sha256"], "exact consumed record set")
    excluded = [row["source_id"] for row in answer if row["excluded"]]
    retained = [row["source_id"] for row in answer if not row["excluded"]]
    old = sorted(previous["excluded_source_id"])
    require(old == artifact["previous_rank_one_excluded_source_id"] and len(old) == 17,
            "previous seventeen exclusions")
    require(set(old).isdisjoint(excluded), "all odd-only exclusions new")
    require(excluded == artifact["excluded_source_id"] == artifact["new_excluded_source_id"]
            == [77, 86, 137, 163, 215, 245, 276, 279, 302, 332, 636], "eleven new exclusions")
    require(retained == artifact["retained_source_id"] and len(retained) == 126, "126 retained spectra")
    counters = ["reconstructed_diagonal_count", "arithmetic_class_rejection_count", "joint_branch_count",
                "zero_trace_omitted_cartesian_branch_count", "verified_farkas_count", "verified_farkas_column_count",
                "verified_rational_witness_count", "fractional_rational_witness_count"]
    summary = {key: sum(row[key] for row in answer) for key in counters}
    root_count = sum(len(row["simple_integer_eigenvalue"]) for row in answer)
    deck_count = sum(row["deletion_deck_size"] for row in answer)
    require(root_count == 168 and deck_count == 85056 and summary["reconstructed_diagonal_count"] == 109297
            and summary["joint_branch_count"] == 1386 and summary["verified_farkas_count"] == 975
            and summary["verified_rational_witness_count"] == 411, "frozen odd-root evidence counts")
    output = {"audit_complete": True, "independent_standard_library_verifier": True,
              "imports_producer_sage_or_lp_solver": False,
              "selection_method": "Exact integer-root evaluation on all 399 frozen survivors in the Seidel eigenvalue range [-58,58], keeping nonempty odd-only simple integer roots; rational polynomial gcd in the original eigenvalue variable",
              "artifact_sha256": {artifact_name: sha256(artifact_raw).hexdigest(),
                                  "spectral_rank_one_odd.py": sha256((work / "spectral_rank_one_odd.py").read_bytes()).hexdigest(),
                                  Path(__file__).name: sha256(Path(__file__).read_bytes()).hexdigest()},
              "input_sha256": hashes, "input_record_sha256": used_hash,
              "baseline_completed_count": 594, "baseline_rational_survivor_count": 399,
              "selected_count": 137, "selected_source_id": selected_ids, "all_selected_spectra_nonintegral": True,
              "simple_integer_root_count": root_count, "total_deletion_deck_size": deck_count, **summary,
              "all_projector_residue_pairs_are_zero_zero": True,
              "uses_even_eigenvalue_odd_square_norm_condition": False,
              "uses_additional_primitive_eigenvector_parity_condition": False,
              "excluded_source_id": excluded, "retained_source_id": retained,
              "all_eleven_exclusions_new_against_previous_seventeen": True,
              "candidate": answer, "elapsed_cpu_seconds": time.process_time() - started,
              "limitation": "Only the frozen 137 odd-simple-root spectra are assessed; rational witnesses are necessary count solutions and do not establish integer configurations or Seidel realizations."}
    (work / "spectral_rank_one_odd_audit.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items()
                      if key not in ("candidate", "input_record_sha256", "selected_source_id", "retained_source_id")}, indent=2))


if __name__ == "__main__":
    main()

