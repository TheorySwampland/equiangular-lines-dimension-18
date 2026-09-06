"""Independent complete audit of the selected odd-eigenvector graph tests.

No producer or solver imports, no LP solves. Composition completeness and row
pattern completeness use independent generating-function coefficient counts,
together with membership and uniqueness. Every linear and PSD obstruction and
every rational symmetry witness is checked directly in the original data.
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
RESULT_SHA = "04f54e1e5bdeba1772be6e02cc7f60714f48f149cf960398b46f77588c1f3334"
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


def composition_count(weights, norm):
    """Coefficient of y^59 x^((norm-59)/8) in product_a 1/(1-y*x^((a²-1)/8))."""
    assert (norm - 59) % 8 == 0
    target = (norm - 59) // 8
    coefficient = [[0] * (target + 1) for _ in range(60)]
    coefficient[0][0] = 1
    for weight in weights:
        exponent = (weight * weight - 1) // 8
        updated = [[0] * (target + 1) for _ in range(60)]
        for number in range(60):
            for degree in range(target + 1):
                updated[number][degree] = coefficient[number][degree]
                if number and degree >= exponent:
                    updated[number][degree] += updated[number - 1][degree - exponent]
        coefficient = updated
    return coefficient[59][target]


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
    edge_allowed, nonedge_allowed = {}, {}
    for pair in pairs:
        i, j = pair["first"], pair["second"]
        for sign, name, allowed in ((1, "nonedge", nonedge_allowed), (-1, "edge", edge_allowed)):
            off_diagonal = sign - c * weights[i] * weights[j]
            determinant = diagonal[i] * diagonal[j] - off_diagonal ** 2
            assert norm * determinant == pair[name + "_determinant_times_norm"]
            permitted = diagonal[i] > 0 and diagonal[j] > 0 and determinant >= 0
            assert permitted == pair[name + "_allowed"]
            allowed[i, j] = allowed[j, i] = permitted
    return diagonal, cap, edge_allowed, nonedge_allowed


def nonnegative_form(selected, norm, eigenvalue):
    """Direct quadratic evaluation on u_i=z_i-sum(z)/(k+4)."""
    threshold = F(sum(selected), len(selected) + 4)
    u = [F(a) - threshold for a in selected]
    assert all(x >= 0 for x in u)
    return 4 * dot(u, u) + sum(u) ** 2 - F(eigenvalue + 5, norm) * dot(u, selected) ** 2


def positivity_check(group, count, diagonal, cap, edge_allowed, nonedge_allowed):
    weights, norm, eigenvalue = group["weight"], group["rank_one_norm"], group["eigenvalue"]
    assert all(not n or diagonal[i] > 0 for i, n in enumerate(count))
    assert all(n <= cap[i] for i, n in enumerate(count))
    for i in range(len(count)):
        for j in range(i, len(count)):
            if count[i] * (count[j] - (i == j)) > 0:
                assert edge_allowed[i, j] or nonedge_allowed[i, j]
    c = F(eigenvalue + 5, norm)
    expanded = sorted((a for a, n in zip(weights, count) for _ in range(n)), reverse=True)
    for k in range(1, 60):
        selected = expanded[:k]
        total = sum(selected)
        assert k * (k + 4) - c * total * total >= 0
        threshold = F(total, k + 4)
        following = expanded[k] if k < 59 else 0
        if selected[-1] >= threshold >= following:
            assert nonnegative_form(selected, norm, eigenvalue) >= 0


def obstruction_check(group, entry, cap):
    weights, norm, eigenvalue = group["weight"], group["rank_one_norm"], group["eigenvalue"]
    count = entry["count"]
    obstruction = entry["obstruction"]
    if obstruction["reason"] == "class-sum cap":
        i = obstruction["weight_index"]
        assert count[i] > cap[i]
        form = 4 * count[i] + (1 - F((eigenvalue + 5) * weights[i] ** 2, norm)) * count[i] ** 2
        assert form < 0
        return {"count": count, "reason": obstruction["reason"], "quadratic_form": str(form)}
    assert obstruction["reason"] == "optimized nonnegative residual Gram bound"
    k = obstruction["active_count"]
    expanded = sorted((a for a, n in zip(weights, count) for _ in range(n)), reverse=True)
    selected = expanded[:k]
    threshold = F(sum(selected), k + 4)
    assert selected[-1] >= threshold >= (expanded[k] if k < 59 else 0)
    form = nonnegative_form(selected, norm, eigenvalue)
    assert form < 0
    return {"count": count, "reason": obstruction["reason"], "active_count": k,
            "selected_weight": selected, "threshold": str(threshold), "quadratic_form": str(form)}


def symmetry_check(group, entry):
    weights, norm, eigenvalue = group["weight"], group["rank_one_norm"], group["eigenvalue"]
    count, patterns, symmetry = entry["count"], entry["row_pattern"], entry["symmetry"]
    active = [i for i, n in enumerate(count) if n]
    pair = [(i, j) for i in active for j in active if i < j]
    assert symmetry["active_weight_index"] == active
    assert symmetry["symmetry_pair"] == [list(p) for p in pair]
    internal_cap = []
    for i in active:
        n, a = count[i], weights[i]
        form = 4 * n + (1 - F((eigenvalue + 5) * a * a, norm)) * n * n
        internal_cap.append(min(comb(n, 2), form // 4))
    assert internal_cap == symmetry["internal_edge_upper_bound"]
    raw_target = [count[i] for i in active] + [0] * len(pair) + [2 * x for x in internal_cap]
    assert symmetry["target"] == raw_target[:1] + [0, 0] + raw_target[1:]
    configuration = symmetry["configuration"]
    assert configuration["status"] == "rationally feasible"
    witness = configuration["witness"]
    assert len({tuple(label) for label, value in witness}) == len(witness)
    mass = {i: F(0) for i in active}
    directed = {(i, j): F(0) for i in active for j in active}
    slack = {i: F(0) for i in active}
    has_fraction = False
    for label, text in witness:
        coefficient = F(text)
        assert coefficient >= 0
        has_fraction |= coefficient.denominator != 1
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
    return has_fraction


def audit_group(group, rank, original):
    identifier = group["integer_spectrum_id"]
    candidate, = [r for r in rank["candidate"] if r["integer_spectrum_id"] == identifier]
    deck_record, = [r for r in original["candidate"] if r["id"] == identifier]
    assert group["general_source_id"] == candidate["general_source_id"]
    assert group["complete"] is True and group["excluded"] is False
    joint = candidate["joint_class"][group["joint_class_index"]]
    assert candidate["rationally_feasible_joint_class_index"] == [group["joint_class_index"]]
    assert joint["allowed_deletion_index"] == group["allowed_deletion_index"]
    assert joint["squarefree_class_by_simple_eigenvalue"] == group["joint_squarefree_class"]
    root = candidate["root"][0]
    assert root["eigenvalue"] == group["eigenvalue"] and group["eigenvalue"] % 4 == 2
    square_class = group["joint_squarefree_class"][0]
    norm = group["rank_one_norm"]
    assert root["positive_rank_one_trace"] == square_class * norm
    indices = group["allowed_deletion_index"]
    value = [isqrt(root["diagonal"][i] // square_class) for i in indices]
    assert value == group["deletion_weight"]
    assert all(square_class * a * a == root["diagonal"][i] and a % 2 == 1 for i, a in zip(indices, value))
    weights = sorted(set(value))
    assert weights == group["weight"]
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
    diagonal, cap, edge_allowed, nonedge_allowed = residual_check(group)
    records = group["composition"]
    assert len(records) == len({tuple(row["count"]) for row in records}) == composition_count(weights, norm)
    statuses = Counter()
    pattern_total = pattern_lists = witnesses = fractional_witnesses = 0
    integer_counts, retained, psd = [], [], []
    for entry_index, entry in enumerate(records):
        count = entry["count"]
        assert len(count) == len(weights) and all(type(n) is int and n >= 0 for n in count)
        assert sum(count) == 59 and dot([a * a for a in weights], count) == norm
        rhs = target + list(map(F, count))
        changed = [dot(row, rhs) for row in transform]
        state = entry["status"]
        assert state is not None
        statuses[state] += 1
        if state == "incompatible deletion equations":
            row = entry["transformed_row"]
            assert width <= row < len(matrix) and reduced[row] == [0] * width
            assert changed[row] == F(entry["transformed_value"]) != 0
            continue
        assert changed[width:] == [0] * (len(matrix) - width)
        multiplicity = changed[:width]
        assert [dot(row, multiplicity) for row in matrix] == rhs
        if state == "nonintegral or negative unique deletion multiplicity":
            index = indices.index(entry["deletion_index"])
            n = multiplicity[index]
            assert n == F(entry["multiplicity"]) and (n < 0 or n.denominator != 1)
            continue
        assert all(n >= 0 and n.denominator == 1 for n in multiplicity)
        assert entry["deletion_multiplicity"] == [[i, int(n)] for i, n in zip(indices, multiplicity) if n]
        integer_counts.append(tuple(count))
        if identifier == 3:
            t = count[-1]
            assert count == [3 * t - 12, 38 - t, 33 - 3 * t, t] and 4 <= t <= 11
        else:
            assert identifier == 6
            q = dict(zip(indices, multiplicity))
            a, f, g = q[0], q[46], q[48] / 2
            assert g.denominator == 1
            assert q[5] == 36 and q[6] == 3 * g - 3 * a - f - 4
            assert q[16] == 15 + 3 * a + 3 * f - 2 * g
            assert q[29] == 12 - a - 3 * f - 3 * g
        if state == "residual Gram obstruction":
            psd.append(obstruction_check(group, entry, cap))
            continue
        assert state == "rational symmetric row-pattern solution"
        positivity_check(group, count, diagonal, cap, edge_allowed, nonedge_allowed)
        patterns, targets = entry["row_pattern"], entry["row_target"]
        assert len(patterns) == len(targets) == len(weights)
        total = dot(weights, count)
        for i, number in enumerate(count):
            if not number:
                assert targets[i] is None and patterns[i] == []
                continue
            numerator = total - (group["eigenvalue"] + 1) * weights[i]
            assert numerator % 2 == 0 and targets[i] == numerator // 2
            bound = [n - (i == j) if edge_allowed[i, j] else 0 for j, n in enumerate(count)]
            assert len({tuple(pattern) for pattern in patterns[i]}) == len(patterns[i])
            for pattern in patterns[i]:
                assert len(pattern) == len(weights)
                assert all(type(n) is int and 0 <= n <= b for n, b in zip(pattern, bound))
                assert dot(weights, pattern) == targets[i]
            assert pattern_count(weights, bound, targets[i]) == len(patterns[i]) > 0
            pattern_lists += 1
            pattern_total += len(patterns[i])
        fractional_witnesses += symmetry_check(group, entry)
        witnesses += 1
        retained.append(entry_index)
    assert dict(statuses) == group["status_count"]
    assert retained == group["retained_composition_index"]
    expected = ([tuple([3 * t - 12, 38 - t, 33 - 3 * t, t]) for t in range(4, 12)]
                if identifier == 3 else [(47, 2, 10, 0, 0), (45, 5, 9, 0, 0), (43, 8, 8, 0, 0),
                                        (48, 2, 8, 1, 0), (50, 1, 7, 0, 1), (48, 4, 6, 0, 1), (53, 0, 4, 0, 2)])
    assert set(integer_counts) == set(expected)
    return {"integer_spectrum_id": identifier, "general_source_id": group["general_source_id"],
            "composition_count": len(records), "status_count": dict(statuses),
            "integer_deletion_count": len(integer_counts), "integer_weight_composition": integer_counts,
            "row_pattern_list_count": pattern_lists, "row_pattern_count": pattern_total,
            "rational_symmetry_witness_count": witnesses, "fractional_witness_count": fractional_witnesses,
            "PSD_obstruction": psd, "excluded": False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=5)
    args = parser.parse_args()
    assert 0 < args.seconds <= 5
    started = time.process_time()

    def expire(signum, frame):
        raise TimeoutError("Static audit CPU budget exhausted")

    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, args.seconds)
    result = load("spectral_rank_one_graph.json", RESULT_SHA)
    rank = load(result["rank_source"], RANK_SHA)
    original = load(result["deck_source"], DECK_SHA)
    assert result["rank_source_sha256"] == RANK_SHA and result["deck_source_sha256"] == DECK_SHA
    assert result["complete"] is True and result["excluded_integer_spectrum_id"] == []
    assert result["selected_integer_spectrum_id"] == [3, 6]
    assert [g["integer_spectrum_id"] for g in result["group"]] == [3, 6]
    report = [audit_group(group, rank, original) for group in result["group"]]
    assert [r["composition_count"] for r in report] == [154, 66]
    assert [r["integer_deletion_count"] for r in report] == [8, 7]
    assert [r["rational_symmetry_witness_count"] for r in report] == [8, 4]
    assert [r["fractional_witness_count"] for r in report] == [8, 4]
    assert [len(r["PSD_obstruction"]) for r in report] == [0, 3]
    signal.setitimer(signal.ITIMER_PROF, 0)
    elapsed = time.process_time() - started
    audit = {
        "complete": True, "scope": "Independent complete static audit of selected integral spectra 3 and 6 only",
        "result_sha256": RESULT_SHA, "rank_source_sha256": RANK_SHA, "deck_source_sha256": DECK_SHA,
        "audited_integer_spectrum_id": [3, 6], "composition_count": 220,
        "integer_deletion_count": 15, "PSD_obstruction_count": 3,
        "row_pattern_list_count": sum(r["row_pattern_list_count"] for r in report),
        "row_pattern_count": sum(r["row_pattern_count"] for r in report),
        "rational_symmetry_witness_count": 12, "excluded_integer_spectrum_id": [],
        "linear_programs_solved": False, "composition_search_extended": False,
        "composition_completeness_method": "Bivariate generating-function coefficient count plus membership and uniqueness",
        "pattern_completeness_method": "Bounded-knapsack generating-function coefficient count plus membership and uniqueness",
        "elapsed_cpu_seconds": elapsed, "group": report,
    }
    (ROOT / "spectral_rank_one_graph_audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    print("PASS: all 220 compositions, 15 integer deletion families, 3 PSD obstructions, and 12 exact primal witnesses")
    print(f"Complete for selected spectra only; no spectral exclusions; audit CPU {elapsed:.6f}s")


if __name__ == "__main__":
    main()
