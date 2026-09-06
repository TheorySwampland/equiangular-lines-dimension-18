"""One bounded exact joint norm-square-class screen on 258 high-degree-only spectra.

Only complete parent records are evidence. Original integer characteristic
polynomials determine every resultant; no prime factorization is required.
"""

import time

STARTED_CPU = time.process_time()

import argparse
from fractions import Fraction
import hashlib
import json
from math import gcd, isqrt
import os
from pathlib import Path
import signal

from sage.all import QQ, PolynomialRing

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


def same_square_class(a, b):
    assert a > 0 and b > 0
    common = gcd(a, b)
    a, b = a // common, b // common
    return isqrt(a) ** 2 == a and isqrt(b) ** 2 == b


def compatible_square_class(a, norm):
    assert a > 0 and norm > 0
    residual, steps = a, 0
    while True:
        common = gcd(residual, norm)
        if common == 1:
            break
        residual //= common
        steps += 1
    return isqrt(residual) ** 2 == residual, residual, steps


def factor_data(factor, original_deck, ring):
    q = ring(list(reversed(factor["polynomial_descending"])))
    norm = factor["derivative_resultant"]
    diagonal, groups = [], []
    for index, h in enumerate(original_deck):
        resultant = q.resultant(h)
        assert resultant.denominator() == 1
        resultant = int(resultant)
        if not resultant:
            sign_ok, compatible, residual, steps, group = True, True, 0, 0, None
        else:
            sign_ok = resultant * norm > 0
            compatible, residual, steps = compatible_square_class(abs(resultant), abs(norm))
            group = None
            if sign_ok and compatible:
                group = next((j for j, entry in enumerate(groups)
                              if same_square_class(abs(resultant), entry["representative_absolute_resultant"])), None)
                if group is None:
                    group = len(groups)
                    groups.append({"representative_absolute_resultant": abs(resultant),
                                   "positive_deletion_index": []})
                groups[group]["positive_deletion_index"].append(index)
        diagonal.append({"deletion_index": index, "resultant": resultant,
                         "sign_matches_derivative_resultant": sign_ok,
                         "square_class_divides_derivative_norm": compatible,
                         "coprime_residual": residual, "gcd_removal_step_count": steps,
                         "compatible_group_index": group})
    zero = [item["deletion_index"] for item in diagonal if item["resultant"] == 0]
    for group in groups:
        group["allowed_deletion_index_with_zero"] = sorted(group["positive_deletion_index"] + zero)
    return {"factor": factor, "diagonal": diagonal, "compatible_class": groups,
            "zero_deletion_index": zero,
            "locally_compatible_deletion_count": sum(item["sign_matches_derivative_resultant"]
                and item["square_class_divides_derivative_norm"] for item in diagonal)}


