"""Independent exact audit: core inverse, alternative count enumeration, and certificates."""

from collections import Counter
from fractions import Fraction as F
import hashlib
from itertools import product
import json
from pathlib import Path
import signal
import time


ROOT = Path(__file__).resolve().parent
RESULT_SHA = "d2f036b320f6824ca2c46d48270ed1ed720e71162509f1aa0880e453590725d0"
PROTECTED = {
    "upper_integer_spectrum.json": "7f8998917fdaa755c7c401e60ac80e87b5b640609b7fcf7cd0313027746404d5",
    "spectral_rank_one.json": "52fd633d224993a05f651bb711cf25483e8abbcbc9564b9d8cb354ad6376e53a",
    "spectral_rank_one_graph.json": "04f54e1e5bdeba1772be6e02cc7f60714f48f149cf960398b46f77588c1f3334",
    "spectral_rank_one_graph.py": "e2443bc7343716d25bfd64e8bf31ca4b585d5148cfffb4968ca936f4728a5f9a",
    "spectral_rank_one_graph_fast.py": "86dd3ec7959b95581daaa7bb15882ec74336c1aeeb27757ee258ce159afde221",
    "spectral_rank_one_graph_general.json": "8bc3be3d69171874b4ce4bef81ce604a50b4357d22544c0e8c7c704b1049dfc3",
    "spectral_rank_one_graph_general_core.md": "6fab69735bf9e72345fd5513ccc2701fd3944f05b5b54cbfb48a90a8195c1d3b",
}


def dot(a, b):
    assert len(a) == len(b)
    return sum(x * y for x, y in zip(a, b))


