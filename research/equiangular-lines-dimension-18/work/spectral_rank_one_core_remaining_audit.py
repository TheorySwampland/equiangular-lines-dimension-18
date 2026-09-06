"""Independent complete integer-configuration, sign-filter, and witness audit."""

from collections import Counter
from fractions import Fraction as F
import hashlib
from itertools import product
import json
from math import gcd, isqrt, prod
from pathlib import Path
import signal
import time


ROOT = Path(__file__).resolve().parent
RESULT_SHA = "7acc6544af32e2a43e254e68158b80d58053e80d496c7e5e461b6c19b998069e"
WITNESS_SHA = "84c4a12d1f822e9f9ebb89a2f54479de531545bd53ec2102c4b33455ae2071e9"
INPUT = {
    "upper_integer_spectrum.json": "7f8998917fdaa755c7c401e60ac80e87b5b640609b7fcf7cd0313027746404d5",
    "spectral_rank_one.json": "52fd633d224993a05f651bb711cf25483e8abbcbc9564b9d8cb354ad6376e53a",
    "spectral_rank_one_graph_general.json": "8bc3be3d69171874b4ce4bef81ce604a50b4357d22544c0e8c7c704b1049dfc3",
    "spectral_rank_one_core_bound.json": "d2f036b320f6824ca2c46d48270ed1ed720e71162509f1aa0880e453590725d0",
}


def dot(a, b):
    assert len(a) == len(b)
    return sum(x * y for x, y in zip(a, b))