def assess_parent(profile, ordinary, variable):
    ring = variable.parent()
    deck = ordinary["deck"]
    degree = profile["distinct_eigenvalue_count"] - 1
    original_deck = [2 ** degree * ring(list(reversed(poly)))((variable - 11) / 2)
                     for poly in deck]
    assert all(h.is_monic() and all(value.denominator() == 1 for value in h) for h in original_deck)
    factors = [factor_data(factor, original_deck, ring) for factor in profile["factor"] if factor["simple"]]
    assert factors and all(factor["factor"]["degree"] >= 3 for factor in factors)
    groups = [(tuple(range(len(deck))), [])]
    omitted = []
    for position, factor in enumerate(factors):
        following = []
        for indices, signature in groups:
            represented = sorted({factor["diagonal"][index]["compatible_group_index"]
                                  for index in indices} - {None})
            if not represented:
                omitted.append({"factor_index": position, "prefix_class_index": signature,
                                "reason": "No locally admissible nonzero class remains; zero types alone cannot attain the simple-factor target"})
            for group_index in represented:
                allowed = tuple(index for index in indices
                                if factor["diagonal"][index]["resultant"] == 0
                                or factor["diagonal"][index]["compatible_group_index"] == group_index)
                following.append((allowed, signature + [group_index]))
        groups = following
    joint, feasible = [], []
    target = [Fraction(value) for value in ordinary["target"]]
    for indices, signature in groups:
        configuration = phase_one([deck[index] for index in indices], target)
        if configuration["status"] == "rationally feasible":
            configuration["witness"] = [[indices[index], value] for index, value in configuration["witness"]]
            feasible.append(len(joint))
        joint.append({"compatible_class_index_by_factor": signature,
                      "allowed_deletion_index": list(indices), "configuration": configuration})
    local = [index for index in range(len(deck))
             if all(factor["diagonal"][index]["sign_matches_derivative_resultant"]
                    and factor["diagonal"][index]["square_class_divides_derivative_norm"] for factor in factors)]
    final = sorted({index for group in feasible for index in joint[group]["allowed_deletion_index"]})
    return {"source_id": profile["source_id"], "complete": True,
            "distinct_eigenvalue_count": profile["distinct_eigenvalue_count"],
            "minimal_polynomial_descending": profile["minimal_polynomial_descending"],
            "deletion_deck_size": len(deck), "factor_profile": factors,
            "joint_class": joint, "omitted_zero_target_prefix": omitted,
            "rationally_feasible_joint_class_index": feasible, "excluded": not feasible,
            "deletion_index_after_local_divisibility": local,
            "deletion_index_after_feasible_joint_class_union": final,
            "original_integer_normalization_used": True,
            "uses_prime_factorization": False}


