#!/usr/bin/env python3
"""A bounded, unrestricted numerical construction attempt for 59 lines.

No Latin core or existing 57-line lattice is fixed.  This is a heuristic,
never a nonexistence test.  See the sibling Markdown for interpretation.
Run with the installed Sage Python (which supplies NumPy and SciPy), via uv.
"""

from __future__ import annotations

import os
from time import process_time, monotonic

PROCESS_START = process_time()
WALL_START = monotonic()
THREAD_VARIABLES = (
    "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS",
)
for variable in THREAD_VARIABLES:
    os.environ[variable] = "1"

import argparse
from contextlib import redirect_stdout
from fractions import Fraction
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import platform
import sys

import numpy as np
import scipy
from scipy.optimize import minimize


N, DIMENSION, DIAGONAL = 59, 18, 5
GRAM_NORM_SQUARED = 4897
PAIR_COUNT_TWICE = N * (N - 1)
TRIANGLE = np.triu_indices(N, 1)


class BudgetStop(Exception):
    pass


def hard_gram(matrix):
    symmetric = (matrix + matrix.T) / 2
    result = np.where(symmetric >= 0, 1.0, -1.0)
    np.fill_diagonal(result, DIAGONAL)
    return result


def psd_projection(matrix):
    eigenvalue, eigenvector = np.linalg.eigh((matrix + matrix.T) / 2)
    retained = np.maximum(eigenvalue[-DIMENSION:], 0)
    vectors = np.sqrt(retained)[:, None] * eigenvector[:, -DIMENSION:].T
    projected = vectors.T @ vectors
    return projected, eigenvalue, vectors


def hard_metrics(matrix):
    assert np.array_equal(matrix, matrix.T)
    assert np.all(np.diag(matrix) == 5)
    assert np.all(np.abs(matrix[TRIANGLE]) == 1)
    assert np.trace(matrix) == 295 and np.sum(matrix * matrix) == GRAM_NORM_SQUARED
    projected, eigenvalue, vectors = psd_projection(matrix)
    distance = float(np.linalg.norm(matrix - projected, "fro"))
    columns = np.linalg.norm(vectors, axis=0)
    unit_vectors = vectors / columns
    unit_gram = unit_vectors.T @ unit_vectors
    angle_error = np.abs(unit_gram[TRIANGLE]) - 0.2
    metrics = {
        "distance_to_rank18_psd": distance,
        "relative_frobenius_distance": distance / np.sqrt(GRAM_NORM_SQUARED),
        "squared_spectral_objective": distance * distance,
        "smallest_eigenvalue": float(eigenvalue[0]),
        "largest_discarded_eigenvalue": float(eigenvalue[N - DIMENSION - 1]),
        "smallest_retained_eigenvalue": float(eigenvalue[N - DIMENSION]),
        "maximum_absolute_discarded_eigenvalue": float(np.max(np.abs(eigenvalue[:-DIMENSION]))),
        "negative_eigenvalue_norm": float(np.linalg.norm(np.minimum(eigenvalue, 0))),
        "normalized_projection_angle_error_rms": float(np.sqrt(np.mean(angle_error**2))),
        "normalized_projection_angle_error_maximum": float(np.max(np.abs(angle_error))),
        "eigenvalue": eigenvalue.tolist(),
    }
    return metrics, projected, unit_vectors


def sphere_value_gradient(flat):
    raw = flat.reshape(DIMENSION, N)
    length = np.linalg.norm(raw, axis=0)
    unit = raw / length
    gram = unit.T @ unit
    error = gram - 0.2 * np.where(gram >= 0, 1.0, -1.0)
    np.fill_diagonal(error, 0)
    value = float(np.sum(error * error) / PAIR_COUNT_TWICE)
    gradient = 4 * unit @ error / PAIR_COUNT_TWICE
    gradient = (gradient - unit * np.sum(unit * gradient, axis=0)) / length
    return value, gradient.ravel()


def exact_psd_rank(matrix, deadline):
    """Fraction Schur elimination, called only for a numerically near candidate."""
    residual = [[Fraction(int(x)) for x in row] for row in matrix]
    rank = 0
    pivot = []
    while residual:
        if process_time() >= deadline:
            return {"status": "budget_incomplete", "completed_pivots": rank}
        if any(residual[i][i] < 0 for i in range(len(residual))):
            return {"status": "not_psd", "completed_pivots": rank}
        index = next((i for i in range(len(residual)) if residual[i][i] > 0), None)
        if index is None:
            zero = all(x == 0 for row in residual for x in row)
            return {"status": "exact_psd" if zero else "not_psd", "rank": rank,
                    "rank_at_most_18": rank <= DIMENSION, "pivot": pivot}
        size = len(residual)
        d = residual[index][index]
        pivot.append(str(d))
        remaining = [i for i in range(size) if i != index]
        residual = [[residual[i][j] - residual[i][index] * residual[index][j] / d
                     for j in remaining] for i in remaining]
        rank += 1
        if rank > DIMENSION:
            return {"status": "rank_greater_than_18", "completed_pivots": rank}
    return {"status": "exact_psd", "rank": rank, "rank_at_most_18": rank <= DIMENSION,
            "pivot": pivot}


