"""Independent one-CPU-second audit of 24 integer column-span certificates.

Only standard-library arithmetic is used. The producer is never imported.
Signed integer combinations are checked against the original archived columns;
Fraction RREF independently verifies rank and affine solution dimension.
"""

import time

STARTED_CPU = time.process_time()

import signal


def expire(signum, frame):
    raise TimeoutError("independent audit exhausted its one-CPU-second limit")


signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(0.000001, 1 - (time.process_time() - STARTED_CPU)))

from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path


UPSTREAM = {
    "spectral_resultant_squareclass_screen.json": "f4038c6669839be0f928b5cf509ec0cb2cd5eec6ff595d1ffa0f6825488f1219",
    "spectral_resultant_squareclass_screen_audit.json": "6ad0ee29fe8053ea5b9c2065ed186eb18dd3262bd306115944217889cde820be",
    "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
}
PROFILE = {
    "spectral_resultant_integer_lattice_profile.py": "2163cf6870aa8ff422eec725d547107c069aa62339e190515337388db977f8e7",
    "spectral_resultant_integer_lattice_profile.json": "d9a31011f062a06b702ba10d536e52dceb0cfdbcd079614c371a2e6ac68b34ad",
}
SELECTED = [41, 60, 69, 82, 94, 103, 111, 126, 168, 174, 181,
            230, 237, 256, 258, 266, 324, 447, 510, 660, 1191, 1519]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fraction_rref_rank(columns):
    """Gauss-Jordan reduction of the coefficient-by-unknown matrix over Q."""
    matrix = [[Q(value) for value in coordinate] for coordinate in zip(*columns)]
    pivot_columns = []
    height, width = len(matrix), len(columns)
    for column in range(width):
        row = len(pivot_columns)
        pivot = next((i for i in range(row, height) if matrix[i][column]), None)
        if pivot is None:
            continue
        matrix[row], matrix[pivot] = matrix[pivot], matrix[row]
        scale = matrix[row][column]
        matrix[row] = [value / scale for value in matrix[row]]
        for i in range(height):
            if i != row and matrix[i][column]:
                scale = matrix[i][column]
                matrix[i] = [x - scale * y for x, y in zip(matrix[i], matrix[row])]
        pivot_columns.append(column)
        if len(pivot_columns) == height:
            break
    require(all(not any(row) for row in matrix[len(pivot_columns):]), "RREF zero tail")
    return len(pivot_columns), pivot_columns


def check_branch(saved, group, ordinary, source_id, branch_index):
    label = f"source {source_id}, branch {branch_index}"
    allowed = group["allowed_deletion_index"]
    require(allowed and all(type(i) is int and 0 <= i < len(ordinary["deck"]) for i in allowed)
            and len(set(allowed)) == len(allowed), label + ": distinct original column indices")
    require(saved["allowed_deletion_index"] == allowed
            and saved["compatible_class_index_by_factor"] == group["compatible_class_index_by_factor"],
            label + ": exact archived allowed branch")
    columns = [ordinary["deck"][i] for i in allowed]
    target = [Q(value) for value in ordinary["target"]]
    require(target[0] == 59 and all(value.denominator == 1 for value in target),
            label + ": integral 59-vertex target")
    require(all(len(column) == len(target) and column[0] == 1
                and all(type(value) is int for value in column) for column in columns),
            label + ": original integral columns and dimensions")
    require(saved["allowed_column_count"] == len(columns)
            and saved["coefficient_count"] == len(target)
            and [Q(value) for value in saved["target"]] == target,
            label + ": saved dimensions and target")
    archived = group["configuration"]["witness"]
    require(len({pair[0] for pair in archived}) == len(archived), label + ": distinct witness indices")
    require(all(type(index) is int and index in allowed and Q(value) > 0
                for index, value in archived), label + ": positive archived witness on allowed columns")
    weights = dict((index, Q(value)) for index, value in archived)
    witness = [weights.get(index, Q(0)) for index in allowed]
    require(sum(witness) == 59
            and [Q(value) for value in saved["archived_witness_coefficient"]] == witness,
            label + ": archived rational witness binding")
    for coordinate, wanted in enumerate(target):
        require(sum(weight * column[coordinate] for weight, column in zip(witness, columns)) == wanted,
                label + ": archived rational coefficient equality")
    fractional = any(value.denominator != 1 for value in witness)
    require(saved["archived_rational_witness_fractional"] == fractional,
            label + ": fractional-witness classification")
    certificate = saved["certificate"]
    coefficient = certificate["coefficient"]
    require(certificate["kind"] == "integer combination of original columns"
            and len(coefficient) == len(columns)
            and all(type(value) is int for value in coefficient), label + ": integer certificate format")
    for coordinate, wanted in enumerate(target):
        require(sum(value * column[coordinate] for value, column in zip(coefficient, columns)) == wanted,
                label + ": direct integer combination coefficient equality")
    rank, pivots = fraction_rref_rank(columns)
    dimension = len(columns) - rank
    require(saved["rational_rank"] == rank and saved["rational_solution_dimension"] == dimension
            and saved["unique_rational_solution"] == (dimension == 0), label + ": independent rank and dimension")
    require(saved["complete"] is True and saved["integer_lattice_member"] is True
            and saved["status"] == "integer lattice member", label + ": verified membership conclusion")
    return {
        "source_id": source_id, "joint_class_index": branch_index, "complete": True,
        "allowed_column_count": len(columns), "verified_coefficient_count": len(target),
        "archived_rational_witness_verified": True, "archived_witness_fractional": fractional,
        "integer_combination_verified": True, "integer_lattice_member": True,
        "rational_rank": rank, "rational_solution_dimension": dimension,
        "unique_rational_solution": dimension == 0, "rref_pivot_unknown_index": pivots,
        "integer_certificate_has_negative_coefficient": any(value < 0 for value in coefficient),
    }


