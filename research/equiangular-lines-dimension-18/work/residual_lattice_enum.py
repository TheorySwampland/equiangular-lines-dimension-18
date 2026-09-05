"""Exact norm-6 shell enumeration for even integral lattices of rank at most 3.

uv run --no-project <this-file> [--output <json-file>]

Only the standard library is used. An anchor consists of independent norm-6
vectors. Every additional norm-6 vector in their dual lattice is represented
by its integral inner products with the anchor. Compatibility means that two
such vectors have integral inner product. Antipodal pairs are identified.
"""

import argparse
from collections import Counter
from itertools import combinations, permutations, product
import json
from math import gcd
from pathlib import Path


def determinant(h):
    return (h[0][0] * (h[1][1] * h[2][2] - h[1][2] * h[2][1])
            - h[0][1] * (h[1][0] * h[2][2] - h[1][2] * h[2][0])
            + h[0][2] * (h[1][0] * h[2][1] - h[1][1] * h[2][0]))


def adjugate(h):
    a, b, c = h[0]
    _, d, e = h[1]
    _, _, f = h[2]
    return [[d*f-e*e, c*e-b*f, b*e-c*d],
            [c*e-b*f, a*f-c*c, b*c-a*e],
            [b*e-c*d, b*c-a*e, a*d-b*b]]


def canonical_anchor(h):
    return min(tuple(sign[i] * sign[j] * h[p[i]][p[j]]
                     for i, j in ((0, 1), (0, 2), (1, 2)))
               for p in permutations(range(3))
               for sign in ((1, s, t) for s, t in product((-1, 1), repeat=2)))


def positive_representative(t):
    return next((x for x in t if x), 0) > 0


def maximal_cliques(adjacency):
    """Bron--Kerbosch with pivoting; outputs every maximal clique exactly once."""
    def visit(chosen, possible, excluded):
        if not possible and not excluded:
            yield chosen
            return
        union = possible | excluded
        pivot = max((i for i in range(len(adjacency)) if union >> i & 1),
                    key=lambda i: (possible & adjacency[i]).bit_count())
        branch = possible & ~adjacency[pivot]
        while branch:
            bit = branch & -branch
            branch ^= bit
            i = bit.bit_length() - 1
            yield from visit(chosen + [i], possible & adjacency[i], excluded & adjacency[i])
            possible ^= bit
            excluded |= bit
    yield from visit([], (1 << len(adjacency)) - 1, 0)


def analyze_anchor(off_diagonal):
    a, b, c = off_diagonal
    h = [[6, a, b], [a, 6, c], [b, c, 6]]
    det = determinant(h)
    adj = adjugate(h)
    candidates = []
    covectors = []
    for t in product(range(-6, 7), repeat=3):
        if not positive_representative(t):
            continue
        adj_t = tuple(sum(adj[i][j] * t[j] for j in range(3)) for i in range(3))
        if sum(t[i] * adj_t[i] for i in range(3)) == 6 * det:
            candidates.append(t)
            covectors.append(adj_t)
    n = len(candidates)
    adjacency = [0] * n
    for i, j in combinations(range(n), 2):
        if sum(candidates[i][k] * covectors[j][k] for k in range(3)) % det == 0:
            adjacency[i] |= 1 << j
            adjacency[j] |= 1 << i
    clique_size = Counter()
    max_size = 0
    max_cliques = []
    all_cliques = []
    for clique in maximal_cliques(adjacency):
        all_cliques.append(sorted(clique))
        clique_size[len(clique)] += 1
        if len(clique) > max_size:
            max_size, max_cliques = len(clique), []
        if len(clique) == max_size:
            max_cliques.append(sorted(clique))
    complete = []
    for clique in all_cliques:
        divisor = 0
        for triple in combinations(clique, 3):
            divisor = gcd(divisor, determinant([candidates[i] for i in triple]))
        # The rows of t generate H times the coordinate lattice. Its index in
        # Z^3 is the gcd of the rank-3 minors, so det(L)=divisor^2/det(H).
        assert divisor * divisor % det == 0
        gram = [[sum(candidates[i][k] * covectors[j][k] for k in range(3)) // det
                 for j in clique] for i in clique]
        complete.append({"line_index": clique, "lattice_determinant": divisor * divisor // det,
                         "gram": gram})
    return {"anchor": h, "anchor_determinant": det, "candidate_line": candidates,
            "maximal_clique_size_count": dict(sorted(clique_size.items())),
            "maximum_line_count": max_size, "maximal_clique": complete}


