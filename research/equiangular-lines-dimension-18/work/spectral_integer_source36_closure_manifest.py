"""Package frozen source-36 evidence using metadata and byte hashes only.

No mathematical program, factorization, deletion generation, LP, support
classification, graph search, or proof replay is performed. Run only after
ROOT authorizes the single metadata-only execution.
"""

import resource

resource.setrlimit(resource.RLIMIT_CPU, (1, 1))

import hashlib
import json
from pathlib import Path
import time


WORK = Path(__file__).resolve().parent
OUTPUT = WORK / "spectral_integer_source36_closure_manifest.json"
SOURCE_ID = 36
KEY = "6681f9c8c5adb38957d248d4993495526ebfcde6db5bc1f62786ce36fd0c7c1f"
ORDINARY = f"spectral_deletion_resume_record/{KEY}.json"
ALLOWED = [1, 3, 5, 8, 9, 12, 15, 16]

EXPECTED = {
    "spectral_exclusion_summary_last_quadratic.json":
        "d5bd2dca05d671608ce7e7983419a16c25a232bc516a4be1e782d1fb788b50e3",
    "spectral_exclusion_summary_last_quadratic_audit.json":
        "07e5dc0ba51435a2f17d6420c76a9d9d65b9339f2fd4d577f58a8c21793539fb",
    "spectral_exclusion_summary_last_quadratic.md":
        "51016b2cb5f5fa06dd7b208de19fdf8bb6b6bc49d8d406105bf34084e40a53c6",
    "spectral_general_enum.json":
        "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    ORDINARY:
        "ff0a54ee4153815be961a05f2d8623a234512a6e77f0339c7a6470269ae131ea",
    "spectral_rank_one_general.json":
        "81e61946830d3d701c0328512bdc55fa0eae8e313a73f820b21d801e394b2eef",
    "spectral_rank_one_general_audit.json":
        "0784232fbee6a4dad9382ad1fb031a0ec66aa1231573201a2d78fddcf4d7ac22",
    "spectral_projection_support.json":
        "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
    "spectral_projection_support_audit.json":
        "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
    "spectral_rank_one_two_core.md":
        "24030126c2a39971ca30a622d78928a891b62776181aceebf044fa6dadc093b4",
    "spectral_integer_source36_hand.md":
        "30357c58b477654dd05cd03e56694f9e58139ff0de4ede7f604bf8aff38f8be4",
    "spectral_integer_source36_hand_audit.md":
        "c73bccfc1676f4dc4f989a69ecf02db7436937bffc4bfd762513e53fdde8d4ab",
    "spectral_integer_source36_closure.md":
        "b1f21a0aed125cddb17df46e0f36eef2c28280d95b9fadfad349e43973bdeeff",
    "spectral_integer_source36_closure_audit.md":
        "bbfdf298fb1c136772bb3817dc2376528b7f4b20ea0b5fbb70590041390874d9",
    "spectral_integer_source36_u4_hand.md":
        "a7908e39006650c9ebe1263973a7f0f3649c6acf91dfe4af5d1a15d8b710830b",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def one_source(records):
    matches = [item for item in records if item["source_id"] == SOURCE_ID]
    require(len(matches) == 1, "Source 36 must occur exactly once")
    return matches[0]


def take(record, names):
    return {name: record[name] for name in names}


def main():
    require(not OUTPUT.exists(), "Refusing to replace an existing manifest")
    decoded = {}
    input_metadata = {}
    for name, expected_hash in EXPECTED.items():
        data = (WORK / name).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        require(digest == expected_hash, f"Frozen input changed: {name}")
        input_metadata[name] = {"sha256": digest, "bytes": len(data)}
        if name.endswith(".json"):
            decoded[name] = json.loads(data)

    baseline_name = "spectral_exclusion_summary_last_quadratic.json"
    baseline = decoded[baseline_name]
    baseline_audit = decoded["spectral_exclusion_summary_last_quadratic_audit.json"]
    source = decoded["spectral_general_enum.json"]
    parent = one_source(baseline["candidate"])
    ordinary = decoded[ORDINARY]
    rank_one = one_source(decoded["spectral_rank_one_general.json"]["candidate"])
    rank_one_audit = one_source(
        decoded["spectral_rank_one_general_audit.json"]["candidate"]
    )
    support = one_source(decoded["spectral_projection_support.json"]["candidate"])
    support_audit = one_source(
        decoded["spectral_projection_support_audit.json"]["candidate"]
    )
    source_polynomial = source["polynomial"][SOURCE_ID - 1]

    require(baseline["frozen_batch"] == "B26", "Wrong baseline batch")
    require(baseline["summary_complete"] is True, "Incomplete baseline metadata")
    require(baseline["source_count"] == 1718, "Wrong frozen source size")
    require(baseline["remaining_count"] == 15, "Wrong B26 remaining count")
    require(SOURCE_ID in baseline["remaining_source_id"], "Source absent from B26")
    require(parent["remain"] is True, "Source 36 is not a B26 survivor")
    require(parent["spectrum_key"] == KEY, "Wrong source coefficient key")
    require(baseline["source_sha256"] == EXPECTED["spectral_general_enum.json"],
            "Source digest binding mismatch")
    require(baseline_audit["audit_complete"] is True, "Baseline audit incomplete")
    require(baseline_audit["artifact_sha256"][baseline_name] == EXPECTED[baseline_name],
            "Baseline audit binds different bytes")
    for name in (ORDINARY, "spectral_rank_one_general.json",
                 "spectral_projection_support.json"):
        require(baseline["input_sha256"][name] == EXPECTED[name],
                f"Baseline input binding mismatch: {name}")

    require(source["complete"] is True and source["polynomial_count"] == 1718,
            "Incomplete source metadata")
    require(source_polynomial["coefficient"] == parent["F_coefficient_descending"],
            "Saved source and baseline coefficients differ")
    require(ordinary["F_coefficient"] == parent["F_coefficient_descending"],
            "Saved ordinary and baseline coefficients differ")
    require(ordinary["complete"] is True and ordinary["deck_size"] == 17,
            "Ordinary deck metadata incomplete")
    require(len(ordinary["deck"]) == 17, "Saved ordinary deck has wrong size")
    require(ordinary["spectrum_key"] == KEY, "Ordinary key mismatch")
    require(parent["ordinary_record_file"] == ORDINARY, "Ordinary path mismatch")
    require(parent["ordinary_record_sha256"] == EXPECTED[ORDINARY],
            "Ordinary digest mismatch")

    require(rank_one["entire_spectrum_integral"] is True, "Noninteger parent")
    require(rank_one["simple_integer_eigenvalue"] == [10], "Wrong simple-root record")
    require(rank_one["deletion_deck_size"] == 17, "Rank-one deck size mismatch")
    require(rank_one["record_file"] == ORDINARY, "Rank-one ordinary path mismatch")
    require(rank_one["record_sha256"] == EXPECTED[ORDINARY],
            "Rank-one ordinary digest mismatch")
    require(len(rank_one["joint_class"]) == 1, "Unexpected rank-one branch count")
    require(rank_one["rationally_feasible_joint_class_index"] == [0],
            "Unexpected retained rank-one identity")
    require(rank_one["joint_class"][0]["allowed_deletion_index"] == ALLOWED,
            "Rank-one full eight-type domain changed")
    require(rank_one_audit["joint_branch_count"] == 1
            and rank_one_audit["zero_trace_omitted_cartesian_branch_count"] == 0,
            "Rank-one audit branch coverage mismatch")
    require(decoded["spectral_rank_one_general_audit.json"]["audit_complete"] is True,
            "Rank-one upstream audit incomplete")

    require(support["complete"] is True and support["parent_excluded"] is False,
            "Unexpected support parent status")
    require(support["ordinary_record_file"] == ORDINARY
            and support["ordinary_record_sha256"] == EXPECTED[ORDINARY],
            "Support ordinary identity mismatch")
    require(support["deletion_deck_size"] == 17, "Support deck size mismatch")
    require(len(support["case"]) == 2, "Unexpected support case count")
    require(support["case"][0]["family"] == "ordinary"
            and support["case"][0]["allowed_deletion_index"] == list(range(17))
            and support["case"][0]["excluded"] is False,
            "Ordinary support domain changed")
    retained = support["case"][1]
    require(retained["family"] == "rank_one"
            and retained["source_file"] == "spectral_rank_one_general.json"
            and retained["joint_class_index"] == 0
            and retained["allowed_deletion_index"] == ALLOWED
            and retained["excluded"] is False,
            "Retained support branch identity changed")
    require(support["projection_branch_count"] == 1
            and support_audit["projection_branch_count"] == 1
            and support_audit["excluded_projection_branch_count"] == 0
            and support_audit["audit"] == "pass",
            "Support audit coverage mismatch")
    require(decoded["spectral_projection_support_audit.json"]["audit_complete"] is True,
            "Support upstream audit incomplete")

    manifest = {
        "format_version": 1,
        "scope": "Complete source 36 parent; frozen hand proof and full theory audit",
        "packaging_only": True,
        "mathematical_program_or_proof_replay_run": False,
        "source_id": SOURCE_ID,
        "spectrum_key": KEY,
        "source_polynomial_record": source_polynomial,
        "upstream_B26": take(baseline, [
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
        "rank_one_parent": take(rank_one, [
            "source_id", "entire_spectrum_integral", "simple_integer_eigenvalue",
            "minimal_polynomial_descending", "deletion_deck_size", "root",
            "joint_class", "rationally_feasible_joint_class_index", "excluded",
            "record_file", "record_sha256",
        ]),
        "rank_one_saved_audit": rank_one_audit,
        "projection_support_parent": {
            **take(support, [
                "source_id", "ordinary_record_file", "ordinary_record_sha256",
                "deletion_deck_size", "case", "ordinary_support_excluded",
                "projection_branch_count", "all_projection_branches_support_excluded",
                "parent_excluded", "complete",
            ]),
            "factor_identity": [
                take(item, [
                    "factor_t_descending", "factor_x_descending", "degree",
                    "multiplicity", "rank", "projection_diagonal_denominator",
                    "projection_diagonal_functional",
                ])
                for item in support["factor"]
            ],
        },
        "projection_support_saved_audit": support_audit,
        "full_rank_one_allowed_deletion_index": ALLOWED,
        "accepted_hand_proof": {
            "preflight": "spectral_integer_source36_hand.md",
            "preflight_full_audit": "spectral_integer_source36_hand_audit.md",
            "closure": "spectral_integer_source36_closure.md",
            "closure_full_audit": "spectral_integer_source36_closure_audit.md",
            "linked_u4_note": "spectral_integer_source36_u4_hand.md",
            "old_linked_two_core_note": "spectral_rank_one_two_core.md",
            "necessary_parameter_pair_e_u": [[0, 4], [1, 3], [1, 4], [2, 3], [2, 4]],
            "closure_case": [
                "u=4: all signs, PSD balance, common A projection",
                "u=3: mixed signs, common A projection",
                "u=3: equal signs, all e-prime, C-coordinate compatibility",
            ],
            "conclusion": "source_36_entire_parent_excluded",
            "count_witness_support_pruning_used": False,
            "mathematical_verification_performed_by_this_script": False,
        },
        "input_file": input_metadata,
        "producer_file": Path(__file__).name,
        "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "cpu_limit_seconds": 1,
        "limitation": (
            "This manifest preserves identities, complete saved domains, and frozen "
            "proof bytes. It does not independently replay the mathematics."
        ),
    }
    encoded = (json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True)
               + "\n").encode("utf-8")
    with OUTPUT.open("xb") as stream:
        stream.write(encoded)
    print(json.dumps({
        "manifest_file": OUTPUT.name,
        "manifest_sha256": hashlib.sha256(encoded).hexdigest(),
        "input_file_count": len(EXPECTED),
        "cpu_seconds_total": time.process_time(),
        "mathematical_program_or_proof_replay_run": False,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
