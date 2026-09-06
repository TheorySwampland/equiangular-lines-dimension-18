"""Exact finite trace certificate for integer spectrum 8's t=3 branch.

This enumerates 412 aggregate label profiles, not graphs. The mathematical
support and rank arguments are proved in the accompanying Markdown file.
"""

from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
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
    source_names = (
        "upper_integer_spectrum.json", "spectral_rank_one.json",
        "spectral_rank_two_integer_eight.json",
        "spectral_rank_two_integer_eight.md",
        "spectral_rank_one_two_core_audit.md",
    )
    raw = {name: (directory/name).read_bytes() for name in source_names}
    original = json.loads(raw[source_names[0]])
    rank_one = json.loads(raw[source_names[1]])
    previous = json.loads(raw[source_names[2]])
    parent = next(row for row in original["candidate"] if row["id"] == 8)
    joint = next(row for row in rank_one["candidate"]
                 if row["integer_spectrum_id"] == 8)
    assert parent["spectrum"] == {
        "-5": 41, "9": 4, "10": 1, "11": 7, "13": 4, "15": 2,
    }
    assert joint["general_source_id"] == 36 and joint["joint_class_count"] == 1
    allowed = joint["joint_class"][0]["allowed_deletion_index"]
    assert allowed == [1, 3, 5, 8, 9, 12, 15, 16]
    count = previous["t_three_source_count"]
    assert count == [26, 14, 0, 2, 10, 0, 0, 7]
    assert previous["t_three_internal_edge_count"] == [54]
    deck, target = parent["deletion_deck"], parent["derivative_target"]
    assert all(sum(n*deck[index][j] for n, index in zip(count, allowed))
               == target[j] for j in range(len(target)))
    original_bottom = {
        index: 14*32*horner(deck[index], -1)/672 for index in (1, 3, 8, 9, 16)
    }
    assert original_bottom == {1: F(2, 3), 3: 0, 8: 0, 9: 2, 16: F(8, 3)}
    residual = [
        {"group": "A", "source": 1, "count": 26,
         "a": 2, "abs_b": 0, "X_norm_square": F(2, 3)},
        {"group": "A", "source": 16, "count": 4,
         "a": 2, "abs_b": 2, "X_norm_square": F(2, 3)},
        {"group": "B_or_C", "source": 3, "count": 14,
         "a": -3, "abs_b": 1, "X_norm_square": F(0)},
        {"group": "B_or_C", "source": 9, "count": 10,
         "a": -3, "abs_b": 1, "X_norm_square": F(0)},
    ]
    for row in residual:
        value = original_bottom[row["source"]]-row["X_norm_square"]
        assert value in (0, 2)
        row["residual_14_projector_gram_diagonal"] = int(value)
        row["X_norm_square"] = str(row["X_norm_square"])
    assert sum(row["count"] for row in residual) == 54
    assert sum(row["count"] for row in residual
               if row["residual_14_projector_gram_diagonal"]) == 14
    assert sum(row["count"]*row["residual_14_projector_gram_diagonal"]
               for row in residual) == 28
    # Each A group has zero b-sum, so its +2 and -2 counts agree.
    special_partition = sorted({
        tuple(sorted(p, reverse=True)) for p in product(range(3), repeat=3)
        if sum(p) == 2
    })
    assert special_partition == [(1, 1, 0), (2, 0, 0)]
    # Six coordinates of each sign occur in each twelve-point group.
    labels = [list(c) for c in product(range(7), repeat=4) if sum(c) == 10]
    assert len(labels) == 206
    k_histogram = Counter(c[0]+c[1] for c in labels)
    assert dict(sorted(k_histogram.items())) == {
        0: 3, 1: 8, 2: 15, 3: 24, 4: 35, 5: 36,
        6: 35, 7: 24, 8: 15, 9: 8, 10: 3,
    }
    first_lower = F(2*14**2)+F(28**2, 11)
    final_lower = F(2*14**2)+F(28**2, 9)
    assert first_lower == F(5096, 11) and final_lower == F(4312, 9)
    profile = []
    for p, label in product(special_partition, labels):
        k = label[0]+label[1]
        size = [2*x for x in p]+[k, 10-k]
        assert sum(size) == 14
        cross = sum(size[i]*size[j] for i in range(5) for j in range(i+1, 5))
        base_square_trace = 14*16+2*cross
        split = p == (1, 1, 0)
        max_internal_edge = 12 if split else 14
        first_upper = base_square_trace+8*max_internal_edge
        candidate_edges = [e for e in range(max_internal_edge+1)
                           if base_square_trace+8*e >= first_lower]
        if split:
            assert first_upper == 458-2*(k-5)**2 and not candidate_edges
        else:
            assert first_upper == 466-2*(k-5)**2
        if candidate_edges:
            assert not split and k in (4, 5, 6) and candidate_edges == [14]
            # All 14 vertices attain induced degree two. Three nonempty group
            # indicators are independent kernel vectors: this is a PSD fact,
            # proved in the accompanying text, not a graph search assertion.
            assert sum(n > 0 for n in size) == 3
            assert final_lower > first_upper
        profile.append({
            "special_count_in_A": size[:3],
            "source_9_count_in_Bplus_Bminus_Cplus_Cminus": label,
            "support_count_by_group": size,
            "maximum_internal_edge_count": max_internal_edge,
            "first_square_trace_upper": first_upper,
            "internal_edge_count_after_first_bound": candidate_edges,
            "excluded_by": "three_group_kernel_rank" if candidate_edges
                           else "initial_rank_and_trace",
        })
    stage = Counter(row["excluded_by"] for row in profile)
    assert len(profile) == 412 and stage == {
        "initial_rank_and_trace": 306, "three_group_kernel_rank": 106,
    }
    result = {
        "integer_spectrum_id": 8,
        "general_source_id": 36,
        "scope": "Complete exclusion of the t=3 branch; no parent exclusion",
        "input_sha256": {name: sha256(value).hexdigest() for name, value in raw.items()},
        "external_mathematical_dependencies": [
            "The retained original deletion counts and delta=15 top coordinates",
            "The t=3 reduction, e=52/53 exclusions, and W's e=54 spectrum",
            "Every group is a zero-sum union of even cycles",
            "The residual 14 projector and supported-principal-block eigenvalues",
            "The PSD zero-sum rank bound at internal-edge equality",
        ],
        "residual_coordinate_type": residual,
        "special_positive_count_partition": special_partition,
        "label_count_profile": labels,
        "source_9_B_count_histogram": dict(sorted(k_histogram.items())),
        "initial_square_trace_lower": str(first_lower),
        "three_kernel_square_trace_lower": str(final_lower),
        "aggregate_profile_count": len(profile),
        "excluded_by_stage": dict(stage),
        "profile": profile,
        "finite_profile_complete": True,
        "remaining_profile_count": 0,
        "t_three_branch_excluded": True,
        "integer_spectrum_excluded": False,
        "remaining_common_neighbor_count": [0, 1, 2],
        "limitation": (
            "These are aggregate label counts, not graph orbits. Completeness "
            "is the analytic coverage of the accompanying proof. The script "
            "does not enumerate Seidel matrices or verify inherited geometric "
            "lemmas from scratch. No numerical eigensolver is used."
        ),
        "elapsed_cpu_seconds": process_time()-started,
    }
    output = directory/"spectral_rank_two_eight_row.json"
    output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({
        key: result[key] for key in (
            "aggregate_profile_count", "excluded_by_stage", "remaining_profile_count",
            "t_three_branch_excluded", "integer_spectrum_excluded", "elapsed_cpu_seconds",
        )
    }, indent=2))
    print(sha256(output.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
