"""Find and exactly verify signed Gram isometries for exceptional Latin cores.

Only the Python standard library is used. Each Gram entry is stored multiplied
by 12, obtained as the dot product of two length-36 sign vectors.
"""

from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json


def scaled_gram(data):
    signs = [row["sign"] for row in data["feasible_projection"]]
    assert len(signs) == 84
    assert all(len(row) == 36 and set(row) <= {-1, 1} for row in signs)
    assert len({tuple(row) for row in signs}) == 84
    assert all(row[0] == 1 for row in signs)
    return [[sum(a * b for a, b in zip(x, y)) for y in signs] for x in signs]


def absolute_signature(row):
    return tuple(sorted(Counter(abs(x) for x in row).items()))


def find_isometry(source, target):
    """Constraint propagation over signed target indices, followed by MRV search."""
    n = len(source)
    target_type = defaultdict(int)
    for j in range(n):
        target_type[absolute_signature(target[j])] |= 3 << (2 * j)
    domains = [target_type[absolute_signature(row)] for row in source]
    neighbor = []
    for j in range(n):
        for sign in (1, -1):
            by_inner = defaultdict(int)
            for k in range(n):
                for other_sign in (1, -1):
                    oriented_k = 2 * k + (other_sign == -1)
                    by_inner[sign * other_sign * target[j][k]] |= 1 << oriented_k
            neighbor.append(by_inner)
    mapping = [-1] * n
    nodes = 0

    def search(remaining, candidate):
        nonlocal nodes
        nodes += 1
        if not remaining:
            return True
        i = min(remaining, key=lambda k: candidate[k].bit_count())
        available = candidate[i]
        if not available:
            return False
        rest = remaining - {i}
        while available:
            bit = available & -available
            available ^= bit
            v = bit.bit_length() - 1
            updated = candidate.copy()
            feasible = True
            for k in rest:
                updated[k] &= neighbor[v][source[i][k]]
                if not updated[k]:
                    feasible = False
                    break
            if feasible:
                mapping[i] = v
                if search(rest, updated):
                    return True
                mapping[i] = -1
        return False

    # Global sign reversal permits fixing the orientation of one source image.
    anchor = max(range(n), key=lambda i: sum(x != 0 for x in source[i]))
    domains[anchor] &= sum(1 << (2 * j) for j in range(n))
    assert search(set(range(n)), domains), "The two signed projection systems are not isometric"
    permutation = [v // 2 for v in mapping]
    orientation = [1 if v % 2 == 0 else -1 for v in mapping]
    assert sorted(permutation) == list(range(n))
    assert all(source[i][j] == orientation[i] * orientation[j] *
               target[permutation[i]][permutation[j]] for i in range(n) for j in range(n))
    return {"target_projection_index": permutation, "orientation": orientation,
            "checked_gram_entries": n * n, "search_nodes": nodes}


def main():
    here = Path(__file__).parent
    source_path = here / "latin_projection.json"
    target_path = here / "extension_36.json"
    sources = json.loads(source_path.read_text())["class"]
    target = scaled_gram(json.loads(target_path.read_text()))
    result = []
    for row in sources:
        if row["id"] in (0, 1):
            witness = find_isometry(scaled_gram(row), target)
            witness.update({"source_latin_class": row["id"], "target": "cyclic"})
            result.append(witness)
            print(f'class {row["id"]}: verified all {witness["checked_gram_entries"]} Gram entries; '
                  f'{witness["search_nodes"]} search nodes', flush=True)
    certificate = {"gram_scale": 12, "source_file": source_path.name,
                   "target_file": target_path.name,
                   "source_sha256": hashlib.sha256(source_path.read_bytes()).hexdigest(),
                   "target_sha256": hashlib.sha256(target_path.read_bytes()).hexdigest(),
                   "isometry": result}
    (here / "latin_projection_isometry.json").write_text(json.dumps(certificate, indent=2) + "\n")


if __name__ == "__main__":
    main()
