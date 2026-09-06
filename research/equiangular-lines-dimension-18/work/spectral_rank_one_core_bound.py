"""Exact three-heavy-core obstruction for integral spectrum 24, joint class 1.

Only new spectral_rank_one_core_bound* artifacts are written.  The complete
integer core-pattern count relaxation is checked by two independent necessary
PSD bounds: a spectral trace bound and a local class-sum Schur bound.
"""

from collections import Counter
from fractions import Fraction as F
import hashlib
from itertools import product
import json
from pathlib import Path
import signal
import time


ROOT = Path(__file__).resolve().parent
INPUT = {
    "upper_integer_spectrum.json": "7f8998917fdaa755c7c401e60ac80e87b5b640609b7fcf7cd0313027746404d5",
    "spectral_rank_one_graph_general.json": "8bc3be3d69171874b4ce4bef81ce604a50b4357d22544c0e8c7c704b1049dfc3",
    "spectral_rank_one_graph_general_core.md": "6fab69735bf9e72345fd5513ccc2701fd3944f05b5b54cbfb48a90a8195c1d3b",
}
WEIGHT_COUNT = {3: 11, 5: 41, 7: 4, 15: 3}


def rational(value):
    value = F(value)
    return value.numerator if value.denominator == 1 else str(value)


def bit(mask, coordinate):
    return (mask >> coordinate) & 1


def projected_inner(first, second):
    """Core projection pairing using G inverse = I/4 + J/2."""
    a, mask = first
    b, other = second
    r = [1 - F(a, 7) - 2 * bit(mask, j) for j in range(3)]
    s = [1 - F(b, 7) - 2 * bit(other, j) for j in range(3)]
    return sum(x * y for x, y in zip(r, s)) / 4 + sum(r) * sum(s) / 2


def diagonal(kind):
    a, _ = kind
    return 5 - F(a * a, 105) - projected_inner(kind, kind)


def off_diagonal(first, second, edge):
    return 1 - F(first[0] * second[0], 105) - projected_inner(first, second) - 2 * edge


def expire(signum, frame):
    raise TimeoutError("Single authorized core-bound CPU budget expired")


