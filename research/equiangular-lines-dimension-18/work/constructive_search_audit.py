#!/usr/bin/env python3
"""Independently inspect saved numerical states, without running any search.

This audit does not import the construction script or perform exact rational
rank/PSD certification.  It checks only the two frozen floating-point archives.
"""

from time import process_time

CPU_START = process_time()
CPU_LIMIT = 2.0

import os

THREAD_VARIABLES = (
    "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS",
)
for variable in THREAD_VARIABLES:
    os.environ[variable] = "1"

from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np


DIRECTORY = Path(__file__).resolve().parent
ORDER, DIMENSION = 59, 18
TRIANGLE = np.triu_indices(ORDER, 1)
TOLERANCE = 1e-9


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def check_budget():
    require(process_time() - CPU_START < CPU_LIMIT, "Audit CPU budget exhausted")


def close(actual, expected, description, tolerance=TOLERANCE):
    require(np.allclose(actual, expected, rtol=0, atol=tolerance), description)


def angle_error(gram):
    error = np.abs(gram[TRIANGLE]) - 0.2
    return float(np.sqrt(np.mean(error * error))), float(np.max(np.abs(error)))


def inspect_run(record, arrays):
    check_budget()
    key = record["key"]
    saved_gram = arrays[key + "_best_gram"]
    require(saved_gram.shape == (ORDER, ORDER), key + ": Gram shape")
    require(np.issubdtype(saved_gram.dtype, np.integer), key + ": integer Gram dtype")
    require(np.array_equal(saved_gram, saved_gram.T), key + ": Gram symmetry")
    require(np.all(np.diag(saved_gram) == 5), key + ": Gram diagonal")
    require(np.all(np.abs(saved_gram[TRIANGLE]) == 1), key + ": Gram off-diagonal")
    gram = saved_gram.astype(float)
    require(np.trace(gram) == 295 and np.sum(gram * gram) == 4897,
            key + ": Gram trace and squared norm")

    iterate = arrays[key + "_best_iterate"]
    require(np.all(np.isfinite(iterate)), key + ": finite best iterate")
    if record["algorithm"] == "sphere_lbfgs":
        require(iterate.shape == (DIMENSION, ORDER), key + ": sphere iterate shape")
        require(np.all(np.linalg.norm(iterate, axis=0) > 0), key + ": nonzero columns")
        continuous = iterate.T @ iterate
    else:
        require(iterate.shape == (ORDER, ORDER), key + ": projection iterate shape")
        continuous = iterate
    continuous = (continuous + continuous.T) / 2
    expected_sign = np.where(continuous[TRIANGLE] >= 0, 1, -1)
    require(np.array_equal(expected_sign, saved_gram[TRIANGLE]),
            key + ": best iterate and sign Gram agree")

    projected = arrays[key + "_best_psd"]
    require(projected.shape == (ORDER, ORDER) and np.all(np.isfinite(projected)),
            key + ": projected matrix shape and finiteness")
    close(projected, projected.T, key + ": projected symmetry")
    spectrum = np.linalg.eigvalsh(gram)
    projected_spectrum = np.linalg.eigvalsh(projected)
    require(projected_spectrum[0] >= -TOLERANCE, key + ": numerical PSD")
    require(np.max(np.abs(projected_spectrum[:-DIMENSION])) <= TOLERANCE,
            key + ": numerical rank at most 18")
    expected_spectrum = np.concatenate((np.zeros(ORDER - DIMENSION),
                                        np.maximum(spectrum[-DIMENSION:], 0)))
    close(projected_spectrum, expected_spectrum, key + ": retained spectrum")
    distance_squared = float(np.sum((gram - projected) ** 2))
    spectral_squared = float(np.sum(spectrum[:-DIMENSION] ** 2)
                             + np.sum(np.minimum(spectrum[-DIMENSION:], 0) ** 2))
    close(distance_squared, spectral_squared, key + ": optimal spectral tail distance")
    distance = float(np.sqrt(distance_squared))
    diagonal = np.diag(projected)
    require(np.all(diagonal > 0), key + ": positive projected column norms")
    normalized = projected / np.sqrt(np.outer(diagonal, diagonal))
    rms, maximum = angle_error(normalized)
    metric = record["best_hard_metrics"]
    expected_metric = {
        "distance_to_rank18_psd": distance,
        "relative_frobenius_distance": distance / np.sqrt(4897),
        "squared_spectral_objective": spectral_squared,
        "smallest_eigenvalue": float(spectrum[0]),
        "largest_discarded_eigenvalue": float(spectrum[40]),
        "smallest_retained_eigenvalue": float(spectrum[41]),
        "maximum_absolute_discarded_eigenvalue": float(np.max(np.abs(spectrum[:41]))),
        "negative_eigenvalue_norm": float(np.linalg.norm(np.minimum(spectrum, 0))),
        "normalized_projection_angle_error_rms": rms,
        "normalized_projection_angle_error_maximum": maximum,
    }
    for name, value in expected_metric.items():
        close(value, metric[name], key + ": reported " + name)
    close(spectrum, metric["eigenvalue"], key + ": reported full spectrum")
    near_candidate = bool(np.max(np.abs(spectrum[:41])) <= 1e-7 and spectrum[41] >= 1)
    require(not near_candidate, key + ": unexpected near candidate requires separate review")

    if record["algorithm"] == "sphere_lbfgs":
        sphere = arrays[key + "_best_sphere"]
        require(sphere.shape == (DIMENSION, ORDER), key + ": best sphere shape")
        close(np.sum(sphere * sphere, axis=0), 1, key + ": unit sphere columns", 1e-12)
        sphere_rms, sphere_maximum = angle_error(sphere.T @ sphere)
        close(sphere_rms, record["best_sphere_rms_error"], key + ": sphere RMS")
        close(sphere_rms**2, record["best_sphere_squared_mean_error"], key + ": sphere mean square")
        close(sphere_maximum, record["best_sphere_maximum_error"], key + ": sphere maximum")

    return {"key": key, "algorithm": record["algorithm"], "status": "passed",
            "hard_distance": distance, "spectral_tail_squared_distance": spectral_squared,
            "projection_smallest_eigenvalue": float(projected_spectrum[0]),
            "projection_numerical_rank": int(np.count_nonzero(projected_spectrum > TOLERANCE)),
            "maximum_absolute_discarded_eigenvalue": expected_metric[
                "maximum_absolute_discarded_eigenvalue"], "near_candidate": near_candidate}


