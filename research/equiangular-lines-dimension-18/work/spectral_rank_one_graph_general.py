"""Bounded exact count projection for the other 13 integral rank-one groups.

Count-conditioned rational deletion feasibility is tested by a complete
Minkowski support description in the span of all within-class differences.
PSD and bounded row-subset-sum conditions are additional necessary filters.
The frozen graph, rank-one, and production files are strictly read-only.
"""

import argparse
from collections import Counter
from fractions import Fraction as F
import hashlib
from itertools import combinations
import json
from math import gcd, isqrt, lcm, prod
from pathlib import Path
import signal
import time

from sage.all import QQ, matrix

from spectral_rank_one_graph import psd_information, psd_failure
from spectral_rank_one_graph_fast import phase_one as verified_phase_one


ROOT = Path(__file__).resolve().parent
INPUT = {
    "spectral_rank_one.json": "52fd633d224993a05f651bb711cf25483e8abbcbc9564b9d8cb354ad6376e53a",
    "upper_integer_spectrum.json": "7f8998917fdaa755c7c401e60ac80e87b5b640609b7fcf7cd0313027746404d5",
    "spectral_rank_one_graph.py": "e2443bc7343716d25bfd64e8bf31ca4b585d5148cfffb4968ca936f4728a5f9a",
    "spectral_rank_one_graph_fast.py": "86dd3ec7959b95581daaa7bb15882ec74336c1aeeb27757ee258ce159afde221",
}
SELECTED = [8, 12, 14, 18, 24, 27, 28]
STATUS = {
    0: "residual Gram obstruction",
    1: "projection equality obstruction",
    2: "projection support obstruction",
    3: "rational deletion feasible and every weighted row has a subset-sum pattern",
    4: "weighted row subset-sum obstruction",
}


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired


def load_input():
    output = {}
    for name, expected in INPUT.items():
        raw = (ROOT / name).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == expected, name
        if name.endswith(".json"):
            output[name] = json.loads(raw)
    return output


def rational_text(value):
    value = F(str(value))
    return int(value) if value.denominator == 1 else str(value)


