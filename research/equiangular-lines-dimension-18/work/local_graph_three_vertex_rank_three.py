"""Small exact moment check using the full symmetric bad-span operators."""

from fractions import Fraction as Q
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, combinations_with_replacement, product
from math import lcm
from pathlib import Path
import json
import time

PATH = Path(__file__)
SPEC = spec_from_file_location("multiple", PATH.with_name("local_graph_three_vertex_multiple_frame.py"))
MULT = module_from_spec(SPEC)
SPEC.loader.exec_module(MULT)
PAIRS = tuple(combinations_with_replacement(range(3), 2))


def invert(matrix):
    n = len(matrix)
    a = [[Q(x) for x in row] + [Q(i == j) for j in range(n)]
         for i, row in enumerate(matrix)]
    for i in range(n):
        p = next((j for j in range(i, n) if a[j][i]), None)
        if p is None:
            return None
        a[i], a[p] = a[p], a[i]
        divisor = a[i][i]
        a[i] = [x / divisor for x in a[i]]
        for j in range(n):
            if j != i:
                factor = a[j][i]
                a[j] = [x - factor * y for x, y in zip(a[j], a[i])]
    return [row[n:] for row in a]


def psd(matrix):
    """Exact symmetric elimination, with explicit zero-pivot handling."""
    a = [[Q(x) for x in row] for row in matrix]
    for k in range(len(a)):
        pivot = a[k][k]
        if pivot < 0:
            return False
        if not pivot:
            if any(a[k][j] for j in range(k + 1, len(a))):
                return False
            continue
        for i in range(k + 1, len(a)):
            for j in range(i, len(a)):
                a[i][j] -= a[i][k] * a[k][j] / pivot
                a[j][i] = a[i][j]
    return True


def rank_three_data(row):
    projections = MULT.bad_projections(row["A"], row["B"])
    types = [0] * sum(row["A"]) + [1] * sum(row["B"])
    count = len(types)
    gram = [[2 if i == j else (1 if types[i] == types[j] else -1)
             - sum(x * y for x, y in zip(projections[i], projections[j]))
             for j in range(count)] for i in range(count)]
    for basis in combinations(range(count), 3):
        r = [[gram[i][j] for j in basis] for i in basis]
        inv = invert(r)
        if inv is None:
            continue
        coefficients = [tuple(sum(gram[i][basis[k]] * inv[k][j] for k in range(3))
                              for j in range(3)) for i in range(count)]
        if any(sum(c[i] * r[i][j] * c[j] for i in range(3) for j in range(3)) != 2
               for c in coefficients):
            continue
        order = list(basis) + [i for i in range(count) if i not in basis]
        return ([projections[i] for i in order], r, inv,
                [coefficients[i] for i in order],
                tuple(-sum(gram[i]) for i in basis))
    return None


def qform(vector, inverse):
    return sum(vector[i] * inverse[i][j] * vector[j] for i in range(3) for j in range(3))


def pool(n, dot, inverse, coefficients):
    allowed = [(-1, 1) if d == 0 else (0, -2 * d) for d in dot]
    vectors = [v for v in product(*allowed[:3]) if qform(v, inverse) <= 4
               and all(sum(c[i] * v[i] for i in range(3)) in choices
                       for c, choices in zip(coefficients, allowed))]
    result = {}
    for counts in MULT.weak_compositions(n, len(vectors)):
        mean = tuple(sum(count * v[i] for count, v in zip(counts, vectors)) for i in range(3))
        moment = tuple(sum(count * v[i] * v[j] for count, v in zip(counts, vectors))
                       for i, j in PAIRS)
        result.setdefault(moment, set()).add(mean)
    return result, len(vectors)


def moment_matrix(moment):
    result = [[0] * 3 for _ in range(3)]
    for (i, j), value in zip(PAIRS, moment):
        result[i][j] = result[j][i] = value
    return result


def operator_data(r):
    terms = [[(i, j)] if i == j else [(i, j), (j, i)] for i, j in PAIRS]
    traces = [sum(r[i][j] for i, j in term) for term in terms]
    gram = [[13 * sum(r[j][k] * r[l][i] for i, j in left for k, l in right)
             - traces[a] * traces[b]
             for b, right in enumerate(terms)] for a, left in enumerate(terms)]
    return traces, gram


def has_mean(sets, target):
    possible = {(0, 0, 0)}
    for choices in sets:
        possible = {tuple(u[i] + v[i] for i in range(3)) for u in possible for v in choices}
    return target in possible


