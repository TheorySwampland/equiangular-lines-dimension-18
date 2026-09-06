"""Read-only identity and coverage manifest for the accepted source-23 hand proof.

No mathematical certificate is recomputed.  Run only after the independent
static review and Root's actual GO; this script writes exactly one new JSON.
"""

import argparse
import hashlib
import json
from pathlib import Path
import resource


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_quadratic_field_source23_terminal_closure_manifest"
SOURCE = "spectral_general_enum.json"
KEY = "be3897f328c8da064e923b3ac7528ffef960a57ac62660eba4a9448b61ca5b65"
ORDINARY = "spectral_deletion_resume_record/" + KEY + ".json"
FRAME = "spectral_quadratic_field_tail_frame.json"
AUDIT = "spectral_quadratic_field_tail_audit.json"
SCOPE = "spectral_quadratic_field_tail_scope.json"
PROFILE = "spectral_quadratic_field_tail_profile.json"
SUPPORT = "spectral_projection_support.json"
SUPPORT_AUDIT = "spectral_projection_support_audit.json"
ODD = "spectral_rank_one_odd.json"
ODD_AUDIT = "spectral_rank_one_odd_audit.json"
F_COEFFICIENT = [2, -7, -4, 35, -30, -17, 32, -11, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
FULL_TARGET = ["59", "118", "-413", "-810", "202", "484", "0"]
MINIMAL = [1, -51, 948, -7034, 3221, 203885, -707850]
FACTOR = [1, -23, 110]
FIXED_SHA256 = {
    SOURCE: "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    ORDINARY: "dd0398e31932159ad3e27126bbf207b26c09004a950d44dfcadf70db29bdacd7",
    FRAME: "dff060bbba4c485afddcce068c680e92086a032353f71dccf5d8383fb845f564",
    AUDIT: "359f53a87e060a49d745f321d8b7edda756d6928b0640b0c52e5aee3ce2ca229",
    SCOPE: "822bf3379bd143565cd5f6a148f6580d9473b387a73b88a186fb8d05377e63f9",
    PROFILE: "c5a196d02319da6c2e9576309e21a54192300c41c36d7789b76a8c94330fa949",
    SUPPORT: "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
    SUPPORT_AUDIT: "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
    ODD: "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
    ODD_AUDIT: "3c956ae78b189783dba84ca8109ce67d5e0f3718d0e7308eeaf5f606faa8080a",
}
PROOF_SHA256 = {
    "spectral_quadratic_field_source23_hand.md": "bac0e8c4d4ac82674c5a553d99d48a555994f42af076df5876f8a51f23f67df9",
    "spectral_quadratic_field_source23_hand_audit.md": "864eaa8d45ea9fc56e422131c1b619b7b5352ac0c1ea068d45d97eb96ab90af0",
    "spectral_quadratic_field_source23_hand_refinement.md": "9bcba9059bdef39c68c485d74ef8a1866878677e645c3c443e689d607dd9b34c",
    "spectral_quadratic_field_source23_hand_refinement_audit.md": "619ca5933f343e451b9e9b58613277c58ea123d0a7521eb1d41b16eebb0250e6",
    "spectral_quadratic_field_source23_terminal_hand.md": "1c1da0a4059e50fee0b9aed0c66aa0d4405ea5afaf6574bcaee4930e6b1f7063",
    "spectral_quadratic_field_source23_terminal_hand_audit.md": "6db8a3f1ceabbed2158f860ebd5f1797276a1735ec3fb1ca6afcc42205338d8c",
    "spectral_quadratic_field_source23_terminal_closure.md": "da8edf1c75f340d514bbfffb9df44b643f5fd49884f51cdec2c7b567638ce4f6",
    "spectral_quadratic_field_source23_terminal_closure_audit.md": "eb846b676fb17ef24b122bce3b0b908c430965b936894908617d98c5a0370511",
}
RETAINED = {
    (0, 0): {
        "allowed": [1, 22, 31, 86, 117, 274, 340],
        "beta": [["1", "0"], ["-4", "1/2"], ["6", "-1/2"], ["3", "0"], ["-4", "1/2"], ["-2", "1/2"], ["-11", "1"]],
        "scaled_norm": [2, -5, -11, 18, -5, 17, -44],
        "scale": 2, "proof": "complete ordinary-column parity contradiction in the original hand proof",
    },
    (1, 0): {
        "allowed": [0, 5, 19, 68, 80, 82, 270, 313],
        "beta": [["1", "0"], ["3", "0"], ["-9", "1"], ["-7", "1"], ["5", "0"], ["-11", "1"], ["-3", "1"], ["-19", "2"]],
        "scaled_norm": [1, 9, -16, -2, 25, -22, 50, -73],
        "scale": 1, "proof": "type-270 lower bound six contradicts geometric capacity four in the original hand proof",
    },
    (1, 1): {
        "allowed": [1, 8, 22, 31, 57, 86, 172, 295, 340, 464],
        "beta": [["1", "0"], ["-5/2", "1/4"], ["-4", "1/2"], ["6", "-1/2"], ["-1/2", "1/4"], ["3", "0"], ["-15/2", "3/4"], ["3/2", "1/4"], ["-11", "1"], ["-25/2", "5/4"]],
        "scaled_norm": [4, -5, -10, -22, 17, 36, -45, 71, -88, -125],
        "scale": 4, "proof": "original H/J exclusions, complete terminal count reduction, and both four/five-neighbor closure cases",
    },
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def cpu():
    usage = resource.getrusage(resource.RUSAGE_SELF)
    return usage.ru_utime + usage.ru_stime


class Input:
    def __init__(self):
        self.raw = {}
        self.sha256 = {}

    def check(self, name, expected):
        assert not Path(name).is_absolute() and ".." not in Path(name).parts
        if name not in self.raw:
            self.raw[name] = (WORK / name).read_bytes()
            self.sha256[name] = digest(self.raw[name])
        assert self.sha256[name] == expected, name

    def load(self, name):
        assert name in self.raw, "Every parsed input must first have a fixed hash"
        return json.loads(self.raw[name])


def one_source(data):
    rows = [row for row in data["candidate"] if row["source_id"] == 23]
    assert len(rows) == 1
    return rows[0]


def assess(inputs):
    for name, expected in (FIXED_SHA256 | PROOF_SHA256).items():
        inputs.check(name, expected)
    source, ordinary = inputs.load(SOURCE), inputs.load(ORDINARY)
    assert source["complete"] is True and source["polynomial_count"] == 1718
    assert source["polynomial"][22]["coefficient"] == ordinary["F_coefficient"] == F_COEFFICIENT
    assert ordinary["spectrum_key"] == KEY
    assert digest(json.dumps(F_COEFFICIENT, separators=(",", ":")).encode()) == KEY
    assert ordinary["complete"] is True and ordinary["deck_size"] == len(ordinary["deck"]) == 480
    assert [str(value) for value in ordinary["target"]] == FULL_TARGET[:6]

    frame, audit, scope = inputs.load(FRAME), inputs.load(AUDIT), inputs.load(SCOPE)
    assert frame["complete"] is True and frame["assessment_complete"] is True
    for flag in ["audit_complete", "profile_audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified",
                 "all_selected_parents_audited", "all_cartesian_signatures_and_all_zero_omissions_checked",
                 "full_ordinary_rows_and_signed_norm_rows_checked", "full_two_by_two_frame_reconstruction_checked"]:
        assert audit[flag] is True
    assert audit["audit"] == "pass" and audit["failure"] is None and not audit["pending_source_id"]
    assert audit["frame_file"] == FRAME and audit["source_sha256"] == FIXED_SHA256[FRAME]
    assert audit["artifact_sha256"] == {PROFILE: FIXED_SHA256[PROFILE], FRAME: FIXED_SHA256[FRAME]}
    assert audit["verified_frame_input_sha256"] == frame["input_sha256"]
    assert audit["scope_sha256"] == FIXED_SHA256[SCOPE]
    assert scope["scope_complete"] is True
    inputs.check("spectral_quadratic_field_tail_audit.py", audit["auditor_sha256"])
    for name in [ORDINARY, PROFILE, SCOPE, SUPPORT, SUPPORT_AUDIT, ODD]:
        assert audit["verified_frame_input_sha256"][name] == FIXED_SHA256[name]
    parent, checked, incoming = one_source(frame), one_source(audit), one_source(scope)
    assert parent["complete"] is True and parent["excluded"] is False
    assert checked["profile_audit"] == checked["frame_audit"] == "pass" and checked["excluded"] is False
    assert checked["joint_leaf_count_before_lp"] == checked["verified_joint_leaf_count"] == 349
    assert checked["inherited_branch_count"] == len(parent["branch"]) == len(incoming["branch"]) == 2
    assert checked["support_rejected_branch_count"] == len(incoming["support_rejected_branch"]) == 1
    for row in [parent, incoming]:
        assert row["ordinary_record_file"] == ORDINARY and row["ordinary_record_sha256"] == FIXED_SHA256[ORDINARY]
        assert row["minimal_polynomial_descending"] == MINIMAL
    assert parent["rebuilt_full_ordinary_target_descending"] == FULL_TARGET[:6]
    assert parent["first_three_ordinary_rows_universal_verified"] is True
    assert len(parent["quadratic_factor"]) == 1 and parent["quadratic_factor"][0]["polynomial_descending"] == FACTOR
    assert parent["quadratic_factor"][0]["simple"] is True and parent["quadratic_factor"][0]["multiplicity"] == 1

    odd, odd_audit = inputs.load(ODD), inputs.load(ODD_AUDIT)
    old, old_checked = one_source(odd), one_source(odd_audit)
    assert odd_audit["audit_complete"] is True
    assert odd_audit["artifact_sha256"][ODD] == FIXED_SHA256[ODD]
    assert odd_audit["input_sha256"][SOURCE] == FIXED_SHA256[SOURCE]
    assert odd_audit["input_record_sha256"][ORDINARY] == FIXED_SHA256[ORDINARY]
    inputs.check("spectral_rank_one_odd_audit.py", odd_audit["artifact_sha256"]["spectral_rank_one_odd_audit.py"])
    assert old["record_file"] == old_checked["record_file"] == ORDINARY
    assert old["record_sha256"] == old_checked["record_sha256"] == FIXED_SHA256[ORDINARY]
    assert old["minimal_polynomial_descending"] == MINIMAL and old["excluded"] is False
    assert old_checked["joint_branch_count"] == len(old["joint_class"]) == old_checked["verified_rational_witness_count"] == 3
    assert old_checked["zero_trace_omitted_cartesian_branch_count"] == old_checked["verified_farkas_count"] == 0

    support, support_audit = inputs.load(SUPPORT), inputs.load(SUPPORT_AUDIT)
    support_row, support_checked = one_source(support), one_source(support_audit)
    assert support_audit["audit_complete"] is True and support_audit["audit"] == "pass"
    assert support_audit["source_sha256"] == FIXED_SHA256[SUPPORT]
    assert support_audit["branch_source_coverage_and_ordinary_index_binding_checked"] is True
    inputs.check("spectral_projection_support_audit.py", support_audit["audit_source_sha256"])
    assert support_row["complete"] is True and support_row["parent_excluded"] is False
    assert support_row["ordinary_record_file"] == ORDINARY and support_row["ordinary_record_sha256"] == FIXED_SHA256[ORDINARY]
    assert support_checked["audit"] == "pass" and support_checked["projection_branch_count"] == 3
    assert support_checked["excluded_projection_branch_count"] == 1
    projection_case = [(index, case) for index, case in enumerate(support_row["case"]) if case["family"] != "ordinary"]
    assert [index for index, _ in projection_case] == [1, 2, 3]
    original_projection = []
    for j, (case_index, case) in enumerate(projection_case):
        joint = old["joint_class"][j]
        assert joint["configuration"]["status"] == "rationally feasible"
        assert case["family"] == "rank_one" and case["source_file"] == ODD and case["joint_class_index"] == j
        assert case["allowed_deletion_index"] == joint["allowed_deletion_index"]
        assert case["excluded"] == (j == 2)
        original_projection.append({"support_case_index": case_index, "projection_joint_class_index": j,
                                    "family": "rank_one", "source_file": ODD, "source_sha256": FIXED_SHA256[ODD],
                                    "allowed_deletion_index": joint["allowed_deletion_index"],
                                    "full_ordinary_column_by_allowed_index": [ordinary["deck"][i] for i in joint["allowed_deletion_index"]],
                                    "original_rational_status": "rationally feasible", "inherited_support_excluded": case["excluded"]})
    rejected = {"support_case_index": 3, "family": "rank_one", "source_file": ODD, "projection_joint_class_index": 2}
    assert checked["inherited_support_rejected_branch"] == [rejected]
    assert incoming["support_rejected_branch"] == [rejected | {"source_sha256": FIXED_SHA256[ODD]}]

    checked_leaf = {}
    for row in checked["verified_leaf_identity"]:
        identity = (row["inherited_projection_identity"]["inherited_branch_index"], row["joint_leaf_index"])
        assert identity not in checked_leaf
        checked_leaf[identity] = row
    assert len(checked_leaf) == 349
    all_leaf, retained_leaf, consumed = [], [], set()
    for b, (branch, branch_checked, branch_incoming) in enumerate(zip(parent["branch"], checked["verified_inherited_branch"], incoming["branch"])):
        identity = branch["inherited_projection_identity"]
        expected_identity = {"inherited_branch_index": b, "support_case_index": b + 1, "family": "rank_one",
                             "source_file": ODD, "source_sha256": FIXED_SHA256[ODD], "projection_joint_class_index": b}
        assert identity == branch_checked["inherited_projection_identity"] == expected_identity
        assert all(branch_incoming[name] == value for name, value in expected_identity.items())
        allowed = branch["before_field_allowed_deletion_index"]
        assert allowed == branch_checked["before_field_allowed_deletion_index"] == branch_incoming["allowed_deletion_index"] == old["joint_class"][b]["allowed_deletion_index"]
        assert branch["omitted_all_zero_joint_class"] == branch_checked["omitted_all_zero_joint_class"] == []
        assert len(branch["leaf"]) == branch_checked["verified_joint_leaf_count"]
        assert branch["excluded"] is False and branch_checked["excluded"] is False
        for leaf_index, leaf in enumerate(branch["leaf"]):
            pair = (b, leaf["joint_leaf_index"])
            assert leaf["joint_leaf_index"] == leaf_index and pair not in consumed
            consumed.add(pair)
            verified = checked_leaf[pair]
            assert verified["inherited_projection_identity"] == identity
            for name in ["field_class_index_by_factor", "allowed_deletion_index"]:
                assert leaf[name] == verified[name]
            indices = leaf["allowed_deletion_index"]
            assert len(indices) == len(set(indices)) and set(indices) <= set(allowed)
            assert leaf["full_target"] == FULL_TARGET and len(leaf["factor_frame"]) == 1
            factor = leaf["factor_frame"][0]
            assert factor["factor_position"] == 0 and factor["factor_polynomial_descending"] == FACTOR
            assert factor["field_class_index"] == leaf["field_class_index_by_factor"][0]
            assert set(factor["beta_ascending"]) == {str(i) for i in indices}
            assert len(leaf["full_column_by_allowed_index"]) == len(indices) == len(factor["scaled_norm_by_allowed_index"])
            for index, column, norm in zip(indices, leaf["full_column_by_allowed_index"], factor["scaled_norm_by_allowed_index"]):
                assert column == ordinary["deck"][index] + [norm]
            status = leaf["configuration"]["status"]
            assert status == verified["configuration_status"] and status in {"infeasible", "rationally feasible"}
            output = {"inherited_projection_identity": identity, "joint_leaf_index": leaf_index,
                      "field_class_index_by_factor": leaf["field_class_index_by_factor"],
                      "allowed_deletion_index": indices, "full_column_by_allowed_index": leaf["full_column_by_allowed_index"],
                      "full_target": leaf["full_target"], "factor_frame": leaf["factor_frame"],
                      "original_configuration_status": status, "frozen_leaf_sha256": digest(json.dumps(leaf, sort_keys=True, separators=(",", ":")).encode()),
                      "old_independent_leaf_audit": "pass", "complete_leaf_excluded": True}
            if status == "rationally feasible":
                expected = RETAINED[pair]
                assert indices == expected["allowed"]
                assert [factor["beta_ascending"][str(i)] for i in indices] == expected["beta"]
                assert factor["positive_row_scale"] == expected["scale"] and factor["scaled_norm_by_allowed_index"] == expected["scaled_norm"]
                output["exclusion_source"] = "complete hand proof"
                output["hand_proof_coverage"] = expected["proof"]
                retained_leaf.append(output)
            else:
                assert pair not in RETAINED
                output["exclusion_source"] = "frozen full-row Farkas certificate independently verified in " + AUDIT
            all_leaf.append(output)
    assert consumed == set(checked_leaf) and len(all_leaf) == 349
    assert {(row["inherited_projection_identity"]["inherited_branch_index"], row["joint_leaf_index"]) for row in retained_leaf} == set(RETAINED)
    assert len(retained_leaf) == 3
    assert parent["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == sorted(set().union(*(set(row["allowed_deletion_index"]) for row in retained_leaf)))
    return {
        "format_version": 1, "kind": "frozen identity manifest for an independently audited hand exclusion", "complete": True,
        "source_file": SOURCE, "source_sha256": FIXED_SHA256[SOURCE], "source_id": 23,
        "spectrum_key": KEY, "F_coefficient_descending": F_COEFFICIENT, "ordinary_record_file": ORDINARY,
        "ordinary_record_sha256": FIXED_SHA256[ORDINARY], "ordinary_deck_size": 480,
        "minimal_polynomial_descending": MINIMAL, "simple_quadratic_factor_descending": FACTOR,
        "characteristic_polynomial": "(x+5)^41*(x-9)*(x-11)^11*(x-13)^4*(x^2-23*x+110)",
        "full_ordinary_target": FULL_TARGET[:6], "full_augmented_target": FULL_TARGET,
        "parent_frame_complete": parent["complete"], "parent_profile_independent_audit": checked["profile_audit"],
        "parent_frame_independent_audit": checked["frame_audit"], "older_rank_one_parent_audit": old_checked,
        "original_projection_branch_count": 3, "original_projection_branch": original_projection,
        "inherited_support_rejected_branch": [rejected], "original_quadratic_branch_count": 2,
        "original_joint_leaf_count": 349, "inherited_full_row_farkas_leaf_count": 346,
        "original_retained_leaf_count": 3, "original_retained_leaf": retained_leaf,
        "all_original_joint_leaf": all_leaf, "all_original_leaf_and_support_branch_coverage_complete": True,
        "hand_proof_sha256": PROOF_SHA256, "hand_proof_independent_audit_mode": "four frozen Markdown audits accepted by Root",
        "whole_parent_exclusion": True, "excluded_source_id": [23], "new_global_exclusion_count": 1,
        "theoretical_exclusion_independently_audited": True, "metadata_independent_execution_audit_complete": False,
        "mathematical_certificates_recomputed": False, "linear_programs_run": False, "enumeration_run": False,
        "polynomial_or_square_root_computation_run": False,
        "scope_limitation": "Only source 23 is excluded. This manifest records identities and coverage; the B28 independent union audit will separately verify its metadata. General 59-line existence remains unresolved.",
        "input_sha256": dict(sorted(inputs.sha256.items())),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--actual-go", action="store_true")
    args = parser.parse_args()
    assert args.actual_go, "Static review and Root's actual GO are required before this one-shot metadata run"
    resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
    output = WORK / (PREFIX + ".json")
    assert not output.exists(), "Refusing to replace a frozen manifest"
    inputs = Input()
    result = assess(inputs)
    result["manifest_script_sha256"] = digest(Path(__file__).read_bytes())
    result["process_cpu_seconds_including_import_before_output"] = cpu()
    result["whole_process_cpu_budget_seconds"] = 1
    encoded = json.dumps(result, indent=2) + "\n"
    assert cpu() < 0.95, "Insufficient remaining CPU margin for final output"
    with output.open("x") as stream:
        stream.write(encoded)
    print(json.dumps({"complete": True, "whole_parent_exclusion": True, "excluded_source_id": [23],
                      "checked_input_count": len(inputs.sha256), "process_cpu_seconds_after_output": cpu()}, indent=2))


if __name__ == "__main__":
    main()
