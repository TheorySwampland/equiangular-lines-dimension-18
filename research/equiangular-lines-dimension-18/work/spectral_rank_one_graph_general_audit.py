"""Independent exact audit of every general odd-eigenvector graph count.

No producer, Sage, or solver imports. Count completeness follows from an
independent bivariate generating-function coefficient and membership plus
uniqueness. Projection completeness uses exact span/annihilator checks and
the complete common Minkowski facet-normal family. Every discarded count has
a directly checked obstruction; every retained count passes all stated tests.
"""

from collections import Counter
from fractions import Fraction as F
import hashlib
from itertools import combinations
import json
from math import gcd, isqrt, lcm
from pathlib import Path
import signal
import time


ROOT = Path(__file__).resolve().parent
RESULT_SHA = "8bc3be3d69171874b4ce4bef81ce604a50b4357d22544c0e8c7c704b1049dfc3"
RANK_SHA = "52fd633d224993a05f651bb711cf25483e8abbcbc9564b9d8cb354ad6376e53a"
DECK_SHA = "7f8998917fdaa755c7c401e60ac80e87b5b640609b7fcf7cd0313027746404d5"
SELECTED = [8, 12, 14, 18, 24, 27, 28]


def dot(first, second):
    assert len(first) == len(second)
    return sum(a * b for a, b in zip(first, second))


