"""Exact two-heavy spectral blocks for integer spectrum 8.

This checks a ten-case coordinate table and intersects it with an inherited
138-entry aggregate profile. No Seidel graphs or ordinary adjacency rows are
enumerated. The accompanying proof supplies the geometric dependencies.
"""

from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations_with_replacement
import json
from pathlib import Path
from time import process_time


def horner(coefficient, value):
    result = F(0)
    for item in coefficient:
        result = result*value+item
    return result


def main():
    started = process_time()
    directory = Path(__file__).resolve().parent
    names = (
        "upper_integer_spectrum.json", "spectral_rank_one.json",
        "spectral_rank_two_integer_eight.json",
        "spectral_rank_two_integer_eight.md",
        "spectral_rank_one_two_core_audit.md",
        "spectral_rank_two_eight_row.json", "spectral_rank_two_eight_row.md",
    )
    raw = {name: (directory/name).read_bytes() for name in names}
    original = json.loads(raw[names[0]])
    rank_one = json.loads(raw[names[1]])
    previous = json.loads(raw[names[2]])
    three_neighbor = json.loads(raw[names[5]])
    parent = next(row for row in original["candidate"] if row["id"] == 8)
    joint = next(row for row in rank_one["candidate"]
                 if row["integer_spectrum_id"] == 8)
    assert parent["spectrum"] == {
        "-5": 41, "9": 4, "10": 1, "11": 7, "13": 4, "15": 2,
    }
    assert joint["general_source_id"] == 36 and joint["joint_class_count"] == 1
    assert three_neighbor["t_three_branch_excluded"]
    assert not three_neighbor["integer_spectrum_excluded"]
    assert three_neighbor["remaining_common_neighbor_count"] == [0, 1, 2]
    deck = parent["deletion_deck"]
    spectral_diagonal = {}
    for index in (5, 8):
        top = 2*horner(deck[index], 2)/15
        bottom = F(2, 3)*horner(deck[index], -1)
        residual_trace = F(16, 5)-top-bottom
        residual_moment = F(56)-20*top-14*bottom
        g18 = (residual_moment-16*residual_trace)/2
        g16 = residual_trace-g18
        spectral_diagonal[index] = {14: bottom, 16: g16, 18: g18, 20: top}
    assert spectral_diagonal == {
        5: {14: F(2, 3), 16: F(0), 18: F(2), 20: F(8, 15)},
        8: {14: F(0), 16: F(2), 18: F(0), 20: F(6, 5)},
    }

    def block_test(left, right, t):
        # Tuples are (original source index, a coordinate, b coordinate).
        p = F(left[1]*right[1]+15*left[2]*right[2], 2)
        off = {20: p/15}
        active = []
        for eigenvalue in (14, 16, 18):
            if spectral_diagonal[left[0]][eigenvalue] == 0 or \
                    spectral_diagonal[right[0]][eigenvalue] == 0:
                off[eigenvalue] = F(0)
            else:
                active.append(eigenvalue)
        trace = F(-4, 5)-off[20]
        moment = 4*t-20-20*off[20]
        if len(active) == 2:
            lo, hi = active
            off[lo] = (hi*trace-moment)/(hi-lo)
            off[hi] = trace-off[lo]
        elif len(active) == 1:
            off[active[0]] = trace
        else:
            assert not active
        consistent = sum(off.values()) == F(-4, 5)
        consistent &= sum(eigenvalue*value for eigenvalue, value in off.items()) == 4*t-20
        determinant = {
            eigenvalue: spectral_diagonal[left[0]][eigenvalue]
            *spectral_diagonal[right[0]][eigenvalue]-off[eigenvalue]**2
            for eigenvalue in (14, 16, 18, 20)
        }
        feasible = consistent and min(determinant.values()) >= 0
        return {
            "t": t, "P_uv": int(p), "moment_consistent": bool(consistent),
            "spectral_Gram_off_diagonal": {str(k): str(v) for k, v in sorted(off.items())},
            "spectral_Gram_determinant": {str(k): str(v) for k, v in determinant.items()},
            "two_heavy_principal_blocks_positive_semidefinite": bool(feasible),
        }

    direction = [(5, -4, 0), (5, 1, -1), (5, 1, 1), (8, 6, 0)]
    pair_table = []
    allowed_by_source_and_inner = {}
    for left, right in combinations_with_replacement(direction, 2):
        table = [block_test(left, right, t) for t in range(4)]
        allowed = [row["t"] for row in table
                   if row["two_heavy_principal_blocks_positive_semidefinite"]]
        key = (left[0], right[0], table[0]["P_uv"])
        if key in allowed_by_source_and_inner:
            assert allowed_by_source_and_inner[key] == allowed
        allowed_by_source_and_inner[key] = allowed
        pair_table.append({
            "left": list(left), "right": list(right),
            "allowed_t_before_previous_t3_exclusion": allowed,
            "allowed_t_after_previous_t3_exclusion": [t for t in allowed if t != 3],
            "test": table,
        })
    assert len(pair_table) == 10
    assert allowed_by_source_and_inner == {
        (5, 5, 8): [1, 2], (5, 5, -2): [1, 2], (5, 5, -7): [1],
        (5, 8, -12): [1], (5, 8, 3): [], (8, 8, 18): [3],
    }
    assert all(0 not in row["allowed_t_before_previous_t3_exclusion"]
               for row in pair_table)
    assert len(previous["allocation"]) == 31
    assert sum(len(row["signed_sum"]) for row in previous["allocation"]) == 138
    intersection = []
    for index, allocation in enumerate(previous["allocation"]):
        h, q = allocation["h"], allocation["q"]
        for signs in allocation["signed_sum"]:
            Q = signs["Q"]
            assert abs(Q) <= q and (q+Q) % 2 == 0
            plus, minus = (q+Q)//2, (q-Q)//2
            heavy = [(5, -4, 0)]*(h-q)
            heavy += [(5, 1, 1)]*plus+[(5, 1, -1)]*minus
            heavy += [(8, 6, 0)]*(2-h)
            assert len(heavy) == 2
            allowed = [t for t in (1, 2)
                       if block_test(*heavy, t)["two_heavy_principal_blocks_positive_semidefinite"]]
            intersection.append({
                "old_allocation_index_zero_based": index,
                "h": h, "v": allocation["v"], "q": q,
                "low_magnitude_count": {key: allocation[key] for key in ("p", "r", "s")},
                "signed_sum": signs,
                "heavy_coordinate": [list(row) for row in heavy],
                "allowed_t": allowed,
            })
    assert len(intersection) == 138
    surviving = [row for row in intersection if row["allowed_t"]]
    assert len(surviving) == 108
    assert len({row["old_allocation_index_zero_based"] for row in surviving}) == 22
    assert len({(row["h"], row["v"]) for row in surviving}) == 12
    branch = {}
    for t in (1, 2):
        rows = [row for row in intersection if t in row["allowed_t"]]
        branch[str(t)] = {
            "magnitude_allocation_count": len({row["old_allocation_index_zero_based"] for row in rows}),
            "signed_sum_count": len(rows),
            "source_count_profile_count": len({(row["h"], row["v"]) for row in rows}),
            "heavy_type_count": dict(Counter(str(row["h"]) for row in rows)),
        }
    assert branch["1"]["magnitude_allocation_count"] == 22
    assert branch["1"]["signed_sum_count"] == 108
    assert branch["2"]["magnitude_allocation_count"] == 17
    assert branch["2"]["signed_sum_count"] == 80
    assert branch["2"]["source_count_profile_count"] == 7
    assert branch["2"]["heavy_type_count"] == {"2": 80}
    removed = [row for row in intersection if not row["allowed_t"]]
    assert Counter((row["h"], row["q"]) for row in removed) == {(0, 0): 8, (1, 1): 22}
    result = {
        "integer_spectrum_id": 8, "general_source_id": 36,
        "scope": "Exclude t=0 and record necessary parameters for t=1,2",
        "input_sha256": {name: sha256(value).hexdigest() for name, value in raw.items()},
        "spectral_Gram_diagonal": {
            str(index): {str(k): str(v) for k, v in row.items()}
            for index, row in spectral_diagonal.items()
        },
        "heavy_coordinate_pair_count": len(pair_table),
        "heavy_coordinate_pair": pair_table,
        "aggregate_intersection": intersection,
        "surviving_magnitude_allocation_count": 22,
        "surviving_signed_sum_count": 108,
        "branch": branch,
        "t_zero_branch_excluded": True,
        "remaining_common_neighbor_count": [1, 2],
        "integer_spectrum_excluded": False,
        "finite_profile_complete": True,
        "external_mathematical_dependencies": [
            "The original rank-one class and its positive weight vector",
            "Two heavy vertices are nonadjacent and have 0<=t<=3",
            "The integral top projection has delta=15 and only heavy sources 5 or 8",
            "The 31 magnitude allocations and 138 aggregate signed sums cover every realization",
            "The previously proved complete t=3 exclusion",
        ],
        "limitation": (
            "Only the two-heavy principal blocks of the four spectral Gram "
            "matrices are tested. Their positive semidefiniteness and inherited "
            "aggregate counts do not establish graph or spectral realization. "
            "No remaining ordinary adjacency rows are enumerated."
        ),
        "elapsed_cpu_seconds": process_time()-started,
    }
    output = directory/"spectral_rank_two_eight_remaining.json"
    output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({
        key: result[key] for key in (
            "heavy_coordinate_pair_count", "surviving_magnitude_allocation_count",
            "surviving_signed_sum_count", "branch", "t_zero_branch_excluded",
            "remaining_common_neighbor_count", "integer_spectrum_excluded",
            "elapsed_cpu_seconds",
        )
    }, indent=2))
    print(sha256(output.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