def inspect_archive(stem_name, source_hash):
    check_budget()
    stem = DIRECTORY / stem_name
    json_bytes = stem.with_suffix(".json").read_bytes()
    npz_bytes = stem.with_suffix(".npz").read_bytes()
    report = json.loads(json_bytes)
    require(report["source_sha256"] == source_hash, stem_name + ": source hash")
    checkpoint_hash = sha256(npz_bytes).hexdigest()
    require(report["checkpoint_sha256"] == checkpoint_hash, stem_name + ": checkpoint hash")
    dependency_hash = {}
    if stem_name == "constructive_search_followup":
        dependency_path = {
            "driver_sha256": DIRECTORY / "constructive_search_followup.py",
            "input_checkpoint_sha256": DIRECTORY / "constructive_search.npz",
            "input_report_sha256": DIRECTORY / "constructive_search.json",
        }
        for name, path in dependency_path.items():
            dependency_hash[name] = sha256(path.read_bytes()).hexdigest()
            require(report[name] == dependency_hash[name], stem_name + ": " + name)
    require(report["exact_candidate_check"] == [], stem_name + ": no exact check claimed")
    with np.load(stem.with_suffix(".npz"), allow_pickle=False) as arrays:
        require(sorted(arrays.files) == report["array_key"], stem_name + ": complete array inventory")
        runs = [inspect_run(record, arrays) for record in report["run"]]
        best = report["best_hard_gram"]
        matching = [record for record in report["run"] if record["key"] == best["run_key"]]
        require(len(matching) == 1, stem_name + ": unique best run")
        winner = matching[0]
        require(best["iteration"] == winner["best_record_iteration"], stem_name + ": best iteration")
        require(best["metrics"] == winner["best_hard_metrics"], stem_name + ": best metadata")
        for suffix in ("gram", "psd", "iterate"):
            require(np.array_equal(arrays["best_" + suffix],
                                   arrays[winner["key"] + "_best_" + suffix]),
                    stem_name + ": global best " + suffix)
        close(best["metrics"]["distance_to_rank18_psd"],
              min(run["hard_distance"] for run in runs), stem_name + ": minimum sampled distance")
        unit = arrays["best_unit_vectors"]
        require(unit.shape == (DIMENSION, ORDER) and np.all(np.isfinite(unit)),
                stem_name + ": global unit vector shape and finiteness")
        close(np.sum(unit * unit, axis=0), 1, stem_name + ": global column normalization", 1e-12)
        projected = arrays["best_psd"]
        normalized = projected / np.sqrt(np.outer(np.diag(projected), np.diag(projected)))
        close(unit.T @ unit, normalized, stem_name + ": global unit Gram", 1e-12)
        rms, maximum = angle_error(unit.T @ unit)
        close(rms, best["metrics"]["normalized_projection_angle_error_rms"], stem_name + ": global RMS")
        close(maximum, best["metrics"]["normalized_projection_angle_error_maximum"],
              stem_name + ": global maximum angle error")
    return {"archive": stem_name, "status": "passed", "json_sha256": sha256(json_bytes).hexdigest(),
            "checkpoint_sha256": checkpoint_hash, "source_sha256": source_hash,
            **dependency_hash,
            "run_count": len(runs), "run": runs, "global_best_run": best["run_key"],
            "global_best_distance": best["metrics"]["distance_to_rank18_psd"],
            "global_unit_angle_error_rms": rms, "global_unit_angle_error_maximum": maximum}


def main():
    source_hash = sha256((DIRECTORY / "constructive_search.py").read_bytes()).hexdigest()
    archives = [inspect_archive(name, source_hash) for name in
                ("constructive_search", "constructive_search_followup")]
    require(sum(archive["run_count"] for archive in archives) == 18, "Expected all 18 runs")
    check_budget()
    result = {
        "status": "passed", "scope": "independent numerical checkpoint audit of all 18 saved run bests",
        "limitation": "Numerical state consistency only; no optimization or exact rational PSD/rank verification.",
        "audit_source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "cpu_limit_seconds": CPU_LIMIT, "cpu_seconds_through_checks_including_numpy_import": process_time() - CPU_START,
        "absolute_tolerance": TOLERANCE, "unit_gram_absolute_tolerance": 1e-12,
        "environment": {"python": sys.version, "numpy": np.__version__,
                        "thread_variable": {name: os.environ[name] for name in THREAD_VARIABLES}},
        "run_count": 18, "near_candidate_count": 0, "archive": archives,
    }
    target = DIRECTORY / "constructive_search_audit.json"
    target.write_text(json.dumps(result, indent=2) + "\n")
    check_budget()
    print(json.dumps({"status": "passed", "run_count": 18,
                      "cpu_seconds_through_output": process_time() - CPU_START,
                      "output": str(target)}), flush=True)


if __name__ == "__main__":
    main()
