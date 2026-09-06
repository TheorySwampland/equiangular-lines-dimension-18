"""Independently check the frozen integer-spectrum rank-one certificates.

No producer module or linear-program solver is imported. Polynomial arithmetic,
square classes, complete branch coverage, dual certificates, and primal
witnesses are reconstructed using only the standard library.
"""

from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from math import comb, isqrt, prod
from pathlib import Path
import time


def require(condition, message):
    if not condition:
        raise ValueError(message)


def multiply(left, right):
    result = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return result


def from_roots(roots):
    result = [1]
    for root in roots:
        result = multiply(result, [-root, 1])
    return result


def divide_monic(numerator, denominator):
    require(denominator[-1] == 1, "nonmonic divisor")
    remainder = list(numerator)
    quotient = [0] * (len(numerator) - len(denominator) + 1)
    for i in range(len(quotient) - 1, -1, -1):
        value = remainder[i + len(denominator) - 1]
        quotient[i] = value
        for j, coefficient in enumerate(denominator):
            remainder[i + j] -= value * coefficient
    require(not any(remainder), "inexact polynomial division")
    return quotient


def affine(coefficient, scale, shift):
    """Return the ascending coefficients of f(scale*x + shift)."""
    result = [0] * len(coefficient)
    for power, value in enumerate(coefficient):
        for j in range(power + 1):
            result[j] += value * comb(power, j) * scale ** j * shift ** (power - j)
    return result


def value_at(coefficient, point):
    return sum(value * point ** power for power, value in enumerate(coefficient))


def canonical_class(value):
    """Find the largest square divisor, independently of prime factorization."""
    if value == 0:
        return 0
    require(value > 0, "negative rank-one diagonal")
    for root in range(isqrt(value), 0, -1):
        if value % (root * root) == 0:
            return value // (root * root)
    raise ValueError("unreachable square-class search")


def discard_reason(square_class, trace, eigenvalue):
    if trace % square_class:
        return "square class does not divide the rank-one trace"
    if eigenvalue % 2 == 0:
        norm = trace // square_class
        if norm < 59:
            return "59 nonzero odd integer squares exceed the available norm"
        if norm % 8 != 3:
            return "the norm is not a sum of 59 odd squares modulo eight"
    return None