def load(name, expected):
    raw = (ROOT / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected, name
    return json.loads(raw)


def difference(a, b):
    return [x - y for x, y in zip(a, b)]


def difference_transform(basis):
    """Exact left inverse plus consistency rows for independent class directions."""
    height, width = len(basis[0]), len(basis)
    rows = [[F(basis[j][i]) for j in range(width)] +
            [F(i == j) for j in range(height)] for i in range(height)]
    for j in range(width):
        pivot = next(i for i in range(j, height) if rows[i][j])
        rows[j], rows[pivot] = rows[pivot], rows[j]
        scale = rows[j][j]
        rows[j] = [x / scale for x in rows[j]]
        for i in range(height):
            if i != j:
                scale = rows[i][j]
                rows[i] = [x - scale * y for x, y in zip(rows[i], rows[j])]
    assert [row[:width] for row in rows] == [
        [F(i == j) for j in range(width)] for i in range(height)]
    return [row[width:] for row in rows]


def class_geometry(group, original):
    index = group["joint_class_index"]
    deck = original["deletion_deck"]
    if index == 0:
        anchor = {1: 102, 3: 25, 5: 0, 7: 6, 9: 7, 11: 34, 13: 216, 15: 97}
        basis = [difference(deck[59], deck[25]), difference(deck[68], deck[0]),
                 difference(deck[263], deck[97])]
        label = {q: (0, 0, 0) for q in group["ordered_deletion_index"]}
        label.update({59: (1, 0, 0), 22: (1, 0, 0), 68: (0, 1, 0),
                      148: (0, 1, 0), 294: (0, 1, 0), 263: (0, 0, 1)})
    else:
        assert index == 2
        anchor = {1: 17, 3: 25, 5: 0, 7: 6, 9: 7, 11: 34, 15: 97}
        basis = [difference(deck[53], deck[25]), difference(deck[42], deck[0])]
        label = {q: (0, 0) for q in group["ordered_deletion_index"]}
        label.update({322: (1, 2), 53: (1, 0), 69: (1, 0), 42: (0, 1),
                      113: (0, 1), 263: (-1, 1)})
    for q, a in zip(group["ordered_deletion_index"], group["ordered_deletion_weight"]):
        assert deck[q] == [deck[anchor[a]][j] + sum(c * row[j] for c, row in zip(label[q], basis))
                           for j in range(len(deck[q]))]
    return anchor, basis, difference_transform(basis)


def independent_configurations(index, weight_count, coefficient, order):
    """Solve class splits in a different basis; enumerate only feasible intervals."""
    if any(x.denominator != 1 for x in coefficient):
        return set()
    n = weight_count
    result = set()
    if index == 0:
        x, y, z = map(int, coefficient)
        if not 0 <= z <= n[15]:
            return result
        for q22 in range(max(0, x - n[3]), min(n[7], x) + 1):
            for q294 in range(max(0, y - n[5] - n[9]), min(n[15] - z, y) + 1):
                for q148 in range(max(0, y - q294 - n[5]), min(n[9], y - q294) + 1):
                    q59, q68 = x - q22, y - q294 - q148
                    q = {102: n[1], 25: n[3] - q59, 59: q59,
                         0: n[5] - q68, 68: q68, 6: n[7] - q22, 22: q22,
                         7: n[9] - q148, 148: q148, 34: n[11], 216: n[13],
                         97: n[15] - z - q294, 263: z, 294: q294}
                    vector = tuple(q[i] for i in order)
                    assert vector not in result and min(vector) >= 0
                    result.add(vector)
    else:
        v, w = map(int, coefficient)
        for q322 in range(min(n[1], 10) + 1):
            for q263 in range(n[15] + 1):
                sum_53_69 = v - q322 + q263
                sum_42_113 = w - 2 * q322 - q263
                for q69 in range(max(0, sum_53_69 - n[3]), min(n[11], sum_53_69) + 1):
                    for q42 in range(max(0, sum_42_113 - n[9]), min(n[5], sum_42_113) + 1):
                        q53, q113 = sum_53_69 - q69, sum_42_113 - q42
                        q = {17: n[1] - q322, 322: q322, 25: n[3] - q53,
                             53: q53, 0: n[5] - q42, 42: q42, 6: n[7],
                             7: n[9] - q113, 113: q113,
                             34: n[11] - q69, 69: q69,
                             97: n[15] - q263, 263: q263}
                        vector = tuple(q[i] for i in order)
                        assert vector not in result and min(vector) >= 0
                        result.add(vector)
    return result


def signed_partition(magnitudes, count):
    """Independent individual-copy bounded subset sum; no binary block splitting."""
    total = dot(magnitudes, count)
    if total % 2:
        return False
    target = total // 2
    reachable, mask = 1, (1 << (target + 1)) - 1
    for value, n in zip(magnitudes, count):
        for _ in range(n if value else 0):
            reachable = (reachable | (reachable << value)) & mask
    return bool((reachable >> target) & 1)


def common_mod_four(pair, count, cache):
    """Exhaust the eight dual functionals, independently of primal span building."""
    total = [dot(column, count) for column in zip(*pair)]
    if any(value % 2 for value in total):
        return False
    support = sum((1 << i) for i, n in enumerate(count) if n)
    if support not in cache:
        active = [row for row, n in zip(pair, count) if n]
        cache[support] = [
            dual for dual in product((0, 1), repeat=3)
            if all((dual[0] * ab + dual[2] * bc) % 2 == 0 and
                   (dual[1] * ac + dual[2] * bc) % 2 == 0
                   for ab, ac, bc in active)
        ]
    return all(dot(dual, total) % 4 == 0 for dual in cache[support])


def classification(magnitude, pair, count, cache):
    for coordinate, eigenvalue in ((1, 7), (2, 15)):
        expanded = [row[coordinate] for row, n in zip(magnitude, count) for _ in range(n)]
        total = sum(expanded)
        if any(eigenvalue * value > total - value for value in expanded):
            return 0
    for i, values in enumerate(zip(*pair), 1):
        if not signed_partition(values, count):
            return i
    return 5 if common_mod_four(pair, count, cache) else 4


def audit_group(group, original, rank, source):
    index = group["joint_class_index"]
    assert index in (0, 2) and group["complete"] and not group["joint_branch_excluded"]
    joint = rank["joint_class"][index]
    assert group["joint_squarefree_class"] == joint["squarefree_class_by_simple_eigenvalue"]
    order = group["ordered_deletion_index"]
    assert set(order) == set(joint["allowed_deletion_index"]) and len(order) == len(set(order))
    assert source["allowed_deletion_index"] == joint["allowed_deletion_index"]
    expected_magnitude, expected_norm, expected_scale = [], [], []
    for root, delta in zip(rank["root"], group["joint_squarefree_class"]):
        values = []
        for q in order:
            diagonal = root["diagonal"][q]
            value = isqrt(diagonal // delta)
            assert delta * value * value == diagonal
            values.append(value)
        scale = gcd(*values)
        expected_scale.append(scale)
        expected_magnitude.append([value // scale for value in values])
        numerator = root["positive_rank_one_trace"]
        assert numerator % (delta * scale * scale) == 0
        expected_norm.append(numerator // (delta * scale * scale))
    assert group["eigenvalue"] == [root["eigenvalue"] for root in rank["root"]] == [14, 7, 15]
    assert expected_scale == group["integer_vector_common_divisor"]
    assert expected_norm == group["integer_vector_norm"] == ([1995, 126, 30] if index == 0 else [1995, 504, 40])
    magnitude = list(map(list, zip(*expected_magnitude)))
    assert magnitude == group["unsigned_coordinate"]
    assert [a for a, b, c in magnitude] == group["ordered_deletion_weight"]
    assert all(a > 0 and a % 2 for a, b, c in magnitude)
    weights = group["weight"]
    assert weights == source["weight"] == sorted(set(row[0] for row in magnitude))
    deck = original["deletion_deck"]
    target = list(map(F, original["derivative_target"]))
    assert all(x.denominator == 1 for x in target)
    target = list(map(int, target))
    assert all(deck[q][:3] == [1, 1, -8] for q in order)
    assert target[:3] == [59, 59, -472]
    assert group["equation_coordinate"] == [0, 3, 4, 5, 6]
    rows = [[deck[q][j] for q in order] for j in group["equation_coordinate"]]
    rows += [[int(row[0] == a) for row in magnitude] for a in weights]
    assert rows == group["coefficient_matrix"]
    reduction = [list(map(F, row)) for row in group["row_reduction"]]
    width = len(order)
    assert all(len(row) == width + len(rows) for row in reduction)
    for saved in reduction:
        assert [dot(saved[width:], column) for column in zip(*rows)] == saved[:width]
    pivot, free = group["pivot_position"], group["free_position"]
    assert len(pivot) == len(set(pivot)) and set(pivot) | set(free) == set(range(width))
    assert set(pivot).isdisjoint(free)
    assert [[row[j] for j in pivot] for row in reduction] == [
        [F(i == j) for j in range(len(pivot))] for i in range(len(rows))]
    assert all(not any(row[:width]) for row in reduction[len(pivot):])
    assert group["free_deletion_index"] == [order[j] for j in free]
    for equation, reduced in zip(group["integer_affine_equation"], reduction):
        scale = equation["denominator"]
        assert type(scale) is int and scale > 0
        assert equation["dependent_position"] == pivot[group["integer_affine_equation"].index(equation)]
        assert [scale * value for value in reduced[width:]] == equation["rhs_coefficient"]
        assert [scale * reduced[j] for j in free] == equation["free_coefficient"]

    anchor, basis, transform = class_geometry(group, original)
    source_weight = [(i, row[:-2]) for i, row in enumerate(source["composition"]) if row[-2] == 3]
    assert len(source_weight) == group["source_retained_weight_count"] == len(group["weight_count"])
    assert len(source_weight) == (1334 if index == 0 else 524)
    pair = [(a * b, a * c, b * c) for a, b, c in magnitude]
    polynomial_rows = [[deck[q][j] for q in order] for j in range(len(target))]
    square_rows = [[row[j] ** 2 for row in magnitude] for j in range(3)]
    classes = [[int(row[0] == a) for row in magnitude] for a in weights]
    cache, status_total, necessary = {}, Counter(), Counter()
    all_configurations, retained, empty, cursor, box_total = set(), 0, 0, 0, 0
    for (source_index, numbers), record in zip(source_weight, group["weight_count"]):
        assert record["source_composition_index"] == source_index and record["count"] == numbers
        n = dict(zip(weights, numbers))
        residual = [target[j] - sum(n[a] * deck[q][j] for a, q in anchor.items()) for j in range(len(target))]
        changed = [dot(row, residual) for row in transform]
        assert not any(changed[len(basis):])
        expected = independent_configurations(index, n, changed[:len(basis)], order)
        assert record["record_start"] == cursor
        stop = record["record_stop"]
        assert cursor <= stop <= len(group["integer_configuration"])
        saved = group["integer_configuration"][cursor:stop]
        actual = {tuple(row[:-1]) for row in saved}
        assert len(actual) == len(saved) and actual == expected
        assert all_configurations.isdisjoint(actual)
        all_configurations.update(actual)
        box = prod(n[magnitude[j][0]] + 1 for j in free)
        assert box == record["free_parameter_box_count"]
        box_total += box
        status = Counter()
        for entry in saved:
            q, state = entry[:-1], entry[-1]
            assert all(type(value) is int and value >= 0 for value in q)
            assert [dot(row, q) for row in polynomial_rows] == target
            assert [dot(row, q) for row in square_rows] == expected_norm
            assert [dot(row, q) for row in classes] == numbers
            assert classification(magnitude, pair, q, cache) == state
            status[state] += 1
            by_q = dict(zip(order, q))
            if index == 0:
                x = by_q[22] + by_q[59]
                d = sum(by_q[j] for j in (0, 7, 97, 22, 59))
                assert sum(b * c * number for (a, b, c), number in zip(magnitude, q)) % 2 == x % 2
                necessary["q22_plus_q59_odd"] += x % 2
                necessary["different_parity_support_zero"] += d == 0
                necessary["different_parity_support_not_divisible_by_4"] += d % 4 != 0
                if state == 5:
                    assert x % 2 == 0 and d >= 4 and d % 4 == 0
            else:
                necessary["q322_greater_than_4"] += by_q[322] > 4
                assert (state == 0) == (by_q[322] > 4)
        assert {str(k): v for k, v in status.items()} == record["integer_status_count"]
        retained += status[5] > 0
        empty += not saved
        status_total.update(status)
        cursor = stop
    assert cursor == len(group["integer_configuration"]) == len(all_configurations)
    assert {str(k): v for k, v in status_total.items()} == group["integer_configuration_status_count"]
    assert dict(necessary) == group["necessary_condition_failure_count"]
    assert retained == group["weight_count_retained"] and empty == group["weight_count_without_integer_configuration"]
    return {
        "joint_class_index": index, "weight_count": len(source_weight),
        "independent_integer_configuration_count": cursor,
        "checked_free_box_cardinality": box_total, "status_count": dict(status_total),
        "retained_weight_count": retained, "weight_count_without_integer_configuration": empty,
        "necessary_condition_failure_count": dict(necessary),
        "class_difference_rank": len(basis), "audit": "pass",
    }


def audit_witness(witness, group):
    order = group["ordered_deletion_index"]
    magnitude = group["unsigned_coordinate"]
    assert witness["ordered_deletion_index"] == order
    assert witness["unsigned_coordinate"] == magnitude
    q = witness["integer_configuration"]
    assert q + [5] in group["integer_configuration"]
    assert witness["status"] == "exact simultaneous orthogonality witness"
    labels = witness["sign_count_q_epsilon7_epsilon15_count"]
    assert len(labels) == len({tuple(row[:3]) for row in labels})
    by_q = dict(zip(order, magnitude))
    mass, columns = Counter(), []
    core_balance = [0, 0]
    for index, first, second, count in labels:
        assert index in by_q and first in (-1, 1) and second in (-1, 1)
        assert type(count) is int and count > 0
        a, b, c = by_q[index]
        mass[index] += count
        columns.extend([(a, first * b, second * c)] * count)
        if index == 322:
            core_balance[0] += count * a * second
            core_balance[1] += count * b * first * second
    assert [mass[index] for index in order] == q
    vector = list(map(list, zip(*columns)))
    assert len(columns) == 59 and vector == witness["integer_vector"]
    assert all(type(value) is int for row in vector for value in row)
    gram = [[dot(a, b) for b in vector] for a in vector]
    assert gram == witness["gram"] == [
        [group["integer_vector_norm"][i] if i == j else 0 for j in range(3)] for i in range(3)]
    if group["joint_class_index"] == 2 and mass[322] == 4:
        assert witness["q322_equals_4_additional_core_balance"] and core_balance == [0, 0]
    else:
        assert not witness["q322_equals_4_additional_core_balance"]
    return {"joint_class_index": group["joint_class_index"], "gram": gram,
            "q322_four_point_core_balance_checked": witness["q322_equals_4_additional_core_balance"],
            "audit": "pass"}


def timeout(signum, frame):
    raise TimeoutError("Independent audit exceeded its ten-second CPU budget")


def main():
    started = time.process_time()
    signal.signal(signal.SIGPROF, timeout)
    signal.setitimer(signal.ITIMER_PROF, 10)
    result = load("spectral_rank_one_core_remaining.json", RESULT_SHA)
    witness = load("spectral_rank_one_core_remaining_witness.json", WITNESS_SHA)
    source = {name: load(name, expected) for name, expected in INPUT.items()}
    assert result["input_sha256"] == INPUT and result["complete"] and not result["parent_spectrum_excluded"]
    assert witness["source_sha256"] == RESULT_SHA
    assert [group["joint_class_index"] for group in result["group"]] == [0, 2]
    original, = [row for row in source["upper_integer_spectrum.json"]["candidate"] if row["id"] == 24]
    rank, = [row for row in source["spectral_rank_one.json"]["candidate"] if row["integer_spectrum_id"] == 24]
    assert rank["rationally_feasible_joint_class_index"] == [0, 1, 2]
    bound = source["spectral_rank_one_core_bound.json"]
    assert bound["joint_branch_excluded"] and (bound["integer_spectrum_id"], bound["joint_class_index"]) == (24, 1)
    audited = []
    for group in result["group"]:
        baseline, = [row for row in source["spectral_rank_one_graph_general.json"]["group"]
                     if (row["integer_spectrum_id"], row["joint_class_index"]) == (24, group["joint_class_index"])]
        assert baseline["complete"]
        audited.append(audit_group(group, original, rank, baseline))
        print("audited", group["joint_class_index"], audited[-1]["independent_integer_configuration_count"],
              round(time.process_time() - started, 6), flush=True)
    assert [group["joint_class_index"] for group in witness["group"]] == [0, 2]
    signed = [audit_witness(item, group) for item, group in zip(witness["group"], result["group"])]
    for name, expected in INPUT.items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
    assert sum(group["independent_integer_configuration_count"] for group in audited) == 33972
    assert sum(group["checked_free_box_cardinality"] for group in audited) == 636052
    output = {
        "audit": "pass", "source_sha256": RESULT_SHA, "witness_sha256": WITNESS_SHA,
        "audit_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "protected_input_sha256": INPUT, "protected_input_unchanged": True,
        "method": "Independent class-difference coordinates and feasible interval enumeration; no producer imports or solver",
        "coverage": "All 1858 source weight counts; independent complete sets equal all 33972 saved integer configurations, with every original polynomial coordinate checked",
        "pair_method": "Individual-copy complete bounded subset sums, independently of producer binary blocks",
        "common_mod4_method": "Exhaustive dual annihilator test over the eight binary functionals",
        "weight_count": 1858, "integer_configuration_count": 33972,
        "checked_free_box_cardinality": 636052, "group": audited, "signed_witness": signed,
        "parent_spectrum_excluded": False,
        "limitation": "The two witnesses certify simultaneous integer orthogonality only, not a Seidel matrix; other retained configurations have only the stated necessary sign tests",
        "elapsed_cpu_seconds": time.process_time() - started,
    }
    signal.setitimer(signal.ITIMER_PROF, 0)
    (ROOT / "spectral_rank_one_core_remaining_audit.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output), flush=True)


if __name__ == "__main__":
    main()
