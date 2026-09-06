"""Bounded complete integer configuration and orthogonality tests for ID 24.

The two remaining joint classes are restricted to every weight count retained
by the frozen complete general computation.  All integral deletion counts for
each of these weight counts are enumerated, never replaced by a representative.
"""

from collections import Counter
from fractions import Fraction as F
import hashlib
from itertools import product
import json
from math import gcd, isqrt, lcm
from pathlib import Path
import signal
import time


ROOT = Path(__file__).resolve().parent
INPUT = {
    "upper_integer_spectrum.json": "7f8998917fdaa755c7c401e60ac80e87b5b640609b7fcf7cd0313027746404d5",
    "spectral_rank_one.json": "52fd633d224993a05f651bb711cf25483e8abbcbc9564b9d8cb354ad6376e53a",
    "spectral_rank_one_graph_general.json": "8bc3be3d69171874b4ce4bef81ce604a50b4357d22544c0e8c7c704b1049dfc3",
    "spectral_rank_one_core_bound.json": "d2f036b320f6824ca2c46d48270ed1ed720e71162509f1aa0880e453590725d0",
}
STATUS = {
    0: "simple-eigenvector absolute row-sum obstruction",
    1: "no signed zero sum for the eigenvalue 14/7 products",
    2: "no signed zero sum for the eigenvalue 14/15 products",
    3: "no signed zero sum for the eigenvalue 7/15 products",
    4: "no simultaneous orthogonality modulo 4",
    5: "retained by these necessary conditions",
}


def scalar(value):
    value = F(value)
    return int(value) if value.denominator == 1 else str(value)


def reduce_with_transform(rows):
    """Exact full row reduction, retaining a left transformation."""
    m, n = len(rows), len(rows[0])
    data = [list(map(F, row)) + [F(i == j) for j in range(m)]
            for i, row in enumerate(rows)]
    pivot = []
    for j in range(n):
        k = len(pivot)
        found = next((i for i in range(k, m) if data[i][j]), None)
        if found is None:
            continue
        data[k], data[found] = data[found], data[k]
        scale = data[k][j]
        data[k] = [a / scale for a in data[k]]
        for i in range(m):
            if i != k:
                scale = data[i][j]
                data[i] = [a - scale * b for a, b in zip(data[i], data[k])]
        pivot.append(j)
    return data, pivot


def signed_zero(magnitude, count):
    total = sum(a * n for a, n in zip(magnitude, count))
    if total % 2:
        return False
    target = total // 2
    reachable = 1
    mask = (1 << (target + 1)) - 1
    for a, n in zip(magnitude, count):
        if not a:
            continue
        block = 1
        while n:
            use = min(block, n)
            reachable = (reachable | (reachable << (a * use))) & mask
            n -= use
            block *= 2
    return bool((reachable >> target) & 1)


