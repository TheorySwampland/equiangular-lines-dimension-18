"""One bounded signed-norm pass on the last four freshly classified parents.

The mathematics is the frozen B25 procedure, adapted to one-parent shard input.
The driver performs no mathematical work or resource mutation when imported.
"""

import resource
import signal
import time

CPU_LIMIT = 8
WORK_LIMIT = 6.5
if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT, CPU_LIMIT))


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


import hashlib
import json
from fractions import Fraction as F
from itertools import product
from math import lcm
from pathlib import Path

WORK = Path(__file__).resolve().parent
OUTPUT = Path(__file__).with_suffix(".json")
PROFILE_NAME = "spectral_quadratic_field_last_profile.json"
SCOPE_NAME = "spectral_quadratic_field_last_frame_scope.json"
FIXED = {
    PROFILE_NAME: "9146a093da675ec4309812c171c1fd58d3a2828ef4be26f50539bc2b3331133b",
    "spectral_quadratic_field_last_profile.py": "1f44e49d664706645f6fa142183d4fcf2c9296de9774dae8960c33c6dc06b48e",
    "spectral_quadratic_field_last_codec.py": "e571ecc4f2bdf58ee0fceed100e722d78d127c5322320753688cf196831a5374",
    SCOPE_NAME: "aa5b5b763b1be4293e0245334a2f5423630f065b79a1872efb0c7ae6a5603c70",
    "spectral_quadratic_field_last_frame_scope.py": "4f141e163aa7c13b91994c33998a8dffc123f1245fec09e6f559244e76ff2006",
    "spectral_quadratic_field.py": "1d7bc916c8f0a4e2f9ed8a6a0a017e969abe2c02ef9fd144adce9379974a462b",
    "spectral_quadratic_field_extension.py": "f2245c3cfd8801864eebe4537e806db4f0f22851345ad914d30732c28a462388",
    "upper_spectrum.py": "b8575a3cdfb3ca2dd29057fe928b4c78cfd12265f7c648f57d42c8214dae03c4",
}
result = {
    "scope": "Exactly sources 296,586,778,1042, six quadratic factors and all 2008 frozen live joint leaves with 2554 allowed-column uses plus all 20219 explicit all-zero omissions; all B25 eighteen, B24 eighteen and B23 twenty artifacts remain frozen",
    "complete": False, "assessment_complete": False, "independent_audit_complete": False,
    "selected_source_id": [], "candidate": [], "input_sha256": {},
    "active_source_id": None, "active_leaf_identity": None, "failure": None,
    "budget_whole_process_cpu_seconds": CPU_LIMIT,
    "working_cpu_deadline_seconds_including_import": WORK_LIMIT,
    "new_square_decisions_run": False, "integer_or_polynomial_factorization_run": False,
    "uses_parent_union_as_feasibility_domain": False, "combines_alternative_branches": False,
    "class_or_leaf_count_truncation_used": False,
    "incomplete_parent_discarded": False,
    "full_cartesian_signature_and_all_zero_omission_verification": True,
    "ordinary_rows_omitted_by_solver_only_after_redundancy_verification": [1, 2],
    "full_certificate_verification_includes_omitted_rows": True,
    "stream_shard_byte_integrity_verified": False,
    "one_classified_parent_in_memory_at_a_time": True,
    "frame_condition": "For every selected q=x^2-t*x+p and its certified beta_i=a_i+b_i*theta, sum_i n_i*(a_i^2+t*a_i*b_i+p*b_i^2)=0",
    "limitation": "Complete producer results need the separate independent audit; feasible rational counts do not construct a Seidel matrix",
}
parsed = {}


def read(name, expected, parse=True):
    if name not in result["input_sha256"]:
        digest = hashlib.sha256()
        with (WORK / name).open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        assert digest.hexdigest() == expected, name
        result["input_sha256"][name] = expected
    assert result["input_sha256"][name] == expected, name
    if not parse or not name.endswith(".json"):
        return None
    if name not in parsed:
        with (WORK / name).open(encoding="utf-8") as stream:
            parsed[name] = json.load(stream)
    return parsed[name]


