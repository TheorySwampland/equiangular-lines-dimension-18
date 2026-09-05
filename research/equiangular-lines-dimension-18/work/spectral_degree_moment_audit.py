"""Independent static audit of the frozen maximum-base degree-moment result.

No producer imports, deletion enumeration, or LP solves. Histograms are rebuilt
by eliminating n25 and n26 (the producer eliminates n24 and n25). Full parent
and child characteristic-polynomial prefixes are reconstructed and changed to
the original Seidel variable before Newton identities recover m and W.
"""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
from itertools import product
import json
from math import comb
from pathlib import Path
import signal
import time


ROOT = Path(__file__).resolve().parent
SOURCE_SHA = "4c7519b9acc19d7ae83e804b5945745629a8e7225a4b5d14d36671fb221141c3"
PAIR_SHA = "a62d14267a91427a810812cab06f2cdb9a82bd289230c1904674a5c23983726a"


def load(name, expected=None):
    raw = (ROOT / name).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if expected is not None:
        assert digest == expected, name
    return json.loads(raw), digest


def permitted(n, summary):
    """Necessary inequalities, independently transcribed from the pair note."""
    for a, b in summary["forbidden_coexistence"]:
        if n[a] * (n[b] - (a == b)) > 0:
            return False
    for row in summary["class_count"]["conditional_improvement"]:
        bound = row["count_upper_bound"]
        if bound is not None and n[row["existing_vertex_degree"]] > 0:
            if n[row["target_class_degree"]] > bound:
                return False
    fixed = {}
    for name, indicator in (("forced_adjacency", 1), ("forced_nonadjacency", 0)):
        for a, b in summary[name]:
            assert (a, b) not in fixed
            fixed[a, b] = fixed[b, a] = indicator
    for d in range(21, 31):
        if not n[d]:
            continue
        required = [0, 0]
        for e in range(21, 31):
            if (d, e) in fixed:
                required[fixed[d, e]] += n[e] - (d == e)
        if required[0] > 57 - d or required[1] > d:
            return False
    m = summary["edges"]
    if m == 726 and n[30] and n != [0] * 21 + [0, 0, 0, 30, 0, 27, 0, 0, 0, 1]:
        return False
    if m == 726 and n[22] == 3 and n[21] + n[23] + n[28] + n[29] + n[30]:
        return False
    if m == 727 and n[22] == 1 and n[23] == 4 and n[28] + n[29]:
        return False
    if m == 728 and n[28] == 2:
        if n[22] + n[23] + n[27] or n[24] != n[26]:
            return False
    if m == 728 and n[22] == 1 and n[27] == 4:
        if n[23] + n[28] or n[26] != n[24] + 1 or n[24] > 17:
            return False
    if m == 729 and n[27] == 4 and (n[23] or n[24] != n[26]):
        return False
    return m != 730 or n[24] <= 3


def rebuild_histogram(summary):
    cap = {row["degree"]: row["count_upper_bound"]
           for row in summary["class_count"]["unconditional"]}
    if summary["edges"] == 730:
        cap[24] = min(cap[24], 3)
    for a, b in summary["forbidden_coexistence"]:
        if a == b:
            cap[a] = min(cap[a], 1)
    degree = sorted(cap)
    outer = [d for d in degree if d not in (24, 25, 26, 27)]
    vectors = set()
    square = Counter()
    for values in product(*(range(cap[d] + 1) for d in outer)):
        n = [0] * 31
        for d, count in zip(outer, values):
            n[d] = count
        # These partial tests only involve already fixed outer counts.
        if any(a in outer and b in outer and n[a] * (n[b] - (a == b)) > 0
               for a, b in summary["forbidden_coexistence"]):
            continue
        if any(row["count_upper_bound"] is not None
               and row["existing_vertex_degree"] in outer
               and row["target_class_degree"] in outer
               and n[row["existing_vertex_degree"]] > 0
               and n[row["target_class_degree"]] > row["count_upper_bound"]
               for row in summary["class_count"]["conditional_improvement"]):
            continue
        remaining = 58 - sum(values)
        delta = 2 * summary["edges"] - 25 * 58 - sum((d - 25) * n[d] for d in outer)
        # n26 = delta+n24-2*n27; n25 = remaining-delta-2*n24+n27.
        for a in range(min(cap[24], remaining) + 1):
            low = max(0, (delta + a - cap[26] + 1) // 2,
                      delta + 2 * a - remaining)
            high = min(cap.get(27, 0), (delta + a) // 2,
                       cap[25] - remaining + delta + 2 * a)
            for b in range(low, high + 1):
                n[24], n[27] = a, b
                n[26] = delta + a - 2 * b
                n[25] = remaining - delta - 2 * a + b
                assert all(0 <= n[d] <= cap[d] for d in degree)
                assert sum(n) == 58 and sum(d * n[d] for d in degree) == 2 * summary["edges"]
                if permitted(n, summary):
                    v = tuple(n[d] for d in degree)
                    assert v not in vectors
                    vectors.add(v)
                    square[sum(d * d * n[d] for d in degree)] += 1
    return degree, cap, vectors, square


