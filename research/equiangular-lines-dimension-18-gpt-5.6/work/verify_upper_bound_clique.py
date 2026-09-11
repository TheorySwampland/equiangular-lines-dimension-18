#!/usr/bin/env python3
"""Exact reconstruction of the final 5C4 auxiliary graph in arXiv:2206.04267v2.

The calculation is deliberately stdlib-only and uses integer bit masks.  It
builds five disjoint 4-cycles, enumerates the admissible 10-subsets B_u, then
computes the exact maximum clique number of G_u by branch-and-bound with a
greedy coloring upper bound.
"""

from __future__ import annotations

from itertools import combinations


def popcount(value: int) -> int:
    """Python 3.9-compatible population count."""

    return bin(value).count("1")


PAIR_TYPES = {(4, 14), (5, 10), (6, 6)}


def build_cycle_adjacency() -> list[int]:
    neighbors = [0] * 20
    for block in range(5):
        for offset in range(4):
            vertex = 4 * block + offset
            left = 4 * block + (offset - 1) % 4
            right = 4 * block + (offset + 1) % 4
            neighbors[vertex] = (1 << left) | (1 << right)
    return neighbors


def bilinear_a(mask_left: int, mask_right: int, neighbors: list[int]) -> int:
    total = 0
    remaining = mask_left
    while remaining:
        bit = remaining & -remaining
        vertex = bit.bit_length() - 1
        remaining ^= bit
        total += popcount(neighbors[vertex] & mask_right)
    return total


def bilinear_a2(mask_left: int, mask_right: int, a2: list[list[int]]) -> int:
    total = 0
    remaining_left = mask_left
    while remaining_left:
        bit_left = remaining_left & -remaining_left
        left = bit_left.bit_length() - 1
        remaining_left ^= bit_left
        remaining_right = mask_right
        while remaining_right:
            bit_right = remaining_right & -remaining_right
            right = bit_right.bit_length() - 1
            remaining_right ^= bit_right
            total += a2[left][right]
    return total


def coloring_order(candidates: int, graph: list[int]) -> tuple[list[int], list[int]]:
    """Return vertices and greedy color upper bounds for a candidate mask."""

    order: list[int] = []
    colors: list[int] = []
    remaining = candidates
    color = 0
    while remaining:
        color += 1
        available = remaining
        while available:
            bit = available & -available
            vertex = bit.bit_length() - 1
            available ^= bit
            order.append(vertex)
            colors.append(color)
            remaining ^= bit
            available &= ~graph[vertex]
    return order, colors


def maximum_clique(graph: list[int]) -> tuple[int, int]:
    best: list[int] = []
    nodes = 0

    def expand(candidates: int, clique: list[int]) -> None:
        nonlocal best, nodes
        nodes += 1
        order, colors = coloring_order(candidates, graph)
        for index in range(len(order) - 1, -1, -1):
            if len(clique) + colors[index] <= len(best):
                return
            vertex = order[index]
            bit = 1 << vertex
            if candidates & bit:
                next_candidates = candidates & graph[vertex]
                if not next_candidates:
                    if len(clique) + 1 > len(best):
                        best = clique + [vertex]
                else:
                    expand(next_candidates, clique + [vertex])
                candidates &= ~bit

    expand((1 << len(graph)) - 1, [])
    return len(best), nodes


def main() -> None:
    neighbors = build_cycle_adjacency()
    a2 = [[popcount(neighbors[i] & neighbors[j]) for j in range(20)] for i in range(20)]

    # Two opposite vertices on cycles 0,1; one adjacent pair on cycles 2,3,4.
    u = 0
    for block in (0, 1):
        u |= (1 << (4 * block)) | (1 << (4 * block + 2))
    for block in (2, 3, 4):
        u |= (1 << (4 * block)) | (1 << (4 * block + 1))

    admissible: list[int] = []
    type_counts: dict[tuple[int, int], int] = {}
    for subset in combinations(range(20), 10):
        mask = sum(1 << vertex for vertex in subset)
        if bilinear_a(mask, mask, neighbors) != 6:
            continue
        if bilinear_a2(mask, mask, a2) != 28:
            continue
        pair = (popcount(u & mask), bilinear_a(u, mask, neighbors))
        if pair not in PAIR_TYPES:
            continue
        admissible.append(mask)
        type_counts[pair] = type_counts.get(pair, 0) + 1

    graph = [0] * len(admissible)
    edge_types: dict[tuple[int, int], int] = {}
    for right, mask_right in enumerate(admissible):
        for left in range(right):
            pair = (popcount(mask_right & admissible[left]), bilinear_a(mask_right, admissible[left], neighbors))
            if pair in PAIR_TYPES:
                graph[right] |= 1 << left
                graph[left] |= 1 << right
                edge_types[pair] = edge_types.get(pair, 0) + 1

    clique, search_nodes = maximum_clique(graph)
    edges = sum(popcount(row) for row in graph) // 2
    degrees = [popcount(row) for row in graph]

    print(f"vertices={len(admissible)}")
    print(f"vertex_types={type_counts}")
    print(f"edges={edges}")
    print(f"edge_types={edge_types}")
    print(f"degree_range=({min(degrees)},{max(degrees)})")
    print(f"clique_number={clique}")
    print(f"search_nodes={search_nodes}")

    assert len(admissible) == 454
    assert edges == 18_540
    assert clique == 7


if __name__ == "__main__":
    main()
