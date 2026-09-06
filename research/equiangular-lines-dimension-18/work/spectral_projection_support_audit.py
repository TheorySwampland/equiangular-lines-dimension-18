"""Independent bounded support audit; no factoring, producer import, or LP."""

from collections import Counter
from fractions import Fraction as F
import hashlib
import json
from math import lcm
from pathlib import Path
import signal
import time


ROOT = Path(__file__).resolve().parent
RESULT_SHA = "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64"
BASELINE_SHA = "7a69fcd670ab30fc462ddb01300700f05d92fa6e03fde3c41bc9bb6bb6b2d36a"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
FAILED_STARTUP_CPU_UPPER_BOUND = 0.3
EXECUTION_CPU_LIMIT = 3.6


def dot(a, b):
    assert len(a) == len(b)
    return sum(x * y for x, y in zip(a, b))


def trim(a):
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a


def multiply(a, b):
    result = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            result[i + j] += x * y
    return trim(result)


def divide(a, b):
    a = list(map(F, a))
    quotient = [F(0)] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b) and any(a):
        position, scale = len(a) - len(b), a[-1] / b[-1]
        quotient[position] += scale
        for j, value in enumerate(b):
            a[position + j] -= scale * value
        trim(a)
    return trim(quotient), trim(a)


def shifted_factor(descending):
    result = [0]
    for value in descending:
        result = multiply(result, [11, 2])
        result[0] += value
    return [F(value, 2 ** (len(descending) - 1)) for value in result]


def moments(factor, cache):
    d, m = factor["degree"], factor["multiplicity"]
    coefficient = factor["factor_x_descending"]
    assert len(coefficient) == d + 1 and coefficient[0] == 1 and m > 0
    p1 = -coefficient[1]
    p2 = coefficient[1] ** 2 - (2 * coefficient[2] if d > 1 else 0)
    assert factor["rank"] == d * m <= 18
    assert (p1, p2) == (factor["root_first_power_sum"], factor["root_second_power_sum"])
    key = (d, m, p1, p2)
    if key not in cache:
        basic, strong, table = [], [], []
        for k in range(60):
            ell, r = max(k - 18, 0), min(k, 18) - d * m
            first, second = 5 * ell - m * p1, k * (k - 1) - 25 * ell - m * p2
            b, c = first + 5 * r, second + 10 * first + 25 * r
            original = (r == 0 and first == second == 0) or (r > 0 and r * second >= first ** 2)
            shifted = k > d * m and ((r == 0 and b == c == 0) or
                       (r > 0 and b >= 0 and b * b <= r * c and c <= b * b))
            if original:
                basic.append(k)
            if shifted:
                strong.append(k)
            table.append([k, ell, r, first, second, b, c, original, shifted])
        cache[key] = (basic, strong, table)
    basic, strong, table = cache[key]
    assert basic == factor["original_moment_allowed_support"]
    assert strong == factor["psd_moment_allowed_support"] and table == factor["moment_table"]