def main():
    started = time.process_time()
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, 50)
    source = {}
    for name, expected in INPUT.items():
        raw = (ROOT / name).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == expected, name
        if name.endswith(".json"):
            source[name] = json.loads(raw)
    original = next(row for row in source["upper_integer_spectrum.json"]["candidate"]
                    if row["id"] == 24)
    joint = next(row for row in source["spectral_rank_one_graph_general.json"]["group"]
                 if row["integer_spectrum_id"] == 24 and row["joint_class_index"] == 1)
    assert joint["complete"]
    retained = [row[:-2] for row in joint["composition"] if row[-2] == 3]
    assert retained == [[11, 41, 4, 0, 0, 3]]
    assert joint["weight"] == [3, 5, 7, 9, 11, 15]
    assert joint["eigenvalue"] == 14 and joint["rank_one_norm"] == 1995

    positive = sorted(value + 5 for text, multiplicity in original["spectrum"].items()
                      for value in [int(text)] if value not in (-5, 14)
                      for _ in range(multiplicity))
    assert positive == [12] + [14] * 2 + [16] * 9 + [18] * 4 + [20]
    trace_lower = sum(positive[:-3])
    assert trace_lower == 220
    kind = [(a, mask) for a in (3, 5, 7) for mask in range(8)
            if diagonal((a, mask)) >= 0]
    sigma = {row: diagonal(row) for row in kind}
    cap = {row: min(WEIGHT_COUNT[row[0]], int(4 // (4 - sigma[row])))
           if sigma[row] < 4 else WEIGHT_COUNT[row[0]] for row in kind}
    assert len(kind) == 15
    assert cap[3, 0] == 5
    assert all(cap[3, mask] == 1 for mask in (3, 5, 6))
    assert all(cap[5, mask] == 6 and cap[7, mask] == 1 for mask in (1, 2, 4))

    row_type = [(x, y, z) for x in range(12) for y in range(7) for z in range(2)
                if 3 * x + 5 * y + 7 * z == 43]
    assert row_type == [(2, 6, 1), (6, 5, 0), (7, 3, 1), (11, 2, 0)]
    label = {(2, 6, 1): "D", (6, 5, 0): "B",
             (7, 3, 1): "C", (11, 2, 0): "A"}
    accepted = []
    rejection = Counter()
    for rows in product(row_type, repeat=3):
        for doubles in product(range(2), repeat=3):
            number = {key: 0 for key in kind}
            for mask, count in zip((3, 5, 6), doubles):
                number[3, mask] = count
            for j, (x, y, z) in enumerate(rows):
                number[3, 1 << j] = x - sum(
                    count for mask, count in zip((3, 5, 6), doubles) if bit(mask, j)
                )
                number[5, 1 << j] = y
                number[7, 1 << j] = z
            for a in (3, 5, 7):
                number[a, 0] = WEIGHT_COUNT[a] - sum(
                    count for (weight, mask), count in number.items() if weight == a and mask
                )
            if any(count < 0 for count in number.values()):
                rejection["negative count"] += 1
                continue
            if any(number[key] > cap[key] for key in kind):
                rejection["class cap"] += 1
                continue
            assert all(sum(a * number[a, mask] for a, mask in kind if bit(mask, j)) == 43
                       for j in range(3))
            trace = sum(sigma[key] * number[key] for key in kind)
            u = sum(doubles)
            t3, t5, t7 = (sum(row[j] for row in rows) for j in range(3))
            assert trace == 231 + t3 - 4 * u - t5 - 3 * t7
            assert trace < trace_lower

            # A core with a weight-7 neighbor must exist among these counts.
            j = next(j for j, row in enumerate(rows) if row[2])
            n = rows[j][1]
            first, second = (5, 1 << j), (7, 1 << j)
            beta = off_diagonal(first, second, False)
            edge_beta = off_diagonal(first, second, True)
            assert beta == -F(4, 3) and edge_beta == -F(10, 3)
            assert edge_beta ** 2 > sigma[first] * sigma[second]
            group_norm_upper = 4 * n + (sigma[first] - 4) * n * n
            determinant_upper = sigma[second] * group_norm_upper - (n * beta) ** 2
            assert determinant_upper == F(92 * n - 42 * n * n, 15) < 0
            accepted.append({
                "core_row_type": ["".join(label[row] for row in rows), [list(row) for row in rows]],
                "count": [number[key] for key in kind],
                "double_core_weight_3_count": u,
                "residual_trace": rational(trace),
                "trace_minus_lower_bound": rational(trace - trace_lower),
                "local_obstruction": {
                    "core_index": j, "weight_5_count": n,
                    "weight_7_count": rows[j][2],
                    "class_sum_norm_upper": rational(group_norm_upper),
                    "determinant_upper": rational(determinant_upper),
                },
            })

    assert len(accepted) == 52
    assert len({tuple(row["count"]) for row in accepted}) == 52
    assert sum(rejection.values()) + len(accepted) == 512
    assert max(row["residual_trace"] for row in accepted) == 218
    result = {
        "scope": "Integral spectrum 24 / general source 55 / joint class 1 only",
        "input_sha256": INPUT,
        "integer_spectrum_id": 24, "general_source_id": 55, "joint_class_index": 1,
        "joint_squarefree_class": [1, 1, 2],
        "weight_count": WEIGHT_COUNT, "core_weight": 15, "core_size": 3,
        "core_order": "The three heavy vertices are labelled 0, 1, 2; bit j means adjacency to core j",
        "core_gram": [["20/7" if i == j else "-8/7" for j in range(3)] for i in range(3)],
        "core_gram_inverse": [["3/4" if i == j else "1/2" for j in range(3)] for i in range(3)],
        "positive_residual_spectrum": positive,
        "residual_rank": 14, "residual_trace_lower_bound": trace_lower,
        "kind": [{"weight": a, "core_mask": mask, "sigma": rational(sigma[a, mask]),
                  "count_cap": cap[a, mask]} for a, mask in kind],
        "row_type": [{"name": label[row], "count_3_5_7": list(row)} for row in row_type],
        "raw_row_type_times_double_pattern_count": 512,
        "initial_rejection_count": dict(rejection),
        "complete_pattern_count": len(accepted),
        "count_record": accepted,
        "residual_trace_histogram": dict(sorted(Counter(str(row["residual_trace"]) for row in accepted).items())),
        "maximum_residual_trace": 218,
        "every_count_fails_trace_bound": True,
        "every_count_fails_local_schur_bound": True,
        "four_point_local_quadratic_certificate": {
            "weight": [5, 5, 5, 7],
            "core_mask": 1,
            "coefficient": [1, 1, 1, 2],
            "off_diagonal_upper_bound": [
                ["10/3", "-2/3", "-2/3", "-4/3"],
                ["-2/3", "10/3", "-2/3", "-4/3"],
                ["-2/3", "-2/3", "10/3", "-4/3"],
                ["-4/3", "-4/3", "-4/3", "23/15"],
            ],
            "quadratic_form_upper_bound": "-58/15",
            "interpretation": "Diagonals are exact; edges decrease each off-diagonal by 2. All coefficients are positive.",
        },
        "joint_branch_excluded": True,
        "parent_spectrum_excluded": False,
        "other_joint_class_not_excluded_here": [0, 2],
        "complete": True,
        "budget_cpu_seconds": 50,
        "elapsed_cpu_seconds": time.process_time() - started,
        "method": "Exact Fraction arithmetic and exhaustive 512-case integer core-pattern relaxation; no LP",
    }
    signal.setitimer(signal.ITIMER_PROF, 0)
    path = ROOT / "spectral_rank_one_core_bound.json"
    path.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(json.dumps({key: result[key] for key in (
        "complete_pattern_count", "residual_trace_histogram", "maximum_residual_trace",
        "joint_branch_excluded", "parent_spectrum_excluded", "elapsed_cpu_seconds"
    )}, ensure_ascii=False))


if __name__ == "__main__":
    main()