def original_prefix(prefix, order):
    """Coefficients of 2^order P((x-11)/2), through x^(order-4)."""
    return [sum(2 ** j * prefix[j] * comb(order - j, k - j) * (-11) ** (k - j)
                for j in range(k + 1)) for k in range(5)]


def prefix_data(record):
    f = record["F_coefficient"]
    width = len(record["squarefree"]) - 1
    precision = max(5, width)
    parent_t = [Fraction(sum(comb(41, j) * 8 ** j * f[k - j]
                             for j in range(k + 1)), 2) for k in range(precision)]
    radical = list(map(Fraction, record["squarefree"])) + [Fraction(0)] * precision
    forced = [Fraction(1)]
    for k in range(1, precision):
        forced.append(parent_t[k] - sum(radical[j] * forced[k - j] for j in range(1, k + 1)))
    assert all(x.denominator == 1 for x in forced)
    forced = list(map(int, forced))
    derivative_target = []
    for k in range(width):
        derivative_target.append((59 - k) * parent_t[k]
                                 - sum(forced[j] * derivative_target[k - j] for j in range(1, k + 1)))
    assert derivative_target == list(map(Fraction, record["target"]))
    parent_x = original_prefix(parent_t, 59)
    assert parent_x[:3] == [1, 0, -1711]
    assert all(x.denominator == 1 for x in parent_x)
    parent_x = list(map(int, parent_x))
    # Convolve the full repeated factor with each h, then change coordinates.
    # Each output coefficient is a linear functional of h's first five entries.
    transform = []
    for k in range(5):
        row = []
        for j in range(5):
            basis_product = [forced[a - j] if a >= j else 0 for a in range(5)]
            row.append(original_prefix(basis_product, 58)[k])
        transform.append(row)
    return parent_x, transform


def moments(child, parent, transform):
    prefix = list(child[:5]) + [0] * max(0, 5 - len(child))
    c = [sum(a * b for a, b in zip(row, prefix)) for row in transform]
    assert c[:3] == [1, 0, -1653]
    # Newton: tr(S^3)=-3*c3; tr(S^4)=2*c2^2-4*c4.
    # Resolvent: (S^3)ii=delta(tr S^3)/3 and
    # (S^4)ii=delta(tr S^4)/4+58^2/2.
    diagonal3 = c[3] - parent[3]
    diagonal4 = 99238 + c[4] - parent[4]
    numerator_m = 3306 - diagonal3
    assert numerator_m % 4 == 0
    m = numerator_m // 4
    numerator_w = diagonal4 - 191806 + 456 * m
    assert numerator_w % 4 == 0
    return m, numerator_w // 4