def primitive(values):
    values = [F(str(value)) for value in values]
    scale = lcm(*(value.denominator for value in values))
    integers = [int(value * scale) for value in values]
    divisor = gcd(*integers)
    if not divisor:
        return None
    integers = [value // divisor for value in integers]
    if next(value for value in integers if value) < 0:
        integers = [-value for value in integers]
    return tuple(integers)


def dot(first, second):
    return sum(a * b for a, b in zip(first, second))


def projection_data(deck, target, deletion_weight, weights):
    """Complete support normals in the exact common difference-span dimension."""
    coordinate = list(range(3, len(target)))
    d = len(coordinate)
    vertices = [[poly[j] for j in coordinate] for poly in deck]
    target = [target[j] for j in coordinate]
    classes = [[i for i, a in enumerate(deletion_weight) if a == b] for b in weights]
    anchors = [vertices[indices[0]] for indices in classes]
    difference = sorted({
        tuple(a - b for a, b in zip(vertices[i], vertices[j]))
        for indices in classes for i, j in combinations(indices, 2)
    })
    difference = [row for row in difference if any(row)]
    if difference:
        directions = matrix(QQ, d, len(difference), lambda i, j: difference[j][i])
        rank = int(directions.rank())
        assert rank <= 3
        basis = directions.matrix_from_columns(list(directions.pivots()))
        chart = list(map(int, basis.transpose().pivots()))
        embedding = basis * basis.matrix_from_rows(chart).inverse()
    else:
        rank, chart = 0, []
        basis = matrix(QQ, d, 0)
        embedding = matrix(QQ, d, 0)
    equality = []
    for i in range(d):
        covector = [QQ(i == j) - sum(
            embedding[i, k] for k, original_coordinate in enumerate(chart) if original_coordinate == j
        ) for j in range(d)]
        covector = primitive(covector)
        if covector is None:
            continue
        if covector not in [tuple(row["covector"]) for row in equality]:
            constant = [-dot(covector, target)] + [dot(covector, a) for a in anchors]
            assert all(dot(covector, vertices[i]) == constant[a + 1]
                       for a, indices in enumerate(classes) for i in indices)
            equality.append({"covector": list(covector), "count_affine": constant})
    projected = [[vertex[j] for j in chart] for vertex in vertices]
    direction = [[row[j] for j in chart] for row in difference]
    unoriented = set()
    if rank == 1:
        unoriented.add((1,))
    elif rank == 2:
        for a, b in direction:
            normal = primitive((-b, a))
            if normal:
                unoriented.add(normal)
    elif rank == 3:
        for first, second in combinations(direction, 2):
            a, b, c = first
            d0, e, f = second
            normal = primitive((b * f - c * e, c * d0 - a * f, a * e - b * d0))
            if normal:
                unoriented.add(normal)
    projected_target = [target[j] for j in chart]
    support = []
    for normal in sorted(unoriented):
        for sign in (1, -1):
            covector = [sign * value for value in normal]
            maximum = [max(dot(covector, projected[i]) for i in indices) for indices in classes]
            affine = [-dot(covector, projected_target)] + maximum
            support.append({"normal": covector, "class_support": maximum, "count_affine": affine})
    return {
        "free_coordinate": coordinate, "class_local_deletion_index": classes,
        "anchor": anchors, "within_class_difference": difference,
        "difference_span_dimension": rank, "coordinate_chart": chart,
        "span_basis_column": [[rational_text(basis[i, j]) for i in range(d)] for j in range(rank)],
        "chart_embedding": [[rational_text(embedding[i, j]) for j in range(rank)] for i in range(d)],
        "equality": equality, "support": support,
        "zero_count_boundary": "The complete common normal family is retained; use positive-count epsilon limits",
    }


def compositions(weights, norm):
    """All raw integer counts, with no PSD or deletion projection pruning."""
    assert len(weights) >= 2
    least = weights[0] ** 2
    delta = norm - 59 * least
    if delta < 0:
        return
    coefficient = [a * a - least for a in weights]
    count = [0] * len(weights)

    def visit(index, left, residual):
        if index == 1:
            if residual % coefficient[1]:
                return
            count[1] = residual // coefficient[1]
            count[0] = left - count[1]
            if count[0] >= 0:
                yield count.copy()
            return
        for number in range(min(left, residual // coefficient[index]) + 1):
            count[index] = number
            yield from visit(index - 1, left - number, residual - coefficient[index] * number)

    yield from visit(len(weights) - 1, 59, delta)


def row_failure(weights, count, eigenvalue, edge_allowed):
    """Exact bounded subset-sum reachability for every occupied weight class."""
    total = dot(weights, count)
    for i, number in enumerate(count):
        if not number:
            continue
        twice_target = total - (eigenvalue + 1) * weights[i]
        assert twice_target % 2 == 0
        target = twice_target // 2
        bound = [(n - (i == j)) if edge_allowed[i, j] else 0 for j, n in enumerate(count)]
        if target < 0 or target > dot(weights, bound):
            return i
        reachable = 1
        mask = (1 << (target + 1)) - 1
        for weight, upper in zip(weights, bound):
            power = 1
            while upper:
                block = min(power, upper)
                reachable = (reachable | (reachable << (weight * block))) & mask
                upper -= block
                power *= 2
        if not (reachable >> target) & 1:
            return i
    return None


def augmented_deletion(deck, target, deletion_weight, weights, count):
    columns = [
        child[:1] + [0, 0] + child[1:] + [int(a == b) for b in weights]
        for child, a in zip(deck, deletion_weight)
    ]
    rhs = target[:1] + [0, 0] + target[1:] + count
    return columns, rhs


def assess(job, original, started):
    weights, norm = job["weight"], job["rank_one_norm"]
    projection = job["projection"]
    information = job["residual_gram"]
    edge_allowed = {}
    for pair in information["pair"]:
        i, j = pair["first"], pair["second"]
        edge_allowed[i, j] = edge_allowed[j, i] = pair["edge_allowed"]
    obstruction_index = {}
    status_count = Counter()
    for count in compositions(weights, norm):
        status, detail = 3, 0
        failure = psd_failure(count, information)
        if failure:
            key = json.dumps(failure, sort_keys=True, separators=(",", ":"))
            if key not in obstruction_index:
                obstruction_index[key] = len(job["residual_gram_obstruction"])
                job["residual_gram_obstruction"].append(failure)
            status, detail = 0, obstruction_index[key]
        else:
            for i, equality in enumerate(projection["equality"]):
                affine = equality["count_affine"]
                if affine[0] + dot(affine[1:], count):
                    status, detail = 1, i
                    break
            if status == 3:
                for i, inequality in enumerate(projection["support"]):
                    affine = inequality["count_affine"]
                    if affine[0] + dot(affine[1:], count) < 0:
                        status, detail = 2, i
                        break
            if status == 3:
                failure = row_failure(weights, count, job["eigenvalue"], edge_allowed)
                if failure is not None:
                    status, detail = 4, failure
        # An interrupted representative LP does not invalidate the already
        # complete H-membership proof for the count itself.
        job["composition"].append(count + [status, detail])
        status_count[status] += 1
        if status == 3 and job["representative_rational_deletion_witness"] is None:
            indices = job["allowed_deletion_index"]
            deck = [original["deletion_deck"][i] for i in indices]
            target = [int(F(value)) for value in original["derivative_target"]]
            columns, rhs = augmented_deletion(deck, target, job["deletion_weight"], weights, count)
            configuration = verified_phase_one(columns, list(map(F, rhs)))
            assert configuration["status"] == "rationally feasible", "Support-description cross-check failed"
            configuration["witness"] = [[indices[i], value] for i, value in configuration["witness"]]
            job["representative_rational_deletion_witness"] = {
                "composition_index": len(job["composition"]) - 1,
                "configuration": configuration,
            }
    job["complete"] = True
    job["status_count"] = {str(key): status_count[key] for key in sorted(status_count)}
    job["excluded"] = not status_count[3]
    print("complete", job["integer_spectrum_id"], job["joint_class_index"],
          "r", projection["difference_span_dimension"], "count", len(job["composition"]),
          job["status_count"], "CPU", round(time.process_time() - started, 3), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=50)
    args = parser.parse_args()
    assert 0 < args.seconds <= 50
    inputs = load_input()
    original = {row["id"]: row for row in inputs["upper_integer_spectrum.json"]["candidate"]}
    output = {
        "scope": "The other seven retained integral parent spectra and all thirteen of their retained joint square-class groups",
        "selected_integer_spectrum_id": SELECTED, "input_sha256": INPUT,
        "status_code": STATUS,
        "composition_row_format": "weight counts in stated order, then status code, then obstruction index (or zero)",
        "configuration_scope": "Nonnegative rational deletion counts with integer weight-class counts; no general integer deletion feasibility claim",
        "row_scope": "Complete single-row bounded subset sums only; symmetric row-pattern counts are not imposed in this stage",
        "projection_method": "Complete Minkowski support description in the common within-class difference span",
        "budget_cpu_seconds": args.seconds, "group": [], "complete": False,
    }
    started = time.process_time()
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, args.seconds)
    try:
        jobs = []
        for candidate in inputs["spectral_rank_one.json"]["candidate"]:
            identifier = candidate["integer_spectrum_id"]
            if identifier not in SELECTED:
                continue
            root = candidate["root"][0]
            row = original[identifier]
            target = list(map(F, row["derivative_target"]))
            assert all(value.denominator == 1 for value in target)
            target = list(map(int, target))
            for group_index in candidate["rationally_feasible_joint_class_index"]:
                group = candidate["joint_class"][group_index]
                delta = group["squarefree_class_by_simple_eigenvalue"][0]
                assert root["positive_rank_one_trace"] % delta == 0
                norm = root["positive_rank_one_trace"] // delta
                indices = group["allowed_deletion_index"]
                deletion_weight = [isqrt(root["diagonal"][i] // delta) for i in indices]
                assert all(delta * a * a == root["diagonal"][i] and a % 2
                           for i, a in zip(indices, deletion_weight))
                weights = sorted(set(deletion_weight))
                deck = [row["deletion_deck"][i] for i in indices]
                assert all(child[:3] == deck[0][:3] for child in deck)
                assert all(target[j] == 59 * deck[0][j] for j in range(3))
                projection = projection_data(deck, target, deletion_weight, weights)
                information = psd_information(weights, norm, root["eigenvalue"])
                job = {
                    "integer_spectrum_id": identifier, "general_source_id": candidate["general_source_id"],
                    "joint_class_index": group_index,
                    "joint_squarefree_class": group["squarefree_class_by_simple_eigenvalue"],
                    "eigenvalue": root["eigenvalue"], "rank_one_norm": norm,
                    "weight": weights, "allowed_deletion_index": indices, "deletion_weight": deletion_weight,
                    "projection": projection, "residual_gram": information,
                    "residual_gram_obstruction": [], "composition": [], "complete": False,
                    "representative_rational_deletion_witness": None,
                }
                box = prod(min(59, (norm - 59 * weights[0] ** 2) // (a * a - weights[0] ** 2)) + 1
                           for a in weights[2:])
                jobs.append((box, identifier, group_index, job))
        assert len(jobs) == 13
        output["group"] = [job for _, _, _, job in sorted(jobs)]
        for job in output["group"]:
            assess(job, original[job["integer_spectrum_id"]], started)
        output["complete"] = True
    except BudgetExpired:
        output["stop_reason"] = "CPU budget exhausted; incomplete groups cannot exclude a parent"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    output["elapsed_cpu_seconds"] = time.process_time() - started
    output["completed_group_count"] = sum(job["complete"] for job in output["group"])
    output["stored_composition_count"] = sum(len(job["composition"]) for job in output["group"])
    output["excluded_integer_spectrum_id"] = [
        identifier for identifier in SELECTED
        if output["complete"] and all(job["excluded"] for job in output["group"]
                                    if job["integer_spectrum_id"] == identifier)
    ]
    output["limitation"] = "A retained count satisfies only the stated exact relaxations and need not arise from a Seidel matrix"
    path = ROOT / "spectral_rank_one_graph_general.json"
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(output, separators=(",", ":")) + "\n")
    temporary.replace(path)
    print(json.dumps({key: value for key, value in output.items() if key != "group"}), flush=True)


if __name__ == "__main__":
    main()