class Search:
    def __init__(self, args):
        self.args = args
        self.deadline = PROCESS_START + args.cpu_seconds
        self.search_deadline = self.deadline - 0.75
        self.records = []
        self.arrays = {}
        self.best = None
        self.exact = []

    def check_budget(self, deadline):
        if process_time() >= min(deadline, self.search_deadline):
            raise BudgetStop

    def consider(self, record, matrix, iterate, iteration):
        metrics, projected, unit = hard_metrics(matrix)
        if record.get("initial_hard_metrics") is None:
            record["initial_hard_metrics"] = metrics
        if (record.get("best_hard_metrics") is None
                or metrics["distance_to_rank18_psd"] < record["best_hard_metrics"]["distance_to_rank18_psd"]):
            record["best_hard_metrics"] = metrics
            record["best_record_iteration"] = iteration
            self.arrays[record["key"] + "_best_iterate"] = iterate.copy()
            self.arrays[record["key"] + "_best_gram"] = matrix.astype(np.int8)
            self.arrays[record["key"] + "_best_psd"] = projected.copy()
        if self.best is None or metrics["distance_to_rank18_psd"] < self.best["metrics"]["distance_to_rank18_psd"]:
            self.best = {"run_key": record["key"], "iteration": iteration,
                         "algorithm": record["algorithm"], "seed": record["seed"], "metrics": metrics}
            self.arrays["best_gram"] = matrix.astype(np.int8)
            self.arrays["best_psd"] = projected
            self.arrays["best_unit_vectors"] = unit
            self.arrays["best_iterate"] = iterate.copy()
        if (metrics["maximum_absolute_discarded_eigenvalue"] <= 1e-7
                and metrics["smallest_retained_eigenvalue"] >= 1):
            result = exact_psd_rank(matrix, self.deadline)
            self.exact.append({"run_key": record["key"], "iteration": iteration, "result": result})
        return metrics

    def new_record(self, algorithm, seed, generator_state, **parameters):
        key = f"run_{len(self.records):02d}"
        record = {"key": key, "algorithm": algorithm, "seed": seed,
                  "rng_state_after_initialization": generator_state,
                  "parameter": parameters, "history": [],
                  "initial_hard_metrics": None, "best_hard_metrics": None}
        self.records.append(record)
        return record

    def projection_run(self, algorithm, seed, beta, cpu_seconds, initial=None, rng_state=None):
        started, wall = process_time(), monotonic()
        deadline = min(started + cpu_seconds, self.search_deadline)
        rng = np.random.default_rng(seed)
        if initial is None:
            x = hard_gram(rng.standard_normal((N, N)))
            rng_state = rng.bit_generator.state
        else:
            x = initial.copy()
        record = self.new_record(algorithm, seed, rng_state, beta=beta, probe_every=25,
                                 maximum_iteration=200000, time_limit=cpu_seconds,
                                 initialization="random_symmetric_sign" if initial is None else "saved_current_iterate")
        iteration = 0
        self.consider(record, hard_gram(x), x, iteration)
        residual = None
        try:
            while iteration < 200000:
                self.check_budget(deadline)
                b = hard_gram(x)
                reflected = b if algorithm == "alternating_projection" else 2 * b - x
                a, _, _ = psd_projection(reflected)
                residual = float(np.linalg.norm(a - b, "fro"))
                if algorithm == "alternating_projection":
                    following = hard_gram(a)
                    if np.array_equal(following, b):
                        record["exit_reason"] = "nonzero_distance_sign_fixed_point"
                        break
                    x = following
                else:
                    x = x + beta * (a - b)
                iteration += 1
                if iteration % 25 == 0 or residual <= 1e-7:
                    metrics = self.consider(record, hard_gram(x), x, iteration)
                    record["history"].append({"iteration": iteration,
                                               "cpu_seconds": process_time() - started,
                                               "iteration_residual": residual,
                                               "hard_distance": metrics["distance_to_rank18_psd"]})
                if not np.all(np.isfinite(x)):
                    record["exit_reason"] = "nonfinite_iterate"
                    break
            else:
                record["exit_reason"] = "iteration_limit"
        except BudgetStop:
            record["exit_reason"] = "cpu_limit"
        self.consider(record, hard_gram(x), x, iteration)
        record.update({"iteration": iteration, "last_iteration_residual": residual,
                       "cpu_seconds": process_time() - started, "wall_seconds": monotonic() - wall,
                       "checkpoint_mode": "direct_iteration_continuation_same_float_environment"})
        self.arrays[record["key"] + "_current"] = x
        self.save()
        print(json.dumps({"run": record["key"], "algorithm": algorithm, "seed": seed,
                          "beta": beta, "iteration": iteration, "reason": record["exit_reason"],
                          "best_hard_distance": record["best_hard_metrics"]["distance_to_rank18_psd"],
                          "cpu_seconds": record["cpu_seconds"]}), flush=True)

    def sphere_run(self, seed, cpu_seconds, initial=None, rng_state=None):
        started, wall = process_time(), monotonic()
        deadline = min(started + cpu_seconds, self.search_deadline)
        rng = np.random.default_rng(seed)
        if initial is None:
            y = rng.standard_normal((DIMENSION, N))
            rng_state = rng.bit_generator.state
        else:
            y = initial.copy()
        y /= np.linalg.norm(y, axis=0)
        record = self.new_record("sphere_lbfgs", seed, rng_state, time_limit=cpu_seconds,
                                 maximum_iteration=20000, maximum_function_evaluation=100000,
                                 initialization="random_unit_vectors" if initial is None else "saved_unit_vectors")
        state = {"evaluation": 0, "best_value": float("inf"), "best_y": y.copy(), "current_y": y.copy()}
        self.consider(record, hard_gram(y.T @ y), y, 0)

        def objective(flat):
            self.check_budget(deadline)
            value, gradient = sphere_value_gradient(flat)
            state["evaluation"] += 1
            state["current_y"] = flat.reshape(DIMENSION, N).copy()
            if value < state["best_value"]:
                state["best_value"] = value
                state["best_y"] = flat.reshape(DIMENSION, N).copy()
                state["best_evaluation"] = state["evaluation"]
            if state["evaluation"] % 100 == 0:
                record["history"].append({"evaluation": state["evaluation"],
                                           "cpu_seconds": process_time() - started,
                                           "best_angle_error_squared_mean": state["best_value"]})
            if state["evaluation"] % 250 == 0:
                current = state["current_y"]
                self.consider(record, hard_gram(current.T @ current), current, state["evaluation"])
            return value, gradient

        try:
            result = minimize(objective, y.ravel(), method="L-BFGS-B", jac=True,
                              options={"maxiter": 20000, "maxfun": 100000, "maxls": 40,
                                       "ftol": 1e-15, "gtol": 1e-10, "maxcor": 20})
            record["exit_reason"] = str(result.message)
            record["optimizer_success"] = bool(result.success)
            record["optimizer_iteration"] = int(result.nit)
            state["current_y"] = result.x.reshape(DIMENSION, N).copy()
        except BudgetStop:
            record["exit_reason"] = "cpu_limit"
        best_y = state["best_y"]
        best_y /= np.linalg.norm(best_y, axis=0)
        self.consider(record, hard_gram(best_y.T @ best_y), best_y, state.get("best_evaluation", 0))
        angle_error = np.abs((best_y.T @ best_y)[TRIANGLE]) - 0.2
        record.update({"function_evaluation": state["evaluation"],
                       "best_sphere_squared_mean_error": float(np.mean(angle_error**2)),
                       "best_sphere_rms_error": float(np.sqrt(np.mean(angle_error**2))),
                       "best_sphere_maximum_error": float(np.max(np.abs(angle_error))),
                       "cpu_seconds": process_time() - started, "wall_seconds": monotonic() - wall,
                       "checkpoint_mode": "warm_start_only_lbfgs_curvature_history_not_saved"})
        self.arrays[record["key"] + "_current"] = state["current_y"]
        self.arrays[record["key"] + "_best_sphere"] = best_y
        self.save()
        print(json.dumps({"run": record["key"], "algorithm": "sphere_lbfgs", "seed": seed,
                          "evaluation": state["evaluation"], "reason": record["exit_reason"],
                          "best_hard_distance": record["best_hard_metrics"]["distance_to_rank18_psd"],
                          "best_sphere_rms_error": record["best_sphere_rms_error"],
                          "cpu_seconds": record["cpu_seconds"]}), flush=True)

    def save(self):
        stem = Path(self.args.output_stem)
        np.savez_compressed(stem.with_suffix(".npz"), **self.arrays)
        configuration = StringIO()
        with redirect_stdout(configuration):
            np.show_config()
        report = {
            "status": "bounded_heuristic_attempt",
            "scope": "59 vectors in R^18 with absolute normalized inner product 1/5; no fixed core or existing 57-line configuration",
            "limitation": "Finite numerical search, not a nonexistence certificate. Optimizer convergence is not an exact construction.",
            "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
            "checkpoint_sha256": sha256(stem.with_suffix(".npz").read_bytes()).hexdigest(),
            "cpu_limit_seconds": self.args.cpu_seconds,
            "cpu_seconds_including_import": process_time() - PROCESS_START,
            "wall_seconds_including_import": monotonic() - WALL_START,
            "environment": {"python": sys.version, "numpy": np.__version__, "scipy": scipy.__version__,
                            "platform": platform.platform(), "thread_variable": {k: os.environ[k] for k in THREAD_VARIABLES},
                            "numpy_configuration": configuration.getvalue()},
            "projection_objective": "||M - P_PSD_rank18(M)||_F^2 for M with diagonal 5 and off-diagonal +/-1",
            "sphere_objective": "mean_{i<j} (abs(<u_i,u_j>)-0.2)^2 with all 59 unit vectors variable",
            "near_candidate_gate": {"maximum_absolute_first_41_eigenvalues": 1e-7,
                                   "minimum_42nd_eigenvalue": 1.0},
            "run": self.records, "best_hard_gram": self.best,
            "exact_candidate_check": self.exact,
            "array_key": sorted(self.arrays),
        }
        stem.with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")


