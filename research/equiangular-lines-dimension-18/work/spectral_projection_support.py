"""Bounded support-moment profile on the frozen 577-spectrum baseline.

No LP or production mutation.  A parent is excluded only when an ordinary
support obstruction holds or every retained complete projection branch fails.
Source 9 is reported separately as an independently discovered prior result.
"""

from collections import Counter
from fractions import Fraction as F
import hashlib
import json
from math import lcm
from pathlib import Path
import signal
import time


ROOT = Path(__file__).resolve().parent
BASELINE = "spectral_exclusion_summary_projection.json"
BASELINE_SHA = "7a69fcd670ab30fc462ddb01300700f05d92fa6e03fde3c41bc9bb6bb6b2d36a"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
INPUT = {}


def read(name, expected=None):
    raw = (ROOT / name).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert expected is None or digest == expected, name
    assert name not in INPUT or INPUT[name] == digest
    INPUT[name] = digest
    return json.loads(raw)


def rational(value):
    value = F(str(value))
    return int(value) if value.denominator == 1 else str(value)


def moment_support(degree, multiplicity, p1, p2):
    rank = degree * multiplicity
    original, strengthened = [], []
    table = []
    for k in range(60):
        ell = max(0, k - 18)
        r = k - rank - ell
        remaining_trace = 5 * ell - multiplicity * p1
        remaining_square = k * (k - 1) - 25 * ell - multiplicity * p2
        basic = r >= 0 and (
            remaining_trace == remaining_square == 0 if r == 0
            else r * remaining_square >= remaining_trace * remaining_trace
        )
        b = 5 * k - multiplicity * (p1 + 5 * degree)
        c = k * (k + 24) - multiplicity * (p2 + 10 * p1 + 25 * degree)
        psd = r >= 0 and k >= rank + 1 and (
            b == c == 0 if r == 0 else b >= 0 and b * b <= r * c and c <= b * b
        )
        if basic:
            original.append(k)
        if psd:
            strengthened.append(k)
        table.append([k, ell, r, remaining_trace, remaining_square, b, c, basic, psd])
    return original, strengthened, table