def audit_candidate(original, record, source_lookup, deletion):
    label = str(original["id"])
    spectrum = {int(root): count for root, count in original["spectrum"].items()}
    require(record["spectrum"] == original["spectrum"], label + ": spectrum mismatch")
    require(sum(spectrum.values()) == 59, label + ": matrix order")
    require(sum(root * count for root, count in spectrum.items()) == 0, label + ": trace")
    require(sum(root * root * count for root, count in spectrum.items()) == 59 * 58,
            label + ": second moment")
    roots = sorted(spectrum)
    simple = sorted((root for root in roots if spectrum[root] == 1),
                    key=lambda root: (root % 2, root))
    even = [root for root in roots if root % 2 == 0]
    require(len(even) == 1 and even[0] in simple and even[0] % 4 == 2,
            label + ": unique simple even root")
    require(record["simple_eigenvalue"] == simple, label + ": simple root order")
    full = from_roots(root for root in roots for _ in range(spectrum[root]))
    repeated = from_roots(root for root in roots for _ in range(spectrum[root] - 1))
    minimal = divide_monic(full, repeated)
    full_derivative = [(i + 1) * full[i + 1] for i in range(len(full) - 1)]
    reduced_derivative = divide_monic(full_derivative, repeated)
    degree = len(minimal) - 2
    target = [Fraction(value, 2 ** degree)
              for value in reversed(affine(reduced_derivative, 2, 11))]
    require(target == [Fraction(value) for value in original["derivative_target"]],
            label + ": derivative target reconstructed from full characteristic polynomial")
    require(target[0] == 59, label + ": count target")
    deck = original["deletion_deck"]
    require(len(deck) == original["deletion_deck_size"] == record["deletion_deck_size"],
            label + ": deletion deck size")
    reduced_deletion = []
    for polynomial in deck:
        require(len(polynomial) == degree + 1 and polynomial[0] == 1,
                label + ": deletion degree")
        # h(x) = sum_j q_j 2^j (x - 11)^(degree - j), all arithmetic integral.
        h = [0] * (degree + 1)
        for j, coefficient in enumerate(polynomial):
            power = degree - j
            for k in range(power + 1):
                h[k] += coefficient * 2 ** j * comb(power, k) * (-11) ** (power - k)
        child = multiply(repeated, h)
        require(len(child) == 59 and child[-3:] == [-1653, 0, 1],
                label + ": child characteristic leading moments")
        for root in roots:
            derivative = prod(root - other for other in roots if other != root)
            require(Fraction(value_at(h, root), derivative) >= 0,
                    label + ": deletion spectral residue sign")
        reduced_deletion.append(h)

    # Match the general-source polynomial via exact division of the full chi.
    require(spectrum[-5] == 41 and spectrum.get(11, 0) > 0, label + ": normalized source factors")
    quotient = divide_monic(full, from_roots([-5] * 41 + [11]))
    normalized = tuple(Fraction(value, 2 ** 16)
                       for value in reversed(affine(quotient, 2, 11)))
    require(all(value.denominator == 1 for value in normalized), label + ": source integrality")
    source_id = source_lookup[normalized]
    require(record["general_source_id"] == source_id, label + ": source ID")
    old_excluded = source_id in deletion["excluded_source_id"]
    require(record["already_excluded_by_deletion_snapshot"] == old_excluded,
            label + ": bound deletion snapshot status")

    require(len(record["root"]) == len(simple), label + ": root record count")
    all_class = []
    admissible = []
    class_rejection_count = 0
    diagonal_count = 0
    for root, saved in zip(simple, record["root"]):
        derivative = prod(root - other for other in roots if root != other)
        sign = 1 if derivative > 0 else -1
        diagonal = [sign * value_at(h, root) for h in reduced_deletion]
        trace = abs(derivative)
        require(all(isinstance(value, int) and value >= 0 for value in diagonal),
                label + ": positive integral diagonal")
        require(value_at(reduced_derivative, root) == derivative,
                label + ": simple-root trace identity")
        require(saved["eigenvalue"] == root and saved["minimal_polynomial_derivative"] == derivative
                and saved["positive_rank_one_trace"] == trace and saved["diagonal"] == diagonal,
                label + ": root diagonal reconstruction")
        classes = [canonical_class(value) for value in diagonal]
        require(saved["squarefree_class"] == classes, label + ": canonical square classes")
        if root % 2 == 0:
            require(all(value > 0 and value % 2 == 1 for value in diagonal),
                    label + ": even-root diagonals must all be odd and nonzero")
        positive_classes = sorted(set(classes) - {0})
        statuses = [{"squarefree_class": delta,
                     "discard_reason": discard_reason(delta, trace, root)}
                    for delta in positive_classes]
        require(saved["class_status"] == statuses, label + ": arithmetic class pruning")
        all_class.append(classes)
        admissible.append([entry["squarefree_class"] for entry in statuses
                           if entry["discard_reason"] is None])
        class_rejection_count += sum(entry["discard_reason"] is not None for entry in statuses)
        diagonal_count += len(diagonal)

    # Full Cartesian enumeration differs from the producer's incremental groups.
    # An omitted prefix has identically zero trace at its newly selected root.
    expected = {}
    zero_trace_prefix_count = 0
    for signature in product(*admissible):
        prefix_has_positive = []
        for j in range(len(simple)):
            prefix = [i for i in range(len(deck))
                      if all(all_class[k][i] in (0, signature[k]) for k in range(j + 1))]
            prefix_has_positive.append(any(all_class[j][i] != 0 for i in prefix))
        if not all(prefix_has_positive):
            zero_trace_prefix_count += 1
            continue
        expected[signature] = [i for i in range(len(deck))
                               if all(all_class[k][i] in (0, signature[k])
                                      for k in range(len(simple)))]
    require(record["joint_class_count"] == len(expected) == len(record["joint_class"]),
            label + ": complete joint branch count")
    seen = set()
    feasible = []
    dual_count = 0
    dual_column_count = 0
    fractional_witness_count = 0
    for group_index, group in enumerate(record["joint_class"]):
        signature = tuple(group["squarefree_class_by_simple_eigenvalue"])
        require(signature in expected and signature not in seen, label + ": branch signature")
        seen.add(signature)
        allowed = expected[signature]
        require(group["allowed_deletion_index"] == allowed, label + ": zero-compatible allowed deck")
        configuration = group["configuration"]
        if configuration["status"] == "infeasible":
            certificate = [Fraction(value) for value in configuration["certificate"]]
            require(len(certificate) == len(target), label + ": certificate dimension")
            for index in allowed:
                require(sum(a * b for a, b in zip(certificate, deck[index])) >= 0,
                        label + ": Farkas allowed-column sign")
            margin = sum(a * b for a, b in zip(certificate, target))
            require(margin < 0 and margin == Fraction(configuration["margin"]),
                    label + ": Farkas strict target separation")
            dual_count += 1
            dual_column_count += len(allowed)
        elif configuration["status"] == "rationally feasible":
            witness = configuration["witness"]
            indices = [entry[0] for entry in witness]
            require(len(set(indices)) == len(indices) and all(index in allowed for index in indices),
                    label + ": witness allowed unique indices")
            weights = [Fraction(entry[1]) for entry in witness]
            require(all(weight > 0 for weight in weights), label + ": witness positivity")
            for column, wanted in enumerate(target):
                require(sum(weight * deck[index][column] for index, weight in zip(indices, weights)) == wanted,
                        label + ": all-coefficient primal equality")
            require(sum(weights) == 59, label + ": 59-vertex rational configuration")
            fractional_witness_count += any(weight.denominator != 1 for weight in weights)
            feasible.append(group_index)
        else:
            raise ValueError(label + ": unknown configuration status")
    require(seen == set(expected), label + ": every branch covered")
    require(feasible == record["rationally_feasible_joint_class_index"], label + ": feasible branch index")
    require(record["excluded"] == (not feasible), label + ": exclusion conclusion")
    return {"integer_spectrum_id": original["id"], "general_source_id": source_id,
            "simple_root_count": len(simple), "reconstructed_diagonal_count": diagonal_count,
            "arithmetic_class_rejection_count": class_rejection_count,
            "joint_branch_count": len(expected), "zero_trace_omitted_cartesian_branch_count": zero_trace_prefix_count,
            "verified_farkas_count": dual_count, "verified_farkas_column_count": dual_column_count,
            "verified_rational_witness_count": len(feasible),
            "fractional_rational_witness_count": fractional_witness_count,
            "excluded": not feasible, "already_excluded_by_bound_deletion_snapshot": old_excluded,
            "bound_deletion_status": "excluded" if old_excluded else (
                "rationally feasible" if source_id in deletion["rationally_feasible_source_id"] else "unprocessed")}


