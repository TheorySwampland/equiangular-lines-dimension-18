"""Bounded B19 refinement of the 22 frozen norm-screen survivors only.

Run --stage profile first: one actual exact comparison per parent, no LP.
After inspecting that profile, --stage screen refines all 24 old feasible
branches, saves elementary field certificates and full-coefficient LP evidence.
An uncertified nonsquare comparison conservatively preserves the whole branch.
"""

import time

STARTED_CPU = time.process_time()

import argparse
from fractions import Fraction
import hashlib
import json
from math import isqrt, lcm
from pathlib import Path
import signal


class BudgetExpired(BaseException):
    pass


def digest(data):
    return hashlib.sha256(data).hexdigest()


def vector(value, degree):
    return [[int(value[i].numerator()), int(value[i].denominator())] for i in range(degree)]


def eval_mod(poly, point, prime):
    result = 0
    for coefficient in reversed(poly):
        result = (result * point + int(coefficient)) % prime
    return result


def certify_configuration(configuration, allowed, deck, target):
    if configuration["status"] == "rationally feasible":
        witness = [(index, Fraction(value)) for index, value in configuration["witness"]]
        assert len(witness) == len({index for index, value in witness})
        assert all(index in allowed and value > 0 for index, value in witness)
        assert sum(value for index, value in witness) == 59
        assert all(sum(value * deck[index][j] for index, value in witness) == expected
                   for j, expected in enumerate(target))
    else:
        assert configuration["status"] == "infeasible"
        y = configuration["certificate"]
        assert len(y) == len(target) and all(type(value) is int for value in y)
        assert all(sum(value * coefficient for value, coefficient in zip(y, deck[index])) >= 0
                   for index in allowed)
        margin = sum(value * coefficient for value, coefficient in zip(y, target))
        assert margin < 0 and margin == Fraction(configuration["margin"])