def build_branches(get, baseline):
    meta = {row["source_id"]: row for row in baseline["candidate"] if row["remain"]}
    branches, bindings = {}, set()

    def bind(sid, name, sha):
        assert name == meta[sid]["ordinary_record_file"]
        assert sha == meta[sid]["ordinary_record_sha256"]
        bindings.add(sid)

    extension_unprocessed = set()
    for name in ("spectral_rank_one_general.json", "spectral_rank_one_odd.json",
                 "spectral_rank_one_extension.json", "spectral_rank_one_last.json"):
        assert name in baseline["input_sha256"]
        data = get(name, baseline["input_sha256"][name])
        if name == "spectral_rank_one_extension.json":
            audit = get("spectral_rank_one_extension_audit.json")
            assert audit["audit_complete"] and audit["artifact_sha256"][name] == get.digest[name]
            checked = {row["source_id"]: row for row in audit["candidate"]}
            assert len(checked) == audit["completed_count"] == data["completed_count"] == 39
            assert set(checked) == set(audit["completed_source_id"]) == {row["source_id"] for row in data["candidate"]}
            extension_unprocessed = set(audit["unprocessed_source_id"])
            assert not extension_unprocessed & set(checked)
            assert all(row["complete"] and row["base_certificate_coverage_complete"] and
                       row["primitive_support_certificate_coverage_complete"] for row in checked.values())
        else:
            assert data["assessment_complete"]
        for row in data["candidate"]:
            sid = row["source_id"]
            if sid not in meta:
                continue
            assert sid not in branches and not row["excluded"]
            bind(sid, row["record_file"], row["record_sha256"])
            selected = row.get("retained_joint_class_index_after_primitive_parity")
            if selected is None:
                selected = row["rationally_feasible_joint_class_index"]
            if name == "spectral_rank_one_extension.json":
                assert selected == checked[sid]["retained_joint_class_index_after_primitive_parity"]
            branches[sid] = [
                ("rank_one", name, j, tuple(row["joint_class"][j]["allowed_deletion_index"])) for j in selected]
    parity = get("spectral_rank_one_odd_parity.json", baseline["input_sha256"]["spectral_rank_one_odd_parity.json"])
    assert parity["assessment_complete"]
    for row in parity["branch"]:
        sid = row["source_id"]
        if sid in meta and row["excluded"]:
            branches[sid] = [entry for entry in branches[sid] if entry[2] != row["joint_class_index"]]
    tail = get("spectral_rank_one_tail.json", baseline["input_sha256"]["spectral_rank_one_tail.json"])
    assert tail["assessment_complete"]
    assert extension_unprocessed <= {row["source_id"] for row in tail["candidate"] if row["complete"]}
    for row in tail["candidate"]:
        sid = row["source_id"]
        if sid not in meta:
            continue
        assert row["complete"] and sid not in branches
        bind(sid, row["ordinary_record_file"], row["ordinary_record_sha256"])
        wrapper = get(row["record_file"], row["record_sha256"])
        item = wrapper["candidate"]
        assert wrapper["complete"] and not item["excluded"] and item["source_id"] == sid
        bind(sid, item["record_file"], item["record_sha256"])
        branches[sid] = [
            ("rank_one", row["record_file"], j, tuple(item["joint_class"][j]["allowed_deletion_index"]))
            for j in item["retained_joint_class_index_after_primitive_parity"]]
    assert len(branches) == baseline["remaining_simple_integer_count"] == 239 and all(branches.values())
    rank_two = get("spectral_low_rank_projection_screen.json", baseline["input_sha256"]["spectral_low_rank_projection_screen.json"])
    assert rank_two["assessment_complete"]
    rank_two_parent_count = 0
    for row in rank_two["candidate"]:
        sid = row["source_id"]
        if sid not in meta:
            continue
        assert row["complete"] and not row["excluded"] and sid not in branches
        bind(sid, row["ordinary_record_file"], row["ordinary_record_sha256"])
        wrapper = get(row["record_file"], row["record_sha256"])
        item = wrapper["candidate"]
        assert wrapper["complete"] and item["complete"] and not item["excluded"]
        bind(sid, item["ordinary_record_file"], item["ordinary_record_sha256"])
        branches[sid] = [
            ("rank_two", row["record_file"], j, tuple(item["joint_class"][j]["allowed_deletion_index"]))
            for j in item["rationally_feasible_joint_class_index"]]
        rank_two_parent_count += 1
    assert rank_two_parent_count == 80 and len(bindings) == 319 and all(branches.values())
    return branches


