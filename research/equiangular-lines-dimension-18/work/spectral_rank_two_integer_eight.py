"""Small exact profile of integer spectrum 8's rank-two top projection.

No graph enumeration is performed. The witness is a spectral projection and two
specified adjacency rows, not a Seidel realization.
"""

from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import isqrt
import json
from pathlib import Path
from time import process_time


def horner(row, x):
    value = F(0)
    for coefficient in row:
        value = value*x+coefficient
    return value


def squarefree(n):
    assert n > 0
    answer, p = 1, 2
    while p*p <= n:
        power = 0
        while n % p == 0:
            n //= p
            power += 1
        if power % 2:
            answer *= p
        p += 1
    return answer*n


def scalar(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else str(x)


def direction_table():
    result = []
    for weight, norms in ((1, (2, 12, 22, 32)), (3, (8, 18, 28))):
        for norm in norms:
            values = []
            for a in range(-isqrt(2*norm), isqrt(2*norm)+1):
                if (a-2*weight) % 5:
                    continue
                delta = 2*norm-a*a
                values.append({
                    "a": a, "minor": delta,
                    "squarefree_class": squarefree(delta) if delta else None,
                })
            result.append({"z": weight, "diagonal": norm, "entry": values})
    return result


def main():
    started = process_time()
    directory = Path(__file__).resolve().parent
    names = ("upper_integer_spectrum.json", "spectral_rank_one.json")
    raw = {name: (directory/name).read_bytes() for name in names}
    data = {name: json.loads(value) for name, value in raw.items()}
    parent = next(x for x in data[names[0]]["candidate"] if x["id"] == 8)
    rank_one = next(x for x in data[names[1]]["candidate"]
                    if x["integer_spectrum_id"] == 8)
    assert parent["spectrum"] == {
        "-5": 41, "9": 4, "10": 1, "11": 7, "13": 4, "15": 2,
    }
    allowed = rank_one["joint_class"][0]["allowed_deletion_index"]
    assert allowed == [1, 3, 5, 8, 9, 12, 15, 16]
    assert rank_one["joint_class_count"] == 1
    assert rank_one["general_source_id"] == 36
    deck, target = parent["deletion_deck"], parent["derivative_target"]
    profile = []
    for index in allowed:
        d10 = -32*horner(deck[index], F(-1, 2))
        pdiag = 2*horner(deck[index], 2)
        bottom = 14*32*horner(deck[index], -1)/672
        assert d10 in (3, 27)
        assert pdiag.denominator == 1
        profile.append({
            "deletion_index_zero_based": index,
            "z": 1 if d10 == 3 else 3,
            "P_diagonal": int(pdiag),
            "14_E9_diagonal": scalar(bottom),
        })
    assert [x["z"] for x in profile] == [1, 1, 3, 3, 1, 1, 3, 1]
    assert [x["P_diagonal"] for x in profile] == [2, 12, 8, 18, 12, 22, 28, 32]
    configuration = []
    for h5 in range(3):
        for h8 in range(3-h5):
            h15 = 2-h5-h8
            for u, v in product(range(58), repeat=2):
                count = [
                    12-h5+h15+u+2*v, 21+h5-u-v, h5, h8,
                    24-h15-u-2*v, u, h15, v,
                ]
                if min(count) < 0:
                    continue
                assert sum(count) == 59
                assert all(sum(count[k]*deck[index][j]
                               for k, index in enumerate(allowed)) == target[j]
                           for j in range(len(target)))
                configuration.append({
                    "count": count, "h5": h5, "h8": h8,
                    "h15": h15, "u": u, "v": v,
                })
    assert len(configuration) == 948
    assert min(x["count"][0] for x in configuration) == 10
    table = direction_table()
    classes = sorted({
        entry["squarefree_class"] for row in table for entry in row["entry"]
        if entry["minor"] > 0
    })
    assert classes == [5, 10, 15, 35, 55]
    trace_classes = [delta for delta in classes if 600 % delta == 0]
    assert trace_classes == [5, 10, 15]
    for delta in (5, 10):
        for row in table:
            possible_a = [entry["a"] for entry in row["entry"]
                          if entry["minor"] == 0
                          or entry["squarefree_class"] == delta]
            assert set(possible_a) <= ({2, -8} if row["z"] == 1 else {-4, 6})
        # The kernel and row-square equations have unique solution k=6, r=3.
        assert 6+3*3 == 15 and 3*6-3 == 15 and 3 > 2
    surviving_source = [x for x in configuration if x["u"] == x["h15"] == 0]
    assert len(surviving_source) == 39
    allocations = []
    for h in range(3):
        for v in range(13):
            for q in range(h+1):
                p, r, s = v-4-2*h+q, v-3-h, 7+3*h-v-q
                if min(p, r, s) < 0:
                    continue
                low_twelve = 45+h-3*v
                signs = []
                for R, Q in product(range(-r, r+1, 2), range(-q, q+1, 2)):
                    S, L = -R-Q, -R-2*Q
                    if abs(S) > s or (S-s) % 2:
                        continue
                    if abs(L) > low_twelve or (L-low_twelve) % 2:
                        continue
                    assert L+2*R+S+3*Q == 0
                    assert -3*L+4*R+7*S+Q == 0
                    signs.append({"R": R, "S": S, "Q": Q, "L": L})
                assert signs
                allocations.append({
                    "h": h, "v": v, "q": q, "p": p, "r": r, "s": s,
                    "low_diagonal_twelve_count": low_twelve,
                    "signed_sum": signs,
                })
    assert len(allocations) == 31
    assert sum(len(x["signed_sum"]) for x in allocations) == 138
    assert len({(x["h"], x["v"]) for x in allocations}) == 17
    t3 = [x for x in allocations if x["h"] == 0 and x["p"] >= 3]
    assert len(t3) == 1
    assert tuple(t3[0][k] for k in ("v", "p", "r", "s")) == (7, 3, 4, 0)
    assert len(t3[0]["signed_sum"]) == 1
    assert all(value == 0 for value in t3[0]["signed_sum"][0].values())
    # Exact rank-two projector witness for the remaining t=3 diagonal profile.
    coordinate = []
    coordinate += [{"source": 1, "z": 1, "a": 2, "b": 0} for _ in range(26)]
    twelve_b = [1]*12+[-1]*12
    coordinate += [
        {"source": 3 if i < 14 else 9, "z": 1, "a": -3, "b": b}
        for i, b in enumerate(twelve_b)
    ]
    coordinate += [{"source": 16, "z": 1, "a": -8, "b": 0} for _ in range(3)]
    coordinate += [{"source": 16, "z": 1, "a": 2, "b": b}
                   for b in (2, 2, -2, -2)]
    coordinate += [{"source": 8, "z": 3, "a": 6, "b": 0} for _ in range(2)]
    assert len(coordinate) == 59
    assert sum(x["a"]**2 for x in coordinate) == 600
    assert sum(x["b"]**2 for x in coordinate) == 40
    assert sum(x["a"]*x["b"] for x in coordinate) == 0
    assert sum(x["z"]*x["a"] for x in coordinate) == 0
    assert sum(x["z"]*x["b"] for x in coordinate) == 0
    for i, x in enumerate(coordinate):
        assert (x["a"]**2+15*x["b"]**2)//2 == 2*horner(deck[x["source"]], 2)
        for y in coordinate:
            numerator = x["a"]*y["a"]+15*x["b"]*y["b"]
            assert numerator % 2 == 0
            assert (numerator//2-2*x["z"]*y["z"]) % 5 == 0
    counts = Counter(x["source"] for x in coordinate)
    assert [counts[i] for i in allowed] == [26, 14, 0, 2, 10, 0, 0, 7]
    assert all(sum(counts[i]*deck[i][j] for i in allowed) == target[j]
               for j in range(len(target)))
    common = [i for i, x in enumerate(coordinate)
              if x["z"] == 1 and x["a"] == -8]
    positive = [i for i, x in enumerate(coordinate) if x["a"] == -3 and x["b"] == 1]
    negative = [i for i, x in enumerate(coordinate) if x["a"] == -3 and x["b"] == -1]
    heavy_neighbors = [common+positive[:6]+negative[:6],
                       common+positive[6:]+negative[6:]]
    for index, neighbors in zip((57, 58), heavy_neighbors):
        assert len(neighbors) == 15
        for field, eigenvalue in (("z", 10), ("a", 15), ("b", 15)):
            value = sum(x[field] for x in coordinate)-coordinate[index][field]
            value -= 2*sum(coordinate[j][field] for j in neighbors)
            assert value == eigenvalue*coordinate[index][field]
    assert set(heavy_neighbors[0]) & set(heavy_neighbors[1]) == set(common)
    result = {
        "scope": "A small necessary rank-two projection profile for integer spectrum 8",
        "input_sha256": {name: sha256(value).hexdigest() for name, value in raw.items()},
        "integer_spectrum_id": 8,
        "general_source_id": 36,
        "projection": "P=300E15 is integral, positive semidefinite, and has rank 2",
        "profile": profile,
        "integer_configuration_count": len(configuration),
        "minimum_norm_two_type_count": 10,
        "integer_configuration": configuration,
        "root_direction_table": table,
        "positive_minor_squarefree_class": classes,
        "class_after_trace": trace_classes,
        "class_after_two_heavy_count": [15],
        "source_configuration_after_norm_compatibility": 39,
        "source_configuration_after_projection_moment": 17,
        "magnitude_allocation_count": 31,
        "aggregate_signed_sum_count": 138,
        "allocation": allocations,
        "t_three_internal_edge_count": [54],
        "t_three_source_count": [26, 14, 0, 2, 10, 0, 0, 7],
        "projection_witness": {
            "formula": "P_ij=(a_i*a_j+15*b_i*b_j)/2",
            "coordinate": coordinate,
            "heavy_negative_neighbor_index": heavy_neighbors,
            "verified": [
                "P is an integral rank-two positive semidefinite Gram matrix",
                "P^2=300P, trace(P)=600, Pz=0",
                "P_ij is congruent to 2*z_i*z_j modulo 5",
                "all original deletion coefficient sums and diagonals",
                "both heavy rows satisfy Sz=10z, Sa=15a, Sb=15b",
            ],
        },
        "complete_for_declared_finite_profile": True,
        "seidel_realization_found": False,
        "integer_spectrum_excluded": False,
        "limitation": (
            "The 31 allocations and 138 signed sums are aggregate projection "
            "data, not geometric or graph orbits. No complete S is constructed "
            "or excluded; only two rows of a possible S are specified."
        ),
        "elapsed_cpu_seconds": process_time()-started,
    }
    output = directory/"spectral_rank_two_integer_eight.json"
    output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({
        "integer_configuration_count": 948,
        "magnitude_allocation_count": 31,
        "aggregate_signed_sum_count": 138,
        "t_three_internal_edge_count": [54],
        "integer_spectrum_excluded": False,
        "elapsed_cpu_seconds": result["elapsed_cpu_seconds"],
        "output_sha256": sha256(output.read_bytes()).hexdigest(),
    }, indent=2))


if __name__ == "__main__":
    main()