def certify_configuration(configuration, allowed, columns, target):
    assert len(columns) == len(allowed) and all(len(c) == len(target) for c in columns)
    if configuration["status"] == "rationally feasible":
        witness = [(i, F(v)) for i, v in configuration["witness"]]
        assert len({i for i, v in witness}) == len(witness)
        assert all(type(i) is int and i in allowed and v > 0 for i, v in witness)
        lookup = dict(zip(allowed, columns))
        assert sum(v for i, v in witness) == 59
        assert all(sum(v * lookup[i][j] for i, v in witness) == target[j] for j in range(len(target)))
    else:
        assert configuration["status"] == "infeasible"
        dual = list(map(F, configuration["certificate"]))
        assert len(dual) == len(target)
        evaluation = [sum(a * b for a, b in zip(c, dual)) for c in columns]
        assert all(v >= 0 for v in evaluation)
        margin = sum(a * b for a, b in zip(target, dual))
        assert margin == F(configuration["margin"]) and margin < 0


def run():
    for name, expected in FIXED.items():
        read(name, expected, False)
    profile = read(PROFILE_NAME, FIXED[PROFILE_NAME])
    scope = read(SCOPE_NAME, FIXED[SCOPE_NAME])
    assert scope["scope_complete"] and scope["failure"] is None and not scope["pending_source_id"]
    assert scope["producer_sha256"] == FIXED["spectral_quadratic_field_last_frame_scope.py"]
    assert scope["selected_source_id"] == [296, 586, 778, 1042]
    assert scope["input_sha256"][PROFILE_NAME] == FIXED[PROFILE_NAME]
    assert not scope["field_norms_evaluated"] and not scope["mathematical_certificate_replay_run"]
    scope_rows = {r["source_id"]: r for r in scope["candidate"]}
    assert profile["assessment_complete"] and profile["failure"] is None and not profile["pending_source_id"]
    assert profile["complete"] and not profile["class_or_leaf_count_truncation_used"]
    assert not profile["linear_programs_run"] and not profile["parent_exclusions_decided"]
    assert profile["producer_sha256"] == FIXED["spectral_quadratic_field_last_profile.py"]
    assert profile["input_sha256"]["spectral_quadratic_field.py"] == FIXED["spectral_quadratic_field.py"]
    assert profile["input_sha256"]["spectral_quadratic_field_extension.py"] == FIXED["spectral_quadratic_field_extension.py"]
    assert profile["completed_parent_count"] == 4 and profile["completed_quadratic_factor_count"] == 6
    assert profile["joint_leaf_count_before_lp"] == 2008 and profile["joint_leaf_weighted_type_count_before_lp"] == 2554
    assert profile["selected_source_id"] == [296, 586, 778, 1042]
    assert [p["source_id"] for p in profile["candidate"]] == profile["selected_source_id"]
    assert profile["omitted_all_zero_joint_leaf_count"] == 20219
    assert profile["zero_factor_type_count"] == 29
    for name, expected in profile["input_sha256"].items():
        read(name, expected, False)
    baseline_name = "spectral_exclusion_summary_quadratic.json"
    metadata_name = "spectral_resultant_squareclass_profile.json"
    baseline = read(baseline_name, profile["input_sha256"][baseline_name])
    metadata = {r["source_id"]: r for r in read(metadata_name, profile["input_sha256"][metadata_name])["candidate"]}
    result["selected_source_id"] = profile["selected_source_id"]
    assert profile["completed_source_id"] == result["selected_source_id"]
    assert profile["preceding_profile_recomputed"] is False
    assert set(result["selected_source_id"]).isdisjoint(profile["preceding_completed_source_id"])
    assert 120 not in result["selected_source_id"]
    assert len(profile["frozen_b23_artifact_sha256"]) == 20
    assert all(profile["input_sha256"][name] == sha for name, sha in profile["frozen_b23_artifact_sha256"].items())
    assert len(profile["frozen_b24_artifact_sha256"]) == 18
    assert all(profile["input_sha256"][name] == sha for name, sha in profile["frozen_b24_artifact_sha256"].items())
    assert len(profile["frozen_b25_artifact_sha256"]) == 18
    assert all(profile["input_sha256"][name] == sha for name, sha in profile["frozen_b25_artifact_sha256"].items())
    result["preceding_profile_recomputed"] = False
    result["classification_collection_completed_source_id"] = profile["collection_completed_source_id"]
    result["classification_collection_pending_source_id"] = profile["collection_pending_source_id"]
    assert all(i in baseline["remaining_source_id"] for i in result["selected_source_id"])
    from upper_spectrum import phase_one
    from spectral_quadratic_field import full_target, integer_horner, multiply, norm, record, remainder
    from spectral_quadratic_field_last_codec import read_parent
    def process_parent(summary):
        sid = summary["source_id"]
        result["active_source_id"] = sid
        started = time.process_time()
        parent = read_parent(summary["storage"], directory=WORK)
        assert parent["source_id"] == sid
        inventory = scope_rows[sid]
        assert inventory["source_storage"] == summary["storage"]
        for part in summary["storage"]["part"]:
            assert scope["input_sha256"][part["file"]] == part["compressed_sha256"]
            result["input_sha256"][part["file"]] = part["compressed_sha256"]
        assert parent["complete"]
        ordinary = read(parent["ordinary_record_file"], parent["ordinary_record_sha256"])
        assert ordinary["complete"]
        deck = ordinary["deck"]
        m, ordinary_target = full_target(metadata[sid])
        assert m[::-1] == parent["minimal_polynomial_descending"]
        assert ordinary_target == list(map(F, parent["rebuilt_full_target_descending"])) == list(map(F, ordinary["target"]))
        assert len(deck) == parent["ordinary_deck_size"] and all(len(c) == len(ordinary_target) for c in deck)
        assert ordinary_target[0] == 59
        assert all(c[0] == 1 and c[1] == deck[0][1] and c[2] == deck[0][2] for c in deck)
        assert ordinary_target[1] == 59 * deck[0][1] and ordinary_target[2] == 59 * deck[0][2]
        target_h = integer_horner(ordinary_target)
        derivative = [j * m[j] for j in range(1, len(m))]
        target_obstruction = []
        for factor_position, factor in enumerate(parent["quadratic_factor"]):
            t, p = factor["t"], factor["p"]
            target_value = remainder(target_h[::-1], t, p)
            derivative_value = remainder(derivative[::-1], t, p)
            assert target_value == derivative_value and target_value != (0, 0)
            target_obstruction.append({"factor_position": factor_position,
                                       "factor_polynomial_descending": factor["polynomial_descending"],
                                       "target_h_mod_factor_ascending": record(target_value),
                                       "minimal_derivative_mod_factor_ascending": record(derivative_value),
                                       "target_equals_nonzero_minimal_derivative_verified": True})
        output_parent = {"source_id": sid, "complete": False, "ordinary_record_file": parent["ordinary_record_file"],
                         "ordinary_record_sha256": parent["ordinary_record_sha256"],
                         "minimal_polynomial_descending": m[::-1],
                         "rebuilt_full_ordinary_target_descending": record(ordinary_target),
                         "first_three_ordinary_rows_universal_verified": True,
                         "ordinary_target_mod_quadratic_factor_obstruction": target_obstruction,
                         "quadratic_factor": parent["quadratic_factor"],
                         "inherited_union_deletion_index": parent["inherited_union_deletion_index"],
                         "branch": []}
        assert len(parent["branch"]) == len(inventory["branch"])
        for branch, branch_inventory in zip(parent["branch"], inventory["branch"]):
            identity = {k: branch[k] for k in ("inherited_branch_index", "support_case_index", "family", "source_file",
                                               "source_sha256", "projection_joint_class_index")}
            assert identity == branch_inventory["inherited_projection_identity"]
            assert branch["allowed_deletion_index"] == branch_inventory["before_field_allowed_deletion_index"]
            read(identity["source_file"], identity["source_sha256"], False)
            output_branch = {"inherited_projection_identity": identity,
                             "before_field_allowed_deletion_index": branch["allowed_deletion_index"],
                             "omitted_all_zero_joint_class": branch["omitted_joint_class"], "leaf": []}
            parts = branch["factor_partition"]
            hs = {i: integer_horner(deck[i]) for i in branch["allowed_deletion_index"]}
            all_saved = branch["joint_class"] + branch["omitted_joint_class"]
            signatures = [tuple(leaf["field_class_index_by_factor"]) for leaf in all_saved]
            assert len(signatures) == len(set(signatures))
            assert set(signatures) == set(product(*(range(len(part["class"])) for part in parts)))
            for omitted in branch["omitted_joint_class"]:
                groups = [part["class"][j] for part, j in zip(parts, omitted["field_class_index_by_factor"])]
                subset = sorted(set(branch["allowed_deletion_index"]).intersection(*(g["allowed_deletion_index"] for g in groups)))
                missing = [j for j, part in enumerate(parts) if not set(subset).intersection(part["positive_deletion_index"])]
                assert omitted["allowed_deletion_index"] == subset
                assert omitted["all_zero_factor_position"] == missing and missing
                for j in missing:
                    factor = parent["quadratic_factor"][j]
                    assert all(remainder(hs[i][::-1], factor["t"], factor["p"]) == (0, 0) for i in subset)
                    assert target_obstruction[j]["target_equals_nonzero_minimal_derivative_verified"]
            for leaf_index, leaf in enumerate(branch["joint_class"]):
                leaf_inventory = branch_inventory["leaf"][leaf_index]
                assert leaf_inventory["joint_leaf_index"] == leaf_index
                assert all(leaf[key] == leaf_inventory[key] for key in ("field_class_index_by_factor", "allowed_deletion_index"))
                result["active_leaf_identity"] = {"inherited_projection_identity": identity, "joint_leaf_index": leaf_index,
                                                   "field_class_index_by_factor": leaf["field_class_index_by_factor"]}
                allowed = leaf["allowed_deletion_index"]
                assert allowed == sorted(set(allowed)) and allowed
                assert set(allowed) <= set(branch["allowed_deletion_index"])
                signature = leaf["field_class_index_by_factor"]
                assert len(signature) == len(parent["quadratic_factor"]) == len(branch["factor_partition"])
                frames = []
                for j, (factor, part, class_index) in enumerate(zip(parent["quadratic_factor"], branch["factor_partition"], signature)):
                    assert part["factor_position"] == j and part["factor_polynomial_descending"] == factor["polynomial_descending"]
                    group = part["class"][class_index]
                    assert group["class_index"] == class_index and set(allowed) <= set(group["allowed_deletion_index"])
                    assert set(allowed).intersection(part["positive_deletion_index"])
                    t, p = factor["t"], factor["p"]
                    reference = group["representative_deletion_index"]
                    assert reference in group["positive_deletion_index"]
                    hr = remainder(hs[reference][::-1], t, p)
                    assert hr != (0, 0)
                    roots, norms = {}, []
                    for i in allowed:
                        beta = tuple(map(F, group["beta_ascending"][str(i)]))
                        assert len(beta) == 2
                        h = remainder(hs[i][::-1], t, p)
                        assert multiply(hr, multiply(beta, beta, t, p), t, p) == h
                        roots[str(i)] = record(beta)
                        norms.append(norm(beta, t, p))
                    scale = lcm(*(v.denominator for v in norms))
                    scaled = [int(v * scale) for v in norms]
                    assert scale > 0 and all(F(v) * scale == c for v, c in zip(norms, scaled))
                    frames.append({"factor_position": j, "factor_index_in_metadata": factor["factor_index_in_metadata"],
                                   "factor_polynomial_descending": factor["polynomial_descending"],
                                   "field_class_index": class_index, "representative_deletion_index": reference,
                                   "beta_ascending": roots, "norm_by_allowed_index": record(norms),
                                   "positive_row_scale": scale, "scaled_norm_by_allowed_index": scaled,
                                   "target": 0})
                columns = [list(deck[i]) + [f["scaled_norm_by_allowed_index"][k] for f in frames] for k, i in enumerate(allowed)]
                target = ordinary_target + [F(0)] * len(frames)
                assert len(allowed) == leaf_inventory["allowed_column_count"]
                assert len(frames) == inventory["norm_row_count_per_leaf"]
                assert len(target) == inventory["full_row_count_per_leaf"]
                configuration = None
                certificate_method = "exact_phase_one"
                for frame_index, frame in enumerate(frames):
                    values = frame["scaled_norm_by_allowed_index"]
                    sign = 1 if min(values) > 0 else -1 if max(values) < 0 else 0
                    if sign:
                        minimum = min(sign * value for value in values)
                        certificate = [0] * len(target)
                        certificate[0] = -minimum
                        certificate[len(ordinary_target) + frame_index] = sign
                        configuration = {"status": "infeasible", "certificate": certificate,
                                         "margin": -59 * minimum, "iteration": 0}
                        certificate_method = "strict_same_sign_norm"
                        break
                if configuration is None:
                    configuration = phase_one(columns, target)
                if configuration["status"] == "rationally feasible":
                    configuration["witness"] = [[allowed[k], v] for k, v in configuration["witness"]]
                certify_configuration(configuration, allowed, columns, target)
                output_branch["leaf"].append({"joint_leaf_index": leaf_index,
                                               "field_class_index_by_factor": signature,
                                               "allowed_deletion_index": allowed,
                                               "factor_frame": frames, "full_column_by_allowed_index": columns,
                                               "full_target": record(target), "configuration": configuration,
                                               "certificate_method": certificate_method})
            assert len(output_branch["leaf"]) == len(branch["joint_class"])
            assert len(output_branch["leaf"]) == len(branch_inventory["leaf"])
            assert output_branch["leaf"] or output_branch["omitted_all_zero_joint_class"]
            output_branch["excluded"] = all(l["configuration"]["status"] == "infeasible" for l in output_branch["leaf"])
            output_parent["branch"].append(output_branch)
        assert output_parent["branch"] and len(output_parent["branch"]) == len(parent["branch"])
        output_parent["excluded"] = all(b["excluded"] for b in output_parent["branch"])
        output_parent["retained_union_deletion_index"] = sorted({i for b in output_parent["branch"] for l in b["leaf"]
                                                                if l["configuration"]["status"] == "rationally feasible"
                                                                for i in l["allowed_deletion_index"]})
        output_parent["complete"] = True
        output_parent["elapsed_cpu_seconds"] = time.process_time() - started
        return output_parent

    for summary in profile["candidate"]:
        result["candidate"].append(process_parent(summary))
        result["active_source_id"] = result["active_leaf_identity"] = None
        for name in list(parsed):
            if name not in (PROFILE_NAME, SCOPE_NAME, baseline_name, metadata_name):
                del parsed[name]
    leaves = [l for p in result["candidate"] for b in p["branch"] for l in b["leaf"]]
    assert len(leaves) == 2008 and sum(len(l["allowed_deletion_index"]) for l in leaves) == 2554
    assert sum(len(l["factor_frame"]) for l in leaves) == 2918 == scope["total_norm_row_count"]
    assert sum(len(b["omitted_all_zero_joint_class"]) for p in result["candidate"] for b in p["branch"]) == 20219
    result["stream_shard_byte_integrity_verified"] = True
    result["active_source_id"] = result["active_leaf_identity"] = None


