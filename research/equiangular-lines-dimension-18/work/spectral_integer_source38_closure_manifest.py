"""Bind the accepted complete source-38 closure to frozen saved metadata.

Only saved fields, complete arrays, literal proof scope, and byte hashes are
copied or compared. No polynomial is evaluated, no omitted branch is rebuilt,
and no count problem, root classification, or certificate is replayed.
Do not execute, import, or compile before ROOT approves this exact script.
"""

import time
import signal
import resource


def cpu_limit_reached(signum, frame):
    raise SystemExit("source38 metadata CPU deadline reached")


resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
signal.signal(signal.SIGPROF, cpu_limit_reached)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.75 - time.process_time()))

import hashlib
import json
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = WORK / "spectral_integer_source38_closure_manifest.json"
SOURCE_ID = 38
INTEGER_ID = 14
KEY = "33436d43cdaea86940378516d1a29f03c4df32cb11db32c39487139e632571c8"
ORDINARY = f"spectral_deletion_resume_record/{KEY}.json"
BASE = "spectral_exclusion_summary_final_integer.json"
BASE_INPUT = "spectral_exclusion_summary_final_integer_input.json"
BASE_AUDIT = "spectral_exclusion_summary_final_integer_audit.json"
SOURCE = "spectral_general_enum.json"
RANK_ONE = "spectral_rank_one_general.json"
RANK_ONE_AUDIT = "spectral_rank_one_general_audit.json"
INTEGER_RANK_ONE = "spectral_rank_one.json"
INTEGER_RANK_ONE_AUDIT = "spectral_rank_one_audit.json"
SUPPORT = "spectral_projection_support.json"
SUPPORT_AUDIT = "spectral_projection_support_audit.json"
BRANCH_ZERO = "spectral_integer_source38_branch0_hand.md"
BRANCH_ZERO_AUDIT = "spectral_integer_source38_branch0_hand_audit.md"
BRANCH_SEVEN = "spectral_integer_source38_hand.md"
BRANCH_SEVEN_AUDIT = "spectral_integer_source38_hand_audit.md"
F_TWO = "spectral_integer_source38_f2_hand.md"
F_TWO_AUDIT = "spectral_integer_source38_f2_hand_audit.md"
F_ZERO = "spectral_integer_source38_f0_root_closure.md"
F_ZERO_AUDIT = "spectral_integer_source38_f0_root_closure_audit.md"
F_ZERO_INDEPENDENT_AUDIT = "spectral_integer_source38_f0_root_closure_independent_audit.md"
PROOF_CORE = [
    BRANCH_ZERO, BRANCH_ZERO_AUDIT, BRANCH_SEVEN, BRANCH_SEVEN_AUDIT,
    F_TWO, F_TWO_AUDIT, F_ZERO, F_ZERO_AUDIT, F_ZERO_INDEPENDENT_AUDIT,
]
TARGET = [59, 177, -177, -729, -216, 288, 112]
DOMAIN = {
    0: [0, 3, 14, 25, 28, 41, 42, 74, 87, 98, 105, 154, 169],
    7: [3, 5, 28, 41, 43, 101, 154],
}
EXPECTED = {
    BASE: "e8624718aa280f931fe20691d4a40d624639d802d3bba529cd4a1a5f4bd4b741",
    BASE_INPUT: "478f5d908963ca7967aab4de77dad7d77293d6e23025b370061b24c87b2b3666",
    BASE_AUDIT: "f85cbdbcc9e7f18b136d917d7af6d1ed4d90bccb63f7fe613442aca3fc698d9f",
    SOURCE: "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    ORDINARY: "ca1e87e594f51d044fc02cb7150a4e8c991a753ed266b80292a31fee6ae86bb6",
    RANK_ONE: "81e61946830d3d701c0328512bdc55fa0eae8e313a73f820b21d801e394b2eef",
    RANK_ONE_AUDIT: "0784232fbee6a4dad9382ad1fb031a0ec66aa1231573201a2d78fddcf4d7ac22",
    INTEGER_RANK_ONE: "52fd633d224993a05f651bb711cf25483e8abbcbc9564b9d8cb354ad6376e53a",
    INTEGER_RANK_ONE_AUDIT: "b5f670a966dd23ca63183c2bda4c0ce5ec1010a19735ce7bde73cb24a605c2ab",
    SUPPORT: "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
    SUPPORT_AUDIT: "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
    BRANCH_ZERO: "c57a53db9805d72ef041589e2f3f2d63981ae53786f97b3e7021ce1429970e9f",
    BRANCH_ZERO_AUDIT: "a41590f235742fcc087e47fbe2eea45439abebd223f25ccc39f768f5ead7acfc",
    BRANCH_SEVEN: "53de53f81227d684ba6b6ede7ef5587ad0cdaaec5cff9e2c607b009b9cc76ef3",
    BRANCH_SEVEN_AUDIT: "83042493580f4d0ddfefdba93228f103ccb3747540e9941dc3b61c406352f1fb",
    F_TWO: "0ccf4715f4bbe98fc7e6496819d1bc61b19783f20efbd5fda9487c41fbb76b21",
    F_TWO_AUDIT: "b64d62db82e230c592dd7ab270681f85b99a73bc2b11da4cae0a6f182794b625",
    F_ZERO: "c6dc7e5fb47bb9ec31c527b32519d0384b272a06a2c41a0537e3e75f7849a31e",
    F_ZERO_AUDIT: "2c0fd659d8a50c4375d9d11c2f13acabafac01bd648270ab7acdd119a017a4d0",
    F_ZERO_INDEPENDENT_AUDIT: "5e03dd4a6a327a6c718eb0f7b427defc34cfb952ebde3b4fdfbd643926104d29",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def one_source(document, field="source_id", value=SOURCE_ID):
    rows = [row for row in document["candidate"] if row[field] == value]
    require(len(rows) == 1, "source38 must occur exactly once: " + field)
    return rows[0]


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

    baseline, snapshot, baseline_audit = [
        decoded[name] for name in (BASE, BASE_INPUT, BASE_AUDIT)
    ]
    parent = one_source(baseline)
    source = decoded[SOURCE]
    source_polynomial = source["polynomial"][SOURCE_ID - 1]
    ordinary = decoded[ORDINARY]
    rank_one = one_source(decoded[RANK_ONE])
    rank_one_audit = one_source(decoded[RANK_ONE_AUDIT])
    integer_rank_one = one_source(
        decoded[INTEGER_RANK_ONE], "integer_spectrum_id", INTEGER_ID
    )
    integer_rank_one_audit = one_source(
        decoded[INTEGER_RANK_ONE_AUDIT], "integer_spectrum_id", INTEGER_ID
    )
    support = one_source(decoded[SUPPORT])
    support_audit = one_source(decoded[SUPPORT_AUDIT])

    require(baseline["frozen_batch"] == snapshot["frozen_batch"]
            == baseline_audit["frozen_batch"] == "B29", "wrong baseline batch")
    require(baseline["summary_complete"] is True
            and baseline_audit["audit_complete"] is True
            and baseline_audit["freeze_recommended"] is True, "baseline incomplete")
    require(baseline["source_count"] == source["polynomial_count"] == 1718
            and source["complete"] is True, "source enumeration metadata incomplete")
    require(baseline["remaining_source_id"] == [38]
            and baseline["remaining_count"] == 1
            and parent["remain"] is True, "wrong B29 survivor identity")
    require(baseline["source_sha256"] == EXPECTED[SOURCE], "source digest mismatch")
    require(baseline_audit["artifact_sha256"][BASE] == EXPECTED[BASE]
            and baseline_audit["artifact_sha256"][BASE_INPUT] == EXPECTED[BASE_INPUT],
            "baseline audit binds different bytes")
    require(baseline["input_sha256"] == snapshot["input_sha256"]
            == baseline_audit["input_sha256"], "B29 input maps differ")
    for name in (
        SOURCE, ORDINARY, RANK_ONE, RANK_ONE_AUDIT, INTEGER_RANK_ONE,
        INTEGER_RANK_ONE_AUDIT, SUPPORT, SUPPORT_AUDIT,
    ):
        require(snapshot["input_sha256"][name] == EXPECTED[name],
                "B29 input digest mismatch: " + name)

    require(parent["spectrum_key"] == ordinary["spectrum_key"] == KEY,
            "source coefficient key mismatch")
    require(source_polynomial["coefficient"] == parent["F_coefficient_descending"]
            == ordinary["F_coefficient"], "saved source coefficients differ")
    require(parent["ordinary_record_file"] == ORDINARY
            and parent["ordinary_record_sha256"] == EXPECTED[ORDINARY],
            "B29 ordinary binding mismatch")
    require(ordinary["origin"]["original_source_id"] == SOURCE_ID,
            "ordinary source identity mismatch")
    require(ordinary["complete"] is True
            and ordinary["deck_size"] == len(ordinary["deck"]) == 186,
            "complete ordinary deck metadata mismatch")
    require(ordinary["target"] == TARGET and ordinary["initial"] == [1, 3, -3],
            "full ordinary target or prefix changed")
    require(all(len(column) == 7 for column in ordinary["deck"]),
            "ordinary column schema mismatch")
    require(ordinary["distinct_eigenvalue_count"] == 7
            and ordinary["eleven_multiplicity"] == 7, "ordinary spectrum metadata")

    require(decoded[RANK_ONE]["assessment_complete"] is True
            and decoded[RANK_ONE_AUDIT]["audit_complete"] is True
            and decoded[INTEGER_RANK_ONE]["assessment_complete"] is True
            and decoded[INTEGER_RANK_ONE_AUDIT]["audit_complete"] is True,
            "rank-one upstream audit incomplete")
    require(decoded[RANK_ONE_AUDIT]["artifact_sha256"][RANK_ONE] == EXPECTED[RANK_ONE]
            and decoded[INTEGER_RANK_ONE_AUDIT]["artifact_sha256"][INTEGER_RANK_ONE]
            == EXPECTED[INTEGER_RANK_ONE], "rank-one audit artifact mismatch")
    require(rank_one["entire_spectrum_integral"] is True
            and rank_one["simple_integer_eigenvalue"] == [10, 7, 15]
            and rank_one["deletion_deck_size"] == 186
            and rank_one["record_file"] == ORDINARY
            and rank_one["record_sha256"] == EXPECTED[ORDINARY],
            "general rank-one source binding mismatch")
    require(rank_one["excluded"] is False
            and rank_one["rationally_feasible_joint_class_index"] == [0, 7]
            and len(rank_one["joint_class"]) == 11, "rank-one branch identity")
    require([row["eigenvalue"] for row in rank_one["root"]] == [10, 7, 15]
            and [row["positive_rank_one_trace"] for row in rank_one["root"]]
            == [675, 13824, 38400], "raw simple-root order or trace mismatch")
    require(all(len(row["diagonal"]) == len(row["squarefree_class"]) == 186
                for row in rank_one["root"]), "full simple diagonal row missing")
    require([row["configuration"]["status"] for row in rank_one["joint_class"]]
            == [
                "rationally feasible", "infeasible", "infeasible", "infeasible",
                "infeasible", "infeasible", "infeasible", "rationally feasible",
                "infeasible", "infeasible", "infeasible",
            ], "saved joint disposition changed")
    require(integer_rank_one["general_source_id"] == SOURCE_ID
            and integer_rank_one_audit["general_source_id"] == SOURCE_ID
            and integer_rank_one["simple_eigenvalue"] == [10, 7, 15]
            and integer_rank_one["deletion_deck_size"] == 186
            and integer_rank_one["joint_class_count"] == 11
            and integer_rank_one["rationally_feasible_joint_class_index"] == [0, 7]
            and integer_rank_one["excluded"] is False,
            "integer14 to general38 binding mismatch")
    require(integer_rank_one["spectrum"] == {
        "-5": 41, "7": 1, "9": 2, "10": 1, "11": 7, "13": 6, "15": 1,
    }, "saved integer spectrum changed")
    require(integer_rank_one["joint_class"] == rank_one["joint_class"],
            "complete integer and general joint records differ")
    require(len(integer_rank_one["root"]) == 3, "integer simple-root count")
    for integer_root, general_root in zip(integer_rank_one["root"], rank_one["root"]):
        require(take(general_root, integer_root.keys()) == integer_root,
                "saved integer and general simple-root data differ")
    for name, value in {
        "reconstructed_diagonal_count": 558,
        "arithmetic_class_rejection_count": 62,
        "joint_branch_count": 11,
        "zero_trace_omitted_cartesian_branch_count": 21,
        "verified_farkas_count": 9,
        "verified_farkas_column_count": 37,
        "verified_rational_witness_count": 2,
        "fractional_rational_witness_count": 0,
    }.items():
        require(rank_one_audit[name] == integer_rank_one_audit[name] == value,
                "saved rank-one audit field: " + name)
    require(rank_one_audit["deletion_deck_size"] == 186
            and rank_one_audit["record_file"] == ORDINARY
            and rank_one_audit["record_sha256"] == EXPECTED[ORDINARY]
            and rank_one_audit["excluded"] is False
            and integer_rank_one_audit["excluded"] is False,
            "rank-one audit ordinary binding mismatch")

    require(decoded[SUPPORT]["complete"] is True
            and decoded[SUPPORT_AUDIT]["audit_complete"] is True
            and decoded[SUPPORT_AUDIT]["source_sha256"] == EXPECTED[SUPPORT]
            and support["complete"] is True, "support metadata incomplete")
    require(support["ordinary_record_file"] == ORDINARY
            and support["ordinary_record_sha256"] == EXPECTED[ORDINARY]
            and support["deletion_deck_size"] == 186, "support ordinary binding")
    require(support["parent_excluded"] is False
            and support["ordinary_support_excluded"] is False
            and support["all_projection_branches_support_excluded"] is False
            and support["projection_branch_count"] == 2
            and len(support["case"]) == 3, "support branch coverage mismatch")
    ordinary_case = support["case"][0]
    require(ordinary_case["family"] == "ordinary"
            and ordinary_case["allowed_deletion_index"] == list(range(186))
            and ordinary_case["excluded"] is False, "ordinary support case changed")
    for case_index, joint_index in ((1, 0), (2, 7)):
        joint = rank_one["joint_class"][joint_index]
        case = support["case"][case_index]
        require(joint["allowed_deletion_index"] == DOMAIN[joint_index]
                and joint["squarefree_class_by_simple_eigenvalue"]
                == ([1, 1, 1] if joint_index == 0 else [1, 3, 1]),
                "complete joint domain or squareclass changed")
        require(case["family"] == "rank_one" and case["source_file"] == RANK_ONE
                and case["joint_class_index"] == joint_index
                and case["allowed_deletion_index"] == DOMAIN[joint_index]
                and case["excluded"] is False, "original support branch identity changed")
    require(support_audit["audit"] == "pass"
            and support_audit["parent_excluded"] is False
            and support_audit["factor_count"] == len(support["factor"]) == 6
            and support_audit["projection_branch_count"] == 2
            and support_audit["excluded_projection_branch_count"] == 0
            and support_audit["ordinary_deletion_type_count"] == 186,
            "support audit coverage mismatch")

    retained = []
    for case_index, joint_index in ((1, 0), (2, 7)):
        allowed = rank_one["joint_class"][joint_index]["allowed_deletion_index"]
        retained.append({
            "joint_class_index": joint_index,
            "original_support_case_index": case_index,
            "squareclass_in_simple_root_order":
                rank_one["joint_class"][joint_index]["squarefree_class_by_simple_eigenvalue"],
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
        })

    manifest = {
        "format_version": 1,
        "scope": "Entire source38 parent: complete inherited branch coverage and accepted hand closure",
        "packaging_only": True,
        "mathematical_program_or_proof_replay_run": False,
        "source_id": SOURCE_ID,
        "integer_spectrum_id_in_accepted_hand_proof": INTEGER_ID,
        "spectrum_key": KEY,
        "source_polynomial_record": source_polynomial,
        "upstream_B29": take(baseline, [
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
        "integer_rank_one_parent": integer_rank_one,
        "integer_rank_one_saved_audit": integer_rank_one_audit,
        "omitted_cartesian_coverage": {
            "count": rank_one_audit["zero_trace_omitted_cartesian_branch_count"],
            "authority": [RANK_ONE_AUDIT, INTEGER_RANK_ONE_AUDIT],
            "scope": "Inherited audit count with complete saved root and class-status data",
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
            "conclusion": "source_38_entire_parent_excluded",
            "proof_core_file": PROOF_CORE,
            "hand_excluded_joint_class_index": [0, 7],
            "previous_farkas_excluded_joint_class_index": [1, 2, 3, 4, 5, 6, 8, 9, 10],
            "previous_support_excluded_joint_class_index": [],
            "joint_class_closure": [
                {
                    "joint_class_index": 0,
                    "proof_files": [BRANCH_ZERO, BRANCH_ZERO_AUDIT],
                    "scope": "Complete original thirteen-type joint class 0",
                },
                {
                    "joint_class_index": 7,
                    "base_files": [BRANCH_SEVEN, BRANCH_SEVEN_AUDIT],
                    "scope": "Complete original seven-type joint class 7",
                    "complete_count_parameter": [0, 1, 2],
                    "parameter_closure": [
                        {
                            "f": 1,
                            "proof_files": [BRANCH_SEVEN, BRANCH_SEVEN_AUDIT],
                            "scope": "Mixed types 41 and 101 force inner product three",
                        },
                        {
                            "f": 2,
                            "proof_files": [F_TWO, F_TWO_AUDIT],
                            "scope": "Complete f=2 count branch and every special-point distribution",
                        },
                        {
                            "f": 0,
                            "proof_files": [F_ZERO, F_ZERO_AUDIT, F_ZERO_INDEPENDENT_AUDIT],
                            "scope": "Complete f=0 branch; integer R, B multiplicity, and every ADE rank",
                        },
                    ],
                },
            ],
            "count_witness_support_pruning_used": False,
            "same_B_fiber_multiplicity_two_used": False,
            "root_lattice_full_rank_assumed": False,
            "later_E_six_or_444_restriction_used": False,
            "mathematical_verification_performed_by_this_script": False,
        },
        "input_file": input_file,
        "producer_file": Path(__file__).name,
        "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "cpu_limit_seconds_including_import_and_output": 1,
        "working_cpu_limit_seconds_including_import_and_output": 0.75,
        "limitation": "Identity and byte binding only; mathematics rests on the frozen hand proofs and audits.",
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