def common_mod4(triple, count):
    """Exact common sign feasibility modulo 4, by a three-row binary system."""
    total = [sum(row[j] * n for row, n in zip(triple, count)) for j in range(3)]
    if any(value % 2 for value in total):
        return False
    target = sum(((value // 2) % 2) << j for j, value in enumerate(total))
    span = {0}
    for (ab, ac, bc), n in zip(triple, count):
        if not n:
            continue
        # Flipping both signs adds these two columns modulo 4.
        for column in ((ab % 2) | ((bc % 2) << 2),
                       ((ac % 2) << 1) | ((bc % 2) << 2)):
            span |= {value ^ column for value in tuple(span)}
    return target in span


def assess(magnitudes, count):
    for j, eigenvalue in ((1, 7), (2, 15)):
        total = sum(row[j] * n for row, n in zip(magnitudes, count))
        if any(n and (eigenvalue + 1) * row[j] > total
               for row, n in zip(magnitudes, count)):
            return 0
    pair = [(a * b, a * c, b * c) for a, b, c in magnitudes]
    for j in range(3):
        if not signed_zero([row[j] for row in pair], count):
            return j + 1
    if not common_mod4(pair, count):
        return 4
    return 5


def prepare(original, rank, group):
    allowed, weight = group["allowed_deletion_index"], group["weight"]
    order = sorted(range(len(allowed)), key=lambda j: (group["deletion_weight"][j], allowed[j]))
    ordered_q = [allowed[j] for j in order]
    ordered_weight = [group["deletion_weight"][j] for j in order]
    coordinate = [0, 3, 4, 5, 6]
    rows = [[original["deletion_deck"][q][j] for q in ordered_q] for j in coordinate]
    rows += [[int(a == b) for a in ordered_weight] for b in weight]
    reduction, pivot = reduce_with_transform(rows)
    n, m = len(ordered_q), len(rows)
    free = [j for j in range(n) if j not in pivot]
    equation = []
    for i, j in enumerate(pivot):
        scale = lcm(*(value.denominator for value in reduction[i]))
        equation.append({
            "dependent_position": j, "denominator": scale,
            "rhs_coefficient": [int(scale * value) for value in reduction[i][n:]],
            "free_coefficient": [int(scale * reduction[i][k]) for k in free],
        })
    magnitude_by_root, divisor, norm = [], [], []
    for root, delta in zip(rank["root"], group["joint_squarefree_class"]):
        raw = []
        for q in ordered_q:
            value = root["diagonal"][q]
            assert value % delta == 0
            value //= delta
            a = isqrt(value)
            assert a * a == value
            raw.append(a)
        scale = gcd(*raw)
        assert scale
        magnitude_by_root.append([a // scale for a in raw])
        divisor.append(scale)
        numerator = root["positive_rank_one_trace"]
        assert numerator % (delta * scale * scale) == 0
        norm.append(numerator // (delta * scale * scale))
    magnitudes = list(map(tuple, zip(*magnitude_by_root)))
    assert [root["eigenvalue"] for root in rank["root"]] == [14, 7, 15]
    retained_weight = [(i, row[:-2]) for i, row in enumerate(group["composition"]) if row[-2] == 3]
    return {
        "joint_class_index": group["joint_class_index"],
        "joint_squarefree_class": group["joint_squarefree_class"],
        "eigenvalue": [14, 7, 15], "weight": weight,
        "ordered_deletion_index": ordered_q, "ordered_deletion_weight": ordered_weight,
        "integer_vector_common_divisor": divisor, "integer_vector_norm": norm,
        "unsigned_coordinate": [list(row) for row in magnitudes],
        "equation_coordinate": coordinate, "coefficient_matrix": rows,
        "row_reduction": [[scalar(value) for value in row] for row in reduction],
        "pivot_position": pivot, "free_position": free,
        "free_deletion_index": [ordered_q[j] for j in free],
        "integer_affine_equation": equation,
        "source_retained_weight_count": len(retained_weight),
        "weight_count": [], "integer_configuration": [],
        "integer_configuration_status_count": {},
        "complete": False,
    }, retained_weight


def run_group(job, retained_weight, original):
    n = len(job["ordered_deletion_index"])
    weights, free = job["weight"], job["free_position"]
    equation = job["integer_affine_equation"]
    qindex = {q: j for j, q in enumerate(job["ordered_deletion_index"])}
    rank = len(job["pivot_position"])
    common = Counter()
    for source_index, count in retained_weight:
        rhs = [original["derivative_target"][j] for j in job["equation_coordinate"]] + count
        for row in job["row_reduction"][rank:]:
            assert not any(F(value) for value in row[:n])
            assert not sum(F(a) * b for a, b in zip(row[n:], rhs))
        bound = [count[weights.index(a)] for a in job["ordered_deletion_weight"]]
        constants = [sum(a * b for a, b in zip(row["rhs_coefficient"], rhs)) for row in equation]
        checker = sorted(zip(equation, constants), key=lambda item: (
            bound[item[0]["dependent_position"]], -item[0]["denominator"]
        ))
        start = len(job["integer_configuration"])
        status = Counter()
        box = 0
        for values in product(*(range(bound[j] + 1) for j in free)):
            box += 1
            candidate = [0] * n
            for j, value in zip(free, values):
                candidate[j] = value
            valid = True
            for row, constant in checker:
                numerator = constant - sum(a * b for a, b in zip(row["free_coefficient"], values))
                d, j = row["denominator"], row["dependent_position"]
                if numerator < 0 or numerator > d * bound[j] or numerator % d:
                    valid = False
                    break
                candidate[j] = numerator // d
            if not valid:
                continue
            assert sum(candidate) == 59
            assert all(sum(a[j] ** 2 * q for a, q in zip(job["unsigned_coordinate"], candidate)) == expected
                       for j, expected in enumerate(job["integer_vector_norm"]))
            result = assess(job["unsigned_coordinate"], candidate)
            status[result] += 1
            if job["joint_class_index"] == 0:
                x = candidate[qindex[22]] + candidate[qindex[59]]
                d = sum(candidate[qindex[q]] for q in (0, 7, 97, 22, 59))
                common["q22_plus_q59_odd"] += x % 2
                common["different_parity_support_zero"] += int(d == 0)
                common["different_parity_support_not_divisible_by_4"] += int(d % 4 != 0)
            else:
                common["q322_greater_than_4"] += int(candidate[qindex[322]] > 4)
            job["integer_configuration"].append(candidate + [result])
        job["weight_count"].append({
            "source_composition_index": source_index, "count": count,
            "free_parameter_box_count": box, "record_start": start,
            "record_stop": len(job["integer_configuration"]),
            "integer_status_count": dict(status),
        })
    job["integer_configuration_status_count"] = dict(Counter(row[-1] for row in job["integer_configuration"]))
    job["necessary_condition_failure_count"] = dict(common)
    job["weight_count_without_integer_configuration"] = sum(
        row["record_start"] == row["record_stop"] for row in job["weight_count"]
    )
    job["weight_count_retained"] = sum(row["integer_status_count"].get(5, 0) > 0 for row in job["weight_count"])
    job["complete"] = True
    job["joint_branch_excluded"] = not job["integer_configuration_status_count"].get(5, 0)


def timeout(signum, frame):
    raise TimeoutError("Authorized bounded run interrupted")


def main():
    started = time.process_time()
    signal.signal(signal.SIGPROF, timeout)
    signal.setitimer(signal.ITIMER_PROF, 20)
    result = {
        "scope": "Integer spectrum 24 / general source 55, remaining joint classes 0 and 2",
        "input_sha256": INPUT, "status_code": STATUS,
        "configuration_scope": "All integer deletion configurations within every weight count retained by the frozen complete general test",
        "orthogonality_scope": "Exact separate signed zero sums for three pairs and simultaneous sign feasibility modulo 4; not full simultaneous integral sign feasibility",
        "group": [], "complete": False, "parent_spectrum_excluded": False,
        "budget_cpu_seconds": 20,
    }
    try:
        source = {}
        for name, expected in INPUT.items():
            raw = (ROOT / name).read_bytes()
            assert hashlib.sha256(raw).hexdigest() == expected, name
            source[name] = json.loads(raw)
        original = next(row for row in source["upper_integer_spectrum.json"]["candidate"] if row["id"] == 24)
        rank = next(row for row in source["spectral_rank_one.json"]["candidate"] if row["integer_spectrum_id"] == 24)
        assert rank["rationally_feasible_joint_class_index"] == [0, 1, 2]
        assert source["spectral_rank_one_core_bound.json"]["joint_branch_excluded"]
        for group_index in (0, 2):
            group = next(row for row in source["spectral_rank_one_graph_general.json"]["group"]
                         if row["integer_spectrum_id"] == 24 and row["joint_class_index"] == group_index)
            assert group["complete"]
            job, retained_weight = prepare(original, rank, group)
            result["group"].append(job)
            run_group(job, retained_weight, original)
        result["complete"] = True
        result["parent_spectrum_excluded"] = all(job["joint_branch_excluded"] for job in result["group"])
    except TimeoutError:
        result["interrupted"] = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    result["elapsed_cpu_seconds"] = time.process_time() - started
    (ROOT / "spectral_rank_one_core_remaining.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print(json.dumps({"complete": result["complete"], "elapsed_cpu_seconds": result["elapsed_cpu_seconds"],
                      "group": [{k: job.get(k) for k in (
                          "joint_class_index", "complete", "source_retained_weight_count",
                          "integer_configuration_status_count", "necessary_condition_failure_count",
                          "weight_count_without_integer_configuration", "weight_count_retained",
                          "joint_branch_excluded")} for job in result["group"]]}))


if __name__ == "__main__":
    main()