def load_scope(work, result):
    expected = {
        "spectral_resultant_squareclass_screen.json": "f4038c6669839be0f928b5cf509ec0cb2cd5eec6ff595d1ffa0f6825488f1219",
        "spectral_resultant_squareclass_screen.py": "c1ed623d44a5d8489f78eb71ede8fa222664494dcbc4da8f7126b753e741d8ef",
        "spectral_resultant_squareclass_screen_audit.json": "6ad0ee29fe8053ea5b9c2065ed186eb18dd3262bd306115944217889cde820be",
        "spectral_resultant_squareclass_screen_audit.py": "91b1323090ea73ffdd649901aed6888e8ac0b6fa883eb0a84f2e9cba6fce3525",
        "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
        "spectral_number_field_squareclass.md": "1db48917791d8b2fbf8395af0dc80e27c47a7fd90169107aae10b077b62355fe",
        "spectral_number_field_squareclass_profile.py": "4bc755dcc0864d315e8c801c8fa7fc90a3d894f8d2f0e3edcb226cd7996a7700",
        "spectral_number_field_squareclass_profile.json": "aefe07d53a25bc15dfda2e36816ee570f92a5dbb9e2517df7cf930b262629060",
        "spectral_number_field_squareclass_audit.py": "bc497a9b7e7014db7588102083a51e37d14affa8ac195601cd8191891814c937",
        "spectral_number_field_squareclass_audit.json": "d125e65ef1300a3a9fea8440ed28227280f2fd7b9278e64835d11f8dac245729",
        "upper_spectrum.py": "b8575a3cdfb3ca2dd29057fe928b4c78cfd12265f7c648f57d42c8214dae03c4",
    }
    raw = {name: (work / name).read_bytes() for name in expected}
    assert {name: digest(data) for name, data in raw.items()} == expected
    result["input_sha256"].update(expected)
    manifest = json.loads(raw["spectral_resultant_squareclass_screen.json"])
    audit = json.loads(raw["spectral_resultant_squareclass_screen_audit.json"])
    assert manifest["assessment_complete"] and manifest["fragment_complete"]
    assert audit["audit_complete"] and audit["audited_assessment_complete"]
    assert audit["artifact_sha256"]["spectral_resultant_squareclass_screen.json"] == expected["spectral_resultant_squareclass_screen.json"]
    assert manifest["retained_source_id"] == audit["retained_source_id"] and len(manifest["retained_source_id"]) == 22
    assert manifest["rationally_feasible_joint_class_count"] == audit["verified_rational_witness_count"] == 24
    assert manifest["deletion_type_count_after_feasible_joint_class_union"] == audit["deletion_type_count_after_feasible_joint_class_union"] == 329
    metadata = {row["source_id"]: row for row in json.loads(raw["spectral_resultant_squareclass_profile.json"])["candidate"]}
    selected = [row for row in manifest["candidate"] if not row["excluded"]]
    assert sorted(row["source_id"] for row in selected) == manifest["retained_source_id"]
    result["selected_source_id"] = [row["source_id"] for row in selected]
    result["selected_parent_count"] = 22
    result["old_feasible_branch_count"] = 24
    result["old_feasible_branch_type_union_count"] = 329
    result["inherited_excluded_norm_source_id"] = manifest["excluded_source_id"]
    scope = []
    for row in selected:
        record_raw = (work / row["record_file"]).read_bytes()
        assert digest(record_raw) == row["record_sha256"] == audit["checkpoint_sha256"][row["record_file"]]
        ordinary_raw = (work / row["ordinary_record_file"]).read_bytes()
        assert digest(ordinary_raw) == row["ordinary_record_sha256"] == audit["ordinary_record_sha256"][row["ordinary_record_file"]]
        result["input_sha256"][row["record_file"]] = row["record_sha256"]
        result["input_sha256"][row["ordinary_record_file"]] = row["ordinary_record_sha256"]
        record = json.loads(record_raw)
        candidate = record["candidate"]
        ordinary = json.loads(ordinary_raw)
        assert record["complete"] and candidate["complete"] and not candidate["excluded"] and ordinary["complete"]
        assert record["source_id"] == candidate["source_id"] == row["source_id"]
        assert len(candidate["factor_profile"]) == 1 and row["simple_factor_count"] == 1
        factor = candidate["factor_profile"][0]["factor"]
        meta = metadata[row["source_id"]]
        assert factor["simple"] and factor["multiplicity"] == 1 and factor in meta["factor"]
        assert factor["degree"] in (3, 4, 5, 6) and meta["high_degree_only"]
        assert meta["ordinary_record_file"] == row["ordinary_record_file"] and meta["ordinary_record_sha256"] == row["ordinary_record_sha256"]
        feasible = candidate["rationally_feasible_joint_class_index"]
        assert feasible == [i for i, branch in enumerate(candidate["joint_class"])
                            if branch["configuration"]["status"] == "rationally feasible"]
        union = sorted({i for j in feasible for i in candidate["joint_class"][j]["allowed_deletion_index"]})
        assert union == candidate["deletion_index_after_feasible_joint_class_union"]
        assert len(union) == row["deletion_type_count_after_feasible_joint_class_union"]
        for index in feasible:
            branch = candidate["joint_class"][index]
            certify_configuration(branch["configuration"], branch["allowed_deletion_index"], ordinary["deck"], ordinary["target"])
        scope.append({"metadata": row, "candidate": candidate, "ordinary": ordinary, "factor": factor,
                      "feasible": feasible, "union": union})
    assert sum(len(row["feasible"]) for row in scope) == 24
    assert sum(len(row["union"]) for row in scope) == 329
    return scope


def prepare_field(entry, ring, NumberField):
    started = time.process_time()
    x = ring.gen()
    candidate, ordinary, factor = entry["candidate"], entry["ordinary"], entry["factor"]
    degree = candidate["distinct_eigenvalue_count"] - 1
    q = ring(list(reversed(factor["polynomial_descending"])))
    field = NumberField(q, "theta")
    theta = field.gen()
    h = {index: 2 ** degree * ring(list(reversed(ordinary["deck"][index])))((x - 11) / 2)
         for index in entry["union"]}
    assert all(poly.is_monic() and all(c.denominator() == 1 for c in poly) for poly in h.values())
    value = {index: poly(theta) for index, poly in h.items()}
    old_diagonal = candidate["factor_profile"][0]["diagonal"]
    assert all(int(alpha.norm()) == old_diagonal[index]["resultant"] for index, alpha in value.items())
    return {"field": field, "q": q, "h": h, "value": value,
            "degree": int(q.degree()), "discriminant": int(q.discriminant()),
            "residue_root_cache": None, "preparation_cpu_seconds": time.process_time() - started}


