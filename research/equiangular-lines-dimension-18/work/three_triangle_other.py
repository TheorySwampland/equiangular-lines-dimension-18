"""Exact class-sum and high-axis frame bounds for the other bad triangle."""

from fractions import Fraction as Q
from itertools import combinations, product
from math import isqrt
from pathlib import Path
import json
import time


PAIRS = tuple((i, j) for i in range(3) for j in range(3) if i != j)
SIGNS = { (0, 1): (-1, -1, 1), (0, 2): (1, -1, 1),
          (1, 0): (1, 1, -1), (1, 2): (1, -1, -1),
          (2, 0): (-1, 1, -1), (2, 1): (-1, 1, 1) }
LOW_SWITCH = (-1, 1, -1, 1, 1, -1)
HIGH_SWITCH = (1, -1, -1)


def partitions(items):
    if not items:
        yield ()
        return
    first, *rest = items
    for partition in partitions(rest):
        yield ((first,),) + partition
        for i in range(len(partition)):
            yield partition[:i] + ((first,) + partition[i],) + partition[i + 1:]


def low_data(high, split):
    a, b, c = high
    deficit = {(0, 1): split, (0, 2): a - split,
               (2, 1): split + b, (1, 2): a - split + c,
               (1, 0): 2 + b - a + split - c,
               (2, 0): 2 + c - split - b}
    if min(deficit.values()) < 0:
        return None
    return tuple(6 - deficit[pair] for pair in PAIRS)


def activity_cap(size, special):
    if not special:
        return min(size, 6 - size)
    return 1 if size == 3 else 0


def activity_masks(sizes, specials, axes):
    masks = {(0,) * len(axes)}
    for index, (pair, size, special) in enumerate(zip(PAIRS, sizes, specials)):
        eligible = [j for j, axis in enumerate(axes)
                    if axis[0] == "single"
                    and (len(axis[1]) == 1 or (len(axis[1]) == 2 and set(axis[1]) == set(pair)))]
        cap = min(1, activity_cap(size, special))
        choices = []
        for count in range(min(cap, len(eligible)) + 1):
            for subset in combinations(eligible, count):
                choices.append(tuple((1 << index) if j in subset else 0 for j in range(len(axes))))
        masks = {tuple(x | y for x, y in zip(total, choice))
                 for total in masks for choice in choices}
    result = []
    for mask in sorted(masks):
        valid = True
        for bits, (_, block) in zip(mask, axes):
            indices = [i for i in range(6) if bits & (1 << i)]
            signs = {SIGNS[PAIRS[i]][block[0]] for i in indices}
            if len(indices) > 2 or (len(indices) == 2 and len(signs) != 2):
                valid = False
                break
        if valid:
            result.append(mask)
    return result


def minimum_axis_loss(axes, masks):
    target = []
    for (kind, block), bits in zip(axes, masks):
        value = sum(HIGH_SWITCH[i] for i in block) if kind == "single" else 0
        value -= sum(LOW_SWITCH[i] * SIGNS[PAIRS[i]][block[0]]
                     for i in range(6) if bits & (1 << i))
        target.append(value)
    best = None
    for first in product(*(range(min(0, c), max(0, c) + 1) for c in target)):
        first_norm = sum(x * x for x in first)
        second_norm = sum((c - x) ** 2 for c, x in zip(target, first))
        loss = (first_norm + 1) // 2 + (second_norm + 1) // 2
        best = loss if best is None else min(best, loss)
    return best


def square_trace_low(sizes, specials, axes, masks):
    classes = [tuple(j for j, bits in enumerate(masks) if bits & (1 << i)) for i in range(6)]
    sums = [2 * n * (6 - n) - 12 * t - 6 * len(active)
            for n, t, active in zip(sizes, specials, classes)]
    assert min(sums) >= 0
    positive = 0
    for i, j in combinations(range(6), 2):
        shared = set(classes[i]) & set(classes[j])
        signed = sum(SIGNS[PAIRS[i]][axes[a][1][0]] * SIGNS[PAIRS[j]][axes[a][1][0]]
                     for a in shared)
        bound = (2 * sizes[i] * sizes[j] + 6 * signed + isqrt(sums[i] * sums[j])) // 6
        if sizes[i] == sizes[j] == 5 and (classes[i] or classes[j]):
            bound = min(bound, 9)
        positive += bound
    n = sum(sizes)
    return Q(4 * n * n + 96 * n + 24 * (positive + 5 * sum(specials)), 9), positive


def check(high, split, sizes):
    total_high = sum(high)
    trace = Q(560 - 4 * total_high, 3)
    special_options = [range((2 * n * (6 - n)) // 12 + 1) for n in sizes]
    rows = []
    for partition in partitions([i for i in range(3) if high[i] == 1]):
        axes = [("double", (i,)) for i in range(3) if high[i] == 2]
        axes += [("single", block) for block in partition]
        multiplicities = [2 if kind == "double" else len(block) for kind, block in axes]
        rank = len(axes)
        witnesses = []
        cases = 0
        for specials in product(*special_options):
            for masks in activity_masks(sizes, specials, axes):
                cases += 1
                activities = tuple(mask.bit_count() for mask in masks)
                low_upper, positive = square_trace_low(sizes, specials, axes, masks)
                diagonal = [10 + 2 * m + 2 * e for m, e in zip(multiplicities, activities)]
                upper = low_upper + 1960 + 4 * sum(m * m for m in multiplicities)
                upper += 8 * sum(m * e for m, e in zip(multiplicities, activities))
                axis_loss = minimum_axis_loss(axes, masks)
                upper -= 8 * axis_loss
                lower = sum(a * a for a in diagonal) + (trace - sum(diagonal)) ** 2 / (11 - rank)
                if lower <= upper:
                    witnesses.append({"specials": specials, "activities": activities, "activity_masks": masks,
                                      "minimum_axis_loss": axis_loss,
                                      "positive_pair_upper": positive,
                                      "square_trace_upper": str(upper),
                                      "square_trace_lower": str(lower)})
        rows.append({"axes": axes, "cases": cases, "survivor_count": len(witnesses),
                     "first_witness": witnesses[0] if witnesses else None,
                     "surviving_special_patterns": sorted({w["specials"] for w in witnesses}),
                     "surviving_activity_patterns": sorted({w["activities"] for w in witnesses})})
    return {"high": high, "split": split, "low_sizes": sizes,
            "axis_partitions": rows, "survivor_count": sum(row["survivor_count"] for row in rows)}


def main():
    start = time.process_time()
    rows = []
    for high in product(range(3), repeat=3):
        for split in range(high[0] + 1):
            sizes = low_data(high, split)
            if sizes is not None:
                rows.append(check(high, split, sizes))
    report = {"scope": "Necessary class-specific activity signs, projected class-sum bounds, and high-axis compression; survivors are not configurations.",
              "low_type_order": PAIRS, "flow_count": len(rows), "flows": rows,
              "cpu_seconds": time.process_time() - start}
    Path(__file__).with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"flow_count": len(rows), "cpu_seconds": report["cpu_seconds"],
                      "surviving_flows": [{"high": row["high"], "split": row["split"],
                                             "survivors": row["survivor_count"]}
                                            for row in rows if row["survivor_count"]]}, indent=2))


if __name__ == "__main__":
    main()