def main():
    work = Path(__file__).parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=58)
    args = parser.parse_args()
    assert 0 < args.seconds <= 58
    profile_name = "spectral_resultant_squareclass_profile.json"
    audit_name = "spectral_resultant_squareclass_profile_audit.json"
    names = [profile_name, audit_name, "spectral_resultant_squareclass_profile.py",
             "spectral_resultant_squareclass_profile_audit.py", "spectral_resultant_squareclass.md",
             "spectral_deletion_resume.json", "spectral_deletion_resume_audit.json",
             "spectral_general_enum.json", "upper_spectrum.py",
             "spectral_resultant_squareclass_screen.py"]
    raw = {name: (work / name).read_bytes() for name in names}
    input_hash = {name: digest(value) for name, value in raw.items()}
    expected = {
        profile_name: "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
        audit_name: "6849ac7fd8edaa4ef09ebc785a50592ce1e0fbf09714ca74f8cd53961c8711d9",
        "spectral_resultant_squareclass_profile.py": "71cba36b28709ecf1a891c3e07ba2ae45faea346c62fb99cd8f25dcc64372703",
        "spectral_resultant_squareclass_profile_audit.py": "fbb95b370340380479148ae62b27b65762adf4e787edb9da943d3a16e97976c4",
        "spectral_resultant_squareclass.md": "e5816caeebf6072fd0507c6f42edab1330ff4a1b20a25d840b0cd7802109b21a",
        "spectral_deletion_resume.json": "77ad87bd6809693f91f754a3a455770f83249b7af32d629fcb116ba0edb26c08",
        "spectral_deletion_resume_audit.json": "19ca5c36ca395a6cbac05497c84d02b6ddd23a6cc5c32917d831bf60ef654797",
        "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    }
    assert all(input_hash[name] == value for name, value in expected.items())
    profile = json.loads(raw[profile_name])
    audit = json.loads(raw[audit_name])
    assert profile["factor_profile_complete"] and profile["completed_factor_profile_count"] == 577
    assert audit["audit_complete"] and audit["artifact_sha256"][profile_name] == input_hash[profile_name]
    selected = sorted((row for row in profile["candidate"] if row["high_degree_only"]),
                      key=lambda row: (row["deletion_deck_size"], row["source_id"]))
    assert len(selected) == 258 and sum(row["simple_factor_count"] for row in selected) == 271
    checkpoint = work / "spectral_resultant_squareclass_screen_record"
    output_path = work / "spectral_resultant_squareclass_screen.json"
    assert not output_path.exists(), "One new fragment only; never overwrite frozen output"
    checkpoint.mkdir(exist_ok=True)
    assert not list(checkpoint.glob("*.json"))
    completed = []
    active_id = active_started = interrupted_id = interrupted_cpu = None
    committing = deferred_expiry = False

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
            "scope": "One bounded joint norm-square-class screen of only the 258 profiled spectra whose simple factors all have degree at least three",
            "input_sha256": input_hash,
            "selected_source_id": [row["source_id"] for row in selected],
            "selected_count": 258, "selected_simple_factor_count": 271,
            "completed_source_id": done, "completed_count": len(done),
            "assessment_complete": not pending, "fragment_complete": final,
            "pending_source_id": pending, "interrupted_source_id": interrupted_id,
            "interrupted_candidate_cpu_seconds": interrupted_cpu,
            "excluded_source_id": sorted(row["source_id"] for row in completed if row["excluded"]),
            "retained_source_id": sorted(row["source_id"] for row in completed if not row["excluded"]),
            "completed_simple_factor_count": sum(row["simple_factor_count"] for row in completed),
            "completed_deletion_deck_total_size": sum(row["deletion_deck_size"] for row in completed),
            "completed_diagonal_resultant_count": sum(row["deletion_deck_size"] * row["simple_factor_count"] for row in completed),
            "deletion_type_count_after_local_divisibility": sum(row["deletion_type_count_after_local_divisibility"] for row in completed),
            "deletion_type_count_after_feasible_joint_class_union": sum(row["deletion_type_count_after_feasible_joint_class_union"] for row in completed),
            "joint_class_count": sum(row["joint_class_count"] for row in completed),
            "rationally_feasible_joint_class_count": sum(row["rationally_feasible_joint_class_count"] for row in completed),
            "omitted_zero_target_prefix_count": sum(row["omitted_zero_target_prefix_count"] for row in completed),
            "candidate": completed, "budget_cpu_seconds": args.seconds,
            "elapsed_cpu_seconds_including_import": time.process_time() - STARTED_CPU,
            "complete_candidate_cpu_seconds": sum(row["elapsed_cpu_seconds"] for row in completed),
            "uses_prime_factorization": False,
            "limitation": "Only complete parent records establish conclusions; pending parents are unassessed. Feasible counts are a necessary relaxation and do not construct a Seidel matrix.",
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
            filename = f"spectral_resultant_squareclass_screen_record/source-{active_id}.json"
            committing = True
            try:
                record_hash = atomic_json(work / filename, record)
                completed.append({
                    "source_id": active_id, "complete": True,
                    "record_file": filename, "record_sha256": record_hash,
                    "ordinary_record_file": row["ordinary_record_file"],
                    "ordinary_record_sha256": row["ordinary_record_sha256"],
                    "simple_factor_count": len(candidate["factor_profile"]),
                    "deletion_deck_size": candidate["deletion_deck_size"],
                    "deletion_type_count_after_local_divisibility": len(candidate["deletion_index_after_local_divisibility"]),
                    "deletion_type_count_after_feasible_joint_class_union": len(candidate["deletion_index_after_feasible_joint_class_union"]),
                    "joint_class_count": len(candidate["joint_class"]),
                    "rationally_feasible_joint_class_count": len(candidate["rationally_feasible_joint_class_index"]),
                    "omitted_zero_target_prefix_count": len(candidate["omitted_zero_target_prefix"]),
                    "excluded": candidate["excluded"], "elapsed_cpu_seconds": candidate["elapsed_cpu_seconds"],
                })
                active_id = active_started = None
                save()
            finally:
                committing = False
            if deferred_expiry:
                raise BudgetExpired
            print("complete", len(completed), "/258 source", row["source_id"],
                  "factor", len(candidate["factor_profile"]),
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
                      if key not in ("candidate", "input_sha256", "selected_source_id", "completed_source_id", "retained_source_id", "pending_source_id")}, indent=2))


if __name__ == "__main__":
    main()