def main():
    started = time.process_time()
    directory = Path(__file__).resolve().parent
    artifact_name = "spectral_rank_one.json"
    artifact_raw = (directory / artifact_name).read_bytes()
    artifact = json.loads(artifact_raw)
    snapshot_name = "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594.json"
    required_names = {"upper_integer_spectrum.json", "integer_spectrum_filter.json",
                      "spectral_general_enum.json", snapshot_name}
    require(set(artifact["input_sha256"]) == required_names, "exact frozen input names")
    raw = {name: (directory / name).read_bytes() for name in sorted(required_names)}
    hashes = {name: sha256(content).hexdigest() for name, content in raw.items()}
    require(hashes == artifact["input_sha256"], "all frozen input hashes")
    data = {name: json.loads(content) for name, content in raw.items()}
    source = data["spectral_general_enum.json"]
    require(source["complete"] and source["polynomial_count"] == len(source["polynomial"]) == 1718,
            "complete 1718-spectrum source")
    source_lookup = {tuple(entry["coefficient"]): index
                     for index, entry in enumerate(source["polynomial"], 1)}
    require(len(source_lookup) == 1718, "unique general-source polynomial")
    deletion = data[snapshot_name]
    require(deletion["source_sha256"] == hashes["spectral_general_enum.json"], "bound deletion source hash")
    require(deletion["completed_unique_count"] == artifact["deletion_baseline_completed_count"] == 594,
            "bound deletion completion count")
    require(len(deletion["rationally_feasible_source_id"]) ==
            artifact["deletion_baseline_rationally_feasible_count"] == 399, "bound deletion feasible count")
    remaining = [1, 3, 6, 8, 12, 14, 17, 18, 24, 26, 27, 28]
    require(data["integer_spectrum_filter.json"]["remaining_id"] ==
            artifact["assessed_integer_spectrum_id"] == remaining, "exact twelve-spectrum scope")
    require(artifact["assessment_complete"] is True, "producer completeness flag")
    originals = {row["id"]: row for row in data["upper_integer_spectrum.json"]["candidate"]}
    require([row["integer_spectrum_id"] for row in artifact["candidate"]] == remaining,
            "all twelve candidates exactly once")
    result = [audit_candidate(originals[row["integer_spectrum_id"]], row, source_lookup, deletion)
              for row in artifact["candidate"]]
    excluded = [row["integer_spectrum_id"] for row in result if row["excluded"]]
    excluded_source = [row["general_source_id"] for row in result if row["excluded"]]
    retained = [row["integer_spectrum_id"] for row in result if not row["excluded"]]
    require(excluded == artifact["excluded_integer_spectrum_id"] == [1, 17, 26], "three integer exclusions")
    require(excluded_source == artifact["excluded_general_source_id"] == [113, 18, 59], "three mapped exclusions")
    require(retained == artifact["retained_integer_spectrum_id"], "nine retained spectra")
    require(all(not row["already_excluded_by_bound_deletion_snapshot"] for row in result if row["excluded"]),
            "all three exclusions are new relative to the bound deletion snapshot")
    counters = ["simple_root_count", "reconstructed_diagonal_count", "arithmetic_class_rejection_count",
                "joint_branch_count", "zero_trace_omitted_cartesian_branch_count", "verified_farkas_count",
                "verified_farkas_column_count", "verified_rational_witness_count", "fractional_rational_witness_count"]
    summary = {key: sum(row[key] for row in result) for key in counters}
    require(summary["joint_branch_count"] == 61 and summary["verified_farkas_count"] == 46
            and summary["verified_rational_witness_count"] == 15, "frozen certificate counts")
    output = {"audit_complete": True, "independent_standard_library_verifier": True,
              "imports_producer_or_lp_solver": False,
              "artifact_sha256": {artifact_name: sha256(artifact_raw).hexdigest(),
                                  "spectral_rank_one.py": sha256((directory / "spectral_rank_one.py").read_bytes()).hexdigest(),
                                  Path(__file__).name: sha256(Path(__file__).read_bytes()).hexdigest()},
              "input_sha256": hashes, "candidate_count": len(result), **summary,
              "excluded_integer_spectrum_id": excluded, "excluded_general_source_id": excluded_source,
              "all_three_exclusions_new_against_bound_deletion_snapshot": True,
              "bound_deletion_completed_count": 594, "bound_deletion_rationally_feasible_count": 399,
              "candidate": result, "elapsed_cpu_seconds": time.process_time() - started,
              "scope": "Certificate and witness audit of the frozen twelve integer spectra; no LP solver rerun and no Seidel existence claims."}
    (directory / "spectral_rank_one_audit.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items() if key != "candidate"}, indent=2))


if __name__ == "__main__":
    main()