def signed_isometry(g, h):
    """Return an explicitly checkable signed permutation, or None."""
    if len(g) != len(h):
        return None
    n = len(g)
    signatures = [sorted(map(abs, row)) for row in h]
    options = [[j for j in range(n) if sorted(map(abs, row)) == signatures[j]] for row in g]
    mapping = [-1] * n
    signs = [0] * n
    def visit(left, unused):
        if not left:
            return {"permutation": mapping[:], "sign": signs[:]}
        i = min(left, key=lambda i: sum(j in unused for j in options[i]))
        for j in options[i]:
            if j not in unused:
                continue
            for sign in ((1,) if len(left) == n else (-1, 1)):
                if all(mapping[k] < 0 or g[i][k] == sign * signs[k] * h[j][mapping[k]] for k in range(n)):
                    mapping[i], signs[i] = j, sign
                    result = visit(left - {i}, unused - {j})
                    if result is not None:
                        return result
                    mapping[i], signs[i] = -1, 0
        return None
    result = visit(set(range(n)), set(range(n)))
    if result is not None:
        p, s = result["permutation"], result["sign"]
        assert sorted(p) == list(range(n))
        assert all(g[i][j] == s[i]*s[j]*h[p[i]][p[j]] for i in range(n) for j in range(n))
    return result


def classify_large_shell(result):
    classes = []
    for anchor_index, anchor in enumerate(result["rank_three"]):
        for clique_index, clique in enumerate(anchor["maximal_clique"]):
            if len(clique["line_index"]) < 6:
                continue
            for entry in classes:
                certificate = signed_isometry(clique["gram"], entry["gram"])
                if certificate is not None:
                    break
            else:
                entry = {"gram": clique["gram"], "lattice_determinant": clique["lattice_determinant"], "member": []}
                classes.append(entry)
                certificate = signed_isometry(clique["gram"], entry["gram"])
            assert clique["lattice_determinant"] == entry["lattice_determinant"]
            entry["member"].append({"anchor_index": anchor_index, "clique_index": clique_index,
                                     "isometry_to_representative": certificate})
    return classes


def analyze_rank_two():
    result = []
    for a in range(6):
        det = 36 - a*a
        candidates = []
        for t in product(range(-6, 7), repeat=2):
            if positive_representative(t) and 6*t[0]*t[0] - 2*a*t[0]*t[1] + 6*t[1]*t[1] == 6*det:
                candidates.append(t)
        adjacency = [0] * len(candidates)
        for i, j in combinations(range(len(candidates)), 2):
            t, u = candidates[i], candidates[j]
            if (6*t[0]*u[0] - a*(t[0]*u[1]+t[1]*u[0]) + 6*t[1]*u[1]) % det == 0:
                adjacency[i] |= 1 << j
                adjacency[j] |= 1 << i
        result.append({"off_diagonal": a, "candidate_line": candidates,
                       "maximum_line_count": max(map(len, maximal_cliques(adjacency)))})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    anchors = set()
    raw = 0
    for a, b, c in product(range(-5, 6), repeat=3):
        h = [[6, a, b], [a, 6, c], [b, c, 6]]
        if determinant(h) > 0:
            raw += 1
            anchors.add(canonical_anchor(h))
    result = {"raw_positive_definite_anchor_count": raw,
              "canonical_anchor_count": len(anchors),
              "rank_two": analyze_rank_two(),
              "rank_three": [analyze_anchor(a) for a in sorted(anchors)]}
    result["maximum_line_count"] = max(x["maximum_line_count"] for x in result["rank_three"])
    result["large_shell_isometry_class"] = classify_large_shell(result)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"raw_anchor": raw, "canonical_anchor": len(anchors),
                      "maximum_line_count": result["maximum_line_count"],
                      "rank_three_maximum_count": dict(sorted(Counter(x["maximum_line_count"] for x in result["rank_three"]).items())),
                      "large_shell_class": [{"direction_count": len(x["gram"]), "lattice_determinant": x["lattice_determinant"],
                                             "member_count": len(x["member"])} for x in result["large_shell_isometry_class"]],
                      "maximum_lattice_determinant": dict(sorted(Counter(y["lattice_determinant"]
                          for x in result["rank_three"] if x["maximum_line_count"] == result["maximum_line_count"]
                          for y in x["maximal_clique"] if len(y["line_index"]) == result["maximum_line_count"]).items()))}, indent=2))


if __name__ == "__main__":
    main()
