"""Rebuild the final finite obstruction in arXiv:2206.04267v2, Section 3.

Run from the repository root with:
    UV_CACHE_DIR=/tmp/equiangular-uv-cache uv run --offline python \
        research/equiangular-lines-dimension-18/work/upper_last_spectrum.py

This script uses only the Python standard library.  Its mathematical input is
the independently auditable reduction from the putative 60-vertex graph with
spectrum {22^1, 2^42, (-6)^15, (-8)^2} to the following necessary conditions:

* Each of three 20-vertex parts induces five disjoint 4-cycles.
* A vertex outside a part selects an edge in three cycles and an opposite pair
  in the other two cycles.
* Nonadjacent vertices in another part have neighborhood vectors v, w with
  (v^T w, v^T X w) in {(4, 14), (5, 10), (6, 6)}, where X is 5C4.

Those parts have independent sets of size 10.  After fixing one vector u,
the other nine vectors would give a 9-clique in the compatibility graph.
The exact maximum found below is 7, ruling out the stated graph spectrum.
This calculation alone does not classify Seidel spectra or settle 59 lines.

Vertices of each 4-cycle are ordered cyclically as bits 0, 1, 2, 3, and
the five blocks occupy successively higher four-bit positions.  The ordering
of generated vectors is part of the checksum convention below.
"""

from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from time import perf_counter


EDGE_MASKS = (0b0011, 0b0110, 0b1100, 0b1001)
OPPOSITE_MASKS = (0b0101, 0b1010)
ALLOWED = {(4, 14), (5, 10), (6, 6)}


def build_neighborhoods():
    """Return the 2560 masks and their opposite-block complements.

    For every mask w, Xw equals 1 on the three edge blocks, and equals 2
    on the complement of w in its two opposite blocks.  Since v selects
    two vertices per block, v^T Xw = 6 + 2 popcount(v & opposite_complement).
    """
    vectors = []
    opposite_complements = []
    for edge_blocks in combinations(range(5), 3):
        choices = [
            EDGE_MASKS if k in edge_blocks else OPPOSITE_MASKS
            for k in range(5)
        ]
        for blocks in product(*choices):
            vectors.append(sum(block << (4 * k) for k, block in enumerate(blocks)))
            opposite_complements.append(
                sum(
                    (15 ^ block) << (4 * k)
                    for k, block in enumerate(blocks)
                    if k not in edge_blocks
                )
            )
    assert len(vectors) == len(set(vectors)) == 2560
    # Check the three single-vertex moments directly from cycle adjacency,
    # without using the optimized bilinear formula above.
    for vector in vectors:
        bits = [(vector >> i) & 1 for i in range(20)]
        x_vector = [
            bits[4 * block + (j - 1) % 4]
            + bits[4 * block + (j + 1) % 4]
            for block in range(5)
            for j in range(4)
        ]
        assert sum(bits) == 10
        assert sum(a * b for a, b in zip(bits, x_vector)) == 6
        assert sum(value * value for value in x_vector) == 28
    return vectors, opposite_complements


def build_compatibility_graph(vectors, opposite_complements):
    def compatible(i, j):
        alpha = (vectors[i] & vectors[j]).bit_count()
        beta = 6 + 2 * (vectors[i] & opposite_complements[j]).bit_count()
        assert beta == 6 + 2 * (
            vectors[j] & opposite_complements[i]
        ).bit_count()
        return (alpha, beta) in ALLOWED

    fixed_mask = sum(block << (4 * k) for k, block in enumerate((5, 5, 3, 3, 3)))
    fixed_index = vectors.index(fixed_mask)
    indices = [i for i in range(len(vectors)) if compatible(fixed_index, i)]
    adjacency = [0] * len(indices)
    for j in range(len(indices)):
        for i in range(j):
            if compatible(indices[i], indices[j]):
                adjacency[i] |= 1 << j
                adjacency[j] |= 1 << i
    return fixed_mask, [vectors[i] for i in indices], adjacency


def maximum_clique(adjacency):
    """Exact branch-and-bound search using only integer bitsets.

    Greedy color classes are independent sets, so their count is a valid
    clique upper bound.  The returned vertex ordering groups vertices by
    color.  During the reverse loop, current candidates form a prefix of
    that ordering, bounded by the stored color number.  Branching on a
    vertex intersects candidates with its neighborhood, then removes it
    before the next branch; this exhausts cliques without omitting a case.
    """
    best = []
    nodes = 0
    prunes = 0

    def color_order(candidates):
        ordering = []
        bounds = []
        color = 0
        while candidates:
            color += 1
            available = candidates
            while available:
                bit = available & -available
                vertex = bit.bit_length() - 1
                candidates ^= bit
                available ^= bit
                available &= ~adjacency[vertex]
                ordering.append(vertex)
                bounds.append(color)
        return ordering, bounds

    def expand(candidates, clique):
        nonlocal best, nodes, prunes
        nodes += 1
        ordering, bounds = color_order(candidates)
        for i in range(len(ordering) - 1, -1, -1):
            if len(clique) + bounds[i] <= len(best):
                prunes += 1
                return
            vertex = ordering[i]
            remaining = candidates & adjacency[vertex]
            if remaining:
                expand(remaining, clique + [vertex])
            elif len(clique) + 1 > len(best):
                best = clique + [vertex]
            candidates &= ~(1 << vertex)

    expand((1 << len(adjacency)) - 1, [])
    assert all((adjacency[i] >> j) & 1 for i, j in combinations(best, 2))
    return best, nodes, prunes


def main():
    start = perf_counter()
    vectors, opposite_complements = build_neighborhoods()
    fixed_mask, neighborhoods, adjacency = build_compatibility_graph(
        vectors, opposite_complements
    )
    edge_count = sum(row.bit_count() for row in adjacency) // 2
    degree_distribution = dict(sorted(Counter(row.bit_count() for row in adjacency).items()))
    # One line per vertex: decimal neighborhood mask, ':', hexadecimal
    # adjacency bitset; LF-terminated UTF-8, including the final LF.
    serialized = "\n".join(
        f"{mask}:{row:x}" for mask, row in zip(neighborhoods, adjacency)
    ) + "\n"
    digest = sha256(serialized.encode("utf-8")).hexdigest()
    assert fixed_mask == 209749
    assert len(neighborhoods) == 454
    assert edge_count == 18540
    assert degree_distribution == {36: 16, 60: 384, 164: 24, 292: 24, 420: 6}
    assert digest == "81200dcf216bbdafc4c5a87c88487cf0e6ab287b10f94ebdbea6b5a218dc73aa"
    clique, nodes, prunes = maximum_clique(adjacency)
    assert len(clique) == 7
    print(f"candidate_count = {len(vectors)}")
    print(f"fixed_mask = {fixed_mask}")
    print(f"vertex_count = {len(neighborhoods)}")
    print(f"edge_count = {edge_count}")
    print(f"degree_distribution = {degree_distribution}")
    print(f"graph_sha256 = {digest}")
    print(f"maximum_clique_size = {len(clique)}")
    print(f"clique_indices = {clique}")
    print(f"clique_masks = {[neighborhoods[i] for i in clique]}")
    print(f"search_nodes = {nodes}; color_prunes = {prunes}")
    print(f"elapsed_seconds = {perf_counter() - start:.3f}")


if __name__ == "__main__":
    main()