def nonsquare_certificate(data, index, representative, ratio):
    if data["residue_root_cache"] is None:
        candidates = []
        q = data["q"]
        for p in range(3, 258, 2):
            if any(p % divisor == 0 for divisor in range(3, isqrt(p) + 1, 2)):
                continue
            if data["discriminant"] % p == 0:
                continue
            for point in range(p):
                if eval_mod(q.list(), point, p) == 0:
                    derivative = eval_mod(q.derivative().list(), point, p)
                    assert derivative
                    candidates.append((p, point, derivative))
        data["residue_root_cache"] = candidates
    denominator_lcm = lcm(*(int(ratio[i].denominator()) for i in range(data["degree"])))
    for p, point, derivative in data["residue_root_cache"]:
        if denominator_lcm % p == 0:
            continue
        numerator = eval_mod(data["h"][index].list(), point, p)
        denominator = eval_mod(data["h"][representative].list(), point, p)
        if not numerator or not denominator:
            continue
        residue = numerator * pow(denominator, -1, p) % p
        if pow(residue, (p - 1) // 2, p) == p - 1:
            return {"prime": p, "root": point, "factor_derivative_residue": derivative,
                    "numerator_residue": numerator, "denominator_residue": denominator,
                    "ratio_residue": residue, "euler_power_residue": p - 1,
                    "ratio_coefficient_denominator_lcm": denominator_lcm}
    return None


def compare(data, index, representative):
    started = time.process_time()
    value = data["value"]
    assert value[index] and value[representative]
    ratio = value[index] / value[representative]
    assert ratio * value[representative] == value[index]
    algorithm_started = time.process_time()
    square, beta = ratio.is_square(root=True)
    algorithm_cpu = time.process_time() - algorithm_started
    record = {"deletion_index": index, "representative_deletion_index": representative,
              "ratio_ascending_rational_coefficient": vector(ratio, data["degree"]),
              "is_square_in_number_field": bool(square),
              "exact_square_decision_cpu_seconds": algorithm_cpu}
    if square:
        assert beta is not None and beta ** 2 == ratio
        record["square_root_ascending_rational_coefficient"] = vector(beta, data["degree"])
        record["independent_certificate_available"] = True
    else:
        assert beta is None
        certificate = nonsquare_certificate(data, index, representative, ratio)
        record["odd_prime_nonsquare_certificate"] = certificate
        record["independent_certificate_available"] = certificate is not None
    record["elapsed_cpu_seconds"] = time.process_time() - started
    return record


def run_profile(scope, ring, NumberField, result):
    for entry in scope:
        source_id = entry["candidate"]["source_id"]
        result["active_source_id"] = source_id
        started = time.process_time()
        data = prepare_field(entry, ring, NumberField)
        old_index = entry["feasible"][0]
        branch = entry["candidate"]["joint_class"][old_index]
        positive = [index for index in branch["allowed_deletion_index"] if data["value"][index]]
        assert len(positive) >= 2
        comparison = compare(data, positive[1], positive[0])
        result["candidate"].append({"source_id": source_id, "complete": True,
                                    "factor_polynomial_descending": entry["factor"]["polynomial_descending"],
                                    "factor_degree": data["degree"],
                                    "factor_discriminant": data["discriminant"],
                                    "old_joint_class_index": old_index,
                                    "old_feasible_branch_count": len(entry["feasible"]),
                                    "allowed_union_type_count": len(entry["union"]),
                                    "preparation_cpu_seconds": data["preparation_cpu_seconds"],
                                    "comparison": comparison,
                                    "elapsed_cpu_seconds": time.process_time() - started})
    result["active_source_id"] = None
    result["assessment_complete"] = True


def run_screen(scope, ring, NumberField, result, work):
    from upper_spectrum import phase_one

    profile_name = "spectral_number_field_squareclass_screen_profile.json"
    profile_raw = (work / profile_name).read_bytes()
    profile = json.loads(profile_raw)
    assert profile["stage"] == "profile" and profile["assessment_complete"]
    assert profile["producer_sha256"] == result["producer_sha256"]
    assert profile["selected_source_id"] == result["selected_source_id"]
    assert all(result["input_sha256"][name] == value for name, value in profile["input_sha256"].items())
    result["input_sha256"][profile_name] = digest(profile_raw)
    result["preceding_profile_cpu_seconds"] = profile["elapsed_cpu_seconds_including_import"]
    result["preceding_profile_maximum_comparison_cpu_seconds"] = max(row["comparison"]["elapsed_cpu_seconds"] for row in profile["candidate"])
    profile_by_id = {row["source_id"]: row for row in profile["candidate"]}
    for entry in scope:
        source_id = entry["candidate"]["source_id"]
        result["active_source_id"] = source_id
        started = time.process_time()
        data = prepare_field(entry, ring, NumberField)
        old, ordinary = entry["candidate"], entry["ordinary"]
        cached = profile_by_id[source_id]
        assert cached["factor_polynomial_descending"] == entry["factor"]["polynomial_descending"]
        cached_comparison = cached["comparison"]
        branches = []
        solver_count = inherited_primal_count = 0
        for old_index in entry["feasible"]:
            branch = old["joint_class"][old_index]
            allowed = branch["allowed_deletion_index"]
            zero = [index for index in allowed if not data["value"][index]]
            positive = [index for index in allowed if data["value"][index]]
            assert positive
            classes = []
            comparisons = []
            fallback = False
            for index in positive:
                chosen = None
                for class_index, group in enumerate(classes):
                    representative = group["representative_deletion_index"]
                    if (old_index == cached["old_joint_class_index"] and index == cached_comparison["deletion_index"]
                            and representative == cached_comparison["representative_deletion_index"]):
                        comparison = dict(cached_comparison)
                        comparison["reused_profile_comparison"] = True
                    else:
                        comparison = compare(data, index, representative)
                        comparison["reused_profile_comparison"] = False
                    comparisons.append(comparison)
                    if not comparison["independent_certificate_available"]:
                        fallback = True
                        break
                    if comparison["is_square_in_number_field"]:
                        chosen = class_index
                        break
                if fallback:
                    break
                if chosen is None:
                    chosen = len(classes)
                    classes.append({"representative_deletion_index": index, "positive_deletion_index": []})
                classes[chosen]["positive_deletion_index"].append(index)
            if fallback:
                classes = [{"representative_deletion_index": None, "positive_deletion_index": positive}]
            subbranches = []
            for class_index, group in enumerate(classes):
                subset = sorted(group["positive_deletion_index"] + zero)
                old_support = {index for index, value in branch["configuration"]["witness"]}
                if old_support <= set(subset):
                    configuration = dict(branch["configuration"])
                    origin = "inherited old primal, all coefficients reverified"
                    inherited_primal_count += 1
                else:
                    configuration = phase_one([ordinary["deck"][index] for index in subset],
                                              [Fraction(value) for value in ordinary["target"]])
                    if configuration["status"] == "rationally feasible":
                        configuration["witness"] = [[subset[index], value] for index, value in configuration["witness"]]
                    origin = "new exact phase-one solve, full coefficient certificate verified"
                    solver_count += 1
                certify_configuration(configuration, subset, ordinary["deck"], ordinary["target"])
                subbranches.append({"number_field_class_index": class_index,
                                    "allowed_deletion_index": subset,
                                    "configuration": configuration, "configuration_origin": origin})
            branches.append({"old_joint_class_index": old_index,
                             "old_compatible_class_index_by_factor": branch["compatible_class_index_by_factor"],
                             "old_allowed_deletion_index": allowed, "factor_index": 0,
                             "zero_deletion_index": zero, "comparison": comparisons,
                             "number_field_partition_certified": not fallback,
                             "conservative_whole_branch_fallback": fallback,
                             "permitted_class_block": classes,
                             "subbranch": subbranches})
        retained = sorted({index for branch in branches for subbranch in branch["subbranch"]
                           if subbranch["configuration"]["status"] == "rationally feasible"
                           for index in subbranch["allowed_deletion_index"]})
        result["candidate"].append({
            "source_id": source_id, "complete": True,
            "ordinary_record_file": entry["metadata"]["ordinary_record_file"],
            "ordinary_record_sha256": entry["metadata"]["ordinary_record_sha256"],
            "old_norm_record_file": entry["metadata"]["record_file"],
            "old_norm_record_sha256": entry["metadata"]["record_sha256"],
            "factor_polynomial_descending": entry["factor"]["polynomial_descending"],
            "factor_degree": data["degree"], "factor_discriminant": data["discriminant"],
            "old_feasible_joint_class_index": entry["feasible"],
            "old_allowed_union_deletion_index": entry["union"],
            "branch": branches, "retained_union_deletion_index": retained,
            "excluded": not retained,
            "exact_phase_one_solve_count": solver_count,
            "inherited_primal_count": inherited_primal_count,
            "preparation_cpu_seconds": data["preparation_cpu_seconds"],
            "elapsed_cpu_seconds": time.process_time() - started})
        print("completed", source_id, "old branches", len(branches),
              "new branches", sum(len(row["subbranch"]) for row in branches),
              "retained types", len(retained), "CPU", round(time.process_time() - started, 6), flush=True)
    result["active_source_id"] = None
    result["assessment_complete"] = True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("profile", "screen"), required=True)
    parser.add_argument("--seconds", type=float, required=True)
    args = parser.parse_args()
    assert 0 < args.seconds <= (8 if args.stage == "profile" else 18)
    work = Path(__file__).parent
    destination = work / ("spectral_number_field_squareclass_screen_profile.json" if args.stage == "profile"
                          else "spectral_number_field_squareclass_screen.json")
    assert not destination.exists(), "Frozen output cannot be overwritten"
    result = {"stage": args.stage,
              "scope": "Only the 22 independently audited norm survivors and all their 24 old feasible branches, 329 allowed types",
              "assessment_complete": False, "active_source_id": None,
              "input_sha256": {}, "candidate": [],
              "producer_sha256": digest(Path(__file__).read_bytes()),
              "budget_cpu_seconds_including_import": args.seconds,
              "numerical_square_root_used": False,
              "square_decision_algorithm": "Sage exact number-field is_square(root=True), implemented by factorization of z^2-alpha over K",
              "negative_certificate_policy": "Odd simple residue root with a nonsquare image; any unavailable certificate retains the whole old branch",
              "integer_count_search_run": False,
              "all_old_infeasible_norm_branches_inherited_from_frozen_audit": True}

    def expire(signum, frame):
        raise BudgetExpired

    old_handler = signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(args.seconds - (time.process_time() - STARTED_CPU), 0.001))
    try:
        from sage.all import NumberField, PolynomialRing, QQ, version
        result["sage_version"] = version()
        scope = load_scope(work, result)
        ring = PolynomialRing(QQ, "x")
        if args.stage == "profile":
            run_profile(scope, ring, NumberField, result)
        else:
            run_screen(scope, ring, NumberField, result, work)
    except BudgetExpired:
        result["interrupted_by_cpu_limit"] = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_handler)
    result["completed_parent_count"] = len(result["candidate"])
    result["completed_source_id"] = [row["source_id"] for row in result["candidate"]]
    result["pending_source_id"] = [index for index in result.get("selected_source_id", [])
                                   if index not in result["completed_source_id"]]
    if args.stage == "screen":
        result["excluded_source_id"] = sorted(row["source_id"] for row in result["candidate"] if row["excluded"])
        result["retained_source_id"] = sorted(row["source_id"] for row in result["candidate"] if not row["excluded"])
        result["completed_old_feasible_branch_count"] = sum(len(row["branch"]) for row in result["candidate"])
        all_branches = [branch for row in result["candidate"] for branch in row["branch"]]
        subbranches = [subbranch for branch in all_branches for subbranch in branch["subbranch"]]
        comparisons = [comparison for branch in all_branches for comparison in branch["comparison"]]
        result["subbranch_count"] = len(subbranches)
        result["farkas_certificate_count"] = sum(row["configuration"]["status"] == "infeasible" for row in subbranches)
        result["rational_witness_count"] = sum(row["configuration"]["status"] == "rationally feasible" for row in subbranches)
        result["retained_union_type_count"] = sum(len(row["retained_union_deletion_index"]) for row in result["candidate"])
        result["comparison_count"] = len(comparisons)
        result["positive_square_certificate_count"] = sum(row["is_square_in_number_field"] for row in comparisons)
        result["negative_residue_certificate_count"] = sum(not row["is_square_in_number_field"] and row["independent_certificate_available"] for row in comparisons)
        result["profile_comparison_reuse_count"] = sum(row["reused_profile_comparison"] for row in comparisons)
        result["conservative_whole_branch_fallback_count"] = sum(row["conservative_whole_branch_fallback"] for row in all_branches)
        result["exact_phase_one_solve_count"] = sum(row["exact_phase_one_solve_count"] for row in result["candidate"])
        result["inherited_primal_count"] = sum(row["inherited_primal_count"] for row in result["candidate"])
    else:
        result["linear_programs_run"] = False
        result["parent_exclusions_decided"] = False
    result["elapsed_cpu_seconds_including_import"] = time.process_time() - STARTED_CPU
    destination.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("candidate", "input_sha256", "inherited_excluded_norm_source_id")}, indent=2))


if __name__ == "__main__":
    main()
