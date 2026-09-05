"""Exact small cycle-profile calculation for the m=730, a=4 endpoint.

Run with uv run --no-project <this-file>. Standard library only.
This checks the finite tables used in local_graph_endpoint_structure.md.
It does not search the remaining C6 + C4 + C4 realization problem.
"""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
import json
from math import isqrt
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parent


def cycle_profiles(n):
    result = []
    for positive in combinations(range(n), n // 2):
        signs = [1 if i in positive else -1 for i in range(n)]
        heights = [0]
        for sign in signs[:-1]:
            heights.append(heights[-1] - sign)
        mean = Q(sum(heights), n)
        centered = [Q(x) - mean for x in heights]
        norm = sum(x * x for x in centered) / 2
        assert all(centered[i] - centered[(i + 1) % n] == signs[i] for i in range(n))
        result.append({"sign": signs, "centered_height": centered, "norm": norm})
    return result


def histogram(values):
    return {str(k): v for k, v in sorted(Counter(values).items())}


def rational_square(q):
    return isqrt(q.numerator) ** 2 == q.numerator and isqrt(q.denominator) ** 2 == q.denominator


def square_classes(values):
    result = []
    for q in sorted(set(values)):
        for group in result:
            if rational_square(q / group[0]):
                group.append(q)
                break
        else:
            result.append([q])
    return result


def main():
    started = perf_counter()
    profiles = {n: cycle_profiles(n) for n in (4, 6, 8, 10, 14)}
    assert all(x["norm"] != 4 for x in profiles[14])
    # An independent parity version of the C14 obstruction.
    for x in profiles[14]:
        assert (28 * x["norm"]).denominator == 1
        assert int(28 * x["norm"]) % 2 == 1
    branch = []
    for lengths in ((10, 4), (8, 6), (6, 4, 4)):
        feasible = []
        for rows in product(*(profiles[n] for n in lengths)):
            remainder = 4 - sum(x["norm"] for x in rows)
            if remainder >= 0:
                feasible.append((rows, remainder))
        entry = {"cycle_length": lengths, "span_rank": 14 - len(lengths),
                 "oriented_profile_count": len(feasible),
                 "remainder_norm_count": histogram(q for _, q in feasible)}
        if len(lengths) == 2:
            classes = square_classes(q for _, q in feasible)
            assert all(min(group) > 0 for group in classes)
            allowed = [group for group in classes if 40 * min(group) < 22]
            assert allowed == [[Q(1, 4), Q(9, 4)]]
            remaining = [(rows, q) for rows, q in feasible if q in allowed[0]]
            if lengths == (10, 4):
                assert all(rows[1]["norm"] == Q(1, 2) for rows, _ in remaining)
                assert all(all(rows[1]["sign"][i] == (-1) ** i * rows[1]["sign"][0]
                               for i in range(4)) for rows, _ in remaining)
                missing_eigenvalue = 4
            else:
                assert all(rows[1]["norm"] in (Q(3, 4), Q(11, 4)) for rows, _ in remaining)
                assert all(all(rows[1]["sign"][i + 3] == -rows[1]["sign"][i]
                               for i in range(3)) for rows, _ in remaining)
                assert all(all(rows[1]["centered_height"][i + 3] == -rows[1]["centered_height"][i]
                               for i in range(3)) for rows, _ in remaining)
                missing_eigenvalue = 6
            entry.update(square_class=[[str(q) for q in group] for group in classes],
                         square_class_below_frame_bound=[str(q) for q in allowed[0]],
                         retained_profile_count=len(remaining),
                         forced_frame_eigenvalue=missing_eigenvalue,
                         excluded=True)
        else:
            entry["excluded"] = False
            # The unresolved two-dimensional remainder has an integral odd Gram
            # after multiplication by sqrt(12): C4 contributions are even mod 2,
            # and every C6 profile pairing multiplied by 12 is odd.
            six = profiles[6]
            for x in six:
                for y in six:
                    pairing12 = 6 * sum(a * b for a, b in zip(x["centered_height"], y["centered_height"]))
                    assert pairing12.denominator == 1 and int(pairing12) % 2 == 1
            entry["scaled_remainder_norm"] = sorted(int(12 * q) for q in set(q for _, q in feasible))
            entry["scaled_remainder_pairing_parity"] = "odd"
        branch.append(entry)

    # The total residual frame is on R13, with exact moments 216 and 3616.
    assert 3616 - 32 * 216 + 16 * 16 * 13 == 32
    assert 32 < 6 * 6  # Every eigenvalue is strictly between 10 and 22.

    # New conditional factor of the original Gram frame on the five-dimensional core.
    patterns = [[1] + [-1 if i == j else 1 for j in range(4)] for i in range(4)]
    patterns.append([1, -1, -1, -1, -1])
    sign = [1, 1, 1, 1, -1]
    core_frame = [[sum(patterns[i][k] * patterns[j][k] for k in range(5))
                   + ((10 if i < 4 else 14) if i == j else 0)
                   for j in range(5)] for i in range(5)]
    assert core_frame == [[(14 if i < 4 else 18) * (i == j) + sign[i] * sign[j]
                          for j in range(5)] for i in range(5)]
    # Three eigenvalues are 14. The remaining block is [[18,-2],[-2,19]].
    assert 18 * 19 - 4 == 338
    assert 25 - 37 * 5 + 338 == 178
    result = {"scope": "Conditional endpoint deductions; the C6+C4+C4 branch remains open.",
              "cycle_projection_norm_count": {str(n): histogram(x["norm"] for x in rows)
                                                for n, rows in profiles.items()},
              "C14_excluded_by_parity": True, "branch": branch,
              "residual_frame_trace": 216, "residual_frame_trace_square": 3616,
              "residual_frame_spectrum_open_interval": [10, 22],
              "forced_Gram_factor": "(x-14)^3*(x^2-37*x+338)",
              "forced_Seidel_factor": "(x-9)^3*(x^2-27*x+178)",
              "elapsed_seconds": perf_counter() - started}
    (ROOT / "local_graph_endpoint_cycle.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "cycle_projection_norm_count"}, indent=2))


if __name__ == "__main__":
    main()