def dot(a, b):
    assert len(a) == len(b)
    return sum(x * y for x, y in zip(a, b))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=40)
    args = parser.parse_args()
    assert 0 < args.seconds <= 45
    started = time.monotonic()

    def timeout(signum, frame):
        raise TimeoutError("Degree-moment static audit budget exhausted")

    signal.signal(signal.SIGALRM, timeout)
    signal.setitimer(signal.ITIMER_REAL, args.seconds)
    source, source_sha = load("spectral_degree_moment_source.json", SOURCE_SHA)
    pair, pair_sha = load("local_graph_pair_lattice.json", PAIR_SHA)
    result, result_sha = load("spectral_degree_moment.json")
    saved_degree, degree_sha = load(result["degree_count_file"], result["degree_count_sha256"])
    assert result["source_sha256"] == source_sha and result["pair_sha256"] == pair_sha
    assert result["complete_on_frozen_decks"] and result["degree_enumeration_complete"]
    assert saved_degree["complete"] and saved_degree["pair_sha256"] == pair_sha
    assert source["completed_unique_count"] == result["frozen_complete_deck_count"] == 594
    assert len(source["unprocessed_source_id"]) == result["frozen_unprocessed_deck_count"] == 1124
    assert source["input_unique_spectrum_count"] == result["global_input_count"] == 1718
    complete = [row for row in source["candidate"] if row["complete"]]
    assert len(complete) == len(result["candidate"]) == 594
    assert len({row["spectrum_key"] for row in complete}) == 594

    allowed = {}
    degree_report = []
    for summary in pair["degree_pair_summary"]:
        m = summary["edges"]
        degree, cap, vectors, square = rebuild_histogram(summary)
        saved, = [row for row in saved_degree["case"] if row["edges"] == m]
        assert saved["complete"] and degree == saved["degree"]
        assert [cap[d] for d in degree] == saved["count_upper_bound"]
        assert len(vectors) == saved["vector_count"] == len(saved["vector"])
        assert vectors == set(map(tuple, saved["vector"]))
        assert sorted(square) == saved["square_sum"]
        assert {str(w): count for w, count in square.items()} == saved["square_sum_count"]
        allowed[m] = set(square)
        degree_report.append({"maximum": m, "vector_count": len(vectors),
                              "square_sum_count": len(square), "square_sum_range": [min(square), max(square)]})
    assert allowed[730] == {36760, 36762, 36764, 36766}
    assert allowed[729] == set(range(36658, 36721, 2))
    print("PASS: five independent complete degree-histogram enumerations", flush=True)
    histogram_seconds = time.monotonic() - started

    child_count = inherited_count = primal_count = branch_dual_count = 0
    removed = []
    report = []
    inherited_id, feasible_id, newly_excluded_id = [], [], []
    statuses = Counter()
    for manifest, checked in zip(complete, result["candidate"]):
        assert manifest["spectrum_key"] == checked["spectrum_key"]
        assert manifest["source_id"] == checked["source_id"]
        assert manifest["record_file"] == checked["record_file"]
        record, _ = load(manifest["record_file"], checked["record_sha256"])
        assert record["complete"] and record["spectrum_key"] == manifest["spectrum_key"]
        assert hashlib.sha256(json.dumps(record["F_coefficient"], separators=(",", ":")).encode()).hexdigest() == manifest["spectrum_key"]
        assert record["distinct_eigenvalue_count"] == manifest["distinct_eigenvalue_count"] == checked["distinct_eigenvalue_count"]
        assert record["configuration"]["status"] == manifest["configuration_status"] == checked["previous_status"]
        deck = record["deck"]
        assert len(deck) == record["deck_size"] == manifest["deck_size"] == checked["deck_size"]
        assert all(list(child[:3]) == record["initial"] for child in deck)
        parent, transform = prefix_data(record)
        moment = [moments(child, parent, transform) for child in deck]
        assert all(692 <= m <= 730 for m, w in moment)
        k, c, ell = (checked["affine"][name] for name in ("K", "C", "L"))
        for child, (m, w) in zip(deck, moment):
            b3, b4 = (child[j] if len(child) > j else 0 for j in (3, 4))
            assert (m, w) == (k - 2 * b3, 4 * b4 + c * b3 + ell)
        by_m = defaultdict(list)
        for m, w in moment:
            by_m[m].append(w)
        assert {str(m): {"child_count": len(v), "square_sum": sorted(set(v))}
                for m, v in by_m.items()} == checked["moment_by_edges"]
        target = list(map(Fraction, record["target"]))
        assert target[0] == 59
        # The derivative target was independently rebuilt in prefix_data.
        # Also check the saved source primal against it before augmentation.
        source_target = [sum(Fraction(child[j]) * Fraction(weight)
                             for index, weight in record["configuration"].get("witness", [])
                             for child in [deck[index]]) for j in range(len(target))]
        if record["configuration"]["status"] == "rationally feasible":
            assert source_target == target
        augmented_target = target + [Fraction(1)]
        branch_status = []
        assert [b["maximum"] for b in checked["branch"]] == list(range(726, 731))
        for branch in checked["branch"]:
            m = branch["maximum"]
            rejected = [i for i, (edges, w) in enumerate(moment) if edges == m and w not in allowed[m]]
            kept = {i for i, (edges, w) in enumerate(moment)
                    if edges < m or (edges == m and w in allowed[m])}
            assert len(kept) == branch["kept_child_count"]
            assert sum(moment[i][0] == m for i in kept) == branch["eligible_maximum_child_count"]
            assert sum(edges > m for edges, _ in moment) == branch["above_maximum_removed"]
            assert len(rejected) == branch["square_sum_removed_at_maximum"]
            for i in rejected:
                removed.append({"source_id": manifest["source_id"], "child_index": i,
                                "maximum": m, "square_sum": moment[i][1]})
            configuration = branch["configuration"]
            if configuration is None:
                continue
            status = configuration["status"]
            branch_status.append(status)
            if status == "infeasible":
                y = list(map(Fraction, configuration["certificate"]))
                assert all(dot(y, deck[i] + [int(moment[i][0] == m)]) >= 0 for i in kept)
                assert y[-1] <= 0 and dot(y, augmented_target) == Fraction(configuration["margin"]) < 0
                branch_dual_count += 1
            else:
                assert status == "rationally feasible"
                witness = configuration["witness"]
                assert len({i for i, value in witness}) == len(witness)
                total = [Fraction(0)] * len(augmented_target)
                for i, text in witness:
                    value = Fraction(text)
                    assert value >= 0 and (i == "slack" or i in kept)
                    column = [0] * len(target) + [-1] if i == "slack" else deck[i] + [int(moment[i][0] == m)]
                    for j, entry in enumerate(column):
                        total[j] += value * entry
                assert total == augmented_target
                primal_count += 1
        status = checked["status"]
        if status == "previously excluded":
            y = list(map(Fraction, checked["inherited_certificate"]))
            assert y[-1] == 0
            assert all(dot(y[:-1], child) >= 0 for child in deck)
            assert dot(y, augmented_target) == Fraction(checked["inherited_margin"]) < 0
            inherited_count += 1
            inherited_id.extend(manifest["source_id"])
        elif status == "rationally feasible maximum branch":
            assert "rationally feasible" in branch_status
            feasible_id.extend(manifest["source_id"])
        else:
            assert status == "newly excluded" and branch_status == ["infeasible"] * 5
            newly_excluded_id.extend(manifest["source_id"])
        statuses[status] += 1
        child_count += len(deck)
        report.append({"source_id": manifest["source_id"], "child_count": len(deck),
                       "status": status, "audited_branch_status": branch_status})

    assert sorted(inherited_id) == source["excluded_source_id"]
    assert sorted(feasible_id) == source["rationally_feasible_source_id"]
    assert dict(statuses) == result["status_count"]
    assert newly_excluded_id == result["newly_excluded_source_id"] == []
    assert result["undecided_source_id"] == []
    assert child_count == result["child_count"] == 243701
    assert len(removed) == result["square_sum_removed_at_maximum_count"] == 20
    assert len({tuple(r["source_id"]) for r in removed}) == result["parent_with_square_sum_removal_count"] == 20
    assert inherited_count == 195 and primal_count == 399
    signal.setitimer(signal.ITIMER_REAL, 0)
    elapsed = time.monotonic() - started
    audit = {
        "complete": True, "scope": "Independent full histogram enumeration and static audit of all 594 frozen results",
        "source_sha256": source_sha, "pair_sha256": pair_sha, "result_sha256": result_sha,
        "degree_result_sha256": degree_sha, "global_spectrum_count": 1718,
        "audited_parent_count": 594, "unprocessed_deck_count": 1124,
        "child_count": child_count, "inherited_certificate_count": inherited_count,
        "branch_primal_count": primal_count, "branch_dual_count": branch_dual_count,
        "newly_excluded_count": len(newly_excluded_id), "removed_child_count": len(removed),
        "deletion_decks_reenumerated": False, "linear_programs_rerun": False,
        "histogram_method": "Outer bounded counts plus n24,n27; solve n25,n26 exactly",
        "moment_method": "Full parent/child characteristic prefixes in x, Newton trace differences",
        "histogram_seconds": histogram_seconds, "elapsed_seconds": elapsed,
        "degree": degree_report, "removed_child": removed, "candidate": report,
    }
    (ROOT / "spectral_degree_moment_audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(f"PASS: {child_count} full-prefix moments; {inherited_count} inherited duals; {primal_count} branch witnesses")
    print(f"PASS: 20 removed child types, zero new exclusions; elapsed {elapsed:.3f}s")


if __name__ == "__main__":
    main()