def main():
    work = Path(__file__).resolve().parent
    checked_hash = {}

    def read_bound(name, expected):
        content = (work / name).read_bytes()
        fingerprint = sha256(content).hexdigest()
        require(fingerprint == expected, name + ": frozen SHA-256")
        checked_hash[name] = fingerprint
        return json.loads(content) if name.endswith(".json") else content

    source = read_bound("spectral_general_enum.json", UPSTREAM["spectral_general_enum.json"])
    screen = read_bound("spectral_resultant_squareclass_screen.json", UPSTREAM["spectral_resultant_squareclass_screen.json"])
    upstream = read_bound("spectral_resultant_squareclass_screen_audit.json", UPSTREAM["spectral_resultant_squareclass_screen_audit.json"])
    read_bound("spectral_resultant_integer_lattice_profile.py", PROFILE["spectral_resultant_integer_lattice_profile.py"])
    profile = read_bound("spectral_resultant_integer_lattice_profile.json", PROFILE["spectral_resultant_integer_lattice_profile.json"])
    require(profile["input_sha256"] == UPSTREAM, "exact three frozen upstream inputs")
    require(source["complete"] and source["polynomial_count"] == len(source["polynomial"]) == 1718,
            "complete original 1718-spectrum input")
    require(screen["assessment_complete"] and screen["selected_count"] == screen["completed_count"] == 258
            and upstream["audit_complete"] and upstream["audited_assessment_complete"],
            "complete frozen upstream screening and independent audit")
    require(upstream["artifact_sha256"]["spectral_resultant_squareclass_screen.json"]
            == UPSTREAM["spectral_resultant_squareclass_screen.json"]
            and screen["input_sha256"]["spectral_general_enum.json"] == UPSTREAM["spectral_general_enum.json"],
            "upstream screen, audit, and original source linkage")
    require(screen["retained_source_id"] == upstream["retained_source_id"]
            == profile["selected_source_id"] == SELECTED, "exact 22 retained-parent coverage")
    meta = {row["source_id"]: row for row in screen["candidate"]}
    prior_audit = {row["source_id"]: row for row in upstream["candidate"]}
    require(len(meta) == len(screen["candidate"]) == 258
            and len(prior_audit) == len(upstream["candidate"]) == 258, "unique upstream parent records")
    saved_branch = {(row["source_id"], row["joint_class_index"]): row for row in profile["branch"]}
    saved_parent = {row["source_id"]: row for row in profile["parent"]}
    require(len(saved_branch) == len(profile["branch"]) == 24
            and len(saved_parent) == len(profile["parent"]) == 22
            and list(saved_parent) == SELECTED, "distinct complete saved parent and branch records")
    expected_keys, parent_hashes, ordinary_hashes = [], {}, {}
    verified, parent_result = [], []
    column_union_count = 0
    for source_id in SELECTED:
        metadata, audited = meta[source_id], prior_audit[source_id]
        require(metadata["complete"] and audited["complete"] and not metadata["excluded"]
                and not audited["excluded"] and audited["factor_certificate_coverage_complete"]
                and audited["joint_certificate_coverage_complete"], "inherited complete parent coverage")
        name = metadata["record_file"]
        fingerprint = metadata["record_sha256"]
        require(audited["record_file"] == name
                and fingerprint == audited["record_sha256"] == upstream["checkpoint_sha256"][name]
                == profile["input_parent_sha256"][name], "parent file linkage")
        parent = read_bound(name, fingerprint)
        parent_hashes[name] = fingerprint
        require(parent["complete"] and parent["source_id"] == source_id
                and parent["input_sha256"] == screen["input_sha256"], "parent scope and frozen inputs")
        candidate = parent["candidate"]
        require(candidate["complete"] and candidate["source_id"] == source_id and not candidate["excluded"],
                "complete retained archived candidate")
        ordinary_name = candidate["ordinary_record_file"]
        fingerprint = candidate["ordinary_record_sha256"]
        require(ordinary_name == audited["ordinary_record_file"]
                and fingerprint == metadata["ordinary_record_sha256"] == audited["ordinary_record_sha256"]
                == upstream["ordinary_record_sha256"][ordinary_name]
                == profile["input_ordinary_sha256"][ordinary_name], "ordinary file linkage")
        ordinary = read_bound(ordinary_name, fingerprint)
        ordinary_hashes[ordinary_name] = fingerprint
        require(ordinary["complete"] and ordinary["configuration"]["status"] == "rationally feasible"
                and ordinary["F_coefficient"] == source["polynomial"][source_id - 1]["coefficient"]
                and ordinary["spectrum_key"] == sha256(json.dumps(ordinary["F_coefficient"], separators=(",", ":")).encode()).hexdigest()
                and len(ordinary["deck"]) == ordinary["deck_size"], "original spectrum and complete ordinary deck binding")
        groups = candidate["joint_class"]
        verified_groups = audited["verified_joint_class"]
        require(len(groups) == audited["joint_class_count"] == len(verified_groups)
                and [row["joint_class_index"] for row in verified_groups] == list(range(len(groups)))
                and all(group["configuration"]["status"] == row["status"]
                        for group, row in zip(groups, verified_groups)), "complete inherited joint-branch disposition")
        feasible = [i for i, group in enumerate(groups) if group["configuration"]["status"] == "rationally feasible"]
        require(feasible and feasible == candidate["rationally_feasible_joint_class_index"],
                "all archived rational branches selected")
        union = set()
        for index in feasible:
            key = (source_id, index)
            expected_keys.append(key)
            require(key in saved_branch, "no omitted rational branch")
            verified.append(check_branch(saved_branch[key], groups[index], ordinary, source_id, index))
            union.update(groups[index]["allowed_deletion_index"])
        column_union_count += len(union)
        expected_parent = {
            "source_id": source_id, "upstream_all_branch_coverage_audited": True,
            "upstream_joint_class_count": len(groups), "selected_rational_branch_index": feasible,
            "integer_lattice_profile_complete": True, "integer_lattice_member_branch_index": feasible,
            "potential_parent_exclusion": False,
        }
        require(saved_parent[source_id] == expected_parent, "exact parent membership and exclusion summary")
        parent_result.append({**expected_parent, "complete": True})
    require(list(saved_branch) == expected_keys and len(expected_keys) == 24, "exact ordered 24-branch coverage")
    require(profile["input_parent_sha256"] == parent_hashes and len(parent_hashes) == 22
            and profile["input_ordinary_sha256"] == ordinary_hashes and len(ordinary_hashes) == 22,
            "exact 22 parent and ordinary input hash dictionaries")
    occurrence_count = sum(row["allowed_column_count"] for row in verified)
    fractional_count = sum(row["archived_witness_fractional"] for row in verified)
    require(profile["selected_parent_count"] == 22
            and profile["selected_branch_count"] == profile["completed_branch_count"]
            == profile["integer_lattice_member_branch_count"] == screen["rationally_feasible_joint_class_count"] == 24
            and profile["selected_allowed_column_union_count"] == column_union_count == 329
            and profile["selected_allowed_column_occurrence_count"] == occurrence_count == 329,
            "aggregate parent, branch, and original-column counts")
    require(profile["profile_complete"] and profile["profile_only"] and profile["upstream_independent_audit_passed"]
            and profile["interrupted_branch"] is None and profile["outside_integer_lattice_branch_count"] == 0
            and profile["unique_rational_solution_branch_count"] == 0
            and all(not row["unique_rational_solution"] for row in verified)
            and profile["archived_fractional_witness_branch_count"] == fractional_count == 15
            and profile["potential_parent_exclusion_source_id"] == []
            and profile["remaining_parent_source_id"] == SELECTED, "complete membership profile with zero new exclusions")
    require(profile["linear_programs_run"] is False and profile["integer_linear_programs_run"] is False
            and profile["count_configurations_enumerated"] is False, "profile scope flags")
    require(profile["failed_first_invocation_cpu_exact"] is None
            and profile["failed_first_invocation_cpu_upper_bound"] is None
            and profile["failed_second_invocation_cpu_exact"] is None
            and profile["failed_invocation_cumulative_cpu_upper_bound"] is None,
            "failed historical invocation CPU remains unknown")
    for name, fingerprint in checked_hash.items():
        require(sha256((work / name).read_bytes()).hexdigest() == fingerprint, "inputs unchanged during independent audit")
    elapsed = time.process_time() - STARTED_CPU
    require(elapsed < 1, "one-CPU-second audit budget")
    result = {
        "audit_complete": True, "audited_profile_complete": True,
        "independent_standard_library_verifier": True, "producer_imported": False,
        "sage_or_lp_or_ilp_used": False, "input_sha256": UPSTREAM,
        "artifact_sha256": {**PROFILE, Path(__file__).name: sha256(Path(__file__).read_bytes()).hexdigest()},
        "input_parent_sha256": parent_hashes, "input_ordinary_sha256": ordinary_hashes,
        "selected_source_id": SELECTED, "verified_parent_count": 22, "verified_branch_count": 24,
        "verified_allowed_column_union_count": column_union_count,
        "verified_allowed_column_occurrence_count": occurrence_count,
        "verified_integer_combination_count": 24, "verified_archived_rational_witness_count": 24,
        "verified_integer_combination_coefficient_equality_count": sum(row["verified_coefficient_count"] for row in verified),
        "verified_fraction_rref_count": 24, "archived_fractional_witness_branch_count": fractional_count,
        "integer_lattice_member_branch_count": 24, "outside_integer_lattice_branch_count": 0,
        "unique_rational_solution_branch_count": 0, "new_parent_exclusion_source_id": [],
        "remaining_parent_source_id": SELECTED, "parent": parent_result, "branch": verified,
        "elapsed_audit_cpu_seconds_through_verification_including_stdlib_import": elapsed,
        "audit_cpu_limit_seconds": 1, "successful_profile_cpu_seconds_reported": profile["elapsed_cpu_seconds_including_stdlib_import"],
        "historical_failed_invocation_cpu_unknown": True,
        "historical_failed_invocation_cpu_included_in_this_audit": False,
        "historical_failed_invocation_cumulative_cpu_upper_bound": None,
        "limitation": "Upstream norm-class screening and deletion-deck completeness are inherited from the frozen independent audit. This audit checks signed integer span membership and rational solution dimensions only; no nonnegative integer count or Seidel matrix realization follows. Historical failed invocation CPU is unknown and is not part of this successful audit timing.",
    }
    output = work / "spectral_resultant_integer_lattice_audit.json"
    with output.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    measured = time.process_time() - STARTED_CPU
    require(measured < 1, "audit completion within one CPU second")
    print(json.dumps({"audit_complete": True, "verified_parent_count": 22, "verified_branch_count": 24,
                      "new_parent_exclusion_source_id": [], "measured_audit_cpu_seconds_through_output": measured}, indent=2))


if __name__ == "__main__":
    try:
        main()
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