if __name__ == "__main__":
    assert not OUTPUT.exists(), "One new LP pass only; frozen output cannot be overwritten"
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, WORK_LIMIT - time.process_time()))
    try:
        run()
        signal.setitimer(signal.ITIMER_PROF, 0)
        result["complete"] = result["assessment_complete"] = True
    except BudgetExpired:
        result["complete"] = result["assessment_complete"] = False
        result["failure"] = "Whole-process working CPU budget expired; incomplete parent discarded"
        result["incomplete_parent_discarded"] = result["active_source_id"] is not None
    except Exception as exc:
        result["complete"] = result["assessment_complete"] = False
        result["failure"] = type(exc).__name__ + ": " + str(exc)
        result["incomplete_parent_discarded"] = result["active_source_id"] is not None
        raise
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        result["completed_source_id"] = [p["source_id"] for p in result["candidate"]]
        if result["active_source_id"] in result["completed_source_id"]:
            result["active_source_id"] = result["active_leaf_identity"] = None
            result["incomplete_parent_discarded"] = False
        result["pending_source_id"] = [i for i in result["selected_source_id"] if i not in result["completed_source_id"]]
        result["excluded_source_id"] = [p["source_id"] for p in result["candidate"] if p["excluded"]]
        result["retained_source_id"] = [p["source_id"] for p in result["candidate"] if not p["excluded"]]
        leaves = [l for p in result["candidate"] for b in p["branch"] for l in b["leaf"]]
        feasible = [l for l in leaves if l["configuration"]["status"] == "rationally feasible"]
        result["completed_parent_count"] = len(result["candidate"])
        result["completed_joint_leaf_count"] = len(leaves)
        result["completed_allowed_column_count"] = sum(len(l["allowed_deletion_index"]) for l in leaves)
        result["completed_norm_frame_row_count"] = sum(len(l["factor_frame"]) for l in leaves)
        result["completed_all_zero_omission_count"] = sum(len(b["omitted_all_zero_joint_class"]) for p in result["candidate"] for b in p["branch"])
        result["rational_witness_count"] = len(feasible)
        result["farkas_certificate_count"] = len(leaves) - len(feasible)
        result["strict_same_sign_norm_certificate_count"] = sum(l["certificate_method"] == "strict_same_sign_norm" for l in leaves)
        result["linear_programs_run_count"] = sum(l["certificate_method"] == "exact_phase_one" for l in leaves)
        result["retained_union_type_count"] = sum(len(p["retained_union_deletion_index"]) for p in result["candidate"])
        result["retained_leaf_weighted_type_count"] = sum(len(l["allowed_deletion_index"]) for l in feasible)
        result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        result["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
        with OUTPUT.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2)
            stream.write("\n")
        print(json.dumps({k: v for k, v in result.items() if k not in ("candidate", "input_sha256")}, indent=2))
        print(json.dumps({"elapsed_cpu_seconds_including_import_and_artifact_output": time.process_time()}))
