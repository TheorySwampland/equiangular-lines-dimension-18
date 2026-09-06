"""Bind the accepted source-55 proof to frozen saved data and byte hashes.

This script only copies stored fields, checks metadata identity, and hashes
files. It does not evaluate polynomials, generate a deck, reconstruct omitted
branches, solve a count problem, or replay a mathematical certificate.
Do not execute before ROOT approves this exact static script.
"""

import time
import signal
import resource


def cpu_limit_reached(signum, frame):
    raise SystemExit("source55 metadata CPU deadline reached")


resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
signal.signal(signal.SIGPROF, cpu_limit_reached)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.75 - time.process_time()))

import hashlib
import json
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = WORK / "spectral_integer_source55_closure_manifest.json"
SOURCE_ID = 55
KEY = "1a94997cdc88ae8f48fb5c4bb67dd579adedc89d4e02c2a5d93cfe1820ecb678"
ORDINARY = f"spectral_deletion_resume_record/{KEY}.json"
BASE = "spectral_exclusion_summary_integral_projection.json"
BASE_INPUT = "spectral_exclusion_summary_integral_projection_input.json"
BASE_AUDIT = "spectral_exclusion_summary_integral_projection_audit.json"
SOURCE = "spectral_general_enum.json"
RANK_ONE = "spectral_rank_one_general.json"
RANK_ONE_AUDIT = "spectral_rank_one_general_audit.json"
SUPPORT = "spectral_projection_support.json"
SUPPORT_AUDIT = "spectral_projection_support_audit.json"
PROOF = "spectral_integer_source55_rank_two_projection.md"
PROOF_AUDIT = "spectral_integer_source55_rank_two_projection_audit.md"
TARGET = [59, 59, -472, -226, 1004, 116, -432]
DOMAIN = {
    0: [0, 6, 7, 22, 25, 34, 59, 68, 97, 102, 148, 216, 263, 294],
    1: [0, 6, 7, 25, 34, 97, 171, 244, 263],
    2: [0, 6, 7, 17, 25, 34, 42, 53, 69, 97, 113, 263, 322],
}
EXPECTED = {
    BASE: "e7e1930c9b286aeb9ffe478f6dbdffe7d0867653a485f5cf04080cfe917e479a",
    BASE_INPUT: "14a8c4013dc2350f9413ab31d4b538e8e8561aa0de4198f28d3eebe03f857606",
    BASE_AUDIT: "fd5dab214e5af3f2e10b1061b7c71bfcdca666018e529c9a9111393ecaf5a4b4",
    SOURCE: "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    ORDINARY: "04b04cfa810fc93af7b14d213e01babcf6f9411f36e167be079b2d06036c1a28",
    RANK_ONE: "81e61946830d3d701c0328512bdc55fa0eae8e313a73f820b21d801e394b2eef",
    RANK_ONE_AUDIT: "0784232fbee6a4dad9382ad1fb031a0ec66aa1231573201a2d78fddcf4d7ac22",
    SUPPORT: "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
    SUPPORT_AUDIT: "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
    PROOF: "aeb76c67aef0386499ddd09684699ebee44c278e1ba17ab673d37a4745636e92",
    PROOF_AUDIT: "bcb5f47d739d9a1078c0f67e4b6e63cc9d0975032daa1a5a22c1ba504864f036",
}