def audit_parent(record, meta, original, cached, cached_audit, branch, get, moment_cache, functional_cache):
    sid = record["source_id"]
    assert record["complete"] and sid == meta["source_id"]
    name, sha = meta["ordinary_record_file"], meta["ordinary_record_sha256"]
    assert record["ordinary_record_file"] == name and record["ordinary_record_sha256"] == sha
    ordinary = get(name, sha)
    assert ordinary["complete"] and ordinary["configuration"]["status"] == "rationally feasible"
    assert ordinary["F_coefficient"] == meta["F_coefficient_descending"] == original["coefficient"]
    assert cached["ordinary_record_file"] == name and cached["ordinary_record_sha256"] == sha
    assert cached_audit["complete"] and cached_audit["minimal_polynomial_and_factor_product_verified"]
    assert cached["factor"] == cached_audit["factor"]
    deck, target = ordinary["deck"], ordinary["target"]
    assert len(deck) == ordinary["deck_size"] == record["deletion_deck_size"]
    squarefree = list(map(F, reversed(ordinary["squarefree"])))
    dimension = len(squarefree) - 1
    assert len(target) == dimension and all(len(row) == dimension for row in deck)
    assert target[0] == 59 and all(row[0] == 1 for row in deck)
    declared = {(tuple(row["polynomial_descending"]), row["multiplicity"]) for row in cached["factor"]}
    actual = {(tuple(row["factor_x_descending"]), row["multiplicity"]) for row in record["factor"]}
    assert actual == declared and len(actual) == len(record["factor"])
    characteristic, radical = [F(1)], [F(8), F(1)]
    factor_poly = []
    for factor in record["factor"]:
        f = list(map(F, reversed(factor["factor_t_descending"])))
        assert f == shifted_factor(factor["factor_x_descending"])
        assert len(f) == factor["degree"] + 1 and f[-1] == 1
        factor_poly.append(f)
        radical = multiply(radical, f)
        for _ in range(factor["multiplicity"]):
            characteristic = multiply(characteristic, f)
        moments(factor, moment_cache)
    assert radical == squarefree
    assert characteristic == trim([F(0)] + [F(value, 2) for value in reversed(original["coefficient"])])
    assert sum(row["rank"] for row in record["factor"]) == 18

    numerator = []
    for f, factor in zip(factor_poly, record["factor"]):
        scale = factor["projection_diagonal_denominator"]
        functional = factor["projection_diagonal_functional"]
        assert type(scale) is int and scale > 0 and len(functional) == dimension
        assert all(type(value) is int for value in functional)
        inverse = list(map(F, reversed(factor["cofactor_inverse_mod_factor"])))
        key = (tuple(squarefree), tuple(f), tuple(inverse), scale, tuple(functional))
        if key not in functional_cache:
            cofactor, remainder = divide(squarefree, f)
            assert remainder == [0]
            assert divide(multiply(cofactor, inverse), f)[1] == [1]
            d = len(f) - 1
            state = inverse + [F(0)] * (d - len(inverse))
            assert len(state) == d
            coefficient = []
            for _ in range(dimension):
                coefficient.append(state[-1])
                leading = state[-1]
                state = [F(0)] + state[:-1]
                state = [value - leading * entry for value, entry in zip(state, f[:-1])]
            assert [F(value, scale) for value in functional] == list(reversed(coefficient))
            functional_cache.add(key)
        sparse = [(j, value) for j, value in enumerate(functional) if value]
        values = [sum(value * row[j] for j, value in sparse) for row in deck]
        assert min(values) >= 0 and max(values) <= scale
        assert dot(functional, target) == scale * factor["rank"]
        numerator.append(values)

    expected_case = [("ordinary", None, None, tuple(range(len(deck))))] + branch
    actual_case = [(row["family"], row.get("source_file"), row.get("joint_class_index"),
                    tuple(row["allowed_deletion_index"])) for row in record["case"]]
    assert actual_case == expected_case
    forced_count, unchecked_negative_rowspace, excluded_branches = 0, 0, 0
    for case_index, case in enumerate(record["case"]):
        indices = case["allowed_deletion_index"]
        assert indices and len(indices) == len(set(indices)) and all(0 <= j < len(deck) for j in indices)
        assert len(case["factor_support"]) == len(record["factor"])
        failures = []
        for j, (factor, info) in enumerate(zip(record["factor"], case["factor_support"])):
            assert info["factor_index"] == j
            values = [numerator[j][index] for index in indices]
            positive = [value for value in values if value]
            assert info["positive_deletion_type_count"] == len(positive)
            assert info["zero_deletion_type_count"] == len(values) - len(positive)
            assert info["minimum_positive_numerator"] == (min(positive) if positive else None)
            assert info["maximum_positive_numerator"] == (max(positive) if positive else None)
            trace = factor["rank"] * factor["projection_diagonal_denominator"]
            if not positive:
                interval = [1, 0]
            elif len(positive) == len(values):
                interval = [59, 59]
            else:
                interval = [(trace + max(positive) - 1) // max(positive), min(59, trace // min(positive))]
            assert info["trace_support_interval"] == interval
            possible = [k for k in factor["psd_moment_allowed_support"] if interval[0] <= k <= interval[1]]
            state = info["support_count_rowspace_test"]
            if state == "exactly forced":
                assert possible and 0 < len(positive) < len(values) and len(indices) <= 64
                dual = list(map(F, info["support_count_linear_functional"]))
                denominator = lcm(*(value.denominator for value in dual))
                integer = [int(denominator * value) for value in dual]
                assert all(dot(integer, deck[index]) == denominator * (numerator[j][index] > 0) for index in indices)
                forced = F(dot(integer, target), denominator)
                assert forced == F(info["forced_support_count"])
                possible = [k for k in possible if k == forced]
                forced_count += 1
            else:
                assert state in ("not attempted", "not in row space")
                if state == "not in row space":
                    assert possible and 0 < len(positive) < len(values) and len(indices) <= 64
                    unchecked_negative_rowspace += 1
                # An unsuccessful optional search contributes no constraint.
            assert possible == info["remaining_integer_support"]
            assert info["excluded"] == (not possible)
            failures.append(not possible)
        assert case["excluded"] == any(failures)
        if case_index and case["excluded"]:
            excluded_branches += 1
    ordinary_failed = record["case"][0]["excluded"]
    all_failed = bool(branch) and all(row["excluded"] for row in record["case"][1:])
    assert record["projection_branch_count"] == len(branch)
    assert record["ordinary_support_excluded"] == ordinary_failed
    assert record["all_projection_branches_support_excluded"] == all_failed
    assert record["parent_excluded"] == (ordinary_failed or all_failed)
    assert record["already_known_source_9"] == (sid == 9)
    return {"source_id": sid, "parent_excluded": record["parent_excluded"],
            "factor_count": len(record["factor"]), "ordinary_deletion_type_count": len(deck),
            "projection_branch_count": len(branch), "excluded_projection_branch_count": excluded_branches,
            "verified_support_rowspace_witness_count": forced_count,
            "unsuccessful_rowspace_searches_not_repeated": unchecked_negative_rowspace,
            "audit": "pass"}


def timeout(signum, frame):
    raise TimeoutError("Remaining audit CPU allowance expired")


def main():
    started = time.process_time()
    signal.signal(signal.SIGPROF, timeout)
    signal.setitimer(signal.ITIMER_PROF, EXECUTION_CPU_LIMIT)
    audited, loaded, digests = [], {}, {}
    result, complete, coverage, failure = None, False, False, None
    try:
        raw = (ROOT / "spectral_projection_support.json").read_bytes()
        assert hashlib.sha256(raw).hexdigest() == RESULT_SHA
        result = json.loads(raw)
        manifest = result["input_sha256"]

        def get(name, expected=None):
            assert name in manifest
            expected = expected or manifest[name]
            assert expected == manifest[name]
            if name not in loaded:
                body = (ROOT / name).read_bytes()
                digest = hashlib.sha256(body).hexdigest()
                assert digest == expected, name
                digests[name] = digest
                loaded[name] = json.loads(body)
            return loaded[name]

        get.digest = digests
        baseline = get(result["baseline_file"], BASELINE_SHA)
        for name in set(manifest) & set(baseline["input_sha256"]):
            assert manifest[name] == baseline["input_sha256"][name], name
        source = get("spectral_general_enum.json", SOURCE_SHA)
        assert result["baseline_sha256"] == BASELINE_SHA and baseline["source_sha256"] == SOURCE_SHA
        assert baseline["summary_complete"] and source["complete"] and result["complete"]
        meta = {row["source_id"]: row for row in baseline["candidate"] if row["remain"]}
        assert len(meta) == baseline["remaining_count"] == 577
        assert set(meta) == set(baseline["remaining_source_id"])
        assert result["completed_count"] == len(result["candidate"]) == 577
        assert result["completed_source_id"] == result["planned_source_id"] and result["pending_source_id"] == []
        assert result["completed_source_id"] == [row["source_id"] for row in result["candidate"]]
        assert set(meta) == set(result["completed_source_id"])
        assert result["planned_rank_one_parent_count"] == 239 and result["planned_rank_two_parent_count"] == 80
        branches = build_branches(get, baseline)
        profile = get("spectral_resultant_squareclass_profile.json")
        prior_audit = get("spectral_resultant_squareclass_profile_audit.json")
        assert prior_audit["audit_complete"] and prior_audit["factor_profile_complete"]
        assert prior_audit["artifact_sha256"]["spectral_resultant_squareclass_profile.json"] == digests["spectral_resultant_squareclass_profile.json"]
        cached = {row["source_id"]: row for row in profile["candidate"]}
        checked = {row["source_id"]: row for row in prior_audit["candidate"]}
        assert set(meta) <= set(cached) and set(meta) <= set(checked)
        assert result["planned_ordinary_deletion_type_count"] == sum(row["deletion_deck_size"] for row in result["candidate"]) == 474885
        assert result["known_prior_source_id_not_counted_as_new"] == [9]
        coverage = True
        # Complete the exclusion certificates before spending time on retained profiles.
        ordered = sorted(result["candidate"], key=lambda row: (not row["parent_excluded"], row["deletion_deck_size"], row["source_id"]))
        moment_cache, functional_cache = {}, set()
        for record in ordered:
            sid = record["source_id"]
            audited.append(audit_parent(record, meta[sid], source["polynomial"][sid - 1],
                                        cached[sid], checked[sid], branches.get(sid, []),
                                        get, moment_cache, functional_cache))
        assert sum(row["ordinary_deletion_type_count"] for row in audited) == 474885
        failures = {row["source_id"] for row in audited if row["parent_excluded"]}
        assert failures == set(result["support_excluded_source_id"])
        assert failures - {9} == set(result["new_support_excluded_source_id"])
        assert sum(row["excluded_projection_branch_count"] for row in audited) == result["excluded_projection_branch_count"] == 219
        for name, expected in manifest.items():
            if name not in digests:
                assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
                digests[name] = expected
        complete = True
    except TimeoutError:
        pass
    except Exception as error:
        failure = f"{type(error).__name__}: {error}"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    verified_exclusions = sorted(row["source_id"] for row in audited if row["parent_excluded"])
    claimed_new = set(result["new_support_excluded_source_id"]) if result else set()
    output = {
        "audit": "failed" if failure else "pass" if complete else "partial", "audit_complete": complete,
        "failure": failure,
        "source_sha256": RESULT_SHA,
        "audit_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "method": "Independent standard-library polynomial identities, exact projector functionals, integer moment tables, all support intervals and supplied rowspace witnesses; no factoring or LP",
        "branch_source_coverage_and_ordinary_index_binding_checked": coverage,
        "completed_parent_count": len(audited), "candidate": audited,
        "verified_support_excluded_source_id": verified_exclusions,
        "verified_new_support_excluded_source_id": sorted(set(verified_exclusions) - {9}),
        "all_claimed_new_exclusions_independently_verified": bool(not failure and coverage and claimed_new <= set(verified_exclusions)),
        "verified_input_sha256": digests,
        "unsuccessful_optional_rowspace_searches_repeated": False,
        "limitation": "Unsuccessful rowspace searches add no constraint and are not rerun; prior complete factor and branch audits are used as frozen coverage certificates",
        "budget_cpu_seconds": 4, "failed_startup_cpu_upper_bound": FAILED_STARTUP_CPU_UPPER_BOUND,
        "execution_cpu_limit": EXECUTION_CPU_LIMIT, "elapsed_cpu_seconds": time.process_time() - started,
    }
    (ROOT / "spectral_projection_support_audit.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items() if key not in ("candidate", "verified_input_sha256")}), flush=True)


if __name__ == "__main__":
    main()
