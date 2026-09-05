"""Bounded exact maximum-base degree-moment checks on 594 frozen decks.

The new source file is byte-identical to the 594-record manifest at 870e6b9.
Only files prefixed spectral_degree_moment are written. Run with standard Python.
"""

import argparse
from collections import Counter
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import signal
import time

from upper_spectrum import phase_one, rational_text


ROOT = Path(__file__).resolve().parent
SOURCE = "spectral_degree_moment_source.json"
SOURCE_SHA = "4c7519b9acc19d7ae83e804b5945745629a8e7225a4b5d14d36671fb221141c3"
PAIR = "local_graph_pair_lattice.json"
PAIR_SHA = "a62d14267a91427a810812cab06f2cdb9a82bd289230c1904674a5c23983726a"


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired


def read_hashed(name, expected):
    raw = (ROOT / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected
    return json.loads(raw)


def write_json(name, value):
    temporary = (ROOT / name).with_suffix(".json.tmp")
    temporary.write_text(json.dumps(value, separators=(",", ":")) + "\n")
    temporary.replace(ROOT / name)


def count_condition(count, summary):
    """Exactly the count-only relaxation stated in the accompanying note."""
    edges = summary["edges"]
    n = lambda degree: count.get(degree, 0)
    for first, second in summary["forbidden_coexistence"]:
        if (first == second and n(first) > 1) or (
            first != second and n(first) and n(second)
        ):
            return False
    for row in summary["class_count"]["conditional_improvement"]:
        cap = row["count_upper_bound"]
        if cap is not None and n(row["existing_vertex_degree"]) and (
            n(row["target_class_degree"]) > cap
        ):
            return False
    for degree, size in count.items():
        if not size:
            continue
        adjacent = nonadjacent = 0
        for first, second in summary["forced_adjacency"]:
            if first == degree or second == degree:
                other = second if first == degree else first
                adjacent += n(other) - (other == degree)
        for first, second in summary["forced_nonadjacency"]:
            if first == degree or second == degree:
                other = second if first == degree else first
                nonadjacent += n(other) - (other == degree)
        if adjacent > degree or nonadjacent > 57 - degree:
            return False
    # The following singular/equality families have count-only hypotheses.
    support = {degree for degree, size in count.items() if size}
    if edges == 726:
        if n(30) and (n(24), n(26), n(30)) != (30, 27, 1):
            return False
        if n(22) == 3 and not support <= {22, 24, 25, 26, 27}:
            return False
    if edges == 727 and n(22) == 1 and n(23) == 4:
        if not support <= {22, 23, 24, 25, 26, 27}:
            return False
    if edges == 728:
        if n(28) == 2 and (
            not support <= {24, 25, 26, 28} or n(24) != n(26)
        ):
            return False
        if n(22) == 1 and n(27) == 4 and (
            not support <= {22, 24, 25, 26, 27}
            or n(26) != n(24) + 1 or n(24) > 17
        ):
            return False
    if edges == 729 and n(27) == 4 and (
        not support <= {24, 25, 26, 27} or n(24) != n(26)
    ):
        return False
    if edges == 730 and n(24) > 3:
        return False
    return True


def degree_count(summary):
    degree = [row["degree"] for row in summary["class_count"]["unconditional"]]
    cap = {row["degree"]: row["count_upper_bound"]
           for row in summary["class_count"]["unconditional"]}
    if summary["edges"] == 730:
        cap[24] = min(cap[24], 3)
    for first, second in summary["forbidden_coexistence"]:
        if first == second:
            cap[first] = min(cap[first], 1)
    order = sorted((d for d in degree if d not in (24, 25)),
                   key=lambda d: (cap[d], -abs(d - 25), d))
    count = {}
    vectors = []
    square_count = Counter()
    nodes = 0

    def prefix_ok():
        for first, second in summary["forbidden_coexistence"]:
            if first != second and count.get(first, 0) and count.get(second, 0):
                return False
        for row in summary["class_count"]["conditional_improvement"]:
            bound = row["count_upper_bound"]
            if bound is not None and count.get(row["existing_vertex_degree"], 0):
                if count.get(row["target_class_degree"], 0) > bound:
                    return False
        return True

    def visit(index, remaining, degree_sum):
        nonlocal nodes
        nodes += 1
        if index == len(order):
            count[25] = degree_sum - 24 * remaining
            count[24] = 25 * remaining - degree_sum
            if (0 <= count[24] <= cap[24] and 0 <= count[25] <= cap[25]
                    and count_condition(count, summary)):
                vector = [count[d] for d in degree]
                assert sum(vector) == 58
                assert sum(d * n for d, n in zip(degree, vector)) == 2 * summary["edges"]
                square = sum(d * d * n for d, n in zip(degree, vector))
                vectors.append(vector)
                square_count[square] += 1
            del count[24], count[25]
            return
        current = order[index]
        remaining_degree = order[index + 1:] + [24, 25]
        lo, hi = min(remaining_degree), max(remaining_degree)
        for size in range(min(cap[current], remaining) + 1):
            left, total = remaining - size, degree_sum - current * size
            if not lo * left <= total <= hi * left:
                continue
            count[current] = size
            if prefix_ok():
                visit(index + 1, left, total)
        count.pop(current, None)

    started = time.monotonic()
    visit(0, 58, 2 * summary["edges"])
    assert len(vectors) == len({tuple(row) for row in vectors})
    return {
        "edges": summary["edges"], "complete": True, "degree": degree,
        "count_upper_bound": [cap[d] for d in degree],
        "vector_count": len(vectors), "vector": vectors,
        "square_sum_count": {str(w): square_count[w] for w in sorted(square_count)},
        "square_sum": sorted(square_count), "search_node_count": nodes,
        "elapsed_seconds": time.monotonic() - started,
    }


def moment_affine(record):
    a = list(map(F, record["squarefree"])) + [F(0)] * 5
    const_u3 = -F(179, 4) * a[1] + F(11, 2) * a[2] - a[3]
    k = F(61, 4) - 2 * const_u3
    c = -140 - 4 * a[1]
    ell = (-4 * a[1] * const_u3 + 70 * k - 179 * a[2]
           + 22 * a[3] - 4 * a[4] - F(103091, 4))
    assert k.denominator == c.denominator == 1
    # The first two Laurent coefficients are independently fixed by the traces.
    b = list(map(F, record["initial"]))
    assert b[1] - a[1] == -F(11, 2)
    assert b[2] - a[1] * (-F(11, 2)) - a[2] == F(179, 4)
    return int(k), int(c), int(ell) if ell.denominator == 1 else ell


def child_moment(child, affine):
    k, c, ell = affine
    b3 = child[3] if len(child) > 3 else 0
    b4 = child[4] if len(child) > 4 else 0
    return k - 2 * b3, 4 * b4 + c * b3 + ell


def branch_column(child, moment, maximum):
    return child + [int(moment[0] == maximum)]


def verify_configuration(record, moment, kept, maximum, configuration):
    width = len(record["target"])
    target = list(map(F, record["target"])) + [F(1)]
    slack = [0] * width + [-1]
    if configuration["status"] == "infeasible":
        certificate = configuration["certificate"]
        assert len(certificate) == width + 1
        assert all(sum(a * b for a, b in zip(certificate,
            branch_column(record["deck"][i], moment[i], maximum))) >= 0 for i in kept)
        assert -certificate[-1] >= 0
        margin = sum(a * b for a, b in zip(certificate, target))
        assert margin == F(configuration["margin"]) < 0
    else:
        assert configuration["status"] == "rationally feasible"
        witness = configuration["witness"]
        assert all(F(weight) >= 0 and (i == "slack" or i in kept) for i, weight in witness)
        total = [F(0)] * (width + 1)
        for i, weight in witness:
            column = slack if i == "slack" else branch_column(record["deck"][i], moment[i], maximum)
            total = [value + F(weight) * coefficient for value, coefficient in zip(total, column)]
        assert total == target


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=58)
    args = parser.parse_args()
    assert 0 < args.seconds <= 58
    source = read_hashed(SOURCE, SOURCE_SHA)
    pair = read_hashed(PAIR, PAIR_SHA)
    assert source["completed_unique_count"] == 594
    degree_result, prepared, data = [], [], {}
    output = {
        "scope": "Necessary maximum-base count and fourth-moment relaxation on 594 frozen complete decks",
        "source_file": SOURCE, "source_sha256": SOURCE_SHA,
        "source_freeze_commit": "870e6b9", "pair_file": PAIR, "pair_sha256": PAIR_SHA,
        "global_input_count": 1718, "frozen_complete_deck_count": 594,
        "frozen_unprocessed_deck_count": 1124,
        "previous_excluded_count": 195, "previous_rationally_feasible_count": 399,
        "maximum_base_edge_range": [726, 727, 728, 729, 730],
        "degree_count_file": "spectral_degree_moment_degree.json",
        "constraints": [
            "nonnegative integer count, sum n=58, sum d*n=2*M",
            "degree ranges and unconditional and conditional class caps from pair source",
            "forbidden coexistence, required adjacency/nonadjacency capacity",
            "six singular/equality families with count-only hypotheses from pair note",
            "M=730 strengthened n24<=3 from local_graph_endpoint_spectrum.md",
        ],
        "omitted": [
            "graphical realization and unfixed pair edge variables",
            "conditional internal-edge inequalities and full class Gram positivity",
            "singular families whose hypotheses require a particular adjacent pair",
        ],
        "moment_formula": {"m": "K-2*b3", "W": "4*b4+C*b3+L"},
        "budget_seconds": args.seconds,
        "candidate": prepared,
    }
    started = time.monotonic()
    signal.signal(signal.SIGALRM, expire)
    signal.setitimer(signal.ITIMER_REAL, args.seconds)
    stop = "all frozen records decided for this relaxation"
    try:
        for summary in sorted(pair["degree_pair_summary"], key=lambda row: -row["edges"]):
            result = degree_count(summary)
            degree_result.append(result)
            print("degree", result["edges"], "vectors", result["vector_count"],
                  "W", len(result["square_sum"]), "elapsed",
                  round(time.monotonic() - started, 3), flush=True)
        allowed = {row["edges"]: set(row["square_sum"]) for row in degree_result}
        for candidate in source["candidate"]:
            if not candidate["complete"]:
                continue
            raw = (ROOT / candidate["record_file"]).read_bytes()
            record = json.loads(raw)
            affine = moment_affine(record)
            moment = [child_moment(child, affine) for child in record["deck"]]
            assert all(type(m) is int and isinstance(w, (int, F)) for m, w in moment)
            assert all(692 <= m <= 730 for m, _ in moment)
            row = {
                "spectrum_key": candidate["spectrum_key"], "source_id": candidate["source_id"],
                "record_file": candidate["record_file"], "record_sha256": hashlib.sha256(raw).hexdigest(),
                "distinct_eigenvalue_count": candidate["distinct_eigenvalue_count"],
                "deck_size": len(moment), "previous_status": record["configuration"]["status"],
                "affine": dict(zip(("K", "C", "L"), map(rational_text, map(F, affine)))),
                "moment_by_edges": {
                    str(m): {"child_count": sum(x == m for x, _ in moment),
                             "square_sum": [rational_text(F(w)) for w in sorted(
                                 {w for x, w in moment if x == m})]}
                    for m in sorted({x for x, _ in moment})
                },
                "branch": [],
                "status": "previously excluded" if record["configuration"]["status"] != "rationally feasible"
                          else "not completed",
            }
            branch_data = {}
            for maximum in range(726, 731):
                kept = [i for i, (m, w) in enumerate(moment)
                        if m < maximum or (m == maximum and w in allowed[maximum])]
                max_count = sum(moment[i][0] == maximum for i in kept)
                row["branch"].append({
                    "maximum": maximum, "kept_child_count": len(kept),
                    "eligible_maximum_child_count": max_count,
                    "above_maximum_removed": sum(m > maximum for m, _ in moment),
                    "square_sum_removed_at_maximum": sum(
                        m == maximum and w not in allowed[maximum] for m, w in moment),
                    "configuration": None,
                })
                branch_data[maximum] = kept
            prepared.append(row)
            data[candidate["spectrum_key"]] = (record, moment, branch_data)
        print("prepared", len(prepared), "decks", "elapsed",
              round(time.monotonic() - started, 3), flush=True)
        for row in prepared:
            record, moment, branch_data = data[row["spectrum_key"]]
            if row["status"] == "previously excluded":
                previous = record["configuration"]
                certificate = previous.get("certificate", [-1] + [0] * (len(record["target"]) - 1))
                margin = previous.get("margin", -59)
                row["inherited_certificate"] = certificate + [0]
                row["inherited_margin"] = margin
                continue
            # Reusing an old exact witness can prove one branch survives at once.
            witness = record["configuration"]["witness"]
            maximum = max(moment[i][0] for i, weight in witness if F(weight))
            if maximum in branch_data:
                kept = branch_data[maximum]
                high_mass = sum(F(weight) for i, weight in witness if moment[i][0] == maximum)
                if high_mass >= 1 and all(i in kept for i, weight in witness if F(weight)):
                    configuration = {
                        "status": "rationally feasible", "method": "reused previous exact witness",
                        "witness": witness + ([["slack", rational_text(high_mass - 1)]] if high_mass > 1 else []),
                    }
                    verify_configuration(record, moment, kept, maximum, configuration)
                    row["branch"][maximum - 726]["configuration"] = configuration
                    row["status"] = "rationally feasible maximum branch"
                    continue
            for branch in sorted(row["branch"], key=lambda b: (b["kept_child_count"], b["maximum"])):
                maximum = branch["maximum"]
                kept = branch_data[maximum]
                if not branch["eligible_maximum_child_count"]:
                    configuration = {
                        "status": "infeasible", "method": "no eligible maximum child",
                        "certificate": [0] * len(record["target"]) + [-1], "margin": -1,
                    }
                else:
                    deck = [branch_column(record["deck"][i], moment[i], maximum) for i in kept]
                    deck.append([0] * len(record["target"]) + [-1])
                    configuration = phase_one(deck, list(map(F, record["target"])) + [F(1)])
                    configuration["method"] = "exact phase-I simplex"
                    if configuration["status"] == "rationally feasible":
                        configuration["witness"] = [
                            [kept[i] if i < len(kept) else "slack", weight]
                            for i, weight in configuration["witness"]
                        ]
                verify_configuration(record, moment, kept, maximum, configuration)
                branch["configuration"] = configuration
                if configuration["status"] == "rationally feasible":
                    row["status"] = "rationally feasible maximum branch"
                    break
            else:
                row["status"] = "newly excluded"
                print("new exclusion", row["source_id"], "elapsed",
                      round(time.monotonic() - started, 3), flush=True)
    except BudgetExpired:
        stop = "budget exhausted; unfinished branch and parent are not exclusions"
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
    output["elapsed_math_seconds"] = time.monotonic() - started
    output["stop_reason"] = stop
    output["degree_enumeration_complete"] = len(degree_result) == 5
    output["moment_prepared_count"] = len(prepared)
    output["status_count"] = dict(Counter(row["status"] for row in prepared))
    output["newly_excluded_source_id"] = [i for row in prepared if row["status"] == "newly excluded"
                                         for i in row["source_id"]]
    output["undecided_source_id"] = [i for row in prepared if row["status"] == "not completed"
                                    for i in row["source_id"]]
    output["child_count"] = sum(row["deck_size"] for row in prepared)
    output["square_sum_removed_at_maximum_count"] = sum(
        branch["square_sum_removed_at_maximum"] for row in prepared for branch in row["branch"])
    output["parent_with_square_sum_removal_count"] = sum(
        any(branch["square_sum_removed_at_maximum"] for branch in row["branch"]) for row in prepared)
    output["complete_on_frozen_decks"] = len(prepared) == 594 and not output["undecided_source_id"]
    degree_output = {
        "complete": len(degree_result) == 5, "pair_file": PAIR, "pair_sha256": PAIR_SHA,
        "constraints": output["constraints"], "omitted": output["omitted"], "case": degree_result,
    }
    write_json(output["degree_count_file"], degree_output)
    output["degree_count_sha256"] = hashlib.sha256((ROOT / output["degree_count_file"]).read_bytes()).hexdigest()
    write_json("spectral_degree_moment.json", output)
    print(json.dumps({key: value for key, value in output.items() if key in (
        "elapsed_math_seconds", "status_count", "square_sum_removed_at_maximum_count",
        "parent_with_square_sum_removal_count", "complete_on_frozen_decks", "stop_reason")}), flush=True)


if __name__ == "__main__":
    main()
