"""Exact necessary five-class frame bounds for the m=730, a=3 branch.

This enumerates bad-vertex multiplicities, not graphs or line systems.
"""

from fractions import Fraction
from itertools import combinations, permutations, product
import json
from pathlib import Path


EDGES = tuple(combinations(range(4), 2))


def determinant(matrix):
    a = [[Fraction(x) for x in row] for row in matrix]
    result = Fraction(1)
    for i in range(len(a)):
        pivot = next((j for j in range(i, len(a)) if a[j][i]), None)
        if pivot is None:
            return 0
        if pivot != i:
            a[i], a[pivot] = a[pivot], a[i]
            result = -result
        entry = a[i][i]
        result *= entry
        for j in range(i + 1, len(a)):
            ratio = a[j][i] / entry
            for k in range(i + 1, len(a)):
                a[j][k] -= ratio * a[i][k]
    return result


def is_psd(matrix):
    for count in range(1, len(matrix) + 1):
        for subset in combinations(range(len(matrix)), count):
            if determinant([[matrix[i][j] for j in subset] for i in subset]) < 0:
                return False
    return True


def canonical(mult):
    values = []
    for perm in permutations((1, 2, 3)):
        relabel = (0,) + perm
        image = {tuple(sorted((relabel[u], relabel[v]))): n
                 for (u, v), n in zip(EDGES, mult)}
        values.append(tuple(image[e] for e in EDGES))
    return min(values)


def frame_losses(sizes):
    base = [n % 2 for n in sizes]
    bound = Fraction(13, 3)

    def term(i, delta):
        n = sizes[i]
        denominator = n * (24 - n) - 8 * delta
        return Fraction(n * n, denominator) if denominator > 0 else bound + 1

    answers = []

    def visit(chosen):
        i = len(chosen)
        if i == 5:
            answers.append(chosen)
            return
        prefix = sum(term(j, chosen[j]) for j in range(i))
        remaining = sum(term(j, base[j]) for j in range(i + 1, 5))
        for delta in range(base[i], sizes[i] + 1):
            if prefix + term(i, delta) + remaining > bound:
                break
            visit(chosen + [delta])

    visit([])
    return answers


def centered_gram(sizes, losses, bad_cross):
    matrix = []
    for i, n in enumerate(sizes):
        row = []
        for j, nj in enumerate(sizes):
            uncentered = 24 * n - 8 * losses[i] if i == j else n * nj
            row.append(Fraction(uncentered) - Fraction(16 * n * nj, 13))
        row.append(Fraction(bad_cross[i]) - Fraction(8 * n, 13))
        matrix.append(row)
    matrix.append([Fraction(t) - Fraction(8 * n, 13)
                   for n, t in zip(sizes, bad_cross)] + [Fraction(48, 13)])
    return matrix


def main():
    rows = []
    for mult in product(range(3), repeat=6):
        total = sum(mult)
        if not 1 <= total <= 4 or mult != canonical(mult):
            continue
        inc_product = [[0] * 4 for _ in range(4)]
        for (u, v), count in zip(EDGES, mult):
            for i in (u, v):
                for j in (u, v):
                    inc_product[i][j] += count
        complement = [[4 * (i == j) - inc_product[i][j]
                       for j in range(4)] for i in range(4)]
        if not is_psd(complement):
            continue
        counts = dict(zip(EDGES, mult))
        if any(all(counts[tuple(sorted((i, j)))] for j in range(4) if j != i)
               for i in range(4)):
            continue
        # A_i is bad degree 25, with unique nonneighbor i, hence edge 0i.
        a = [counts[(0, i)] for i in (1, 2, 3)]
        # B_i is bad degree 26, with unique nonneighbor i, hence opposite edge.
        b = [counts[tuple(j for j in (1, 2, 3) if j != i)]
             for i in (1, 2, 3)]
        aa, bb = sum(a), sum(b)
        sizes = [13 - bb] + [11 + b[i] - aa + a[i] for i in range(3)] + [9 - bb + aa]
        assert sum(sizes) == 55 - total
        losses = frame_losses(sizes)
        signed_degree = [-aa] + [bb - b[i] - a[i] for i in range(3)]
        bad_sum_norm = 4 * total - sum(d * d for d in signed_degree)
        row = {"bad_count": total, "A": a, "B": b,
               "good_sizes": sizes, "bad_sum_squared_norm": bad_sum_norm,
               "frame_loss_count": len(losses),
               "excluded_by": ("five_class_frame" if not losses else
                               "singleton_six_frame" if total == 1 else None)}
        if len(losses) <= 12:
            row["frame_losses"] = losses
        if losses:
            row["frame_loss_coordinate_ranges"] = [
                [min(d[i] for d in losses), max(d[i] for d in losses)] for i in range(5)]
            row["frame_loss_total_range"] = [min(map(sum, losses)), max(map(sum, losses))]
        rows.append(row)
    singleton = []
    for sizes, losses, cross in [
        ([13, 10, 10, 11, 10], [1, 0, 0, 1, 0], [13, 0, 0, 11, 0]),
        ([12, 12, 11, 11, 8], [0, 0, 1, 1, 0], [0, 0, 11, 11, 0]),
        ([12, 12, 11, 11, 8], [0, 0, 1, 1, 1], [0, 0, 11, 11, 0]),
        ([12, 12, 11, 11, 8], [0, 0, 1, 1, 1], [0, 0, 11, 11, 4]),
    ]:
        matrix = centered_gram(sizes, losses, cross)
        det = determinant(matrix)
        assert det < 0
        singleton.append({"good_sizes": sizes, "frame_losses": losses,
                          "bad_frame_cross": cross, "determinant": str(det)})
    double_b_margin = sum(Fraction(n * n, n * (24 - n) - 8)
                          for n in [11, 13, 11, 11, 7]) - Fraction(13, 3)
    assert double_b_margin > 0
    report = {
        "scope": "Necessary root and centered-frame conditions only; no existence conclusion.",
        "edge_order": EDGES,
        "symmetry": "Permutations of vertices 1,2,3 fixing vertex 0.",
        "pattern_count": len(rows),
        "pattern_count_by_bad_count": {str(n): sum(row["bad_count"] == n for row in rows)
                                        for n in range(1, 5)},
        "five_frame_excluded_pattern_count": sum(not row["frame_loss_count"] for row in rows),
        "double_bad26_exclusion_margin": str(double_b_margin),
        "singleton_six_frame_certificate": singleton,
        "necessary_bad_count_after_six_frame": [2, 3, 4],
        "remaining_pattern_count": sum(row["excluded_by"] is None for row in rows),
        "patterns": rows,
    }
    output = Path(__file__).with_suffix(".json")
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "patterns"}, indent=2))


if __name__ == "__main__":
    main()
