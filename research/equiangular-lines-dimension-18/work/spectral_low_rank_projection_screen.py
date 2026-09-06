"""One bounded joint rank-two area-class screen on 95 profiled spectra.

The source-nine independent audit is a required input. Each complete parent
gets its own evidence record; the current unfinished parent is discarded.
"""

import time

STARTED_CPU = time.process_time()

import argparse
from fractions import Fraction
import hashlib
import json
from math import isqrt
import os
from pathlib import Path
import signal

from sage.all import QQ, PolynomialRing, factor

from upper_spectrum import phase_one


class BudgetExpired(BaseException):
    pass


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def atomic_json(path, value):
    raw = (json.dumps(value, indent=2) + "\n").encode()
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    return digest(raw)


def projection_data(minimal, projection, deck, variable):
    quadratic = minimal.parent()(list(reversed(projection["quadratic_descending"])))
    n = projection["denominator_N"]
    degree = int(minimal.degree()) - 1
    s, p = -int(quadratic[1]), int(quadratic[0])
    inverse_derivative = minimal.derivative().inverse_mod(quadratic)

    def trace(poly):
        remainder = poly % quadratic
        return 2 * remainder[0] + s * remainder[1]

    weights_a, weights_b = [], []
    for power in range(degree, -1, -1):
        basis = 2 ** degree * ((variable - 11) / 2) ** power * inverse_derivative
        a = n * trace(basis)
        b = n * trace(variable * basis)
        assert a.denominator() == b.denominator() == 1
        weights_a.append(int(a))
        weights_b.append(int(b))
    n_factor = [[int(prime), int(exponent)] for prime, exponent in factor(n)]
    diagonals = []
    for index, poly in enumerate(deck):
        assert all(type(value) is int for value in poly)
        a = sum(value * weight for value, weight in zip(poly, weights_a))
        b = sum(value * weight for value, weight in zip(poly, weights_b))
        c = s * a * b - b * b - p * a * a
        assert 0 <= a <= n and c >= 0 and (a == 0) == (c == 0)
        if not a:
            assert b == 0
            square_class, cofactor, compatible = 0, 0, True
        else:
            square_class, cofactor = 1, c
            for prime, _ in n_factor:
                exponent = 0
                while cofactor % prime == 0:
                    cofactor //= prime
                    exponent += 1
                if exponent % 2:
                    square_class *= prime
            compatible = isqrt(cofactor) ** 2 == cofactor
            if not compatible:
                square_class = None
            else:
                assert n % square_class == 0
        diagonals.append({"deletion_index": index, "A": a, "B": b, "C": c,
                          "cofactor_after_removing_N_primes": cofactor,
                          "squarefree_class_if_dividing_N": square_class,
                          "compatible_with_trace_divisibility": compatible})
    return {**projection, "N_prime_factorization": n_factor,
            "A_coefficient_functional_descending": weights_a,
            "B_coefficient_functional_descending": weights_b,
            "diagonal": diagonals,
            "possible_positive_squarefree_class": sorted({row["squarefree_class_if_dividing_N"]
                for row in diagonals if row["compatible_with_trace_divisibility"] and row["A"] > 0})}


def assess_parent(profile, ordinary, variable):
    minimal = variable.parent()(list(reversed(profile["minimal_polynomial_descending"])))
    deck = ordinary["deck"]
    target = [Fraction(value) for value in ordinary["target"]]
    projections = [projection_data(minimal, item, deck, variable)
                   for item in profile["quadratic_projection"] if item["projection_rank"] == 2]
    assert projections
    groups = [(tuple(range(len(deck))), [])]
    for projection in projections:
        classes = [row["squarefree_class_if_dividing_N"] for row in projection["diagonal"]]
        following = []
        for indices, signature in groups:
            for square_class in sorted({classes[index] for index in indices} - {None, 0}):
                allowed = tuple(index for index in indices if classes[index] in (0, square_class))
                following.append((allowed, signature + [square_class]))
        groups = following
    joint = []
    feasible = []
    for indices, signature in groups:
        configuration = phase_one([deck[index] for index in indices], target)
        if configuration["status"] == "rationally feasible":
            configuration["witness"] = [[indices[index], value] for index, value in configuration["witness"]]
            feasible.append(len(joint))
        joint.append({"squarefree_class_by_quadratic_factor": signature,
                      "allowed_deletion_index": list(indices), "configuration": configuration})
    local_allowed = [index for index in range(len(deck))
                     if all(projection["diagonal"][index]["compatible_with_trace_divisibility"]
                            for projection in projections)]
    final_allowed = sorted({index for group in feasible for index in joint[group]["allowed_deletion_index"]})
    return {
        "source_id": profile["source_id"],
        "complete": True,
        "distinct_eigenvalue_count": profile["distinct_eigenvalue_count"],
        "minimal_polynomial_descending": profile["minimal_polynomial_descending"],
        "deletion_deck_size": len(deck),
        "rank_two_projection": projections,
        "joint_class": joint,
        "rationally_feasible_joint_class_index": feasible,
        "excluded": not feasible,
        "deletion_index_after_local_divisibility": local_allowed,
        "deletion_index_after_feasible_joint_class_union": final_allowed,
        "uses_signed_partition_condition": False,
    }