def projection_branch(baseline):
    retained = set(baseline["remaining_source_id"])
    ordinary_identity = {
        row["source_id"]: (row["ordinary_record_file"], row["ordinary_record_sha256"])
        for row in baseline["candidate"] if row["remain"]
    }
    branches = {}
    files = ["spectral_rank_one_general.json", "spectral_rank_one_odd.json",
             "spectral_rank_one_extension.json", "spectral_rank_one_last.json"]
    for name in files:
        data = read(name)
        if name == "spectral_rank_one_extension.json":
            audit = read("spectral_rank_one_extension_audit.json")
            assert audit["audit_complete"]
            assert audit["artifact_sha256"][name] == INPUT[name]
            completed = {row["source_id"]: row for row in audit["candidate"]}
            assert set(completed) == set(audit["completed_source_id"])
            assert set(completed) == {row["source_id"] for row in data["candidate"]}
            assert len(completed) == data["completed_count"] == audit["completed_count"] == 39
            assert not set(completed) & set(audit["unprocessed_source_id"])
            for row in completed.values():
                assert row["complete"] and row["base_certificate_coverage_complete"]
                assert row["primitive_support_certificate_coverage_complete"]
        else:
            assert data["assessment_complete"]
        for candidate in data["candidate"]:
            sid = candidate["source_id"]
            if sid not in retained:
                continue
            assert sid not in branches and not candidate["excluded"]
            assert (candidate["record_file"], candidate["record_sha256"]) == ordinary_identity[sid]
            indices = candidate["retained_joint_class_index_after_primitive_parity"] if (
                "retained_joint_class_index_after_primitive_parity" in candidate
            ) else candidate["rationally_feasible_joint_class_index"]
            if name == "spectral_rank_one_extension.json":
                assert indices == completed[sid]["retained_joint_class_index_after_primitive_parity"]
            branches[sid] = [{
                "family": "rank_one", "source_file": name, "joint_class_index": j,
                "allowed_deletion_index": candidate["joint_class"][j]["allowed_deletion_index"],
            } for j in indices]
    parity = read("spectral_rank_one_odd_parity.json")
    assert parity["assessment_complete"]
    for row in parity["branch"]:
        if row["source_id"] in retained and row["excluded"]:
            sid = row["source_id"]
            branches[sid] = [branch for branch in branches[sid]
                             if branch["joint_class_index"] != row["joint_class_index"]]
    tail = read("spectral_rank_one_tail.json")
    assert tail["assessment_complete"]
    for row in tail["candidate"]:
        sid = row["source_id"]
        if sid not in retained:
            continue
        assert sid not in branches and row["complete"]
        assert (row["ordinary_record_file"], row["ordinary_record_sha256"]) == ordinary_identity[sid]
        wrapper = read(row["record_file"], row["record_sha256"])
        candidate = wrapper["candidate"]
        assert wrapper["complete"] and not candidate["excluded"]
        assert (candidate["record_file"], candidate["record_sha256"]) == ordinary_identity[sid]
        branches[sid] = [{
            "family": "rank_one", "source_file": row["record_file"], "joint_class_index": j,
            "allowed_deletion_index": candidate["joint_class"][j]["allowed_deletion_index"],
        } for j in candidate["retained_joint_class_index_after_primitive_parity"]]
    assert len(branches) == baseline["remaining_simple_integer_count"] == 239
    assert all(branches.values())
    rank_two = read("spectral_low_rank_projection_screen.json")
    assert rank_two["assessment_complete"]
    rank_two_count = 0
    for row in rank_two["candidate"]:
        sid = row["source_id"]
        if sid not in retained:
            continue
        assert sid not in branches and row["complete"] and not row["excluded"]
        assert (row["ordinary_record_file"], row["ordinary_record_sha256"]) == ordinary_identity[sid]
        wrapper = read(row["record_file"], row["record_sha256"])
        candidate = wrapper["candidate"]
        assert wrapper["complete"] and candidate["complete"] and not candidate["excluded"]
        assert (candidate["ordinary_record_file"], candidate["ordinary_record_sha256"]) == ordinary_identity[sid]
        branches[sid] = [{
            "family": "rank_two", "source_file": row["record_file"], "joint_class_index": j,
            "allowed_deletion_index": candidate["joint_class"][j]["allowed_deletion_index"],
        } for j in candidate["rationally_feasible_joint_class_index"]]
        rank_two_count += 1
    assert rank_two_count == 80
    assert all(branches.values())
    return branches