def load(name, expected):
    raw = (ROOT / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected, name
    return json.loads(raw)


def inverse(original):
    """Plain exact Gauss elimination, independently of the closed inverse."""
    size = len(original)
    rows = [list(map(F, row)) + [F(i == j) for j in range(size)]
            for i, row in enumerate(original)]
    for j in range(size):
        pivot = next(i for i in range(j, size) if rows[i][j])
        rows[pivot], rows[j] = rows[j], rows[pivot]
        scale = rows[j][j]
        rows[j] = [value / scale for value in rows[j]]
        for i in range(size):
            if i != j:
                scale = rows[i][j]
                rows[i] = [a - scale * b for a, b in zip(rows[i], rows[j])]
    assert [row[:size] for row in rows] == [[F(i == j) for j in range(size)] for i in range(size)]
    return [row[size:] for row in rows]


def bits(mask):
    return [(mask >> j) & 1 for j in range(3)]


def alternative_counts(kind, cap):
    """Start from all weight-3 counts, then solve each weighted row for 5 and 7."""
    result = set()
    for double in product((0, 1), repeat=3):
        for empty in range(6):
            remaining = 11 - empty - sum(double)
            for first in range(remaining + 1):
                for second in range(remaining - first + 1):
                    singleton = [first, second, remaining - first - second]
                    count = {key: 0 for key in kind}
                    count[3, 0] = empty
                    for mask, n in zip((3, 5, 6), double):
                        count[3, mask] = n
                    valid = True
                    for j in range(3):
                        count[3, 1 << j] = singleton[j]
                        x = singleton[j] + sum(n for mask, n in zip((3, 5, 6), double) if bits(mask)[j])
                        solutions = []
                        for z in (0, 1):
                            rest = 43 - 3 * x - 7 * z
                            if rest % 5 == 0 and 0 <= rest // 5 <= 6:
                                solutions.append((rest // 5, z))
                        assert len(solutions) <= 1
                        if not solutions:
                            valid = False
                            break
                        count[5, 1 << j], count[7, 1 << j] = solutions[0]
                    if not valid:
                        continue
                    for a, total in ((5, 41), (7, 4)):
                        count[a, 0] = total - sum(count[a, 1 << j] for j in range(3))
                    if all(0 <= count[key] <= cap[key] for key in kind):
                        vector = tuple(count[key] for key in kind)
                        assert vector not in result
                        result.add(vector)
    return result


def timeout(signum, frame):
    raise TimeoutError("Independent audit exceeded its five-second CPU budget")


def main():
    started = time.process_time()
    signal.signal(signal.SIGPROF, timeout)
    signal.setitimer(signal.ITIMER_PROF, 5)
    result = load("spectral_rank_one_core_bound.json", RESULT_SHA)
    for name, expected in PROTECTED.items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
    for name, expected in result["input_sha256"].items():
        assert PROTECTED[name] == expected
    original = load("upper_integer_spectrum.json", PROTECTED["upper_integer_spectrum.json"])
    general = load("spectral_rank_one_graph_general.json", PROTECTED["spectral_rank_one_graph_general.json"])
    original, = [row for row in original["candidate"] if row["id"] == 24]
    group, = [row for row in general["group"] if (row["integer_spectrum_id"], row["joint_class_index"]) == (24, 1)]
    assert group["complete"] and group["weight"] == [3, 5, 7, 9, 11, 15]
    assert [row[:-2] for row in group["composition"] if row[-2] == 3] == [[11, 41, 4, 0, 0, 3]]
    assert group["eigenvalue"] == 14 and group["rank_one_norm"] == 1995
    assert result["integer_spectrum_id"] == 24 and result["joint_class_index"] == 1
    assert result["general_source_id"] == group["general_source_id"] == 55
    assert result["joint_squarefree_class"] == group["joint_squarefree_class"] == [1, 1, 2]
    assert result["weight_count"] == {"3": 11, "5": 41, "7": 4, "15": 3}
    assert result["core_weight"] == 15 and result["core_size"] == 3
    spectrum = [int(value) for value, n in original["spectrum"].items() for _ in range(n)]
    assert len(spectrum) == 59 and spectrum.count(14) == 1 and spectrum.count(-5) == 41
    h_spectrum = [value + 5 for value in spectrum]
    h_spectrum[h_spectrum.index(19)] = 0
    assert min(h_spectrum) == 0
    positive = sorted(value for value in h_spectrum if value)
    assert positive == result["positive_residual_spectrum"]
    assert positive == [12] + [14] * 2 + [16] * 9 + [18] * 4 + [20]
    assert len(positive) == 17 and sum(positive) == 276
    lower = sum(positive) - sum(sorted(positive, reverse=True)[:3])
    assert lower == result["residual_trace_lower_bound"] == 220
    assert result["residual_rank"] == len(positive) - 3 == 14

    diagonal = 5 - F(225, 105)
    nonedge, edge = 1 - F(225, 105), -1 - F(225, 105)
    assert diagonal ** 2 - edge ** 2 == -F(12, 7) < 0
    gram = [[diagonal if i == j else nonedge for j in range(3)] for i in range(3)]
    assert gram == [list(map(F, row)) for row in result["core_gram"]]
    inv = inverse(gram)
    assert inv == [list(map(F, row)) for row in result["core_gram_inverse"]]
    assert diagonal > 0 and diagonal ** 2 - nonedge ** 2 > 0
    assert diagonal + 2 * nonedge == F(4, 7) > 0
    assert [dot(row, column) for row in gram for column in zip(*inv)] == [F(i == j) for i in range(3) for j in range(3)]

    def pairing(first, second, adjacency=None):
        a, mask = first
        b, other = second
        r = [1 - F(a, 7) - 2 * bit for bit in bits(mask)]
        s = [1 - F(b, 7) - 2 * bit for bit in bits(other)]
        projection = dot(r, [dot(row, s) for row in inv])
        base = 5 if adjacency is None else 1 - 2 * adjacency
        return base - F(a * b, 105) - projection

    sigma = {(a, mask): pairing((a, mask), (a, mask)) for a in (3, 5, 7) for mask in range(8)}
    kind = [(row["weight"], row["core_mask"]) for row in result["kind"]]
    assert len(kind) == len(set(kind)) == 15
    assert set(kind) == {key for key, value in sigma.items() if value >= 0}
    total = {3: 11, 5: 41, 7: 4}
    cap = {key: min(total[key[0]], 4 // (4 - sigma[key])) if sigma[key] < 4 else total[key[0]] for key in kind}
    for row, key in zip(result["kind"], kind):
        assert F(row["sigma"]) == sigma[key] and row["count_cap"] == cap[key]
        assert pairing(key, key, 0) == sigma[key] - 4
        assert pairing(key, key, 1) == sigma[key] - 6
    expected = alternative_counts(kind, cap)
    records = result["count_record"]
    assert len(records) == len({tuple(row["count"]) for row in records}) == len(expected) == 52
    assert {tuple(row["count"]) for row in records} == expected
    label = {(11, 2, 0): "A", (6, 5, 0): "B", (7, 3, 1): "C", (2, 6, 1): "D"}
    all_rows = {(x, y, z) for x in range(12) for y in range(7) for z in range(2) if 3 * x + 5 * y + 7 * z == 43}
    assert all_rows == set(label)
    assert {tuple(row["count_3_5_7"]): row["name"] for row in result["row_type"]} == label
    assert result["raw_row_type_times_double_pattern_count"] == len(all_rows) ** 3 * 8 == 512
    assert sum(result["initial_rejection_count"].values()) + len(records) == 512
    histogram, determinant_histogram = Counter(), Counter()
    for record in records:
        assert all(type(n) is int and n >= 0 for n in record["count"])
        count = dict(zip(kind, record["count"]))
        assert sum(count.values()) == 56
        assert all(sum(n for (b, mask), n in count.items() if a == b) == total[a] for a in total)
        rows = [tuple(sum(n for (b, mask), n in count.items() if a == b and bits(mask)[j])
                      for a in (3, 5, 7)) for j in range(3)]
        assert record["core_row_type"] == ["".join(label[row] for row in rows), [list(row) for row in rows]]
        trace = sum(sigma[key] * count[key] for key in kind)
        u = sum(n for (a, mask), n in count.items() if a == 3 and sum(bits(mask)) == 2)
        t3, t5, t7 = [sum(row[j] for row in rows) for j in range(3)]
        assert u == record["double_core_weight_3_count"]
        assert trace == 231 + t3 - 4 * u - t5 - 3 * t7 == F(record["residual_trace"])
        assert trace - lower == F(record["trace_minus_lower_bound"]) < 0
        histogram[str(trace)] += 1
        obstruction = record["local_obstruction"]
        j = obstruction["core_index"]
        assert 0 <= j < 3
        n = count[5, 1 << j]
        assert n == obstruction["weight_5_count"] and n >= 3
        assert count[7, 1 << j] == obstruction["weight_7_count"] == 1
        first, second = (5, 1 << j), (7, 1 << j)
        beta, edge_beta = pairing(first, second, 0), pairing(first, second, 1)
        assert beta == -F(4, 3) and edge_beta == -F(10, 3)
        assert edge_beta ** 2 > sigma[first] * sigma[second]
        norm_upper = n * sigma[first] + n * (n - 1) * pairing(first, first, 0)
        determinant = sigma[second] * norm_upper - (n * beta) ** 2
        assert norm_upper == F(obstruction["class_sum_norm_upper"])
        assert determinant == F(obstruction["determinant_upper"]) < 0
        determinant_histogram[str(determinant)] += 1
    assert dict(histogram) == result["residual_trace_histogram"] == {"206": 6, "210": 19, "214": 21, "218": 6}
    assert max(map(F, histogram)) == result["maximum_residual_trace"] == 218
    certificate = result["four_point_local_quadratic_certificate"]
    assert certificate["weight"] == [5, 5, 5, 7] and certificate["core_mask"] == 1
    coefficient = list(map(F, certificate["coefficient"]))
    assert coefficient == [1, 1, 1, 2] and min(coefficient) > 0
    upper = [list(map(F, row)) for row in certificate["off_diagonal_upper_bound"]]
    for mask in (1, 2, 4):
        types = [(a, mask) for a in certificate["weight"]]
        assert upper == [[pairing(a, b, None if i == j else 0) for j, b in enumerate(types)] for i, a in enumerate(types)]
    quadratic = dot(coefficient, [dot(row, coefficient) for row in upper])
    assert quadratic == F(certificate["quadratic_form_upper_bound"]) == -F(58, 15) < 0
    assert result["complete_pattern_count"] == 52 and result["complete"]
    assert result["every_count_fails_trace_bound"] and result["every_count_fails_local_schur_bound"]
    assert result["joint_branch_excluded"] and not result["parent_spectrum_excluded"]
    assert result["other_joint_class_not_excluded_here"] == [0, 2]
    for name, expected_sha in PROTECTED.items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected_sha
    output = {
        "audit": "pass", "result_sha256": RESULT_SHA,
        "audit_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "protected_input_sha256": PROTECTED,
        "method": "Independent Fraction arithmetic; no producer imports, solver, or LP",
        "coverage": "Enumerate binary double patterns, empty weight-3 count, and all three singleton compositions; independently solve each weighted row for counts of weights 5 and 7",
        "checked_all_potential_pattern_diagonal_count": 24,
        "allowed_pattern_count": 15, "independent_complete_count": 52,
        "checked_trace_certificate_count": 52, "checked_local_schur_certificate_count": 52,
        "residual_trace_histogram": dict(histogram),
        "local_determinant_histogram": dict(determinant_histogram),
        "full_residual_gram_spectrum": {str(value): n for value, n in sorted(Counter(h_spectrum).items())},
        "frame_compression_trace_lower_bound": lower,
        "trace_explanation": "A rank-three orthogonal projection removes at most the three largest eigenvalues from the 17-dimensional frame-operator trace",
        "four_point_quadratic_upper_bound": str(quadratic),
        "joint_branch_excluded": [24, 1], "parent_spectrum_excluded": False,
        "old_input_hashes_unchanged": True,
        "elapsed_cpu_seconds": time.process_time() - started,
    }
    signal.setitimer(signal.ITIMER_PROF, 0)
    (ROOT / "spectral_rank_one_core_bound_audit.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output), flush=True)


if __name__ == "__main__":
    main()