def main():
    work = Path(__file__).parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=28)
    args = parser.parse_args()
    assert 0 < args.seconds <= 28
    profile_name = "spectral_low_rank_projection_profile.json"
    audit_name = "spectral_low_rank_projection_example_audit.json"
    names = [profile_name, audit_name, "spectral_low_rank_projection_example.json",
             "spectral_low_rank_projection_example.py", "spectral_low_rank_projection_profile.py",
             "spectral_deletion_resume.json", "spectral_deletion_resume_audit.json",
             "spectral_general_enum.json", "upper_spectrum.py",
             "spectral_low_rank_projection_screen.py"]
    raw = {name: (work / name).read_bytes() for name in names}
    input_hash = {name: digest(value) for name, value in raw.items()}
    profile = json.loads(raw[profile_name])
    example_audit = json.loads(raw[audit_name])
    assert example_audit["audit_complete"] and example_audit["audited_assessment_complete"]
    assert example_audit["source_id"] == 9 and not example_audit["excluded"]
    assert example_audit["independent_standard_library_verifier"] and not example_audit["configuration_screens_run"]
    assert example_audit["artifact_sha256"]["spectral_low_rank_projection_example.json"] == input_hash["spectral_low_rank_projection_example.json"]
    assert example_audit["artifact_sha256"][profile_name] == input_hash[profile_name]
    assert all(input_hash[name] == value for name, value in profile["input_sha256"].items())
    assert profile["classification_complete"] and profile["quadratic_projector_profile_complete"]
    selected = sorted([row for row in profile["candidate"] if row["source_id"] in profile["rank_two_applicable_source_id"]],
                      key=lambda row: (row["deletion_deck_size"], row["source_id"]))
    assert len(selected) == 95 and sum(sum(p["projection_rank"] == 2 for p in row["quadratic_projection"]) for row in selected) == 99
    checkpoint = work / "spectral_low_rank_projection_screen_record"
    checkpoint.mkdir(exist_ok=True)
    output_path = work / "spectral_low_rank_projection_screen.json"
    assert not output_path.exists(), "This script performs one new fragment; do not overwrite frozen output"
    assert not list(checkpoint.glob("*.json"))
    completed = []
    active_id = None
    active_started = None
    interrupted_id = None
    interrupted_cpu = None
    committing = False
    deferred_expiry = False

    def expire(signum, frame):
        nonlocal deferred_expiry
        if committing:
            deferred_expiry = True
        else:
            raise BudgetExpired

    def save(final=False):
        done = [row["source_id"] for row in completed]
        pending = [row["source_id"] for row in selected[len(completed):]]
        result = {
            "scope": "One bounded joint area-square-class screen of the 95 no-simple-integer-root spectra with 99 simple quadratic factors; all source inputs are frozen and source nine is independently audited before entry",
            "input_sha256": input_hash,
            "selected_source_id": [row["source_id"] for row in selected],
            "selected_count": 95,
            "selected_rank_two_projection_count": 99,
            "completed_source_id": done,
            "completed_count": len(done),
            "assessment_complete": not pending,
            "fragment_complete": final,
            "pending_source_id": pending,
            "interrupted_source_id": interrupted_id,
            "interrupted_candidate_cpu_seconds": interrupted_cpu,
            "excluded_source_id": sorted(row["source_id"] for row in completed if row["excluded"]),
            "retained_source_id": sorted(row["source_id"] for row in completed if not row["excluded"]),
            "completed_rank_two_projection_count": sum(row["rank_two_projection_count"] for row in completed),
            "completed_deletion_deck_total_size": sum(row["deletion_deck_size"] for row in completed),
            "deletion_type_count_after_local_divisibility": sum(row["deletion_type_count_after_local_divisibility"] for row in completed),
            "deletion_type_count_after_feasible_joint_class_union": sum(row["deletion_type_count_after_feasible_joint_class_union"] for row in completed),
            "joint_class_count": sum(row["joint_class_count"] for row in completed),
            "rationally_feasible_joint_class_count": sum(row["rationally_feasible_joint_class_count"] for row in completed),
            "candidate": completed,
            "budget_cpu_seconds": args.seconds,
            "elapsed_cpu_seconds_including_import": time.process_time() - STARTED_CPU,
            "complete_candidate_cpu_seconds": sum(row["elapsed_cpu_seconds"] for row in completed),
            "uses_signed_partition_condition": False,
            "limitation": "Only complete parent records establish conclusions; unprocessed parents are pending. A surviving union of allowed deletion types is a necessary relaxation, not a compatible matrix realization.",
        }
        atomic_json(output_path, result)
        return result

    ring = PolynomialRing(QQ, "x")
    x = ring.gen()
    save()
    old_handler = signal.signal(signal.SIGPROF, expire)
    try:
        signal.setitimer(signal.ITIMER_PROF, max(args.seconds - (time.process_time() - STARTED_CPU), 0.001))
        for row in selected:
            active_id = row["source_id"]
            active_started = time.process_time()
            ordinary_raw = (work / row["ordinary_record_file"]).read_bytes()
            assert digest(ordinary_raw) == row["ordinary_record_sha256"]
            ordinary = json.loads(ordinary_raw)
            assert ordinary["complete"] and ordinary["configuration"]["status"] == "rationally feasible"
            assert len(ordinary["deck"]) == row["deletion_deck_size"]
            candidate = assess_parent(row, ordinary, x)
            candidate["ordinary_record_file"] = row["ordinary_record_file"]
            candidate["ordinary_record_sha256"] = row["ordinary_record_sha256"]
            candidate["elapsed_cpu_seconds"] = time.process_time() - active_started
            record = {"format": 1, "complete": True, "source_id": active_id,
                      "input_sha256": input_hash, "candidate": candidate}
            filename = f"spectral_low_rank_projection_screen_record/source-{active_id}.json"
            committing = True
            try:
                record_hash = atomic_json(work / filename, record)
                completed.append({
                    "source_id": active_id, "complete": True,
                    "record_file": filename, "record_sha256": record_hash,
                    "ordinary_record_file": row["ordinary_record_file"],
                    "ordinary_record_sha256": row["ordinary_record_sha256"],
                    "rank_two_projection_count": len(candidate["rank_two_projection"]),
                    "deletion_deck_size": candidate["deletion_deck_size"],
                    "deletion_type_count_after_local_divisibility": len(candidate["deletion_index_after_local_divisibility"]),
                    "deletion_type_count_after_feasible_joint_class_union": len(candidate["deletion_index_after_feasible_joint_class_union"]),
                    "joint_class_count": len(candidate["joint_class"]),
                    "rationally_feasible_joint_class_count": len(candidate["rationally_feasible_joint_class_index"]),
                    "excluded": candidate["excluded"],
                    "elapsed_cpu_seconds": candidate["elapsed_cpu_seconds"],
                })
                active_id = None
                active_started = None
                save()
            finally:
                committing = False
            if deferred_expiry:
                raise BudgetExpired
            print("complete", len(completed), "/95 source", row["source_id"],
                  "projector", len(candidate["rank_two_projection"]),
                  "types", len(candidate["deletion_index_after_local_divisibility"]), "/", len(ordinary["deck"]),
                  "branches", len(candidate["joint_class"]),
                  "feasible", len(candidate["rationally_feasible_joint_class_index"]),
                  "CPU", round(candidate["elapsed_cpu_seconds"], 4), flush=True)
    except BudgetExpired:
        interrupted_id = active_id
        interrupted_cpu = time.process_time() - active_started if active_started is not None else None
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_handler)
    result = save(final=True)
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("candidate", "input_sha256", "selected_source_id", "completed_source_id", "retained_source_id")}, indent=2))


if __name__ == "__main__":
    main()