def check(row, deadline):
    n = row["good_sizes"]
    projections, r, inverse, coefficients, total_mean = rank_three_data(row)
    dot = [[(-1 if i < 4 else 1) * p[i] for p in projections] for i in range(5)]
    pools_and_sizes = [pool(ni, di, inverse, coefficients) for ni, di in zip(n, dot)]
    pools = [p[0] for p in pools_and_sizes]
    traces, bad = operator_data(r)
    report = {"A": row["A"], "B": row["B"], "good_sizes": n,
              "allowed_pairing_counts": [p[1] for p in pools_and_sizes],
              "loss_count": 0, "losses_completed": 0, "moment_cases": 0, "psd_cases": 0,
              "psd_and_total_mean_cases": 0, "first_witness": None,
              "surviving_losses": [], "complete": True}
    for losses in MULT.FIVE.frame_losses(n):
        choices = [[(moment, {m for m in means if qform(m, inverse) <= 4 * loss})
                    for moment, means in p.items()] for p, loss in zip(pools, losses)]
        choices = [[entry for entry in block if entry[1]] for block in choices]
        report["loss_count"] += 1
        inv_good, scale, null = MULT.scaled_inverse(n, losses)
        survived = False
        for picked in product(*choices):
            report["moment_cases"] += 1
            if report["moment_cases"] % 100 == 0 and time.process_time() > deadline:
                report["complete"] = False
                report["moment_cases_completed"] = report["moment_cases"] - 1
                return report
            cross = [[13 * picked[i][0][j] * (1 if a == b else 2) - 4 * n[i] * traces[j]
                      for i in range(5)] for j, (a, b) in enumerate(PAIRS)]
            if null and any(sum(x * y for x, y in zip(null, column)) for column in cross):
                continue
            schur = [[0] * 6 for _ in range(6)]
            reject = False
            for i in range(6):
                schur[i][i] = bad[i][i] * scale - MULT.quadratic(cross[i], inv_good, cross[i])
                if schur[i][i] < 0:
                    reject = True
                    break
            if reject:
                continue
            for i in range(6):
                for j in range(i + 1, 6):
                    value = bad[i][j] * scale - MULT.quadratic(cross[i], inv_good, cross[j])
                    schur[i][j] = schur[j][i] = value
                    if value * value > schur[i][i] * schur[j][j]:
                        reject = True
                        break
                if reject:
                    break
            if reject or not psd(schur):
                continue
            report["psd_cases"] += 1
            if not has_mean([entry[1] for entry in picked], total_mean):
                continue
            report["psd_and_total_mean_cases"] += 1
            survived = True
            if report["first_witness"] is None:
                report["first_witness"] = {"losses": losses,
                                           "moments": [entry[0] for entry in picked]}
        if survived:
            report["surviving_losses"].append(losses)
        report["losses_completed"] += 1
    report["moment_cases_completed"] = report["moment_cases"]
    return report


def main():
    start = time.process_time()
    rows = json.loads(PATH.with_name("local_graph_three_vertex_frame.json").read_text())["patterns"]
    selected = [row for row in rows if row["excluded_by"] is None and rank_three_data(row)]
    selected.sort(key=lambda row: -row["bad_count"])
    report = {"scope": "Necessary eleven-operator and class-mean conditions.",
              "cpu_limit_seconds": 60, "patterns": []}
    for row in selected:
        result = check(row, start + 60)
        report["patterns"].append(result)
        print(json.dumps({k: v for k, v in result.items()
                          if k not in ("first_witness", "surviving_losses")}), flush=True)
        if not result["complete"]:
            break
    report["cpu_seconds"] = time.process_time() - start
    report["complete"] = len(report["patterns"]) == len(selected) and all(
        row["complete"] for row in report["patterns"])
    report["interpretation"] = (
        "Survivors satisfy necessary moment conditions only; no line configuration is constructed.")
    incomplete = next((row for row in report["patterns"] if not row["complete"]), None)
    if incomplete:
        report["partial_frontier"] = {
            "A": incomplete["A"], "B": incomplete["B"],
            "completed_loss_vectors": incomplete["losses_completed"],
            "next_zero_based_loss_index": incomplete["losses_completed"],
            "note": "Restart the partly processed loss vector before claiming further completeness.",
        }
    report["not_started"] = [
        {"A": row["A"], "B": row["B"]} for row in selected[len(report["patterns"]):]]
    PATH.with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
