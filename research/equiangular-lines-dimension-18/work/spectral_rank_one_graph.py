"""Exact bounded odd-eigenvector row checks for integral spectra 3 and 6.

The two selected square-class branches are exhaustively partitioned by integer
weight counts. Deletion multiplicities are solved exactly, and residual-Gram
pair tests, complete row subset sums, and rational symmetric row-pattern counts
are necessary filters. No rational witness is called an integer realization.
"""

import argparse
from collections import Counter
from fractions import Fraction as F
import hashlib
import json
from math import comb, isqrt
from pathlib import Path
import signal
import time

from upper_spectrum import phase_one, rational_text


ROOT = Path(__file__).resolve().parent
RANK_SOURCE = "spectral_rank_one.json"
RANK_SHA = "52fd633d224993a05f651bb711cf25483e8abbcbc9564b9d8cb354ad6376e53a"
DECK_SOURCE = "upper_integer_spectrum.json"
DECK_SHA = "7f8998917fdaa755c7c401e60ac80e87b5b640609b7fcf7cd0313027746404d5"


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired


def load(name, expected):
    raw = (ROOT / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected
    return json.loads(raw)


def encode(value):
    if isinstance(value, F):
        return rational_text(value)
    if isinstance(value, list):
        return [encode(x) for x in value]
    if isinstance(value, dict):
        return {key: encode(x) for key, x in value.items()}
    return value


def write(name, value):
    temporary = (ROOT / name).with_suffix(".json.tmp")
    temporary.write_text(json.dumps(encode(value), separators=(",", ":")) + "\n")
    temporary.replace(ROOT / name)


def reduce_with_transform(matrix):
    """Return RREF and row-operation matrix using exact rational arithmetic."""
    rows, columns = len(matrix), len(matrix[0])
    work = [[F(x) for x in row] + [F(i == j) for j in range(rows)]
            for i, row in enumerate(matrix)]
    pivots = []
    for column in range(columns):
        source = next((j for j in range(len(pivots), rows) if work[j][column]), None)
        if source is None:
            continue
        index = len(pivots)
        work[index], work[source] = work[source], work[index]
        scale = work[index][column]
        work[index] = [x / scale for x in work[index]]
        for j in range(rows):
            if j != index and work[j][column]:
                scale = work[j][column]
                work[j] = [x - scale * y for x, y in zip(work[j], work[index])]
        pivots.append(column)
    return [row[:columns] for row in work], [row[columns:] for row in work], pivots


def compositions(weights, norm):
    """All nonnegative counts of 59 odd weights with square sum norm."""
    assert weights[:2] == [1, 3]
    assert (norm - 59) % 8 == 0
    delta = (norm - 59) // 8
    coefficient = [(a * a - 1) // 8 for a in weights]
    count = [0] * len(weights)

    def visit(index, left, residual):
        if index == 1:
            count[1] = residual
            count[0] = left - residual
            if count[0] >= 0:
                yield count.copy()
            return
        for number in range(min(left, residual // coefficient[index]) + 1):
            count[index] = number
            yield from visit(index - 1, left - number,
                             residual - number * coefficient[index])

    yield from visit(len(weights) - 1, 59, delta)


def psd_information(weights, norm, eigenvalue):
    kappa = eigenvalue + 5
    diagonal = [5 * norm - kappa * a * a for a in weights]
    cap = [59 if kappa * a * a <= norm
           else min(59, 4 * norm // (kappa * a * a - norm)) for a in weights]
    pairs = []
    for i, a in enumerate(weights):
        for j in range(i, len(weights)):
            b = weights[j]
            nonedge = 24 * norm - kappa * (5 * a * a - 2 * a * b + 5 * b * b)
            edge = 24 * norm - kappa * (5 * a * a + 2 * a * b + 5 * b * b)
            pairs.append({
                "first": i, "second": j, "nonedge_determinant_times_norm": nonedge,
                "edge_determinant_times_norm": edge,
                "nonedge_allowed": diagonal[i] > 0 and diagonal[j] > 0 and nonedge >= 0,
                "edge_allowed": diagonal[i] > 0 and diagonal[j] > 0 and edge >= 0,
            })
    return {"weight": weights, "norm": norm, "kappa": kappa,
            "diagonal_times_norm": diagonal, "unconditional_class_cap": cap, "pair": pairs}


def psd_failure(count, information):
    for i, number in enumerate(count):
        if number and information["diagonal_times_norm"][i] <= 0:
            return {"reason": "nonpositive residual diagonal", "weight_index": i}
        if number > information["unconditional_class_cap"][i]:
            return {"reason": "class-sum cap", "weight_index": i}
    expanded = sorted((a for a, number in zip(information["weight"], count)
                       for _ in range(number)), reverse=True)
    total = square = 0
    for k, a in enumerate(expanded, 1):
        total += a
        square += a * a
        # For a nonnegative vector u, u' H u <= 4||u||²+(sum u)².
        if information["kappa"] * total * total > information["norm"] * k * (k + 4):
            return {"reason": "top-weight subset residual Gram bound", "top_count": k}
        following = expanded[k] if k < len(expanded) else 0
        if a * (k + 4) >= total >= following * (k + 4):
            # Optimize u_i proportional to (z_i-total/(k+4))_+.
            if information["kappa"] * ((k + 4) * square - total * total) > (
                4 * information["norm"] * (k + 4)
            ):
                return {"reason": "optimized nonnegative residual Gram bound", "active_count": k}
    for pair in information["pair"]:
        i, j = pair["first"], pair["second"]
        if count[i] * (count[j] - (i == j)) > 0:
            if not pair["edge_allowed"] and not pair["nonedge_allowed"]:
                return {"reason": "no admissible pair sign", "first": i, "second": j}
    return None


def row_patterns(index, weights, count, eigenvalue, edge_allowed):
    total = sum(a * n for a, n in zip(weights, count))
    target = F(total - (eigenvalue + 1) * weights[index], 2)
    assert target.denominator == 1
    bound = [(number - (index == j)) if edge_allowed[index, j] else 0
             for j, number in enumerate(count)]
    assert min(bound) >= 0
    active = [j for j, upper in enumerate(bound) if upper]
    if not active:
        return int(target), [[0] * len(weights)] if target == 0 else []
    pivot = active[0]
    order = active[1:]
    values = [0] * len(weights)
    result = []

    def visit(position, remaining):
        if remaining < 0:
            return
        if position == len(order):
            if remaining % weights[pivot] == 0:
                values[pivot] = remaining // weights[pivot]
                if 0 <= values[pivot] <= bound[pivot]:
                    result.append(values.copy())
            return
        current = order[position]
        rest = order[position + 1:] + [pivot]
        capacity = sum(weights[j] * bound[j] for j in rest)
        low = max(0, (remaining - capacity + weights[current] - 1) // weights[current])
        high = min(bound[current], remaining // weights[current])
        for number in range(low, high + 1):
            values[current] = number
            visit(position + 1, remaining - weights[current] * number)

    visit(0, int(target))
    assert len(result) == len({tuple(row) for row in result})
    return int(target), result


def symmetry_configuration(weights, count, norm, eigenvalue, patterns):
    """Exact rational row-pattern counts with edge symmetry and class-sum caps."""
    active = [i for i, number in enumerate(count) if number]
    pair = [(i, j) for i in active for j in active if i < j]
    internal_cap = [
        min(comb(count[i], 2),
            (4 * count[i] * norm + (norm - (eigenvalue + 5) * weights[i] ** 2) * count[i] ** 2)
            // (4 * norm))
        for i in active
    ]
    assert min(internal_cap) >= 0
    raw_target = [count[i] for i in active] + [0] * len(pair) + [2 * cap for cap in internal_cap]
    columns, label = [], []
    for i in active:
        for index, pattern in enumerate(patterns[i]):
            column = [int(i == j) for j in active]
            column += [pattern[b] if i == a else -pattern[a] if i == b else 0 for a, b in pair]
            column += [pattern[i] if i == j else 0 for j in active]
            columns.append(column)
            label.append([i, index])
    # Upper internal-edge bounds use nonnegative slack variables.
    for index, i in enumerate(active):
        column = [0] * len(raw_target)
        column[len(active) + len(pair) + index] = 1
        columns.append(column)
        label.append(["slack", i])
    # The shared solver omits entries 1 and 2; insert explicit zero identities.
    augmented = [column[:1] + [0, 0] + column[1:] for column in columns]
    target = raw_target[:1] + [0, 0] + raw_target[1:]
    configuration = phase_one(augmented, list(map(F, target)))
    if configuration["status"] == "rationally feasible":
        configuration["witness"] = [
            [label[index], value] for index, value in configuration["witness"]
        ]
    return {
        "active_weight_index": active, "symmetry_pair": pair, "internal_edge_upper_bound": internal_cap,
        "target": target, "configuration": configuration,
    }


def assess(candidate, original, output):
    eigenvalue = candidate["root"][0]["eigenvalue"]
    assert eigenvalue % 4 == 2
    root = candidate["root"][0]
    original_deck = original["deletion_deck"]
    for group_index in candidate["rationally_feasible_joint_class_index"]:
        group = candidate["joint_class"][group_index]
        square_class = group["squarefree_class_by_simple_eigenvalue"][0]
        norm = root["positive_rank_one_trace"] // square_class
        indices = group["allowed_deletion_index"]
        value = [isqrt(root["diagonal"][i] // square_class) for i in indices]
        assert all(square_class * a * a == root["diagonal"][i] and a % 2
                   for i, a in zip(indices, value))
        weights = sorted(set(value))
        matrix = [[F(original_deck[i][j]) for i in indices]
                  for j in range(len(original["derivative_target"]))]
        matrix += [[F(a == b) for a in value] for b in weights]
        reduced, transform, pivots = reduce_with_transform(matrix)
        assert len(pivots) == len(indices), "Selected small groups must have unique multiplicities for fixed weight counts"
        information = psd_information(weights, norm, eigenvalue)
        edge_allowed = {}
        for pair in information["pair"]:
            edge_allowed[pair["first"], pair["second"]] = pair["edge_allowed"]
            edge_allowed[pair["second"], pair["first"]] = pair["edge_allowed"]
        result = {
            "integer_spectrum_id": candidate["integer_spectrum_id"],
            "general_source_id": candidate["general_source_id"],
            "joint_class_index": group_index,
            "joint_squarefree_class": group["squarefree_class_by_simple_eigenvalue"],
            "eigenvalue": eigenvalue, "rank_one_norm": norm,
            "weight": weights, "allowed_deletion_index": indices,
            "deletion_weight": value, "multiplicity_matrix": matrix,
            "multiplicity_rref": reduced, "multiplicity_row_transform": transform,
            "multiplicity_pivot_column": pivots,
            "residual_gram": information, "composition": [], "complete": False,
        }
        output["group"].append(result)
        for count in compositions(weights, norm):
            entry = {"count": count, "status": None}
            result["composition"].append(entry)
            rhs = list(map(F, original["derivative_target"])) + list(map(F, count))
            transformed = [sum(a * b for a, b in zip(row, rhs)) for row in transform]
            obstruction = next((i for i in range(len(indices), len(matrix)) if transformed[i]), None)
            if obstruction is not None:
                entry.update(status="incompatible deletion equations", transformed_row=obstruction,
                             transformed_value=transformed[obstruction])
                continue
            multiplicity = [F(0)] * len(indices)
            for i, pivot in enumerate(pivots):
                multiplicity[pivot] = transformed[i]
            bad = next((i for i, n in enumerate(multiplicity) if n < 0 or n.denominator != 1), None)
            if bad is not None:
                entry.update(status="nonintegral or negative unique deletion multiplicity",
                             deletion_index=indices[bad], multiplicity=multiplicity[bad])
                continue
            entry["deletion_multiplicity"] = [[i, int(n)] for i, n in zip(indices, multiplicity) if n]
            assert all(sum(n * matrix[j][i] for i, n in enumerate(multiplicity)) == rhs[j]
                       for j in range(len(matrix)))
            failure = psd_failure(count, information)
            if failure:
                entry.update(status="residual Gram obstruction", obstruction=failure)
                continue
            patterns, targets = [], []
            failed = None
            for i, number in enumerate(count):
                target, pattern = row_patterns(i, weights, count, eigenvalue, edge_allowed) if number else (None, [])
                targets.append(target)
                patterns.append(pattern)
                if number and not pattern:
                    failed = i
            entry["row_target"] = targets
            entry["row_pattern"] = patterns
            if failed is not None:
                entry.update(status="row subset-sum obstruction", weight_index=failed)
                continue
            entry["symmetry"] = symmetry_configuration(weights, count, norm, eigenvalue, patterns)
            entry["status"] = ("rational symmetric row-pattern solution"
                               if entry["symmetry"]["configuration"]["status"] == "rationally feasible"
                               else "symmetric row-pattern obstruction")
        result["complete"] = True
        result["status_count"] = dict(Counter(row["status"] for row in result["composition"]))
        result["retained_composition_index"] = [
            i for i, row in enumerate(result["composition"])
            if row["status"] == "rational symmetric row-pattern solution"
        ]
        result["excluded"] = not result["retained_composition_index"]
        print("group", result["integer_spectrum_id"], group_index,
              len(result["composition"]), result["status_count"], flush=True)


def main():
    global phase_one
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=58)
    parser.add_argument("--solver", choices=("exact", "verified"), default="exact")
    args = parser.parse_args()
    assert 0 < args.seconds <= 58
    if args.solver == "verified":
        from spectral_rank_one_graph_fast import phase_one as verified_phase_one
        phase_one = verified_phase_one
    rank = load(RANK_SOURCE, RANK_SHA)
    deck = load(DECK_SOURCE, DECK_SHA)
    output = {
        "scope": "Bounded necessary odd-eigenvector graph test of selected integral spectra 3 and 6 only; exhaustive when complete=true",
        "rank_source": RANK_SOURCE, "rank_source_sha256": RANK_SHA,
        "deck_source": DECK_SOURCE, "deck_source_sha256": DECK_SHA,
        "selected_integer_spectrum_id": [3, 6], "group": [], "complete": False,
        "budget_cpu_seconds": args.seconds,
        "configuration_solver": args.solver,
        "limitation": "Symmetric row-pattern witnesses may be rational; neither they nor integer deletion counts construct a Seidel matrix",
    }
    started = time.process_time()
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, args.seconds)
    try:
        original = {row["id"]: row for row in deck["candidate"]}
        for candidate in rank["candidate"]:
            if candidate["integer_spectrum_id"] in output["selected_integer_spectrum_id"]:
                assess(candidate, original[candidate["integer_spectrum_id"]], output)
        output["complete"] = True
    except BudgetExpired:
        output["stop_reason"] = "CPU budget exhausted; unfinished composition and group are not exclusions"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    output["elapsed_cpu_seconds"] = time.process_time() - started
    output["excluded_integer_spectrum_id"] = [
        identifier for identifier in output["selected_integer_spectrum_id"]
        if output["complete"] and all(group["complete"] and group["excluded"]
             for group in output["group"] if group["integer_spectrum_id"] == identifier)
    ]
    write("spectral_rank_one_graph.json", output)
    print(json.dumps({key: value for key, value in output.items() if key != "group"}), flush=True)


if __name__ == "__main__":
    main()