def implementation_checks():
    # A meaningful analytic-gradient directional check, without testing a
    # second implementation that merely repeats the same matrix expression.
    rng = np.random.default_rng(202609060099)
    y = rng.standard_normal((DIMENSION, N)).ravel()
    direction = rng.standard_normal(y.size)
    direction /= np.linalg.norm(direction)
    _, gradient = sphere_value_gradient(y)
    step = 1e-5
    numerical = (sphere_value_gradient(y + step * direction)[0]
                 - sphere_value_gradient(y - step * direction)[0]) / (2 * step)
    analytic = float(gradient @ direction)
    assert abs(numerical - analytic) < 1e-8
    # Verify that the rank projection keeps the largest positive eigenvalues.
    diagonal = np.diag(np.arange(-30, 29, dtype=float))
    projected, _, _ = psd_projection(diagonal)
    expected = np.diag(np.r_[np.zeros(41), np.arange(11, 29, dtype=float)])
    assert np.allclose(projected, expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu-seconds", type=float, default=57)
    parser.add_argument("--output-stem", default=str(Path(__file__).with_suffix("")))
    parser.add_argument("--resume-stem")
    parser.add_argument("--resume-run", type=int, default=0)
    args = parser.parse_args()
    if not 2 <= args.cpu_seconds <= 60:
        parser.error("This bounded experiment permits only 2 to 60 process CPU seconds per invocation.")
    implementation_checks()
    search = Search(args)
    if args.resume_stem:
        stem = Path(args.resume_stem)
        if stem.resolve() == Path(args.output_stem).resolve():
            parser.error("A resumed run needs a different output stem to preserve its input checkpoint.")
        saved = json.loads(stem.with_suffix(".json").read_text())
        record = saved["run"][args.resume_run]
        with np.load(stem.with_suffix(".npz"), allow_pickle=False) as arrays:
            current = arrays[record["key"] + "_current"].copy()
        if record["algorithm"] == "sphere_lbfgs":
            search.sphere_run(record["seed"], args.cpu_seconds, current, record["rng_state_after_initialization"])
        else:
            search.projection_run(record["algorithm"], record["seed"], record["parameter"]["beta"],
                                  args.cpu_seconds, current, record["rng_state_after_initialization"])
    else:
        for offset in range(2):
            search.projection_run("alternating_projection", 202609060000 + offset, 1.0, 0.5)
        for offset, beta in enumerate((0.5, 1.0, 1.5, 0.5, 1.0, 1.5)):
            if process_time() >= search.search_deadline:
                break
            search.projection_run("douglas_rachford", 202609060010 + offset, beta, 5.0)
        for offset in range(5):
            if process_time() >= search.search_deadline:
                break
            search.sphere_run(202609060020 + offset, 5.0)
    search.save()
    print(json.dumps({"status": "finished", "run_count": len(search.records),
                      "cpu_seconds": process_time() - PROCESS_START,
                      "best": search.best, "exact_candidate_count": len(search.exact)}), flush=True)


if __name__ == "__main__":
    main()