def process_parent(meta, ordinary, item, cached, branch, ring, QQ, matrix, vector):
    t = ring.gen()
    assert cached["ordinary_record_sha256"] == meta["ordinary_record_sha256"]
    factors = []
    for row in cached["factor"]:
        f = ring(list(reversed(row["polynomial_descending"])))
        assert f.degree() == row["degree"] and f.leading_coefficient() == 1
        factors.append((f(2 * t + 11) / 2 ** f.degree(), row["multiplicity"]))
    factors.sort(key=lambda pair: (pair[0].degree(), tuple(reversed(pair[0].list()))))
    polynomial = ring(1)
    squarefree = t + 8
    for factor, multiplicity in factors:
        polynomial *= factor ** multiplicity
        squarefree *= factor
    assert polynomial == t * ring(list(reversed(item["coefficient"]))) / 2
    assert squarefree == ring(list(reversed([QQ(str(value)) for value in ordinary["squarefree"]])))
    assert sum(int(f.degree()) * int(m) for f, m in factors) == 18
    deck, target = ordinary["deck"], ordinary["target"]
    dimension = int(squarefree.degree())
    assert all(len(h) == dimension for h in deck)
    output = {
        "source_id": meta["source_id"], "ordinary_record_file": meta["ordinary_record_file"],
        "ordinary_record_sha256": meta["ordinary_record_sha256"],
        "deletion_deck_size": len(deck), "factor": [], "case": [],
    }
    numerator = []
    for f, m in factors:
        d, m = int(f.degree()), int(m)
        fx = 2 ** d * f((t - 11) / 2)
        assert fx.leading_coefficient() == 1 and all(value.denominator() == 1 for value in fx)
        coeff = [int(value) for value in reversed(fx.list())]
        p1 = -coeff[1]
        p2 = p1 * p1 - (2 * coeff[2] if d > 1 else 0)
        basic, allowed, table = moment_support(d, m, p1, p2)
        g = squarefree // f
        inverse = g.inverse_mod(f)
        coefficient = []
        value = inverse
        for j in range(dimension):
            coefficient.append(value[d - 1])
            value = (t * value) % f
        coefficient.reverse()
        scale = lcm(*(int(value.denominator()) for value in coefficient))
        functional = [int(scale * value) for value in coefficient]
        sparse = [(j, a) for j, a in enumerate(functional) if a]
        values = [sum(a * h[j] for j, a in sparse) for h in deck]
        assert min(values) >= 0
        assert sum(a * b for a, b in zip(functional, target)) == scale * d * m
        numerator.append(values)
        output["factor"].append({
            "factor_t_descending": [rational(value) for value in reversed(f.list())],
            "factor_x_descending": coeff, "degree": d, "multiplicity": m, "rank": d * m,
            "root_first_power_sum": p1, "root_second_power_sum": p2,
            "original_moment_allowed_support": basic,
            "psd_moment_allowed_support": allowed,
            "moment_table": table,
            "projection_diagonal_denominator": scale,
            "projection_diagonal_functional": functional,
            "cofactor_inverse_mod_factor": [rational(value) for value in reversed(inverse.list())],
        })
    cases = [{"family": "ordinary", "allowed_deletion_index": list(range(len(deck)))}] + branch
    for case in cases:
        indices = case["allowed_deletion_index"]
        assert indices and len(indices) == len(set(indices))
        record = dict(case)
        record["factor_support"] = []
        for index, factor in enumerate(output["factor"]):
            selected = [numerator[index][j] for j in indices]
            positive = [value for value in selected if value]
            trace = factor["rank"] * factor["projection_diagonal_denominator"]
            information = {
                "factor_index": index, "positive_deletion_type_count": len(positive),
                "zero_deletion_type_count": len(selected) - len(positive),
                "minimum_positive_numerator": min(positive) if positive else None,
                "maximum_positive_numerator": max(positive) if positive else None,
            }
            if not positive:
                lower, upper = 1, 0
            elif len(positive) == len(selected):
                lower = upper = 59
            else:
                lower = (trace + max(positive) - 1) // max(positive)
                upper = min(59, trace // min(positive))
            information["trace_support_interval"] = [lower, upper]
            possible = [k for k in factor["psd_moment_allowed_support"] if lower <= k <= upper]
            information["support_count_rowspace_test"] = "not attempted"
            if possible and 0 < len(positive) < len(selected) and len(indices) <= 64:
                support = vector(QQ, [int(value > 0) for value in selected])
                try:
                    dual = matrix(QQ, [deck[j] for j in indices]).solve_right(support)
                    assert all(sum(a * b for a, b in zip(dual, deck[j])) == int(numerator[index][j] > 0)
                               for j in indices)
                    forced = sum(a * b for a, b in zip(dual, target))
                    information["support_count_rowspace_test"] = "exactly forced"
                    information["support_count_linear_functional"] = list(map(rational, dual))
                    information["forced_support_count"] = rational(forced)
                    possible = [k for k in possible if k == forced]
                except ValueError:
                    information["support_count_rowspace_test"] = "not in row space"
            information["remaining_integer_support"] = possible
            information["excluded"] = not possible
            record["factor_support"].append(information)
        record["excluded"] = any(row["excluded"] for row in record["factor_support"])
        output["case"].append(record)
    output["ordinary_support_excluded"] = output["case"][0]["excluded"]
    output["projection_branch_count"] = len(branch)
    output["all_projection_branches_support_excluded"] = bool(branch) and all(
        row["excluded"] for row in output["case"][1:]
    )
    output["parent_excluded"] = output["ordinary_support_excluded"] or output["all_projection_branches_support_excluded"]
    output["already_known_source_9"] = meta["source_id"] == 9
    output["complete"] = True
    return output


def timeout(signum, frame):
    raise TimeoutError("Eight-CPU-second profile allowance expired")


def main():
    started = time.process_time()
    signal.signal(signal.SIGPROF, timeout)
    signal.setitimer(signal.ITIMER_PROF, 8)
    result = {
        "scope": "Frozen B17 577 remaining parents; ordinary full decks and every retained rank-one/rank-two branch",
        "baseline_file": BASELINE, "baseline_sha256": BASELINE_SHA,
        "candidate": [], "complete": False, "budget_cpu_seconds": 8,
        "prior_failed_preparation_cpu_upper_bound": 8,
        "total_authorized_cpu_upper_bound": 20,
        "lp_or_production_solver_run": False,
        "rowspace_support_test_maximum_deletion_types": 64,
        "known_prior_source_id_not_counted_as_new": [9],
    }
    current = None
    try:
        from sage.all import QQ, PolynomialRing, matrix, vector

        baseline = read(BASELINE, BASELINE_SHA)
        source = read("spectral_general_enum.json", SOURCE_SHA)
        cached_profile = read("spectral_resultant_squareclass_profile.json", "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff")
        cached_audit = read("spectral_resultant_squareclass_profile_audit.json", "6849ac7fd8edaa4ef09ebc785a50592ce1e0fbf09714ca74f8cd53961c8711d9")
        assert cached_audit["audit_complete"] and cached_audit["artifact_sha256"][
            "spectral_resultant_squareclass_profile.json"
        ] == INPUT["spectral_resultant_squareclass_profile.json"]
        assert cached_profile["factor_profile_complete"]
        cached = {row["source_id"]: row for row in cached_profile["candidate"]}
        assert set(cached) == set(baseline["remaining_source_id"])
        assert baseline["summary_complete"] and baseline["remaining_count"] == 577
        assert source["complete"] and baseline["source_sha256"] == SOURCE_SHA
        branches = projection_branch(baseline)
        records = []
        for meta in baseline["candidate"]:
            if meta["remain"]:
                ordinary = read(meta["ordinary_record_file"], meta["ordinary_record_sha256"])
                assert ordinary["complete"] and ordinary["configuration"]["status"] == "rationally feasible"
                item = source["polynomial"][meta["source_id"] - 1]
                assert item["coefficient"] == meta["F_coefficient_descending"] == ordinary["F_coefficient"]
                records.append((meta, ordinary, item))
        records.sort(key=lambda row: (row[1]["deck_size"], row[0]["source_id"]))
        result["planned_source_id"] = [row[0]["source_id"] for row in records]
        result["planned_rank_one_parent_count"] = 239
        result["planned_rank_two_parent_count"] = 80
        result["planned_ordinary_deletion_type_count"] = sum(row[1]["deck_size"] for row in records)
        ring = PolynomialRing(QQ, "t")
        for meta, ordinary, item in records:
            current = meta["source_id"]
            result["candidate"].append(process_parent(meta, ordinary, item, cached[current], branches.get(current, []), ring, QQ, matrix, vector))
        result["complete"] = True
    except TimeoutError:
        result["interrupted_source_id"] = current
    except Exception as error:
        result["interrupted_source_id"] = current
        result["preparation_or_parent_error"] = type(error).__name__ + ": " + str(error)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    result["input_sha256"] = INPUT
    result["completed_source_id"] = [row["source_id"] for row in result["candidate"]]
    result["completed_count"] = len(result["candidate"])
    result["pending_source_id"] = [sid for sid in result.get("planned_source_id", [])
                                   if sid not in set(result["completed_source_id"])]
    result["support_excluded_source_id"] = [row["source_id"] for row in result["candidate"] if row["parent_excluded"]]
    result["new_support_excluded_source_id"] = [sid for sid in result["support_excluded_source_id"] if sid != 9]
    result["excluded_projection_branch_count"] = sum(row["excluded"] for candidate in result["candidate"]
                                                    for row in candidate["case"][1:])
    result["elapsed_cpu_seconds"] = time.process_time() - started
    (ROOT / "spectral_projection_support.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print(json.dumps({k: result[k] for k in (
        "complete", "completed_count", "support_excluded_source_id", "new_support_excluded_source_id",
        "excluded_projection_branch_count", "elapsed_cpu_seconds"
    )}))
    if "preparation_or_parent_error" in result:
        print(result["preparation_or_parent_error"])


if __name__ == "__main__":
    main()