# These are transcriptions of the accepted hand proof, not computed data.
HAND_NORMALIZATION = {
    0: {
        "simple_vector_order": ["z", "b", "c"],
        "simple_eigenvalue_order": [14, 7, 15],
        "squared_norm": [1995, 504, 30],
        "raw_positive_diagonal_divisor_for_squared_coordinate": [1, 64, 256],
        "absolute_coordinate_rows_in_full_domain_order": [
            [5, 7, 9, 7, 3, 11, 3, 5, 15, 1, 9, 13, 15, 15],
            [2, 0, 2, 0, 4, 4, 4, 2, 6, 6, 2, 6, 8, 6],
            [0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 0, 1],
        ],
        "all_z_coordinates_odd": True,
        "all_b_coordinates_even": True,
    },
    2: {
        "simple_vector_order": ["z", "b", "c"],
        "simple_eigenvalue_order": [14, 7, 15],
        "squared_norm": [1995, 504, 40],
        "raw_positive_diagonal_divisor_for_squared_coordinate": [1, 64, 192],
        "absolute_coordinate_rows_in_full_domain_order": [
            [5, 7, 9, 1, 3, 11, 5, 3, 11, 15, 9, 15, 1],
            [2, 0, 2, 1, 4, 4, 5, 3, 3, 6, 5, 8, 6],
            [0, 0, 0, 1, 0, 0, 1, 1, 1, 0, 1, 0, 2],
        ],
        "G_diagonal_in_full_domain_order": [
            0, 18, 12, 12, 18, 12, 0, 18, 12, 0, 12, 0, 12,
        ],
        "all_z_coordinates_odd": True,
    },
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def one_source(document):
    matches = [row for row in document["candidate"] if row["source_id"] == SOURCE_ID]
    require(len(matches) == 1, "source55 must occur exactly once")
    return matches[0]


def take(record, names):
    return {name: record[name] for name in names}


def main():
    require(not OUTPUT.exists(), "refusing to replace an existing manifest")
    decoded = {}
    input_file = {}
    for name, expected in EXPECTED.items():
        raw = (WORK / name).read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        require(digest == expected, "frozen input changed: " + name)
        input_file[name] = {"sha256": digest, "bytes": len(raw)}
        if name.endswith(".json"):
            decoded[name] = json.loads(raw)

    baseline, snapshot, baseline_audit = [decoded[name] for name in (BASE, BASE_INPUT, BASE_AUDIT)]
    parent = one_source(baseline)
    source = decoded[SOURCE]
    source_polynomial = source["polynomial"][SOURCE_ID - 1]
    ordinary = decoded[ORDINARY]
    rank_one = one_source(decoded[RANK_ONE])
    rank_one_audit = one_source(decoded[RANK_ONE_AUDIT])
    support = one_source(decoded[SUPPORT])
    support_audit = one_source(decoded[SUPPORT_AUDIT])

    require(baseline["frozen_batch"] == snapshot["frozen_batch"]
            == baseline_audit["frozen_batch"] == "B28", "wrong baseline batch")
    require(baseline["summary_complete"] is True
            and baseline_audit["audit_complete"] is True
            and baseline_audit["freeze_recommended"] is True, "baseline incomplete")
    require(baseline["source_count"] == source["polynomial_count"] == 1718
            and source["complete"] is True, "source enumeration metadata incomplete")
    require(baseline["remaining_source_id"] == [38, 55]
            and baseline["remaining_count"] == 2
            and parent["remain"] is True, "wrong B28 survivor identity")
    require(baseline["source_sha256"] == EXPECTED[SOURCE], "source digest mismatch")
    require(baseline_audit["artifact_sha256"][BASE] == EXPECTED[BASE]
            and baseline_audit["artifact_sha256"][BASE_INPUT] == EXPECTED[BASE_INPUT],
            "baseline audit binds different bytes")
    require(baseline["input_sha256"] == snapshot["input_sha256"]
            == baseline_audit["input_sha256"], "B28 input maps differ")
    for name in (SOURCE, ORDINARY, RANK_ONE, RANK_ONE_AUDIT, SUPPORT, SUPPORT_AUDIT):
        require(snapshot["input_sha256"][name] == EXPECTED[name],
                "B28 input digest mismatch: " + name)

    require(parent["spectrum_key"] == ordinary["spectrum_key"] == KEY,
            "source coefficient key mismatch")
    require(source_polynomial["coefficient"] == parent["F_coefficient_descending"]
            == ordinary["F_coefficient"], "saved source coefficients differ")
    require(parent["ordinary_record_file"] == ORDINARY
            and parent["ordinary_record_sha256"] == EXPECTED[ORDINARY],
            "B28 ordinary binding mismatch")
    require(ordinary["origin"]["original_source_id"] == SOURCE_ID,
            "ordinary source identity mismatch")
    require(ordinary["complete"] is True
            and ordinary["deck_size"] == len(ordinary["deck"]) == 381,
            "complete ordinary deck metadata mismatch")
    require(ordinary["target"] == TARGET and ordinary["initial"] == [1, 1, -8],
            "full ordinary target or prefix changed")
    require(all(len(column) == 7 for column in ordinary["deck"]),
            "ordinary column schema mismatch")
    require(ordinary["distinct_eigenvalue_count"] == 7
            and ordinary["eleven_multiplicity"] == 9, "ordinary spectrum metadata")

    require(decoded[RANK_ONE]["assessment_complete"] is True
            and decoded[RANK_ONE_AUDIT]["audit_complete"] is True,
            "rank-one upstream audit incomplete")
    require(rank_one["entire_spectrum_integral"] is True
            and rank_one["simple_integer_eigenvalue"] == [14, 7, 15]
            and rank_one["deletion_deck_size"] == 381
            and rank_one["record_file"] == ORDINARY
            and rank_one["record_sha256"] == EXPECTED[ORDINARY],
            "rank-one source binding mismatch")
    require(rank_one["excluded"] is False
            and rank_one["rationally_feasible_joint_class_index"] == [0, 1, 2]
            and len(rank_one["joint_class"]) == 20, "rank-one branch identity")
    require([row["eigenvalue"] for row in rank_one["root"]] == [14, 7, 15],
            "simple-root order mismatch")
    require([row["positive_rank_one_trace"] for row in rank_one["root"]]
            == [1995, 32256, 7680], "raw simple trace mismatch")
    require(all(len(row["diagonal"]) == len(row["squarefree_class"]) == 381
                for row in rank_one["root"]), "full simple diagonal row missing")
    require([row["configuration"]["status"] for row in rank_one["joint_class"]]
            == ["rationally feasible"] * 3 + ["infeasible"] * 17,
            "saved joint disposition changed")
    for name, value in {
        "deletion_deck_size": 381,
        "reconstructed_diagonal_count": 1143,
        "arithmetic_class_rejection_count": 73,
        "joint_branch_count": 20,
        "zero_trace_omitted_cartesian_branch_count": 36,
        "verified_farkas_count": 17,
        "verified_rational_witness_count": 3,
    }.items():
        require(rank_one_audit[name] == value, "saved rank-one audit field: " + name)
    require(rank_one_audit["record_file"] == ORDINARY
            and rank_one_audit["record_sha256"] == EXPECTED[ORDINARY],
            "rank-one audit ordinary binding mismatch")

    require(decoded[SUPPORT]["complete"] is True
            and decoded[SUPPORT_AUDIT]["audit_complete"] is True
            and support["complete"] is True, "support metadata incomplete")
    require(support["ordinary_record_file"] == ORDINARY
            and support["ordinary_record_sha256"] == EXPECTED[ORDINARY]
            and support["deletion_deck_size"] == 381, "support ordinary binding")
    require(support["parent_excluded"] is False
            and support["projection_branch_count"] == 3
            and len(support["case"]) == 4, "support branch coverage mismatch")
    ordinary_case = support["case"][0]
    require(ordinary_case["family"] == "ordinary"
            and ordinary_case["allowed_deletion_index"] == list(range(381))
            and ordinary_case["excluded"] is False, "ordinary support case changed")
    for index in (0, 1, 2):
        joint = rank_one["joint_class"][index]
        case = support["case"][index + 1]
        require(joint["allowed_deletion_index"] == DOMAIN[index]
                and joint["squarefree_class_by_simple_eigenvalue"] == [1, 1, index + 1],
                "complete joint domain or squareclass changed")
        require(case["family"] == "rank_one" and case["source_file"] == RANK_ONE
                and case["joint_class_index"] == index
                and case["allowed_deletion_index"] == DOMAIN[index]
                and case["excluded"] is (index == 1), "support case identity changed")
    rejected = support["case"][2]["factor_support"][0]
    require(rejected["factor_index"] == 0
            and rejected["trace_support_interval"] == [15, 15]
            and rejected["remaining_integer_support"] == []
            and rejected["excluded"] is True
            and support["factor"][0]["factor_x_descending"] == [1, -15],
            "old branch-1 support rejection changed")
    require(support_audit["audit"] == "pass"
            and support_audit["projection_branch_count"] == 3
            and support_audit["excluded_projection_branch_count"] == 1
            and support_audit["ordinary_deletion_type_count"] == 381,
            "support audit coverage mismatch")

    retained = []
    for index in (0, 2):
        allowed = rank_one["joint_class"][index]["allowed_deletion_index"]
        retained.append({
            "joint_class_index": index,
            "original_support_case_index": index + 1,
            "squareclass_in_simple_root_order":
                rank_one["joint_class"][index]["squarefree_class_by_simple_eigenvalue"],
            "allowed_deletion_index": allowed,
            "ordinary_columns_in_allowed_order": [ordinary["deck"][i] for i in allowed],
            "complete_ordinary_target": ordinary["target"],
            "simple_raw_diagonal_rows": [
                {
                    "eigenvalue": root["eigenvalue"],
                    "positive_rank_one_trace": root["positive_rank_one_trace"],
                    "diagonal_in_allowed_order": [root["diagonal"][i] for i in allowed],
                    "squareclass_in_allowed_order":
                        [root["squarefree_class"][i] for i in allowed],
                }
                for root in rank_one["root"]
            ],
            "normalization_transcribed_from_accepted_hand_proof": HAND_NORMALIZATION[index],
        })

    manifest = {
        "format_version": 1,
        "scope": "Entire source55 parent: complete inherited branch coverage and accepted hand closure",
        "packaging_only": True,
        "mathematical_program_or_proof_replay_run": False,
        "source_id": SOURCE_ID,
        "integer_spectrum_id_in_accepted_hand_proof": 24,
        "spectrum_key": KEY,
        "source_polynomial_record": source_polynomial,
        "upstream_B28": take(baseline, [
            "frozen_batch", "source_file", "source_sha256", "source_count",
            "source_enumeration_complete", "remaining_count", "remaining_source_id",
        ]),
        "upstream_parent": take(parent, [
            "source_id", "F_coefficient_descending", "spectrum_key", "status", "remain",
            "ordinary_deletion_status", "ordinary_deletion_complete",
            "ordinary_record_file", "ordinary_record_sha256",
            "simple_integer_classification", "simple_integer_rank_one_assessed",
            "projection_support_status", "projection_support_parent_complete",
            "projection_support_parent_independently_audited",
        ]),
        "complete_ordinary_deck": take(ordinary, [
            "complete", "deck_size", "deck", "target", "initial", "squarefree",
            "F_coefficient", "distinct_eigenvalue_count", "eleven_multiplicity",
            "spectrum_key", "origin",
        ]),
        "rank_one_parent": rank_one,
        "rank_one_saved_audit": rank_one_audit,
        "omitted_cartesian_coverage": {
            "count": rank_one_audit["zero_trace_omitted_cartesian_branch_count"],
            "authority": RANK_ONE_AUDIT,
            "scope": "Inherited audit count with the complete saved root and class-status data",
            "omitted_branches_reconstructed_by_this_script": False,
        },
        "projection_support_parent": {
            **take(support, [
                "source_id", "ordinary_record_file", "ordinary_record_sha256",
                "deletion_deck_size", "case", "ordinary_support_excluded",
                "projection_branch_count", "all_projection_branches_support_excluded",
                "parent_excluded", "complete",
            ]),
            "factor_identity": [
                take(row, [
                    "factor_t_descending", "factor_x_descending", "degree",
                    "multiplicity", "rank", "projection_diagonal_denominator",
                    "projection_diagonal_functional",
                ])
                for row in support["factor"]
            ],
        },
        "projection_support_saved_audit": support_audit,
        "full_retained_branch": retained,
        "accepted_hand_proof": {
            "main_file": PROOF,
            "full_independent_audit_file": PROOF_AUDIT,
            "conclusion": "source_55_entire_parent_excluded",
            "newly_excluded_joint_class_index": [0, 2],
            "previous_support_excluded_joint_class_index": [1],
            "branch_0_obstruction": "Odd nonzero u in 7Z^59 has norm at least 49*59, but norm is 49*51",
            "branch_2_necessary_count_pairs": [[2, 22], [8, 18], [14, 14], [20, 10]],
            "branch_2_obstruction": "Lattice requires N18>=10; full ordinary and norm equations give N18<=6",
            "count_witness_support_pruning_used": False,
            "old_high_coordinate_or_type322_capacity_used": False,
            "mathematical_verification_performed_by_this_script": False,
        },
        "input_file": input_file,
        "producer_file": Path(__file__).name,
        "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "cpu_limit_seconds_including_import_and_output": 1,
        "working_cpu_limit_seconds_including_import_and_output": 0.75,
        "limitation": "Identity and byte binding only; mathematical correctness rests on the frozen hand proof and audits.",
    }
    encoded = (json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    with OUTPUT.open("xb") as stream:
        stream.write(encoded)
    print(json.dumps({
        "manifest_file": OUTPUT.name,
        "manifest_sha256": hashlib.sha256(encoded).hexdigest(),
        "input_file_count": len(EXPECTED),
        "cpu_seconds_total_before_report": time.process_time(),
        "mathematical_program_or_proof_replay_run": False,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
