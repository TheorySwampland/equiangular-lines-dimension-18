"""Static independent audit of the saved partial odd-eigenvector graph test.

This checks saved records only. It never extends the composition search or
solves an LP. Complete saved row-pattern lists are checked by an independent
bounded-knapsack coefficient count, together with membership and uniqueness.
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


ROOT = Path(__file__).resolve().parent
RESULT_SHA = "b3e20f13e32a604bdee71bb51444cedd93217f906420fcfbe6c30f039bc41c0b"
RANK_SHA = "52fd633d224993a05f651bb711cf25483e8abbcbc9564b9d8cb354ad6376e53a"
DECK_SHA = "7f8998917fdaa755c7c401e60ac80e87b5b640609b7fcf7cd0313027746404d5"


def load(name, expected):
    raw = (ROOT / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected
    return json.loads(raw)


def dot(a, b):
    assert len(a) == len(b)
    return sum(x * y for x, y in zip(a, b))


def matrix_rational(matrix):
    return [list(map(F, row)) for row in matrix]


def pattern_count(weights, bound, target):
    """Coefficient of x^target in product_j(1+x^w_j+...+x^(bound_j*w_j))."""
    if target < 0:
        return 0
    coefficient = [1] + [0] * target
    for weight, count in zip(weights, bound):
        updated = [0] * (target + 1)
        for exponent in range(target + 1):
            updated[exponent] = coefficient[exponent]
            if exponent >= weight:
                updated[exponent] += updated[exponent - weight]
            if exponent >= (count + 1) * weight:
                updated[exponent] -= coefficient[exponent - (count + 1) * weight]
        coefficient = updated
    return coefficient[target]


def residual_check(group):
    weights, norm, eigenvalue = group["weight"], group["rank_one_norm"], group["eigenvalue"]
    information = group["residual_gram"]
    kappa = eigenvalue + 5
    c = F(kappa, norm)
    diagonal = [5 - c * a * a for a in weights]
    assert information["weight"] == weights and information["norm"] == norm
    assert information["kappa"] == kappa
    assert [norm * d for d in diagonal] == information["diagonal_times_norm"]
    cap = [59 if c * a * a <= 1 else min(59, 4 // (c * a * a - 1)) for a in weights]
    assert cap == information["unconditional_class_cap"]
    pairs = information["pair"]
    assert [(p["first"], p["second"]) for p in pairs] == [
        (i, j) for i in range(len(weights)) for j in range(i, len(weights))]
    edge_allowed = {}
    for pair in pairs:
        i, j = pair["first"], pair["second"]
        for sign, name in ((1, "nonedge"), (-1, "edge")):
            off_diagonal = sign - c * weights[i] * weights[j]
            determinant = diagonal[i] * diagonal[j] - off_diagonal ** 2
            assert norm * determinant == pair[name + "_determinant_times_norm"]
            assert (diagonal[i] > 0 and diagonal[j] > 0 and determinant >= 0) == pair[name + "_allowed"]
        edge_allowed[i, j] = edge_allowed[j, i] = pair["edge_allowed"]
    return diagonal, cap, edge_allowed


def positivity_check(weights, count, norm, eigenvalue, diagonal, cap, edge_allowed):
    assert all(not n or diagonal[i] > 0 for i, n in enumerate(count))
    assert all(n <= cap[i] for i, n in enumerate(count))
    c = F(eigenvalue + 5, norm)
    expanded = sorted((a for a, n in zip(weights, count) for _ in range(n)), reverse=True)
    for k in range(1, 60):
        selected = expanded[:k]
        total = sum(selected)
        assert k * (k + 4) - c * total * total >= 0
        threshold = F(total, k + 4)
        following = expanded[k] if k < 59 else 0
        if selected[-1] >= threshold >= following:
            # Directly evaluate the quadratic form on the asserted optimizer.
            u = [F(a) - threshold for a in selected]
            assert all(x >= 0 for x in u)
            upper = 4 * dot(u, u) + sum(u) ** 2
            rank_one = c * dot(u, selected) ** 2
            assert upper >= rank_one


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=1.5)
    args = parser.parse_args()
    assert 0 < args.seconds <= 1.5
    started = time.process_time()

    def expire(signum, frame):
        raise TimeoutError("Static audit CPU budget exhausted")

    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, args.seconds)
    result = load("spectral_rank_one_graph_checkpoint.json", RESULT_SHA)
    rank = load(result["rank_source"], RANK_SHA)
    original = load(result["deck_source"], DECK_SHA)
    assert result["rank_source_sha256"] == RANK_SHA
    assert result["deck_source_sha256"] == DECK_SHA
    assert result["complete"] is False and result["excluded_integer_spectrum_id"] == []
    assert result["selected_integer_spectrum_id"] == [3, 6]
    assert len(result["group"]) == 1
    group, = result["group"]
    assert group["integer_spectrum_id"] == group["general_source_id"] == 3
    assert group["complete"] is False and "excluded" not in group
    candidate, = [r for r in rank["candidate"] if r["integer_spectrum_id"] == 3]
    deck_record, = [r for r in original["candidate"] if r["id"] == 3]
    joint = candidate["joint_class"][group["joint_class_index"]]
    assert candidate["rationally_feasible_joint_class_index"] == [group["joint_class_index"]]
    assert joint["allowed_deletion_index"] == group["allowed_deletion_index"]
    assert joint["squarefree_class_by_simple_eigenvalue"] == group["joint_squarefree_class"] == [1]
    root, = candidate["root"]
    assert root["eigenvalue"] == group["eigenvalue"] == 6
    assert group["rank_one_norm"] == root["positive_rank_one_trace"] == 1155
    indices = group["allowed_deletion_index"]
    value = [isqrt(root["diagonal"][i]) for i in indices]
    assert value == group["deletion_weight"]
    assert all(a * a == root["diagonal"][i] and a % 2 == 1 for i, a in zip(indices, value))
    weights = sorted(set(value))
    assert weights == group["weight"] == [1, 3, 5, 9]
    target = list(map(F, deck_record["derivative_target"]))
    deck = deck_record["deletion_deck"]
    expected_matrix = [[F(deck[i][j]) for i in indices] for j in range(len(target))]
    expected_matrix += [[F(a == b) for a in value] for b in weights]
    matrix = matrix_rational(group["multiplicity_matrix"])
    assert matrix == expected_matrix
    reduced = matrix_rational(group["multiplicity_rref"])
    transform = matrix_rational(group["multiplicity_row_transform"])
    assert [[dot(row, column) for column in zip(*matrix)] for row in transform] == reduced
    width = len(indices)
    assert group["multiplicity_pivot_column"] == list(range(width))
    assert reduced == [[F(i == j) for j in range(width)] for i in range(width)] + [
        [F(0)] * width for _ in range(len(matrix) - width)]
    diagonal, cap, edge_allowed = residual_check(group)

    status = Counter()
    pattern_total = pattern_list_count = witness_count = compatible_count = 0
    compatible_report = []
    records = group["composition"]
    assert len(records) == 79 and len({tuple(row["count"]) for row in records}) == 79
    for entry in records:
        count = entry["count"]
        assert len(count) == 4 and all(type(n) is int and n >= 0 for n in count)
        assert sum(count) == 59 and dot([a * a for a in weights], count) == 1155
        rhs = target + list(map(F, count))
        changed = [dot(row, rhs) for row in transform]
        state = entry["status"]
        status[str(state)] += 1
        if state == "incompatible deletion equations":
            row = entry["transformed_row"]
            assert width <= row < len(matrix)
            assert reduced[row] == [0] * width
            assert changed[row] == F(entry["transformed_value"]) != 0
            continue
        assert state in (None, "rational symmetric row-pattern solution")
        assert changed[width:] == [0] * (len(matrix) - width)
        multiplicity = changed[:width]
        assert all(n >= 0 and n.denominator == 1 for n in multiplicity)
        assert [dot(row, multiplicity) for row in matrix] == rhs
        assert entry["deletion_multiplicity"] == [[i, int(n)] for i, n in zip(indices, multiplicity) if n]
        t = count[-1]
        assert count == [3 * t - 12, 38 - t, 33 - 3 * t, t] and 4 <= t <= 11
        positivity_check(weights, count, 1155, 6, diagonal, cap, edge_allowed)
        patterns = entry["row_pattern"]
        targets = entry["row_target"]
        assert len(patterns) == len(targets) == len(weights)
        total = dot(weights, count)
        for i, number in enumerate(count):
            if not number:
                assert targets[i] is None and patterns[i] == []
                continue
            numerator = total - 7 * weights[i]
            assert numerator % 2 == 0 and targets[i] == numerator // 2
            bound = [n - (i == j) if edge_allowed[i, j] else 0 for j, n in enumerate(count)]
            assert len({tuple(pattern) for pattern in patterns[i]}) == len(patterns[i])
            for pattern in patterns[i]:
                assert len(pattern) == len(weights)
                assert all(type(n) is int and 0 <= n <= b for n, b in zip(pattern, bound))
                assert dot(weights, pattern) == targets[i]
            assert pattern_count(weights, bound, targets[i]) == len(patterns[i])
            assert patterns[i]
            pattern_list_count += 1
            pattern_total += len(patterns[i])
        compatible_count += 1
        compatible_report.append({"count": count, "status": state,
                                  "row_pattern_count": [len(p) for p in patterns]})
        if state is None:
            assert entry is records[-1] and "symmetry" not in entry
            continue
        symmetry = entry["symmetry"]
        active = [i for i, n in enumerate(count) if n]
        pair = [(i, j) for i in active for j in active if i < j]
        assert symmetry["active_weight_index"] == active
        assert symmetry["symmetry_pair"] == [list(p) for p in pair]
        internal_cap = []
        for i in active:
            n, a = count[i], weights[i]
            norm_bound = F(4 * n, 1) + (1 - F(11 * a * a, 1155)) * n * n
            internal_cap.append(min(comb(n, 2), norm_bound // 4))
        assert internal_cap == symmetry["internal_edge_upper_bound"]
        raw_target = [count[i] for i in active] + [0] * len(pair) + [2 * x for x in internal_cap]
        expected_target = raw_target[:1] + [0, 0] + raw_target[1:]
        assert symmetry["target"] == expected_target
        configuration = symmetry["configuration"]
        assert configuration["status"] == "rationally feasible"
        witness = configuration["witness"]
        assert len({tuple(label) for label, value in witness}) == len(witness)
        mass = {i: F(0) for i in active}
        directed = {(i, j): F(0) for i in active for j in active}
        slack = {i: F(0) for i in active}
        for label, text in witness:
            coefficient = F(text)
            assert coefficient >= 0
            i, index = label
            if i == "slack":
                assert index in active
                slack[index] += coefficient
            else:
                assert i in active and 0 <= index < len(patterns[i])
                mass[i] += coefficient
                for j in active:
                    directed[i, j] += coefficient * patterns[i][index][j]
        assert all(mass[i] == count[i] for i in active)
        assert all(directed[i, j] == directed[j, i] for i, j in pair)
        assert all(directed[i, i] + slack[i] == 2 * bound for i, bound in zip(active, internal_cap))
        witness_count += 1

    assert status == {"incompatible deletion equations": 75,
                      "rational symmetric row-pattern solution": 3, "None": 1}
    assert compatible_count == 4 and witness_count == 3
    assert [row["count"] for row in compatible_report] == [[0, 34, 21, 4], [3, 33, 18, 5],
                                                           [6, 32, 15, 6], [9, 31, 12, 7]]
    signal.setitimer(signal.ITIMER_PROF, 0)
    elapsed = time.process_time() - started
    audit = {
        "complete_for_saved_records": True, "original_search_complete": False,
        "scope": "All saved data of one unfinished group; no claim of complete composition or spectrum coverage",
        "result_sha256": RESULT_SHA, "rank_source_sha256": RANK_SHA, "deck_source_sha256": DECK_SHA,
        "audited_integer_spectrum_id": [3], "selected_but_not_entered_integer_spectrum_id": [6],
        "saved_composition_count": 79, "exact_linear_obstruction_count": 75,
        "compatible_integer_deletion_count": compatible_count,
        "complete_saved_row_pattern_list_count": pattern_list_count,
        "saved_row_pattern_count": pattern_total, "rational_symmetry_witness_count": witness_count,
        "interrupted_composition_count": 1, "excluded_integer_spectrum_id": [],
        "compositions_extended": False, "linear_programs_solved": False,
        "pattern_completeness_method": "Bounded-knapsack generating-function coefficient count plus membership and uniqueness",
        "elapsed_cpu_seconds": elapsed, "compatible_composition": compatible_report,
    }
    (ROOT / "spectral_rank_one_graph_checkpoint_audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(f"PASS: 75 exact obstructions, 4 integer deletion counts, {pattern_list_count} complete pattern lists, 3 primal witnesses")
    print(f"Partial search remains partial; no exclusions; audit CPU {elapsed:.6f}s")


if __name__ == "__main__":
    main()