def load(name, expected):
    raw = (ROOT / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected, name
    return json.loads(raw)


def rref(rows, width):
    rows = [list(map(F, row)) for row in rows]
    assert all(len(row) == width for row in rows)
    pivot = []
    for column in range(width):
        found = next((i for i in range(len(pivot), len(rows)) if rows[i][column]), None)
        if found is None:
            continue
        position = len(pivot)
        rows[position], rows[found] = rows[found], rows[position]
        scale = rows[position][column]
        rows[position] = [entry / scale for entry in rows[position]]
        for i in range(len(rows)):
            if i != position:
                scale = rows[i][column]
                rows[i] = [a - scale * b for a, b in zip(rows[i], rows[position])]
        pivot.append(column)
    return rows, pivot


def primitive(row):
    row = list(map(F, row))
    denominator = lcm(*(x.denominator for x in row))
    integer = [int(x * denominator) for x in row]
    divisor = gcd(*integer)
    assert divisor
    integer = [x // divisor for x in integer]
    if next(x for x in integer if x) < 0:
        integer = [-x for x in integer]
    return tuple(integer)


def normal_family(directions, dimension):
    """Nullspaces of every independent dimension-minus-one direction subset."""
    if dimension == 0:
        return set()
    normal = set()
    for selected in combinations(directions, dimension - 1):
        reduced, pivot = rref(selected, dimension)
        if len(pivot) != dimension - 1:
            continue
        free, = set(range(dimension)) - set(pivot)
        vector = [F(i == free) for i in range(dimension)]
        for row, column in zip(reduced, pivot):
            vector[column] = -row[free]
        vector = primitive(vector)
        normal.add(vector)
        normal.add(tuple(-x for x in vector))
    return normal


def composition_count(weights, norm):
    """Coefficient [y^59 x^target] product_a (1-y*x^exponent_a)^(-1)."""
    least = min(weights) ** 2
    difference = [a * a - least for a in weights]
    divisor = gcd(*difference)
    assert divisor > 0 and (norm - 59 * least) % divisor == 0
    target = (norm - 59 * least) // divisor
    if target < 0:
        return 0
    coefficient = [[0] * (target + 1) for _ in range(60)]
    coefficient[0][0] = 1
    for delta in difference:
        exponent = delta // divisor
        updated = [[0] * (target + 1) for _ in range(60)]
        for number in range(60):
            for degree in range(target + 1):
                updated[number][degree] = coefficient[number][degree]
                if number and degree >= exponent:
                    updated[number][degree] += updated[number - 1][degree - exponent]
        coefficient = updated
    return coefficient[59][target]


def bounded_coefficient(weights, bound, target):
    """Coefficient [x^target] product_j(1+x^a_j+...+x^(bound_j*a_j))."""
    if target < 0 or target > dot(weights, bound):
        return 0
    coefficient = [1] + [0] * target
    for weight, number in zip(weights, bound):
        updated = [0] * (target + 1)
        stop = (number + 1) * weight
        for degree in range(target + 1):
            value = coefficient[degree]
            if degree >= weight:
                value += updated[degree - weight]
            if degree >= stop:
                value -= coefficient[degree - stop]
            assert value >= 0
            updated[degree] = value
        coefficient = updated
    return coefficient[target]


def projection_check(group, deck, target):
    projection = group["projection"]
    weights, label = group["weight"], group["deletion_weight"]
    coordinate = projection["free_coordinate"]
    assert coordinate == list(range(3, len(target)))
    assert all(child[:3] == deck[0][:3] for child in deck)
    assert all(target[j] == 59 * deck[0][j] for j in range(3))
    classes = [[i for i, a in enumerate(label) if a == b] for b in weights]
    assert classes == projection["class_local_deletion_index"]
    vertices = [[child[j] for j in coordinate] for child in deck]
    anchors = [vertices[indices[0]] for indices in classes]
    assert anchors == projection["anchor"]
    difference = {
        tuple(a - b for a, b in zip(vertices[i], vertices[j]))
        for indices in classes for i, j in combinations(indices, 2)
    } - {tuple(0 for _ in coordinate)}
    assert difference == set(map(tuple, projection["within_class_difference"]))
    assert len(difference) == len(projection["within_class_difference"])
    dimension = len(rref(difference, len(coordinate))[1])
    assert dimension == projection["difference_span_dimension"] <= 3
    chart = projection["coordinate_chart"]
    assert len(chart) == len(set(chart)) == dimension
    assert all(0 <= j < len(coordinate) for j in chart)
    basis = [list(map(F, row)) for row in projection["span_basis_column"]]
    assert len(basis) == len(rref(basis, len(coordinate))[1]) == dimension
    assert len(rref(basis + list(difference), len(coordinate))[1]) == dimension
    embedding = [list(map(F, row)) for row in projection["chart_embedding"]]
    assert len(embedding) == len(coordinate)
    assert all(len(row) == dimension for row in embedding)
    assert [embedding[j] for j in chart] == [[F(i == j) for j in range(dimension)]
                                                  for i in range(dimension)]
    for vector in difference | set(map(tuple, basis)):
        assert [dot(row, [vector[j] for j in chart]) for row in embedding] == list(vector)
    projected = [[vertex[j] for j in chart] for vertex in vertices]
    directions = [[vector[j] for j in chart] for vector in difference]
    expected_normal = normal_family(directions, dimension)
    support = projection["support"]
    assert set(tuple(row["normal"]) for row in support) == expected_normal
    assert len(support) == len(expected_normal)
    selected_target = [target[j] for j in coordinate]
    columns = [child + [int(a == b) for b in weights] for child, a in zip(deck, label)]
    lifted = {"support_farkas_original_coefficient_and_class_row": [],
              "equality_farkas_original_coefficient_and_class_row": []}
    equality = projection["equality"]
    assert len(rref([row["covector"] for row in equality], len(coordinate))[1]) == len(coordinate) - dimension
    for row in equality:
        covector = row["covector"]
        assert len(covector) == len(coordinate) and any(covector)
        assert all(dot(covector, vector) == 0 for vector in difference)
        maximum = [dot(covector, anchor) for anchor in anchors]
        affine = [-dot(covector, selected_target)] + maximum
        assert affine == row["count_affine"]
        dual = [0] * len(target) + maximum
        for j, value in zip(coordinate, covector):
            dual[j] = -value
        assert all(dot(dual, column) == 0 for column in columns)
        assert dot(dual[:len(target)], target) == affine[0]
        lifted["equality_farkas_original_coefficient_and_class_row"].append(dual)
    for row in support:
        normal = row["normal"]
        maximum = [max(dot(normal, projected[i]) for i in indices) for indices in classes]
        assert maximum == row["class_support"]
        affine = [-dot(normal, [selected_target[j] for j in chart])] + maximum
        assert affine == row["count_affine"]
        dual = [0] * len(target) + maximum
        for j, value in zip(chart, normal):
            dual[coordinate[j]] = -value
        assert all(dot(dual, column) >= 0 for column in columns)
        assert dot(dual[:len(target)], target) == affine[0]
        lifted["support_farkas_original_coefficient_and_class_row"].append(dual)
    lifted["dimension"] = dimension
    lifted["equality_rank"] = len(coordinate) - dimension
    lifted["complete_support_normal_count"] = len(support)
    return lifted


def residual_information_check(group):
    weights, norm, kappa = group["weight"], group["rank_one_norm"], group["eigenvalue"] + 5
    information = group["residual_gram"]
    assert information["weight"] == weights and information["norm"] == norm
    assert information["kappa"] == kappa
    diagonal = [5 - F(kappa * a * a, norm) for a in weights]
    assert [norm * x for x in diagonal] == information["diagonal_times_norm"]
    cap = [59 if kappa * a * a <= norm else min(59, 4 // F(kappa * a * a - norm, norm))
           for a in weights]
    assert cap == information["unconditional_class_cap"]
    pairs = information["pair"]
    assert [(p["first"], p["second"]) for p in pairs] == [
        (i, j) for i in range(len(weights)) for j in range(i, len(weights))]
    edge, nonedge = {}, {}
    for pair in pairs:
        i, j = pair["first"], pair["second"]
        for sign, name, permitted in ((1, "nonedge", nonedge), (-1, "edge", edge)):
            off = sign - F(kappa * weights[i] * weights[j], norm)
            determinant = diagonal[i] * diagonal[j] - off * off
            assert norm * determinant == pair[name + "_determinant_times_norm"]
            allowed = diagonal[i] > 0 and diagonal[j] > 0 and determinant >= 0
            assert allowed == pair[name + "_allowed"]
            permitted[i, j] = permitted[j, i] = allowed
    return diagonal, cap, edge, nonedge


def expanded_weight(group, count):
    return [a for a, n in reversed(list(zip(group["weight"], count))) for _ in range(n)]


def direct_scaled_form(selected, norm, kappa):
    """Q(k+4)^2 times the residual upper quadratic form, evaluated directly."""
    size, total = len(selected), sum(selected)
    u = [(size + 4) * a - total for a in selected]
    assert min(u) >= 0
    return norm * (4 * dot(u, u) + sum(u) ** 2) - kappa * dot(u, selected) ** 2


def obstruction_check(group, count, obstruction, diagonal, cap, edge, nonedge):
    weights, norm, kappa = group["weight"], group["rank_one_norm"], group["eigenvalue"] + 5
    reason = obstruction["reason"]
    if reason == "nonpositive residual diagonal":
        i = obstruction["weight_index"]
        assert count[i] > 0 and diagonal[i] <= 0
        # Equality would force every off-diagonal in that row to vanish.
        # The earlier exact reduction proves this impossible for these roots.
        assert diagonal[i] < 0
    elif reason == "class-sum cap":
        i = obstruction["weight_index"]
        assert count[i] > cap[i]
        assert 4 * norm * count[i] + (norm - kappa * weights[i] ** 2) * count[i] ** 2 < 0
    elif reason in ("top-weight subset residual Gram bound", "optimized nonnegative residual Gram bound"):
        expanded = expanded_weight(group, count)
        k = obstruction["top_count" if reason.startswith("top-weight") else "active_count"]
        assert 1 <= k <= 59
        selected = expanded[:k]
        if reason.startswith("top-weight"):
            assert norm * k * (k + 4) - kappa * sum(selected) ** 2 < 0
        else:
            assert selected[-1] * (k + 4) >= sum(selected)
            assert sum(selected) >= (expanded[k] if k < 59 else 0) * (k + 4)
            assert direct_scaled_form(selected, norm, kappa) < 0
    elif reason == "no admissible pair sign":
        i, j = obstruction["first"], obstruction["second"]
        assert count[i] * (count[j] - (i == j)) > 0
        assert not edge[i, j] and not nonedge[i, j]
    else:
        raise AssertionError(reason)


def positivity_check(group, count, diagonal, cap, edge, nonedge):
    norm, kappa = group["rank_one_norm"], group["eigenvalue"] + 5
    assert all(not n or diagonal[i] > 0 for i, n in enumerate(count))
    assert all(n <= cap[i] for i, n in enumerate(count))
    for i in range(len(count)):
        for j in range(i, len(count)):
            if count[i] * (count[j] - (i == j)) > 0:
                assert edge[i, j] or nonedge[i, j]
    expanded = expanded_weight(group, count)
    total = 0
    for k, a in enumerate(expanded, 1):
        total += a
        assert norm * k * (k + 4) - kappa * total * total >= 0
        if a * (k + 4) >= total >= (expanded[k] if k < 59 else 0) * (k + 4):
            assert direct_scaled_form(expanded[:k], norm, kappa) >= 0


def row_coefficient(group, count, index, edge):
    weights = group["weight"]
    assert count[index] > 0
    twice_target = dot(weights, count) - (group["eigenvalue"] + 1) * weights[index]
    assert twice_target % 2 == 0
    bound = [n - (index == j) if edge[index, j] else 0 for j, n in enumerate(count)]
    assert min(bound) >= 0
    return bounded_coefficient(weights, bound, twice_target // 2)


def primal_check(group, original):
    witness = group["representative_rational_deletion_witness"]
    entry = group["composition"][witness["composition_index"]]
    assert entry[-2:] == [3, 0]
    count = entry[:-2]
    configuration = witness["configuration"]
    assert configuration["status"] == "rationally feasible"
    coefficients = {i: F(value) for i, value in configuration["witness"]}
    assert len(coefficients) == len(configuration["witness"])
    assert set(coefficients) <= set(group["allowed_deletion_index"])
    assert all(value >= 0 for value in coefficients.values())
    target = list(map(F, original["derivative_target"]))
    deck = original["deletion_deck"]
    for j, value in enumerate(target):
        assert sum(q * deck[i][j] for i, q in coefficients.items()) == value
    labels = dict(zip(group["allowed_deletion_index"], group["deletion_weight"]))
    for a, n in zip(group["weight"], count):
        assert sum(q for i, q in coefficients.items() if labels[i] == a) == n
    assert sum(coefficients.values()) == 59
    return any(q.denominator != 1 for q in coefficients.values())


def audit_group(group, candidate, original):
    assert group["general_source_id"] == candidate["general_source_id"]
    assert group["complete"] is True and group["excluded"] is False
    joint = candidate["joint_class"][group["joint_class_index"]]
    assert joint["allowed_deletion_index"] == group["allowed_deletion_index"]
    assert joint["squarefree_class_by_simple_eigenvalue"] == group["joint_squarefree_class"]
    root = candidate["root"][0]
    assert root["eigenvalue"] == group["eigenvalue"] and group["eigenvalue"] % 4 == 2
    square_class = group["joint_squarefree_class"][0]
    assert root["positive_rank_one_trace"] == square_class * group["rank_one_norm"]
    indices = group["allowed_deletion_index"]
    labels = [isqrt(root["diagonal"][i] // square_class) for i in indices]
    assert labels == group["deletion_weight"]
    assert all(a > 0 and a % 2 and square_class * a * a == root["diagonal"][i]
               for i, a in zip(indices, labels))
    weights = group["weight"]
    assert weights == sorted(set(labels))
    target = list(map(F, original["derivative_target"]))
    assert all(x.denominator == 1 for x in target)
    target = list(map(int, target))
    deck = [original["deletion_deck"][i] for i in indices]
    projection_audit = projection_check(group, deck, target)
    diagonal, cap, edge, nonedge = residual_information_check(group)
    records = group["composition"]
    assert len(records) == len({tuple(row[:-2]) for row in records}) == composition_count(weights, group["rank_one_norm"])
    statuses, reasons = Counter(), Counter()
    equality = group["projection"]["equality"]
    support = group["projection"]["support"]
    norm, square = group["rank_one_norm"], [a * a for a in weights]
    row_checks = row_pattern_total = zero_boundary_retained = 0
    projection_feasible_psd_obstruction = 0
    for entry in records:
        assert len(entry) == len(weights) + 2
        assert all(type(n) is int and n >= 0 for n in entry)
        count, status, detail = entry[:-2], entry[-2], entry[-1]
        assert sum(count) == 59 and dot(square, count) == norm
        statuses[status] += 1
        if status == 0:
            obstruction = group["residual_gram_obstruction"][detail]
            obstruction_check(group, count, obstruction, diagonal, cap, edge, nonedge)
            reasons[obstruction["reason"]] += 1
            if (all(row["count_affine"][0] + dot(row["count_affine"][1:], count) == 0 for row in equality)
                    and all(row["count_affine"][0] + dot(row["count_affine"][1:], count) >= 0 for row in support)):
                projection_feasible_psd_obstruction += 1
        elif status == 1:
            affine = equality[detail]["count_affine"]
            assert affine[0] + dot(affine[1:], count) != 0
        elif status == 2:
            affine = support[detail]["count_affine"]
            assert affine[0] + dot(affine[1:], count) < 0
        elif status in (3, 4):
            positivity_check(group, count, diagonal, cap, edge, nonedge)
            assert all(row["count_affine"][0] + dot(row["count_affine"][1:], count) == 0 for row in equality)
            assert all(row["count_affine"][0] + dot(row["count_affine"][1:], count) >= 0 for row in support)
            if status == 4:
                assert row_coefficient(group, count, detail, edge) == 0
                row_checks += 1
            else:
                assert detail == 0
                zero_boundary_retained += any(n == 0 for n in count)
                for i, n in enumerate(count):
                    if n:
                        coefficient = row_coefficient(group, count, i, edge)
                        assert coefficient > 0
                        row_checks += 1
                        row_pattern_total += coefficient
        else:
            raise AssertionError(status)
    assert dict(sorted((str(k), v) for k, v in statuses.items())) == group["status_count"]
    assert statuses[3] > 0 and not statuses[4]
    fractional = primal_check(group, original)
    return {
        "integer_spectrum_id": group["integer_spectrum_id"],
        "joint_class_index": group["joint_class_index"],
        "raw_composition_count": len(records), "status_count": dict(statuses),
        "psd_obstruction_reason_count": dict(reasons), "projection": projection_audit,
        "projection_feasible_count_ignoring_psd": statuses[3] + statuses[4] + projection_feasible_psd_obstruction,
        "projection_feasible_psd_obstruction_count": projection_feasible_psd_obstruction,
        "retained_zero_count_boundary_count": zero_boundary_retained,
        "checked_row_class_count": row_checks, "row_pattern_coefficient_sum": row_pattern_total,
        "original_coordinate_primal_checked": True, "primal_has_fraction": fractional,
        "audit": "pass",
    }


def timeout(signum, frame):
    raise TimeoutError("Audit CPU budget exceeded; no passing output written")


def main():
    started = time.process_time()
    signal.signal(signal.SIGPROF, timeout)
    signal.setitimer(signal.ITIMER_PROF, 35)
    result = load("spectral_rank_one_graph_general.json", RESULT_SHA)
    rank = load("spectral_rank_one.json", RANK_SHA)
    original = load("upper_integer_spectrum.json", DECK_SHA)
    assert result["complete"] is True and result["selected_integer_spectrum_id"] == SELECTED
    for name, expected in result["input_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
    rank_by_id = {row["integer_spectrum_id"]: row for row in rank["candidate"]}
    deck_by_id = {row["id"]: row for row in original["candidate"]}
    expected = {(i, j) for i in SELECTED for j in rank_by_id[i]["rationally_feasible_joint_class_index"]}
    assert len(result["group"]) == len(expected) == 13
    assert {(g["integer_spectrum_id"], g["joint_class_index"]) for g in result["group"]} == expected
    audited = []
    for group in result["group"]:
        identifier = group["integer_spectrum_id"]
        audited.append(audit_group(group, rank_by_id[identifier], deck_by_id[identifier]))
        print("audited", identifier, group["joint_class_index"], len(group["composition"]),
              round(time.process_time() - started, 4), flush=True)
    assert result["completed_group_count"] == 13
    assert result["stored_composition_count"] == sum(g["raw_composition_count"] for g in audited) == 290245
    assert result["excluded_integer_spectrum_id"] == []
    total_status = Counter()
    for group in audited:
        total_status.update(group["status_count"])
    assert total_status[3] == 2013
    output = {
        "audit": "pass", "input_sha256": {
            "spectral_rank_one_graph_general.json": RESULT_SHA,
            "spectral_rank_one.json": RANK_SHA, "upper_integer_spectrum.json": DECK_SHA,
            "spectral_rank_one_graph_general_audit.py": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        },
        "method": "Independent exact Fraction/integer audit; no producer or solver imports and no LP rerun",
        "composition_coverage": "Independent bivariate generating-function coefficient equals the number of distinct valid saved counts",
        "projection_coverage": "Exact full difference span and annihilator; every independent r-1 difference subset contributes both kernel normals; original-coordinate Farkas lifts checked",
        "status_coverage": "Each discarded count has a valid stored obstruction; all retained counts pass every stated PSD, projection, and row test; discard priority is immaterial and is not rerun",
        "row_coverage": "Independent complete bounded generating-function coefficient for every occupied class of each retained count",
        "group_count": 13, "raw_composition_count": 290245, "status_count": dict(total_status),
        "retained_composition_count": total_status[3],
        "projection_feasible_count_ignoring_psd": sum(g["projection_feasible_count_ignoring_psd"] for g in audited),
        "projection_feasible_psd_obstruction_count": sum(g["projection_feasible_psd_obstruction_count"] for g in audited),
        "checked_row_class_count": sum(g["checked_row_class_count"] for g in audited),
        "row_pattern_coefficient_sum": sum(g["row_pattern_coefficient_sum"] for g in audited),
        "original_coordinate_primal_count": 13,
        "fractional_primal_count": sum(g["primal_has_fraction"] for g in audited),
        "excluded_integer_spectrum_id": [], "group": audited,
        "limitation": "Projection certifies rational deletion feasibility, not integer feasibility for every retained count; independent single-row patterns do not certify a symmetric graph or Seidel matrix",
        "elapsed_cpu_seconds": time.process_time() - started,
    }
    signal.setitimer(signal.ITIMER_PROF, 0)
    path = ROOT / "spectral_rank_one_graph_general_audit.json"
    path.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({k: v for k, v in output.items() if k != "group"}), flush=True)


if __name__ == "__main__":
    main()
