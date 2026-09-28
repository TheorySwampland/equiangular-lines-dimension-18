#!/usr/bin/env python3
"""Independent reconstruction of the finite graph G_u in arXiv:2206.04267v2.

The paper proves that a class T induces 5 C_4 and that a fixed outside
vertex u has a 10-set U=N(u)cap T consisting of two opposite pairs in two
cycles and an edge in each of the other three cycles.  Up to an automorphism
of 5 C_4 we may use the concrete U below.  We enumerate the vectors v in
B_u by the four quadratic conditions in the paper, build G_u using its
pairwise compatibility rule, and compute the exact clique number with a
bitset branch-and-bound algorithm.

This script uses only Python's standard library (Python >=3.8).  Expected
output is 454 vertices, 18,540 edges, and clique number 7.
"""

from itertools import combinations
from collections import Counter

N_T = 20
ALLOWED = {(4, 14), (5, 10), (6, 6)}


def popcount(x):
    # ``int.bit_count`` is unavailable in the repository's system Python 3.9.
    return bin(x).count("1")


def make_5c4():
    adj = [0] * N_T
    for c in range(5):
        vs = [4 * c + i for i in range(4)]
        for i in range(4):
            a, b = vs[i], vs[(i + 1) % 4]
            adj[a] |= 1 << b
            adj[b] |= 1 << a
    return adj


ADJ = make_5c4()
A2 = [[popcount(ADJ[i] & ADJ[j]) for j in range(N_T)] for i in range(N_T)]


def edge_count(mask):
    return sum(popcount(ADJ[i] & mask) for i in range(N_T) if mask >> i & 1) // 2


def q_a2(mask):
    ii = [i for i in range(N_T) if mask >> i & 1]
    return sum(A2[i][j] for i in ii for j in ii)


def overlap(a, b):
    return popcount(a & b)


def cross_a(a, b):
    return sum(popcount(ADJ[i] & b) for i in range(N_T) if a >> i & 1)


# Two opposite vertices in cycles 0,1; one edge in cycles 2,3,4.
U_SET = {0, 2, 4, 6, 8, 9, 12, 13, 16, 17}
U = sum(1 << i for i in U_SET)


def enumerate_Bu():
    out = []
    for comb in combinations(range(N_T), 10):
        v = sum(1 << i for i in comb)
        if edge_count(v) != 3 or q_a2(v) != 28:
            continue
        if (overlap(v, U), cross_a(U, v)) not in ALLOWED:
            continue
        out.append(v)
    return out


def make_G(vertices):
    n = len(vertices)
    g = [0] * n
    for i in range(n):
        for j in range(i + 1, n):
            if (overlap(vertices[i], vertices[j]), cross_a(vertices[i], vertices[j])) in ALLOWED:
                g[i] |= 1 << j
                g[j] |= 1 << i
    return g


def max_clique(g):
    """Tomita-style greedy coloring bound, using integer bitsets."""
    n = len(g)
    all_vertices = (1 << n) - 1
    best = []
    nodes = 0

    def color_sort(p):
        order, bounds = [], []
        rem, color = p, 0
        while rem:
            color += 1
            avail = rem
            while avail:
                bit = avail & -avail
                v = bit.bit_length() - 1
                order.append(v)
                bounds.append(color)
                rem &= ~bit
                avail &= ~bit
                avail &= ~g[v]
        return order, bounds

    def expand(current, p):
        nonlocal best, nodes
        nodes += 1
        if not p:
            if len(current) > len(best):
                best = current[:]
            return
        order, bounds = color_sort(p)
        for k in range(len(order) - 1, -1, -1):
            if len(current) + bounds[k] <= len(best):
                return
            v = order[k]
            bit = 1 << v
            if not p & bit:
                continue
            expand(current + [v], p & g[v])
            p &= ~bit

    expand([], all_vertices)
    return len(best), nodes


def main():
    vertices = enumerate_Bu()
    print("vertices", len(vertices))
    print("fixed U satisfies moments", edge_count(U) == 3 and q_a2(U) == 28)
    print("pair distribution", Counter((overlap(v, U), cross_a(U, v)) for v in vertices))
    g = make_G(vertices)
    print("edges", sum(popcount(row) for row in g) // 2)
    omega, searched = max_clique(g)
    print("clique_number", omega)
    print("search_nodes", searched)


if __name__ == "__main__":
    main()
