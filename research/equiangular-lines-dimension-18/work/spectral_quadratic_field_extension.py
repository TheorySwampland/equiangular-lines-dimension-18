"""Reusable exact quadratic-field classification on frozen R1 alternatives.

There is no execution, resource-limit mutation, square decision, or LP at import.
"""

from fractions import Fraction as F
from itertools import product
import time

from spectral_quadratic_field import (
    divide, full_target, integer_horner, norm, record, remainder,
    square_decision, trace,
)


def classify_parent(meta, support, ordinary, read_bound):
    started = time.process_time()
    sid = meta["source_id"]
    ordinary_name, ordinary_sha = meta["ordinary_record_file"], meta["ordinary_record_sha256"]
    assert support["source_id"] == sid and support["complete"]
    assert not support["parent_excluded"] and not support["ordinary_support_excluded"]
    assert (ordinary_name, ordinary_sha) == (support["ordinary_record_file"], support["ordinary_record_sha256"])
    m, target = full_target(meta)
    e, deck = len(m) - 1, ordinary["deck"]
    assert ordinary["complete"] and ordinary["distinct_eigenvalue_count"] == e
    assert len(deck) == meta["deletion_deck_size"] == ordinary["deck_size"]
    assert ordinary["configuration"]["status"] == "rationally feasible"
    assert list(map(F, ordinary["target"])) == target
    assert all(len(c) == e and all(type(v) is int for v in c) for c in deck)
    assert all(c[0] == 1 and c[1] == deck[0][1] and c[2] == deck[0][2] for c in deck)
    assert target[0] == 59 and target[1] == 59 * deck[0][1] and target[2] == 59 * deck[0][2]
    assert support["case"][0]["family"] == "ordinary"
    assert support["case"][0]["allowed_deletion_index"] == list(range(len(deck)))
    row = {"source_id": sid, "complete": False,
           "ordinary_record_file": ordinary_name, "ordinary_record_sha256": ordinary_sha,
           "ordinary_deck_size": len(deck), "minimal_polynomial_descending": m[::-1],
           "rebuilt_full_target_descending": record(target),
           "first_three_ordinary_rows_universal_verified": True,
           "quadratic_factor": [], "branch": [], "support_rejected_branch": []}
    derivative = [j * m[j] for j in range(1, len(m))]
    for index, factor in enumerate(meta["factor"]):
        if not factor["simple"] or factor["degree"] != 2:
            continue
        q = factor["polynomial_descending"]
        assert factor["multiplicity"] == 1 and q[0] == 1
        t, p = -q[1], q[2]
        assert t * t - 4 * p > 0 and remainder(m[::-1], t, p) == (0, 0)
        assert remainder(derivative[::-1], t, p) != (0, 0)
        row["quadratic_factor"].append({"factor_index_in_metadata": index, **factor,
                                        "t": t, "p": p, "discriminant": t * t - 4 * p})
    assert row["quadratic_factor"]
    seen = set()
    for case_index, case in enumerate(support["case"][1:], 1):
        identity = {"support_case_index": case_index, "family": case["family"],
                    "source_file": case["source_file"], "projection_joint_class_index": case["joint_class_index"]}
        key = (case["family"], case["source_file"], case["joint_class_index"])
        assert key not in seen and case["family"] == "rank_one"
        seen.add(key)
        if case["excluded"]:
            row["support_rejected_branch"].append(identity)
            continue
        source, source_sha = read_bound(case["source_file"])
        if isinstance(source["candidate"], list):
            matches = [c for c in source["candidate"] if c["source_id"] == sid]
            assert len(matches) == 1
            old = matches[0]
        else:
            assert source["complete"] and source["source_id"] == sid
            old = source["candidate"]
        assert old["source_id"] == sid and not old["excluded"]
        assert old["minimal_polynomial_descending"] == m[::-1]
        assert (old["record_file"], old["record_sha256"]) == (ordinary_name, ordinary_sha)
        previous, previous_sha = read_bound(old["record_file"])
        assert previous_sha == ordinary_sha and previous["complete"]
        assert previous["target"] == ordinary["target"] and len(previous["deck"]) == len(deck)
        old_joint = old["joint_class"][case["joint_class_index"]]
        allowed = case["allowed_deletion_index"]
        assert allowed == old_joint["allowed_deletion_index"] == sorted(set(allowed)) and allowed
        assert old_joint["configuration"]["status"] == "rationally feasible"
        assert all(0 <= i < len(deck) and previous["deck"][i] == deck[i] for i in allowed)
        branch = {"inherited_branch_index": len(row["branch"]), **identity,
                  "source_sha256": source_sha, "allowed_deletion_index": allowed,
                  "ordinary_path_sha_and_ordered_columns_verified": True,
                  "inherited_configuration": old_joint["configuration"],
                  "factor_partition": [], "joint_class": [], "omitted_joint_class": []}
        hs = {i: integer_horner(deck[i]) for i in allowed}
        for position, factor in enumerate(row["quadratic_factor"]):
            t, p = factor["t"], factor["p"]
            derivative_value = remainder(derivative[::-1], t, p)
            values = {i: remainder(hs[i][::-1], t, p) for i in allowed}
            zeros = [i for i in allowed if values[i] == (0, 0)]
            positive = [i for i in allowed if i not in zeros]
            assert positive
            weights = {i: divide(values[i], derivative_value, t, p) for i in allowed}
            for i in allowed:
                assert (weights[i] == (0, 0)) == (i in zeros)
                assert i in zeros or trace(weights[i], t) > 0 and norm(weights[i], t, p) > 0
            part = {"factor_position": position, "factor_polynomial_descending": factor["polynomial_descending"],
                    "h_mod_factor_ascending": {str(i): record(values[i]) for i in allowed},
                    "minimal_derivative_mod_factor_ascending": record(derivative_value),
                    "projection_weight_ascending": {str(i): record(weights[i]) for i in allowed},
                    "projection_weights_positive_at_both_embeddings_verified": True,
                    "zero_deletion_index": zeros, "positive_deletion_index": positive,
                    "class": [], "comparison": []}
            for i in positive:
                chosen = None
                for class_index, group in enumerate(part["class"]):
                    reference = group["representative_deletion_index"]
                    ratio = divide(values[i], values[reference], t, p)
                    decision = square_decision(ratio, t, p)
                    comparison_index = len(part["comparison"])
                    part["comparison"].append({"deletion_index": i, "representative_deletion_index": reference,
                                               "compared_class_index": class_index, **decision})
                    if decision["is_square_in_field"]:
                        chosen = class_index
                        group["beta_ascending"][str(i)] = decision["root_ascending"]
                        group["positive_comparison_index"][str(i)] = comparison_index
                        break
                if chosen is None:
                    chosen = len(part["class"])
                    part["class"].append({"class_index": chosen, "representative_deletion_index": i,
                                           "positive_deletion_index": [], "beta_ascending": {str(i): ["1", "0"]},
                                           "positive_comparison_index": {}})
                part["class"][chosen]["positive_deletion_index"].append(i)
            for group in part["class"]:
                group["allowed_deletion_index"] = sorted(zeros + group["positive_deletion_index"])
                group["reference_trace_weight_ascending"] = record(weights[group["representative_deletion_index"]])
                for i in zeros:
                    group["beta_ascending"][str(i)] = ["0", "0"]
            branch["factor_partition"].append(part)
        for signature in product(*(range(len(part["class"])) for part in branch["factor_partition"])):
            groups = [part["class"][j] for part, j in zip(branch["factor_partition"], signature)]
            subset = sorted(set(allowed).intersection(*(g["allowed_deletion_index"] for g in groups)))
            missing = [j for j, part in enumerate(branch["factor_partition"])
                       if not set(subset).intersection(part["positive_deletion_index"])]
            leaf = {"field_class_index_by_factor": list(signature), "allowed_deletion_index": subset}
            if missing:
                leaf["all_zero_factor_position"] = missing
                leaf["reason"] = "The full ordinary target reduces to nonzero m-prime modulo each selected simple factor"
                branch["omitted_joint_class"].append(leaf)
            else:
                branch["joint_class"].append(leaf)
        row["branch"].append(branch)
    assert row["branch"] and len(row["branch"]) + len(row["support_rejected_branch"]) == support["projection_branch_count"]
    row["inherited_union_deletion_index"] = sorted({i for b in row["branch"] for i in b["allowed_deletion_index"]})
    row["complete"] = True
    row["elapsed_cpu_seconds"] = time.process_time() - started
    return row
